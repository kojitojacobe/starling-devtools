"""Overlays: imagens por cima do jogo, abertas pelos scripts (`behavior/overlays/<nome>.toml`).

    image = "assets/textures/gui/jumpscare.png"   # PNG em assets/textures/gui/
                                                  # ou em pedaços iguais, uma lista por linha:
                                                  # [["a1.png", "a2.png"], ["b1.png", "b2.png"]]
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
    hide_buttons = false   # true: some tudo isso e também os botões de toque, como o F1

No jogo, o script manda (`jogador:show_overlay("jumpscare", 40)`) e o cliente desenha no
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
class Overlay:
    name: str
    sprites: list[str]  # os pedaços, linha por linha (quase sempre um só)
    columns: int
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
    hide_buttons: bool = False


def _num(value, path, key, errors, lo=0, integer=True):
    ok = isinstance(value, int) if integer else isinstance(value, (int, float))
    if isinstance(value, bool) or not ok or value < lo:
        errors.append(_diag(path, f"{key} deve ser {'inteiro' if integer else 'número'} >= {lo}"))
        return None
    return value


def _pieces(image, path: str, namespace: str, files: dict[str, bytes], errors: list[Diagnostic]):
    """`image`: um PNG, ou linhas de PNGs do mesmo tamanho. O jogo descarta sem aviso imagens de tela
    maiores que 1024x512, então uma página cheia de texto vem em pedaços. Devolve (sprites, colunas, w, h)."""
    rows = [[image]] if isinstance(image, str) else image
    if not (isinstance(rows, list) and rows and all(isinstance(r, list) and r and len(r) == len(rows[0]) for r in rows)):
        errors.append(_diag(path, "image deve ser um PNG ou uma lista de linhas, todas com o mesmo número de pedaços"))
        return None
    sprites, sizes = [], set()
    for piece in (p for row in rows for p in row):
        if not isinstance(piece, str) or not piece.startswith("assets/textures/gui/") or not piece.endswith(".png"):
            errors.append(_diag(path, "image deve ser um PNG em assets/textures/gui/"))
            return None
        png = files.get(piece)
        if png is None:
            errors.append(_diag(path, f"image aponta para arquivo inexistente: {piece}"))
            return None
        if len(png) < 24 or png[12:16] != b"IHDR":
            return None  # o validador de arquivos já relatou
        sizes.add((int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")))
        sprites.append(f"{namespace}:{PurePosixPath(piece).relative_to('assets/textures').with_suffix('')}")
    if len(sizes) > 1:
        errors.append(_diag(path, "os pedaços de image devem ter todos o mesmo tamanho"))
        return None
    w, h = sizes.pop()
    return sprites, len(rows[0]), w * len(rows[0]), h * len(rows)


def compile_overlay(path: str, data: bytes, namespace: str, files: dict[str, bytes],
                   errors: list[Diagnostic]) -> Overlay | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo do overlay deve usar letras minúsculas, números e underscore"))
        return None
    sc = _parse_toml(data, path, errors)
    _expect_keys(sc, {"image", "layout", "anchor", "size", "offset", "fade_in", "fade_out", "sound", "layer",
                      "frames", "frame_time", "hide_hud", "hide_buttons"}, path, errors)
    pieces = _pieces(sc.get("image"), path, namespace, files, errors)
    if pieces is None:
        return None
    sprites, columns, w, h = pieces
    s = Overlay(name, sprites, columns, w, h)
    frames = _num(sc.get("frames", 1), path, "frames", errors, 1)
    if frames and frames > 1 and len(sprites) > 1:
        errors.append(_diag(path, "frames não vale com image em pedaços"))
    elif frames:
        if h % frames:
            errors.append(_diag(path, f"a imagem tem {h} px de altura, que não divide em {frames} quadros iguais"))
        else:
            s.frames, s.height = frames, h // frames
    s.frame_time = _num(sc.get("frame_time", 2), path, "frame_time", errors, 1) or 2
    layout = sc.get("layout", "fill")
    if layout not in LAYOUTS:
        errors.append(_diag(path, "layout deve ser fill, fit ou fixed"))
    else:
        s.layout = LAYOUTS[layout]
    anchor = sc.get("anchor", "center")
    if anchor not in ANCHORS:
        errors.append(_diag(path, f"anchor deve ser um de: {', '.join(ANCHORS)}"))
    else:
        s.anchor = ANCHORS[anchor]
    for key, default in (("size", (float(s.width), float(s.height))), ("offset", (0.0, 0.0))):
        v = sc.get(key, list(default))
        if not (isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool)
                                                            for x in v)):
            errors.append(_diag(path, f"{key} deve ser [x, y]"))
        else:
            setattr(s, key, (float(v[0]), float(v[1])))
    if layout != "fixed" and any(k in sc for k in ("anchor", "size", "offset")):
        errors.append(_diag(path, "anchor, size e offset só valem com layout = \"fixed\""))
    s.fade_in = _num(sc.get("fade_in", 0), path, "fade_in", errors) or 0
    s.fade_out = _num(sc.get("fade_out", 0), path, "fade_out", errors) or 0
    layer = sc.get("layer", 0)
    if isinstance(layer, bool) or not isinstance(layer, int):
        errors.append(_diag(path, "layer deve ser inteiro"))
    else:
        s.layer = layer
    for key in ("hide_hud", "hide_buttons"):
        hide = sc.get(key, False)
        if not isinstance(hide, bool):
            errors.append(_diag(path, f"{key} deve ser true ou false"))
        else:
            setattr(s, key, hide)
    sound = sc.get("sound", "")
    if sound and (not isinstance(sound, str) or not SOUND_RE.fullmatch(sound)):
        errors.append(_diag(path, "sound deve ser um id namespace:caminho"))
    else:
        s.sound = sound
    return s


def _f(x: float) -> str:
    return f"{float(x)!r}_f32"


def module_source(overlays: list[Overlay], namespace: str) -> str:
    """`src/sm_tela.rs`: o pacote servidor -> cliente, o estado no cliente e o desenho."""
    defs = "\n".join(
        f"    Def {{ sprites: &[{', '.join(rust_str(p) for p in s.sprites)}], columns: {s.columns}, w: {_f(s.width)}, h: {_f(s.height)}, frames: {s.frames}, "
        f"frame_time: {s.frame_time}, layout: {s.layout}, anchor: [{_f(s.anchor[0])}, {_f(s.anchor[1])}], "
        f"size: [{_f(s.size[0])}, {_f(s.size[1])}], offset: [{_f(s.offset[0])}, {_f(s.offset[1])}], "
        f"fade_in: {s.fade_in}, fade_out: {s.fade_out}, layer: {s.layer}, sound: {rust_str(s.sound)}, "
        f"hide_hud: {'true' if s.hide_hud else 'false'}, hide_buttons: {'true' if s.hide_buttons else 'false'} }},"
        for s in overlays)
    payload = rust_str(f"{namespace}:sm_screen")
    return TEMPLATE.replace("@N@", str(len(overlays))).replace("@DEFS@", defs).replace("@PAYLOAD@", payload).replace("@MOD@", namespace)


TEMPLATE = r'''//! Gerado pelo StarlingNative: overlays de behavior/overlays/, flash e texto na tela.
//! O servidor manda um pacote ao jogador; o cliente guarda o que está aberto e desenha no
//! `render_gui_post` (o mesmo caminho do jumpscare do Boiled One). O handler nunca devolve Err.
#![allow(dead_code)]

use std::sync::{Mutex, RwLock};

use mod_api::{ClientHost, Compound, DrawContext, EntityRef, HudMode, JavaString, PayloadId, Registrar, ServerHost, Tag, ToClient, Wire};

use crate::sm_rt as rt;

#[derive(Wire)]
pub struct Tela {
    /// 0 abre tela, 1 fecha tela, 2 flash, 3 texto, 4 vista de outro ponto (id do olho em `color`,
    /// lugar em `x`, `y`, `z`, quantos graus dá para girar em `ticks` e inclinar em `id`), 5 vista de volta ao jogador, 6 tremor (força em `x`),
    /// 7 o mundo fica mudo, 8 a vista desliza até `x`, `y`, `z` em `ticks`. Em 4 e 8, `ax`, `ay`, `az` é para onde ela olha.
    pub op: u8,
    pub id: u16,
    pub ticks: u32,
    pub color: u32,
    pub text: String,
    pub x: f64,
    pub y: f64,
    pub z: f64,
    pub ax: f64,
    pub ay: f64,
    pub az: f64,
}

impl Tela {
    fn nova(op: u8) -> Self {
        Tela { op, id: 0, ticks: 1, color: 0, text: String::new(), x: 0.0, y: 0.0, z: 0.0, ax: 0.0, ay: 0.0, az: 0.0 }
    }
}

struct Def {
    /// Os pedaços da imagem, linha por linha.
    sprites: &'static [&'static str],
    columns: usize,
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
    hide_buttons: bool,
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
    enviar(h, e, Tela { id: id as u16, ticks: ticks(t), ..Tela::nova(0) });
    if let Some(def) = TELAS.get(id)
        && !def.sound.is_empty()
    {
        rt::play_sound(h, e, def.sound, 1.0, 1.0);
    }
}

pub fn hide(h: &mut dyn ServerHost, e: rt::Ent, id: usize) {
    enviar(h, e, Tela { id: id as u16, ..Tela::nova(1) });
}

pub fn flash(h: &mut dyn ServerHost, e: rt::Ent, color: u32, t: f64) {
    enviar(h, e, Tela { ticks: ticks(t), color, ..Tela::nova(2) });
}

pub fn text(h: &mut dyn ServerHost, e: rt::Ent, msg: &str, t: f64) {
    enviar(h, e, Tela { ticks: ticks(t), text: msg.to_string(), ..Tela::nova(3) });
}

/// A câmera do jogador treme por `t` ticks. Força 1 = um susto forte. Um tremor novo troca o anterior.
pub fn shake(h: &mut dyn ServerHost, e: rt::Ent, forca: f64, t: f64) {
    if forca.is_finite() {
        enviar(h, e, Tela { ticks: ticks(t), x: forca.clamp(0.0, 5.0), ..Tela::nova(6) });
    }
}

/// Por `t` ticks, este jogador só ouve os sons deste mod (e os cliques dos menus). 0 = o som volta.
pub fn mute(h: &mut dyn ServerHost, e: rt::Ent, t: f64) {
    let resta = if t >= 1.0 { ticks(t) } else { 0 };
    enviar(h, e, Tela { ticks: resta, ..Tela::nova(7) });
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
/// enquanto isso (o jogo não move quem não está com a câmera), mas pode olhar em volta: até `giro`
/// graus para cada lado e `inclina` para cima e para baixo (0 = câmera fixa). Um morcego invisível, sem IA e sem
/// som, serve de olho; ele some quando a vista acaba.
pub fn view_from(h: &mut dyn ServerHost, e: rt::Ent, ponto: rt::V3, alvo: rt::V3, t: f64, giro: f64, inclina: f64) -> bool {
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
    // O olho fica com os pés no ponto, nunca dentro do piso; quem põe a câmera no lugar exato é o cliente.
    let _ = olho.teleport_to(h, ponto, Some([yaw, pitch]));
    let _ = olho.set_rotation(h, yaw, pitch);
    let _ = olho.set_head_yaw(h, yaw);
    VISTAS.lock().unwrap_or_else(|p| p.into_inner()).push((p.uuid(), olho, rt::now() + ticks(t) as f64, p.entity().id()));
    let (giro, inclina) = (giro.clamp(0.0, 180.0) as u32, inclina.clamp(0.0, 89.0) as u16);
    let [ax, ay, az] = alvo;
    enviar(h, e, Tela { color: olho.id(), ticks: giro, id: inclina, x: ponto[0], y: ponto[1], z: ponto[2], ax, ay, az, ..Tela::nova(4) });
    true
}

/// A vista aberta por `view_from` desliza até `ponto` em `t` ticks, virando para `alvo`. Só a câmera se move: o jogador e
/// o olho ficam onde estão. false = não há vista aberta.
pub fn view_to(h: &mut dyn ServerHost, e: rt::Ent, ponto: rt::V3, alvo: rt::V3, t: f64) -> bool {
    if !in_remote_view(e) || !ponto.iter().chain(&alvo).all(|n| n.is_finite()) {
        return false;
    }
    let ([x, y, z], [ax, ay, az]) = (ponto, alvo);
    enviar(h, e, Tela { ticks: ticks(t), x, y, z, ax, ay, az, ..Tela::nova(8) });
    true
}

/// A vista volta ao jogador.
pub fn view_reset(h: &mut dyn ServerHost, e: rt::Ent) {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return };
    fechar_vista(h, p.uuid());
    enviar(h, e, Tela::nova(5));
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

/// Cliente: (id do olho, ponto exato da câmera). Sem isso, a altura dos olhos do jogador desce aos
/// poucos até a do olho novo, e a vista passa por dentro dos blocos no caminho.
static PONTO: Mutex<Option<(u32, [f64; 3])>> = Mutex::new(None); // devtools: processo (limpo no logout)

/// Cliente: a viagem da câmera de `view_to`. Depois de chegar, ela fica no fim do caminho.
#[derive(Clone, Copy)]
struct Viagem {
    de: [f64; 3],
    ate: [f64; 3],
    /// Para onde a câmera estava virada na saída: [yaw, pitch].
    virada: [f32; 2],
    alvo: [f64; 3],
    idade: u32,
    total: u32,
}

static VIAGEM: Mutex<Option<Viagem>> = Mutex::new(None); // devtools: processo (limpo no logout)

fn suave(t: f64) -> f64 {
    let t = t.clamp(0.0, 1.0);
    t * t * (3.0 - 2.0 * t)
}

/// [yaw, pitch] de quem está em `de` e olha para `para`.
fn virado(de: [f64; 3], para: [f64; 3]) -> [f32; 2] {
    let d = [para[0] - de[0], para[1] - de[1], para[2] - de[2]];
    [(-d[0].atan2(d[2])).to_degrees() as f32, (-d[1].atan2((d[0] * d[0] + d[2] * d[2]).sqrt())).to_degrees() as f32]
}

impl Viagem {
    fn feito(&self, partial: f32) -> f64 {
        (f64::from(self.idade) + f64::from(partial)) / f64::from(self.total.max(1))
    }

    fn lugar(&self, partial: f32) -> [f64; 3] {
        let k = suave(self.feito(partial));
        std::array::from_fn(|i| self.de[i] + (self.ate[i] - self.de[i]) * k)
    }

    /// No primeiro terço do caminho ela vira para o alvo; depois, não tira os olhos dele.
    fn rumo(&self, partial: f32) -> [f32; 2] {
        let k = suave(self.feito(partial) * 3.0) as f32;
        let fim = virado(self.lugar(partial), self.alvo);
        let volta = (fim[0] - self.virada[0] + 180.0).rem_euclid(360.0) - 180.0;
        [self.virada[0] + volta * k, self.virada[1] + (fim[1] - self.virada[1]) * k]
    }
}

/// Cliente: o quanto o jogador já virou a câmera de `view_from` com o dedo, o mouse ou o controle.
struct Olhar {
    yaw: f32,
    pitch: f32,
    /// Até onde vai, em graus: 0 = câmera fixa, 180 = dá a volta toda.
    giro: f32,
    inclina: f32,
}

static OLHAR: Mutex<Olhar> = Mutex::new(Olhar { yaw: 0.0, pitch: 0.0, giro: 0.0, inclina: 0.0 }); // devtools: processo (limpo no logout)

struct Tremor {
    alvo: f32,
    resta: u32,
    /// A força no tick anterior e agora: ela sobe e desce aos poucos.
    antes: f32,
    forca: f32,
    tempo: u32,
}

static TREMOR: Mutex<Tremor> = Mutex::new(Tremor { alvo: 0.0, resta: 0, antes: 0.0, forca: 0.0, tempo: 0 }); // devtools: processo (limpo no logout)

struct Aberta {
    op: u8,
    id: u16,
    total: u32,
    idade: u32,
    color: u32,
    text: String,
}

static ABERTAS: Mutex<Vec<Aberta>> = Mutex::new(Vec::new()); // devtools: processo (limpo no logout)

/// Ticks até o mundo voltar a ter som.
static MUDO: Mutex<u32> = Mutex::new(0); // devtools: processo (limpo no logout)

/// Este som deve ser calado agora?
pub fn cala(som: &str) -> bool {
    *MUDO.lock().unwrap_or_else(|p| p.into_inner()) > 0 && !som.starts_with("@MOD@:") && !som.starts_with("minecraft:ui.")
}

fn chegou(t: Tela) {
    if t.op == 7 {
        *MUDO.lock().unwrap_or_else(|p| p.into_inner()) = t.ticks;
        return;
    }
    if t.op == 6 {
        let mut v = TREMOR.lock().unwrap_or_else(|p| p.into_inner());
        v.alvo = t.x as f32;
        v.resta = t.ticks;
        return;
    }
    if t.op == 8 {
        let mut v = VIAGEM.lock().unwrap_or_else(|p| p.into_inner());
        if let Some(antes) = *v {
            *v = Some(Viagem {
                de: antes.lugar(0.0),
                ate: [t.x, t.y, t.z],
                virada: antes.rumo(0.0),
                alvo: [t.ax, t.ay, t.az],
                idade: 0,
                total: t.ticks,
            });
        }
        return;
    }
    if t.op == 4 || t.op == 5 {
        let aqui = [t.x, t.y, t.z];
        let alvo = [t.ax, t.ay, t.az];
        // Uma viagem parada: é dela que a próxima `view_to` sai.
        *VIAGEM.lock().unwrap_or_else(|p| p.into_inner()) =
            (t.op == 4).then(|| Viagem { de: aqui, ate: aqui, virada: virado(aqui, alvo), alvo, idade: 1, total: 1 });
        let (giro, inclina) = if t.op == 4 { (t.ticks as f32, f32::from(t.id)) } else { (0.0, 0.0) };
        *OLHAR.lock().unwrap_or_else(|p| p.into_inner()) = Olhar { yaw: 0.0, pitch: 0.0, giro, inclina };
        *PONTO.lock().unwrap_or_else(|p| p.into_inner()) = (t.op == 4).then_some((t.color, [t.x, t.y, t.z]));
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

/// Como a interface estava antes de uma tela com `hide_buttons`, para voltar a ser igual depois.
static INTERFACE: Mutex<Option<HudMode>> = Mutex::new(None); // devtools: processo (volta ao normal no logout)

fn mostrar_interface(host: &mut dyn ClientHost, mostrar: bool) {
    let mut antes = INTERFACE.lock().unwrap_or_else(|p| p.into_inner());
    if mostrar {
        if let Some(modo) = antes.take() {
            host.set_hud_mode(modo);
        }
    } else if host.hud_mode() != HudMode::AllHidden {
        antes.get_or_insert(host.hud_mode());
        host.set_hud_mode(HudMode::AllHidden);
    }
}

/// Um tick do cliente: o tempo das telas abertas passa e a vista segue o olho pedido.
pub fn tick(host: &mut dyn ClientHost) {
    {
        let mut m = MUDO.lock().unwrap_or_else(|p| p.into_inner());
        *m = m.saturating_sub(1);
    }
    if let Some(v) = VIAGEM.lock().unwrap_or_else(|p| p.into_inner()).as_mut() {
        v.idade = (v.idade + 1).min(v.total);
    }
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
    {
        let mut t = TREMOR.lock().unwrap_or_else(|p| p.into_inner());
        t.antes = t.forca;
        t.tempo = t.tempo.wrapping_add(1) % 72_000;
        if t.resta > 0 {
            t.resta -= 1;
            t.forca += (t.alvo - t.forca) * 0.5;
        } else {
            t.forca = if t.forca < 0.01 { 0.0 } else { t.forca * 0.7 };
        }
    }
    let mut v = ABERTAS.lock().unwrap_or_else(|p| p.into_inner());
    for a in v.iter_mut() {
        a.idade += 1;
    }
    v.retain(|a| a.idade < a.total);
    let limpa = aberta_com(&v, |d| d.hide_buttons);
    drop(v);
    mostrar_interface(host, !limpa);
}

fn aberta_com(abertas: &[Aberta], pede: fn(&Def) -> bool) -> bool {
    abertas.iter().any(|a| a.op == 0 && TELAS.get(usize::from(a.id)).is_some_and(pede))
}

/// Alguma tela aberta pede `hide_hud`: o mod esconde o HUD (gui_layer_pre) e a mão (render_hand).
pub fn esconde_hud() -> bool {
    aberta_com(&ABERTAS.lock().unwrap_or_else(|p| p.into_inner()), |d| d.hide_hud)
}

/// Onde a câmera deve estar neste quadro, se a vista está em outro ponto.
pub fn ponto_da_camera(host: &dyn ClientHost, partial: f32) -> Option<[f64; 3]> {
    let (olho, p) = (*PONTO.lock().unwrap_or_else(|p| p.into_inner()))?;
    if host.camera_entity()?.id() != olho {
        return None;
    }
    Some(VIAGEM.lock().unwrap_or_else(|p| p.into_inner()).map_or(p, |v| v.lugar(partial)))
}

/// Para onde a câmera de `view_from` está virada neste quadro, sem contar o dedo do jogador: [yaw, pitch] em graus.
pub fn rumo(host: &dyn ClientHost, partial: f32) -> Option<[f32; 2]> {
    ponto_da_camera(host, partial)?;
    VIAGEM.lock().unwrap_or_else(|p| p.into_inner()).map(|v| v.rumo(partial))
}

/// O jogador girou o olhar (unidades do jogo: 1 = 0,15 grau). Com a vista em outro ponto, quem gira é
/// a câmera, e o jogador continua virado para onde estava. true = o giro já foi usado.
pub fn girar(host: &dyn ClientHost, x: f64, y: f64) -> bool {
    if ponto_da_camera(host, 0.0).is_none() {
        return false;
    }
    let mut o = OLHAR.lock().unwrap_or_else(|p| p.into_inner());
    let yaw = o.yaw + x as f32 * 0.15;
    o.yaw = if o.giro >= 180.0 { yaw % 360.0 } else { yaw.clamp(-o.giro, o.giro) };
    o.pitch = (o.pitch + y as f32 * 0.15).clamp(-o.inclina, o.inclina);
    true
}

/// O quanto a câmera de `view_from` está virada em relação ao alvo: [yaw, pitch] em graus.
pub fn olhar(host: &dyn ClientHost) -> Option<[f32; 2]> {
    ponto_da_camera(host, 0.0)?;
    let o = OLHAR.lock().unwrap_or_else(|p| p.into_inner());
    Some([o.yaw, o.pitch])
}

/// Quanto girar a câmera neste quadro: [yaw, pitch, roll] em graus. Respeita a opção de
/// acessibilidade "Efeitos de distorção".
pub fn tremor(host: &dyn ClientHost, partial: f32) -> Option<[f32; 3]> {
    let (forca, t) = {
        let v = TREMOR.lock().unwrap_or_else(|p| p.into_inner());
        (v.antes + (v.forca - v.antes) * partial, v.tempo as f32 + partial)
    };
    if forca <= 0.0 {
        return None;
    }
    let k = forca * host.gui_options().screen_effect_scale;
    // Três ondas que não combinam entre si: parece solavanco, não balanço.
    let onda = |a: f32, b: f32, fase: f32| ((t * a + fase).sin() + (t * b + fase * 1.7).sin()) * 0.5;
    Some([onda(1.9, 3.1, 0.0) * 1.3 * k, onda(2.3, 3.7, 2.1) * 1.3 * k, onda(1.5, 2.9, 4.2) * 1.8 * k])
}

pub fn limpar(host: &mut dyn ClientHost) {
    *MUDO.lock().unwrap_or_else(|p| p.into_inner()) = 0;
    mostrar_interface(host, true);
    *OLHAR.lock().unwrap_or_else(|p| p.into_inner()) = Olhar { yaw: 0.0, pitch: 0.0, giro: 0.0, inclina: 0.0 };
    *PONTO.lock().unwrap_or_else(|p| p.into_inner()) = None;
    *VIAGEM.lock().unwrap_or_else(|p| p.into_inner()) = None;
    {
        let mut t = TREMOR.lock().unwrap_or_else(|p| p.into_inner());
        *t = Tremor { alvo: 0.0, resta: 0, antes: 0.0, forca: 0.0, tempo: 0 };
    }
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
                let (nx, ny) = (d.columns as f32, (d.sprites.len() / d.columns) as f32);
                let (pw, ph) = (d.w / nx, d.h / ny);
                for (i, sprite) in d.sprites.iter().enumerate() {
                    let (cx, cy) = ((i % d.columns) as f32, (i / d.columns) as f32);
                    // As beiradas saem da mesma conta nos dois vizinhos: não sobra fresta.
                    let (x0, x1) = (dst[0] + dst[2] * cx / nx, dst[0] + dst[2] * (cx + 1.0) / nx);
                    let (y0, y1) = (dst[1] + dst[3] * cy / ny, dst[1] + dst[3] * (cy + 1.0) / ny);
                    let _ = draw.sprite(sprite, [0.0, quadro as f32 * d.h, pw, ph], [x0, y0, x1 - x0, y1 - y0], Some(tint));
                }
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
