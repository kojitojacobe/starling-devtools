"""Abas do inventário criativo: behavior/creative_tabs/<id>.toml (título, ícone e itens em ordem)."""
from __future__ import annotations

import json
from pathlib import Path

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml
from .spawn_rules import ID_RE, NAMESPACED_ID_RE


def compile_tabs(tabs: list[tuple[str, bytes]], namespace: str, known: set[str], out: dict[str, bytes],
                 errors: list[Diagnostic]) -> tuple[dict[str, str], set[str]]:
    """Devolve os textos das abas e os ids do starmod que alguma aba já mostra."""
    lang: dict[str, str] = {}
    listed: set[str] = set()

    def item(value: object, where: str, path: str) -> str | None:
        if isinstance(value, str) and ID_RE.fullmatch(value):
            value = f"{namespace}:{value}"
        if not isinstance(value, str) or not NAMESPACED_ID_RE.fullmatch(value):
            errors.append(diagnostic(path, f"{where} deve ser o id de um item seu ou namespace:caminho"))
            return None
        owner, name = value.split(":", 1)
        if owner == namespace and name not in known:
            errors.append(diagnostic(path, f"{where}: o item '{name}' não existe no starmod"))
            return None
        return value

    for path, data in tabs:
        tab = parse_toml(data, path, errors)
        expect_keys(tab, {"id", "name", "icon", "items"}, path, errors)
        tab_id = tab.get("id", Path(path).stem.lower())
        if not isinstance(tab_id, str) or not ID_RE.fullmatch(tab_id):
            errors.append(diagnostic(path, "id deve conter letras minúsculas, números ou underscore"))
            continue
        if not isinstance(tab.get("name"), str) or not tab["name"].strip():
            errors.append(diagnostic(path, "name obrigatório: o título da aba"))
            continue
        raw = tab.get("items")
        if not isinstance(raw, list) or not raw:
            errors.append(diagnostic(path, "items obrigatório: a lista de itens, na ordem em que aparecem"))
            continue
        items = [i for n, v in enumerate(raw) if (i := item(v, f"items[{n}]", path))]
        repeated = sorted({i for i in items if items.count(i) > 1})
        if repeated:
            errors.append(diagnostic(path, f"item repetido na aba: {', '.join(repeated)}"))
        icon = item(tab.get("icon", raw[0]), "icon", path)
        target = f"data/{namespace}/sunrise/creative_tab/{tab_id}.json"
        if target in out or tab_id == "simplemod_items":
            errors.append(diagnostic(path, f"id de aba repetido ou reservado: {tab_id}"))
            continue
        key = f"itemGroup.{namespace}.{tab_id}"
        lang[key] = tab["name"]
        listed |= {i.split(":", 1)[1] for i in items if i.startswith(f"{namespace}:")}
        out[target] = (json.dumps({"title": key, "icon": icon, "items": items}, indent=2) + "\n").encode()
    return lang, listed
