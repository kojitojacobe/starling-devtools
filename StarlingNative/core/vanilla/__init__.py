"""Mobs vanilla modificados: `behavior/vanilla/<nome>.toml` (+ `behavior/scripts/vanilla/<nome>.lua`).

    [vanilla]
    target = "minecraft:zombie"   # o mob vanilla que muda
    existing = true               # também os que já existem no mundo (padrão); false = só os novos

    [attributes]                  # valores base, mesmos nomes dos mobs novos
    "minecraft:max_health" = 40
    "minecraft:attack_damage" = 6

    [ai]
    vanilla_goals = false         # tira a IA vanilla (o script assume)
    vanilla_targets = false

    [visual]                      # troca a textura do mob vanilla (todo o jogo vê a nova)
    texture = "assets/textures/entity/zumbi_novo.png"   # PNG dentro do .star
    replaces = "entity/zombie/zombie"                    # textura vanilla trocada (sem .png)

    [drops]
    mode = "add"                  # "add": soma aos drops vanilla; "replace": troca a loot table
    [[drops.items]]
    item = "meumod:dente"
    chance = 0.5

Atributos e IA: aplicados quando o mob entra no mundo (`entity_join_level`). Com `existing = true`
os mobs que já estavam no mundo também mudam quando o chunk carrega; com `false`, só os que
nascem depois (o valor fica salvo neles).
Drops "add": código no `living_drops`, não mexe na loot table, então combina com outros mods.
Drops "replace": arquivo `data/minecraft/loot_table/entities/<mob>.json`; se outro mod também
trocar a loot table do mesmo mob, vale a do que carregar por último.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Any

from ..behaviors.mobs import ATTRIBUTES, loot_entries_from
from ..diagnostics import Diagnostic
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

TARGET_RE = re.compile(r"^minecraft:[a-z0-9_]+$")
STEM_RE = re.compile(r"^[a-z0-9_]{1,64}$")
REPLACES_RE = re.compile(r"^[a-z0-9_]+(/[a-z0-9_]+)+$")


@dataclass
class Drop:
    item: str
    min_count: int
    max_count: int
    chance: float


@dataclass
class VanillaMob:
    path: str
    stem: str
    target: str
    existing: bool = True
    attributes: dict = field(default_factory=dict)
    strip_goals: bool = False
    strip_targets: bool = False
    add_drops: list = field(default_factory=list)  # [Drop]


def compile_vanilla(path: str, data: bytes, files: dict[str, bytes], generated: dict[str, bytes],
                    errors: list[Diagnostic], warnings: list[Diagnostic]) -> VanillaMob | None:
    import json
    stem = PurePosixPath(path).stem
    if not STEM_RE.fullmatch(stem):
        errors.append(_diag(path, "o nome do arquivo deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"vanilla", "attributes", "ai", "drops", "visual"}, path, errors)
    head = doc.get("vanilla")
    if not isinstance(head, dict):
        errors.append(_diag(path, "[vanilla] obrigatório, com target = \"minecraft:<mob>\""))
        return None
    _expect_keys(head, {"target", "existing"}, path + " [vanilla]", errors)
    target = head.get("target")
    if not isinstance(target, str) or not TARGET_RE.fullmatch(target):
        errors.append(_diag(path, "[vanilla].target deve ser o id de um mob vanilla, ex.: \"minecraft:zombie\""))
        return None
    existing = head.get("existing", True)
    if not isinstance(existing, bool):
        errors.append(_diag(path, "[vanilla].existing deve ser true ou false"))
        existing = True
    vm = VanillaMob(path, stem, target, existing)

    attrs = doc.get("attributes", {})
    if not isinstance(attrs, dict):
        errors.append(_diag(path, "[attributes] precisa ser uma tabela"))
        attrs = {}
    _expect_keys(attrs, ATTRIBUTES, path + " [attributes]", errors)
    for key, value in attrs.items():
        if key not in ATTRIBUTES:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
            errors.append(_diag(path, f"atributo {key} deve ser número finito e não negativo"))
        else:
            vm.attributes[key] = float(value)

    ai = doc.get("ai", {})
    if not isinstance(ai, dict):
        errors.append(_diag(path, "[ai] precisa ser uma tabela"))
        ai = {}
    _expect_keys(ai, {"vanilla_goals", "vanilla_targets"}, path + " [ai]", errors)
    for key in ("vanilla_goals", "vanilla_targets"):
        if key in ai and not isinstance(ai[key], bool):
            errors.append(_diag(path, f"[ai].{key} deve ser true ou false"))
    vm.strip_goals = ai.get("vanilla_goals") is False
    vm.strip_targets = ai.get("vanilla_targets") is False

    visual = doc.get("visual")
    if visual is not None:
        if not isinstance(visual, dict):
            errors.append(_diag(path, "[visual] precisa ser uma tabela com texture e replaces"))
        else:
            _expect_keys(visual, {"texture", "replaces"}, path + " [visual]", errors)
            tex, rep = visual.get("texture"), visual.get("replaces")
            if not isinstance(tex, str) or not tex.startswith("assets/textures/") or not tex.endswith(".png"):
                errors.append(_diag(path, "[visual].texture deve ser um PNG em assets/textures/ do .star"))
            elif tex not in files:
                errors.append(_diag(path, f"[visual].texture aponta para arquivo inexistente: {tex}"))
            elif not isinstance(rep, str) or not REPLACES_RE.fullmatch(rep):
                errors.append(_diag(path, "[visual].replaces deve ser o caminho da textura vanilla sem .png, "
                                          "ex.: \"entity/zombie/zombie\""))
            else:
                generated[f"assets/minecraft/textures/{rep}.png"] = files[tex]
                warnings.append(_diag(path, f"[visual] troca a textura vanilla {rep}.png; um resource pack ou "
                                            "outro mod que troque a mesma textura pode passar por cima"))

    drops = doc.get("drops")
    if drops is not None:
        if not isinstance(drops, dict):
            errors.append(_diag(path, "[drops] precisa ser uma tabela com mode e [[drops.items]]"))
        else:
            _expect_keys(drops, {"mode", "items"}, path + " [drops]", errors)
            mode = drops.get("mode", "add")
            items = drops.get("items", [])
            if mode not in ("add", "replace"):
                errors.append(_diag(path, "[drops].mode deve ser \"add\" (soma aos drops vanilla) ou \"replace\" (troca)"))
            elif not isinstance(items, list):
                errors.append(_diag(path, "[[drops.items]] deve ser uma lista de tabelas"))
            else:
                entries = loot_entries_from(items, path, errors)
                if mode == "replace":
                    loot = {"type": "minecraft:entity",
                            "pools": [{"rolls": 1, "entries": [e]} for e in entries]}
                    name = target.split(":", 1)[1]
                    warnings.append(_diag(path, f"[drops] mode = \"replace\" troca a loot table de {target}; se "
                                                "outro mod também trocar, vale a do último carregado. "
                                                "Use mode = \"add\" para somar sem conflito"))
                    generated[f"data/minecraft/loot_table/entities/{name}.json"] = (
                        json.dumps(loot, ensure_ascii=False, indent=2) + "\n").encode()
                else:
                    for e, raw in zip(entries, [i for i in items if isinstance(i, dict)]):
                        lo = raw.get("min_count", 1)
                        hi = raw.get("max_count", lo)
                        vm.add_drops.append(Drop(e["name"], lo, hi, float(raw.get("chance", 1.0))))
    return vm
