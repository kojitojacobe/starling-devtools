"""Validação e geração de blocos declarativos do StarlingNative."""
from __future__ import annotations

import json
import math
import re
import tomllib
from pathlib import Path
from typing import Any, Callable

ID = re.compile(r"[a-z0-9_]{1,64}")
NS_ID = re.compile(r"[a-z0-9_.-]+:[a-z0-9_./-]+")
PROP_TYPES = {
    "hardness": (int, float), "explosion_resistance": (int, float), "light": int,
    "friction": (int, float), "map_color": int, "requires_tool": bool,
    "random_ticks": bool, "occludes": bool, "destroy_overlay": bool,
    "replaceable": bool, "ignited_by_lava": bool, "dynamic_light": bool,
    "vegetation": bool,
}


def compile_block(path: str, data: bytes, namespace: str, files: dict[str, bytes], out: dict[str, bytes], errors: list[Any], diag: Callable[[str, str], Any], info: dict | None = None, storage: dict | None = None) -> str | None:
    """`info`, se dado, recebe {id: (gira, altura do assento ou None)} para o código nativo;
    `storage`, {id: quantos espaços} dos blocos que guardam itens."""
    try: block = tomllib.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
        errors.append(diag(path, f"TOML inválido: {exc}")); return None
    allowed = {"id", "name", "template", "texture", "item", "hardness", "explosion_resistance", "light", "friction", "map_color", "requires_tool", "random_ticks", "occludes", "destroy_overlay", "replaceable", "ignited_by_lava", "dynamic_light", "vegetation", "spawn_rule", "offset", "max_horizontal_offset", "max_vertical_offset", "instrument", "sounds", "push_reaction", "render_shape", "drops", "drop_rolls", "model", "rotation", "shape", "collision", "seat", "storage"}
    for key in sorted(set(block) - allowed): errors.append(diag(path, f"campo desconhecido '{key}'"))
    name = block.get("id", Path(path).stem.lower())
    if not isinstance(name, str) or not ID.fullmatch(name):
        errors.append(diag(path, "id deve conter letras minúsculas, números ou underscore")); return None
    template = block.get("template")
    if not isinstance(template, str) or not template.startswith("minecraft:") or not NS_ID.fullmatch(template):
        errors.append(diag(path, "template obrigatório e deve apontar para um bloco vanilla minecraft:nome")); template = "minecraft:stone"
    props: dict[str, Any] = {}
    for key, val in block.items():
        if key in PROP_TYPES:
            expected = PROP_TYPES[key]
            if isinstance(val, bool) and expected != bool or not isinstance(val, expected):
                errors.append(diag(path, f"{key} tem tipo inválido")); continue
            if key in {"hardness", "explosion_resistance", "friction"} and not math.isfinite(val):
                errors.append(diag(path, f"{key} deve ser finito")); continue
            if key == "hardness" and val < 0 and val != -1:
                errors.append(diag(path, "hardness deve ser -1 (inquebrável) ou não negativo")); continue
            if key in {"explosion_resistance", "friction"} and val < 0:
                errors.append(diag(path, f"{key} deve ser não negativo")); continue
            if key == "light" and not 0 <= val <= 15: errors.append(diag(path, "light deve estar entre 0 e 15")); continue
            if key == "map_color" and not 0 <= val <= 61: errors.append(diag(path, "map_color deve estar entre 0 e 61")); continue
            props[key] = val
    for key, allowed_values in {"push_reaction": {"PUSH_PULL", "PUSH", "POPPED", "IMMOVEABLE", "IGNORE_ENTITY"}, "render_shape": {"MODEL", "ENTITYBLOCK_ANIMATED", "INVISIBLE"}}.items():
        if key in block:
            if not isinstance(block[key], str) or block[key] not in allowed_values: errors.append(diag(path, f"{key} inválido; opções: {', '.join(sorted(allowed_values))}"))
            else: props[key] = block[key]
    for key, allowed_values in {
        "spawn_rule": {"default", "always", "never", "ocelot_or_parrot"},
        "offset": {"NONE", "XZ", "XYZ"},
        "instrument": {"HARP", "BASED_DRUM", "SNARE", "HAT", "BASS", "FLUTE", "BELL", "GUITAR", "CHIME", "XYLOPHONE", "IRON_XYLOPHONE", "COW_BELL", "DIDGERIDOO", "BIT", "BANJO", "PLING"},
    }.items():
        if key in block:
            if not isinstance(block[key], str) or block[key] not in allowed_values:
                errors.append(diag(path, f"{key} inválido; opções: {', '.join(sorted(allowed_values))}"))
            else:
                props[key] = block[key]
    for key, bounds in {"max_horizontal_offset": (0, 0.25), "max_vertical_offset": (0, 0.2)}.items():
        if key in block:
            val = block[key]
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val) or not bounds[0] <= val <= bounds[1]:
                errors.append(diag(path, f"{key} deve ser finito entre {bounds[0]} e {bounds[1]}"))
            else:
                props[key] = val
    if "sounds" in block:
        if not isinstance(block["sounds"], str) or not block["sounds"].startswith("minecraft:") or not NS_ID.fullmatch(block["sounds"]): errors.append(diag(path, "sounds deve ser um id de bloco vanilla minecraft:nome"))
        else: props["sounds"] = block["sounds"]
    item = block.get("item", True)
    if not isinstance(item, bool): errors.append(diag(path, "item deve ser booleano")); item = True
    declaration: dict[str, Any] = {"template": template, "properties": props}
    if not item: declaration["item"] = False
    rotation = block.get("rotation", "none")
    if rotation not in ("none", "horizontal"):
        errors.append(diag(path, 'rotation inválido; opções: "none" ou "horizontal"')); rotation = "none"
    girar = rotation == "horizontal"
    if girar:
        declaration["state_properties"] = {"facing": {"type": "enum", "values": list(FACINGS)}}
    for key, campo in (("shape", "shapes"), ("collision", "collision_shapes")):
        if key in block:
            caixas = _boxes(block[key], key, path, errors, diag)
            if caixas is not None:
                declaration[campo] = _shape_table(caixas, girar)
    if "seat" in block:
        seat = block["seat"]
        if isinstance(seat, bool) or not isinstance(seat, (int, float)) or not 0 <= seat <= 2:
            errors.append(diag(path, "seat deve ser um número entre 0 e 2 (a altura do assento, em blocos)"))
        elif info is not None:
            info[name] = (girar, float(seat))
    if "storage" in block:
        slots = block["storage"]
        if isinstance(slots, bool) or slots not in STORAGE_SIZES:
            errors.append(diag(path, f"storage deve ser {', '.join(map(str, STORAGE_SIZES[:-1]))} ou {STORAGE_SIZES[-1]} "
                                     "(quantos espaços; a tela do baú tem 9 por linha)"))
        elif template not in STORAGE_TEMPLATES:
            errors.append(diag(path, "com storage, template precisa ser um destes blocos, que abrem uma tela ao tocar: "
                                     f"{', '.join(STORAGE_TEMPLATES)} (a aparência vem de texture ou model)"))
        elif "seat" in block:
            errors.append(diag(path, "use storage ou seat, não os dois: tocar no bloco só pode fazer uma coisa"))
        elif storage is not None:
            storage[name] = slots
    if girar and info is not None and name not in info:
        info[name] = (True, None)
    out[f"data/{namespace}/sunrise/block/{name}.json"] = (json.dumps(declaration, indent=2, ensure_ascii=False) + "\n").encode()
    loot = _loot_table(path, block, namespace, name, item, errors, diag)
    if loot is not None:
        out[f"data/{namespace}/loot_table/blocks/{name}.json"] = (json.dumps(loot, indent=2) + "\n").encode()
    texture = block.get("texture")
    if "model" in block:
        if texture is not None:
            errors.append(diag(path, "use texture (cubo) ou model (modelo 3D), não os dois"))
        modelo = _model_3d_block(block["model"], path, namespace, name, files, out, errors, diag)
        if modelo:
            out[f"assets/{namespace}/blockstates/{name}.json"] = _blockstate(modelo, girar)
            if item:
                out[f"assets/{namespace}/items/{name}.json"] = (json.dumps({"model": {"type": "minecraft:model", "model": modelo}}, indent=2) + "\n").encode()
    elif texture is not None:
        if not isinstance(texture, str) or not texture.startswith("assets/textures/block/") or not texture.endswith(".png") or texture not in files:
            errors.append(diag(path, "texture deve apontar para um PNG existente em assets/textures/block/"))
        else:
            texture_name = texture.removeprefix("assets/textures/block/").removesuffix(".png")
            out[f"assets/{namespace}/textures/block/{texture_name}.png"] = files[texture]
            out[f"assets/{namespace}/blockstates/{name}.json"] = _blockstate(f"{namespace}:block/{name}", girar)
            out[f"assets/{namespace}/models/block/{name}.json"] = (json.dumps({"parent": "minecraft:block/cube_all", "textures": {"all": f"{namespace}:block/{texture_name}"}}, indent=2) + "\n").encode()
            if item:
                out[f"assets/{namespace}/items/{name}.json"] = (json.dumps({"model": {"type": "minecraft:model", "model": f"{namespace}:block/{name}"}}, indent=2) + "\n").encode()
    display = block.get("name")
    if display is not None:
        if not isinstance(display, str) or not display.strip(): errors.append(diag(path, "name deve ser texto não vazio"))
        elif item:
            lang = f"assets/{namespace}/lang/en_us.json"
            try: values = json.loads(out.get(lang, files.get(lang, b"{}")).decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc: errors.append(diag(lang, f"JSON de idioma inválido: {exc}")); values = {}
            if not isinstance(values, dict): errors.append(diag(lang, "raiz do idioma precisa ser objeto")); values = {}
            values[f"block.{namespace}.{name}"] = display
            out[lang] = (json.dumps(values, indent=2, ensure_ascii=False) + "\n").encode()
    return name


# storage: os tamanhos da tela de baú do jogo e os blocos do Minecraft que abrem uma tela ao tocar sem
# ter estados próprios nem desenho especial (o clique do bloco novo segue o do template).
STORAGE_SIZES = (9, 18, 27, 36, 45, 54)
STORAGE_TEMPLATES = ("minecraft:crafting_table", "minecraft:cartography_table", "minecraft:smithing_table")

# Ordem dos lados: o primeiro é o padrão do bloco (vanilla põe o valor padrão primeiro).
FACINGS = ("north", "south", "east", "west")
GIRO_Y = {"north": 0, "east": 90, "south": 180, "west": 270}


def rotate_box(box: list, facing: str) -> list:
    """Gira uma caixa [x1, y1, z1, x2, y2, z2] (em 1/16) em volta do centro do bloco, como o
    blockstate gira o modelo (y = 90 por lado, no sentido horário visto de cima)."""
    x1, y1, z1, x2, y2, z2 = box
    for _ in range(GIRO_Y[facing] // 90):
        x1, z1, x2, z2 = 16 - z2, x1, 16 - z1, x2
    return [x1, y1, z1, x2, y2, z2]


def _boxes(valor: Any, key: str, path: str, errors: list, diag) -> list | None:
    """Lista de caixas em 1/16 de bloco (como no Blockbench), de -16 a 32 em cada eixo."""
    if not isinstance(valor, list):
        errors.append(diag(path, f"{key} deve ser uma lista de caixas [x1, y1, z1, x2, y2, z2]")); return None
    caixas = []
    for caixa in valor:
        ok = (isinstance(caixa, list) and len(caixa) == 6
              and all(not isinstance(n, bool) and isinstance(n, (int, float)) and math.isfinite(n) and -16 <= n <= 32 for n in caixa))
        if not ok:
            errors.append(diag(path, f"{key}: cada caixa tem 6 números de -16 a 32 (em 1/16 de bloco): [x1, y1, z1, x2, y2, z2]"))
            return None
        if any(caixa[i] > caixa[i + 3] for i in range(3)):
            errors.append(diag(path, f"{key}: em cada caixa, x1, y1 e z1 não podem passar de x2, y2 e z2"))
            return None
        caixas.append(caixa)
    return caixas


def _blocos(caixas: list) -> list:
    return [[n / 16 if n % 16 else n // 16 for n in c] for c in caixas]


def _shape_table(caixas: list, girar: bool) -> dict:
    if not girar:
        return {"default": _blocos(caixas)}
    return {"properties": ["facing"], "values": {f: _blocos([rotate_box(c, f) for c in caixas]) for f in FACINGS}}


def _blockstate(modelo: str, girar: bool) -> bytes:
    if girar:
        variantes = {f"facing={f}": ({"model": modelo, "y": GIRO_Y[f]} if GIRO_Y[f] else {"model": modelo}) for f in
                     ("north", "east", "south", "west")}
    else:
        variantes = {"": {"model": modelo}}
    return (json.dumps({"variants": variantes}, indent=2) + "\n").encode()


SOBREVIVE = [{"condition": "minecraft:survives_explosion"}]


def _loot_table(path: str, block: dict, namespace: str, name: str, item: bool, errors: list, diag) -> dict | None:
    """`drops`: "self" (padrão com item = true), "none", ou [[drops]] (sorteio por peso a cada quebra)."""
    drops = block.get("drops", "self" if item else "none")
    rolls = block.get("drop_rolls", 1)
    if isinstance(rolls, bool) or not isinstance(rolls, int) or not 1 <= rolls <= 64:
        errors.append(diag(path, "drop_rolls deve ser inteiro entre 1 e 64")); rolls = 1
    if "drop_rolls" in block and not isinstance(drops, list):
        errors.append(diag(path, "drop_rolls só vale com [[drops]] (o sorteio)"))
    if drops == "none":
        return None
    if drops == "self":
        if not item:
            errors.append(diag(path, 'drops = "self" precisa de item = true (não há item para soltar)')); return None
        entries = [{"type": "minecraft:item", "name": f"{namespace}:{name}"}]
        return {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": entries, "conditions": SOBREVIVE}],
                "random_sequence": f"{namespace}:blocks/{name}"}
    if not isinstance(drops, list) or not drops:
        errors.append(diag(path, 'drops deve ser "self", "none" ou uma lista [[drops]] com item, weight e count'))
        return None
    entries = []
    for i, d in enumerate(drops, 1):
        where = f"{path} [[drops]] nº {i}"
        if not isinstance(d, dict):
            errors.append(diag(where, "cada [[drops]] é uma tabela com item, weight e count")); continue
        for key in sorted(set(d) - {"item", "weight", "count"}):
            errors.append(diag(where, f"campo desconhecido '{key}' (use item, weight, count)"))
        it = d.get("item")
        if not isinstance(it, str) or not NS_ID.fullmatch(it):
            errors.append(diag(where, 'item deve ser um id, ex.: "minecraft:diamond" ou "' + namespace + ':rubi"')); continue
        weight = d.get("weight", 1)
        if isinstance(weight, bool) or not isinstance(weight, int) or weight < 1:
            errors.append(diag(where, "weight deve ser inteiro >= 1 (chance relativa às outras opções)")); continue
        count = d.get("count", 1)
        if isinstance(count, int) and not isinstance(count, bool):
            lo = hi = count
        elif isinstance(count, list) and len(count) == 2 and all(isinstance(c, int) and not isinstance(c, bool) for c in count):
            lo, hi = count
        else:
            errors.append(diag(where, "count deve ser um inteiro ou [mínimo, máximo]")); continue
        if not 0 <= lo <= hi <= 64:
            errors.append(diag(where, "count deve ficar entre 0 e 64, com mínimo <= máximo")); continue
        entry: dict[str, Any] = {"type": "minecraft:item", "name": it, "weight": weight}
        if (lo, hi) != (1, 1):
            n = lo if lo == hi else {"type": "minecraft:uniform", "min": lo, "max": hi}
            entry["functions"] = [{"function": "minecraft:set_count", "count": n}]
        entries.append(entry)
    if not entries:
        return None
    return {"type": "minecraft:block", "pools": [{"rolls": rolls, "entries": entries, "conditions": SOBREVIVE}],
            "random_sequence": f"{namespace}:blocks/{name}"}


def _model_3d_block(model, path, namespace, name, files, out, errors, diag):
    """`model`: um modelo JSON de bloco (ex.: do Blockbench) em assets/models/block/. As texturas dele
    são escritas `<mod>:block/<caminho>` e ficam em assets/textures/block/<caminho>.png. O bloco
    continua com a colisão do template: use um template que não seja um cubo cheio se precisar."""
    if not isinstance(model, str) or not model.startswith("assets/models/block/") or not model.endswith(".json"):
        errors.append(diag(path, "model deve apontar para um JSON em assets/models/block/, ex.: assets/models/block/tripe.json"))
        return None
    if model not in files:
        errors.append(diag(path, f"model não existe: {model}")); return None
    try:
        data = json.loads(files[model].decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(diag(model, f"JSON inválido: {exc}")); return None
    if not isinstance(data, dict):
        errors.append(diag(model, "o modelo precisa ser um objeto JSON")); return None
    for key in ("loader", "render_type"):  # campos só do NeoForge/Forge; o Starling não usa
        data.pop(key, None)
    parent = data.get("parent")
    if parent is not None and (not isinstance(parent, str) or parent.startswith(namespace + ":")):
        errors.append(diag(model, "parent só pode ser um modelo do Minecraft (ex.: minecraft:block/cube_all)"))
    if not parent and not data.get("elements"):
        errors.append(diag(model, "o modelo precisa de elements (os cubos) ou de um parent do Minecraft"))
    textures = data.get("textures", {})
    if not isinstance(textures, dict):
        errors.append(diag(model, "textures precisa ser um objeto")); textures = {}
    prefix = f"{namespace}:block/"
    for key, ref in textures.items():
        if not isinstance(ref, str) or ref.startswith("#") or ref.startswith("minecraft:"):
            continue
        if not ref.startswith(prefix):
            errors.append(diag(model, f"textura '{key}' = '{ref}': use '{prefix}<caminho>' (o PNG em assets/textures/block/)"))
            continue
        rel = ref.removeprefix(prefix)
        png = f"assets/textures/block/{rel}.png"
        if png not in files:
            errors.append(diag(model, f"textura '{key}' aponta para {png}, que não existe")); continue
        out[f"assets/{namespace}/textures/block/{rel}.png"] = files[png]
    out[f"assets/{namespace}/models/block/{name}.json"] = (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode()
    return f"{namespace}:block/{name}"
