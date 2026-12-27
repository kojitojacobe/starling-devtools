"""Conquistas: `behavior/advancements/<nome>.toml`, uma por arquivo.

    title = "Dragonslayer"
    description = "Kill a dragon"
    icon = "dragon_bone"
    parent = "root"                 # outra conquista do mod, ou "minecraft:story/root"; sem isto, abre uma aba
    background = "block/red_scale"  # só na conquista sem parent: a textura do fundo da aba
    frame = "task"                  # task | goal | challenge
    hidden = false                  # true: só aparece depois de completada
    toast = true                    # o aviso no canto da tela
    announce = true                 # o aviso no chat

    [when]                          # sem [when], só um script completa, com :give_advancement("<mod>:<nome>")
    has = ["ruby"]                  # ter qualquer um destes no inventário (um item ou "#tag")
    killed = ["golem"]              # matar qualquer um destes mobs
    joined = true                   # assim que entra no mundo

Vários em [when]: basta um deles.
"""
from __future__ import annotations

import json
import re
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml

ID_RE = re.compile(r"[a-z0-9_]{1,64}")
FULL_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
KEYS = {"title", "description", "icon", "parent", "background", "frame", "hidden", "toast", "announce", "when"}


def compile_advancements(pending: list[tuple[str, bytes]], namespace: str, item_ids: set[str], mob_ids: set[str],
                         files: dict[str, bytes], lang: dict[str, str], out: dict[str, bytes], errors: list[Diagnostic]) -> None:
    nomes = {PurePosixPath(p).stem for p, _ in pending}
    pais: dict[str, str] = {}
    for path, data in pending:
        name = PurePosixPath(path).stem

        def falha(msg: str) -> None:
            errors.append(diagnostic(path, msg))

        if not ID_RE.fullmatch(name):
            falha("o nome do arquivo deve ter letras minúsculas, números ou underscore")
            continue
        doc = parse_toml(data, path, errors)
        if not doc:
            continue
        expect_keys(doc, KEYS, path, errors)
        for k in ("title", "description"):
            if not isinstance(doc.get(k), str) or not doc[k].strip():
                falha(f"{k} é obrigatório e deve ser um texto")
        chave = f"advancements.{namespace}.{name}"
        lang[f"{chave}.title"], lang[f"{chave}.description"] = str(doc.get("title")), str(doc.get("description"))

        def ident(v, conhecidos: set[str], o_que: str, tag: bool = False) -> str:
            if isinstance(v, str) and ID_RE.fullmatch(v):
                v = f"{namespace}:{v}"
            limpo = v[1:] if tag and isinstance(v, str) and v.startswith("#") else v
            if not isinstance(limpo, str) or not FULL_RE.fullmatch(limpo):
                falha(f"{o_que}: use um id seu ou namespace:caminho")
                return "minecraft:stone"
            if limpo == v and v.startswith(f"{namespace}:") and v.split(":", 1)[1] not in conhecidos:
                falha(f"{o_que}: '{v}' não existe no starmod")
            return v

        display: dict = {"title": {"translate": f"{chave}.title"}, "description": {"translate": f"{chave}.description"},
                         "icon": {"id": ident(doc.get("icon"), item_ids, "icon")}}
        frame = doc.get("frame", "task")
        if frame not in ("task", "goal", "challenge"):
            falha("frame deve ser task, goal ou challenge")
        display["frame"] = frame
        for k, padrao, campo in (("hidden", False, "hidden"), ("toast", True, "show_toast"), ("announce", True, "announce_to_chat")):
            v = doc.get(k, padrao)
            if not isinstance(v, bool):
                falha(f"{k} deve ser true ou false")
            display[campo] = v
        record: dict = {}
        parent = doc.get("parent")
        if parent is None:
            fundo = doc.get("background")
            if not isinstance(fundo, str) or f"assets/textures/{fundo}.png" not in files and not fundo.startswith("minecraft:"):
                falha("a conquista sem parent abre uma aba e precisa de background: um PNG de assets/textures/, sem o .png")
            else:
                display["background"] = fundo if ":" in fundo else f"{namespace}:{fundo}"
        else:
            if "background" in doc:
                falha("background é só da conquista sem parent")
            if isinstance(parent, str) and parent in nomes:
                pais[name] = parent
                parent = f"{namespace}:{parent}"
            if not isinstance(parent, str) or not FULL_RE.fullmatch(parent) or (
                    parent.startswith(f"{namespace}:") and parent.split(":", 1)[1] not in nomes):
                falha(f"parent '{parent}' não é uma conquista do starmod nem um id completo")
            record["parent"] = parent
        when = doc.get("when", {})
        criterios: dict = {}
        if not isinstance(when, dict):
            falha("[when] deve ser uma tabela")
            when = {}
        expect_keys(when, {"has", "killed", "joined"}, f"{path} [when]", errors)
        for k in ("has", "killed"):
            lista = when.get(k, [])
            if not isinstance(lista, list) or (k in when and not lista):
                falha(f"[when].{k} deve ser uma lista com ao menos um id")
                continue
            for i, v in enumerate(lista):
                v = ident(v, item_ids if k == "has" else mob_ids, f"[when].{k}", True)
                if k == "has":
                    criterios[f"has_{i}"] = {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": v}]}}
                else:
                    criterios[f"killed_{i}"] = {"trigger": "minecraft:player_killed_entity", "conditions": {"entity": {
                        "type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:entity_type": v}}}}
        if when.get("joined") is True:
            criterios["joined"] = {"trigger": "minecraft:tick"}
        elif "joined" in when:
            falha("[when].joined só aceita true")
        if not criterios:
            if when:
                continue  # já avisado
            criterios["script"] = {"trigger": "minecraft:impossible"}
        record |= {"display": display, "criteria": criterios, "requirements": [list(criterios)]}
        out[f"data/{namespace}/advancement/{name}.json"] = (json.dumps(record, indent=2, ensure_ascii=False) + "\n").encode()
    for name in pais:
        visto, atual = set(), name
        while atual in pais and atual not in visto:
            visto.add(atual)
            atual = pais[atual]
        if atual in visto:
            errors.append(diagnostic(f"behavior/advancements/{name}.toml", "parent dá a volta: uma conquista não pode depender dela mesma"))
            break
