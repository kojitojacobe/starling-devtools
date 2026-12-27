"""Geração de mundo: os minérios de behavior/worldgen/.

Só gera dados que o Starling já lê (sem Rust): a feature, onde ela é posta e o biome modifier. O
formato é o do teste content_root_generates_a_biome_modifier_ore (sunrise-sim/src/mod_content_tests.rs).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml
from .spawn_rules import BIOME_TAG_RE, ID_RE, NAMESPACED_ID_RE, _rule_id, _selector, holder_set

STONE = "#minecraft:stone_ore_replaceables"
DEEPSLATE = "#minecraft:deepslate_ore_replaceables"
MIN_Y, MAX_Y = -2032, 2031
MAX_VEIN, MAX_PER_CHUNK = 64, 256
# Como os veios se espalham em height: por igual, ou mais no meio e menos nas pontas.
DISTRIBUTIONS = {"even": "minecraft:uniform", "middle": "minecraft:trapezoid"}


def _json(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def _int(value: Any, low: int, high: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and low <= value <= high


def _target(replaced: str, block: str) -> dict[str, Any]:
    if replaced.startswith("#"):
        return {"target": {"predicate_type": "minecraft:tag_match", "tag": replaced[1:]}, "state": block}
    return {"target": {"predicate_type": "minecraft:block_match", "block": replaced}, "state": block}


def compile_ore(path: str, data: bytes, namespace: str, block_ids: set[str],
                errors: list[Diagnostic]) -> tuple[str, dict[str, bytes]] | None:
    """Um minério -> (id, arquivos gerados), ou None se houver erro."""
    ore = parse_toml(data, path, errors)
    before = len(errors)
    expect_keys(ore, {"id", "block", "deepslate_block", "replaces", "biomes", "height", "vein_size", "per_chunk",
                      "distribution", "air_exposure"},
                path, errors)
    ore_id, _ = _rule_id(ore.get("id", Path(path).stem.lower()), path, errors)

    def block(key: str) -> str:
        value = ore.get(key)
        if isinstance(value, str) and ID_RE.fullmatch(value):
            value = f"{namespace}:{value}"
        if not isinstance(value, str) or not NAMESPACED_ID_RE.fullmatch(value):
            errors.append(diagnostic(path, f"{key} obrigatório: o id de um bloco seu ou namespace:caminho" if key == "block"
                                     else f"{key} deve ser o id de um bloco seu ou namespace:caminho"))
            return ""
        owner, name = value.split(":", 1)
        if owner == namespace and name not in block_ids:
            errors.append(diagnostic(path, f"{key}: o bloco '{name}' não existe em behavior/blocks/"))
        return value

    main = block("block")
    deepslate = block("deepslate_block") if "deepslate_block" in ore else main

    replaces = ore.get("replaces")
    if replaces is None:
        targets = [_target(STONE, main), _target(DEEPSLATE, deepslate)]
    else:
        if "deepslate_block" in ore:
            errors.append(diagnostic(path, "replaces não combina com deepslate_block: use um arquivo para cada bloco"))
        names = replaces if isinstance(replaces, list) else [replaces]
        if not names or not all(isinstance(n, str) and (NAMESPACED_ID_RE.fullmatch(n) or BIOME_TAG_RE.fullmatch(n))
                                for n in names):
            errors.append(diagnostic(path, "replaces deve ser um bloco (minecraft:netherrack), uma tag com # ou uma "
                                           "lista não vazia deles"))
            names = []
        targets = [_target(n, main) for n in names]

    biomes = ore.get("biomes")
    if not _selector(biomes):
        errors.append(diagnostic(path, "biomes obrigatório; use ids/tags, lista não vazia ou seletor neoforge:any/or/and/not"))

    height = ore.get("height")
    if not (isinstance(height, list) and len(height) == 2 and all(_int(y, MIN_Y, MAX_Y) for y in height)
            and height[0] <= height[1]):
        errors.append(diagnostic(path, f"height obrigatório: [mais baixo, mais alto], inteiros entre {MIN_Y} e {MAX_Y}"))
    for key, high in (("vein_size", MAX_VEIN), ("per_chunk", MAX_PER_CHUNK)):
        if not _int(ore.get(key), 1, high):
            errors.append(diagnostic(path, f"{key} obrigatório: inteiro entre 1 e {high}"))
    distribution = ore.get("distribution", "even")
    if distribution not in DISTRIBUTIONS:
        errors.append(diagnostic(path, f"distribution inválido; opções: {', '.join(DISTRIBUTIONS)}"))
    air = ore.get("air_exposure", 1)
    if isinstance(air, bool) or not isinstance(air, (int, float)) or not 0 <= air <= 1:
        errors.append(diagnostic(path, "air_exposure deve ser um número de 0 a 1 (0 = nunca aparece nas cavernas)"))
    if len(errors) > before:
        return None

    name = f"ore_{ore_id}"
    full = f"{namespace}:{name}"
    return ore_id, {
        f"data/{namespace}/worldgen/feature/{name}.json": _json({
            "type": "minecraft:ore", "size": ore["vein_size"], "discard_chance_on_air_exposure": round(1.0 - air, 6),
            "targets": targets}),
        f"data/{namespace}/worldgen/placed_feature/{name}.json": _json({"feature": full, "placement": [
            {"type": "minecraft:count", "count": ore["per_chunk"]},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:height_range", "height": {
                "type": DISTRIBUTIONS[distribution],
                "min_inclusive": {"absolute": height[0]}, "max_inclusive": {"absolute": height[1]}}},
            {"type": "minecraft:biome"}]}),
        f"data/{namespace}/neoforge/biome_modifier/{name}.json": _json({
            "type": "neoforge:add_features", "biomes": holder_set(biomes), "features": full, "step": "underground_ores"}),
    }
