#!/usr/bin/env python3
"""Gera os dados das extensões de editor (editor/servidor/dados/api.json) a partir do core/.

    python3 ferramentas/gerar_extensao.py

Rode depois de mudar core/script/api.py; o teste test_extensao.py falha se o arquivo estiver velho.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))

from core.script import api  # noqa: E402
from core.script.gerador.comum import TYPE_WORDS  # noqa: E402
from gerar_referencia import _padrao  # noqa: E402

DESTINO = RAIZ / "editor/servidor/dados/api.json"


def tipo(t: str | None) -> str:
    """O nome do tipo como se escreve no Unbreakable; "" = não devolve nada."""
    if t in (None, api.UNIT):
        return ""
    return "entity" if t in (api.SELF, api.ID) else TYPE_WORDS.get(t, t)


def _args(args) -> list:
    return [{"nome": a.name, "tipo": tipo(a.kind), **({"padrao": _padrao(a.default)} if a.default else {})} for a in args]


def _eventos(eventos: dict) -> dict:
    return {n: {"params": [[p, tipo(t)] for p, t in zip(e.names, e.params)], "devolve": tipo(e.returns), "doc": e.doc}
            for n, e in eventos.items()}


def _globais() -> list:
    saida = []
    for assinaturas, doc in api.GLOBALS_DOC.items():
        if assinaturas.startswith("math."):
            continue
        saida.append({"nome": re.match(r"\w+", assinaturas)[0], "assinatura": assinaturas, "doc": doc})
    return saida


def dados() -> dict:
    return {
        "metodos": {n: {"args": _args(m.args), "devolve": tipo(m.returns), "acao": m.write, "doc": m.doc}
                    for n, m in api.METHODS.items()},
        "proprios": {n: {"args": _args(a), "devolve": tipo(r), "acao": False, "doc": d}
                     for n, (a, r, d) in api.STATE_METHODS.items()},
        "textos": {n: {"args": [{"nome": a, "tipo": tipo(t), **({"padrao": _padrao(p)} if p else {})} for a, t, p in args],
                       "devolve": tipo(r), "acao": False, "doc": d}
                   for n, (args, r, _, d, _) in api.STR_METHODS.items()},
        "vetores": {n: {"args": [], "devolve": tipo(r), "acao": False, "doc": ""}
                    for n, (_, r, _) in api.VEC_METHODS.items()},
        "listas": {n: {"uso": uso, "doc": d} for n, (uso, d) in api.LIST_METHODS.items()},
        "tela": {n: {"args": _args(a), "devolve": tipo(r), "acao": True, "doc": d}
                 for n, (a, r, _, d) in api.SCREEN_METHODS.items()},
        "eventos": {"mob": _eventos(api.EVENTS), "items": _eventos(api.ITEM_EVENTS), "blocks": _eventos(api.BLOCK_EVENTS),
                    "effects": _eventos(api.EFFECT_EVENTS), "forms": _eventos(api.FORM_EVENTS),
                    "projectiles": _eventos(api.PROJECTILE_EVENTS),
                    "interface": _eventos(api.INTERFACE_EVENTS),
                    "func": _eventos(api.func_events([]))},
        "globais": _globais(),
        "math": sorted([*api.MATH_1, "random", "min", "max", "atan"]),
        "mathConstantes": list(api.MATH_CONST),
        "camposJogadorTela": list(api.UI_PLAYER_FIELDS),
        "tipos": list(TYPE_WORDS.values()),
    }


def texto() -> str:
    return json.dumps(dados(), ensure_ascii=False, indent=1) + "\n"


if __name__ == "__main__":
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    DESTINO.write_text(texto(), encoding="utf-8")
    d = dados()
    print(f"{DESTINO.relative_to(RAIZ)}: {len(d['metodos'])} métodos, {sum(map(len, d['eventos'].values()))} eventos")
