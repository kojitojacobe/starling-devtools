"""Tipos de dano próprios: `behavior/damage_types/<nome>.toml` -> `data/<mod>/damage_type/<nome>.json`.

    [damage_type]
    death_message = "%1$s foi fervido"                               # %1$s = quem morreu
    death_message_player = "%1$s foi fervido fugindo de %2$s"        # opcional: com atacante
    exhaustion = 0.8          # fome gasta ao levar o dano (padrão 0.1)
    scaling = "never"         # never | always | when_caused_by_living_non_player (dificuldade)
    effects = "burning"       # hurt | thorns | drowning | burning | poking | freezing (som do dano)

Vira o id `<mod>:<nome>`, para `alvo:hurt(dano, "<mod>:<nome>")` e `[entity].immune`.
"""
from __future__ import annotations

import json
import math
import re
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
SCALING = ("never", "always", "when_caused_by_living_non_player")
EFFECTS = ("hurt", "thorns", "drowning", "burning", "poking", "freezing")


def compile_damage_type(path: str, data: bytes, namespace: str, out: dict[str, bytes], lang: dict,
                        errors: list[Diagnostic]) -> str | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo do tipo de dano deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"damage_type"}, path, errors)
    d = doc.get("damage_type")
    if not isinstance(d, dict):
        errors.append(_diag(path, "[damage_type] obrigatório, com death_message"))
        return None
    where = path + " [damage_type]"
    _expect_keys(d, {"death_message", "death_message_player", "exhaustion", "scaling", "effects"}, where, errors)
    message_id = f"{namespace}.{name}"
    record: dict = {"message_id": message_id}
    exhaustion = d.get("exhaustion", 0.1)
    if isinstance(exhaustion, bool) or not isinstance(exhaustion, (int, float)) or not math.isfinite(exhaustion) \
            or exhaustion < 0:
        errors.append(_diag(where, "exhaustion deve ser um número >= 0"))
        exhaustion = 0.1
    record["exhaustion"] = float(exhaustion)
    scaling = d.get("scaling", "never")
    if scaling not in SCALING:
        errors.append(_diag(where, f"scaling deve ser um de: {', '.join(SCALING)}"))
    record["scaling"] = scaling
    effects = d.get("effects")
    if effects is not None:
        if effects not in EFFECTS:
            errors.append(_diag(where, f"effects deve ser um de: {', '.join(EFFECTS)}"))
        else:
            record["effects"] = effects
    msg = d.get("death_message")
    if not isinstance(msg, str) or "%1$s" not in msg:
        errors.append(_diag(where, "death_message obrigatório e precisa ter %1$s (o nome de quem morreu)"))
    else:
        lang[f"death.attack.{message_id}"] = msg
        # sem versão com atacante, o jogo mostraria a chave crua
        lang[f"death.attack.{message_id}.player"] = msg
        lang[f"death.attack.{message_id}.item"] = msg
    pmsg = d.get("death_message_player")
    if pmsg is not None:
        if not isinstance(pmsg, str) or "%1$s" not in pmsg:
            errors.append(_diag(where, "death_message_player precisa ter %1$s (e %2$s para o atacante)"))
        else:
            lang[f"death.attack.{message_id}.player"] = pmsg
    out[f"data/{namespace}/damage_type/{name}.json"] = (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode()
    return f"{namespace}:{name}"
