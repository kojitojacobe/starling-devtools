// O servidor de verdade, conversando como um editor: abre um starmod com erro, corrige e pede sugestões.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { cpSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { after, test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import compilador from "../saida/modulos/src/compilador.js";

const RAIZ = fileURLToPath(new URL("../../..", import.meta.url));
// "Meu Mod ç": o caminho tem espaço e acento, como o de muita gente.
const base = mkdtempSync(join(tmpdir(), "starmod-"));
const mod = join(base, "Meu Mod ç");
cpSync(join(RAIZ, "exemplos/contratos/fonte"), mod, { recursive: true });
const processos = [];
after(() => {
  processos.forEach((p) => p.kill());
  rmSync(base, { recursive: true, force: true });
});

async function iniciar(initializationOptions) {
  const p = spawn(process.execPath, [fileURLToPath(new URL("../saida/servidor.js", import.meta.url)), "--stdio"]);
  processos.push(p);
  const mensagens = [], espera = [];
  let resto = Buffer.alloc(0);
  p.stdout.on("data", (d) => {
    resto = Buffer.concat([resto, d]);
    for (;;) {
      const fim = resto.indexOf("\r\n\r\n");
      if (fim < 0) return;
      const n = Number(/Content-Length: (\d+)/.exec(resto.subarray(0, fim))[1]);
      if (resto.length < fim + 4 + n) return;
      mensagens.push(JSON.parse(resto.subarray(fim + 4, fim + 4 + n)));
      resto = resto.subarray(fim + 4 + n);
      espera.splice(0).forEach((f) => f());
    }
  });
  const manda = (m) => {
    const corpo = Buffer.from(JSON.stringify({ jsonrpc: "2.0", ...m }));
    p.stdin.write(`Content-Length: ${corpo.length}\r\n\r\n`);
    p.stdin.write(corpo);
  };
  const recebe = async (serve) => {
    for (;;) {
      const i = mensagens.findIndex(serve);
      if (i >= 0) return mensagens.splice(i, 1)[0];
      await new Promise((r) => espera.push(r));
    }
  };
  let id = 0;
  const pede = async (method, params) => {
    const n = ++id;
    manda({ id: n, method, params });
    return (await recebe((m) => m.id === n && !m.method)).result;
  };
  await pede("initialize", { processId: null, rootUri: null, capabilities: {}, initializationOptions });
  manda({ method: "initialized", params: {} });
  return { manda, recebe, pede };
}

const lua = join(mod, "behavior/scripts/items/amuleto.lua");
const alvo = join(mod, "behavior/scripts/items/amuleto.target");
const uri = (c) => pathToFileURL(c).href;
const abre = (s, c, languageId) =>
  s.manda({ method: "textDocument/didOpen", params: { textDocument: { uri: uri(c), languageId, version: 1, text: readFileSync(c, "utf8") } } });
const erros = async (s, c) => (await s.recebe((m) => m.method === "textDocument/publishDiagnostics" && m.params.uri === uri(c))).params.diagnostics;

test("erros ao salvar, no arquivo certo, e somem depois de corrigir", { timeout: 40_000 }, async () => {
  const certo = readFileSync(lua, "utf8");
  const s = await iniciar({ compilador: RAIZ });
  writeFileSync(lua, certo.replace("jogador:heal(", "jogador:heall("));
  abre(s, lua, "lua");
  const [e] = await erros(s, lua);
  assert.match(e.message, /método desconhecido :heall/);
  const linha = readFileSync(lua, "utf8").split("\n")[e.range.start.line];
  assert.equal(linha.slice(e.range.start.character, e.range.end.character), ":heall");

  // contrato quebrado: o erro aparece no .target, que nem está aberto
  writeFileSync(lua, certo.replace("self.mana - ", "self.mana + "));
  s.manda({ method: "textDocument/didSave", params: { textDocument: { uri: uri(lua) } } });
  assert.deepEqual(await erros(s, lua), []);
  assert.match((await erros(s, alvo))[0].message, /não cumpre o contrato/);

  writeFileSync(lua, certo);
  s.manda({ method: "textDocument/didSave", params: { textDocument: { uri: uri(lua) } } });
  assert.deepEqual(await erros(s, alvo), []);
});

test("sugestões pelo protocolo", { timeout: 20_000 }, async () => {
  const s = await iniciar({ conferir: false });
  const texto = 'on_use(jogador)\n  () calls jogador:he\nend\n';
  s.manda({ method: "textDocument/didOpen", params: { textDocument: { uri: uri(alvo), languageId: "starmod-target", version: 1, text: texto } } });
  const itens = await s.pede("textDocument/completion", { textDocument: { uri: uri(alvo) }, position: { line: 1, character: 21 } });
  const heal = itens.find((i) => i.label === "heal");
  assert.equal(heal.insertText, "heal(${1:quanto})");
  assert.equal(heal.detail, "(quanto: number)");
  assert.ok(!itens.some((i) => i.label === "health"));
});

test("fora de um starmod não faz nada", { timeout: 20_000 }, async () => {
  const s = await iniciar({});
  const solto = uri(join(base, "outro.lua"));
  s.manda({ method: "textDocument/didOpen", params: { textDocument: { uri: solto, languageId: "lua", version: 1, text: "x:" } } });
  assert.deepEqual(await s.pede("textDocument/completion", { textDocument: { uri: solto }, position: { line: 0, character: 2 } }), []);
});

test("acha o compilador e o starmod", () => {
  const fonte = join(RAIZ, "exemplos/contratos/fonte");
  assert.equal(compilador.acharStarmod(join(fonte, "behavior/scripts/items/a.lua")), fonte);
  assert.equal(compilador.acharStarmod(join(RAIZ, "core/cli.py")), undefined);
  assert.equal(`${compilador.acharCompilador(fonte)}/`, RAIZ);
  assert.equal(compilador.acharCompilador(fonte, base), undefined);
  assert.deepEqual(compilador.trecho("a = 1\n-- 😀 xis", { arquivo: "a.lua", linha: 2, coluna: 6 }), { linha: 1, inicio: 6, fim: 9 });
});
