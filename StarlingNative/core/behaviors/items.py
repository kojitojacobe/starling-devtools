"""Validação e geração de itens declarativos do StarlingNative."""
from __future__ import annotations

import json
import math
import re
import tomllib
from pathlib import Path
from typing import Any, Callable

from .armor import compile_armor, default_template
from .blocks import add_tag, read_tags


# Attack-speed modifiers copied from Starling's supported Netherite item data.
# Replacing minecraft:attribute_modifiers requires us to state speed alongside
# damage, otherwise the template's speed modifier would be lost.
TEMPLATE_ATTACK_SPEED = {
    "minecraft:netherite_sword": -2.4,
    "minecraft:netherite_axe": -3.1,
    "minecraft:netherite_pickaxe": -2.8,
}


def compile_item(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes], errors: list[Any], diag: Callable[[str, str], Any],
                 pieces: list | None = None, bonuses: list | None = None) -> str | None:
    """Um item -> o id dele. As peças de armadura ([armor]) vão para `pieces`; os [[damage_bonus]], para `bonuses`
    como (item, alvo, quanto)."""
    try:
        item = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        errors.append(diag(path, f"TOML inválido: {exc}")); return None
    allowed = {"id", "name", "template", "max_stack_size", "rarity", "max_damage", "attack_damage", "attack_speed", "texture", "model", "components", "potion", "armor", "tags", "damage_bonus"}
    for key in sorted(set(item) - allowed): errors.append(diag(path, f"campo desconhecido '{key}'"))
    name = item.get("id", Path(path).stem.lower())
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9_]{1,64}", name):
        errors.append(diag(path, "id deve conter letras minúsculas, números ou underscore")); return None
    template = item.get("template", "minecraft:potion" if "potion" in item else default_template(item))
    if not isinstance(template, str) or not template.startswith("minecraft:") or not re.fullmatch(r"minecraft:[a-z0-9_./-]+", template):
        errors.append(diag(path, "template obrigatório e deve apontar para um item vanilla minecraft:nome")); template = "minecraft:stick"
    record: dict[str, Any] = {"template": template}
    components: dict[str, Any] = {}
    if "max_stack_size" in item:
        value = item["max_stack_size"]
        if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= 99:
            errors.append(diag(path, "max_stack_size deve ser um inteiro entre 1 e 99"))
        else: record["max_stack_size"] = value
    if "rarity" in item:
        value = item["rarity"]
        if not isinstance(value, str) or value not in {"common", "uncommon", "rare", "epic"}:
            errors.append(diag(path, "rarity deve ser common, uncommon, rare ou epic"))
        else: record["rarity"] = value
    if "max_damage" in item:
        value = item["max_damage"]
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            errors.append(diag(path, "max_damage deve ser inteiro positivo"))
        else: components["minecraft:max_damage"] = value
    attack_damage = item.get("attack_damage")
    if "attack_damage" in item:
        if isinstance(attack_damage, bool) or not isinstance(attack_damage, (int, float)) or not 0 < attack_damage <= 2048 or not math.isfinite(attack_damage):
            errors.append(diag(path, "attack_damage deve ser um número finito maior que 0 e até 2048"))
            attack_damage = None
    attack_speed = item.get("attack_speed")
    if "attack_speed" in item:
        if "attack_damage" not in item:
            errors.append(diag(path, "attack_speed só pode ser usado junto com attack_damage"))
            attack_speed = None
        elif isinstance(attack_speed, bool) or not isinstance(attack_speed, (int, float)) or not -1024 <= attack_speed <= 1024 or not math.isfinite(attack_speed):
            errors.append(diag(path, "attack_speed deve ser um número finito entre -1024 e 1024"))
            attack_speed = None
    if attack_damage is not None:
        if attack_speed is None:
            attack_speed = TEMPLATE_ATTACK_SPEED.get(template)
            if attack_speed is None:
                errors.append(diag(
                    path,
                    "attack_damage requer attack_speed para este template; o componente de modificadores substitui os modificadores do template",
                ))
        modifiers = [{
            "type": "minecraft:attack_damage",
            "id": "minecraft:base_attack_damage",
            "amount": float(attack_damage),
            "operation": "add_value",
            "slot": "mainhand",
        }]
        if attack_speed is not None:
            modifiers.append({
                "type": "minecraft:attack_speed",
                "id": "minecraft:base_attack_speed",
                "amount": float(attack_speed),
                "operation": "add_value",
                "slot": "mainhand",
            })
        components["minecraft:attribute_modifiers"] = modifiers
    if "armor" in item:
        armor = compile_armor(item["armor"], name, path, namespace, files, out, errors)
        if armor is not None:
            piece, worn, modifiers = armor
            components.update(worn)
            components["minecraft:attribute_modifiers"] = components.get("minecraft:attribute_modifiers", []) + modifiers
            if pieces is not None:
                pieces.append(piece)
    if "tags" in item:
        for tag in read_tags(item["tags"], path, errors, diag):
            add_tag(out, "item", tag, f"{namespace}:{name}")
    if "damage_bonus" in item:
        for target, amount in _damage_bonus(item["damage_bonus"], path, errors, diag):
            if bonuses is not None:
                bonuses.append((f"{namespace}:{name}", target, amount))
    potion = item.get("potion")
    if potion is not None:
        contents = _potion(potion, path, errors, diag)
        if contents is not None:
            # potion_contents dá a cor do líquido e as linhas da dica. O Starling só aplica o
            # conteúdo ao beber o item minecraft:potion em si (PotionItem.finishUsingItem); num
            # item de mod, quem aplica os efeitos é o consumível genérico (apply_effects).
            components["minecraft:potion_contents"] = contents
            components["minecraft:consumable"] = {
                "consume_seconds": 1.6, "animation": "drink", "sound": "minecraft:entity.generic.drink",
                "has_consume_particles": False,
                "on_consume_effects": [{"type": "minecraft:apply_effects",
                                        "effects": contents.get("custom_effects", [])}],
            }
            components["minecraft:use_remainder"] = {"id": "minecraft:glass_bottle", "count": 1}
    declared_components = item.get("components", {})
    if not isinstance(declared_components, dict):
        errors.append(diag(path, "components deve ser uma tabela de componentes JSON"))
    else:
        for component, value in declared_components.items():
            kind = component[1:] if isinstance(component, str) and component.startswith("!") else component
            if not isinstance(kind, str) or not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", kind):
                errors.append(diag(path, f"componente inválido: {component!r}; use namespace:id ou !namespace:id"))
                continue
            if kind in ("minecraft:max_stack_size", "minecraft:rarity"):
                field = kind.removeprefix("minecraft:")
                errors.append(diag(path, f"components: use o campo {field} no lugar de '{component}'; assim o Starling recusa o mod inteiro"))
                continue
            if component in components:
                errors.append(diag(path, f"components não pode sobrescrever o campo gerado '{component}'"))
                continue
            if component.startswith("!") and value != {}:
                errors.append(diag(path, f"remoção de componente '{component}' deve usar uma tabela vazia"))
                continue
            if not _finite_json(value):
                errors.append(diag(path, f"componente '{component}' contém valor não JSON ou número não finito"))
                continue
            components[component] = value
    if components:
        record["components"] = components
    output = f"data/{namespace}/sunrise/item/{name}.json"
    out[output] = (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode()
    display = item.get("name")
    if display is not None:
        if not isinstance(display, str) or not display.strip(): errors.append(diag(path, "name deve ser texto não vazio"))
        else:
            lang = f"assets/{namespace}/lang/en_us.json"
            try: values = json.loads(out.get(lang, files.get(lang, b"{}")).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc: errors.append(diag(lang, f"JSON de idioma inválido: {exc}")); values = {}
            if not isinstance(values, dict): errors.append(diag(lang, "raiz do idioma precisa ser objeto")); values = {}
            values[f"item.{namespace}.{name}"] = display
            out[lang] = (json.dumps(values, indent=2, ensure_ascii=False) + "\n").encode()
    model_3d = _model_3d(item.get("model"), path, namespace, name, files, out, errors, diag) if "model" in item else None
    texture = item.get("texture")
    if model_3d is not None:
        definition: dict[str, Any] = {"type": "minecraft:model", "model": model_3d}
        if isinstance(texture, str) and texture.startswith("assets/textures/item/") and texture.endswith(".png") and texture in files:
            # Ícone plano no inventário; modelo 3D na mão, no chão e em molduras (como a luneta vanilla).
            texture_name = texture.removeprefix("assets/textures/item/").removesuffix(".png")
            out[f"assets/{namespace}/textures/item/{texture_name}.png"] = files[texture]
            out[f"assets/{namespace}/models/item/{name}_icon.json"] = (json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"{namespace}:item/{texture_name}"}}, indent=2) + "\n").encode()
            definition = {"type": "minecraft:select", "property": "minecraft:display_context",
                          "cases": [{"when": "gui",
                                     "model": {"type": "minecraft:model", "model": f"{namespace}:item/{name}_icon"}}],
                          "fallback": definition}
        elif texture is not None:
            errors.append(diag(path, "texture deve apontar para um PNG existente em assets/textures/item/"))
        out[f"assets/{namespace}/items/{name}.json"] = (json.dumps({"model": definition}, indent=2) + "\n").encode()
    elif texture is not None:
        if not isinstance(texture, str) or not texture.startswith("assets/textures/item/") or not texture.endswith(".png") or texture not in files:
            errors.append(diag(path, "texture deve apontar para um PNG existente em assets/textures/item/"))
        else:
            texture_name = texture.removeprefix("assets/textures/item/").removesuffix(".png")
            out[f"assets/{namespace}/textures/item/{texture_name}.png"] = files[texture]
            out[f"assets/{namespace}/items/{name}.json"] = (json.dumps({"model": {"type": "minecraft:model", "model": f"{namespace}:item/{name}"}}, indent=2) + "\n").encode()
            out[f"assets/{namespace}/models/item/{name}.json"] = (json.dumps({"parent": "minecraft:item/generated", "textures": {"layer0": f"{namespace}:item/{texture_name}"}}, indent=2) + "\n").encode()
    elif potion is not None:
        # Sem textura: o frasco vanilla, com o líquido na cor da poção (tinta minecraft:potion).
        model = {"type": "minecraft:model", "model": "minecraft:item/potion",
                 "tints": [{"type": "minecraft:potion", "default": -13083194}]}
        out[f"assets/{namespace}/items/{name}.json"] = (json.dumps({"model": model}, indent=2) + "\n").encode()
    return name


