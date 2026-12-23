// As sugestões, sem nada do VS Code: texto entra, lista sai. Assim dá para testar com `npm test`.

import { type Funcao, type Script, lerScript, semTextos, variaveis } from "./script.js";

export interface Arg { nome: string; tipo: string; padrao?: string }
export interface Metodo { args: Arg[]; devolve: string; acao: boolean; doc: string }
export interface Evento { params: [string, string][]; devolve: string; doc: string }
export interface Api {
  metodos: Record<string, Metodo>;
  listas: Record<string, { uso: string; doc: string }>;
  proprios: Record<string, Metodo>;
  textos: Record<string, Metodo>;
  vetores: Record<string, Metodo>;
  tela: Record<string, Metodo>;
  eventos: Record<string, Record<string, Evento>>;
  globais: { nome: string; assinatura: string; doc: string }[];
  math: string[];
  mathConstantes: string[];
  camposJogadorTela: string[];
  tipos: string[];
}

export type Especie = "metodo" | "evento" | "funcao" | "campo" | "variavel" | "tipo" | "palavra";

export interface Sugestao {
  nome: string;
  especie: Especie;
  /** O que entra no arquivo, no formato de snippet do VS Code ($1, ${1:nome}, $0). */
  snippet: string;
  detalhe: string;
  doc: string;
}

// ------------------------------------------------------------ peças

/** Um nome dentro de um ${n:...} não pode ter }, $ nem \ soltos. */
const escapar = (t: string) => t.replace(/[\\$}]/g, "\\$&");
const lacunas = (nomes: string[]) => nomes.map((n, i) => `\${${i + 1}:${escapar(n)}}`).join(", ");

function metodo(nome: string, m: Metodo): Sugestao {
  const args = m.args.map((a) => `${a.nome}: ${a.tipo}${a.padrao === undefined ? "" : ` = ${a.padrao}`}`);
  const obrigatorios = m.args.filter((a) => a.padrao === undefined);
  // Textos já entram entre aspas; nos números e posições fica só o nome para trocar.
  const partes = obrigatorios.map((a, i) => {
    const vazio = `\${${i + 1}:${escapar(a.nome)}}`;
    return a.tipo === "string" || a.tipo.includes("literal") || a.tipo.startsWith("mão") || a.tipo.startsWith("cor")
      ? `"${vazio}"` : vazio;
  });
  return {
    nome, especie: "metodo", snippet: `${nome}(${partes.join(", ")})`,
    detalhe: `(${args.join(", ")})${m.devolve ? `: ${m.devolve}` : ""}`,
    doc: `${m.doc}${m.args.length > obrigatorios.length ? "\n\nOs argumentos com = são opcionais." : ""}`,
  };
}

/** `lista:map(function(item, i) return ... end)` vira o esqueleto, com o cursor no que falta escrever. */
function metodoDeLista(nome: string, uso: string, doc: string): Sugestao {
  const args = uso.slice(uso.indexOf("("));
  const dentro = args.includes("function(total")
    ? "function(total, item) return $1 end, ${2:0}"
    : args.includes("function(") ? "function(${1:item}) return $2 end" : args === "()" ? "" : "$1";
  return { nome, especie: "metodo", snippet: `${nome}(${dentro})`, detalhe: args, doc };
}

const metodos = (lista: Record<string, Metodo>, serve: (m: Metodo) => boolean = () => true) =>
  Object.entries(lista).filter(([, m]) => serve(m)).map(([n, m]) => metodo(n, m));

const campo = (nome: string, detalhe = "", doc = ""): Sugestao => ({ nome, especie: "campo", snippet: nome, detalhe, doc });
const variavel = (nome: string, detalhe = "", doc = ""): Sugestao => ({ ...campo(nome, detalhe, doc), especie: "variavel" });
const palavra = (nome: string, snippet: string, doc: string): Sugestao => ({ nome, especie: "palavra", snippet, detalhe: "", doc });
const campos = (m: Map<string, string>) => [...m].map(([n, t]) => campo(n, t));
const assinatura = (f: Funcao) => `(${f.params.map(([n, t]) => (t ? `${n}: ${t}` : n)).join(", ")})${f.devolve ? `: ${f.devolve}` : ""}`;

