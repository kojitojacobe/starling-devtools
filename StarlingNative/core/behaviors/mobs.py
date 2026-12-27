"""Validação e geração de entidades vivas baseadas em templates."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path, PurePosixPath
from typing import Any

from ..archive.reader import safe_zip_name
from ..diagnostics import Diagnostic
from .. import spawn_egg as _spawn_egg
from . import variants as _variants
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
NAMESPACE_ID_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
TAG_ID_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
ATTRIBUTES = {
    "minecraft:max_health", "minecraft:movement_speed", "minecraft:attack_damage",
    "minecraft:follow_range", "minecraft:knockback_resistance", "minecraft:armor",
    "minecraft:armor_toughness", "minecraft:step_height", "minecraft:spawn_reinforcements",
    "minecraft:scale",
}
LIVING_BASES = {
    "minecraft:cat",
    "minecraft:drowned",
    "minecraft:parrot",
    "minecraft:skeleton",
    "minecraft:villager",
    "minecraft:wandering_trader",
    "minecraft:wolf",
    "minecraft:zombie",
}

def safe_output_path(ref: Any, source: str, errors: list[Diagnostic]) -> str | None:
    if not isinstance(ref, str) or not ref:
        errors.append(_diag(source, "referência de asset obrigatória e deve ser um caminho relativo"))
        return None
    if not safe_zip_name(ref):
        errors.append(_diag(source, f"caminho de asset inválido: {ref!r}"))
        return None
    if not ref.startswith("assets/"):
        errors.append(_diag(source, f"asset deve estar dentro de assets/: {ref}"))
        return None
    return ref

def loot_entries_from(drops: list, path: str, errors: list[Diagnostic], where: str = "drops") -> list[dict[str, Any]]:
    """Entradas de loot table a partir de [[drops]] (item, min_count, max_count, chance)."""
    loot_entries: list[dict[str, Any]] = []
    for index, drop in enumerate(drops):
        if not isinstance(drop, dict):
            errors.append(_diag(path, f"drops[{index}] deve ser uma tabela"))
            continue
        _expect_keys(drop, {"item", "min_count", "max_count", "chance"}, f"{path} [[drops]] #{index + 1}", errors)
        item = drop.get("item")
        if not isinstance(item, str) or not NAMESPACE_ID_RE.fullmatch(item):
            errors.append(_diag(path, f"drops[{index}].item deve ser um id namespace:caminho"))
            continue
        minimum = drop.get("min_count", 1)
        maximum = drop.get("max_count", minimum)
        if isinstance(minimum, bool) or not isinstance(minimum, int) or not 0 <= minimum <= 2_147_483_647:
            errors.append(_diag(path, f"drops[{index}].min_count deve ser inteiro entre 0 e 2147483647")); continue
        if isinstance(maximum, bool) or not isinstance(maximum, int) or not minimum <= maximum <= 2_147_483_647:
            errors.append(_diag(path, f"drops[{index}].max_count deve ser inteiro entre min_count e 2147483647")); continue
        entry: dict[str, Any] = {"type": "minecraft:item", "name": item}
        if minimum != 1 or maximum != 1:
            entry["modifier"] = [{"type": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": minimum, "max": maximum}}]
        chance = drop.get("chance")
        if chance is not None:
            if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not math.isfinite(chance) or not 0 <= chance <= 1:
                errors.append(_diag(path, f"drops[{index}].chance deve ser número entre 0 e 1")); continue
            entry["condition"] = {"type": "minecraft:random_chance", "chance": float(chance)}
        loot_entries.append(entry)
    return loot_entries


def read_hitboxes(raw: Any, path: str, errors: list[Diagnostic]) -> list[tuple[float, ...]]:
    """[[hitboxes]]: partes do corpo que recebem golpes -> [(lado, altura, frente, tamanho, dano)]."""
    if not isinstance(raw, list) or not 1 <= len(raw) <= 16 or not all(isinstance(h, dict) for h in raw):
        errors.append(_diag(path, "hitboxes deve ser uma lista [[hitboxes]] de 1 a 16 partes, com position e size"))
        return []
    numero = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)  # noqa: E731
    out = []
    for i, h in enumerate(raw, 1):
        where = f"{path} [[hitboxes]] nº {i}"
        _expect_keys(h, {"name", "position", "size", "damage"}, where, errors)
        pos, size, damage = h.get("position"), h.get("size"), h.get("damage", 1)
        if "name" in h and not isinstance(h["name"], str):
            errors.append(_diag(where, "name deve ser texto"))
        if not isinstance(pos, list) or len(pos) != 3 or not all(numero(v) and abs(v) <= 32 for v in pos):
            errors.append(_diag(where, "position obrigatório: [lado, altura, frente], em blocos a partir dos pés (até 32)"))
        elif not numero(size) or not 0 < size <= 8:
            errors.append(_diag(where, "size obrigatório: o lado da caixa, em blocos (maior que 0, até 8)"))
        elif not numero(damage) or not 0 <= damage <= 100:
            errors.append(_diag(where, "damage deve ser um número de 0 a 100 (por quanto o dano é multiplicado)"))
        else:
            out.append((*map(float, pos), float(size), float(damage)))
    return out


def _validate_rules(entity: dict, visual: dict, path: str, files: dict[str, bytes], errors: list[Diagnostic]) -> None:
    """size/persistent/convert/immune e [visual].glow: viram código (hooks), não JSON."""
    size = entity.get("size")
    if size is not None and (not isinstance(size, list) or len(size) not in (2, 3)
                             or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                                        and 0 < v <= 64 for v in size)):
        errors.append(_diag(path, "size deve ser [largura, altura] ou [largura, altura, olhos], "
                                  "em blocos (maior que 0, até 64)"))
    for key in ("persistent", "convert"):
        if key in entity and not isinstance(entity[key], bool):
            errors.append(_diag(path, f"{key} deve ser true ou false"))
    seats = entity.get("seats")
    if seats is not None and (not isinstance(seats, list) or not 1 <= len(seats) <= 8
                              or not all(isinstance(s, list) and len(s) == 3 and all(
                                  isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                                  and abs(v) <= 32 for v in s) for s in seats)):
        errors.append(_diag(path, "seats deve ser uma lista de 1 a 8 lugares [lado, altura, frente], em blocos a partir "
                                  "dos pés (até 32), ex.: [[0, 1.2, 0.3]]"))
    if "hitboxes" in entity:
        read_hitboxes(entity["hitboxes"], path, errors)
    immune = entity.get("immune")
    if immune is not None and (not isinstance(immune, list)
                               or not all(isinstance(v, str) and NAMESPACE_ID_RE.fullmatch(v) for v in immune)):
        errors.append(_diag(path, "immune deve ser uma lista de tipos de dano, ex.: [\"minecraft:fall\"]"))
    glow = visual.get("glow")
    if glow is not None:
        if (not isinstance(glow, str) or not glow.startswith("assets/textures/") or not glow.endswith(".png")
                or glow not in files):
            errors.append(_diag(path, "[visual].glow deve apontar para um PNG existente em assets/textures/ "
                                      "(as partes que brilham no escuro)"))
    if not isinstance(visual.get("billboard", False), bool):
        errors.append(_diag(path, "[visual].billboard deve ser true ou false"))
    if not isinstance(visual.get("translucent", False), bool):
        errors.append(_diag(path, "[visual].translucent deve ser true ou false"))
    held_items(visual, path, errors)
    _variants.read_layers(visual, path, files, errors, _diag)
    _variants.read(visual, path, files, errors, _diag)
    options = _variants.read_options(visual, path, files, errors, _diag)
    if "layers" in visual and "variants" not in visual and not options:
        errors.append(_diag(path, "[visual.layers] só aparece nas aparências de [visual.variants]; declare ao menos uma"))
    script = entity.get("script")
    if script is not None and (not isinstance(script, str) or not re.fullmatch(r"scripts/mobs/[a-z0-9_]+\.lua", script)
                               or f"behavior/{script}" not in files):
        errors.append(_diag(path, "script deve apontar para um arquivo existente de behavior/scripts/mobs/, "
                                  "ex.: \"scripts/mobs/dragao.lua\""))


# O item na mão, preso a um osso: chave de [visual] -> (mão secundária?, lugar padrão em pixels, desenho)
HELD_ITEMS = {"held_item": (False, [1, -10, -2]), "offhand_item": (True, [-1, -10, -2])}
HELD_DISPLAYS = {"hand": None, "ground": "Ground", "head": "Head", "fixed": "Fixed", "none": "None"}


def held_items(visual: dict, path: str, errors: list) -> list[tuple]:
    """[(secundária, osso, lugar em blocos, giro, escala, ItemDisplayContext)] de [visual.held_item] e offhand_item."""
    out = []
    for key, (off, place) in HELD_ITEMS.items():
        raw = visual.get(key)
        if raw is None:
            continue
        where = f"[visual.{key}]"
        if not isinstance(raw, dict):
            errors.append(_diag(path, f"{where} precisa ser uma tabela"))
            continue
        _expect_keys(raw, {"bone", "offset", "rotation", "scale", "display"}, f"{path} {where}", errors)
        if not isinstance(raw.get("bone"), str) or not raw["bone"]:
            errors.append(_diag(path, f"{where}: bone é obrigatório: o osso do modelo que segura o item"))
            continue
        vecs = []
        for name, default in (("offset", place), ("rotation", [-90, 0, 0])):
            v = raw.get(name, default)
            if (not isinstance(v, list) or len(v) != 3
                    or not all(isinstance(n, (int, float)) and not isinstance(n, bool) and abs(n) <= 1000 for n in v)):
                errors.append(_diag(path, f"{where}: {name} deve ter três números, ex.: [0, -10, 0]"))
                v = default
            vecs.append(v)
        scale = raw.get("scale", 1.0)
        if not isinstance(scale, (int, float)) or isinstance(scale, bool) or not 0 < scale <= 32:
            errors.append(_diag(path, f"{where}: scale deve ser maior que 0 e até 32"))
            scale = 1.0
        display = raw.get("display", "hand")
        if display not in HELD_DISPLAYS:
            errors.append(_diag(path, f"{where}: display deve ser um destes: {', '.join(HELD_DISPLAYS)}"))
            display = "hand"
        mode = HELD_DISPLAYS[display] or ("ThirdPersonLeftHand" if off else "ThirdPersonRightHand")
        out.append((off, raw["bone"], [n / 16 for n in vecs[0]], vecs[1], scale, mode))
    return out


# As chaves do topo do arquivo; o resto são tabelas.
ENTITY_KEYS = {"id", "name", "base", "allowed_in_peaceful", "invulnerable", "shadow_radius", "shadow_strength", "tags",
               "spawn_egg", "size", "persistent", "convert", "immune", "spectator_shader", "seats", "hitboxes", "script"}


def _validate_mob(path: str, data: bytes, manifest: dict[str, Any], files: dict[str, bytes], out: dict[str, bytes], errors: list[Diagnostic]) -> None:
    mob = _parse_toml(data, path, errors)
    _expect_keys(mob, ENTITY_KEYS | {"attributes", "visual", "animations", "sounds", "drops", "ai"}, path, errors)
    ai = mob.get("ai", {})
    if not isinstance(ai, dict):
        errors.append(_diag(path, "[ai] precisa ser uma tabela"))
        ai = {}
    _expect_keys(ai, {"vanilla_goals", "vanilla_targets"}, path + " [ai]", errors)
    for key in ("vanilla_goals", "vanilla_targets"):
        if key in ai and not isinstance(ai[key], bool):
            errors.append(_diag(path, f"[ai].{key} deve ser true ou false"))
    attrs = mob.get("attributes", {})
    drops = mob.get("drops", [])
    visual = mob.get("visual", {})
    if not isinstance(attrs, dict): attrs = {}; errors.append(_diag(path, "[attributes] precisa ser uma tabela"))
    if not isinstance(visual, dict): visual = {}; errors.append(_diag(path, "[visual] precisa ser uma tabela"))
    if not isinstance(drops, list):
        errors.append(_diag(path, "drops deve ser uma lista de tabelas [[drops]]"))
        drops = []
    animations = mob.get("animations", {})
    if not isinstance(animations, dict): animations = {}; errors.append(_diag(path, "[animations] precisa ser uma tabela"))
    _expect_keys(attrs, ATTRIBUTES, path + " [attributes]", errors)
    _expect_keys(visual, {"texture", "model", "animation", "glow", "billboard", "translucent", "variants", "layers", *HELD_ITEMS}, path + " [visual]", errors)
    # idle e walk são obrigatórios; outros nomes livres (run, roar...) servem aos controls e gatilhos.
    for key in animations:
        if not ID_RE.fullmatch(str(key)):
            errors.append(_diag(path, f"[animations]: nome '{key}' inválido; use letras minúsculas, números e underscore"))
    animation_keys = {"idle", "walk"} | {k for k in animations if ID_RE.fullmatch(str(k))}
    name = mob.get("id", Path(path).stem.lower())
    if not isinstance(name, str) or not ID_RE.fullmatch(name):
        errors.append(_diag(path, "id obrigatório; use letras minúsculas, números e underscore"))
        name = Path(path).stem.lower()
    base = mob.get("base")
    if base not in LIVING_BASES:
        errors.append(_diag(
            path,
            "base deve ser um template vivo aceito pelo Starling: "
            + ", ".join(sorted(LIVING_BASES)),
        ))
    if "name" in mob and (not isinstance(mob["name"], str) or not mob["name"].strip()):
        errors.append(_diag(path, "name deve ser texto não vazio"))
    if "allowed_in_peaceful" in mob and not isinstance(mob["allowed_in_peaceful"], bool):
        errors.append(_diag(path, "allowed_in_peaceful deve ser booleano"))
    if "invulnerable" in mob and not isinstance(mob["invulnerable"], bool):
        errors.append(_diag(path, "invulnerable deve ser booleano"))
    if "spectator_shader" in mob and (not isinstance(mob["spectator_shader"], str) or not re.fullmatch(
            r"(minecraft:)?[a-z0-9_]+", mob["spectator_shader"])):
        errors.append(_diag(path, "spectator_shader deve ser o nome de um filtro de assets/shaders/ ou um "
                                  "efeito do Minecraft, ex.: \"minecraft:creeper\""))
    _validate_rules(mob, visual, path, files, errors)
    egg_spec = _spawn_egg.validate(mob.get("spawn_egg"), path, files, errors)
    entity_tags = mob.get("tags", [])
    if not isinstance(entity_tags, list):
        errors.append(_diag(path, "tags deve ser uma lista de ids namespace:caminho"))
        entity_tags = []
    elif any(not isinstance(tag, str) or not TAG_ID_RE.fullmatch(tag) for tag in entity_tags):
        errors.append(_diag(path, "cada valor de tags deve ser um id namespace:caminho válido"))
    elif len(set(entity_tags)) != len(entity_tags):
        errors.append(_diag(path, "tags não pode repetir ids"))
    for key in ("shadow_radius", "shadow_strength"):
        if key in mob:
            value = mob[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                errors.append(_diag(path, f"{key} deve ser número finito e não negativo"))
    if manifest.get("uses_geckolib") and not visual:
        errors.append(_diag(path, "uses_geckolib = true requer [visual] com textura, modelo e animação"))
    if visual and not manifest.get("uses_geckolib"):
        errors.append(_diag(path, "[visual] usa arquivos geo; defina uses_geckolib = true ou remova [visual] para herdar o visual da entidade base"))
    json_attrs: dict[str, float] = {}
    for key, value in attrs.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            errors.append(_diag(path, f"atributo {key} deve ser número finito"))
        elif value < 0:
            errors.append(_diag(path, f"atributo {key} não pode ser negativo"))
        else:
            json_attrs[key] = value
    for kind in ("texture", "model", "animation"):
        if not visual:
            break
        if kind not in visual:
            errors.append(_diag(path, f"[visual].{kind} obrigatório quando [visual] é declarado"))
            continue
        ref = safe_output_path(visual[kind], path, errors)
        if ref:
            if ref not in files:
                errors.append(_diag(path, f"[visual].{kind} aponta para arquivo inexistente: {ref}"))
            expected = {"texture": ("textures", ".png"), "model": ("geo", ".geo.json"), "animation": ("animations", ".animation.json")}[kind]
            if len(PurePosixPath(ref).parts) < 3 or PurePosixPath(ref).parts[1] != expected[0] or not ref.endswith(expected[1]):
                errors.append(_diag(path, f"[visual].{kind} deve apontar para assets/{expected[0]}/ e terminar em {expected[1]}"))
            if kind == "animation" and ref in files:
                try:
                    animation_file = json.loads(files[ref].decode("utf-8"))
                    available = animation_file.get("animations", {}) if isinstance(animation_file, dict) else {}
                    for state in sorted(animation_keys):
                        animation_id = animations.get(state)
                        if state in {"idle", "walk"} and (not isinstance(animation_id, str) or not animation_id):
                            errors.append(_diag(path, f"[animations].{state} obrigatório; informe o id GeckoLib que será tocado"))
                        elif state in animations and (not isinstance(animation_id, str) or animation_id not in available):
                            errors.append(_diag(path, f"[animations].{state} '{animation_id}' não existe em {ref}"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    pass  # O validador JSON global já relata o erro de sintaxe.
    sounds = mob.get("sounds")
    if sounds is not None:
        if not isinstance(sounds, dict):
            errors.append(_diag(path, "[sounds] precisa ser uma tabela"))
        else:
            _expect_keys(sounds, {"ambient", "hurt", "death", "step"}, path + " [sounds]", errors)
            for key, value in sounds.items():
                if not isinstance(value, str) or (value != "none" and not NAMESPACE_ID_RE.fullmatch(value)):
                    errors.append(_diag(path, f"[sounds].{key} deve ser 'none' ou um id namespace:caminho"))
    out_json: dict[str, Any] = {"template": base if isinstance(base, str) else "minecraft:zombie"}
    if json_attrs:
        out_json["attributes"] = json_attrs
    if isinstance(mob.get("seats"), list):
        out_json["passenger_attachments"] = mob["seats"]
    if "allowed_in_peaceful" in mob:
        out_json["allowed_in_peaceful"] = mob["allowed_in_peaceful"]
    for key in ("shadow_radius", "shadow_strength"):
        if key in mob and isinstance(mob[key], (int, float)) and not isinstance(mob[key], bool) and math.isfinite(mob[key]) and mob[key] >= 0:
            out_json[key] = mob[key]
    if isinstance(sounds, dict):
        out_json["sounds"] = sounds
    loot_entries = loot_entries_from(drops, path, errors)
    if loot_entries:
        # Um sorteio por drop: com um só (rolls 1), só um dos drops caía por morte.
        loot = {"type": "minecraft:entity", "pools": [{"rolls": 1, "entries": [e]} for e in loot_entries]}
        loot_path = f"data/{manifest.get('id', 'invalid')}/loot_table/entities/{name}.json"
        out[loot_path] = (json.dumps(loot, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    if egg_spec is not None:
        egg_id = f"{name}_spawn_egg"
        egg = {
            "template": "minecraft:zombie_spawn_egg",
            "components": {"minecraft:entity_data": {"id": f"{manifest.get('id')}:{name}"}},
        }
        out[f"data/{manifest.get('id', 'invalid')}/sunrise/item/{egg_id}.json"] = (
            json.dumps(egg, ensure_ascii=False, indent=2) + "\n"
        ).encode()
        _spawn_egg.generate(egg_spec, manifest.get('id', 'invalid'), egg_id, out)
        display_name = mob.get("name", name.replace("_", " ").title())
        lang_path = f"assets/{manifest.get('id', 'invalid')}/lang/en_us.json"
        try:
            translations = json.loads(out.get(lang_path, files.get(lang_path, b"{}")).decode("utf-8"))
            if not isinstance(translations, dict):
                raise ValueError("a raiz precisa ser objeto")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            errors.append(_diag(lang_path, f"não foi possível adicionar nome do ovo: {exc}"))
            translations = {}
        translations[f"item.{manifest.get('id')}.{egg_id}"] = f"Ovo de {display_name}"
        out[lang_path] = (json.dumps(translations, ensure_ascii=False, indent=2) + "\n").encode()
    if isinstance(entity_tags, list):
        for tag in entity_tags:
            if not isinstance(tag, str) or not TAG_ID_RE.fullmatch(tag):
                continue
            tag_namespace, tag_path = tag.split(":", 1)
            tag_file = f"data/{tag_namespace}/tags/entity_type/{tag_path}.json"
            existing = out.get(tag_file)
            if existing is None:
                values = []
            else:
                try:
                    parsed = json.loads(existing.decode("utf-8"))
                    values = parsed.get("values", []) if isinstance(parsed, dict) else []
                except (UnicodeDecodeError, json.JSONDecodeError):
                    values = []
            entity_type = f"{manifest.get('id')}:{name}"
            if entity_type not in values:
                values.append(entity_type)
            out[tag_file] = (json.dumps({"replace": False, "values": values}, indent=2) + "\n").encode()
    output = f"data/{manifest.get('id', 'invalid')}/sunrise/entity_type/{name}.json"
    out[output] = (json.dumps(out_json, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode()
    display = mob.get("name")
    if isinstance(display, str) and display.strip():
        lang_path = f"assets/{manifest.get('id', 'invalid')}/lang/en_us.json"
        try:
            translations = json.loads(out.get(lang_path, files.get(lang_path, b"{}")).decode("utf-8"))
            if not isinstance(translations, dict): raise ValueError("a raiz precisa ser objeto")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            errors.append(_diag(lang_path, f"não foi possível adicionar nome do mob: {exc}"))
            translations = {}
        translations[f"entity.{manifest.get('id')}.{name}"] = display
        out[lang_path] = (json.dumps(translations, ensure_ascii=False, indent=2) + "\n").encode()
