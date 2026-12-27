"""Profissões de aldeão e casas de vila.

`behavior/professions/<nome>.toml`:

    name = "Scribe"
    workstation = "lectern"                           # o bloco do starmod onde trabalha (ou uma lista)
    work_sound = "minecraft:entity.villager.work_librarian"   # opcional
    requested_items = ["minecraft:paper"]             # opcional: o que ele junta do chão

A roupa é `assets/textures/entity/villager/profession/<nome>.png` (e zombie_villager/, para o zumbi); as
trocas vêm de `behavior/trades/`, com `profession = "<nome>"`.

`behavior/village_houses/<nome>.toml`:

    structure = "snowy_scribe"      # um molde de behavior/structures/, com o encaixe das casas do jogo
    villages = ["snowy"]            # plains, desert, savanna, snowy ou taiga
    weight = 5                      # as casas do jogo têm de 1 a 7
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic, expect_keys, parse_toml
from .trades import PROFESSIONS, WANDERING

ID_RE = re.compile(r"[a-z0-9_]{1,64}")
FULL_ID_RE = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
VILLAGES = ("plains", "desert", "savanna", "snowy", "taiga")


@dataclass
class Profession:
    name: str
    workstations: list
    work_sound: str | None = None
    requested: list = field(default_factory=list)
    levels: list = field(default_factory=list)  # os níveis que têm trocas


def compile_profession(path: str, data: bytes, namespace: str, block_ids: set[str], files: dict[str, bytes],
                       lang: dict[str, str], errors: list[Diagnostic]) -> Profession | None:
    antes, name = len(errors), PurePosixPath(path).stem
    doc = parse_toml(data, path, errors)
    if not doc:
        return None
    expect_keys(doc, {"name", "workstation", "work_sound", "requested_items"}, path, errors)
    if not ID_RE.fullmatch(name) or name in (*PROFESSIONS, WANDERING):
        errors.append(diagnostic(path, "o nome do arquivo deve ter letras minúsculas, números ou underscore, e não pode ser o de uma profissão do jogo"))
    titulo = doc.get("name")
    if not isinstance(titulo, str) or not titulo.strip():
        errors.append(diagnostic(path, "name é obrigatório (o nome da profissão)"))
    postos = doc.get("workstation")
    postos = [postos] if isinstance(postos, str) else postos
    if not isinstance(postos, list) or not postos or not all(isinstance(p, str) for p in postos):
        errors.append(diagnostic(path, "workstation é obrigatório: um bloco do starmod, ou uma lista deles"))
        postos = []
    for p in postos:
        if p not in block_ids:
            errors.append(diagnostic(path, f"workstation: o bloco '{p}' não existe em behavior/blocks/"))
    som = doc.get("work_sound")
    pedidos = doc.get("requested_items", [])
    for v in ([som] if som is not None else []) + (pedidos if isinstance(pedidos, list) else [None]):
        if not isinstance(v, str) or not FULL_ID_RE.fullmatch(v):
            errors.append(diagnostic(path, "work_sound e requested_items usam ids completos, como minecraft:paper"))
    if f"assets/textures/entity/villager/profession/{name}.png" not in files:
        errors.append(diagnostic(path, f"falta a roupa: assets/textures/entity/villager/profession/{name}.png"))
    lang[f"entity.minecraft.villager.{namespace}:{name}"] = str(titulo)  # a chave que o jogo procura
    return Profession(name, postos, som, pedidos) if len(errors) == antes else None


def trade_sets(profession: Profession, namespace: str, out: dict[str, bytes]) -> None:
    """Os sorteios de cada nível com trocas: duas ofertas por nível, como nas profissões do jogo."""
    for nivel in range(1, 6):
        if f"data/{namespace}/tags/villager_trade/{profession.name}/level_{nivel}.json" in out:
            profession.levels.append(nivel)
            nome = f"{profession.name}/level_{nivel}"
            out[f"data/{namespace}/trade_set/{nome}.json"] = (json.dumps({
                "amount": 2, "random_sequence": f"{namespace}:trade_set/{nome}", "trades": f"#{namespace}:{nome}"}, indent=2) + "\n").encode()


def register_rust(professions: list[Profession], namespace: str) -> str:
    linhas = []
    ident = lambda v: f"mod_api::Identifier::parse({json.dumps(v)})"  # noqa: E731
    for p in professions:
        postos = [f"{p.name}_{b}" if len(p.workstations) > 1 else p.name for b in p.workstations]
        poi = ", ".join(f"mod_api::PoiKey({ident(f'{namespace}:{n}')}?)" for n in postos)
        stations = ", ".join(f"mod_api::ProfessionWorkstation {{ poi: mod_api::PoiKey({ident(f'{namespace}:{n}')}?), "
                             f"block: {ident(f'{namespace}:{b}')}?, properties: vec![] }}" for n, b in zip(postos, p.workstations))
        pedidos = ", ".join(ident(i) + "?" for i in p.requested)
        trocas = ", ".join(f"({n}, mod_api::TradeSetKey({ident(f'{namespace}:{p.name}/level_{n}')}?))" for n in p.levels)
        som = f"Some({ident(p.work_sound)}?)" if p.work_sound else "None"
        linhas.append(
            "        let mut declarar = || -> Result<(), Box<dyn std::error::Error>> {\n"
            "            event.professions.register(mod_api::ProfessionDefinition {\n"
            f"                key: mod_api::ProfessionKey({ident(f'{namespace}:{p.name}')}?),\n"
            f"                workstations: vec![{stations}],\n                held_poi: vec![{poi}],\n                acquirable_poi: vec![{poi}],\n"
            f"                requested_items: vec![{pedidos}],\n                secondary_blocks: vec![],\n                work_sound: {som},\n"
            f"                trades: vec![{trocas}],\n            }});\n            Ok(())\n        }};\n"
            f"        if let Err(e) = declarar() {{\n            eprintln!(\"[{namespace}] profissão {p.name}: {{e}}\");\n        }}")
    return "\n".join(linhas)


def compile_village_house(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes],
                          errors: list[Diagnostic]) -> None:
    antes, name = len(errors), PurePosixPath(path).stem
    doc = parse_toml(data, path, errors)
    if not doc:
        return
    expect_keys(doc, {"structure", "villages", "weight"}, path, errors)
    if not ID_RE.fullmatch(name):
        errors.append(diagnostic(path, "o nome do arquivo deve ter letras minúsculas, números ou underscore"))
    molde = doc.get("structure")
    if not isinstance(molde, str) or f"behavior/structures/{molde}.nbt" not in files:
        errors.append(diagnostic(path, "structure é obrigatório: o nome de um molde de behavior/structures/, sem o .nbt"))
    vilas = doc.get("villages")
    if not isinstance(vilas, list) or not vilas or any(v not in VILLAGES for v in vilas):
        errors.append(diagnostic(path, f"villages é obrigatório: uma lista com {', '.join(VILLAGES)}"))
    peso = doc.get("weight", 2)
    if not isinstance(peso, int) or isinstance(peso, bool) or not 1 <= peso <= 150:
        errors.append(diagnostic(path, "weight deve ser um inteiro de 1 a 150"))
    if len(errors) > antes:
        return
    out[f"data/{namespace}/worldgen/template_pool/village_{name}.json"] = (json.dumps({
        "sunrise:add_to": [f"minecraft:village/{v}/houses" for v in vilas],
        "elements": [{"element": {"element_type": "minecraft:legacy_single_pool_element", "location": f"{namespace}:{molde}",
                                  "processors": {"processors": []}, "projection": "rigid"}, "weight": peso}]}, indent=2) + "\n").encode()
