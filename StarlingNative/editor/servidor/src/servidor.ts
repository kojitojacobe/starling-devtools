// O servidor de linguagem (LSP): o VS Code e o Zed iniciam este programa e conversam com ele pela entrada e
// saída padrão. A lógica fica em sugestoes.ts e compilador.ts; aqui só se liga uma coisa na outra.

import { readFileSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import {
  type CompletionItem, CompletionItemKind, type Diagnostic, DiagnosticSeverity, DidChangeWatchedFilesNotification,
  InsertTextFormat, MarkupKind, ProposedFeatures, TextDocumentSyncKind, TextDocuments,
} from "vscode-languageserver";
import { createConnection } from "vscode-languageserver/node";
import { TextDocument } from "vscode-languageserver-textdocument";
import dados from "../dados/api.json";
import { acharCompilador, acharStarmod, conferir, trecho } from "./compilador.js";
import { type Api, type Especie, type Sugestao, sugerirLua, sugerirTarget } from "./sugestoes.js";

const api = dados as unknown as Api;

/** O que cada editor manda ao iniciar. */
interface Opcoes {
  /** Pasta do StarlingNative, se não estiver perto do starmod. */
  compilador?: string;
  /** false: só sugestões. O VS Code manda isso em pastas em que a pessoa não confia. */
  conferir?: boolean;
  /** O VS Code precisa de um comando para abrir a próxima lista; o Zed abre sozinho. */
  vscode?: boolean;
}

const conexao = createConnection(ProposedFeatures.all, process.stdin, process.stdout);
const abertos = new TextDocuments(TextDocument);
let opcoes: Opcoes = {};
let vigia = false;

conexao.onInitialize((p) => {
  opcoes = p.initializationOptions ?? {};
  vigia = p.capabilities.workspace?.didChangeWatchedFiles?.dynamicRegistration ?? false;
  return {
    capabilities: {
      textDocumentSync: { openClose: true, change: TextDocumentSyncKind.Incremental, save: true },
      completionProvider: { triggerCharacters: [":", ".", " "] },
    },
  };
});

conexao.onInitialized(() => {
  if (vigia) {
    // Assim um .toml ou uma textura salva também refaz a conferência.
    void conexao.client.register(DidChangeWatchedFilesNotification.type, {
      watchers: ["**/behavior/**", "**/assets/**", "**/manifest.toml", "**/starconfig.toml"].map((globPattern) => ({ globPattern })),
    });
  }
});

/** O caminho de um arquivo do disco, ou undefined (documento sem nome, por exemplo). */
function caminhoDe(uri: string): string | undefined {
  return uri.startsWith("file:") ? fileURLToPath(uri) : undefined;
}

/** O texto de um arquivo, com o que ainda não foi salvo no editor; "" se não existe. */
function ler(caminho: string): string {
  const aberto = abertos.all().find((d) => caminhoDe(d.uri) === caminho);
  if (aberto) return aberto.getText();
  try {
    return readFileSync(caminho, "utf8");
  } catch {
    return "";
  }
}

// ------------------------------------------------------------ sugestões

const ICONES: Record<Especie, CompletionItemKind> = {
  metodo: CompletionItemKind.Method,
  evento: CompletionItemKind.Event,
  funcao: CompletionItemKind.Function,
  campo: CompletionItemKind.Field,
  variavel: CompletionItemKind.Variable,
  tipo: CompletionItemKind.Class,
  palavra: CompletionItemKind.Keyword,
};

function item(s: Sugestao): CompletionItem {
  return {
    label: s.nome,
    kind: ICONES[s.especie],
    ...(opcoes.vscode ? { labelDetails: { detail: s.detalhe && ` ${s.detalhe}` } } : { detail: s.detalhe }),
    documentation: { kind: MarkupKind.Markdown, value: s.doc },
    insertText: s.snippet,
    insertTextFormat: InsertTextFormat.Snippet,
    // Depois de "with ", "calls "... já abre a próxima lista.
    ...(opcoes.vscode && s.snippet.endsWith(" ") ? { command: { command: "editor.action.triggerSuggest", title: "" } } : {}),
  };
}

conexao.onCompletion((p) => {
  const doc = abertos.get(p.textDocument.uri);
  const caminho = caminhoDe(p.textDocument.uri)?.replaceAll("\\", "/");
  if (!doc || !caminho) return [];
  const { line, character } = p.position;
  if (caminho.endsWith(".target")) {
    return sugerirTarget(doc.getText(), line, character, ler(fileURLToPath(p.textDocument.uri).replace(/\.target$/, ".lua")), caminho, api).map(item);
  }
  // Só nos scripts de starmod: outros projetos em Lua ficam como estavam.
  const raiz = /^(.*)\/behavior\/scripts\/.*\.lua$/.exec(caminho)?.[1];
  if (raiz === undefined || p.context?.triggerCharacter === " ") return [];
  const tipado = /^\s*lua\s*=\s*"5\.4-unbreakable"/m.test(ler(join(raiz, "starconfig.toml")));
  return sugerirLua(doc.getText(), line, character, caminho, tipado, api).map(item);
});

// ------------------------------------------------------------ erros do compilador

/** starmod -> arquivos com problema na última conferência, para limpar depois. */
const marcados = new Map<string, Set<string>>();
const esperando = new Map<string, NodeJS.Timeout>();
const rodando = new Set<string>();
let avisou = false;

/** Marca o starmod do arquivo para conferir daqui a pouco: salvar várias vezes seguidas confere uma vez só. */
function agendar(arquivo: string | undefined): void {
  if (opcoes.conferir === false || !arquivo) return;
  const starmod = acharStarmod(arquivo);
  if (!starmod) return;
  const parte = relative(starmod, arquivo).replaceAll("\\", "/");
  if (!/^(behavior|assets)\/|^(manifest|starconfig)\.toml$/.test(parte)) return;
  clearTimeout(esperando.get(starmod));
  esperando.set(starmod, setTimeout(() => void rodar(starmod), 400));
}

async function rodar(starmod: string): Promise<void> {
  if (rodando.has(starmod)) {
    esperando.set(starmod, setTimeout(() => void rodar(starmod), 400));
    return;
  }
  const compilador = acharCompilador(starmod, opcoes.compilador);
  if (!compilador) {
    if (!avisou) {
      conexao.window.showWarningMessage(opcoes.compilador
        ? `StarlingNative: não há compilador em ${opcoes.compilador}. Confira a opção "compilador".`
        : "StarlingNative: compilador não encontrado, então os erros não aparecem. Diga a pasta dele na opção \"compilador\".");
    }
    avisou = true;
    return;
  }
  rodando.add(starmod);
  try {
    publicar(starmod, await conferir(compilador, starmod));
  } catch (e) {
    conexao.console.error(`o compilador não rodou: ${(e as Error).message}`);
    if (!avisou) conexao.window.showErrorMessage(`StarlingNative: o compilador não rodou: ${(e as Error).message}`);
    avisou = true;
  } finally {
    rodando.delete(starmod);
  }
}

function publicar(starmod: string, problemas: Awaited<ReturnType<typeof conferir>>): void {
  const porArquivo = new Map<string, Diagnostic[]>();
  for (const antigo of marcados.get(starmod) ?? []) porArquivo.set(antigo, []);
  for (const p of problemas) {
    const caminho = join(starmod, p.arquivo);
    const { linha, inicio, fim } = trecho(ler(caminho), p);
    const lista = porArquivo.get(caminho) ?? [];
    lista.push({
      range: { start: { line: linha, character: inicio }, end: { line: linha, character: fim } },
      severity: p.gravidade === "erro" ? DiagnosticSeverity.Error : DiagnosticSeverity.Warning,
      source: "StarlingNative",
      message: p.mensagem,
    });
    porArquivo.set(caminho, lista);
  }
  for (const [caminho, diagnostics] of porArquivo) {
    void conexao.sendDiagnostics({ uri: pathToFileURL(caminho).href, diagnostics });
  }
  marcados.set(starmod, new Set([...porArquivo].filter(([, d]) => d.length).map(([c]) => c)));
}

abertos.onDidOpen((e) => agendar(caminhoDe(e.document.uri)));
abertos.onDidSave((e) => agendar(caminhoDe(e.document.uri)));
conexao.onDidChangeWatchedFiles((p) => p.changes.forEach((c) => agendar(caminhoDe(c.uri))));

abertos.listen(conexao);
conexao.listen();
