"""O desenho do corpo de um mob GeckoLib: as tabelas de `[render]` em `behavior/controls/<mob>.toml`.

    [render]
    part_light = true            # cada parte do corpo recebe a luz do lugar onde está

    [render.look]                # pescoço e cabeça dividem o giro de olhar
    bones = ["neck", "head"]
    max_yaw = 75
    max_pitch = 60

    [[render.trail]]             # cauda que se atrasa nas curvas
    bones = ["tail1", "tail2", "tail3"]
    delay = 8
    max_angle = 60
    strength = 1.0

    [render.lean]                # o corpo tomba nas curvas e aponta para onde sobe ou desce
    bone = "body"
    roll = 20
    pitch = 20
    during = ["fly"]             # só enquanto uma destas de [animations] toca

    [render.lod]                 # de longe, o mob custa menos (distâncias para minecraft:scale = 1)
    glow_distance = 32
    max_distance = 128
    animate = [{ distance = 24, every = 2 }]
    hide = [{ distance = 32, bones = ["claws"] }]

Quem desenha é a RustGeckoLib (`body.rs` e `Lod`); aqui a tabela é conferida e vira o código do renderizador.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field

from ..validation.common import diagnostic, expect_keys

BONE_RE = re.compile(r"^[A-Za-z0-9_.\-]{1,64}$")
KEYS = {"look", "trail", "lean", "lod", "part_light"}
MAX_BONES = 32


@dataclass
class RenderSpec:
    look: tuple | None = None  # (ossos, para os lados, para cima e para baixo)
    trails: list = field(default_factory=list)  # [(ossos, força, atraso, ângulo máximo)]
    lean: tuple | None = None  # (osso, tombo, inclinação, [apelidos de animação])
    glow_distance: float | None = None
    max_distance: float | None = None
    animate: list = field(default_factory=list)  # [(distância, 1 quadro a cada n)]
    hide: list = field(default_factory=list)  # [(distância, ossos)]
    part_light: bool = False

    def bones(self) -> list:
        """(onde foi escrito, osso), para conferir com o modelo."""
        out = [("[render.look].bones", b) for b in (self.look[0] if self.look else [])]
        out += [("[[render.trail]].bones", b) for t in self.trails for b in t[0]]
        out += [("[render.lean].bone", self.lean[0])] if self.lean else []
        return out + [("[render.lod].hide", b) for _, bones in self.hide for b in bones]

    def rust(self, animations: dict) -> str:
        """As chamadas do GeoEntityRenderer. `animations`: apelido -> nome no arquivo."""
        out = []
        if self.look:
            bones, yaw, pitch = self.look
            out.append(f".aim(geckolib::Aim::new({_list(bones)}).limits({yaw!r}, {pitch!r}))")
        for bones, strength, delay, angle in self.trails:
            out.append(f".trail(geckolib::Trail::new({_list(bones)}).strength({strength!r}).delay({delay!r})"
                       f".max_angle({angle!r}))")
        if self.lean:
            bone, roll, pitch, during = self.lean
            names = [animations[a] for a in during if isinstance(animations.get(a), str)]
            only = f".during({_list(names)})" if names else ""
            out.append(f".lean(geckolib::Lean::new({json.dumps(bone)}).roll({roll!r}).pitch({pitch!r}){only})")
        lod = [f".animate_every({d!r}, {n})" for d, n in self.animate]
        lod += [".smooth()"] if self.animate else []
        lod += [f".hide_bones({d!r}, {_list(bones)})" for d, bones in self.hide]
        lod += [f".layers_until({self.glow_distance!r})"] if self.glow_distance is not None else []
        lod += [f".max_distance({self.max_distance!r})"] if self.max_distance is not None else []
        if lod:
            out.append(f".lod(geckolib::Lod::new().by_scale(){''.join(lod)})")
        if self.part_light:
            out.append(".part_light(true)")
        return "".join(f"\n                {line}" for line in out)


def _list(names: list) -> str:
    return f"&[{', '.join(json.dumps(n) for n in names)}]"


def bone_list(value, where: str, errors: list) -> list:
    """Uma lista de nomes de ossos, sem repetir."""
    if (not isinstance(value, list) or not 1 <= len(value) <= MAX_BONES or len(set(map(str, value))) != len(value)
            or not all(isinstance(b, str) and BONE_RE.fullmatch(b) for b in value)):
        errors.append(diagnostic(where, f"bones deve ser uma lista de 1 a {MAX_BONES} ossos do modelo, sem repetir"))
        return []
    return value


def read(render: dict, path: str, errors: list) -> RenderSpec:
    spec = RenderSpec()

    def number(table: dict, key: str, where: str, default, low: float, high: float):
        v = table.get(key, default)
        if v is default and key not in table:
            return default
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not low <= v <= high:
            errors.append(diagnostic(where, f"{key} deve ser um número de {low:g} a {high:g}"))
            return default
        return float(v)

    def table(key: str, keys: set) -> dict | None:
        v = render.get(key)
        if v is None:
            return None
        if not isinstance(v, dict):
            errors.append(diagnostic(path, f"[render.{key}] precisa ser uma tabela"))
            return None
        expect_keys(v, keys, f"{path} [render.{key}]", errors)
        return v

    def steps(lod: dict, key: str, keys: set) -> list:
        v = lod.get(key, [])
        where = f"{path} [render.lod].{key}"
        if not isinstance(v, list) or not all(isinstance(i, dict) for i in v):
            errors.append(diagnostic(where, f"{key} é uma lista de tabelas, cada uma com {' e '.join(sorted(keys, reverse=True))}"))
            return []
        for i in v:
            expect_keys(i, keys, where, errors)
            if "distance" not in i:
                errors.append(diagnostic(where, "distance é obrigatória"))
        return [(number(i, "distance", where, 0.0, 0, 1024), i, where) for i in v]

    look = table("look", {"bones", "max_yaw", "max_pitch"})
    if look is not None:
        where = f"{path} [render.look]"
        spec.look = (bone_list(look.get("bones"), where, errors), number(look, "max_yaw", where, 75.0, 0, 180),
                     number(look, "max_pitch", where, 60.0, 0, 90))
        if "head_bone" in render:
            errors.append(diagnostic(where, "use head_bone (um osso só) ou [render.look] (vários), não os dois"))

    trails = render.get("trail", [])
    if not isinstance(trails, list) or not all(isinstance(t, dict) for t in trails):
        errors.append(diagnostic(path, "escreva cada cauda como [[render.trail]], com colchetes duplos"))
        trails = []
    for t in trails:
        where = f"{path} [[render.trail]]"
        expect_keys(t, {"bones", "strength", "delay", "max_angle"}, where, errors)
        spec.trails.append((bone_list(t.get("bones"), where, errors), number(t, "strength", where, 1.0, -4, 4),
                            number(t, "delay", where, 8.0, 0.5, 100), number(t, "max_angle", where, 60.0, 0, 360)))

    lean = table("lean", {"bone", "roll", "pitch", "during"})
    if lean is not None:
        where = f"{path} [render.lean]"
        bone, during = lean.get("bone"), lean.get("during", [])
        if not isinstance(bone, str) or not BONE_RE.fullmatch(bone):
            errors.append(diagnostic(where, "bone é obrigatório: o osso do corpo, que leva os outros junto"))
        if not isinstance(during, list) or not all(isinstance(a, str) for a in during):
            errors.append(diagnostic(where, "during deve ser uma lista de chaves de [animations] do mob"))
            during = []
        spec.lean = (bone, number(lean, "roll", where, 20.0, 0, 90), number(lean, "pitch", where, 20.0, 0, 90), during)

    lod = table("lod", {"glow_distance", "max_distance", "animate", "hide"})
    if lod is not None:
        where = f"{path} [render.lod]"
        spec.glow_distance = number(lod, "glow_distance", where, None, 0, 1024)
        spec.max_distance = number(lod, "max_distance", where, None, 1, 1024)
        for distance, item, at in steps(lod, "animate", {"distance", "every"}):
            every = item.get("every")
            if isinstance(every, bool) or not isinstance(every, int) or not 2 <= every <= 20:
                errors.append(diagnostic(at, "every deve ser um inteiro de 2 a 20 (anima 1 quadro a cada tantos)"))
            spec.animate.append((distance, every))
        for distance, item, at in steps(lod, "hide", {"distance", "bones"}):
            spec.hide.append((distance, bone_list(item.get("bones"), at, errors)))

    light = render.get("part_light", False)
    if not isinstance(light, bool):
        errors.append(diagnostic(path, "[render].part_light deve ser true ou false"))
    spec.part_light = light is True
    return spec
