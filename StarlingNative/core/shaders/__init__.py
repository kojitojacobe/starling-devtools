"""Shaders do starmod.

- `assets/shaders/<nome>.fsh` (+ `.vsh`, `.toml`): filtros de tela (`filtros.py`);
- `assets/shaders/passes/`: shaders usados pelos `[[passes]]` dos filtros;
- `assets/shaders/include/*.glsl`: trechos para `#include <arquivo.glsl>`;
- `assets/shaders/core/`: troca shaders do próprio Minecraft (`pacote.py`);
- `assets/shaderpack/`: um shaderpack Iris inteiro (`pacote.py`).
"""
from __future__ import annotations

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic
from . import glsl
from .filtros import NOME_RE, Filtro
from .pacote import PASTA as PACK_PATH, compile_core, compile_pack, module_source

PASTA = "assets/shaders/"
__all__ = ["PASTA", "PACK_PATH", "compile_shaders", "compile_pack", "module_source"]


def compile_shaders(files: dict[str, bytes], ns: str, generated: dict[str, bytes],
                    errors: list[Diagnostic], warnings: list[Diagnostic]) -> dict[str, int]:
    """Gera os filtros e devolve {nome: níveis de força (0 = sem levels)}, em ordem."""
    fontes, includes, nomes = {}, {}, set()
    for path in sorted(p for p in files if p.startswith(PASTA)):
        resto = path.removeprefix(PASTA)
        if resto.startswith("core/"):
            continue  # compile_core
        pasta, _, arquivo = resto.rpartition("/")
        nome, _, ext = arquivo.rpartition(".")
        if resto.startswith("include/"):
            local = resto.removeprefix("include/")
            if not glsl.NOME_INCLUDE_RE.fullmatch(local):
                errors.append(diagnostic(path, "assets/shaders/include/ só aceita arquivos .glsl com letras minúsculas, "
                                               "números e underscore"))
                continue
        elif pasta not in ("", "passes") or ext not in (("fsh", "vsh") if pasta else ("fsh", "vsh", "toml")):
            errors.append(diagnostic(path, "assets/shaders/ aceita <nome>.fsh, .vsh e .toml, e as pastas passes/ "
                                           "(.fsh, .vsh), include/ (.glsl) e core/"))
            continue
        elif not NOME_RE.fullmatch(nome):
            errors.append(diagnostic(path, "o nome do arquivo do filtro deve usar letras minúsculas, números e underscore"))
            continue
        try:
            texto = files[path].decode("utf-8-sig").replace("\r\n", "\n")
        except UnicodeDecodeError as exc:
            errors.append(diagnostic(path, f"o filtro precisa estar em UTF-8: {exc}"))
            continue
        if resto.startswith("include/"):
            includes[local] = texto
            continue
        if ext != "toml":
            fontes[path] = texto
        if not pasta:
            nomes.add(nome)
    filtros, usados = {}, set()
    for nome in sorted(nomes):
        if f"{PASTA}{nome}.fsh" not in fontes and f"{PASTA}{nome}.toml" not in files:
            errors.append(diagnostic(f"{PASTA}{nome}.vsh", f"um .vsh precisa do {nome}.fsh ao lado"))
            continue
        f = Filtro(nome, ns, files, fontes, includes, errors)
        f.ler()
        usados |= f.usados
        filtros[nome] = f.niveis
        if f.passes:
            f.gerar(generated)
    for path in fontes:
        if path.startswith(PASTA + "passes/") and path not in usados:
            errors.append(diagnostic(path, "nenhum filtro usa este shader; aponte para ele num [[passes]] de "
                                           "assets/shaders/<nome>.toml"))
    for local, texto in includes.items():
        generated[f"assets/{ns}/shaders/include/{local}"] = glsl.com_namespace(texto, ns).encode()
    compile_core(files, generated, errors, warnings)
    return filtros
