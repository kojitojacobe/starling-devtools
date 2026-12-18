"""Ovos de spawn dos mobs: cor (casca e pintas) ou textura própria.

No TOML do mob, `[entity]`:

    spawn_egg = true                      # ovo com as cores padrão

    [entity.spawn_egg]
    base_color = "#3B5B2A"                # cor da casca
    spot_color = "#8FBF5A"                # cor das pintas

    [entity.spawn_egg]
    texture = "assets/textures/item/meu_ovo.png"   # textura pronta, sem tinta

Desde a 1.21.5 o jogo não tem mais o modelo `template_spawn_egg` (cada ovo vanilla tem textura
própria). Como no Boiled One (`projetos/boiled/tools/egg_png.py`), o compilador pinta as cores
direto numa textura 16x16 do ovo no formato clássico (borda, casca, brilho e manchas), uma por
ovo, e o modelo usa essa textura.
"""
from __future__ import annotations

import json
import re
import struct
import zlib
from pathlib import PurePosixPath
from typing import Any

from ..archive.reader import safe_zip_name
from ..diagnostics import Diagnostic
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys

COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
DEFAULT_BASE = "#5C5C5C"
DEFAULT_SPOT = "#B5B5B5"


def _png(pixels: list[list[tuple[int, int, int, int]]]) -> bytes:
    """PNG RGBA 8 bits, sem filtro, só com a biblioteca padrão."""
    height, width = len(pixels), len(pixels[0])
    raw = b"".join(b"\x00" + bytes(c for px in row for c in px) for row in pixels)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


# '#': borda escura, 'b': casca, 'h': brilho da casca, 's': mancha, '.': transparente
# (o mesmo desenho do ovo do Boiled One).
SHAPE = [
    "................",
    "......####......",
    ".....#bbhb#.....",
    "....#bbbbhh#....",
    "....#bsbbbh#....",
    "...#bbbbsbbb#...",
    "...#bssbbbbb#...",
    "..#bbbbbbssbb#..",
    "..#bbsbbbbbbb#..",
    "..#bbbbbsbbbb#..",
    "..#bssbbbbsbb#..",
    "..#bbbbbbbbbb#..",
    "...#bbbsbbbb#...",
    "....#bbbbbb#....",
    ".....######.....",
    "................",
]


def _rgb(color: str) -> tuple[int, int, int]:
    return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))


def egg_png(base: str, spots: str) -> bytes:
    """A textura do ovo com as cores já pintadas."""
    b, s = _rgb(base), _rgb(spots)
    colors = {
        "#": tuple(max(0, min(255, int(v * 0.45))) for v in b) + (255,),
        "b": b + (255,),
        "h": tuple(min(255, v + 60) for v in b) + (255,),
        "s": s + (255,),
        ".": (0, 0, 0, 0),
    }
    return _png([[colors[ch] for ch in row] for row in SHAPE])


def validate(value: Any, path: str, files: dict[str, bytes], errors: list[Diagnostic]) -> dict | None:
    """O que o TOML pediu, já conferido; None quando não há ovo."""
    if value is None or value is False:
        return None
    if value is True:
        return {"base_color": DEFAULT_BASE, "spot_color": DEFAULT_SPOT}
    if not isinstance(value, dict):
        errors.append(_diag(path, "[entity].spawn_egg deve ser true, false ou a tabela [entity.spawn_egg]"))
        return None
    where = path + " [entity.spawn_egg]"
    _expect_keys(value, {"base_color", "spot_color", "texture"}, where, errors)
    if "texture" in value:
        if "base_color" in value or "spot_color" in value:
            errors.append(_diag(where, "use texture OU as cores (base_color/spot_color), não os dois"))
        ref = value["texture"]
        if not isinstance(ref, str) or not safe_zip_name(ref) or not ref.startswith("assets/textures/") \
                or not ref.endswith(".png"):
            errors.append(_diag(where, "texture deve apontar para um PNG em assets/textures/, "
                                       "ex.: assets/textures/item/meu_ovo.png"))
            return None
        if ref not in files:
            errors.append(_diag(where, f"texture aponta para arquivo inexistente: {ref}"))
            return None
        return {"texture": ref}
    colors = {}
    for key, default in (("base_color", DEFAULT_BASE), ("spot_color", DEFAULT_SPOT)):
        color = value.get(key, default)
        if not isinstance(color, str) or not COLOR_RE.fullmatch(color):
            errors.append(_diag(where, f"{key} deve ser uma cor no formato \"#RRGGBB\""))
            color = default
        colors[key] = color
    return colors


def generate(spec: dict, namespace: str, egg_id: str, out: dict[str, bytes]) -> None:
    """Modelo e definição do item; no modo cores, também a textura pintada."""
    if "texture" in spec:
        tex = f"{namespace}:{PurePosixPath(spec['texture']).relative_to('assets/textures').with_suffix('')}"
    else:
        out[f"assets/{namespace}/textures/item/{egg_id}.png"] = egg_png(spec["base_color"], spec["spot_color"])
        tex = f"{namespace}:item/{egg_id}"
    model = {"parent": "minecraft:item/generated", "textures": {"layer0": tex}}
    item = {"model": {"type": "minecraft:model", "model": f"{namespace}:item/{egg_id}"}}
    out[f"assets/{namespace}/models/item/{egg_id}.json"] = (json.dumps(model, indent=2) + "\n").encode()
    out[f"assets/{namespace}/items/{egg_id}.json"] = (json.dumps(item, indent=2) + "\n").encode()
