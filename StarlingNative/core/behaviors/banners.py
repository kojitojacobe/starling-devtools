"""Padrões de estandarte (`behavior/banner_patterns/<nome>.toml`), para o tear.

    name = "Dragon"                                          # o nome no tear, depois da cor
    texture = "assets/textures/entity/banner/dragon.png"     # 64x64, em tons de cinza: a tinta dá a cor
    shield_texture = "assets/textures/entity/shield/dragon.png"   # o mesmo desenho no escudo

O item que dá o padrão é um item comum com o componente
`"minecraft:provides_banner_patterns" = "#<mod>:pattern_item/<nome>"`.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml

DYES = ("white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple",
        "blue", "brown", "green", "red", "black")


def compile_banner(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
                   errors: list[Diagnostic]) -> dict[str, str]:
    """Gera o padrão, a tag dele e as texturas; devolve os textos do idioma."""
    toml = parse_toml(data, path, errors)
    expect_keys(toml, {"name", "texture", "shield_texture"}, path, errors)
    name = Path(path).stem
    if not re.fullmatch(r"[a-z0-9_]{1,64}", name):
        errors.append(diagnostic(path, "o nome do arquivo é o id do padrão: use letras minúsculas, números e underscore"))
        return {}
    title = toml.get("name")
    if not isinstance(title, str) or not title.strip():
        errors.append(diagnostic(path, "name obrigatório: o nome do padrão no tear"))
        title = name
    for key, folder in (("texture", "banner"), ("shield_texture", "shield")):
        ref = toml.get(key)
        if not isinstance(ref, str) or not ref.startswith("assets/textures/") or not ref.endswith(".png") or ref not in files:
            errors.append(diagnostic(path, f"{key} deve apontar para um PNG existente em assets/textures/"))
            continue
        out[f"assets/{namespace}/textures/entity/{folder}/{name}.png"] = files[ref]
    key = f"block.{namespace}.banner.{name}"
    out[f"data/{namespace}/banner_pattern/{name}.json"] = (json.dumps(
        {"asset_id": f"{namespace}:{name}", "translation_key": key}, indent=2) + "\n").encode()
    out[f"data/{namespace}/tags/banner_pattern/pattern_item/{name}.json"] = (json.dumps(
        {"values": [f"{namespace}:{name}"]}, indent=2) + "\n").encode()
    return {f"{key}.{dye}": f"{dye.replace('_', ' ').title()} {title}" for dye in DYES}