function chamada(f: Funcao): Sugestao {
  return { nome: f.nome, especie: "funcao", snippet: `${f.nome}(${lacunas(f.params.map(([n]) => n))})`, detalhe: assinatura(f), doc: "" };
}

/** Que eventos valem no script, pela pasta dele. */
export function tipoDoScript(caminho: string): string {
  const pasta = /behavior[\\/]scripts[\\/](\w+)[\\/]/.exec(caminho)?.[1];
  if (!pasta || pasta === "vanilla" || pasta === "mobs") return "mob";
  if (pasta === "interface") return "hud"; // o nome da pasta até a 2.0.0
  return ["items", "blocks", "effects", "hud", "forms", "projectiles"].includes(pasta) ? pasta : "func";
}

/** O tipo do que está antes de um `:` ou `.`, até onde dá para saber sem compilar. */
function tipoDe(expr: string, tipos: Map<string, string>, api: Api, script: Script): string | undefined {
  if (/["']\)?$/.test(expr) && !/\w\([^()]*\)$/.test(expr)) return "string";
  const deMetodo = /:(\w+)\([^()]*\)$/.exec(expr)?.[1];
  if (deMetodo) {
    const m = api.metodos[deMetodo] ?? api.textos[deMetodo] ?? api.vetores[deMetodo];
    return m?.devolve ?? script.funcoes.find((f) => f.classe && f.nome === deMetodo)?.devolve;
  }
  if (/\bvec\([^()]*\)$/.test(expr)) return "vec";
  const partes = /(\w+(?:\.\w+)*)$/.exec(expr)?.[1].split(".");
  if (!partes) return undefined;
  let tipo = tipos.get(partes[0]);
  if (partes[1] === "vars") {
    if (partes.length === 2) return "vars";
    tipo = script.vars.get(partes[2]);
    partes.splice(1, 2);
  }
  for (const p of partes.slice(1)) {
    if (tipo === "damage_source") tipo = p === "attacker" ? "entity" : p === "damage_type" ? "string" : undefined;
    else tipo = script.classes.get(tipo ?? "")?.get(p);
  }
  return tipo;
}

function depoisDoPonto(expr: string, tipos: Map<string, string>, api: Api, script: Script): Sugestao[] {
  if (/(^|[^\w.])math$/.test(expr)) {
    return [
      ...api.math.map((n): Sugestao => ({ nome: n, especie: "funcao", snippet: `${n}($1)`, detalhe: "math", doc: "" })),
      ...api.mathConstantes.map((n) => campo(n, "number")),
    ];
  }
  const nome = /(\w+)$/.exec(expr)?.[1] ?? "";
  if (script.classes.has(nome)) {
    const init = script.funcoes.find((f) => f.classe === nome && f.nome === "init");
    return [{ ...chamada({ nome: "new", params: init?.params ?? [], devolve: nome, linha: 0 }), doc: `Cria um objeto ${nome}.` }];
  }
  const tipo = tipoDe(expr, tipos, api, script);
  if (tipo === "vars") return campos(script.vars);
  if (tipo === "vec") return ["x", "y", "z"].map((n) => campo(n, "number"));
  if (tipo === "damage_source") return [campo("damage_type", "string", "o tipo do dano, ex.: \"minecraft:fall\""), campo("attacker", "entity", "quem causou o dano, ou nil")];
  if (tipo === "ui_player") return api.camposJogadorTela.map((n) => campo(n, "number"));
  if (tipo && script.classes.has(tipo)) return campos(script.classes.get(tipo)!);
  if (tipo === "entity" || (tipo === "" && script.vars.size)) return [campo("vars", "", "as variáveis declaradas em vars = { ... }")];
  return [];
}

function depoisDosDoisPontos(tipo: string | undefined, api: Api, script: Script): Sugestao[] {
  if (tipo === "string") return metodos(api.textos);
  if (tipo === "vec") return metodos(api.vetores);
  if (tipo?.startsWith("{")) return Object.entries(api.listas).map(([n, m]) => metodoDeLista(n, m.uso, m.doc));
  if (tipo === "screen") return metodos(api.tela);
  if (tipo && script.classes.has(tipo)) {
    return script.funcoes.filter((f) => f.classe === tipo && f.nome !== "init").map((f) => ({ ...chamada(f), especie: "metodo" }));
  }
  if (tipo && tipo !== "entity") return []; // número, booleano, lista: não têm métodos
  return [...metodos(api.metodos), ...metodos(api.proprios)];
}

/** Está dentro de um texto ou comentário? */
function dentroDeTexto(antes: string): boolean {
  const limpa = antes.replace(/"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'/g, "");
  return /["']/.test(limpa) || limpa.includes("--");
}

// ------------------------------------------------------------ scripts .lua

export function sugerirLua(fonte: string, linha: number, coluna: number, caminho: string, tipado: boolean, api: Api): Sugestao[] {
  const antes = fonte.split(/\r?\n/)[linha].slice(0, coluna);
  if (dentroDeTexto(antes)) return [];
  const script = lerScript(fonte);
  const semPalavra = antes.replace(/\w*$/, "");

  const eventos = api.eventos[tipoDoScript(caminho)];
  const cabecalho = /^\s*(?:local\s+)?function\s+\w+\s*\([^)]*$/.test(semPalavra) || /^\s*(?:local\s+)?function\s+\w+\s*\([^)]*\)\s*:\s*$/.test(semPalavra);
  const tipoAqui = cabecalho || /^\s*local\s+\w+\s*:\s*$/.test(semPalavra) || /^\s+\w+\s*:\s+$/.test(semPalavra);
  if (/:\s*$/.test(semPalavra) && tipoAqui) {
    return [...api.tipos, ...script.classes.keys()].map((n) => ({ nome: n, especie: "tipo", snippet: n, detalhe: "tipo", doc: "" }));
  }
  if (cabecalho) return [];

  const tipos = variaveis(fonte, linha);
  const alvo = /^(.*)([.:])$/.exec(semPalavra);
  if (alvo && !alvo[1].endsWith(".")) {
    const expr = semTextos(alvo[1]);
    return alvo[2] === "."
      ? depoisDoPonto(expr, tipos, api, script)
      : depoisDosDoisPontos(tipoDe(expr, tipos, api, script), api, script);
  }

  if (/^(function\s+)?$/.test(semPalavra)) {
    const ja = new Set(script.funcoes.map((f) => f.nome));
    const inicio = semPalavra ? "" : "function ";
    return Object.entries(eventos).filter(([n]) => !ja.has(n)).map(([n, e]) => {
      const params = e.params.map(([p, t]) => (tipado ? `${p}: ${t}` : p)).join(", ");
      const cabeca = `${n}(${params})${tipado && e.devolve ? `: ${e.devolve}` : ""}`;
      return { nome: n, especie: "evento", snippet: `${inicio}${escapar(cabeca)}\n\t$0\nend`, detalhe: cabeca.slice(n.length), doc: e.doc };
    });
  }
  if (/\bfunction\s+$/.test(semPalavra)) return [];

  return [
    ...script.funcoes.filter((f) => !f.classe && !(f.nome in eventos)).map(chamada),
    ...api.globais.map((g): Sugestao => ({ nome: g.nome, especie: "funcao", snippet: `${g.nome}($1)`, detalhe: g.assinatura, doc: g.doc })),
    ...[...tipos].map(([n, t]) => variavel(n, t)),
    ...[...script.classes.keys()].map((n): Sugestao => ({ nome: n, especie: "tipo", snippet: n, detalhe: "classe", doc: "" })),
  ];
}

// ------------------------------------------------------------ contratos .target

const PALAVRAS = [
  palavra("with", "with ", "Como as coisas estão antes da chamada, escrito igual ao script lê:\n\n`with mob:health() = 5`\n\nVale para as linhas abaixo."),
  palavra("when", "when ", "Quais entradas as regras testam:\n\n`when base >= 0`\n\nVale para as linhas abaixo; vários se somam."),
  palavra("always", "always ", "Regra que vale para qualquer entrada:\n\n`always result >= 0`"),
  palavra("never calls", "never calls ", "O script nunca pode mandar fazer isto:\n\n`never calls mob:attack`"),
];
const FIM = palavra("end", "end", "Fecha o contrato desta função.");

interface Bloco { funcao?: Funcao; evento?: Evento; criadas: string[] }

/** O bloco do contrato em volta da linha `n`, ou undefined fora de um. */
function blocoEm(linhas: string[], n: number, script: Script, api: Api, caminho: string): Bloco | undefined {
  let bloco: Bloco | undefined;
  for (const linha of linhas.slice(0, n).map(semTextos)) {
    const abre = /^\s*(?:(\w+)\.)?(\w+)\s*\([^)]*\)\s*$/.exec(linha);
    if (!bloco && abre) {
      const funcao = script.funcoes.find((f) => f.nome === abre[2] && f.classe === abre[1]);
      bloco = { funcao, evento: abre[1] ? undefined : api.eventos[tipoDoScript(caminho)][abre[2]], criadas: [] };
    } else if (/^\s*end\b/.test(linha)) {
      bloco = undefined;
    } else if (bloco) {
      for (const e of linha.matchAll(/(\w+)\s*=\s*entity\s*\(/g)) bloco.criadas.push(e[1]);
    }
  }
  return bloco;
}

export function sugerirTarget(fonte: string, linha: number, coluna: number, lua: string, caminho: string, api: Api): Sugestao[] {
  const linhas = fonte.split(/\r?\n/);
  const antes = linhas[linha].slice(0, coluna);
  if (dentroDeTexto(antes)) return [];
  const script = lerScript(lua);
  const semPalavra = antes.replace(/\w*$/, "");
  const bloco = blocoEm(linhas, linha, script, api, caminho);

  if (!bloco) {
    const classe = /^\s*(\w+)\.$/.exec(semPalavra)?.[1];
    if (!classe && semPalavra.trim()) return [];
    const ja = new Set(linhas.map((l) => /^\s*([\w.]+)\s*\(/.exec(l)?.[1]));
    const eventos = api.eventos[tipoDoScript(caminho)];
    return script.funcoes.filter((f) => !classe || f.classe === classe).flatMap((f) => {
      const nome = f.classe ? `${f.classe}.${f.nome}` : f.nome;
      if (ja.has(nome)) return [];
      const cabeca = `${classe ? f.nome : nome}(${f.params.map(([n]) => n).join(", ")})`;
      return [{ nome: classe ? f.nome : nome, especie: f.classe || !(f.nome in eventos) ? "funcao" : "evento",
                snippet: `${cabeca}\n\t$0\nend`, detalhe: assinatura(f), doc: "Escreve o contrato desta função." } as Sugestao];
    });
  }

  // Os tipos do que as condições enxergam.
  const tipos = new Map<string, string>();
  bloco.funcao?.params.forEach(([n, t], i) => tipos.set(n, t || (bloco.evento?.params[i]?.[1] ?? "")));
  if (bloco.funcao?.classe) tipos.set("self", bloco.funcao.classe);
  bloco.criadas.forEach((n) => tipos.set(n, "entity"));
  const noWith = /^\s*with\b/.test(antes);
  // No with, o que vem antes do = é o que se escolhe; depois dele, um valor.
  const alvoDoWith = noWith && !/=[^,]*$/.test(semPalavra.replace(/\([^()]*\)/g, ""));
  const noCalls = /\bcalls\s+\w*:?$/.test(semPalavra);
  const entidades = [...tipos].filter(([, t]) => t === "entity").map(([n]) => variavel(n, "entity"));

  if (/^\s*$/.test(semPalavra)) {
    const valores = [...tipos].filter(([n, t]) => n !== "self" && !["entity", "damage_source"].includes(t)).map(([n]) => n);
    const devolve = bloco.funcao?.devolve || bloco.evento?.devolve;
    const exemplo = devolve ? "== ${" + (valores.length + 1) + ":resultado}" : "then $0";
    return [
      ...PALAVRAS, FIM,
      { ...palavra("(exemplo)", `(${lacunas(valores)}) ${exemplo}`, "Com estas entradas, este resultado."), detalhe: `(${valores.join(", ")})` },
    ];
  }
  if (/^\s*\([^)]*\)\s*(never\s+)?$/.test(semPalavra)) {
    return [
      palavra("calls", "calls ", "O script precisa mandar fazer isto:\n\n`() calls mob:heal(2)`"),
      palavra("never calls", "never calls ", "O script não pode mandar fazer isto."),
      palavra("then", "then ", "Como as coisas ficam depois:\n\n`(10) then mob.vars.raiva == 1`"),
    ];
  }
  if (/^\s*(always|never)\s+$/.test(semPalavra) && !noCalls) {
    const calls = palavra("calls", "calls ", "O script manda fazer isto, com qualquer entrada.");
    if (/never/.test(semPalavra)) return [calls];
    return [calls, ...condicao(tipos, bloco, script, api)];
  }

  const alvo = /^(.*)([.:])$/.exec(semPalavra);
  if (alvo) {
    const expr = semTextos(alvo[1]);
    if (alvo[2] === ".") return depoisDoPonto(expr, tipos, api, script);
    const tipo = tipoDe(expr, tipos, api, script);
    if (tipo !== "entity") return depoisDosDoisPontos(tipo ?? "number", api, script);
    if (noCalls) return metodos(api.metodos, (m) => m.acao);
    const leituras = metodos(api.metodos, (m) => !m.acao && m.devolve !== "list");
    if (!alvoDoWith) return leituras;
    return [...leituras, ...metodos(api.proprios)].map((s) => ({ ...s, snippet: `${s.nome}() = $0` }));
  }
  if (noCalls) return entidades;
  if (alvoDoWith) {
    const daClasse = script.classes.get(bloco.funcao?.classe ?? "") ?? new Map<string, string>();
    return [
      ...[...tipos].filter(([, t]) => t === "entity" || t === "damage_source").map(([n, t]) => variavel(n, t)),
      ...[...daClasse].map(([n, t]) => ({ ...campo(n, t), snippet: `${n} = $0` })),
      palavra("nova entidade", '${1:nome} = entity("${2:minecraft:player}")', "Põe outra entidade no mundo do contrato."),
    ];
  }
  if (noWith) return [entidade(), ...condicao(tipos, bloco, script, api).filter((s) => s.nome !== "result")];
  return condicao(tipos, bloco, script, api);
}

const entidade = (): Sugestao => ({
  nome: "entity", especie: "funcao", snippet: 'entity("${1:minecraft:player}")', detalhe: "(tipo)", doc: "Cria uma entidade de mentira para o contrato.",
});

/** Os nomes que valem numa condição. */
function condicao(tipos: Map<string, string>, bloco: Bloco, script: Script, api: Api): Sugestao[] {
  const devolve = bloco.funcao?.devolve || bloco.evento?.devolve;
  return [
    ...(devolve ? [variavel("result", devolve, "o que a função devolveu")] : []),
    ...[...tipos].map(([n, t]) => variavel(n, t)),
    ...script.funcoes.filter((f) => !f.classe && !Object.values(api.eventos).some((e) => f.nome in e)).map(chamada),
    ...api.globais.filter((g) => ["vec", "tostring", "tonumber", "config"].includes(g.nome))
      .map((g): Sugestao => ({ nome: g.nome, especie: "funcao", snippet: `${g.nome}($1)`, detalhe: g.assinatura, doc: g.doc })),
    { ...variavel("math"), doc: "funções de conta: math.max(a, b)" },
  ];
}
