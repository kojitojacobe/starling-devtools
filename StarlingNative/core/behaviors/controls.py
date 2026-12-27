"""Controles de animação de mobs GeckoLib: `behavior/controls/<mob>.toml`.

    mob = "new_mob"
    controller = "locomotion"
    transition_ticks = 5
    speed = 1.0                  # velocidade de todas as animações deste controlador
    easing = "easeInOutSine"     # curva para todos os keyframes (padrão: a do arquivo)
    run_threshold = 0.6          # acima disso (0 a 1, quanto as pernas mexem) é "running"
    order = ["dead", "hurt", "running", "moving"]   # prioridade (padrão: STATE_ORDER)

    [when]                       # estado -> animação de [animations] do mob
    idle = "idle"
    moving = "walk"
    dead = { animation = "death", mode = "hold" }   # loop | once | hold

    [triggers]                   # tocadas pelos scripts: mob:play_animation("rugido")
    rugido = "roar"
    furioso = { animation = "angry", mode = "loop" }
    sopro = { animation = "breath", mode = "loop", bones = ["neck"] }   # só o pescoço e o que vem nele

    [render]
    head_bone = "head"           # osso que olha para onde a cabeça olha
    death_rotation = 0           # graus que tomba ao morrer (padrão 90)
    keyframe_sounds = true       # toca os sound_effects das animações
    hurt_tint = true             # fica vermelho ao levar dano
    # e part_light, [render.look], [[render.trail]], [render.lean] e [render.lod]: render.py
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from ..diagnostics import Diagnostic
from . import render as body
from ..validation.common import diagnostic, expect_keys, parse_toml

ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")

# Situações que o próprio desenho informa (condição em core/native/librs.py).
RENDER_STATES = {
    "idle": "parado (obrigatório)",
    "moving": "andando (obrigatório)",
    "running": "andando rápido (limiar em run_threshold)",
    "dead": "morrendo",
    "hurt": "piscando vermelho depois de levar dano",
    "in_water": "dentro da água",
    "swimming": "na pose de nado",
    "baby": "filhote",
    "crouching": "agachado",
    "sleeping": "dormindo",
    "sitting": "sentado",
    "flying": "planando (élitro)",
    "looking_up": "com a cabeça virada para cima (mais de 30 graus)",
    "looking_down": "com a cabeça virada para baixo (mais de 30 graus)",
    "upside_down": "de cabeça para baixo (nome Dinnerbone ou Grumm)",
    "roaring": "na pose de rugido (Warden)",
    "sniffing": "na pose de farejar (Warden)",
    "emerging": "saindo do chão (Warden)",
    "digging": "entrando no chão (Warden)",
    "long_jumping": "no salto longo (cabra, sapo, Breeze)",
    "spinning": "no giro do tridente com Correnteza",
}
# Situações que só o servidor conhece: core/script/estado.rs calcula e manda (até 32, um bit cada).
SERVER_STATES = {
    "attacking": "acabou de acertar um golpe (meio segundo)",
    "has_target": "tem um alvo",
    "chasing": "tem um alvo e está andando",
    "on_fire": "pegando fogo",
    "in_lava": "dentro da lava",
    "under_water": "com a cabeça debaixo da água",
    "jumping": "fora do chão, subindo",
    "falling": "fora do chão, descendo",
    "climbing": "subindo escada ou trepadeira",
    "riding": "montado em algo",
    "ridden": "com alguém montado nele",
    "low_health": "com 25% da vida ou menos",
    "frozen": "congelando (neve fofa)",
    "using_item": "usando um item (arco, comida...)",
    "blocking": "bloqueando com escudo",
    "tamed": "domesticado",
    "holding_item": "com um item na mão principal",
    "armored": "vestindo alguma armadura",
}
STATES = {**RENDER_STATES, **SERVER_STATES}
# Ordem padrão: o primeiro estado verdadeiro escolhe a animação; idle quando nenhum é. Do mais
# urgente ao mais calmo: depois de moving, só o que troca a animação de quem está parado.
STATE_ORDER = (
    "dead", "emerging", "digging", "roaring", "sniffing", "sleeping", "hurt", "attacking", "spinning", "long_jumping",
    "flying", "in_lava", "swimming", "under_water", "in_water", "climbing", "riding", "sitting", "jumping", "falling",
    "blocking", "using_item", "on_fire", "frozen", "upside_down", "crouching", "baby", "chasing", "running", "moving",
    "ridden", "has_target", "low_health", "holding_item", "armored", "tamed", "looking_up", "looking_down")
MODES = ("loop", "once", "hold")
# Padrão de cada estado sem `mode`: morrer para no último quadro, o resto repete.
DEFAULT_MODE = {"dead": "hold"}
EASINGS = {"linear", "step", "catmullrom"} | {
    f"{k}{c}" for k in ("easein", "easeout", "easeinout")
    for c in ("sine", "quad", "cubic", "quart", "quint", "expo", "circ", "back", "elastic", "bounce")}


@dataclass(frozen=True)
class Anim:
    alias: str  # chave em [animations]
    mode: str  # loop | once | hold
    bones: tuple = ()  # gatilho que só mexe nestes ossos e nos filhos deles; vazio = todos


@dataclass
class ControlSpec:
    mob: str
    controller: str
    transition_ticks: int
    states: dict[str, Anim]
    path: str
    speed: float = 1.0
    easing: str | None = None
    run_threshold: float = 0.6
    order: tuple[str, ...] = STATE_ORDER
    triggers: dict[str, Anim] = field(default_factory=dict)
    trigger_transition: int = 2
    head_bone: str | None = None
    death_rotation: float | None = None
    keyframe_sounds: bool = True
    hurt_tint: bool = True
    render: body.RenderSpec = field(default_factory=body.RenderSpec)


def _anim(value, where: str, default_mode: str, errors: list[Diagnostic], trigger: bool = False) -> Anim | None:
    """`"walk"` ou `{ animation = "walk", mode = "loop" }`."""
    bones = ()
    if isinstance(value, str):
        alias, mode = value, default_mode
    elif isinstance(value, dict):
        expect_keys(value, {"animation", "mode", "bones"} if trigger else {"animation", "mode"}, where, errors)
        if trigger and "bones" in value:
            bones = tuple(body.bone_list(value["bones"], where, errors))
        alias, mode = value.get("animation"), value.get("mode", default_mode)
    else:
        errors.append(diagnostic(where, "use o nome de uma animação de [animations] ou { animation = ..., mode = ... }"))
        return None
    if not isinstance(alias, str) or not ID_RE.fullmatch(alias):
        errors.append(diagnostic(where, "animation deve ser uma chave de [animations] do mob"))
        return None
    if mode not in MODES:
        errors.append(diagnostic(where, f"mode deve ser um de: {', '.join(MODES)}"))
        return None
    return Anim(alias, mode, bones)


def parse_control(path: str, data: bytes, errors: list[Diagnostic]) -> ControlSpec | None:
    control = parse_toml(data, path, errors)
    expect_keys(control, {"mob", "controller", "transition_ticks", "speed", "easing", "run_threshold", "order",
                          "when", "triggers", "trigger_transition", "render"}, path, errors)
    start = len(errors)

    mob = control.get("mob")
    if not isinstance(mob, str) or not ID_RE.fullmatch(mob):
        errors.append(diagnostic(path, "mob obrigatório; informe o id do mob em letras minúsculas, números ou underscore"))
    elif Path(path).stem != mob:
        errors.append(diagnostic(path, "o nome do arquivo deve corresponder ao id declarado em 'mob'"))

    controller = control.get("controller", "locomotion")
    if not isinstance(controller, str) or not ID_RE.fullmatch(controller) or controller == "acoes":
        errors.append(diagnostic(path, "controller deve conter letras minúsculas, números ou underscore "
                                       "(\"acoes\" é o dos gatilhos)"))

    def ticks(key: str, default: int) -> int:
        v = control.get(key, default)
        if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v <= 200:
            errors.append(diagnostic(path, f"{key} deve ser um inteiro entre 0 e 200"))
            return default
        return v

    transition = ticks("transition_ticks", 5)
    trigger_transition = ticks("trigger_transition", 2)

    speed = control.get("speed", 1.0)
    if isinstance(speed, bool) or not isinstance(speed, (int, float)) or not math.isfinite(speed) or not 0 < speed <= 10:
        errors.append(diagnostic(path, "speed deve ser um número maior que 0 e até 10 (1 = normal)"))
        speed = 1.0

    easing = control.get("easing")
    if easing is not None and (not isinstance(easing, str) or easing.lower() not in EASINGS):
        errors.append(diagnostic(path, "easing desconhecido; use linear, step, catmullrom ou easeIn/easeOut/easeInOut "
                                       "+ Sine, Quad, Cubic, Quart, Quint, Expo, Circ, Back, Elastic, Bounce"))
        easing = None

    run = control.get("run_threshold", 0.6)
    if isinstance(run, bool) or not isinstance(run, (int, float)) or not 0 < run < 1:
        errors.append(diagnostic(path, "run_threshold deve ser um número entre 0 e 1 (quanto as pernas mexem)"))
        run = 0.6

    raw_states = control.get("when", {})
    if not isinstance(raw_states, dict):
        errors.append(diagnostic(path, "[when] precisa ser uma tabela TOML"))
        raw_states = {}
    if "attack" in raw_states:
        errors.append(diagnostic(path + " [when]", "a situação de ataque se chama 'attacking'"))
    for state in sorted(set(raw_states) - set(STATES) - {"attack"}):
        errors.append(diagnostic(path + " [when]", f"estado desconhecido '{state}'; aceitos: {', '.join(STATES)}"))
    states: dict[str, Anim] = {}
    for state in STATES:
        if state in raw_states:
            a = _anim(raw_states[state], f"{path} [when].{state}", DEFAULT_MODE.get(state, "loop"), errors)
            if a:
                states[state] = a
    if not {"idle", "moving"}.issubset(raw_states):
        errors.append(diagnostic(path, "[when] precisa declarar idle e moving; os outros estados são opcionais"))

    order = control.get("order")
    if order is None:
        order_t = STATE_ORDER
    elif not isinstance(order, list) or not all(isinstance(s, str) for s in order):
        errors.append(diagnostic(path, "order deve ser uma lista de estados"))
        order_t = STATE_ORDER
    else:
        bad = [s for s in order if s not in STATES or s == "idle"]
        if bad:
            errors.append(diagnostic(path, f"order: estados inválidos {bad} (idle é o que sobra, fica fora)"))
        if len(set(order)) != len(order):
            errors.append(diagnostic(path, "order tem estados repetidos"))
        missing = [s for s in states if s != "idle" and s not in order]
        if missing:
            errors.append(diagnostic(path, f"order precisa listar todos os estados de [when] (faltam: {', '.join(missing)})"))
        order_t = tuple(s for s in order if s in STATES and s != "idle")

    raw_triggers = control.get("triggers", {})
    if not isinstance(raw_triggers, dict):
        errors.append(diagnostic(path, "[triggers] precisa ser uma tabela nome = animação"))
        raw_triggers = {}
    triggers: dict[str, Anim] = {}
    for name, value in raw_triggers.items():
        if not ID_RE.fullmatch(name):
            errors.append(diagnostic(path, f"gatilho '{name}': use letras minúsculas, números e underscore"))
            continue
        a = _anim(value, f"{path} [triggers].{name}", "once", errors, True)
        if a:
            triggers[name] = a

    render = control.get("render", {})
    if not isinstance(render, dict):
        errors.append(diagnostic(path, "[render] precisa ser uma tabela"))
        render = {}
    expect_keys(render, {"head_bone", "death_rotation", "keyframe_sounds", "hurt_tint", *body.KEYS}, path + " [render]", errors)
    head = render.get("head_bone")
    if head is not None and (not isinstance(head, str) or not body.BONE_RE.fullmatch(head)):
        errors.append(diagnostic(path, "[render].head_bone deve ser o nome de um osso do modelo"))
        head = None
    rot = render.get("death_rotation")
    if rot is not None and (isinstance(rot, bool) or not isinstance(rot, (int, float)) or not 0 <= rot <= 360):
        errors.append(diagnostic(path, "[render].death_rotation deve ser um número de 0 a 360 (graus)"))
        rot = None
    flags = {}
    for key in ("keyframe_sounds", "hurt_tint"):
        v = render.get(key, True)
        if not isinstance(v, bool):
            errors.append(diagnostic(path, f"[render].{key} deve ser true ou false"))
            v = True
        flags[key] = v
    spec = body.read(render, path, errors)

    if len(errors) > start:
        return None
    return ControlSpec(mob, controller, transition, states, path, float(speed), easing, float(run), order_t,
                       triggers, trigger_transition, head, None if rot is None else float(rot), render=spec, **flags)
