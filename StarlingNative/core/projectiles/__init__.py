"""Projéteis próprios (`behavior/projectiles/<nome>.toml`).

    name = "Bola de fogo"
    texture = "assets/textures/item/fire_ball.png"   # ou item = "ice_shard" (um item seu, que se arremessa)
    damage = 6
    speed = 1.5                    # blocos por tick, no :shoot()
    gravity = false                # voa reto
    trail = "minecraft:flame"
    fire_seconds = 3

    [explosion]
    power = 2

O script opcional é `behavior/scripts/projectiles/<nome>.lua` (api.PROJECTILE_EVENTS).

Como funciona: vira um tipo arremessado do Starling (cópia da bola de neve), desenhado como o item
dele. Sem `item`, o compilador cria um com o nome do projétil, fora da aba criativa. O que a bola de
neve não faz (rastro, efeitos, atravessar, scripts, :shoot()) é do projetil.rs, que só entra no mod
que precisa. A gravidade é ligada ou desligada, sem meio-termo: o jogo do jogador calcula o voo
sozinho e só conhece esses dois.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from ..behaviors.items import compile_item
from ..diagnostics import Diagnostic
from ..script.gerador.comum import rust_str
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"[a-z][a-z0-9_]{0,31}")
FULL_ID_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
KEYS = {"name", "texture", "model", "item", "damage", "speed", "spread", "gravity", "lifetime", "pierce",
        "fire_seconds", "trail", "hit_particles", "shoot_sound", "hit_sound", "effects", "explosion"}
# número: (padrão, mínimo, máximo)
NUMBERS = {"damage": (0, 0, 1000), "speed": (1.5, 0.05, 10), "spread": (0, 0, 100), "lifetime": (10, 0.05, 300),
           "fire_seconds": (0, 0, 300)}
IDS = ("trail", "hit_particles", "shoot_sound", "hit_sound")
# O que a cópia da bola de neve não faz sozinha: uma destas chaves já pede o projetil.rs.
EXTRAS = ("lifetime", "pierce", "fire_seconds", "trail", "hit_particles", "hit_sound", "effects", "explosion")


@dataclass
class Projectile:
    name: str
    path: str
    item: str = ""  # namespace:id do item que ele mostra
    own_item: bool = False  # o item foi criado pelo compilador (só um script o atira)
    numbers: dict = field(default_factory=dict)
    gravity: bool = True
    pierce: int = 0
    ids: dict = field(default_factory=dict)  # trail, hit_particles... -> id ou ""
    effects: list = field(default_factory=list)  # [(efeito, ticks, amplificador)]
    explosion: tuple | None = None  # (força, fogo, quebra blocos)
    extras: bool = False


def _numero(raw: Any, low: float, high: float) -> bool:
    return (isinstance(raw, (int, float)) and not isinstance(raw, bool) and math.isfinite(raw) and low <= raw <= high)


def _efeitos(raw: Any, path: str, errors: list[Diagnostic]) -> list[tuple[str, int, int]]:
    if not isinstance(raw, list):
        errors.append(_diag(path, "effects deve ser uma lista [{ effect = ..., level = ..., seconds = ... }]"))
        return []
    out = []
    for i, e in enumerate(raw):
        if not isinstance(e, dict):
            errors.append(_diag(path, f"effects[{i}] precisa ser uma tabela"))
            continue
        _expect_keys(e, {"effect", "level", "seconds"}, f"{path} effects[{i}]", errors)
        effect, level, seconds = e.get("effect"), e.get("level", 1), e.get("seconds", 5)
        if not isinstance(effect, str) or not FULL_ID_RE.fullmatch(effect):
            errors.append(_diag(path, f"effects[{i}].effect deve ser um id, ex.: \"minecraft:speed\""))
        elif isinstance(level, bool) or not isinstance(level, int) or not 1 <= level <= 256:
            errors.append(_diag(path, f"effects[{i}].level deve ser inteiro de 1 a 256 (1 = nível I)"))
        elif not _numero(seconds, 0.05, 100000):
            errors.append(_diag(path, f"effects[{i}].seconds deve ser um número maior que 0"))
        else:
            out.append((effect, round(seconds * 20), level - 1))
    return out


def _explosao(raw: Any, path: str, errors: list[Diagnostic]) -> tuple | None:
    if not isinstance(raw, dict):
        errors.append(_diag(path, "[explosion] precisa ser uma tabela com power"))
        return None
    _expect_keys(raw, {"power", "fire", "break_blocks"}, f"{path} [explosion]", errors)
    power, fire, breaks = raw.get("power"), raw.get("fire", False), raw.get("break_blocks", False)
    if not _numero(power, 0.1, 16):
        errors.append(_diag(path, "[explosion].power obrigatório: um número de 0.1 a 16 (creeper 3, TNT 4)"))
        return None
    for key, value in (("fire", fire), ("break_blocks", breaks)):
        if not isinstance(value, bool):
            errors.append(_diag(path, f"{key} deve ser true ou false"))
            return None
    return float(power), fire, breaks


def compile_projectile(path: str, data: bytes, namespace: str, item_ids: set[str], taken: set[str],
                       particles: set[str], files: dict[str, bytes], out: dict[str, bytes], lang: dict[str, str],
                       errors: list[Diagnostic]) -> Projectile | None:
    """Um projétil. `item_ids`: os itens de behavior/items/; `taken`: ids que o item criado não pode repetir."""
    name, before = PurePosixPath(path).stem, len(errors)
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo deve ter letras minúsculas, números ou underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if len(errors) > before:
        return None
    _expect_keys(doc, KEYS, path, errors)
    p = Projectile(name, path, extras=any(k in doc for k in EXTRAS))

    display = doc.get("name", name)
    if not isinstance(display, str) or not display.strip():
        errors.append(_diag(path, "name deve ser texto não vazio"))
    else:
        lang[f"entity.{namespace}.{name}"] = display

    for key, (default, low, high) in NUMBERS.items():
        value = doc.get(key, default)
        if not _numero(value, low, high):
            errors.append(_diag(path, f"{key} deve ser um número de {low} a {high}"))
            value = default
        p.numbers[key] = float(value)
    p.gravity, p.pierce = doc.get("gravity", True), doc.get("pierce", 0)
    if not isinstance(p.gravity, bool):
        errors.append(_diag(path, "gravity deve ser true ou false"))
    elif not p.gravity:
        p.extras = True
    if isinstance(p.pierce, bool) or not isinstance(p.pierce, int) or not 0 <= p.pierce <= 100:
        errors.append(_diag(path, "pierce deve ser um inteiro de 0 a 100"))
    for key in IDS:
        value = doc.get(key, "")
        if key in doc and (not isinstance(value, str) or not FULL_ID_RE.fullmatch(value)):
            errors.append(_diag(path, f"{key} deve ser um id, ex.: " +
                                ('"minecraft:entity.blaze.shoot"' if key.endswith("sound") else '"minecraft:flame"')))
        elif not key.endswith("sound") and value.startswith(f"{namespace}:") and value not in particles:
            errors.append(_diag(path, f"{key} '{value}' não existe em behavior/particles/"))
        p.ids[key] = value
    if "effects" in doc:
        p.effects = _efeitos(doc["effects"], path, errors)
    if "explosion" in doc:
        p.explosion = _explosao(doc["explosion"], path, errors)

    item = doc.get("item")
    if item is not None:
        item = item.removeprefix(f"{namespace}:") if isinstance(item, str) else item
        for key in ("texture", "model"):
            if key in doc:
                errors.append(_diag(path, f"use item ou {key}, não os dois: com item, o projétil tem a cara do item"))
        if not isinstance(item, str) or item not in item_ids:
            errors.append(_diag(path, "item deve ser o id de um item seu, de behavior/items/; para outro visual, "
                                      "use texture"))
    elif "texture" not in doc:
        errors.append(_diag(path, "falta a aparência: texture (um PNG) ou item (um item seu)"))
    elif name in taken:
        errors.append(_diag(path, f"já existe um item ou bloco '{name}'; mude o nome do projétil, ou use item"))
    else:
        item, p.own_item = name, True
        toml = {"name": display, "template": "minecraft:stick", "texture": doc["texture"], "model": doc.get("model")}
        linhas = "\n".join(f"{k} = {json.dumps(v, ensure_ascii=False)}" for k, v in toml.items() if v is not None)
        compile_item(path, linhas.encode(), namespace, files, out, errors, _diag)
    if len(errors) > before:
        return None
    p.item = f"{namespace}:{item}"
    record = {"template": "minecraft:snowball", "item": p.item, "damage": p.numbers["damage"]}
    out[f"data/{namespace}/sunrise/entity_type/{name}.json"] = (json.dumps(record, indent=2) + "\n").encode()
    return p


def check_projectiles(projectiles: list[Projectile], mob_ids: set[str], errors: list[Diagnostic]) -> None:
    """O que só dá para conferir com todos na mão."""
    owner: dict[str, str] = {}
    for p in projectiles:
        if p.name in mob_ids:
            errors.append(_diag(p.path, f"já existe um mob '{p.name}'; mude o nome de um dos dois"))
        if p.item in owner:
            errors.append(_diag(p.path, f"o item '{p.item}' já é do projétil {owner[p.item]}; um item só arremessa "
                                        "um projétil"))
        owner.setdefault(p.item, p.path)


def _linha(p: Projectile, namespace: str) -> str:
    n = p.numbers
    explosao = "None" if p.explosion is None else (
        f"Some(({p.explosion[0]!r}, {str(p.explosion[1]).lower()}, {str(p.explosion[2]).lower()}))")
    efeitos = ", ".join(f"({rust_str(e)}, {t}, {a})" for e, t, a in p.effects)
    return (f"    Projetil {{ tipo: {rust_str(f'{namespace}:{p.name}')}, item: {rust_str(p.item)}, "
            f"dano: {n['damage']!r}, velocidade: {n['speed']!r}, desvio: {n['spread']!r}, "
            f"gravidade: {str(p.gravity).lower()}, vida: {max(1, round(n['lifetime'] * 20))}, atravessa: {p.pierce}, "
            f"fogo: {round(n['fire_seconds'] * 20)}, "
            f"rastro: {rust_str(p.ids['trail'])}, estilhaco: {rust_str(p.ids['hit_particles'])}, "
            f"som_tiro: {rust_str(p.ids['shoot_sound'])}, som_impacto: {rust_str(p.ids['hit_sound'])}, "
            f"efeitos: &[{efeitos}], explosao: {explosao} }},")


def module_source(projectiles: list[Projectile], namespace: str, scripts: list, has_runtime: bool) -> str:
    """src/sm_projetil.rs. `scripts`: [(índice do projétil, ScriptResult)]."""
    def bracos(evento: str, chamada: str) -> str:
        return "".join(f"\n        {i} => crate::{s.module}::{evento}({chamada})," for i, s in scripts if evento in s.events)

    fonte = Path(__file__).with_name("projetil.rs").read_text(encoding="utf-8")
    if not has_runtime:  # sem scripts não há sm_rt nem quem chame :shoot()
        fonte = fonte.split("// ---- Ponte para os scripts")[0]
    trocas = {
        "PROJETEIS": "\n" + "\n".join(_linha(p, namespace) for p in projectiles) + "\n",
        "ON_LAUNCH": bracos("on_launch", "h, e, dono"), "ON_TICK": bracos("on_tick", "h, e"),
        "ON_EXPIRE": bracos("on_expire", "h, e"),
        "ON_HIT": bracos("on_hit", "h, e, Some(alvo), dono"),
        "ON_HIT_BLOCK": "".join(
            f"\n        {i} => {{\n            let id = crate::sm_rt::block_at(&*h, Some(e), crate::sm_rt::Pt::V(centro));\n"
            f"            crate::{s.module}::on_hit_block(h, e, centro, &id, dono)\n        }}"
            for i, s in scripts if "on_hit_block" in s.events),
        "ESQUECER": "".join(f"\n        {i} => crate::{s.module}::leave(id)," for i, s in scripts),
    }
    for nome, texto in trocas.items():
        fonte = fonte.replace(f"/*{nome}*/", texto)
    return fonte
