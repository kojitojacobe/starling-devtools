"""Trocas de aldeão: `behavior/trades/<nome>.toml`, um arquivo por profissão.

    profession = "farmer"

    [[trades]]
    level = 1                                             # 1 (novato) a 5 (mestre)
    wants = { item = "minecraft:emerald", count = 3 }
    also_wants = { item = "ruby" }                        # opcional
    gives = { item = "ruby_hoe" }
    max_uses = 12
    xp = 2

Só gera dados que o Starling já lê: cada troca em data/<ns>/villager_trade/ e o nome dela na tag do
nível, de onde o jogo sorteia as ofertas. O formato é o das trocas do próprio jogo.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml

ID_RE = re.compile(r"[a-z0-9_]{1,64}")
FULL_ID_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
PROFESSIONS = ("armorer", "butcher", "cartographer", "cleric", "farmer", "fisherman", "fletcher", "leatherworker",
               "librarian", "mason", "shepherd", "toolsmith", "weaponsmith")
WANDERING = "wandering_trader"
# O comerciante ambulante não tem níveis: sorteia de três listas.
POOLS = {"buying": "o que ele compra", "common": "o que ele vende", "uncommon": "o que ele vende de mais raro"}
KEYS = {"wants", "also_wants", "gives", "max_uses", "xp", "price_change"}


def _json(value: Any) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def _stack(raw: Any, where: str, namespace: str, item_ids: set[str], errors: list[Diagnostic]) -> dict[str, Any] | None:
    """`{ item = "ruby", count = 2 }` ou só `"ruby"` -> { id, count }."""
    if isinstance(raw, str):
        raw = {"item": raw}
    if not isinstance(raw, dict):
        errors.append(diagnostic(where, "use o id de um item ou { item = ..., count = ... }"))
        return None
    expect_keys(raw, {"item", "count"}, where, errors)
    item, count = raw.get("item"), raw.get("count", 1)
    if isinstance(item, str) and ID_RE.fullmatch(item):
        item = f"{namespace}:{item}"
    if not isinstance(item, str) or not FULL_ID_RE.fullmatch(item):
        errors.append(diagnostic(where, "item obrigatório: o id de um item seu ou namespace:caminho"))
        return None
    owner, name = item.split(":", 1)
    if owner == namespace and name not in item_ids:
        errors.append(diagnostic(where, f"o item '{name}' não existe em behavior/items/ nem em behavior/blocks/"))
    if isinstance(count, bool) or not isinstance(count, int) or not 1 <= count <= 64:
        errors.append(diagnostic(where, "count deve ser um inteiro de 1 a 64"))
        return None
    return {"id": item, "count": count}


def compile_trades(path: str, data: bytes, namespace: str, item_ids: set[str], out: dict[str, bytes],
                   errors: list[Diagnostic], own: set[str] = frozenset()) -> None:
    """`own`: as profissões de behavior/professions/."""
    doc = parse_toml(data, path, errors)
    if not doc:
        return
    expect_keys(doc, {"profession", "trades"}, path, errors)
    name = Path(path).stem
    if not ID_RE.fullmatch(name):
        errors.append(diagnostic(path, "o nome do arquivo deve ter letras minúsculas, números ou underscore"))
        return
    profession = doc.get("profession")
    if profession not in (*PROFESSIONS, WANDERING, *own):
        errors.append(diagnostic(path, f"profession obrigatório: {', '.join((*PROFESSIONS, WANDERING, *sorted(own)))}"))
        return
    trades = doc.get("trades")
    if not isinstance(trades, list) or not trades or not all(isinstance(t, dict) for t in trades):
        errors.append(diagnostic(path, "declare ao menos uma troca com [[trades]]"))
        return
    wandering = profession == WANDERING
    for i, trade in enumerate(trades, 1):
        where = f"{path} [[trades]] {i}"
        before = len(errors)
        if wandering and "level" in trade:
            errors.append(diagnostic(where, "o comerciante ambulante não tem level; use pool"))
        elif not wandering and "pool" in trade:
            errors.append(diagnostic(where, "pool é só do comerciante ambulante; use level"))
        expect_keys(trade, KEYS | {"level", "pool"}, where, errors)
        if wandering:
            group = trade.get("pool", "common")
            if group not in POOLS:
                errors.append(diagnostic(where, f"pool deve ser um de: {', '.join(POOLS)}"))
        else:
            level = trade.get("level", 1)
            if isinstance(level, bool) or not isinstance(level, int) or not 1 <= level <= 5:
                errors.append(diagnostic(where, "level deve ser um inteiro de 1 a 5"))
            group = f"level_{level}"
        for key in ("wants", "gives"):
            if key not in trade:
                errors.append(diagnostic(where, f"{key} obrigatório: o item da troca"))
        stacks = {key: _stack(trade[key], f"{where}.{key}", namespace, item_ids, errors)
                  for key in ("wants", "also_wants", "gives") if key in trade}
        max_uses, xp, change = trade.get("max_uses", 12), trade.get("xp", 1), trade.get("price_change", 0.05)
        if isinstance(max_uses, bool) or not isinstance(max_uses, int) or not 1 <= max_uses <= 10000:
            errors.append(diagnostic(where, "max_uses deve ser um inteiro de 1 a 10000"))
        if isinstance(xp, bool) or not isinstance(xp, int) or not 0 <= xp <= 1000:
            errors.append(diagnostic(where, "xp deve ser um inteiro de 0 a 1000"))
        if isinstance(change, bool) or not isinstance(change, (int, float)) or not 0 <= change <= 1:
            errors.append(diagnostic(where, "price_change deve ser um número de 0 a 1"))
        if len(errors) > before:
            continue
        trade_id = f"{name}_{i}"
        record = {"wants": stacks["wants"], "gives": stacks["gives"], "max_uses": max_uses, "xp": xp,
                  "reputation_discount": float(change)}
        if "also_wants" in stacks:
            record["additional_wants"] = stacks["also_wants"]
        out[f"data/{namespace}/villager_trade/{trade_id}.json"] = _json(record)
        tag = f"data/{namespace if profession in own else 'minecraft'}/tags/villager_trade/{profession}/{group}.json"
        values = json.loads(out[tag])["values"] if tag in out else []
        out[tag] = _json({"values": [*values, f"{namespace}:{trade_id}"]})
