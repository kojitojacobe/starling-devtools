"""Busca na API do Starling direto nos crates (DevTools/crates/<versão>/): a resposta definitiva.

Uso (de qualquer pasta):
    python3 -I DevTools/Tools/buscar_api.py tell                 # método, hook, tipo ou função com esse nome
    python3 -I DevTools/Tools/buscar_api.py PlayerRef::tell       # só o método desse tipo
    python3 -I DevTools/Tools/buscar_api.py setting_changed       # hook: assinatura do impl Hooks + struct do evento
    python3 -I DevTools/Tools/buscar_api.py SettingSpec           # struct/enum/trait: definição e comentário
    python3 -I DevTools/Tools/buscar_api.py --metodos PlayerRef   # lista os métodos de um handle
    python3 -I DevTools/Tools/buscar_api.py --texto "food level"  # procura nos comentários oficiais
    python3 -I DevTools/Tools/buscar_api.py --versao 12.05 tell   # outra pasta de crates/

Mostra o comentário oficial, a assinatura (sem o corpo) e arquivo:linha. Sem nada achado,
a API não existe nessa versão (confira a grafia com --texto).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CRATES = Path(__file__).resolve().parents[1] / "crates"
GERADO_HOST = "gerado/mod_api_generated_host.rs"  # métodos dos handles (PlayerRef::tell...)
GERADO_HOOKS = "gerado/mod_api_generated.rs"  # trait Hooks, Parts e structs de evento
FONTES = ("sunrise-mod-vocab/src", "sunrise-mod-api/src", "sunrise-mod-api-macros/src",
          "sunrise-mod-runtime/src", "sunrise-core/src")
ITEM_RE = re.compile(r"^\s*pub\s+(?:const\s+)?(struct|enum|trait|type|const|fn|static|mod)\s+([A-Za-z_][A-Za-z0-9_]*)")


def versao_padrao() -> Path:
    pastas = sorted(p for p in CRATES.glob("starling-*") if p.is_dir())
    if not pastas:
        sys.exit(f"nenhuma versão em {CRATES}; rode Tools/atualizar_crates.py")
    return pastas[-1]


def limpar(assinatura: str) -> str:
    """Tira o corpo `{ ... }` e os espaços que o gerador põe entre os tokens."""
    corpo = assinatura.find("{")
    if corpo != -1:
        assinatura = assinatura[:corpo]
    s = re.sub(r"\s+", " ", assinatura).strip()
    for a, b in ((" (", "("), ("( ", "("), (" )", ")"), (" ,", ","), (" :", ":"), ("& ", "&"),
                 (" <", "<"), ("< ", "<"), (" >", ">"), ("& 'a", "&'a"), (":: ", "::"), (" ::", "::")):
        s = s.replace(a, b)
    s = s.replace("->", " -> ").replace("  ", " ")
    return s.rstrip(" ;") + ";"


def comentario(linhas: list[str], i: int) -> list[str]:
    """As linhas `///` logo acima da linha i."""
    doc = []
    j = i - 1
    while j >= 0 and linhas[j].lstrip().startswith(("///", "#[")):
        if linhas[j].lstrip().startswith("///"):
            doc.append(linhas[j].strip()[3:].strip())
        j -= 1
    return list(reversed(doc))


def ler(base: Path, rel: str) -> list[str]:
    try:
        return (base / rel).read_text(encoding="utf-8").split("\n")
    except FileNotFoundError:
        return []


def tipo_de_cada_linha(linhas: list[str]) -> list[str]:
    """Para cada linha, o `impl X` em que ela está (o gerado não aninha impls)."""
    atual, out = "", []
    for l in linhas:
        m = re.match(r"^impl(?:<[^>]*>)?\s+([A-Za-z0-9_]+)", l)
        if m:
            atual = m.group(1)
        elif re.match(r"^pub trait ([A-Za-z0-9_]+)", l):
            atual = re.match(r"^pub trait ([A-Za-z0-9_]+)", l).group(1)
        out.append(atual)
    return out


def mostrar(onde: str, titulo: str, doc: list[str], codigo: str) -> None:
    print(f"== {titulo}   ({onde})")
    for d in doc:
        print(f"   /// {d}")
    print(f"   {codigo}\n")


IMPL_RE = re.compile(r"^\s*impl(?:<[^>]*>)?\s+(?:[A-Za-z0-9_]+\s+for\s+)?([A-Za-z0-9_]+)")


def metodos_escritos(base: Path, tipo: str, nome: str | None = None):
    """(arquivo, linha, linhas, nome) dos `pub fn` dentro de `impl Tipo` nos fontes."""
    for f in FONTES:
        for p in sorted((base / f).rglob("*.rs")):
            linhas = p.read_text(encoding="utf-8").split("\n")
            atual, nivel_impl, nivel = None, 0, 0
            for i, l in enumerate(linhas):
                m = IMPL_RE.match(l)
                if m and "{" in l and not l.strip().startswith("//"):
                    atual, nivel_impl = m.group(1), nivel
                if atual == tipo:
                    f2 = re.match(r"^\s*pub(?:\(crate\))?\s+(?:const\s+)?fn ([a-z0-9_]+)\s*[<(]", l)
                    if f2 and (nome is None or f2.group(1) == nome):
                        yield p, i, linhas, f2.group(1)
                nivel += l.count("{") - l.count("}")
                if atual and nivel <= nivel_impl:
                    atual = None


def metodos(base: Path, nome: str, tipo: str | None) -> int:
    achados = 0
    linhas = ler(base, GERADO_HOST)
    tipos = tipo_de_cada_linha(linhas)
    padrao = re.compile(rf"^pub fn {re.escape(nome)}\s*\(")
    for i, l in enumerate(linhas):
        if padrao.match(l) and (tipo is None or tipos[i] == tipo):
            mostrar(f"{GERADO_HOST}:{i + 1}", f"{tipos[i]}::{nome}", comentario(linhas, i), limpar(l))
            achados += 1
    if tipo and not achados:
        for p, i, linhas, _ in metodos_escritos(base, tipo, nome):
            fim = i
            while fim < len(linhas) - 1 and "{" not in linhas[fim] and ";" not in linhas[fim]:
                fim += 1
            mostrar(f"{p.relative_to(base)}:{i + 1}", f"{tipo}::{nome}", comentario(linhas, i),
                    limpar(" ".join(linhas[i:fim + 1])))
            achados += 1
    return achados


def hooks(base: Path, nome: str, tipo: str | None) -> int:
    achados = 0
    linhas = ler(base, GERADO_HOOKS)
    tipos = tipo_de_cada_linha(linhas)
    padrao = re.compile(rf"^fn {re.escape(nome)}\s*\(&self")
    for i, l in enumerate(linhas):
        if padrao.match(l) and (tipo is None or tipos[i] == tipo):
            mostrar(f"{GERADO_HOOKS}:{i + 1}", f"hook {tipos[i]}::{nome}", comentario(linhas, i), limpar(l))
            achados += 1
            evento = re.search(r"event: &mut ([A-Za-z0-9_]+)", l)
            if evento:
                achados += estrutura(base, evento.group(1), so_gerado=True)
    if achados:
        decl = base / "sunrise-mod-vocab/src/hooks" / f"{nome}.rs"
        if decl.exists():
            texto = decl.read_text(encoding="utf-8")
            attrs = re.search(r"#\[hook\((.*?)\)\]", texto, re.S)
            if attrs:
                campos = ", ".join(x.strip().rstrip(",") for x in attrs.group(1).split("\n") if x.strip())
                print(f"   declaração: {decl.relative_to(base)}\n   #[hook({campos})]\n")
    return achados


def bloco(linhas: list[str], i: int, limite: int = 60) -> str:
    """A definição a partir da linha i até fechar as chaves (ou `;`), no máximo `limite` linhas."""
    out, nivel = [], 0
    for l in linhas[i:i + limite]:
        out.append(l.rstrip())
        nivel += l.count("{") - l.count("}")
        if nivel <= 0 and (l.rstrip().endswith((";", "}")) or "{" in l and nivel == 0):
            break
    if len(out) == limite:
        out.append("    // ... (continua no arquivo)")
    return "\n   ".join(out)


def estrutura(base: Path, nome: str, so_gerado: bool = False) -> int:
    achados = 0
    arquivos = [GERADO_HOOKS, GERADO_HOST]
    if not so_gerado:
        arquivos += sorted(str(p.relative_to(base)) for f in FONTES for p in (base / f).rglob("*.rs"))
    for rel in arquivos:
        linhas = ler(base, rel)
        for i, l in enumerate(linhas):
            m = ITEM_RE.match(l)
            if m and m.group(2) == nome and m.group(1) != "fn":
                mostrar(f"{rel}:{i + 1}", f"{m.group(1)} {nome}", comentario(linhas, i), bloco(linhas, i))
                achados += 1
    return achados


def funcoes_soltas(base: Path, nome: str) -> int:
    """`pub fn nome` nos fontes (construtores como SettingSpec::toggle, funções livres)."""
    achados = 0
    for f in FONTES:
        for p in sorted((base / f).rglob("*.rs")):
            linhas = p.read_text(encoding="utf-8").split("\n")
            for i, l in enumerate(linhas):
                if re.match(rf"^\s*pub(?:\(crate\))?\s+(?:const\s+)?fn {re.escape(nome)}\s*[<(]", l):
                    fim = i
                    while fim < len(linhas) - 1 and "{" not in linhas[fim] and ";" not in linhas[fim]:
                        fim += 1
                    codigo = limpar(" ".join(linhas[i:fim + 1]))
                    mostrar(f"{p.relative_to(base)}:{i + 1}", f"fn {nome}", comentario(linhas, i), codigo)
                    achados += 1
    return achados


def listar_metodos(base: Path, tipo: str) -> int:
    linhas = ler(base, GERADO_HOST)
    tipos = tipo_de_cada_linha(linhas)
    nomes = []
    for i, l in enumerate(linhas):
        m = re.match(r"^pub fn ([a-z0-9_]+)\s*\(", l)
        if m and tipos[i] == tipo:
            nomes.append(m.group(1))
    hook_linhas = ler(base, GERADO_HOOKS)
    hook_tipos = tipo_de_cada_linha(hook_linhas)
    for i, l in enumerate(hook_linhas):
        m = re.match(r"^fn ([a-z0-9_]+)\s*\(&self", l)
        if m and hook_tipos[i] == tipo:
            nomes.append(m.group(1))
    nomes += [n for _, _, _, n in metodos_escritos(base, tipo)]
    if nomes:
        print(f"{tipo}: {len(set(nomes))} métodos\n" + ", ".join(sorted(set(nomes))))
    return len(nomes)


def texto(base: Path, termo: str) -> int:
    achados = 0
    termo_l = termo.lower()
    for rel in (GERADO_HOST, GERADO_HOOKS):
        linhas = ler(base, rel)
        tipos = tipo_de_cada_linha(linhas)
        for i, l in enumerate(linhas):
            if l.lstrip().startswith("///") and termo_l in l.lower():
                j = i
                while j < len(linhas) and linhas[j].lstrip().startswith(("///", "#[")):
                    j += 1
                if j < len(linhas):
                    m = re.match(r"^(?:pub )?fn ([a-z0-9_]+)", linhas[j]) or ITEM_RE.match(linhas[j])
                    if m:
                        nome = m.group(m.lastindex)
                        print(f"{rel}:{i + 1}  {tipos[j] + '::' if tipos[j] else ''}{nome}: {l.strip()[3:].strip()}")
                        achados += 1
    return achados


def main() -> int:
    ap = argparse.ArgumentParser(description="Busca na API do Starling pelos crates da DevTools.")
    ap.add_argument("nome", nargs="?", help="método, hook, tipo ou Tipo::metodo")
    ap.add_argument("--metodos", metavar="TIPO", help="lista os métodos de um handle ou trait")
    ap.add_argument("--texto", metavar="TERMO", help="procura nos comentários oficiais")
    ap.add_argument("--versao", help="pasta de crates/ (ex.: 12.05); padrão: a mais nova")
    a = ap.parse_args()
    base = CRATES / f"starling-{a.versao}" if a.versao else versao_padrao()
    if not base.is_dir():
        sys.exit(f"versão inexistente: {base}")
    print(f"[{base.name}]\n")
    if a.metodos:
        return 0 if listar_metodos(base, a.metodos) else 1
    if a.texto:
        return 0 if texto(base, a.texto) else 1
    if not a.nome:
        ap.print_help()
        return 2
    tipo, nome = (a.nome.split("::", 1) if "::" in a.nome else (None, a.nome))
    achados = metodos(base, nome, tipo) + hooks(base, nome, tipo)
    if tipo is None and nome[:1].isupper():
        achados += estrutura(base, nome)
    if not achados:
        achados += funcoes_soltas(base, nome)
    if not achados:
        print(f"nada com o nome '{a.nome}' em {base.name}: não existe nessa versão (ou tente --texto)")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