def _damage_bonus(raw: Any, path: str, errors: list[Any], diag: Callable[[str, str], Any]) -> list[tuple[str, float]]:
    """[[damage_bonus]] target + amount: dano a mais contra um tipo de mob ou uma tag com #."""
    if not isinstance(raw, list) or not raw or not all(isinstance(b, dict) for b in raw):
        errors.append(diag(path, "damage_bonus deve ser uma lista [[damage_bonus]] com target e amount")); return []
    out = []
    for i, bonus in enumerate(raw, 1):
        where = f"{path} [[damage_bonus]] nº {i}"
        for key in sorted(set(bonus) - {"target", "amount"}):
            errors.append(diag(where, f"campo desconhecido '{key}' (use target, amount)"))
        target, amount = bonus.get("target"), bonus.get("amount")
        if not isinstance(target, str) or not re.fullmatch(r"#?[a-z0-9_.-]+:[a-z0-9_./-]+", target):
            errors.append(diag(where, 'target deve ser um mob ou uma tag com #, ex.: "minecraft:zombie" ou "#minecraft:undead"'))
        elif isinstance(amount, bool) or not isinstance(amount, (int, float)) or not 0 < amount <= 2048:
            errors.append(diag(where, "amount deve ser um número maior que 0 e até 2048"))
        else:
            out.append((target, float(amount)))
    return out


