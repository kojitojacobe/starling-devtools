"""Telas: imagens por cima do jogo, abertas pelos scripts (`behavior/screens/<nome>.toml`).

    [screen]
    image = "assets/textures/gui/jumpscare.png"   # PNG em assets/textures/gui/
    layout = "fill"        # fill: tela inteira (estica) | fit: o maior possível sem distorcer | fixed
    anchor = "center"      # fixed: center, top, bottom, left, right, top_left, top_right, bottom_left, bottom_right
    size = [64, 64]        # fixed: tamanho em pixels de GUI (padrão: o da imagem)
    offset = [0, 0]        # fixed: deslocamento a partir da âncora
    fade_in = 0            # ticks
    fade_out = 0
    sound = "meumod:susto" # opcional: toca ao abrir
    layer = 0              # maior fica por cima
    frames = 1             # animação: quadros empilhados na vertical
    frame_time = 2         # ticks por quadro
    hide_hud = false       # true: enquanto aberta, some a mira, a hotbar, o resto do HUD e a mão

No jogo, o script manda (`jogador:show_screen("jumpscare", 40)`) e o cliente desenha no
`render_gui_post`, como o jumpscare do Boiled One (testado). O PNG vai para
`assets/<mod>/textures/gui/`, que o atlas de GUI enxerga como `<mod>:gui/<nome>`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..script.gerador import rust_str
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
SOUND_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
LAYOUTS = {"fill": 0, "fit": 1, "fixed": 2}
ANCHORS = {"center": (0.5, 0.5), "top": (0.5, 0.0), "bottom": (0.5, 1.0), "left": (0.0, 0.5),
           "right": (1.0, 0.5), "top_left": (0.0, 0.0), "top_right": (1.0, 0.0),
           "bottom_left": (0.0, 1.0), "bottom_right": (1.0, 1.0)}


@dataclass
class Screen:
    name: str
    sprite: str
    width: int
    height: int  # de um quadro
    frames: int = 1
    frame_time: int = 2
    layout: int = 0
    anchor: tuple = (0.5, 0.5)
    size: tuple = (0.0, 0.0)
    offset: tuple = (0.0, 0.0)
    fade_in: int = 0
    fade_out: int = 0
    sound: str = ""
    layer: int = 0
    hide_hud: bool = False


def _num(value, path, key, errors, lo=0, integer=True):
    ok = isinstance(value, int) if integer else isinstance(value, (int, float))
    if isinstance(value, bool) or not ok or value < lo:
        errors.append(_diag(path, f"[screen].{key} deve ser {'inteiro' if integer else 'número'} >= {lo}"))
        return None
    return value


def compile_screen(path: str, data: bytes, namespace: str, files: dict[str, bytes],
                   errors: list[Diagnostic]) -> Screen | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo da tela deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"screen"}, path, errors)
    sc = doc.get("screen")
    if not isinstance(sc, dict):
        errors.append(_diag(path, "[screen] obrigatório, com image = \"assets/textures/gui/<nome>.png\""))
        return None
    _expect_keys(sc, {"image", "layout", "anchor", "size", "offset", "fade_in", "fade_out", "sound", "layer",
                      "frames", "frame_time", "hide_hud"}, path + " [screen]", errors)
    image = sc.get("image")
    if not isinstance(image, str) or not image.startswith("assets/textures/gui/") or not image.endswith(".png"):
        errors.append(_diag(path, "[screen].image deve ser um PNG em assets/textures/gui/"))
        return None
    png = files.get(image)
    if png is None:
        errors.append(_diag(path, f"[screen].image aponta para arquivo inexistente: {image}"))
        return None
    if len(png) < 24 or png[12:16] != b"IHDR":
        return None  # o validador de arquivos já relatou
    w, h = int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")
    sprite = f"{namespace}:{PurePosixPath(image).relative_to('assets/textures').with_suffix('')}"
    s = Screen(name, sprite, w, h)
    frames = _num(sc.get("frames", 1), path, "frames", errors, 1)
    if frames:
        if h % frames:
            errors.append(_diag(path, f"a imagem tem {h} px de altura, que não divide em {frames} quadros iguais"))
        else:
            s.frames, s.height = frames, h // frames
    s.frame_time = _num(sc.get("frame_time", 2), path, "frame_time", errors, 1) or 2
    layout = sc.get("layout", "fill")
    if layout not in LAYOUTS:
        errors.append(_diag(path, "[screen].layout deve ser fill, fit ou fixed"))
    else:
        s.layout = LAYOUTS[layout]
    anchor = sc.get("anchor", "center")
    if anchor not in ANCHORS:
        errors.append(_diag(path, f"[screen].anchor deve ser um de: {', '.join(ANCHORS)}"))
    else:
        s.anchor = ANCHORS[anchor]
    for key, default in (("size", (float(s.width), float(s.height))), ("offset", (0.0, 0.0))):
        v = sc.get(key, list(default))
        if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                            for x in v)):
            errors.append(_diag(path, f"[screen].{key} deve ser [x, y]"))
        else:
            setattr(s, key, (float(v[0]), float(v[1])))
    if layout != "fixed" and any(k in sc for k in ("anchor", "size", "offset")):
        errors.append(_diag(path, "anchor, size e offset só valem com layout = \"fixed\""))
    s.fade_in = _num(sc.get("fade_in", 0), path, "fade_in", errors) or 0
    s.fade_out = _num(sc.get("fade_out", 0), path, "fade_out", errors) or 0
    layer = sc.get("layer", 0)
    if isinstance(layer, bool) or not isinstance(layer, int):
        errors.append(_diag(path, "[screen].layer deve ser inteiro"))
    else:
        s.layer = layer
    hide = sc.get("hide_hud", False)
    if not isinstance(hide, bool):
        errors.append(_diag(path, "[screen].hide_hud deve ser true ou false"))
    else:
        s.hide_hud = hide
    sound = sc.get("sound", "")
    if sound and (not isinstance(sound, str) or not SOUND_RE.fullmatch(sound)):
        errors.append(_diag(path, "[screen].sound deve ser um id namespace:caminho"))
    else:
        s.sound = sound
    return s


def _f(x: float) -> str:
    return f"{float(x)!r}_f32"


def module_source(screens: list[Screen], namespace: str) -> str:
    """`src/sm_tela.rs`: o pacote servidor -> cliente, o estado no cliente e o desenho."""
    defs = "\n".join(
        f"    Def {{ sprite: {rust_str(s.sprite)}, w: {_f(s.width)}, h: {_f(s.height)}, frames: {s.frames}, "
        f"frame_time: {s.frame_time}, layout: {s.layout}, anchor: [{_f(s.anchor[0])}, {_f(s.anchor[1])}], "
        f"size: [{_f(s.size[0])}, {_f(s.size[1])}], offset: [{_f(s.offset[0])}, {_f(s.offset[1])}], "
        f"fade_in: {s.fade_in}, fade_out: {s.fade_out}, layer: {s.layer}, sound: {rust_str(s.sound)}, "
        f"hide_hud: {'true' if s.hide_hud else 'false'} }},"
        for s in screens)
    payload = rust_str(f"{namespace}:sm_screen")
    return TEMPLATE.replace("@N@", str(len(screens))).replace("@DEFS@", defs).replace("@PAYLOAD@", payload)


TEMPLATE = r'''//! Gerado pelo StarlingNative: telas de behavior/screens/, flash e texto na tela.
//! O servidor manda um pacote ao jogador; o cliente guarda o que está aberto e desenha no
//! `render_gui_post` (o mesmo caminho do jumpscare do Boiled One). O handler nunca devolve Err.
#![allow(dead_code)]

use std::sync::{Mutex, RwLock};

use mod_api::{ClientHost, Compound, DrawContext, EntityRef, JavaString, PayloadId, Registrar, ServerHost, Tag, ToClient, Wire};

use crate::sm_rt as rt;

#[derive(Wire)]
pub struct Tela {
    /// 0 abre tela, 1 fecha tela, 2 flash, 3 texto, 4 vista de outra entidade (id em `color`),
    /// 5 vista de volta ao jogador.
    pub op: u8,
    pub id: u16,
    pub ticks: u32,
    pub color: u32,
    pub text: String,
}

struct Def {
    sprite: &'static str,
    w: f32,
    h: f32,
    frames: u32,
    frame_time: u32,
    layout: u8,
    anchor: [f32; 2],
    size: [f32; 2],
    offset: [f32; 2],
    fade_in: u32,
    fade_out: u32,
    layer: i32,
    sound: &'static str,
    hide_hud: bool,
}

const TELAS: [Def; @N@] = [
@DEFS@
];

static TOKEN: RwLock<Option<ToClient<Tela>>> = RwLock::new(None);

pub fn register(registrar: &mut dyn Registrar) {
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_client_typed::<Tela>(PayloadId(@PAYLOAD@.into()), |value, _| {
        chegou(value);
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

// ------------------------------------------------------------------ servidor

fn enviar(h: &mut dyn ServerHost, e: rt::Ent, tela: Tela) {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return };
    let guard = TOKEN.read().unwrap_or_else(|p| p.into_inner());
    let Some(token) = guard.as_ref() else { return };
    let _ = token.send(h, p, &tela);
}

fn ticks(t: f64) -> u32 {
    t.clamp(1.0, 72_000.0) as u32
}

pub fn show(h: &mut dyn ServerHost, e: rt::Ent, id: usize, t: f64) {
    enviar(h, e, Tela { op: 0, id: id as u16, ticks: ticks(t), color: 0, text: String::new() });
    if let Some(def) = TELAS.get(id)
        && !def.sound.is_empty()
    {
        rt::play_sound(h, e, def.sound, 1.0, 1.0);
    }
}

pub fn hide(h: &mut dyn ServerHost, e: rt::Ent, id: usize) {
    enviar(h, e, Tela { op: 1, id: id as u16, ticks: 0, color: 0, text: String::new() });
}

pub fn flash(h: &mut dyn ServerHost, e: rt::Ent, color: u32, t: f64) {
    enviar(h, e, Tela { op: 2, id: 0, ticks: ticks(t), color, text: String::new() });
}

pub fn text(h: &mut dyn ServerHost, e: rt::Ent, msg: &str, t: f64) {
    enviar(h, e, Tela { op: 3, id: 0, ticks: ticks(t), color: 0, text: msg.to_string() });
}

// ------------------------------------------------------------------ vista de outro ponto

/// Vistas abertas: (jogador, o "olho" invisível, tick em que acaba).
static VISTAS: Mutex<Vec<(u128, EntityRef, f64, u32)>> = Mutex::new(Vec::new()); // devtools: reset() no server_stopped

pub fn reset() {
    VISTAS.lock().unwrap_or_else(|p| p.into_inner()).clear();
}

fn fechar_vista(h: &mut dyn ServerHost, jogador: u128) {
    let mut v = VISTAS.lock().unwrap_or_else(|p| p.into_inner());
    let (fechar, resto): (Vec<_>, Vec<_>) = v.drain(..).partition(|x| x.0 == jogador);
    *v = resto;
    drop(v);
    for (_, olho, _, _) in fechar {
        olho.discard(h);
    }
}

/// A vista do jogador vai para `ponto`, olhando para `alvo`, por `ticks`. O jogador fica parado
/// enquanto isso (o jogo não move quem não está com a câmera). Um morcego invisível, sem IA e sem
/// som, serve de olho; ele some quando a vista acaba.
pub fn view_from(h: &mut dyn ServerHost, e: rt::Ent, ponto: rt::V3, alvo: rt::V3, t: f64) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    fechar_vista(h, p.uuid());
    let Some(olho) = rt::spawn(h, e, "minecraft:bat", rt::Pt::V(ponto)) else { return false };
    let nbt: Compound = [
        (JavaString::from("NoAI"), Tag::Byte(1)),
        (JavaString::from("Silent"), Tag::Byte(1)),
        (JavaString::from("NoGravity"), Tag::Byte(1)),
        (JavaString::from("Invulnerable"), Tag::Byte(1)),
        (JavaString::from("Tags"), Tag::List(vec![Tag::String(JavaString::from("sn_view"))])),
    ]
    .into_iter()
    .collect();
    let _ = olho.merge_nbt(h, nbt);
    rt::add_effect(h, Some(olho), "minecraft:invisibility", t + 40.0, 0.0);
    let d = [alvo[0] - ponto[0], alvo[1] - ponto[1], alvo[2] - ponto[2]];
    let yaw = (-d[0].atan2(d[2])).to_degrees() as f32;
    let pitch = (-d[1].atan2((d[0] * d[0] + d[2] * d[2]).sqrt())).to_degrees() as f32;
    let altura = olho.eye_height(&*h).unwrap_or(0.45);
    let _ = olho.teleport_to(h, [ponto[0], ponto[1] - altura, ponto[2]], Some([yaw, pitch]));
    let _ = olho.set_rotation(h, yaw, pitch);
    let _ = olho.set_head_yaw(h, yaw);
    VISTAS.lock().unwrap_or_else(|p| p.into_inner()).push((p.uuid(), olho, rt::now() + ticks(t) as f64, p.entity().id()));
    enviar(h, e, Tela { op: 4, id: 0, ticks: ticks(t), color: olho.id(), text: String::new() });
    true
}

/// A vista volta ao jogador.
pub fn view_reset(h: &mut dyn ServerHost, e: rt::Ent) {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return };
    fechar_vista(h, p.uuid());
    enviar(h, e, Tela { op: 5, id: 0, ticks: 1, color: 0, text: String::new() });
}

/// O jogador está vendo por outro ponto agora?
pub fn in_remote_view(e: rt::Ent) -> bool {
    let Some(e) = e else { return false };
    let v = VISTAS.lock().unwrap_or_else(|p| p.into_inner());
    v.iter().any(|x| x.3 == e.id())
}

/// Servidor, a cada tick: fecha as vistas cujo tempo acabou.
pub fn tick_server(h: &mut dyn ServerHost) {
    let agora = rt::now();
    let vencidas: Vec<u128> = VISTAS
        .lock()
        .unwrap_or_else(|p| p.into_inner())
        .iter()
        .filter(|x| x.2 <= agora)
        .map(|x| x.0)
        .collect();
    for j in vencidas {
        let e = h.player(j).map(|p| p.entity());
        view_reset(h, e);
    }
}

// ------------------------------------------------------------------ cliente

/// Cliente: (id da entidade que a vista deve seguir, tentativas restantes, voltar ao jogador).
static CAMERA: Mutex<(u32, u32, bool)> = Mutex::new((0, 0, false)); // devtools: processo (limpo no logout)

struct Aberta {
    op: u8,
    id: u16,
    total: u32,
    idade: u32,
    color: u32,
    text: String,
}

static ABERTAS: Mutex<Vec<Aberta>> = Mutex::new(Vec::new()); // devtools: processo (limpo no logout)

fn chegou(t: Tela) {
    if t.op == 4 || t.op == 5 {
        let mut c = CAMERA.lock().unwrap_or_else(|p| p.into_inner());
        *c = if t.op == 4 { (t.color, 40, false) } else { (0, 0, true) };
        return;
    }
    let mut v = ABERTAS.lock().unwrap_or_else(|p| p.into_inner());
    if t.op == 1 {
        v.retain(|a| !(a.op == 0 && a.id == t.id));
        return;
    }
    if t.op == 0 && usize::from(t.id) >= TELAS.len() {
        return;
    }
    // Uma tela, um flash e um texto de cada vez: o novo substitui o anterior.
    v.retain(|a| !(a.op == t.op && (t.op != 0 || a.id == t.id)));
    v.push(Aberta { op: t.op, id: t.id, total: t.ticks, idade: 0, color: t.color, text: t.text });
}

/// Um tick do cliente: o tempo das telas abertas passa e a vista segue o olho pedido.
pub fn tick(host: &mut dyn ClientHost) {
    {
        let mut c = CAMERA.lock().unwrap_or_else(|p| p.into_inner());
        if c.2 {
            if let Some(eu) = host.local_player() {
                let _ = host.set_camera_entity(eu.entity());
            }
            *c = (0, 0, false);
        } else if c.1 > 0 {
            // O olho pode chegar ao cliente um pouco depois do pacote: tenta por 2 s.
            c.1 -= 1;
            if let Some(olho) = host.entity(c.0)
                && host.set_camera_entity(olho)
            {
                c.1 = 0;
            }
        }
    }
    let mut v = ABERTAS.lock().unwrap_or_else(|p| p.into_inner());
    for a in v.iter_mut() {
        a.idade += 1;
    }
    v.retain(|a| a.idade < a.total);
}

/// Alguma tela aberta pede `hide_hud`: o mod esconde o HUD (gui_layer_pre) e a mão (render_hand).
pub fn esconde_hud() -> bool {
    ABERTAS
        .lock()
        .unwrap_or_else(|p| p.into_inner())
        .iter()
        .any(|a| a.op == 0 && TELAS.get(usize::from(a.id)).is_some_and(|d| d.hide_hud))
}

pub fn limpar() {
    *CAMERA.lock().unwrap_or_else(|p| p.into_inner()) = (0, 0, false);
    ABERTAS.lock().unwrap_or_else(|p| p.into_inner()).clear();
}

fn alfa(idade: u32, total: u32, fade_in: u32, fade_out: u32) -> f32 {
    let mut a = 1.0_f32;
    if fade_in > 0 && idade < fade_in {
        a = a.min(idade as f32 / fade_in as f32);
    }
    let resta = total.saturating_sub(idade);
    if fade_out > 0 && resta < fade_out {
        a = a.min(resta as f32 / fade_out as f32);
    }
    a.clamp(0.0, 1.0)
}

fn argb(a: f32, rgb: u32) -> u32 {
    (((a * 255.0) as u32) << 24) | (rgb & 0x00FF_FFFF)
}

pub fn desenhar(draw: &mut dyn DrawContext) {
    let v = ABERTAS.lock().unwrap_or_else(|p| p.into_inner());
    if v.is_empty() {
        return;
    }
    let [tw, th] = draw.size();
    let mut ordem: Vec<&Aberta> = v.iter().collect();
    // Telas pela camada; flash e texto sempre por cima.
    ordem.sort_by_key(|a| if a.op == 0 { TELAS[usize::from(a.id)].layer } else { i32::MAX - 2 + i32::from(a.op) });
    for a in ordem {
        match a.op {
            0 => {
                let d = &TELAS[usize::from(a.id)];
                let quadro = if d.frames > 1 { (a.idade / d.frame_time) % d.frames } else { 0 };
                let src = [0.0, quadro as f32 * d.h, d.w, d.h];
                let dst = match d.layout {
                    0 => [0.0, 0.0, tw, th],
                    1 => {
                        let k = (tw / d.w).min(th / d.h);
                        let (w, h) = (d.w * k, d.h * k);
                        [(tw - w) / 2.0, (th - h) / 2.0, w, h]
                    }
                    _ => {
                        let [w, h] = d.size;
                        let x = (tw - w) * d.anchor[0] + d.offset[0];
                        let y = (th - h) * d.anchor[1] + d.offset[1];
                        [x, y, w, h]
                    }
                };
                let tint = argb(alfa(a.idade, a.total, d.fade_in, d.fade_out), 0xFF_FFFF);
                let _ = draw.sprite(d.sprite, src, dst, Some(tint));
            }
            2 => {
                let k = 1.0 - a.idade as f32 / a.total.max(1) as f32;
                draw.fill([0.0, 0.0, tw, th], argb(0.6 * k, a.color));
            }
            _ => {
                let escala = 2.0_f32;
                let w = draw.text_width(&a.text) * escala;
                let cor = argb(alfa(a.idade, a.total, 5, 10).max(0.02), 0xFF_FFFF);
                draw.text_scaled(&a.text, [(tw - w) / 2.0, th * 0.3], escala, cor, true);
            }
        }
    }
}
'''
