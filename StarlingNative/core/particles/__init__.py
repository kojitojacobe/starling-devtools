"""Partículas próprias: `behavior/particles/<nome>.toml` -> `assets/<mod>/particles/<nome>.json`.

    textures = ["assets/textures/particle/faisca_0.png", "assets/textures/particle/faisca_1.png"]
    animation = "loop"        # age (do 1º ao último durante a vida) | loop | random | first
    frame_ticks = 3           # só com loop
    lifetime = 40             # ticks (1 a 12000)
    gravity = 0.5             # negativo sobe
    friction = 0.96           # 0 a 1
    size = [0.1, 0.0]         # meia largura em blocos, do começo ao fim da vida
    alpha = [1.0, 0.0]        # opacidade, do começo ao fim
    velocity = [0.0, 0.1, 0.0]
    velocity_jitter = [0.02, 0.0, 0.02]
    always_visible = true     # aparece mesmo com a opção Partículas em "Mínimas"

É o formato declarativo do Starling (`sunrise:behaviour`): nenhum código, e a partícula vira o id
`<mod>:<nome>`, usado como as vanilla (`mob:particles("meumod:faisca")`). Só jogadores do Starling
a veem. A exceção é `always_visible`: o jogo só ignora a opção de partículas em tipos registrados por
código, então ela gera `src/sm_particula.rs` (core/script/particula.rs).
"""
from __future__ import annotations

import json
import math
import re
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
ANIMATIONS = {"age", "loop", "random", "first"}


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def compile_particle(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
                     errors: list[Diagnostic], forced: dict[str, dict] | None = None) -> str | None:
    """Gera o JSON da partícula; devolve o id `<mod>:<nome>`. As de `always_visible` vão também para `forced`."""
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo da partícula deve usar letras minúsculas, números e underscore"))
        return None
    p = _parse_toml(data, path, errors)
    _expect_keys(p, {"textures", "animation", "frame_ticks", "lifetime", "gravity", "friction", "size", "alpha",
                     "velocity", "velocity_jitter", "always_visible"}, path, errors)
    textures = p.get("textures")
    if isinstance(textures, str):
        textures = [textures]
    if not isinstance(textures, list) or not textures:
        errors.append(_diag(path, "textures deve ser uma lista de PNGs em assets/textures/particle/"))
        return None
    sprites = []
    for t in textures:
        if not isinstance(t, str) or not t.startswith("assets/textures/particle/") or not t.endswith(".png"):
            errors.append(_diag(path, f"textura inválida {t!r}: use PNGs em assets/textures/particle/"))
            continue
        if t not in files:
            errors.append(_diag(path, f"textura inexistente: {t}"))
            continue
        sprites.append(f"{namespace}:{PurePosixPath(t).relative_to('assets/textures/particle').with_suffix('')}")
    behaviour: dict = {}
    anim = p.get("animation")
    if anim is not None:
        if anim not in ANIMATIONS:
            errors.append(_diag(path, f"animation deve ser um de: {', '.join(sorted(ANIMATIONS))}"))
        else:
            behaviour["animation"] = anim
    if "frame_ticks" in p:
        ft = p["frame_ticks"]
        if anim != "loop":
            errors.append(_diag(path, "frame_ticks só vale com animation = \"loop\""))
        elif isinstance(ft, bool) or not isinstance(ft, int) or not 1 <= ft <= 200:
            errors.append(_diag(path, "frame_ticks deve ser inteiro de 1 a 200"))
        else:
            behaviour["frame_ticks"] = ft
    ranges = {"lifetime": (1, 12000), "gravity": (-100, 100), "friction": (0, 1)}
    for key, (lo, hi) in ranges.items():
        if key in p:
            v = p[key]
            ok = (isinstance(v, int) and not isinstance(v, bool)) if key == "lifetime" else _number(v)
            if not ok or not lo <= v <= hi:
                errors.append(_diag(path, f"{key} deve ser {'inteiro' if key == 'lifetime' else 'número'} de {lo} a {hi}"))
            else:
                behaviour[key] = v
    for key, n, lo, hi in (("size", 2, 0, 16), ("alpha", 2, 0, 1), ("velocity", 3, -16, 16),
                           ("velocity_jitter", 3, 0, 16)):
        if key in p:
            v = p[key]
            if not isinstance(v, list) or len(v) != n or not all(_number(x) and lo <= x <= hi for x in v):
                errors.append(_diag(path, f"{key} deve ser uma lista de {n} números de {lo} a {hi}"))
            else:
                behaviour[key] = [float(x) for x in v]
    always = p.get("always_visible", False)
    if not isinstance(always, bool):
        errors.append(_diag(path, "always_visible deve ser true ou false"))
        always = False
    record: dict = {"textures": sprites}
    if always and forced is not None:
        forced[f"{namespace}:{name}"] = behaviour
    elif behaviour:
        record["sunrise:behaviour"] = behaviour
    out[f"assets/{namespace}/particles/{name}.json"] = (json.dumps(record, indent=2) + "\n").encode()
    return f"{namespace}:{name}"


def _option(v, suffix: str) -> str:
    if v is None:
        return "None"
    if isinstance(v, list):
        return f"Some([{', '.join(f'{float(x)!r}_{suffix}' for x in v)}])"
    return f"Some({v}_{suffix})" if suffix == "i32" else f"Some({float(v)!r}_{suffix})"


def forced_module(forced: dict[str, dict], template: str) -> str:
    """`src/sm_particula.rs`: as partículas de `always_visible`, com o comportamento em Rust."""
    lines = []
    for pid, b in sorted(forced.items()):
        frames = {"age": "Quadros::Idade", "loop": f"Quadros::Repete({b.get('frame_ticks', 2)})",
                  "first": "Quadros::Primeiro"}.get(b.get("animation"), "Quadros::Sorteado")
        jitter = ", ".join(f"{x!r}_f64" for x in b.get("velocity_jitter", [0.0, 0.0, 0.0]))
        lines.append(
            f"    Dados {{ id: {json.dumps(pid)}, quadros: {frames}, vida: {_option(b.get('lifetime'), 'i32')}, "
            f"gravidade: {_option(b.get('gravity'), 'f32')}, atrito: {_option(b.get('friction'), 'f32')}, "
            f"tamanho: {_option(b.get('size'), 'f32')}, opacidade: {_option(b.get('alpha'), 'f32')}, "
            f"velocidade: {_option(b.get('velocity'), 'f64')}, variacao: [{jitter}] }},")
    return template.replace("/*PARTICULAS*/", "\n" + "\n".join(lines) + "\n")
