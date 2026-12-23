"""[visual.variants.<nome>]: outras aparências do mesmo mob, trocadas por mob:set_variant("nome").

    [visual.variants.walking]
    texture = ["assets/textures/entity/a_1.png", "assets/textures/entity/a_2.png"]  # ou um PNG só
    glow = "assets/textures/entity/a_glow.png"      # opcional: um só, ou um para cada textura
    model = "assets/geo/entity/a_low.geo.json"      # opcional: sem ele, o modelo de [visual]
    frame_time = 4                                  # ticks de cada textura, se forem várias

Viram a tabela de src/sm_variante.rs (core/script/variante.rs)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

KEYS = {"texture", "glow", "model", "frame_time"}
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
    out = []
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
        out.append(Variant(name, textures, glows, model, float(time)))
    return out


# Os métodos dos scripts; sem script, não há sm_rt nem quem os chame.
_PONTES = """
// ---- servidor

/// mob:set_variant("nome"): "default" volta à aparência de [visual].
#[allow(dead_code)]
pub fn set(h: &mut dyn mod_api::ServerHost, e: crate::sm_rt::Ent, nome: &str) {
    let (Some(chave), Some(e)) = (CHAVE.get(), e) else { return };
    let nome = if nome == "default" { "" } else { nome };
    let dono = || Holder::Entity(e.id());
    if chave.get(h, dono(), |antes| antes != nome).unwrap_or(true) {
        let _ = chave.set(h, dono(), nome.to_string());
    }
}

/// mob:variant(): o nome da aparência de agora. Só consulta, para valer também onde o mundo não muda.
#[allow(dead_code)]
pub fn get(h: &dyn mod_api::Host, e: crate::sm_rt::Ent) -> String {
    let ler = || {
        let (chave, e) = CHAVE.get().zip(e)?;
        let todos = h.query(chave).ok()?;
        let escopo = h.attachment_read_scope().ok()?;
        todos.get(escopo, AttachmentHolder::Entity(e), |nome| nome.cloned()).ok()?
    };
    ler().filter(|n| !n.is_empty()).unwrap_or_else(|| "default".to_string())
}
"""


def module(mobs: list, mod_id: str, scripts: bool) -> str:
    """src/sm_variante.rs. `mobs` são os GeckoMob, com os ids de asset já prontos em `variants`."""
    lines = []
    for m in mobs:
        for v in m.variants:
            model = f"Some({json.dumps(v.model)})" if v.model else "None"
            lines.append(f"\n    Variante {{ mob: {json.dumps(m.entity_id)}, nome: {json.dumps(v.name)}, modelo: {model}, "
                         f"texturas: &{json.dumps(v.textures)}, brilhos: &{json.dumps(v.glows)}, "
                         f"ticks: {v.frame_time!r} }},")
    source = (Path(__file__).resolve().parents[1] / "script" / "variante.rs").read_text(encoding="utf-8")
    if not scripts:
        source = source.replace(" Holder,", "")
    return (source.replace("/*MOD*/", mod_id).replace("/*PONTES*/", _PONTES if scripts else "")
            .replace("/*VARIANTES*/", "".join(lines) + "\n"))
