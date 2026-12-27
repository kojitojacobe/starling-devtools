"""[visual.variants.<nome>]: outras aparências do mesmo mob, trocadas por mob:set_variant("nome").

    [visual.variants.walking]
    texture = ["assets/textures/entity/a_1.png", "assets/textures/entity/a_2.png"]  # ou um PNG só
    glow = "assets/textures/entity/a_glow.png"      # opcional: um só, ou um para cada textura
    model = "assets/geo/entity/a_low.geo.json"      # opcional: sem ele, o modelo de [visual]
    frame_time = 4                                  # ticks de cada textura, se forem várias

Viram a tabela de src/sm_variante.rs (core/script/variante.rs).

[visual.layers.<nome>]: camadas desenhadas por cima da pele, que cada aparência liga com o PNG dela.

    [visual.layers.eyes]
    glow = true               # brilha no escuro
    region = [6, 50, 14, 11]  # opcional: o PNG é só este pedaço da textura, [x, y, largura, altura]

    [visual.variants.red]
    texture = "assets/textures/entity/red.png"
    layers = { eyes = "assets/textures/entity/red_eyes.png" }

`region` usa as medidas do modelo (texture_width e texture_height).

`options` numa camada deixa o script ligá-la no próprio mob, seja qual for a aparência dele:

    [visual.layers.saddle]
    options = { red = "assets/textures/entity/saddle_red.png" }

    mob:set_layer("saddle", "red")   -- "" tira"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

KEYS = {"texture", "glow", "model", "frame_time", "layers"}
LAYER_KEYS = {"glow", "region", "options"}
DEFAULT = "default"  # o nome da aparência de [visual], para voltar a ela
MAX_FRAMES = 32
_NAME = re.compile(r"[a-z][a-z0-9_]*")


@dataclass
class Variant:
    name: str
    textures: list  # caminhos em assets/textures/
    glows: list
    model: str | None = None  # caminho em assets/geo/
    frame_time: float = 4.0
    layers: list = field(default_factory=list)  # [(sprite, brilha, (u0, v0, u1, v1) de 0 a 16 ou None)]


def _texture_size(visual: dict, files: dict) -> tuple | None:
    """texture_width e texture_height do modelo de [visual]."""
    try:
        d = json.loads(files[visual["model"]].decode("utf-8"))["minecraft:geometry"][0]["description"]
        size = float(d["texture_width"]), float(d["texture_height"])
    except (KeyError, IndexError, TypeError, ValueError, UnicodeDecodeError):
        return None
    return size if min(size) > 0 else None


def read_layers(visual: dict, path: str, files: dict, errors: list, diag) -> dict:
    """[visual.layers] conferido: nome -> (brilha, região em UV de 0 a 16 ou None), na ordem do arquivo."""
    table = visual.get("layers")
    if table is None:
        return {}
    if not isinstance(table, dict) or not all(isinstance(v, dict) for v in table.values()):
        errors.append(diag(path, "layers é um grupo de tabelas, uma por camada: [visual.layers.nome]"))
        return {}
    out, size = {}, _texture_size(visual, files)
    for name, v in table.items():
        where = f"{path} [visual.layers.{name}]"
        if not _NAME.fullmatch(name):
            errors.append(diag(where, "nome inválido; use letras minúsculas, números e underscore"))
        for key in sorted(set(v) - LAYER_KEYS):
            errors.append(diag(where, f"chave desconhecida '{key}'; aceitas: {', '.join(sorted(LAYER_KEYS))}"))
        glow = v.get("glow", False)
        if not isinstance(glow, bool):
            errors.append(diag(where, "glow deve ser true ou false (o PNG da camada fica em cada aparência)"))
            glow = False
        region, uv = v.get("region"), None
        if region is not None:
            if (not isinstance(region, list) or len(region) != 4
                    or not all(isinstance(n, (int, float)) and not isinstance(n, bool) for n in region)
                    or min(region) < 0 or min(region[2:]) <= 0):
                errors.append(diag(where, "region deve ser [x, y, largura, altura], nas medidas da textura do modelo"))
            elif size:
                x, y, w, h = map(float, region)
                if x + w > size[0] or y + h > size[1]:
                    errors.append(diag(where, f"region sai da textura do modelo, que mede {size[0]:g}x{size[1]:g}"))
                uv = tuple(round(n, 6) for n in (x / size[0] * 16, y / size[1] * 16,
                                                 (x + w) / size[0] * 16, (y + h) / size[1] * 16))
        out[name] = (glow, uv)
    return out


def read_options(visual: dict, path: str, files: dict, errors: list, diag) -> list:
    """As camadas que o script liga: [(camada, opção, PNG, brilha, região)], na ordem do arquivo."""
    out = []
    table = visual.get("layers") if isinstance(visual.get("layers"), dict) else {}
    for name, (glow, uv) in read_layers(visual, path, files, [], diag).items():
        options, where = table[name].get("options"), f"{path} [visual.layers.{name}]"
        if options is None:
            continue
        if not isinstance(options, dict) or not options:
            errors.append(diag(where, "options deve ser { opcao = \"assets/textures/...png\" }"))
            continue
        for option, png in options.items():
            if not _NAME.fullmatch(option):
                errors.append(diag(where, f"options.{option}: nome inválido; use letras minúsculas, números e underscore"))
            elif not isinstance(png, str):
                errors.append(diag(where, f"options.{option} deve ser um PNG só"))
            elif _pngs(png, f"options.{option}", where, files, errors, diag):
                out.append((name, option, png, glow, uv))
    return out


def _pngs(value, key: str, where: str, files: dict, errors: list, diag) -> list:
    items = value if isinstance(value, list) else [value]
    if not 1 <= len(items) <= MAX_FRAMES:
        errors.append(diag(where, f"{key} aceita de 1 a {MAX_FRAMES} texturas"))
        return []
    for p in items:
        if not isinstance(p, str) or not p.startswith("assets/textures/") or not p.endswith(".png") or p not in files:
            errors.append(diag(where, f"{key} deve apontar para um PNG existente em assets/textures/ ({p!r} não existe)"))
            return []
    return items


def read(visual: dict, path: str, files: dict, errors: list, diag) -> list[Variant]:
    """As variantes de um mob, já conferidas."""
    table = visual.get("variants")
    if table is None:
        return []
    if not isinstance(table, dict) or not all(isinstance(v, dict) for v in table.values()):
        errors.append(diag(path, "variants é um grupo de tabelas, uma por aparência: [visual.variants.nome]"))
        return []
    out, declared = [], read_layers(visual, path, files, [], diag)
    for name, v in table.items():
        where = f"{path} [visual.variants.{name}]"
        if not _NAME.fullmatch(name) or name == DEFAULT:
            errors.append(diag(where, "nome inválido; use letras minúsculas, números e underscore "
                                      f'("{DEFAULT}" já é a aparência de [visual])'))
        for key in sorted(set(v) - KEYS):
            errors.append(diag(where, f"chave desconhecida '{key}'; aceitas: {', '.join(sorted(KEYS))}"))
        if "texture" not in v:
            errors.append(diag(where, "texture é obrigatório"))
            continue
        textures = _pngs(v["texture"], "texture", where, files, errors, diag)
        glows = _pngs(v["glow"], "glow", where, files, errors, diag) if "glow" in v else []
        if textures and len(glows) > 1 and len(glows) != len(textures):
            errors.append(diag(where, f"glow tem {len(glows)} imagens e texture tem {len(textures)}; "
                                      "use uma só ou uma para cada textura"))
        model = v.get("model")
        if model is not None and (not isinstance(model, str) or not model.startswith("assets/geo/")
                                  or not model.endswith(".geo.json") or model not in files):
            errors.append(diag(where, "model deve apontar para um .geo.json existente em assets/geo/"))
            model = None
        time = v.get("frame_time", 4)
        if isinstance(time, bool) or not isinstance(time, (int, float)) or not 1 <= time <= 1200:
            errors.append(diag(where, "frame_time deve ser um número de ticks de 1 a 1200"))
            time = 4
        elif "frame_time" in v and len(textures) == 1:
            errors.append(diag(where, "frame_time só vale com mais de uma textura"))
        layers = v.get("layers", {})
        if not isinstance(layers, dict):
            errors.append(diag(where, "layers deve ser { camada = \"assets/textures/...png\" }"))
            layers = {}
        for key in sorted(set(layers) - set(declared)):
            errors.append(diag(where, f"a camada '{key}' não existe; declare [visual.layers.{key}]"))
        for key, png in layers.items():
            if not isinstance(png, str):
                errors.append(diag(where, f"layers.{key} deve ser um PNG só"))
            else:
                _pngs(png, f"layers.{key}", where, files, errors, diag)
        drawn = [(layers[n], glow, uv) for n, (glow, uv) in declared.items() if isinstance(layers.get(n), str)]
        out.append(Variant(name, textures, glows, model, float(time), drawn))
    return out


# Os métodos dos scripts; sem script, não há sm_rt nem quem os chame.
_PONTES = """
// ---- servidor

