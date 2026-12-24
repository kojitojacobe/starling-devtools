"""O formato antigo dos starmods (até a 2.0.0), num lugar só.

`modernizar` roda logo depois da leitura do .star e passa as pastas, os scripts e os métodos para os
nomes de hoje; `sem_cabecalho` faz o mesmo com cada TOML, dentro de `parse_toml`. Assim o resto do
compilador só conhece o formato novo.

    behavior/interface/  -> behavior/hud/              [entity], [func]...    -> chaves no topo do arquivo
    behavior/screens/    -> behavior/overlays/         scripts/<mob>.lua      -> scripts/mobs/<mob>.lua
    :show_ui()           -> :show_hud()

Cada nome antigo gera um aviso. Os erros mostram os caminhos como estão no .star (`como_escrito`).
"""
from __future__ import annotations

import re
import tomllib
from pathlib import PurePosixPath

from .diagnostics import Diagnostic
from .diagnostics import Diagnostic as _diag

SCRIPTS = "behavior/scripts/"
# pasta antiga -> pasta de hoje
PASTAS = {"behavior/interface/": "behavior/hud/", "behavior/screens/": "behavior/overlays/",
          "behavior/scripts/interface/": "behavior/scripts/hud/"}
# pasta de behavior/ (com o nome de hoje) -> o cabeçalho que o TOML dela tinha
CABECALHOS = {"mobs": "entity", "vanilla": "vanilla", "effects": "effect", "particles": "particle",
              "damage_types": "damage_type", "overlays": "screen", "hud": "interface", "func": "func"}
METODOS = {"show_ui": "show_hud", "hide_ui": "hide_hud", "set_ui_value": "set_hud_value", "set_ui_text": "set_hud_text",
           "show_screen": "show_overlay", "hide_screen": "hide_overlay"}
CHAMADA = re.compile(r":(\s*)(" + "|".join(METODOS) + r")\b(?=\s*\()")


def _cabecalho(path: str) -> str | None:
    partes = path.split("/")
    return CABECALHOS.get(partes[1]) if len(partes) > 2 and partes[0] == "behavior" else None


def sem_cabecalho(doc: dict, path: str, errors: list[Diagnostic]) -> dict:
    """O TOML com as chaves do cabeçalho antigo no topo, onde elas ficam hoje."""
    nome = _cabecalho(path)
    if nome is None or not isinstance(doc.get(nome), dict):
        return doc
    cabeca = doc[nome]
    resto = {k: v for k, v in doc.items() if k != nome}
    for chave in sorted(set(cabeca) & set(resto)):
        errors.append(_diag(path, f"'{chave}' está no topo do arquivo e em [{nome}]; deixe só a do topo"))
    novo = {**resto, **cabeca}
    if nome == "interface" and isinstance(novo.get("script"), str):
        novo["script"] = re.sub(r"^scripts/interface/", "scripts/hud/", novo["script"])
    return novo


def _toml(data: bytes) -> dict:
    try:
        return tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError):
        return {}  # quem compila o arquivo relata o erro


def _scripts_de_funcao(files: dict[str, bytes]) -> set[str]:
    """Os scripts que um behavior/func/*.toml aponta: ficam onde estão, seja qual for a pasta."""
    achados = set()
    for path, data in files.items():
        if path.startswith("behavior/func/") and path.endswith(".toml"):
            doc = _toml(data)
            cabeca = doc.get("func")
            script = (cabeca if isinstance(cabeca, dict) else doc).get("script")
            if isinstance(script, str):
                achados.add(script if script.startswith("behavior/") else f"behavior/{script}")
    return achados


def _caminho(path: str, funcoes: set[str]) -> str:
    """O caminho de hoje de um arquivo do .star."""
    if str(PurePosixPath(path).with_suffix(".lua")) in funcoes:
        return path
    for velha, nova in PASTAS.items():
        if path.startswith(velha):
            return nova + path.removeprefix(velha)
    if path.startswith(SCRIPTS) and "/" not in path.removeprefix(SCRIPTS):
        return f"{SCRIPTS}mobs/{path.removeprefix(SCRIPTS)}"
    return path


