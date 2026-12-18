"""Efeitos próprios (de poção): `behavior/effects/<nome>.toml` (+ `behavior/scripts/effects/<nome>.lua`).

    [effect]
    name = "Paralisia"
    category = "harmful"            # beneficial | harmful | neutral
    color = "#660000"               # cor do efeito: as partículas (redemoinhos) e a poção usam
    icon = "assets/textures/mob_effect/paralisia.png"   # 18x18, como os vanilla
    particle = "meumod:sangue"      # opcional: troca os redemoinhos por outra partícula
    particle_color = "#FF0000"      # opcional: redemoinhos em pó colorido (dust) nessa cor

    [[effect.modifiers]]            # o que o efeito muda enquanto dura (multiplica pelo nível)
    attribute = "minecraft:movement_speed"
    amount = -1.0
    operation = "add_multiplied_total"   # add_value | add_multiplied_base | add_multiplied_total

Gera `data/<mod>/sunrise/mob_effect/<nome>.json` (efeito por dados do Starling), o ícone em
`assets/<mod>/textures/mob_effect/<nome>.png` e o nome `effect.<mod>.<nome>`. `particle` e
`particle_color` precisam de código (hook `effect_particle_modification`), que o compilador gera.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
ID_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
OPERATIONS = {"add_value", "add_multiplied_base", "add_multiplied_total"}


@dataclass
class Effect:
    name: str
    id: str  # <mod>:<nome>
    particle: str = ""  # id da partícula que substitui os redemoinhos
    particle_color: int | None = None  # 0xRRGGBB: redemoinhos em pó colorido


def compile_effect(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
                   lang: dict, errors: list[Diagnostic], warnings: list[Diagnostic]) -> Effect | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo do efeito deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"effect"}, path, errors)
    e = doc.get("effect")
    if not isinstance(e, dict):
        errors.append(_diag(path, "[effect] obrigatório, com name, category e color"))
        return None
    where = path + " [effect]"
    _expect_keys(e, {"name", "category", "color", "icon", "particle", "particle_color", "modifiers"}, where, errors)
    record: dict = {}
    category = e.get("category", "neutral")
    if category not in ("beneficial", "harmful", "neutral"):
        errors.append(_diag(where, "category deve ser beneficial, harmful ou neutral"))
    record["category"] = category
    color = e.get("color")
    if not isinstance(color, str) or not COLOR_RE.fullmatch(color):
        errors.append(_diag(where, "color obrigatório, no formato \"#RRGGBB\""))
        color = "#FFFFFF"
    record["color"] = int(color[1:], 16)
    mods = e.get("modifiers", [])
    if not isinstance(mods, list):
        errors.append(_diag(where, "modifiers deve ser uma lista [[effect.modifiers]]"))
        mods = []
    seen = set()
    out_mods = []
    for i, m in enumerate(mods):
        w = f"{where} modifiers #{i + 1}"
        if not isinstance(m, dict):
            errors.append(_diag(w, "precisa ser uma tabela"))
            continue
        _expect_keys(m, {"attribute", "amount", "operation"}, w, errors)
        attr, amount, op = m.get("attribute"), m.get("amount"), m.get("operation", "add_multiplied_total")
        if not isinstance(attr, str) or not ID_RE.fullmatch(attr):
            errors.append(_diag(w, "attribute deve ser um id, ex.: \"minecraft:movement_speed\""))
            continue
        if attr in seen:
            errors.append(_diag(w, f"{attr} repetido: um modificador por atributo"))
            continue
        seen.add(attr)
        if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(amount):
            errors.append(_diag(w, "amount deve ser um número"))
            continue
        if op not in OPERATIONS:
            errors.append(_diag(w, f"operation deve ser um de: {', '.join(sorted(OPERATIONS))}"))
            continue
        out_mods.append({"attribute": attr, "id": f"{namespace}:effect/{name}_{attr.split(':', 1)[1]}",
                         "amount": float(amount), "operation": op})
    if out_mods:
        record["attribute_modifiers"] = out_mods
    out[f"data/{namespace}/sunrise/mob_effect/{name}.json"] = (json.dumps(record, indent=2) + "\n").encode()
    icon = e.get("icon")
    if icon is None:
        warnings.append(_diag(where, "sem icon: o efeito aparece com a textura de 'faltando' no HUD"))
    elif not isinstance(icon, str) or not icon.endswith(".png") or icon not in files:
        errors.append(_diag(where, "icon deve apontar para um PNG existente, ex.: assets/textures/mob_effect/x.png"))
    else:
        png = files[icon]
        if len(png) >= 24 and (int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")) != (18, 18):
            warnings.append(_diag(where, "o ícone de efeito vanilla é 18x18; outro tamanho é esticado"))
        out[f"assets/{namespace}/textures/mob_effect/{name}.png"] = png
    display = e.get("name")
    if display is not None:
        if not isinstance(display, str) or not display.strip():
            errors.append(_diag(where, "name deve ser texto não vazio"))
        else:
            lang[f"effect.{namespace}.{name}"] = display
    eff = Effect(name, f"{namespace}:{name}")
    particle = e.get("particle")
    if particle is not None:
        if not isinstance(particle, str) or not ID_RE.fullmatch(particle):
            errors.append(_diag(where, "particle deve ser um id de partícula, ex.: \"meumod:sangue\""))
        else:
            eff.particle = particle
    pc = e.get("particle_color")
    if pc is not None:
        if not isinstance(pc, str) or not COLOR_RE.fullmatch(pc):
            errors.append(_diag(where, "particle_color deve ser uma cor \"#RRGGBB\""))
        elif particle is not None:
            errors.append(_diag(where, "use particle OU particle_color, não os dois"))
        else:
            eff.particle_color = int(pc[1:], 16)
    return eff