/// mob:set_variant("nome"): "default" volta à aparência de [visual].
#[allow(dead_code)]
pub fn set(h: &mut dyn mod_api::ServerHost, e: crate::sm_rt::Ent, nome: &str) {
    let guardado = ler_guardado(&*h, e);
    let (_, ligadas) = separar(&guardado);
    let nome = if nome == "default" { "" } else { nome };
    guardar(h, e, &guardado, juntar(nome, ligadas));
}

/// mob:set_layer("camada", "opção"): liga uma camada com `options`; "" desliga.
#[allow(dead_code)]
pub fn set_layer(h: &mut dyn mod_api::ServerHost, e: crate::sm_rt::Ent, camada: &str, opcao: &str) {
    let guardado = ler_guardado(&*h, e);
    let (nome, ligadas) = separar(&guardado);
    let outras = ligadas.filter(|(c, _)| *c != camada);
    let novo = juntar(nome, outras.chain((!opcao.is_empty()).then_some((camada, opcao))));
    guardar(h, e, &guardado, novo);
}

/// mob:layer("camada"): a opção ligada; "" se nenhuma.
#[allow(dead_code)]
pub fn layer(h: &dyn mod_api::Host, e: crate::sm_rt::Ent, camada: &str) -> String {
    let guardado = ler_guardado(h, e);
    separar(&guardado).1.find(|(c, _)| *c == camada).map(|(_, o)| o.to_string()).unwrap_or_default()
}

