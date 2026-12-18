#!/usr/bin/env python3
"""Compilador da DevTools: confere um mod nativo do Starling e explica cada erro com a documentação.

Uso:
    python3 -I Tools/compilar.py <pasta_do_mod>                 # checagem rápida (segundos, sem cargo)
    python3 -I Tools/compilar.py <pasta_do_mod> --cargo         # + compilação de verdade (cargo check)
    python3 -I Tools/compilar.py <pasta_do_mod> --corrigir      # aplica as correções seguras (ex.: prelude)
    Opções do --cargo:
      --sdk PASTA   código do Starling (pasta com crates/sunrise-mod-api). Sem isso usa o link
                    .sunrise/sdk/api que já existir, ou a variável STARLING_SDK.
      --alvo PASTA  pasta de build compartilhada (CARGO_TARGET_DIR). Padrão: ~/.cache/starling-devtools/target.
                    Compartilhar é o que faz o 2º mod em diante compilar rápido: o SDK só compila uma vez
                    (a 1ª vez leva de 10 a 15 minutos).
      --avisos      mostra também os avisos (warnings) do rustc

Etapa 1, checagem rápida: só com `Documentacao/API` (não precisa do código do jogo nem do cargo).
  P  pacote: manifesto, Cargo.toml, texturas ≤ 512, JSON (regras do Tools/empacotar_smod.py) e
     componentes que o jogo recusa em itens/blocos por dados (P002)
  S  sintaxe Rust (rustfmt)
  H  hooks: nome existe? assinatura igual à documentada? repetido?
  R  Parts: o trait e cada método existem?
  I  importação: cada nome de `use mod_api::...` existe? genérico `H: XHost` sem o trait em escopo?
  A  métodos chamados no host (`host.x(..)`) e nos handles (`alvo.x(host, ..)`) existem na API?
  E  campos de evento (`event.x`) existem?
  J  restos de Java/smodStub (`Minecraft.getInstance()`, `null`, `PackType.CLIENT_RESOURCES`, `/*?*/`)
  G  estado global: `static` com Mutex/RwLock/Atomic sem hook `server_stopped` que o zere
     (o processo sobrevive à troca de mundo; ver Documentacao/Erros/06-estado-global.md)
  É uma checagem por texto, não um compilador: pega os erros mais comuns de quem não conhece a API,
  em segundos. O `--cargo` é a prova final.

Etapa 2, `--cargo`: liga o SDK, roda `cargo check` e mostra cada erro do rustc com uma dica da DevTools
(onde o método existe, o hook mais parecido, os campos do evento, a assinatura certa...).

Saída: `arquivo:linha:coluna: erro[CÓDIGO]: mensagem` e, embaixo, `  dica: ...`.
Código de saída: 0 sem erros, 1 com erros, 2 quando não deu para checar (ex.: SDK ausente).
"""
import argparse
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DEVTOOLS = AQUI.parent
API = DEVTOOLS / "Documentacao/API"
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(DEVTOOLS / "java/port"))
# peças reaproveitadas do gerador de smodStub e do empacotador
from neoforge_para_smodstub import assinaturas, campos_eventos, exportados  # noqa: E402
import empacotar_smod  # noqa: E402

ALVO_PADRAO = Path.home() / ".cache/starling-devtools/target"


# ===================================================================== índice da API (só a documentação)
class Indice:
    def __init__(self):
        sig = assinaturas()
        self.hooks = {n: s for (t, n), s in sig.items() if t == "Hooks"}
        self.parts = defaultdict(dict)
        for (t, n), s in sig.items():
            if t != "Hooks":
                self.parts[t][n] = s
        self.eventos = campos_eventos()
        self.exportados = exportados()
        self.fns = defaultdict(set)  # nome de fn -> arquivos da doc
        self.traits_host = {}  # trait de área (prelude) -> arquivo
        self.metodos_host = defaultdict(set)  # método -> traits do host
        self.campos = defaultdict(set)  # struct -> campos (todas as structs da doc)
        for f in API.rglob("*.md"):
            t = f.read_text()
            rel = str(f.relative_to(DEVTOOLS))
            for bloco in re.findall(r"```rust\n(.*?)```", t, re.S):
                for n in re.findall(r"\bfn (\w+)", bloco):
                    self.fns[n].add(rel)
                for nome, corpo in re.findall(r"pub struct (\w+)[^{;]*\{(.*?)\n\s*\}", bloco, re.S):
                    self.campos[nome] |= set(re.findall(r"^\s*pub (\w+)\s*:", corpo, re.M))
            if "/Host/" in rel:
                for m in re.finditer(r"^## `(\w+)` \((\w+)\)\n(.*?)(?=^## `|\Z)", t, re.S | re.M):
                    self.traits_host[m.group(1)] = rel
                    for n in re.findall(r"^### `(\w+)`", m.group(3), re.M):
                        self.metodos_host[n].add(m.group(1))
        for ev, campos in self.eventos.items():
            self.campos[ev] |= set(campos)
        # índice de máquina com TODA a API pública (gerado pelo gerar_api_docs.py): evita erro falso
        # para o que existe mas os .md não detalham
        self.todas = defaultdict(set)
        j = API / "indice-api.json"
        if j.is_file():
            dados = json.loads(j.read_text())
            for n, onde in dados["metodos"].items():
                self.todas[n] |= set(onde)
            for st, cs in dados["campos"].items():
                self.campos[st] |= set(cs)

    def existe(self, nome):
        return nome in self.fns or nome in self.todas

    def onde(self, nome, max_=3):
        fs = sorted(self.fns.get(nome, ())) or [
            "`" + o.split("@")[0] + "` (" + o.split("@")[1] + ", fora dos .md; veja indice-api.json)"
            for o in sorted(self.todas.get(nome, ()))]
        return ", ".join(fs[:max_]) + (" …" if len(fs) > max_ else "")

    def doc_hook(self, nome):
        return self.onde(nome, 1)


