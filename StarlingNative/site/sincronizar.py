"""Monta o conteúdo do site a partir de docs/ (a fonte única do texto).

Uso, na pasta do StarlingNative (o `npm run build` e o `npm run dev` já chamam):
    python3 site/sincronizar.py

Cada pasta de docs/ listada em SECOES vira uma seção do site; cada `NN-nome.md` vira a página
`/<seção>/nome/`, com o título tirado do `# ` da 1ª linha e a ordem tirada do número. A referência
(docs/04-referencia/) não é copiada: o site gera a sua, em cartões, com docs/referencia_site.py.

As imagens de uma seção ficam em `imagens/`, dentro da pasta dela, e vão junto com as páginas.
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "docs"))

BASE = "/starling-devtools"
GITHUB = "https://github.com/kojitojacobe/starling-devtools/blob/main/StarlingNative"

# pasta de docs/ -> (slug da seção no site, ordem)
SECOES = {
    "01-comecando": ("introducao", 1),
    "tutoriais": ("tutoriais", 2),
    "02-conteudo": ("conteudo", 3),
    "propriedades": ("propriedades", 4),
    "03-scripts": ("scripts", 5),
    "avancado": ("avancado", 6),
    "editores": ("editores", 7),
    "exemplos": ("exemplos", 9),
    "05-desenvolvimento": ("por-dentro", 10),
}
# página de docs/04-referencia/ -> caminho no site
REFERENCIA = {
    "README.md": "referencia/", "metodos-leitura.md": "referencia/", "metodos-acao.md": "referencia/",
    "eventos.md": "referencia/eventos/", "gatilhos.md": "referencia/gatilhos/", "globais.md": "referencia/globais/",
    "hooks-do-starling.md": "referencia/hooks-do-starling/",
}
AVISOS = {"NOTE": "note", "TIP": "tip", "IMPORTANT": "note", "WARNING": "caution", "CAUTION": "danger"}
IMAGENS = "imagens"  # a pasta de imagens de cada seção
LINK = re.compile(r"\]\(([^)\s]+)\)")
PREFIXO = re.compile(r"^(\d+)-")


def slug_arquivo(nome: str) -> str:
    return PREFIXO.sub("", nome.removesuffix(".md"))


def ordem_arquivo(nome: str) -> int:
    m = PREFIXO.match(nome)
    return int(m.group(1)) if m else 99


def _primeira_pagina(pasta: Path) -> Path | None:
    paginas = sorted(pasta.glob("*.md"))
    return paginas[0] if paginas else None


def _destino(alvo: str, origem: Path, docs: Path) -> str:
    """Link de uma página de docs/ como fica no site."""
    if alvo.startswith(("http://", "https://", "mailto:", "#")):
        return alvo
    caminho, _, ancora = alvo.partition("#")
    ancora = f"#{ancora}" if ancora else ""
    arquivo = (origem.parent / caminho).resolve()
    try:
        rel = arquivo.relative_to(docs.resolve())
    except ValueError:  # fora de docs/: o arquivo no GitHub
        return f"{GITHUB}/{arquivo.relative_to(RAIZ.resolve()).as_posix()}{ancora}"
    partes = rel.parts
    if arquivo.parent == (origem.parent / IMAGENS).resolve():
        if not arquivo.is_file():
            raise ValueError(f"{origem}: a imagem {alvo} não existe")
        return f"./{IMAGENS}/{arquivo.name}"  # relativo: quem publica a imagem é o Astro
    if partes and partes[0] == "04-referencia":
        nome = partes[1] if len(partes) > 1 else "README.md"
        return f"{BASE}/{REFERENCIA.get(nome, 'referencia/')}{ancora}"
    if arquivo.is_dir():
        primeira = _primeira_pagina(arquivo)
        if primeira is None:
            raise ValueError(f"{origem}: link para a pasta vazia {alvo}")
        arquivo, partes = primeira, primeira.relative_to(docs.resolve()).parts
    if partes == ("README.md",):
        return f"{BASE}/{ancora}"
    if arquivo.suffix == ".md" and partes[0] in SECOES:
        return f"{BASE}/{SECOES[partes[0]][0]}/{slug_arquivo(arquivo.name)}/{ancora}"
    return f"{GITHUB}/docs/{rel.as_posix()}{ancora}"


def converter_pagina(texto: str, origem: Path, docs: Path) -> str:
    linhas = texto.split("\n")
    if not linhas or not linhas[0].startswith("# "):
        raise ValueError(f"{origem}: a 1ª linha precisa ser o título ('# Título')")
    titulo = linhas[0][2:].replace("`", "").strip()  # crase vira texto puro no menu e na aba
    saida, em_codigo, aviso = [], False, False
    for linha in linhas[1:]:
        if linha.startswith("```"):
            em_codigo = not em_codigo
            saida.append(linha)
            continue
        if em_codigo:
            saida.append(linha)
            continue
        m = re.match(r"^> \[!(\w+)\]\s*$", linha)
        if m and m.group(1) in AVISOS:
            saida.append(f":::{AVISOS[m.group(1)]}")
            aviso = True
            continue
        if aviso:
            if linha.startswith(">"):
                linha = linha[1:].removeprefix(" ")
            else:
                saida.append(":::")
                aviso = False
        saida.append(LINK.sub(lambda l: f"]({_destino(l.group(1), origem, docs)})", linha))
    if aviso:
        saida.append(":::")
    corpo = "\n".join(saida).lstrip("\n")
    # No menu, "Filtros de tela: assets/shaders/*.fsh" aparece só como "Filtros de tela".
    rotulo = f"  label: {json.dumps(titulo.split(': ')[0], ensure_ascii=False)}\n" if ": " in titulo else ""
    frente = (f"---\ntitle: {json.dumps(titulo, ensure_ascii=False)}\n"
              f"sidebar:\n  order: {ordem_arquivo(origem.name)}\n{rotulo}---\n\n")
    return frente + corpo


def sincronizar(docs: Path, destino: Path) -> None:
    """Recria destino/<seção>/ para cada pasta de SECOES (não toca em index.mdx nem em referencia/)."""
    docs, destino = Path(docs), Path(destino)
    for pasta, (slug, _ordem) in SECOES.items():
        alvo = destino / slug
        if alvo.exists():
            shutil.rmtree(alvo)
        origem = docs / pasta
        if not origem.is_dir():
            continue
        alvo.mkdir(parents=True)
        for pagina in sorted(origem.glob("*.md")):
            texto = converter_pagina(pagina.read_text(encoding="utf-8"), pagina, docs)
            (alvo / f"{slug_arquivo(pagina.name)}.md").write_text(texto, encoding="utf-8")
        if (origem / IMAGENS).is_dir():
            shutil.copytree(origem / IMAGENS, alvo / IMAGENS)


def main() -> int:
    import referencia_site
    conteudo = RAIZ / "site" / "src" / "content" / "docs"
    sincronizar(RAIZ / "docs", conteudo)
    referencia_site.gerar_site(conteudo / "referencia")
    print(f"site: conteúdo montado em {conteudo.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