def _potion(potion: Any, path: str, errors: list[Any], diag: Callable[[str, str], Any]) -> dict | None:
    """[potion] color + effects -> componente minecraft:potion_contents."""
    if not isinstance(potion, dict):
        errors.append(diag(path, "[potion] precisa ser uma tabela com color e effects")); return None
    for key in sorted(set(potion) - {"color", "effects"}):
        errors.append(diag(path, f"campo desconhecido em [potion]: '{key}'"))
    contents: dict[str, Any] = {}
    color = potion.get("color")
    if color is not None:
        if not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
            errors.append(diag(path, "[potion].color deve ser uma cor \"#RRGGBB\""))
        else:
            contents["custom_color"] = int(color[1:], 16)
    effects = potion.get("effects", [])
    if not isinstance(effects, list):
        errors.append(diag(path, "[potion].effects deve ser uma lista [{ effect = ..., seconds = ..., level = ... }]")); return None
    out_effects = []
    for i, eff in enumerate(effects):
        where = f"[potion].effects[{i}]"
        if not isinstance(eff, dict):
            errors.append(diag(path, f"{where} precisa ser uma tabela")); continue
        for key in sorted(set(eff) - {"effect", "seconds", "level", "show_particles"}):
            errors.append(diag(path, f"campo desconhecido em {where}: '{key}'"))
        effect_id, seconds, level = eff.get("effect"), eff.get("seconds", 30), eff.get("level", 1)
        if not isinstance(effect_id, str) or not re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", effect_id):
            errors.append(diag(path, f"{where}.effect deve ser um id, ex.: \"minecraft:speed\" ou \"meumod:paralisia\"")); continue
        if isinstance(seconds, bool) or not isinstance(seconds, (int, float)) or not 0 < seconds <= 86400:
            errors.append(diag(path, f"{where}.seconds deve ser um número de segundos maior que 0")); continue
        if isinstance(level, bool) or not isinstance(level, int) or not 1 <= level <= 256:
            errors.append(diag(path, f"{where}.level deve ser inteiro de 1 a 256 (1 = nível I)")); continue
        row: dict[str, Any] = {"id": effect_id, "duration": int(seconds * 20), "amplifier": level - 1}
        if eff.get("show_particles") is False:
            row["show_particles"] = False
        out_effects.append(row)
    if out_effects:
        contents["custom_effects"] = out_effects
    return contents