def parecidos(nome, opcoes, n=3):
    return difflib.get_close_matches(nome, list(opcoes), n=n, cutoff=0.6)


# ===================================================================== leitura do Rust
def limpar(src: str) -> str:
    """Troca comentários e o conteúdo de strings/chars por espaços (mantém linhas e colunas)."""
    out, i, n = list(src), 0, len(src)

    def apaga(a, b):
        for k in range(a, b):
            if out[k] != "\n":
                out[k] = " "

    while i < n:
        c = src[i]
        if src.startswith("//", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            apaga(i, j); i = j; continue
        if src.startswith("/*", i):
            prof, j = 1, i + 2
            while j < n and prof:
                if src.startswith("/*", j):
                    prof += 1; j += 2
                elif src.startswith("*/", j):
                    prof -= 1; j += 2
                else:
                    j += 1
            apaga(i, j); i = j; continue
        m = re.match(r'b?r(#*)"', src[i:i + 10])
        if m and (i == 0 or not (src[i - 1].isalnum() or src[i - 1] == "_")):
            fim = '"' + m.group(1)
            j = src.find(fim, i + m.end())
            j = n if j < 0 else j + len(fim)
            apaga(i + m.end(), j - len(fim)); i = j; continue
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            apaga(i + 1, j); i = j + 1; continue
        if c == "'":
            m = re.match(r"'(\\(x..|u\{[0-9a-fA-F]+\}|.)|[^\\'])'", src[i:i + 12])
            if m:
                apaga(i + 1, i + m.end() - 1); i += m.end(); continue
        i += 1
    return "".join(out)


def fecha(txt: str, i: int) -> int:
    """i aponta para `{`, `(` ou `<`; devolve o índice do fechamento correspondente."""
    par = {"{": "}", "(": ")", "<": ">", "[": "]"}[txt[i]]
    abre, prof = txt[i], 0
    for j in range(i, len(txt)):
        if txt[j] == abre:
            prof += 1
        elif txt[j] == par and not (par == ">" and txt[j - 1] == "-"):
            prof -= 1
            if prof == 0:
                return j
    return len(txt) - 1


def divide_virgula(s: str):
    partes, prof, atual = [], 0, ""
    for c in s:
        if c in "<([{":
            prof += 1
        elif c in ">)]}" and not (c == ">" and atual.endswith("-")):
            prof -= 1
        if c == "," and prof == 0:
            partes.append(atual); atual = ""
        else:
            atual += c
    if atual.strip():
        partes.append(atual)
    return [p.strip() for p in partes if p.strip()]


def norm_tipo(t: str) -> str:
    t = re.sub(r"\b(mod_api|crate)::", "", t)
    t = re.sub(r"'\w+", "'_", t)
    t = re.sub(r"\s+", "", t)
    t = re.sub(r"<'_(,'_)*>", "", t)  # tempos de vida omitidos valem o mesmo
    t = t.replace("&'_", "&")
    return t


def assinatura(sig: str):
    """'fn x(&self, a: T, b: U) -> R' -> ([tipos], retorno normalizados)."""
    a = sig.index("(")
    b = fecha(sig, a)
    params = divide_virgula(sig[a + 1:b])
    tipos = [norm_tipo(p.split(":", 1)[1]) for p in params if ":" in p]
    ret = sig[b + 1:].split("where")[0].strip()
    ret = norm_tipo(ret[2:]) if ret.startswith("->") else ""
    return tipos, ret


def linha_col(txt: str, i: int):
    return txt.count("\n", 0, i) + 1, i - txt.rfind("\n", 0, i)


# ===================================================================== diagnósticos
class Diag:
    def __init__(self, raiz: Path):
        self.raiz = raiz
        self.itens = []

    def add(self, grav, cod, arq, lin, col, msg, dica=""):
        self.itens.append((grav, cod, arq, lin, col, msg, dica))

    def mostrar(self):
        for grav, cod, arq, lin, col, msg, dica in sorted(self.itens, key=lambda x: (x[2], x[3], x[4])):
            print(f"{arq}:{lin}:{col}: {grav}[{cod}]: {msg}")
            for d in dica.split("\n") if dica else ():
                print(f"  dica: {d}")
        n = Counter(x[0] for x in self.itens)
        return n.get("erro", 0), n.get("aviso", 0)


# ===================================================================== etapa 1: checagem rápida
def checar_pacote(mod: Path, d: Diag):
    try:
        empacotar_smod.check_manifest(mod)
        for bad in ("native", "rust", "sunrise-native.json", "horizon-mixin.toml"):
            if (mod / bad).exists():
                empacotar_smod.fail(f"{bad}: caminho de entrada antigo, recusado pelo leitor")
        for rel in [f for f in empacotar_smod.walk(mod) if empacotar_smod.wanted(f)]:
            try:
                empacotar_smod.check_entry(mod, rel)
            except SystemExit as e:
                d.add("erro", "P001", rel, 1, 1, str(e).removeprefix("ERRO: "),
                      "texturas > 512 e arquivos que o mod não usa podem ir para fora de assets/ (ex.: PORT/)")
    except SystemExit as e:
        d.add("erro", "P001", "sunrise-mod.toml", 1, 1, str(e).removeprefix("ERRO: "),
              "veja Documentacao/Basicas/README.md (Manifesto)")


# Componentes que o jogo recusa numa declaração por dados (`data/<id>/sunrise/item|block/*.json`):
# só valem tipos que algum item vanilla tem por padrão. Lista dos já confirmados no jogo (log).
COMPONENTES_RECUSADOS = {
    "minecraft:dyed_color": "ParCool L8: `minecraft:dyed_color is not a known component type`",
}


def checar_componentes(mod: Path, d: Diag):
    for f in sorted(mod.glob("data/*/sunrise/*/*.json")):
        if f.parent.name not in ("item", "block"):
            continue
        try:
            comps = json.loads(f.read_text(encoding="utf-8")).get("components") or {}
        except (ValueError, AttributeError):
            continue
        for k in comps:
            if k.lstrip("!") in COMPONENTES_RECUSADOS:
                d.add("erro", "P002", str(f.relative_to(mod)), 1, 1,
                      f"componente `{k}` não é aceito numa declaração por dados",
                      f"o jogo recusa TODO o conteúdo do mod ({COMPONENTES_RECUSADOS[k.lstrip('!')]})\n"
                      "e depois para com \"requested unknown block\". Tire o componente da declaração "
                      "(cor padrão: no modelo/código). Ver Documentacao/Erros/08-conteudo-por-dados.md")


def checar_sintaxe(arq: Path, rel: str, d: Diag) -> bool:
    if not shutil.which("rustfmt"):
        return True
    r = subprocess.run(["rustfmt", "--edition", "2024", "--check", str(arq)], capture_output=True, text=True)
    erros = [b for b in r.stderr.split("\n\n") if b.lstrip().startswith("error")]
    for b in erros[:5]:
        m = re.search(r"-->\s*.*?:(\d+):(\d+)", b)
        msg = b.strip().split("\n")[0].removeprefix("error: ")
        d.add("erro", "S001", rel, int(m.group(1)) if m else 1, int(m.group(2)) if m else 1, msg,
              "o rustfmt não conseguiu ler o arquivo; corrija a sintaxe antes do resto")
    return not erros


def nomes_do_mod(textos):
    """fns, tipos e traits que o próprio mod define (não são erro quando chamados)."""
    fns, tipos = set(), set()
    for t in textos:
        fns |= set(re.findall(r"\bfn\s+(\w+)", t))
        tipos |= set(re.findall(r"\b(?:struct|enum|trait|type|union)\s+(\w+)", t))
    return fns, tipos


def usos_mod_api(txt: str):
    """(início, [caminhos]) de cada `use mod_api::...;`, com os grupos `{}` expandidos."""
    out = []
    for m in re.finditer(r"\buse\s+mod_api\s*::\s*", txt):
        fim = txt.find(";", m.end())
        corpo = re.sub(r"\s+", "", txt[m.end():fim])
        out.append((m.start(), expandir(corpo)))
    return out


def expandir(s: str):
    if "{" not in s:
        return [s]
    a = s.index("{")
    b = fecha(s, a)
    pre = s[:a]
    res = []
    for p in divide_virgula(s[a + 1:b]):
        res += [pre + x for x in expandir(p)]
    return res


def checar_imports(rel, txt, ix: Indice, d: Diag, tipos_mod):
    usados = set()
    tem_prelude = False
    for ini, caminhos in usos_mod_api(txt):
        lin, col = linha_col(txt, ini)
        for c in caminhos:
            partes = [p for p in c.split("::") if p]
            nome = partes[-1].split(" as ")[0] if partes else ""
            nome = re.sub(r"as\w+$", "", nome) if "as" in nome and nome not in ix.exportados else nome
            if partes and partes[0] == "prelude":
                tem_prelude = True
                if len(partes) > 1 and nome not in ("*", "self") and nome not in ix.traits_host:
                    d.add("erro", "I001", rel, lin, col, f"`prelude::{nome}` não existe",
                          "o prelude só tem os traits de área do host (Documentacao/API/Host/)")
                usados.add(nome)
                continue
            if len(partes) > 1 or nome in ("*", "self", ""):
                continue  # caminho de submódulo: o cargo confere
            usados.add(nome)
            if nome not in ix.exportados:
                sug = parecidos(nome, ix.exportados)
                d.add("erro", "I001", rel, lin, col, f"`mod_api::{nome}` não existe nesta versão",
                      (f"você quis dizer {', '.join('`'+s+'`' for s in sug)}?\n" if sug else "")
                      + "lista completa: Documentacao/API/nomes-exportados.md")
    for m in re.finditer(r"\bmod_api::(\w+)\b(?!\s*::)", txt):
        nome = m.group(1)
        if nome not in ix.exportados and nome not in ("prelude", "sunrise_mod"):
            lin, col = linha_col(txt, m.start())
            d.add("erro", "I001", rel, lin, col, f"`mod_api::{nome}` não existe nesta versão",
                  "lista completa: Documentacao/API/nomes-exportados.md")
    return tem_prelude, usados


def params_host(txt: str):
    """Nomes de variáveis do tipo host/contexto/registrador (parâmetros e genéricos `H: ...Host`)."""
    nomes = set()
    genericos = set(re.findall(r"\b([A-Z]\w*)\s*:\s*(?:\?Sized\s*\+\s*)?\w*Host\b", txt))
    for m in re.finditer(r"\b(\w+)\s*:\s*&\s*(?:'\w+\s+)?(?:mut\s+)?(?:dyn\s+)?([\w:]+)", txt):
        tipo = m.group(2).rsplit("::", 1)[-1]
        if tipo.endswith(("Host", "Context", "Registrar")) or tipo in genericos:
            nomes.add(m.group(1))
    return nomes - {"self", "_"}


def checar_hooks(rel, txt, ix: Indice, d: Diag):
    for m in re.finditer(r"\bimpl\s+(?:mod_api::)?(\w+)\s+for\s+\w+[^{]*\{", txt):
        trait = m.group(1)
        if trait == "Hooks":
            conhecidos, ondef = ix.hooks, "Documentacao/API/Hooks/"
        elif trait.endswith("Part"):
            if trait not in ix.parts:
                if trait not in ix.exportados:
                    lin, col = linha_col(txt, m.start(1))
                    sug = parecidos(trait, ix.parts)
                    d.add("erro", "R001", rel, lin, col, f"a Part `{trait}` não existe",
                          f"Parts que existem: {', '.join(sug or sorted(ix.parts)[:8])} (Documentacao/API/Parts/)")
                continue
            conhecidos, ondef = ix.parts[trait], f"Documentacao/API/Parts/{trait}*.md"
        else:
            continue
        a = m.end() - 1
        b = fecha(txt, a)
        corpo = txt[a + 1:b]
        prof = 0
        vistos = set()
        for f in re.finditer(r"\bfn\s+(\w+)\s*(?:<[^>(]*>)?\s*\(", corpo):
            # só as fns diretas do impl (profundidade 0)
            antes = corpo[:f.start()]
            prof = antes.count("{") - antes.count("}")
            if prof != 0:
                continue
            nome = f.group(1)
            lin, col = linha_col(txt, a + 1 + f.start(1))
            if nome in vistos:
                d.add("erro", "H003", rel, lin, col, f"`{nome}` aparece duas vezes no mesmo `impl {trait}`",
                      "junte os dois corpos num só método")
                continue
            vistos.add(nome)
            if nome not in conhecidos:
                sug = parecidos(nome, conhecidos)
                cod = "H001" if trait == "Hooks" else "R002"
                d.add("erro", cod, rel, lin, col, f"`{nome}` não é método de `{trait}`",
                      (f"você quis dizer {', '.join('`'+s+'`' for s in sug)}?\n" if sug else "")
                      + f"procure em {ondef}")
                continue
            ini = a + 1 + f.end() - 1
            fim_par = fecha(txt, ini)
            resto = txt[fim_par + 1:]
            k = min([x for x in (resto.find("{"), resto.find(";")) if x >= 0] or [0])
            sig_mod = "fn x" + txt[ini:fim_par + 1] + resto[:k]
            sig_doc = conhecidos[nome]
            try:
                t_mod, r_mod = assinatura(sig_mod)
                t_doc, r_doc = assinatura(sig_doc)
            except ValueError:
                continue
            if t_mod != t_doc or r_mod != r_doc:
                cod = "H002" if trait == "Hooks" else "R003"
                onde = ix.doc_hook(nome) if trait == "Hooks" else ondef
                d.add("erro", cod, rel, lin, col, f"assinatura de `{nome}` diferente da documentada",
                      f"esperado: {sig_doc}\n(fonte: {onde}; os nomes dos parâmetros podem mudar, os tipos não)")
            # campos do evento usados no corpo do hook
            evs = [(p.split(":", 1)[0].strip(), re.sub(r"[&\s]|mut\b|<.*|dyn\b", "", p.split(":", 1)[1]))
                   for p in divide_virgula(sig_mod[sig_mod.index("(") + 1:sig_mod.rindex(")")]) if ":" in p]
            if trait == "Hooks":
                bi = resto.find("{")
                if bi >= 0:
                    corpo_fn_ini = fim_par + 1 + bi
                    corpo_fn = txt[corpo_fn_ini:fecha(txt, corpo_fn_ini) + 1]
                    checar_campos(rel, txt, corpo_fn_ini, corpo_fn, evs, ix, d)


def checar_campos(rel, txt, base, corpo, params, ix: Indice, d: Diag):
    for nome, tipo in params:
        tipo = tipo.rsplit("::", 1)[-1]
        if nome in ("_", "self") or tipo not in ix.eventos:
            continue
        campos = ix.campos[tipo]
        # um nível abaixo: `event.render.x`, quando o campo é uma struct conhecida (ex.: HandRender)
        for m in re.finditer(r"\b" + re.escape(nome) + r"\s*\.\s*(\w+)\s*\.\s*(\w+)\b(\s*\()?", corpo):
            sub = re.sub(r"[&\s]|mut\b|<.*|dyn\b|'\w+", "", ix.eventos[tipo].get(m.group(1), "")).rsplit("::", 1)[-1]
            if m.group(3) or sub not in ix.campos or m.group(2) in ix.campos[sub]:
                continue
            lin, col = linha_col(txt, base + m.start(2))
            sug = parecidos(m.group(2), ix.campos[sub])
            d.add("erro", "E001", rel, lin, col, f"`{sub}` (`{nome}.{m.group(1)}`) não tem o campo `{m.group(2)}`",
                  (f"você quis dizer {', '.join('`'+x+'`' for x in sug)}?\n" if sug else "")
                  + f"campos de `{sub}`: {', '.join(sorted(ix.campos[sub]))}")
        for m in re.finditer(r"\b" + re.escape(nome) + r"\s*\.\s*(\w+)\b(\s*\()?", corpo):
            campo, chamada = m.group(1), m.group(2)
            if campo in campos or campo.isdigit() or (chamada and ix.existe(campo)):
                continue
            lin, col = linha_col(txt, base + m.start(1))
            if chamada:
                if not ix.existe(campo):
                    d.add("erro", "E001", rel, lin, col, f"`{tipo}` não tem o método `{campo}`",
                          f"campos de `{tipo}`: {', '.join(sorted(campos)) or '(nenhum)'}\n"
                          "eventos expõem campos, não getters do Java (`event.player`, não `event.getPlayer()`)")
                continue
            sug = parecidos(campo, campos)
            d.add("erro", "E001", rel, lin, col, f"`{tipo}` não tem o campo `{campo}`",
                  (f"você quis dizer {', '.join('`'+s+'`' for s in sug)}?\n" if sug else "")
                  + f"campos de `{tipo}`: {', '.join(sorted(campos)) or '(nenhum)'}")


def checar_chamadas(rel, txt, ix: Indice, d: Diag, fns_mod, tem_prelude, usados):
    hosts = params_host(txt)
    if not hosts:
        return False
    rx_host = "|".join(map(re.escape, sorted(hosts)))
    # host.metodo(...)
    for m in re.finditer(r"\b(" + rx_host + r")\s*\.\s*(\w+)\s*(?:::<[^>]*>)?\s*\(", txt):
        met = m.group(2)
        lin, col = linha_col(txt, m.start(2))
        if ix.existe(met) or met in fns_mod:
            continue
        sug = parecidos(met, ix.fns)
        d.add("erro", "A001", rel, lin, col, f"o host não tem o método `{met}`",
              (f"parecidos: {', '.join('`'+s+'` ('+ix.onde(s, 1)+')' for s in sug)}\n" if sug else "")
              + "métodos do host: Documentacao/API/Host/; de um objeto: Documentacao/API/Handles/")
    # alvo.metodo(host, ...)
    for m in re.finditer(r"\.\s*(\w+)\s*\(\s*(?:&\s*)?(?:mut\s+)?\*?\s*(" + rx_host + r")\b(?!\s*\.)", txt):
        met = m.group(1)
        if ix.existe(met) or met in fns_mod or met in STD:
            continue
        lin, col = linha_col(txt, m.start(1))
        sug = parecidos(met, ix.fns)
        d.add("erro", "A002", rel, lin, col, f"`{met}(host, ..)` não existe em nenhum handle da API",
              (f"parecidos: {', '.join('`'+s+'` ('+ix.onde(s, 1)+')' for s in sug)}\n" if sug else "")
              + "veja os métodos do tipo em Documentacao/API/Handles/<Tipo>.md")
    # genérico `H: XHost` sem o trait em escopo: aí o prelude é obrigatório
    # (com `&dyn ClientHost`/`&mut dyn ServerHost` os métodos das supertraits já valem sem importar)
    for g, tr in re.findall(r"\b([A-Z]\w*)\s*:\s*(?:\?Sized\s*\+\s*)?(\w+Host)\b", txt):
        if tr in ix.traits_host and not tem_prelude and tr not in usados:
            m = re.search(r"\b" + g + r"\s*:\s*(?:\?Sized\s*\+\s*)?" + tr, txt)
            lin, col = linha_col(txt, m.start())
            d.add("erro", "I002", rel, lin, col, f"o trait `{tr}` não está em escopo",
                  "ponha `use mod_api::prelude::*;` no topo do arquivo (o --corrigir faz isso)")
            return True
    return False


# métodos comuns da biblioteca padrão: uma variável local com o mesmo nome do host (`h`) não é o host
STD = set("""then_some then map map_or map_or_else and_then or_else unwrap_or unwrap_or_else ok_or ok_or_else
filter get get_mut insert remove contains contains_key push extend entry or_insert or_insert_with max min clamp
atan2 powf powi hypot copysign mul_add min_by max_by rem_euclid div_euclid eq ne cmp partial_cmp lt le gt ge
saturating_sub saturating_add wrapping_add checked_sub checked_add send call retain position find any all
zip chain take skip fold for_each set replace swap with lerp""".split())


JAVA = [
    (r"\bMinecraft\s*\.\s*getInstance\s*\(", "J001", "`Minecraft.getInstance()` é Java",
     "cliente: o host do hook já é o jogo; jogador local: `host.local_player()`"),
    (r"\bnull\b", "J001", "`null` é Java", "use `Option` (`None` / `Some(x)`)"),
    (r"\binstanceof\b", "J001", "`instanceof` é Java", "converta o handle: `host.living(e)`, `l.player(host)`…"),
    (r"\bnew\s+[A-Z]\w*\s*[(<]", "J001", "`new Classe(..)` é Java", "Rust: `Tipo::new(..)` ou literal `Tipo { .. }`"),
    (r"(?<![\w:])[A-Z][A-Za-z0-9]+\s*\.\s*[A-Z][A-Z0-9_]{2,}\b", "J001", "acesso estático com `.` é Java",
     "Rust usa `::` (`PackType::ClientResources`); confira o nome na doc"),
    (r"\.\s*(get|set|is)[A-Z]\w*\s*\(", "J002", "método no estilo Java (camelCase)",
     "a API do Starling é snake_case e quase sem getters: `e.position(host)`, `event.player`"),
]


def checar_java(rel, txt, cru, d: Diag):
    for rx, cod, msg, dica in JAVA:
        for m in re.finditer(rx, txt):
            lin, col = linha_col(txt, m.start())
            d.add("erro" if cod == "J001" else "aviso", cod, rel, lin, col, msg, dica)
    n = cru.count("/*?")
    if n:
        lin, col = linha_col(cru, cru.find("/*?"))
        d.add("aviso", "J003", rel, lin, col, f"{n} trecho(s) do smodStub marcados `/*?*/` (não traduzidos)",
              "reescreva cada um; o Java original está no comentário acima do bloco")
    for m in re.finditer(r"TODO\(port\)", cru):
        lin, col = linha_col(cru, m.start())
        d.add("aviso", "J004", rel, lin, col, "TODO(port) do smodStub ainda aberto", "")


# `static X: Mutex<..>`, `static X: AtomicBool`, `static X: RwLock<..>` (também dentro de funções).
RX_STATIC_ESTADO = re.compile(r"\bstatic\s+(?:mut\s+)?([A-Z_][A-Z0-9_]*)\s*:\s*(?:[\w:]+::)?"
                              r"(Mutex|RwLock|Atomic\w+|RefCell|Cell)\b")
# Comentário que declara o static como do processo, não do mundo (semente de RNG, cache do cliente...).
MARCA_PROCESSO = "devtools: processo"


def checar_estado_global(limpos, crus, mod: Path, d: Diag):
    """G001: estado estático sem `server_stopped`. G002: o static não é citado no arquivo do reset."""
    estaticos = []
    for a, txt in limpos.items():
        linhas_cru = crus[a].splitlines()
        for m in RX_STATIC_ESTADO.finditer(txt):
            lin, col = linha_col(txt, m.start())
            vizinhas = "\n".join(linhas_cru[max(0, lin - 3):lin])
            if MARCA_PROCESSO in vizinhas:
                continue
            estaticos.append((a, lin, col, m.group(1), m.group(2)))
    if not estaticos:
        return
    tem_stop = any(re.search(r"\bfn\s+server_stopped\s*\(", t) for t in limpos.values())
    for a, lin, col, nome, tipo in estaticos:
        rel = str(a.relative_to(mod))
        if not tem_stop:
            d.add("aviso", "G001", rel, lin, col,
                  f"estado global `{nome}` ({tipo}) e o mod não tem hook `server_stopped`",
                  "o processo sobrevive à troca de mundo: zere este static no `server_stopped`\n"
                  "(flags de \"já carreguei\" voltam a false; grave o save no `server_stopping`)\n"
                  f"se for mesmo do processo (RNG, cache do cliente), marque com `// {MARCA_PROCESSO}`\n"
                  "ver Documentacao/Erros/06-estado-global.md e a skill Erros/EstadoGlobal.skill")
            continue
        # Com server_stopped: o nome precisa aparecer fora da própria declaração no mesmo arquivo
        # (uma função de reset) — heurística, só aviso.
        txt = limpos[a]
        usos = len(re.findall(rf"\b{nome}\b", txt))
        tem_reset = re.search(r"\bfn\s+(reset\w*|limpar\w*|clear\w*|on_server_stopped|server_stopped)\s*\(", txt)
        if usos >= 1 and not tem_reset:
            d.add("aviso", "G002", rel, lin, col,
                  f"estado global `{nome}` ({tipo}) sem função de reset neste arquivo",
                  "crie `pub fn reset()` aqui e chame do `server_stopped` (ou marque "
                  f"`// {MARCA_PROCESSO}` se não for dado de mundo)")


def checagem_rapida(mod: Path, ix: Indice, corrigir: bool) -> Diag:
    d = Diag(mod)
    checar_pacote(mod, d)
    checar_componentes(mod, d)
    arqs = sorted((mod / "src").rglob("*.rs")) if (mod / "src").is_dir() else []
    crus = {a: a.read_text(encoding="utf-8", errors="replace") for a in arqs}
    limpos = {a: limpar(t) for a, t in crus.items()}
    fns_mod, tipos_mod = nomes_do_mod(limpos.values())
    for a in arqs:
        rel = str(a.relative_to(mod))
        if not checar_sintaxe(a, rel, d):
            continue
        txt = limpos[a]
        tem_prelude, usados = checar_imports(rel, txt, ix, d, tipos_mod)
        checar_hooks(rel, txt, ix, d)
        falta = checar_chamadas(rel, txt, ix, d, fns_mod, tem_prelude, usados)
        checar_java(rel, txt, crus[a], d)
        if falta and corrigir:
            por_prelude(a, crus[a])
            d.itens = [x for x in d.itens if not (x[1] == "I002" and x[2] == rel)]
            print(f"corrigido: {rel}: `use mod_api::prelude::*;` adicionado")
    checar_estado_global(limpos, crus, mod, d)
    return d


def por_prelude(arq: Path, cru: str):
    linhas = cru.split("\n")
    k = next((i for i, l in enumerate(linhas) if l.startswith("use ")), None)
    if k is None:
        k = next((i + 1 for i, l in enumerate(linhas) if l.startswith("//!")), 0)
        while k < len(linhas) and linhas[k].startswith("//!"):
            k += 1
    linhas.insert(k, "use mod_api::prelude::*;")
    arq.write_text("\n".join(linhas))


# ===================================================================== etapa 2: cargo check
def preparar_sdk(mod: Path, sdk: str | None) -> Path | None:
    link = mod / ".sunrise/sdk/api"
    origem = Path(sdk).expanduser().resolve() if sdk else (
        Path(os.environ["STARLING_SDK"]).expanduser().resolve() if os.environ.get("STARLING_SDK") else None)
    if origem:
        if not (origem / "crates/sunrise-mod-api/Cargo.toml").is_file():
            print(f"--sdk {origem}: não tem crates/sunrise-mod-api/Cargo.toml")
            return None
        if link.is_symlink() and link.resolve() != origem:
            link.unlink()
        if not link.exists():
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(origem, target_is_directory=True)
            print(f"SDK ligado: {link} -> {origem}")
        gi = mod / ".gitignore"
        if gi.is_file() and ".sunrise" not in gi.read_text():
            gi.write_text(gi.read_text() + ".sunrise/\n")
    if (link / "crates/sunrise-mod-api/Cargo.toml").is_file():
        return link
    return None


def dica_rustc(msg: dict, ix: Indice) -> str:
    cod = (msg.get("code") or {}).get("code") or ""
    texto = msg.get("message", "")
    filhos = " ".join(c.get("message", "") for c in msg.get("children", []))
    nome = (re.findall(r"`([\w:]+)`", texto) or [""])[0].rsplit("::", 1)[-1]
    if cod == "E0599":
        if "in scope" in filhos or "in scope" in texto:
            return "falta o trait em escopo: ponha `use mod_api::prelude::*;` (ou rode com --corrigir)"
        if ix.existe(nome):
            return f"`{nome}` existe em: {ix.onde(nome)} (confira o tipo do receptor)"
        sug = parecidos(nome, ix.fns)
        return (f"parecidos: {', '.join('`'+s+'` ('+ix.onde(s, 1)+')' for s in sug)}" if sug
                else "não existe na API; veja Documentacao/API/Handles/ e Host/")
    if cod == "E0407":
        sug = parecidos(nome, ix.hooks)
        return (f"hooks parecidos: {', '.join(sug)}" if sug else "") + " (Documentacao/API/Hooks/)"
    if cod in ("E0432", "E0433", "E0412", "E0425", "E0422", "E0531", "E0405"):
        if nome in ix.exportados:
            return f"`{nome}` existe: importe com `use mod_api::{nome};`"
        sug = parecidos(nome, ix.exportados)
        return (f"nomes parecidos em mod_api: {', '.join(sug)}" if sug else "") + \
            " (Documentacao/API/nomes-exportados.md)"
    if cod in ("E0609", "E0560", "E0026", "E0063"):
        tipo = (re.findall(r"`([\w:<>', &]+)`", texto) or ["", ""])[-1]
        tipo = re.sub(r"<.*|&|\s|mut", "", tipo).rsplit("::", 1)[-1]
        if tipo in ix.campos:
            return f"campos de `{tipo}`: {', '.join(sorted(ix.campos[tipo]))}"
    if cod in ("E0050", "E0053", "E0186", "E0185"):
        m = re.search(r"method `(\w+)`", texto)
        if m and m.group(1) in ix.hooks:
            return f"assinatura documentada: {ix.hooks[m.group(1)]}"
    return ""


def cargo_check(mod: Path, alvo: Path, ix: Indice, avisos: bool) -> int:
    if not shutil.which("cargo"):
        print("cargo não encontrado: instale o Rust (rustup) para compilar")
        return 2
    alvo.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, CARGO_TARGET_DIR=str(alvo))
    print(f"cargo check (build em {alvo}; a 1ª vez compila o SDK, de 10 a 15 min)...", flush=True)
    p = subprocess.Popen(["cargo", "check", "--message-format=json"], cwd=mod, env=env,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    erros, n_avisos, por_cod, vistos = 0, 0, Counter(), set()
    for linha in p.stdout:
        try:
            j = json.loads(linha)
        except ValueError:
            continue
        if j.get("reason") != "compiler-message":
            continue
        msg = j["message"]
        spans = [s for s in msg.get("spans", []) if s.get("is_primary")]
        if spans and Path(spans[0]["file_name"]).is_absolute():
            continue  # erro dentro do SDK, não do mod
        nivel = msg.get("level")
        chave = msg.get("rendered")
        if chave in vistos:
            continue
        vistos.add(chave)
        if nivel == "error":
            if msg.get("message", "").startswith(("aborting due to", "could not compile")):
                continue
            erros += 1
            por_cod[(msg.get("code") or {}).get("code") or "-"] += 1
        elif nivel == "warning":
            n_avisos += 1
            if not avisos:
                continue
        else:
            continue
        print(msg.get("rendered", "").rstrip())
        dica = dica_rustc(msg, ix)
        if dica:
            print(f"  dica DevTools: {dica.strip()}")
        print()
    err = p.stderr.read()
    p.wait()
    if p.returncode != 0 and erros == 0:
        print(err[-3000:])
        return 2
    resumo = ", ".join(f"{c} ×{n}" for c, n in por_cod.most_common())
    print(f"cargo check: {erros} erro(s), {n_avisos} aviso(s)" + (f"  [{resumo}]" if resumo else ""))
    if erros:
        print("explicação de cada código: rustc --explain <CÓDIGO>")
    return 1 if erros else 0


# ===================================================================== main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mod", type=Path)
    ap.add_argument("--cargo", action="store_true", help="roda também o cargo check")
    ap.add_argument("--sdk", help="código do Starling (pasta com crates/sunrise-mod-api)")
    ap.add_argument("--alvo", type=Path, default=Path(os.environ.get("CARGO_TARGET_DIR", ALVO_PADRAO)))
    ap.add_argument("--corrigir", action="store_true", help="aplica correções seguras (prelude)")
    ap.add_argument("--avisos", action="store_true", help="mostra os avisos do rustc")
    a = ap.parse_args()
    mod = a.mod.resolve()
    if not (mod / "sunrise-mod.toml").is_file():
        sys.exit(f"{mod}: não é um mod do Starling (falta sunrise-mod.toml)")
    ix = Indice()
    print(f"== checagem rápida ({len(ix.hooks)} hooks, {len(ix.fns)} funções da API na doc)")
    d = checagem_rapida(mod, ix, a.corrigir)
    erros, avisos = d.mostrar()
    print(f"checagem rápida: {erros} erro(s), {avisos} aviso(s)")
    if not a.cargo:
        if not erros:
            print("próximo passo: --cargo (compilação de verdade)")
        sys.exit(1 if erros else 0)
    print()
    print("== compilação (cargo check)")
    if not preparar_sdk(mod, a.sdk):
        print("SDK não encontrado. Opções:\n"
              "  1. `cargo sunrise-mod check` (baixa o SDK em .sunrise/sdk/ sozinho), depois rode de novo;\n"
              "  2. --sdk <pasta do código do Starling> (ou a variável STARLING_SDK).")
        sys.exit(2)
    r = cargo_check(mod, a.alvo, ix, a.avisos)
    sys.exit(max(r, 1 if erros else 0))


if __name__ == "__main__":
    main()
