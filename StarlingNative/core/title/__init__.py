"""Fundo da tela de título (`behavior/title/<nome>.toml`), um por mod. O logo, os botões e os textos do
jogo continuam por cima.

    [[layer]]                                     # imagens paradas, de trás para a frente
    image = "assets/textures/gui/title/table.png"
    margin = [0, 0]                               # GUI pixels livres [dos lados, em cima e embaixo]

    [pictures]                                    # desenhos sorteados, que aparecem e somem
    images = ["assets/textures/gui/title/a.png"]
    count = [1, 2]                                # quantos de cada vez [mínimo, máximo]
    places = [[0.12, 0.2], [0.57, 0.2]]           # canto de cada lugar, em fração da tela; usados em rodízio
    spread = [0.04, 0.05]                         # quanto o canto pode variar
    size = 0.45                                   # lado, em fração do menor lado da tela
    every = 40                                    # ticks até trocar
    fade = 10                                     # ticks para aparecer e para sumir

    [flip]                                        # animação tocada a cada troca de desenhos
    images = ["assets/textures/gui/title/page_1.png"]
    frame_time = 2
    margin = [50, 0]

    text = "Meu Mod 1.0.0"                        # opcional: em cima da versão do jogo, no canto de baixo
    text_color = "#FFFF55"

As frases amarelas ao lado do logo são `assets/texts/splashes.txt`, uma por linha: entram no sorteio do jogo.

Só a tela principal muda; as outras telas do título (mundos, servidores, opções) ficam como no jogo.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..script.gerador import rust_str
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml


@dataclass
class Title:
    layers: list = field(default_factory=list)    # [(sprite, w, h, [margem x, y])]
    pictures: list = field(default_factory=list)  # [(sprite, w, h)]
    count: tuple = (1, 1)
    places: list = field(default_factory=list)
    spread: tuple = (0.0, 0.0)
    size: float = 0.4
    every: int = 40
    fade: int = 10
    flip: list = field(default_factory=list)
    frame_time: int = 2
    flip_margin: tuple = (0.0, 0.0)
    text: str = ""
    text_color: int = 0xFFFFFF


def compile_title(path: str, data: bytes, namespace: str, files: dict[str, bytes],
                  errors: list[Diagnostic]) -> Title | None:
    before = len(errors)
    toml = _parse_toml(data, path, errors)
    _expect_keys(toml, {"layer", "pictures", "flip", "text", "text_color"}, path, errors)
    out = Title()

    def sprite(ref, where):
        if not isinstance(ref, str) or not ref.startswith("assets/textures/gui/") or not ref.endswith(".png"):
            errors.append(_diag(path, f"{where} deve ser um PNG em assets/textures/gui/"))
            return None
        png = files.get(ref)
        if png is None or len(png) < 24:
            errors.append(_diag(path, f"{where} aponta para arquivo inexistente: {ref}"))
            return None
        name = f"{namespace}:{PurePosixPath(ref).relative_to('assets/textures').with_suffix('')}"
        return name, int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")

    def numbers(table, key, where, default, lo, hi, whole=False):
        value = table.get(key, default)
        kinds = int if whole else (int, float)
        if not (isinstance(value, list) and len(value) == 2
                and all(isinstance(v, kinds) and not isinstance(v, bool) and lo <= v <= hi for v in value)):
            errors.append(_diag(path, f"{where} deve ser [a, b], com {'inteiros' if whole else 'números'} de {lo} a {hi}"))
            return tuple(default)
        return tuple(value)

    def ticks(table, key, where, default, lo):
        value = table.get(key, default)
        if not isinstance(value, int) or isinstance(value, bool) or not lo <= value <= 72000:
            errors.append(_diag(path, f"{where} deve ser inteiro de {lo} a 72000"))
            return default
        return value

    def table(name, keys):
        value = toml.get(name)
        if value is None:
            return None
        if not isinstance(value, dict):
            errors.append(_diag(path, f"[{name}] deve ser uma tabela"))
            return None
        _expect_keys(value, keys, path, errors)
        images = value.get("images")
        if not isinstance(images, list) or not images:
            errors.append(_diag(path, f"{name}.images deve ser uma lista de PNGs"))
            return None
        return value, [s for s in (sprite(i, f"{name}.images") for i in images) if s]

    layers = toml.get("layer", [])
    if not isinstance(layers, list) or not all(isinstance(entry, dict) for entry in layers):
        errors.append(_diag(path, "use [[layer]], uma por imagem"))
        layers = []
    for entry in layers:
        _expect_keys(entry, {"image", "margin"}, path, errors)
        found = sprite(entry.get("image"), "layer.image")
        margin = numbers(entry, "margin", "layer.margin", [0, 0], 0, 1000)
        if found:
            out.layers.append((*found, margin))
    if got := table("pictures", {"images", "count", "places", "spread", "size", "every", "fade"}):
        p, out.pictures = got
        out.count = numbers(p, "count", "pictures.count", [1, 1], 0, 16, whole=True)
        if out.count[0] > out.count[1]:
            errors.append(_diag(path, "pictures.count deve ser [mínimo, máximo]"))
        out.spread = numbers(p, "spread", "pictures.spread", [0, 0], 0, 1)
        places = p.get("places")
        if not isinstance(places, list) or not places:
            errors.append(_diag(path, "pictures.places deve ser uma lista de [x, y], em fração da tela"))
        else:
            out.places = [numbers({"p": v}, "p", "pictures.places", [0, 0], -1, 1) for v in places]
        size = p.get("size", 0.4)
        if isinstance(size, bool) or not isinstance(size, (int, float)) or not 0 < size <= 2:
            errors.append(_diag(path, "pictures.size deve ser maior que 0 e até 2"))
        else:
            out.size = float(size)
        out.every = ticks(p, "every", "pictures.every", 40, 1)
        out.fade = ticks(p, "fade", "pictures.fade", 10, 0)
        if out.fade * 2 > out.every:
            errors.append(_diag(path, "pictures.fade deve caber duas vezes em pictures.every"))
    if got := table("flip", {"images", "frame_time", "margin"}):
        f, out.flip = got
        out.frame_time = ticks(f, "frame_time", "flip.frame_time", 2, 1)
        out.flip_margin = numbers(f, "margin", "flip.margin", [0, 0], 0, 1000)
        if "pictures" not in toml:
            errors.append(_diag(path, "[flip] toca a cada troca de [pictures]; falta [pictures]"))
    out.text = toml.get("text", "")
    if not isinstance(out.text, str) or len(out.text) > 80:
        errors.append(_diag(path, "text deve ser um texto de até 80 letras"))
    color = toml.get("text_color", "#FFFFFF")
    if not isinstance(color, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", color):
        errors.append(_diag(path, 'text_color deve ser uma cor "#RRGGBB"'))
    else:
        out.text_color = int(color[1:], 16)
    if not layers and not out.pictures and len(errors) == before:
        errors.append(_diag(path, "o fundo do título precisa de pelo menos uma [[layer]]"))
    return out if len(errors) == before else None


def _f(x) -> str:
    return f"{float(x)!r}_f32"


def _pair(v) -> str:
    return f"[{_f(v[0])}, {_f(v[1])}]"


def _sprite(s) -> str:
    return f"({rust_str(s[0])}, {_f(s[1])}, {_f(s[2])})"


def module_source(t: Title) -> str:
    """`src/sm_titulo.rs`: o relógio e o desenho do fundo."""
    values = {
        "@LAYERS@": ", ".join(f"({_sprite(s)}, {_pair(s[3])})" for s in t.layers),
        "@PICTURES@": ", ".join(map(_sprite, t.pictures)),
        "@PLACES@": ", ".join(map(_pair, t.places)),
        "@FLIP@": ", ".join(map(_sprite, t.flip)),
        "@FLIP_MARGIN@": _pair(t.flip_margin), "@SPREAD@": _pair(t.spread), "@SIZE@": _f(t.size),
        "@MIN@": str(t.count[0]), "@MAX@": str(t.count[1]), "@EVERY@": str(t.every), "@FADE@": str(t.fade),
        "@FRAME_TIME@": str(t.frame_time),
        "@TEXT@": rust_str(t.text), "@TEXT_COLOR@": f"0xFF{t.text_color:06X}",
    }
    source = TEMPLATE
    for key, value in values.items():
        source = source.replace(key, value)
    return source


TEMPLATE = r'''//! Gerado pelo StarlingNative: o fundo da tela de título (behavior/title/).
//! O jogo chama `screen_render_background` antes do logo e dos botões; aqui só entra a tela "title".

use std::sync::atomic::{AtomicU32, Ordering};

use mod_api::DrawContext;

type Sprite = (&'static str, f32, f32);

const LAYERS: &[(Sprite, [f32; 2])] = &[@LAYERS@];
const PICTURES: &[Sprite] = &[@PICTURES@];
const PLACES: &[[f32; 2]] = &[@PLACES@];
const FLIP: &[Sprite] = &[@FLIP@];
const FLIP_MARGIN: [f32; 2] = @FLIP_MARGIN@;
const SPREAD: [f32; 2] = @SPREAD@;
const SIZE: f32 = @SIZE@;
const COUNT: [u32; 2] = [@MIN@, @MAX@];
const EVERY: u32 = @EVERY@;
const FADE: u32 = @FADE@;
const FRAME_TIME: u32 = @FRAME_TIME@;
const TEXT: &str = @TEXT@;
const TEXT_COLOR: u32 = @TEXT_COLOR@;

static TICKS: AtomicU32 = AtomicU32::new(0); // devtools: processo (só o relógio do desenho)
static SEED: AtomicU32 = AtomicU32::new(0); // devtools: processo

pub fn tick() {
    if TICKS.fetch_add(1, Ordering::Relaxed) == 0 {
        let now = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0, |d| d.subsec_nanos());
        SEED.store(now, Ordering::Relaxed);
    }
}

/// Um sorteio de 0 a 1, sempre igual para a mesma troca (`round`) e a mesma pergunta (`what`).
fn chance(round: u32, what: u32) -> f32 {
    let mut x = SEED.load(Ordering::Relaxed) ^ round.wrapping_mul(0x9E37_79B9) ^ what.wrapping_mul(0x85EB_CA6B);
    for _ in 0..2 {
        x = (x ^ (x >> 16)).wrapping_mul(0x45D9_F3B5);
    }
    ((x ^ (x >> 16)) & 0xFFFF) as f32 / 65536.0
}

fn stretch(draw: &mut dyn DrawContext, s: &Sprite, margin: [f32; 2]) {
    let [w, h] = draw.size();
    let area = [margin[0], margin[1], (w - margin[0] * 2.0).max(0.0), (h - margin[1] * 2.0).max(0.0)];
    let _ = draw.sprite(s.0, [0.0, 0.0, s.1, s.2], area, None);
}

pub fn draw(draw: &mut dyn DrawContext) {
    for (sprite, margin) in LAYERS {
        stretch(draw, sprite, *margin);
    }
    if !TEXT.is_empty() {
        let bottom = draw.size()[1];
        draw.text(TEXT, [2.0, bottom - 20.0], TEXT_COLOR, true);
    }
    if PICTURES.is_empty() {
        return;
    }
    let flip = FLIP.len() as u32 * FRAME_TIME;
    let ticks = TICKS.load(Ordering::Relaxed);
    let (round, at) = (ticks / (EVERY + flip), ticks % (EVERY + flip));
    if at >= EVERY {
        stretch(draw, &FLIP[((at - EVERY) / FRAME_TIME) as usize % FLIP.len()], FLIP_MARGIN);
        return;
    }
    let alpha = if FADE == 0 { 1.0 } else { (at.min(EVERY - at) as f32 / FADE as f32).min(1.0) };
    let tint = ((alpha * 255.0) as u32) << 24 | 0x00FF_FFFF;
    let [w, h] = draw.size();
    let side = w.min(h) * SIZE;
    let count = COUNT[0] + (chance(round, 0) * (COUNT[1] - COUNT[0] + 1) as f32) as u32;
    let (first, turn) = ((chance(round, 1) * PICTURES.len() as f32) as usize, (chance(round, 2) * PLACES.len() as f32) as usize);
    for i in 0..count {
        // Desenhos seguidos na lista: nunca o mesmo duas vezes na mesma página.
        let sprite = &PICTURES[(first + i as usize) % PICTURES.len()];
        let place = PLACES[(turn + i as usize) % PLACES.len()];
        let x = (place[0] + chance(round, 3 + i * 2) * SPREAD[0]) * w;
        let y = (place[1] + chance(round, 4 + i * 2) * SPREAD[1]) * h;
        let _ = draw.sprite(sprite.0, [0.0, 0.0, sprite.1, sprite.2], [x, y, side, side], Some(tint));
    }
}
'''
