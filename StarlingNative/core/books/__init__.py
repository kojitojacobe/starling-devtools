"""Livros com páginas: `behavior/books/<nome>.toml`, abertos com `:open_book("nome", "capitulo,capitulo")`.

    title = "Bestiary"
    texture = "assets/textures/gui/book.png"   # o livro aberto
    size = [390, 245]                          # o tamanho na tela
    area = [0, 0, 390, 245]                    # opcional: que parte do PNG é o livro
    text_color = "#303030"                     # opcional
    title_color = "#7A756A"                    # opcional
    page_sound = "minecraft:item.book.page_turn"

    [buttons]                                  # opcional: sem isto, os botões são desenhados simples
    texture = "assets/textures/gui/widgets.png"
    chapter = [0, 0, 160, 32]                  # partes do PNG, [x, y, largura, altura]
    chapter_hover = [0, 32, 160, 32]
    next = [0, 64, 23, 10]
    next_hover = [23, 64, 23, 10]
    previous = [0, 77, 23, 10]
    previous_hover = [23, 77, 23, 10]

    [[chapters]]
    id = "dragons"
    title = "Dragons"
    pages = ["linha 1\\nlinha 2", "..."]        # um texto por página dupla
    images = [{ page = 1, texture = "assets/textures/gui/a.png", area = [0, 0, 50, 50], at = [10, 20, 50, 50] }]
    items = [{ page = 1, item = "ruby", at = [30, 40], size = 32 }]   # uma lista de itens alterna a cada segundo

O livro abre no índice. Tudo é desenhado no cliente; o servidor só diz que capítulos o jogador tem.
Os textos viram chaves de idioma: `<mod>.book.<livro>.<capítulo>` e `….<capítulo>.<página>`.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from ..diagnostics import Diagnostic
from ..script.gerador.comum import rust_str
from ..validation.common import diagnostic as _diag, expect_keys, parse_toml

NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
ITEM_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
COLOR_RE = re.compile(r"#[0-9A-Fa-f]{6}")
KEYS = {"title", "texture", "size", "area", "text_color", "title_color", "page_sound", "buttons", "chapters"}
BUTTONS = ("chapter", "chapter_hover", "next", "next_hover", "previous", "previous_hover")
MAX_CHAPTERS, MAX_PAGES = 200, 32


@dataclass
class Book:
    name: str
    path: str
    title: str
    texture: str
    size: tuple
    area: tuple
    text_color: int
    title_color: int
    page_sound: str
    buttons: list = field(default_factory=list)  # [(sprite, x, y, w, h)], na ordem de BUTTONS, ou vazio
    chapters: list = field(default_factory=list)  # [(id, páginas, imagens, itens)]


def _numeros(v: Any, quantos: int) -> bool:
    return isinstance(v, list) and len(v) == quantos and all(
        isinstance(x, (int, float)) and not isinstance(x, bool) and -4096 <= x <= 4096 for x in v)


def compile_book(path: str, data: bytes, namespace: str, textures: dict, item_ids: set[str], lang: dict[str, str],
                 errors: list[Diagnostic]) -> Book | None:
    """`textures`: caminho -> (sprite, largura, altura); os textos vão para `lang`."""
    antes = len(errors)

    def falha(msg: str) -> None:
        errors.append(_diag(path, msg))

    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        falha("o nome do arquivo do livro usa letras minúsculas, números e underscore, começa com letra e tem até 32 caracteres")
        return None
    raw = parse_toml(data, path, errors)
    if not raw:
        return None
    expect_keys(raw, KEYS, path, errors)

    def textura(v: Any, onde: str) -> str:
        if v not in textures:
            falha(f"{onde}texture deve ser um PNG de assets/textures/gui/ que exista")
            return ""
        return textures[v][0]

    def cor(chave: str, padrao: str) -> int:
        v = raw.get(chave, padrao)
        if not isinstance(v, str) or not COLOR_RE.fullmatch(v):
            falha(f"{chave} deve ser uma cor no formato \"#RRGGBB\"")
            return 0
        return 0xFF000000 | int(v[1:], 16)

    title = raw.get("title")
    if not isinstance(title, str) or not title.strip():
        falha("title é obrigatório (o título do livro)")
        title = ""
    size = raw.get("size")
    if not _numeros(size, 2) or min(size) < 64:
        falha("size é obrigatório: [largura, altura] do livro na tela, a partir de 64")
        size = [390, 245]
    area = raw.get("area", [0, 0, *size])
    if not _numeros(area, 4):
        falha("area deve ter quatro números: [x, y, largura, altura]")
        area = [0, 0, *size]
    som = raw.get("page_sound", "minecraft:item.book.page_turn")
    if not isinstance(som, str) or not ITEM_RE.fullmatch(som):
        falha("page_sound deve ser o id de um som, ex.: \"minecraft:item.book.page_turn\"")
    book = Book(name, path, title, textura(raw.get("texture"), ""), tuple(size), tuple(area), cor("text_color", "#303030"),
                cor("title_color", "#7A756A"), som)

    if "buttons" in raw:
        b = raw["buttons"]
        if not isinstance(b, dict):
            falha("[buttons] deve ser uma tabela")
        else:
            expect_keys(b, {"texture", *BUTTONS}, f"{path} [buttons]", errors)
            sprite = textura(b.get("texture"), "[buttons]: ")
            for k in BUTTONS:
                if not _numeros(b.get(k), 4):
                    falha(f"[buttons]: {k} é obrigatório: [x, y, largura, altura] no PNG")
                else:
                    book.buttons.append((sprite, *b[k]))

    capitulos = raw.get("chapters")
    if not isinstance(capitulos, list) or not capitulos or not all(isinstance(c, dict) for c in capitulos):
        falha("declare ao menos um capítulo com [[chapters]]")
        return None
    if len(capitulos) > MAX_CHAPTERS:
        falha(f"um livro aceita até {MAX_CHAPTERS} capítulos")
    lang[f"{namespace}.book.{name}"] = title
    vistos: set[str] = set()
    for n, c in enumerate(capitulos, 1):
        onde = f"[[chapters]] nº {n}: "
        expect_keys(c, {"id", "title", "pages", "images", "items"}, f"{path} [[chapters]] {n}", errors)
        cid, ctitle, pages = c.get("id"), c.get("title"), c.get("pages")
        if not isinstance(cid, str) or not NAME_RE.fullmatch(cid) or cid in vistos:
            falha(f"{onde}id é obrigatório e não pode repetir: letras minúsculas, números e underscore")
            continue
        vistos.add(cid)
        if not isinstance(ctitle, str) or not ctitle.strip():
            falha(f"{onde}title é obrigatório")
            continue
        if not isinstance(pages, list) or not 1 <= len(pages) <= MAX_PAGES or not all(isinstance(p, str) for p in pages):
            falha(f"{onde}pages deve ser uma lista de 1 a {MAX_PAGES} textos")
            continue
        chave = f"{namespace}.book.{name}.{cid}"
        lang[chave] = ctitle
        for i, p in enumerate(pages):
            lang[f"{chave}.{i}"] = p
        imagens, itens = [], []
        for tipo in ("images", "items"):
            lista = c.get(tipo, [])
            if not isinstance(lista, list) or not all(isinstance(x, dict) for x in lista):
                falha(f"{onde}{tipo} deve ser uma lista de tabelas")
                continue
            for i, x in enumerate(lista, 1):
                aqui = f"{onde}{tipo} nº {i}: "
                page = x.get("page", 1)
                if not isinstance(page, int) or isinstance(page, bool) or not 1 <= page <= len(pages):
                    falha(f"{aqui}page deve ser uma página do capítulo, de 1 a {len(pages)}")
                    continue
                if tipo == "images":
                    expect_keys(x, {"page", "texture", "area", "at"}, f"{path} {aqui}", errors)
                    if not _numeros(x.get("area"), 4) or not _numeros(x.get("at"), 4):
                        falha(f"{aqui}area (no PNG) e at (no livro) são obrigatórios: [x, y, largura, altura]")
                        continue
                    imagens.append((page - 1, textura(x.get("texture"), aqui), tuple(x["area"]), tuple(x["at"])))
                    continue
                expect_keys(x, {"page", "item", "at", "size"}, f"{path} {aqui}", errors)
                ids = x.get("item")
                ids = [ids] if isinstance(ids, str) else ids
                if not isinstance(ids, list) or not ids or not all(isinstance(y, str) for y in ids):
                    falha(f"{aqui}item deve ser um id ou uma lista de ids")
                    continue
                ids = [y if ":" in y else f"{namespace}:{y}" for y in ids]
                for y in ids:
                    if not ITEM_RE.fullmatch(y) or (y.startswith(f"{namespace}:") and y.split(":", 1)[1] not in item_ids):
                        falha(f"{aqui}o item '{y}' não existe")
                tam = x.get("size", 16)
                if not _numeros(x.get("at"), 2) or not isinstance(tam, (int, float)) or isinstance(tam, bool) or not 1 <= tam <= 256:
                    falha(f"{aqui}at = [x, y] é obrigatório, e size vai de 1 a 256")
                    continue
                itens.append((page - 1, ids, tuple(x["at"]), tam))
        book.chapters.append((cid, len(pages), imagens, itens))
    return book if len(errors) == antes else None


# ---------------------------------------------------------------- Rust


def _f(v) -> str:
    return repr(float(v))


def _lista(v) -> str:
    return "[" + ", ".join(map(_f, v)) + "]"


def module_source(books: list[Book], mod_id: str) -> str:
    linhas = []
    for b in books:
        botoes = ", ".join(f"({rust_str(s)}, {_lista(a)})" for s, *a in b.buttons)
        linhas.append(f"    Livro {{ nome: {rust_str(b.name)}, textura: {rust_str(b.texture)}, tamanho: {_lista(b.size)}, area: {_lista(b.area)}, "
                      f"cor: {b.text_color:#010x}, cor_titulo: {b.title_color:#010x}, som: {rust_str(b.page_sound)}, botoes: &[{botoes}],\n"
                      "        capitulos: &[")
        for cid, paginas, imagens, itens in b.chapters:
            linhas.append(f"            Capitulo {{ id: {rust_str(cid)}, paginas: {paginas}, imagens: &[")
            linhas += [f"                ({p}, {rust_str(s)}, {_lista(a)}, {_lista(d)})," for p, s, a, d in imagens]
            linhas.append("            ], itens: &[")
            linhas += [f"                ({p}, &[{', '.join(map(rust_str, ids))}], {_lista(at)}, {_f(t)})," for p, ids, at, t in itens]
            linhas.append("            ] },")
        linhas.append("        ] },")
    fonte = (Path(__file__).resolve().parents[1] / "script" / "metodos" / "livro.rs").read_text(encoding="utf-8")
    return fonte.replace("/*MOD*/", mod_id).replace("/*LIVROS*/", "\n" + "\n".join(linhas) + "\n")


def menu_json() -> bytes:
    """Uma janela sem espaços nem inventário."""
    return (json.dumps({"slots": 0, "player_inventory": False}) + "\n").encode()
