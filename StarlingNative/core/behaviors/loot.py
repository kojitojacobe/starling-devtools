"""Saques próprios: behavior/loot/<id>.toml vira a loot table <mod>:<id>, para baús e :drop_loot_table().

    rolls = [2, 5]              # quantos itens saem: um número ou [mínimo, máximo]

    [[items]]
    item = "minecraft:diamond"
    count = [1, 3]              # quantos em cada pilha
    weight = 2                  # comparado com o dos outros
    enchant = 30                # nível da mesa de encantamentos, ou [mínimo, máximo]

    [[items]]                   # sem item: não sai nada
    weight = 10

    add_to = ["minecraft:chests/simple_dungeon"]   # também acrescenta este saque a estas tabelas do jogo
    chance = 0.35                                  # só com add_to: de 0 a 1, a chance em cada baú

O formato gerado é o das loot tables do Minecraft 26.3 (loot_table/chests/ do jogo).
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml
from .spawn_rules import ID_RE, NAMESPACED_ID_RE

MAX_ITEMS = 256


def _range(value: Any, high: int, low: int = 1) -> tuple[int, int] | None:
    pair = value if isinstance(value, list) else [value, value]
    if len(pair) != 2 or not all(isinstance(n, int) and not isinstance(n, bool) and low <= n <= high for n in pair) or pair[0] > pair[1]:
        return None
    return pair[0], pair[1]


def _number(pair: tuple[int, int]) -> Any:
    return pair[0] if pair[0] == pair[1] else {"type": "minecraft:uniform", "min": pair[0], "max": pair[1]}


def compile_loot(path: str, data: bytes, namespace: str, errors: list[Diagnostic], extras: list | None = None) -> dict[str, bytes]:
    """Os arquivos de um saque; {} se houver erro. `extras` recebe (tabela do jogo, grupo a acrescentar)."""
    table = parse_toml(data, path, errors)
    before = len(errors)
    expect_keys(table, {"rolls", "items", "add_to", "chance"}, path, errors)
    loot_id = Path(path).stem
    if not ID_RE.fullmatch(loot_id):
        errors.append(diagnostic(path, "o nome do arquivo é o id do saque: use letras minúsculas, números e underscore"))

    def read(source: dict, key: str, default: Any, high: int, where: str, low: int = 1) -> tuple[int, int]:
        pair = _range(source.get(key, default), high, low)
        if pair is None:
            errors.append(diagnostic(where, f"{key} deve ser um inteiro de {low} a {high} ou [mínimo, máximo]"))
        return pair or (1, 1)

    rolls = read(table, "rolls", 1, 64, path, 0)
    items = table.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_ITEMS or not all(isinstance(i, dict) for i in items):
        errors.append(diagnostic(path, f"items obrigatório: de 1 a {MAX_ITEMS} tabelas [[items]]"))
        items = []
    entries = []
    for number, item in enumerate(items, 1):
        where = f"{path} [[items]] {number}"
        expect_keys(item, {"item", "count", "weight", "enchant"}, where, errors)
        weight = read(item, "weight", 1, 10000, where)
        if weight[0] != weight[1]:
            errors.append(diagnostic(where, "weight deve ser um número só"))
        if "item" not in item:
            if set(item) - {"weight"}:
                errors.append(diagnostic(where, "count e enchant precisam de item"))
            entries.append({"type": "minecraft:empty", "weight": weight[0]})
            continue
        name = item["item"]
        if isinstance(name, str) and ID_RE.fullmatch(name):
            name = f"{namespace}:{name}"
        if not isinstance(name, str) or not NAMESPACED_ID_RE.fullmatch(name):
            errors.append(diagnostic(where, "item deve ser o id de um item seu ou namespace:caminho"))
            continue
        modifiers = []
        if "count" in item:
            modifiers.append({"type": "minecraft:set_count", "count": _number(read(item, "count", 1, 64, where))})
        if "enchant" in item:
            modifiers.append({"type": "minecraft:enchant_with_levels", "levels": _number(read(item, "enchant", 1, 100, where)),
                              "options": "#minecraft:on_random_loot"})
        entry: dict[str, Any] = {"type": "minecraft:item", "name": name, "weight": weight[0]}
        if modifiers:
            entry["modifier"] = modifiers if len(modifiers) > 1 else modifiers[0]
        entries.append(entry)
    add_to = table.get("add_to", [])
    if not isinstance(add_to, list) or not all(isinstance(t, str) and re.fullmatch(r"[a-z0-9_.-]+:[a-z0-9_./-]+", t) for t in add_to):
        errors.append(diagnostic(path, 'add_to deve ser uma lista de saques do jogo, como ["minecraft:chests/simple_dungeon"]'))
        add_to = []
    chance = table.get("chance", 1)
    if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not 0.0001 <= chance <= 1:
        errors.append(diagnostic(path, "chance deve ser um número maior que 0, até 1"))
        chance = 1
    if "chance" in table and "add_to" not in table:
        errors.append(diagnostic(path, "chance só vale com add_to"))
    if len(errors) > before:
        return {}
    if extras is not None and add_to:
        sai = round(chance * 10000)
        sorteio = [{"type": "minecraft:loot_table", "value": f"{namespace}:{loot_id}", "weight": sai}]
        if sai < 10000:
            sorteio.append({"type": "minecraft:empty", "weight": 10000 - sai})
        extras += [(t, {"rolls": 1, "entries": sorteio}) for t in add_to]
    out = {"type": "minecraft:chest", "pools": [{"rolls": _number(rolls), "entries": entries}]}
    return {f"data/{namespace}/loot_table/{loot_id}.json": (json.dumps(out, indent=2, ensure_ascii=False) + "\n").encode()}


def register_rust(extras: list) -> str:
    """O corpo do gancho loot_table_load: acrescenta os grupos às tabelas do jogo."""
    lines = ["        let novos: &[&str] = match event.id {"]
    for tabela in sorted({t for t, _ in extras}):
        grupos = ", ".join(json.dumps(json.dumps(g)) for t, g in extras if t == tabela)
        lines.append(f"            {json.dumps(tabela)} => &[{grupos}],")
    lines += ["            _ => return,", "        };",
              '        if let Some(grupos) = event.table.get_mut("pools").and_then(|p| p.as_array_mut()) {',
              "            grupos.extend(novos.iter().filter_map(|g| g.parse().ok()));", "        }"]
    return "\n".join(lines)
