// Acha o compilador e o starmod de um arquivo, roda a conferência e lê a resposta.

import { execFile } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";

export interface Problema {
  arquivo: string;
  /** Começam em 1; 0 = o arquivo todo. */
  linha: number;
  coluna: number;
  gravidade: "erro" | "aviso";
  mensagem: string;
}

const CONFERIDOR = join("ferramentas", "conferir_starmod.py");

/** As pastas em volta de um arquivo, da mais perto até a raiz do disco. */
function* acima(arquivo: string): Generator<string> {
  for (let pasta = dirname(arquivo); ; pasta = dirname(pasta)) {
    yield pasta;
    if (dirname(pasta) === pasta) return;
  }
}

/** A pasta do starmod onde o arquivo está: a mais perto com manifest.toml e behavior/. */
export function acharStarmod(arquivo: string): string | undefined {
  for (const p of acima(arquivo)) {
    if (existsSync(join(p, "manifest.toml")) && existsSync(join(p, "behavior"))) return p;
  }
  return undefined;
}

/** A pasta do StarlingNative: a que a pessoa configurou ou, sem isso, uma perto do starmod. */
export function acharCompilador(starmod: string, configurado?: string): string | undefined {
  if (configurado) return existsSync(join(configurado, CONFERIDOR)) ? configurado : undefined;
  for (const p of acima(join(starmod, "manifest.toml"))) {
    for (const pasta of [p, join(p, "StarlingNative"), join(p, "DevTools", "StarlingNative")]) {
      if (existsSync(join(pasta, CONFERIDOR))) return pasta;
    }
  }
  return undefined;
}

/** Roda o compilador sem gerar o .smod. Falha se o próprio compilador não rodar. */
export function conferir(compilador: string, starmod: string): Promise<Problema[]> {
  const python = process.platform === "win32" ? "python" : "python3";
  return new Promise((certo, errado) => {
    const opcoes = { timeout: 60_000, maxBuffer: 16 * 1024 * 1024, env: { ...process.env, PYTHONIOENCODING: "utf-8" } };
    execFile(python, [join(compilador, CONFERIDOR), starmod], opcoes, (erro, saida, falha) => {
      try {
        certo(JSON.parse(saida).problemas);
      } catch {
        errado(new Error(falha.trim().split("\n").at(-1) || erro?.message || "sem resposta"));
      }
    });
  });
}

/** Onde sublinhar: da coluna do erro até o fim da palavra; num contrato, até o fim da condição. */
export function trecho(texto: string, p: Problema): { linha: number; inicio: number; fim: number } {
  const linha = texto.split(/\r?\n/)[p.linha - 1] ?? "";
  if (p.linha === 0) return { linha: 0, inicio: 0, fim: texto.split(/\r?\n/)[0].length };
  // O compilador conta caracteres; o editor conta unidades UTF-16 (um emoji vale 2).
  const inicio = Math.min([...linha].slice(0, Math.max(0, p.coluna - 1)).join("").length, linha.length);
  const resto = linha.slice(inicio);
  const pedaco = p.arquivo.endsWith(".target") ? resto.replace(/\s*--.*$/, "") : (/^[:.]?\w+/.exec(resto)?.[0] ?? resto.slice(0, 1));
  return { linha: p.linha - 1, inicio, fim: inicio + Math.max(pedaco.length, 1) };
}
