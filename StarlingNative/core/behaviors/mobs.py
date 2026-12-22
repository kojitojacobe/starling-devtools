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
            entry["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": minimum, "max": maximum}}]
        chance = drop.get("chance")
        if chance is not None:
            if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not math.isfinite(chance) or not 0 <= chance <= 1:
                errors.append(_diag(path, f"drops[{index}].chance deve ser número entre 0 e 1")); continue
            entry["conditions"] = [{"condition": "minecraft:random_chance", "chance": float(chance)}]
        loot_entries.append(entry)
    return loot_entries


def _validate_rules(entity: dict, visual: dict, path: str, files: dict[str, bytes], errors: list[Diagnostic]) -> None:
    """[entity] size/persistent/convert/immune e [visual].glow: viram código (hooks), não JSON."""
    size = entity.get("size")
    if size is not None and (not isinstance(size, list) or len(size) not in (2, 3)
                             or not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
                                        and 0 < v <= 64 for v in size)):
        errors.append(_diag(path, "[entity].size deve ser [largura, altura] ou [largura, altura, olhos], "
                                  "em blocos (maior que 0, até 64)"))
    for key in ("persistent", "convert"):
        if key in entity and not isinstance(entity[key], bool):
            errors.append(_diag(path, f"[entity].{key} deve ser true ou false"))
    immune = entity.get("immune")
    if immune is not None and (not isinstance(immune, list)
                               or not all(isinstance(v, str) and NAMESPACE_ID_RE.fullmatch(v) for v in immune)):
        errors.append(_diag(path, "[entity].immune deve ser uma lista de tipos de dano, ex.: [\"minecraft:fall\"]"))
    glow = visual.get("glow")
    if glow is not None:
        if (not isinstance(glow, str) or not glow.startswith("assets/textures/") or not glow.endswith(".png")
                or glow not in files):
            errors.append(_diag(path, "[visual].glow deve apontar para um PNG existente em assets/textures/ "
                                      "(as partes que brilham no escuro)"))


def _validate_mob(path: str, data: bytes, manifest: dict[str, Any], files: dict[str, bytes], out: dict[str, bytes], errors: list[Diagnostic]) -> None:
    mob = _parse_toml(data, path, errors)
    _expect_keys(mob, {"entity", "attributes", "visual", "animations", "sounds", "drops", "ai"}, path, errors)
    ai = mob.get("ai", {})
    if not isinstance(ai, dict):
        errors.append(_diag(path, "[ai] precisa ser uma tabela"))
        ai = {}
    _expect_keys(ai, {"vanilla_goals", "vanilla_targets"}, path + " [ai]", errors)
    for key in ("vanilla_goals", "vanilla_targets"):
        if key in ai and not isinstance(ai[key], bool):
            errors.append(_diag(path, f"[ai].{key} deve ser true ou false"))
    entity = mob.get("entity", {})
    attrs = mob.get("attributes", {})
    drops = mob.get("drops", [])
    visual = mob.get("visual", {})
    if not isinstance(entity, dict): entity = {}; errors.append(_diag(path, "[entity] precisa ser uma tabela"))
    if not isinstance(attrs, dict): attrs = {}; errors.append(_diag(path, "[attributes] precisa ser uma tabela"))
    if not isinstance(visual, dict): visual = {}; errors.append(_diag(path, "[visual] precisa ser uma tabela"))
    if not isinstance(drops, list):
        errors.append(_diag(path, "drops deve ser uma lista de tabelas [[drops]]"))
        drops = []
    animations = mob.get("animations", {})
    if not isinstance(animations, dict): animations = {}; errors.append(_diag(path, "[animations] precisa ser uma tabela"))
    _expect_keys(entity, {"id", "name", "base", "allowed_in_peaceful", "invulnerable", "shadow_radius", "shadow_strength", "tags", "spawn_egg",
                          "size", "persistent", "convert", "immune", "spectator_shader"}, path + " [entity]", errors)
    _expect_keys(attrs, ATTRIBUTES, path + " [attributes]", errors)
    _expect_keys(visual, {"texture", "model", "animation", "glow"}, path + " [visual]", errors)
    # idle e walk são obrigatórios; outros nomes livres (run, roar...) servem aos controls e gatilhos.
    for key in animations:
        if not ID_RE.fullmatch(str(key)):
            errors.append(_diag(path, f"[animations]: nome '{key}' inválido; use letras minúsculas, números e underscore"))
    animation_keys = {"idle", "walk"} | {k for k in animations if ID_RE.fullmatch(str(k))}
    name = entity.get("id", Path(path).stem.lower())
    if not isinstance(name, str) or not ID_RE.fullmatch(name):
        errors.append(_diag(path, "[entity].id obrigatório; use letras minúsculas, números e underscore"))
        name = Path(path).stem.lower()
    base = entity.get("base")
    if base not in LIVING_BASES:
        errors.append(_diag(
            path,
            "[entity].base deve ser um template vivo aceito pelo Starling: "
            + ", ".join(sorted(LIVING_BASES)),
        ))
    if "name" in entity and (not isinstance(entity["name"], str) or not entity["name"].strip()):
        errors.append(_diag(path, "[entity].name deve ser texto não vazio"))
    if "allowed_in_peaceful" in entity and not isinstance(entity["allowed_in_peaceful"], bool):
        errors.append(_diag(path, "[entity].allowed_in_peaceful deve ser booleano"))
    if "invulnerable" in entity and not isinstance(entity["invulnerable"], bool):
        errors.append(_diag(path, "[entity].invulnerable deve ser booleano"))
    if "spectator_shader" in entity and (not isinstance(entity["spectator_shader"], str) or not re.fullmatch(
            r"(minecraft:)?[a-z0-9_]+", entity["spectator_shader"])):
        errors.append(_diag(path, "[entity].spectator_shader deve ser o nome de um filtro de assets/shaders/ ou um "
                                  "efeito do Minecraft, ex.: \"minecraft:creeper\""))
    _validate_rules(entity, visual, path, files, errors)
    egg_spec = _spawn_egg.validate(entity.get("spawn_egg"), path, files, errors)
    entity_tags = entity.get("tags", [])
    if not isinstance(entity_tags, list):
        errors.append(_diag(path, "[entity].tags deve ser uma lista de ids namespace:caminho"))
        entity_tags = []
    elif any(not isinstance(tag, str) or not TAG_ID_RE.fullmatch(tag) for tag in entity_tags):
        errors.append(_diag(path, "cada valor de [entity].tags deve ser um id namespace:caminho válido"))
    elif len(set(entity_tags)) != len(entity_tags):
        errors.append(_diag(path, "[entity].tags não pode repetir ids"))
    for key in ("shadow_radius", "shadow_strength"):
        if key in entity:
            value = entity[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                errors.append(_diag(path, f"[entity].{key} deve ser número finito e não negativo"))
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
    if "allowed_in_peaceful" in entity:
        out_json["allowed_in_peaceful"] = entity["allowed_in_peaceful"]
    for key in ("shadow_radius", "shadow_strength"):
        if key in entity and isinstance(entity[key], (int, float)) and not isinstance(entity[key], bool) and math.isfinite(entity[key]) and entity[key] >= 0:
            out_json[key] = entity[key]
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
        display_name = entity.get("name", name.replace("_", " ").title())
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
    display = entity.get("name")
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
