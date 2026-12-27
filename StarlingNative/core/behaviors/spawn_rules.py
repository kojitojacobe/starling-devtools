"""Validação e geração de biome modifiers de spawn natural."""
from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml

ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
NAMESPACED_ID_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
BIOME_TAG_RE = re.compile(r"^#[a-z0-9_.-]+:[a-z0-9_./-]+$")
I32_MAX = 2_147_483_647


def _selector(value: Any) -> bool:
    if isinstance(value, str):
        return bool(NAMESPACED_ID_RE.fullmatch(value) or BIOME_TAG_RE.fullmatch(value))
    if isinstance(value, list):
        return bool(value) and all(_selector(entry) for entry in value)
    if isinstance(value, dict):
        kind = value.get("type")
        if kind == "neoforge:any":
            return set(value) == {"type"}
        if kind in {"neoforge:or", "neoforge:and"}:
            return set(value) == {"type", "values"} and isinstance(value["values"], list) and len(value["values"]) > 0 and all(_selector(entry) for entry in value["values"])
        if kind == "neoforge:not":
            return set(value) == {"type", "value"} and _selector(value["value"])
    return False


def holder_set(value: Any) -> Any:
    """O seletor como o Starling lê: uma lista só pode ter ids; com #tag ou outro seletor dentro, vira neoforge:or."""
    if isinstance(value, list):
        values = [holder_set(entry) for entry in value]
        if all(isinstance(entry, str) and not entry.startswith("#") for entry in values):
            return values
        return values[0] if len(values) == 1 else {"type": "neoforge:or", "values": values}
    if isinstance(value, dict):
        return {key: [holder_set(entry) for entry in child] if key == "values" else holder_set(child) for key, child in value.items()}
    return value


def _selector_ids(value: Any) -> list[str]:
    if isinstance(value, str):
        return [value] if not value.startswith("#") else []
    if isinstance(value, list):
        return [item for child in value for item in _selector_ids(child)]
    if isinstance(value, dict):
        return [item for child in value.values() for item in _selector_ids(child)]
    return []


def _rule_id(value: Any, path: str, errors: list[Diagnostic]) -> tuple[str, bool]:
    name = value if isinstance(value, str) else ""
    if not ID_RE.fullmatch(name):
        errors.append(diagnostic(path, "id deve conter letras minúsculas, números ou underscore (até 64 caracteres)"))
        return Path(path).stem.lower(), False
    return name, True


def compile_spawn_rule(
    path: str,
    data: bytes,
    namespace: str,
    errors: list[Diagnostic],
) -> tuple[str, list[str], bytes] | None:
    """Compile one TOML definition into a Starling-readable biome modifier.

    ``operation`` accepts ``add_spawns``, ``remove_spawns``,
    ``add_spawn_costs`` and ``remove_spawn_costs``. The original single-mob
    fields remain shorthand for one ``add_spawns`` entry.
    """
    rule = parse_toml(data, path, errors)
    expect_keys(rule, {
        "id", "operation", "biomes", "mob", "weight", "min_count", "max_count",
        "spawners", "entity_types", "energy_budget", "charge",
    }, path, errors)
    valid = True
    rule_id, valid_id = _rule_id(rule.get("id", Path(path).stem.lower()), path, errors)
    valid &= valid_id

    operation = rule.get("operation", "add_spawns")
    supported = {"add_spawns", "remove_spawns", "add_spawn_costs", "remove_spawn_costs"}
    if not isinstance(operation, str) or operation not in supported:
        errors.append(diagnostic(path, f"operation inválida; opções: {', '.join(sorted(supported))}"))
        operation = "add_spawns"
        valid = False

    biomes = rule.get("biomes")
    if not _selector(biomes):
        errors.append(diagnostic(path, "biomes obrigatório; use ids/tags, lista não vazia ou seletor neoforge:any/or/and/not"))
        biomes = "minecraft:plains"
        valid = False

    references: list[str] = []
    modifier: dict[str, Any] = {"type": f"neoforge:{operation}", "biomes": holder_set(biomes)}
    if operation == "add_spawns":
        raw_spawners = rule.get("spawners")
        if raw_spawners is None:
            raw_spawners = [{
                key: rule.get(key)
                for key in ("mob", "weight", "min_count", "max_count")
            }]
        if not isinstance(raw_spawners, list) or not raw_spawners:
            errors.append(diagnostic(path, "spawners deve ser uma lista TOML [[spawners]] não vazia"))
            raw_spawners = []
            valid = False
        compiled_spawners = []
        for index, entry in enumerate(raw_spawners):
            where = f"{path} [[spawners]] #{index + 1}"
            if not isinstance(entry, dict):
                errors.append(diagnostic(path, f"spawners[{index}] deve ser uma tabela"))
                valid = False
                continue
            expect_keys(entry, {"mob", "weight", "min_count", "max_count"}, where, errors)
            mob = entry.get("mob")
            if isinstance(mob, str) and ":" not in mob and ID_RE.fullmatch(mob):
                mob = f"{namespace}:{mob}"
            if not isinstance(mob, str) or not NAMESPACED_ID_RE.fullmatch(mob):
                errors.append(diagnostic(path, f"spawners[{index}].mob deve ser um id local ou namespace:caminho"))
                valid = False
                continue
            nums: dict[str, int] = {}
            for key in ("weight", "min_count", "max_count"):
                value = entry.get(key)
                if isinstance(value, bool) or not isinstance(value, int) or not 1 <= value <= I32_MAX:
                    errors.append(diagnostic(path, f"spawners[{index}].{key} deve ser inteiro entre 1 e {I32_MAX}"))
                    valid = False
                else:
                    nums[key] = value
            if len(nums) == 3 and nums["min_count"] > nums["max_count"]:
                errors.append(diagnostic(path, f"spawners[{index}].min_count não pode ser maior que max_count"))
                valid = False
            if len(nums) == 3:
                compiled_spawners.append({
                    "type": mob, "weight": nums["weight"],
                    "minCount": nums["min_count"], "maxCount": nums["max_count"],
                })
                references.append(mob)
        if compiled_spawners:
            modifier["spawners"] = compiled_spawners[0] if len(compiled_spawners) == 1 else compiled_spawners
    elif operation == "remove_spawns":
        selector = rule.get("entity_types")
        if not _selector(selector):
            errors.append(diagnostic(path, "entity_types obrigatório; use ids/tags ou seletor neoforge:any/or/and/not"))
            valid = False
        else:
            modifier["entity_types"] = holder_set(selector)
            references.extend(_selector_ids(selector))
    elif operation == "add_spawn_costs":
        selector = rule.get("entity_types")
        if not _selector(selector):
            errors.append(diagnostic(path, "entity_types obrigatório; use ids/tags ou seletor neoforge:any/or/and/not"))
            valid = False
        else:
            modifier["entity_types"] = holder_set(selector)
            references.extend(_selector_ids(selector))
        costs: dict[str, float] = {}
        for key in ("energy_budget", "charge"):
            value = rule.get(key)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                errors.append(diagnostic(path, f"{key} deve ser número finito não negativo"))
                valid = False
            else:
                costs[key] = float(value)
        if len(costs) == 2:
            modifier["spawn_cost"] = costs
    else:
        selector = rule.get("entity_types")
        if not _selector(selector):
            errors.append(diagnostic(path, "entity_types obrigatório; use ids/tags ou seletor neoforge:any/or/and/not"))
            valid = False
        else:
            modifier["entity_types"] = holder_set(selector)
            references.extend(_selector_ids(selector))

    if not valid:
        return None
    return rule_id, references, (json.dumps(modifier, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode()