def modernizar(files: dict[str, bytes], errors: list[Diagnostic], warnings: list[Diagnostic]) -> dict[str, str]:
    """Passa `files` para os nomes de hoje. Devolve {caminho de hoje: caminho escrito no .star} do que mudou."""
    funcoes = _scripts_de_funcao(files)
    escrito: dict[str, str] = {}
    for path in sorted(files):
        novo = _caminho(path, funcoes)
        if novo == path:
            continue
        if novo in files:
            errors.append(_diag(path, f"este arquivo e {novo} são o mesmo, no lugar antigo e no novo; deixe só o novo"))
            continue
        files[novo] = files.pop(path)
        escrito[novo] = path
    antigos = escrito.values()
    for velha, nova in PASTAS.items():
        if any(p.startswith(velha) for p in antigos):
            warnings.append(_diag(velha, f"a pasta mudou de nome: use {nova} (o nome antigo ainda funciona)"))
    if any(p.startswith(f"{SCRIPTS}mobs/") for p in escrito):
        warnings.append(_diag(SCRIPTS, f"os scripts dos mobs novos agora ficam em {SCRIPTS}mobs/ (o lugar antigo ainda "
                                       "funciona)"))
    _avisar_cabecalhos(files, warnings)
    _trocar_metodos(files, warnings)
    return escrito


def _avisar_cabecalhos(files: dict[str, bytes], warnings: list[Diagnostic]) -> None:
    com: dict[str, list[str]] = {}
    for path in sorted(files):
        nome = _cabecalho(path) if path.endswith(".toml") else None
        if nome and isinstance(_toml(files[path]).get(nome), dict):
            com.setdefault(nome, []).append(path)
    for nome, paths in com.items():
        warnings.append(_diag(paths[0], f"[{nome}] não é mais preciso: apague a linha e deixe as chaves dela no topo do "
                                        f"arquivo, antes das outras tabelas (o jeito antigo ainda funciona; arquivos "
                                        f"assim: {len(paths)})"))


def _trocar_metodos(files: dict[str, bytes], warnings: list[Diagnostic]) -> None:
    """Troca o nome dos métodos nos scripts e nos contratos (.target)."""
    scripts = [p for p in sorted(files) if p.startswith(SCRIPTS) and p.endswith((".lua", ".target"))]
    texto = {}
    for path in scripts:
        try:
            texto[path] = files[path].decode("utf-8")
        except UnicodeDecodeError:
            pass  # _validate_files relata
    # Uma classe do próprio mod pode ter um método com um desses nomes: aí ele não é o da API. Os métodos
    # têm `self`; uma função comum com o mesmo nome se chama sem os dois pontos e não atrapalha.
    proprios = {m for t in texto.values() for m in re.findall(r"function\s+(\w+)\s*\(\s*self\b", t)}
    vistos: dict[str, str] = {}

    def trocar(m: re.Match, path: str) -> str:
        if m[2] in proprios:
            return m[0]
        vistos.setdefault(m[2], path)
        return f":{m[1]}{METODOS[m[2]]}"

    for path, t in texto.items():
        novo = CHAMADA.sub(lambda m: trocar(m, path), t)  # noqa: B023
        if novo != t:
            files[path] = novo.encode()
    for velho, path in vistos.items():
        warnings.append(_diag(path, f":{velho}() mudou de nome: use :{METODOS[velho]}() (o nome antigo ainda funciona)"))


def como_escrito(diagnostics: list[Diagnostic], escrito: dict[str, str]) -> None:
    """Troca, nos erros e avisos, os caminhos de hoje pelos que estão no .star."""
    for novo, velho in escrito.items():
        for d in diagnostics:
            d.path = d.path.replace(novo, velho)
            d.message = d.message.replace(novo, velho)