def _finite_json(value: Any) -> bool:
    if isinstance(value, bool) or value is None or isinstance(value, (str, int)):
        return True
    if isinstance(value, float):
        return math.isfinite(value)
    if isinstance(value, list):
        return all(_finite_json(entry) for entry in value)
    if isinstance(value, dict):
        return all(isinstance(key, str) and _finite_json(entry) for key, entry in value.items())
    return False


def _model_3d(model: Any, path: str, namespace: str, name: str, files: dict, out: dict, errors: list,
              diag: Callable[[str, str], Any]) -> str | None:
    """`model`: um modelo JSON de item (formato de modelo de bloco do Minecraft, ex.: feito no Blockbench).
    As texturas dele são escritas `<mod>:item/<caminho>` e ficam em assets/textures/item/<caminho>.png."""
    if not isinstance(model, str) or not model.startswith("assets/models/item/") or not model.endswith(".json"):
        errors.append(diag(path, "model deve apontar para um JSON em assets/models/item/, ex.: assets/models/item/camera.json"))
        return None
    if model not in files:
        errors.append(diag(path, f"model não existe: {model}")); return None
    try:
        data = json.loads(files[model].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(diag(model, f"JSON inválido: {exc}")); return None
    if not isinstance(data, dict):
        errors.append(diag(model, "o modelo precisa ser um objeto JSON")); return None
    for key in ("loader", "render_type"):  # campos só do NeoForge/Forge; o Starling não usa
        data.pop(key, None)
    parent = data.get("parent")
    if parent is not None and (not isinstance(parent, str) or parent.startswith(namespace + ":")):
        errors.append(diag(model, "parent só pode ser um modelo do Minecraft (ex.: minecraft:item/handheld); "
                                  "junte as partes num modelo só"))
    if not parent and not data.get("elements"):
        errors.append(diag(model, "o modelo precisa de elements (os cubos) ou de um parent do Minecraft"))
    textures = data.get("textures", {})
    if not isinstance(textures, dict):
        errors.append(diag(model, "textures precisa ser um objeto")); textures = {}
    for key, ref in textures.items():
        if not isinstance(ref, str) or ref.startswith("#") or ref.startswith("minecraft:"):
            continue
        prefix = f"{namespace}:item/"
        if not ref.startswith(prefix):
            errors.append(diag(model, f"textura '{key}' = '{ref}': use '{prefix}<caminho>' (o PNG em assets/textures/item/)"))
            continue
        rel = ref.removeprefix(prefix)
        png = f"assets/textures/item/{rel}.png"
        if png not in files:
            errors.append(diag(model, f"textura '{key}' aponta para {png}, que não existe")); continue
        out[f"assets/{namespace}/textures/item/{rel}.png"] = files[png]
    out[f"assets/{namespace}/models/item/{name}.json"] = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()
    return f"{namespace}:item/{name}"
