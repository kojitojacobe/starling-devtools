"""[armor] de um item: a peça vestível, o visual no corpo e o bônus do conjunto.

    [armor]
    slot = "head"                  # head, chest, legs ou feet
    material = "ruby"              # visual no corpo: assets/textures/armor/ruby.png (e ruby_legs.png)
    defense = 3
    toughness = 2
    knockback_resistance = 0.1
    repair_item = "ruby"

    [armor.set_bonus]              # em uma peça só: vale ao vestir todas as do mesmo material
    effects = [{ effect = "minecraft:speed", level = 1 }]

Gera só dados que o Starling lê (componentes do item, assets/<ns>/equipment/ e tags). Quem dá o
bônus e responde :armor_set() é core/script/metodos/armadura.rs.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys

ID_RE = re.compile(r"[a-z0-9_]{1,64}")
FULL_ID_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
VANILLA = ("leather", "copper", "chainmail", "iron", "gold", "diamond", "netherite", "turtle_scute")
FOLDER = "assets/textures/armor/"


@dataclass(frozen=True)
class Slot:
    piece: str  # nome vanilla da peça: minecraft:iron_<piece>, minecraft:armor.<piece>
    tag: str  # tag de item que deixa encantar e enfeitar


SLOTS = {"head": Slot("helmet", "head_armor"), "chest": Slot("chestplate", "chest_armor"),
         "legs": Slot("leggings", "leg_armor"), "feet": Slot("boots", "foot_armor")}
# número: (padrão, máximo do atributo no jogo, tipo do atributo)
NUMBERS = {"defense": (0, 30, "minecraft:armor"), "toughness": (0, 20, "minecraft:armor_toughness"),
           "knockback_resistance": (0, 1, "minecraft:knockback_resistance")}


@dataclass
class Piece:
    item: str  # namespace:id
    slot: str
    material: str
    path: str
    bonus: list = field(default_factory=list)  # [(efeito, amplificador)]
    model: str = ""  # assets/geo/...: armadura 3D desenhada pela RustGeckoLib
    texture: str = ""  # a textura do model


def default_template(item: dict[str, Any]) -> str | None:
    """A peça de ferro do mesmo lugar, para um item com [armor] e sem template."""
    armor = item.get("armor")
    slot = SLOTS.get(armor.get("slot")) if isinstance(armor, dict) and isinstance(armor.get("slot"), str) else None
    return f"minecraft:iron_{slot.piece}" if slot else None


def _json(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def _bonus(raw: Any, path: str, errors: list[Diagnostic]) -> list[tuple[str, int]]:
    where = f"{path} [armor.set_bonus]"
    if not isinstance(raw, dict):
        errors.append(diagnostic(path, "[armor.set_bonus] precisa ser uma tabela com effects"))
        return []
    expect_keys(raw, {"effects"}, where, errors)
    effects = raw.get("effects")
    if not isinstance(effects, list) or not effects:
        errors.append(diagnostic(where, "effects deve ser uma lista [{ effect = ..., level = ... }]"))
        return []
    out = []
    for i, eff in enumerate(effects):
        if not isinstance(eff, dict):
            errors.append(diagnostic(where, f"effects[{i}] precisa ser uma tabela"))
            continue
        expect_keys(eff, {"effect", "level"}, f"{where}.effects[{i}]", errors)
        effect, level = eff.get("effect"), eff.get("level", 1)
        if not isinstance(effect, str) or not FULL_ID_RE.fullmatch(effect):
            errors.append(diagnostic(where, f"effects[{i}].effect deve ser um id, ex.: \"minecraft:speed\""))
        elif isinstance(level, bool) or not isinstance(level, int) or not 1 <= level <= 256:
            errors.append(diagnostic(where, f"effects[{i}].level deve ser inteiro de 1 a 256 (1 = nível I)"))
        else:
            out.append((effect, level - 1))
    return out


def _look(material: str, slot: str, path: str, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
          errors: list[Diagnostic]) -> None:
    """O asset de equipamento do material, com a camada desta peça (as outras peças somam as delas)."""
    layer, name = ("humanoid_leggings", f"{material}_legs") if slot == "legs" else ("humanoid", material)
    png = f"{FOLDER}{name}.png"
    if png not in files:
        errors.append(diagnostic(path, f"[armor]: falta a textura do corpo em {png}"))
        return
    data = files[png]
    if len(data) >= 24:
        w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        if w != 2 * h or w % 64:
            errors.append(diagnostic(png, f"textura de armadura de {w}x{h}; use 64x32 (ou 128x64, 192x96...)"))
    out[f"assets/{namespace}/textures/entity/equipment/{layer}/{material}.png"] = data
    asset = f"assets/{namespace}/equipment/{material}.json"
    layers = json.loads(out[asset])["layers"] if asset in out else {}
    layers[layer] = [{"texture": f"{namespace}:{material}"}]
    out[asset] = _json({"layers": layers})


# Os ossos que cada peça mostra (os mesmos de SLOT_BONES, em RustGeckoLib/geckolib/armor.rs).
BONES = {"head": {"armorHead"}, "chest": {"armorBody", "armorRightArm", "armorLeftArm"},
         "legs": {"armorRightLeg", "armorLeftLeg", "armorLeggingTorso"}, "feet": {"armorRightBoot", "armorLeftBoot"}}


def _check_bones(data: bytes, model: str, slot: str, errors: list[Diagnostic]) -> None:
    try:
        geo = json.loads(data.decode("utf-8"))
        names = {b.get("name") for g in geo["minecraft:geometry"] for b in g["bones"]}
    except (UnicodeDecodeError, json.JSONDecodeError, KeyError, TypeError, AttributeError):
        return  # já relatado pelo validador de JSON
    if not names & BONES[slot]:
        errors.append(diagnostic(model, f"a peça '{slot}' precisa de um destes ossos no modelo: {', '.join(sorted(BONES[slot]))}"))


def compile_armor(armor: Any, item_id: str, path: str, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
                  errors: list[Diagnostic]) -> tuple[Piece, dict[str, Any], list[dict[str, Any]]] | None:
    """A tabela [armor] -> (peça, componentes, modificadores de atributo), ou None se houver erro."""
    before = len(errors)
    if not isinstance(armor, dict):
        errors.append(diagnostic(path, "[armor] precisa ser uma tabela com slot e material"))
        return None
    where = f"{path} [armor]"
    expect_keys(armor, {"slot", "material", "repair_item", "set_bonus", "model", "texture", "equip_sound", *NUMBERS}, where, errors)
    slot = armor.get("slot")
    if not isinstance(slot, str) or slot not in SLOTS:
        errors.append(diagnostic(where, f"slot obrigatório: {', '.join(SLOTS)}"))
        return None

    material = armor.get("material")
    vanilla = isinstance(material, str) and material.startswith("minecraft:")
    if vanilla:
        if material.removeprefix("minecraft:") not in VANILLA:
            errors.append(diagnostic(where, f"material do jogo desconhecido: '{material}'; existem: "
                                            f"{', '.join('minecraft:' + m for m in VANILLA)}"))
    elif not isinstance(material, str) or not ID_RE.fullmatch(material):
        errors.append(diagnostic(where, "material obrigatório: um nome seu (a textura em assets/textures/armor/) ou um do "
                                        "jogo, ex.: minecraft:diamond"))
        return None
    elif "model" not in armor:
        _look(material, slot, path, namespace, files, out, errors)
    model, texture = armor.get("model", ""), armor.get("texture", "")
    if model:
        if vanilla:
            errors.append(diagnostic(where, "model precisa de um material seu (o nome do conjunto), não um do jogo"))
        elif not isinstance(model, str) or not model.startswith("assets/geo/") or not model.endswith(".geo.json") or model not in files:
            errors.append(diagnostic(where, "model deve apontar para um .geo.json existente em assets/geo/"))
        else:
            _check_bones(files[model], model, slot, errors)
        texture = texture or f"{FOLDER}{material}{'_legs' if slot == 'legs' else ''}.png"
        if not isinstance(texture, str) or not texture.startswith("assets/textures/") or texture not in files:
            errors.append(diagnostic(where, f"falta a textura do model: {texture}"))
    elif "texture" in armor:
        errors.append(diagnostic(where, "texture só vale com model; sem ele a textura é assets/textures/armor/<material>.png"))

    modifiers = []
    for key, (default, high, attribute) in NUMBERS.items():
        value = armor.get(key, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= high:
            errors.append(diagnostic(where, f"{key} deve ser um número de 0 a {high}"))
        elif value:
            modifiers.append({"type": attribute, "id": f"minecraft:armor.{SLOTS[slot].piece}", "amount": float(value),
                              "operation": "add_value", "slot": slot})

    asset = material if vanilla else f"{namespace}:{material}"
    sound = armor.get("equip_sound", "minecraft:item.armor.equip_iron")
    if not isinstance(sound, str) or not FULL_ID_RE.fullmatch(sound):
        errors.append(diagnostic(where, 'equip_sound deve ser o id de um som, ex.: "minecraft:item.armor.equip_chain"'))
    equippable = {"slot": slot, "asset_id": asset, "equip_sound": sound}
    if model:
        del equippable["asset_id"]  # quem desenha é a camada da RustGeckoLib
    components: dict[str, Any] = {"minecraft:equippable": equippable}
    repair = armor.get("repair_item")
    if repair is not None:
        if isinstance(repair, str) and ID_RE.fullmatch(repair):
            repair = f"{namespace}:{repair}"
        if not isinstance(repair, str) or not FULL_ID_RE.fullmatch(repair.removeprefix("#")):
            errors.append(diagnostic(where, "repair_item deve ser o id de um item seu, namespace:caminho ou #tag"))
        else:
            components["minecraft:repairable"] = {"items": repair}
    bonus = _bonus(armor["set_bonus"], path, errors) if "set_bonus" in armor else []
    if len(errors) > before:
        return None

    tag = f"data/minecraft/tags/item/{SLOTS[slot].tag}.json"
    values = json.loads(out[tag])["values"] if tag in out else []
    out[tag] = _json({"values": [*values, f"{namespace}:{item_id}"]})
    return Piece(f"{namespace}:{item_id}", slot, material, path, bonus, model, texture), components, modifiers


@dataclass
class ArmorSet:
    material: str
    pieces: list  # [Piece]
    bonus: list  # [(efeito, amplificador)]


def armor_sets(pieces: list[Piece], errors: list[Diagnostic]) -> list[ArmorSet]:
    """Junta as peças por material. O conjunto está completo com uma peça de cada lugar que existe no mod."""
    sets = []
    for material in sorted({p.material for p in pieces}):
        own = [p for p in pieces if p.material == material]
        with_bonus = [p for p in own if p.bonus]
        for extra in with_bonus[1:]:
            errors.append(diagnostic(extra.path, f"o bônus do conjunto '{material}' já está em {with_bonus[0].path}; "
                                                 "escreva em uma peça só"))
        if with_bonus and len({p.slot for p in own}) < 2:
            errors.append(diagnostic(with_bonus[0].path, f"o conjunto '{material}' tem uma peça só; [armor.set_bonus] "
                                                         "precisa de duas ou mais"))
        sets.append(ArmorSet(material, own, with_bonus[0].bonus if with_bonus else []))
    return sets
