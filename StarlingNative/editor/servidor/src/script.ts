// O que um script Lua declara: funções, classes, vars. Leitura por linhas, sem precisar compilar,
// porque o arquivo está sempre pela metade enquanto a pessoa digita.

export interface Funcao {
  nome: string;
  classe?: string;
  /** Sem o `self` dos métodos. */
  params: [nome: string, tipo: string][];
  devolve: string;
  linha: number;
}

export interface Script {
  funcoes: Funcao[];
  /** classe -> campos (nome -> tipo) */
  classes: Map<string, Map<string, string>>;
  /** mob.vars: nome -> tipo ("" se o script não usa tipos) */
  vars: Map<string, string>;
}

const FUNCAO = /^\s*(?:local\s+)?function\s+(\w+)\s*\(([^)]*)\)\s*(?::\s*([\w.{}]+))?/;

/** Tira comentários e o conteúdo dos textos, mantendo o tamanho de cada linha. */
export function semTextos(linha: string): string {
  return linha
    .replace(/"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'/g, (t) => t[0] + " ".repeat(t.length - 2) + t[0])
    .replace(/--.*$/, "");
}

function lerParams(texto: string): [string, string][] {
  return texto
    .split(",")
    .map((p) => p.trim())
    .filter(Boolean)
    .map((p) => {
      const [nome, tipo = ""] = p.split(":").map((x) => x.trim());
      return [nome, tipo];
    });
}

/** As entradas de `vars = { ... }`. Uma lista dentro dela também tem chaves e vírgulas. */
function entradasDeVars(fonte: string): string[] {
  const inicio = /^vars\s*=\s*\{/m.exec(fonte);
  const entradas = [""];
  if (!inicio) return entradas;
  let fundo = 0;
  for (const c of fonte.slice(inicio.index + inicio[0].length)) {
    if (c === "{") fundo++;
    else if (c === "}" && fundo-- === 0) break;
    if (/[,;]/.test(c) && fundo === 0) entradas.push("");
    else entradas[entradas.length - 1] += c;
  }
  return entradas;
}

export function lerScript(fonte: string): Script {
  const script: Script = { funcoes: [], classes: new Map(), vars: new Map() };
  const linhas = fonte.split(/\r?\n/).map(semTextos);
  let classe: string | undefined;
  linhas.forEach((linha, n) => {
    const abre = /^class\s+(\w+)/.exec(linha);
    if (abre) {
      classe = abre[1];
      script.classes.set(classe, new Map());
      return;
    }
    // O `end` da classe fica na coluna 0, assim como tudo o que vem depois dela.
    if (classe && /^\S/.test(linha)) classe = undefined;
    const f = FUNCAO.exec(linha);
    if (f) {
      const params = lerParams(f[2]).filter(([nome]) => !(classe && nome === "self"));
      script.funcoes.push({ nome: f[1], classe, params, devolve: f[3] ?? "", linha: n });
      return;
    }
    const campo = classe && /^\s+(\w+)\s*:\s*([\w.{}]+)\s*=/.exec(linha);
    if (campo) script.classes.get(classe!)!.set(campo[1], campo[2]);
  });
  for (const entrada of entradasDeVars(linhas.join("\n"))) {
    const v = /^\s*(\w+)\s*(?::\s*([\w.{}]+)\s*)?=/.exec(entrada);
    if (v) script.vars.set(v[1], v[2] ?? "");
  }
  return script;
}

/** Tipos das variáveis que valem na linha `n`: parâmetros e `local` da função em volta, e constantes do topo. */
export function variaveis(fonte: string, n: number): Map<string, string> {
  const tipos = new Map<string, string>();
  let classe: string | undefined;
  const linhas = fonte.split(/\r?\n/).slice(0, n + 1).map(semTextos);
  const topo = new Map<string, string>();
  for (const linha of linhas) {
    const abre = /^class\s+(\w+)/.exec(linha);
    if (abre) classe = abre[1];
    else if (classe && /^\S/.test(linha)) classe = undefined;
    const f = FUNCAO.exec(linha);
    if (f) {
      tipos.clear();
      for (const [nome, tipo] of lerParams(f[2])) tipos.set(nome, nome === "self" && classe ? classe : tipo);
      continue;
    }
    const local = /^(\s*)local\s+(\w+)\s*(?::\s*([\w.{}]+)\s*)?=/.exec(linha);
    if (local) (local[1] ? tipos : topo).set(local[2], local[3] ?? (/=\s*\{/.test(linha) ? "{}" : ""));
    // lista:map(function(item, i) ... end): os parâmetros valem dali em diante.
    for (const f of linha.matchAll(/\bfunction\s*\(([^)]*)\)/g)) for (const [nome, tipo] of lerParams(f[1])) tipos.set(nome, tipo);
    const laco = /\bfor\s+\w+\s*,\s*(\w+)\s+in\s+ipairs\s*\(\s*(\w+)?(\s*\))?/.exec(linha);
    if (laco) {
      // Uma lista declarada `{number}` diz o tipo do item; a do :nearby() é de entidades.
      const lista = laco[3] ? (tipos.get(laco[2]) ?? topo.get(laco[2]) ?? "") : "";
      tipos.set(laco[1], /^\{.*\}$/.test(lista) ? lista.slice(1, -1) : "entity");
    }
  }
  return new Map([...topo, ...tipos]);
}