#[allow(dead_code)]
fn guardar(h: &mut dyn mod_api::ServerHost, e: crate::sm_rt::Ent, antes: &str, novo: String) {
    if antes != novo && let (Some(chave), Some(e)) = (CHAVE.get(), e) {
        let _ = chave.set(h, Holder::Entity(e.id()), novo);
    }
}

/// mob:variant(): o nome da aparência de agora. Só consulta, para valer também onde o mundo não muda.
#[allow(dead_code)]
pub fn get(h: &dyn mod_api::Host, e: crate::sm_rt::Ent) -> String {
    let guardado = ler_guardado(h, e);
    let nome = separar(&guardado).0;
    if nome.is_empty() { "default" } else { nome }.to_string()
}

#[allow(dead_code)]
fn ler_guardado(h: &dyn mod_api::Host, e: crate::sm_rt::Ent) -> String {
    let ler = || {
        let (chave, e) = CHAVE.get().zip(e)?;
        let todos = h.query(chave).ok()?;
        let escopo = h.attachment_read_scope().ok()?;
        todos.get(escopo, AttachmentHolder::Entity(e), |nome| nome.cloned()).ok()?
    };
    ler().unwrap_or_default()
}
"""


def module(mobs: list, mod_id: str, scripts: bool) -> str:
    """src/sm_variante.rs. `mobs` são os GeckoMob, com os ids de asset já prontos em `variants`."""
    lines, extras = [], []
    for m in mobs:
        base = [Variant("", [m.texture], [m.glow] if m.glow else [])] if m.layer_options else []
        for layer, option, sprite, glow, uv in m.layer_options:
            region = f"Some([{', '.join(map(repr, uv))}])" if uv else "None"
            extras.append(f"\n    ({json.dumps(m.entity_id)}, {json.dumps(layer)}, {json.dumps(option)}, "
                          f"({json.dumps(sprite)}, {str(glow).lower()}, {region})),")
        for v in base + m.variants:
            model = f"Some({json.dumps(v.model)})" if v.model else "None"
            layers = ", ".join(f"({json.dumps(s)}, {str(g).lower()}, "
                               + (f"Some([{', '.join(map(repr, uv))}])" if uv else "None") + ")" for s, g, uv in v.layers)
            lines.append(f"\n    Variante {{ mob: {json.dumps(m.entity_id)}, nome: {json.dumps(v.name)}, modelo: {model}, "
                         f"texturas: &{json.dumps(v.textures)}, brilhos: &{json.dumps(v.glows)}, "
                         f"camadas: &[{layers}], ticks: {v.frame_time!r} }},")
    source = (Path(__file__).resolve().parents[1] / "script" / "variante.rs").read_text(encoding="utf-8")
    if not scripts:
        source = source.replace(" Holder,", "")
    return (source.replace("/*MOD*/", mod_id).replace("/*PONTES*/", _PONTES if scripts else "")
            .replace("/*VARIANTES*/", "".join(lines) + "\n").replace("/*OPCOES*/", "".join(extras) + "\n" if extras else ""))
