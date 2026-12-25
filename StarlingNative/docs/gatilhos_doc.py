"""O que cada gatilho de função entrega ao script e de que hook do Starling ele vem.

Usado pela referência em docs/ (gerar_referencia.py) e pela do site (referencia_site.py). Nada aqui é
escrito à mão por gatilho: sai das tabelas do compilador, e o `(id: ...; valor: ...; lugar: ...)` do
texto de cada um em core/func/__init__.py.
"""
from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.func import (GLOBAL_TRIGGERS, PLAYER_TRIGGERS, QUEUED_TRIGGERS, STATE_TRIGGERS, TRIGGER_DOCS,  # noqa: E402
                       WORLD_TRIGGERS)
from core.native import ganchos  # noqa: E402
from core.native.librs import PLAYER_HOOKS  # noqa: E402
from core.script import api  # noqa: E402

# grupo -> (título, frase, gatilhos). Cada grupo é uma página no site.
GRUPOS = {
    "gatilhos-do-jogador": ("Gatilhos: ações do jogador", "O que o jogador faz ou o que acontece com ele.",
                            (*PLAYER_TRIGGERS, *QUEUED_TRIGGERS)),
    "gatilhos-de-estado": ("Gatilhos: estado do jogador", "O que muda no jogador ou em volta dele, conferido a cada tick.",
                           tuple(STATE_TRIGGERS)),
    "gatilhos-do-mundo": ("Gatilhos: mundo", "O que acontece no mundo, com ou sem um jogador por trás.",
                          (*WORLD_TRIGGERS, *GLOBAL_TRIGGERS)),
}
# Acontecem muitas vezes por segundo: o script precisa ser curto.
FREQUENTES = {"block_change", "mob_step", "vehicle_move", "wing_flap", "fluid_spread", "inventory_change", "look_away"}


@dataclass(frozen=True)
class Gatilho:
    nome: str
    quando: str  # sem os parênteses de id/valor/lugar
    quem: str
    id: str  # "" = não informa
    valor: str
    lugar: str
    hook: str  # "" = comparado a cada tick, sem hook próprio


def _partes(doc: str) -> tuple[str, dict]:
    """Separa "(id: o bloco; valor: 0 a 7)" do texto."""
    achado = re.search(r"\s*\(((?:id|valor|lugar): .*)\)\s*$", doc)
    if achado is None:
        return doc, {}
    dados, atual = {}, ""
    for pedaco in achado[1].split("; "):
        chave = re.match(r"(id|valor|lugar): (.*)", pedaco)
        if chave:
            atual = chave[1]
            dados[atual] = chave[2]
        else:
            dados[atual] += "; " + pedaco
    return doc[:achado.start()], dados


def gatilho(nome: str) -> Gatilho:
    quando, dados = _partes(TRIGGER_DOCS[nome])
    hook, quem, lugar = "", "quem passou pelo acontecimento", ""
    if nome in ganchos.EVENTO:
        hook, _cond, dono, pos, _id, _valor = ganchos.EVENTO[nome]
        lugar = "onde aconteceu" if pos else ""
        tipo = dono.split(":")[0]
        if tipo in ("P", "PE"):
            quem = "o jogador mais perto do lugar"
        elif tipo == "T":
            quem = "cada jogador do mundo (a função roda uma vez para cada um)"
    elif nome in PLAYER_HOOKS:
        hook = PLAYER_HOOKS[nome][0]
    elif nome in STATE_TRIGGERS:
        quem = "o jogador que mudou"
    return Gatilho(nome, quando, quem, dados.get("id", ""), dados.get("valor", ""), dados.get("lugar", lugar), hook)


def exemplo_lua(g: Gatilho) -> str:
    """Um `run` curto que usa o que o gatilho entrega."""
    partes = [f'"{g.nome}"']
    if g.id:
        partes.append("jogador:event_id()")
    if g.valor:
        partes.append("jogador:event_value()")
    return f"function run(jogador)\n  jogador:tell({' .. \" \" .. '.join(partes)})\nend"


def _primeiro(entrada) -> str:
    return entrada[0] if isinstance(entrada, tuple) and entrada[0] in ganchos.ASSINATURAS else ""


EVENTOS_POR_TABELA = (("mob", ("MOB", "MOB_LEVE")), ("item", ("ITEM",)), ("bloco", ("BLOCO", "BLOCO_BARULHO")),
                      ("efeito", ("EFEITO", "EFEITO_LEVE")))


def hook_do_evento(script: str, nome: str) -> str:
    """O hook de um evento de script; "" se ele não sai das tabelas de ganchos.py."""
    for dono, tabelas in EVENTOS_POR_TABELA:
        if dono == script:
            for tabela in tabelas:
                if nome in getattr(ganchos, tabela):
                    return _primeiro(getattr(ganchos, tabela)[nome])
    return ""


def mapa_de_hooks() -> dict[str, dict[str, list[str]]]:
    """hook do Starling -> o que o StarlingNative faz com ele."""
    mapa: dict[str, dict[str, list[str]]] = {}
    for nome in TRIGGER_DOCS:
        hook = gatilho(nome).hook
        if hook:
            mapa.setdefault(hook, {"gatilhos": [], "eventos": []})["gatilhos"].append(nome)
    for script, eventos in (("mob", api.EVENTS), ("item", api.ITEM_EVENTS), ("bloco", api.BLOCK_EVENTS),
                            ("efeito", api.EFFECT_EVENTS)):
        for nome in eventos:
            hook = hook_do_evento(script, nome)
            if hook:
                mapa.setdefault(hook, {"gatilhos": [], "eventos": []})["eventos"].append(f"{nome} ({script})")
    return dict(sorted(mapa.items()))
