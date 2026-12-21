"""Interface: o HUD do starmod, no estilo do Bedrock (`behavior/interface/<id>.toml`).

    [interface]
    visible = true                 # aparece ao entrar no mundo (padrão)
    hide = ["food_level"]          # camadas do HUD do jogo escondidas enquanto ela aparece
    script = "scripts/interface/mana.lua"   # opcional: on_draw(screen, data, player), no cliente
    layer = 0                      # maior fica por cima

    [data]                         # valores que os scripts do servidor mandam (número ou texto)
    mana = 1.0

    [[controls]]
    type = "bar"                   # label | image | bar | item | panel
    anchor = "bottom_middle"       # as 9 âncoras do Bedrock
    offset = [0, -40]
    size = [80, 6]
    value = "data.mana"

O servidor guarda o estado de cada jogador (`:show_ui`, `:set_ui_value`...) e manda num pacote;
o jogo do jogador desenha no `render_gui_post` e esconde as camadas no `gui_layer_pre`.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..script.gerador import rust_str
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
KEY_RE = re.compile(r"^[a-z_][a-z0-9_]{0,63}$")
ITEM_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
COLOR_RE = re.compile(r"^#([0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
ANCHORS = {"top_left": (0.0, 0.0), "top_middle": (0.5, 0.0), "top_right": (1.0, 0.0),
           "left_middle": (0.0, 0.5), "center": (0.5, 0.5), "right_middle": (1.0, 0.5),
           "bottom_left": (0.0, 1.0), "bottom_middle": (0.5, 1.0), "bottom_right": (1.0, 1.0)}
# As camadas do HUD do jogo, na ordem em que o Starling desenha (doc do hook gui_layer_pre).
LAYERS = ("crosshair", "hotbar", "effects", "boss_overlay", "player_health", "armor_level", "food_level",
          "vehicle_health", "air_level", "contextual_info_bar", "selected_item_name", "sleep_overlay",
          "overlay_message", "title", "scoreboard_sidebar", "subtitle_overlay", "chat", "tab_list")
# O que o jogo do jogador sabe dele mesmo (tudo número). Nome -> descrição.
PLAYER_FIELDS = {
    "health": "vida", "max_health": "vida máxima", "absorption": "corações extras (absorção)",
    "food": "fome (0 a 20)", "saturation": "saturação", "xp_level": "nível de experiência",
    "xp_progress": "progresso até o próximo nível (0 a 1)", "air": "ar (0 a 300)", "max_air": "ar máximo (300)",
}
KINDS = ("label", "image", "bar", "item", "panel")
COMMON = {"type", "anchor", "offset", "size", "visible"}
KEYS = {"label": COMMON | {"text", "color", "shadow", "scale"},
        "image": COMMON | {"texture", "color"},
        "bar": COMMON | {"value", "max", "color", "background"},
        "item": COMMON | {"item"},
        "panel": COMMON | {"color", "controls"}}


@dataclass
class Control:
    kind: str
    anchor: tuple = (0.0, 0.0)
    offset: tuple = (0.0, 0.0)
    size: tuple | None = None
    visible: tuple | None = None  # binding ("data", chave) ou ("player", campo)
    props: dict = field(default_factory=dict)
    children: list = field(default_factory=list)


@dataclass
class Interface:
    name: str
    visible: bool = True
    hide: list = field(default_factory=list)
    script: str | None = None
    layer: int = 0
    data: dict = field(default_factory=dict)  # chave -> ("number" | "string", valor inicial)
    controls: list = field(default_factory=list)

    def keys(self, typ: str) -> list[str]:
        """As chaves de [data] de um tipo, na ordem do arquivo (o índice no Rust)."""
        return [k for k, (t, _) in self.data.items() if t == typ]


class _Ctx:
    def __init__(self, path, ui, namespace, files, errors):
        self.path, self.ui, self.namespace, self.files, self.errors = path, ui, namespace, files, errors

    def erro(self, where: str, msg: str):
        self.errors.append(_diag(f"{self.path} {where}".rstrip(), msg))

    def binding(self, text: str, where: str, want: str | None = None):
        """`data.chave` ou `player.campo` -> ("data", chave) / ("player", campo); None se errado."""
        if text.startswith("data."):
            key = text[5:]
            if key not in self.ui.data:
                have = ", ".join(self.ui.data) or "nenhuma"
                self.erro(where, f"'{key}' não foi declarado em [data] (chaves: {have})")
                return None
            typ = self.ui.data[key][0]
            if want == "number" and typ != "number":
                self.erro(where, f"'{key}' guarda texto; aqui precisa de número")
                return None
            return ("data", key)
        if text.startswith("player."):
            campo = text[7:]
            if campo not in PLAYER_FIELDS:
                self.erro(where, f"player.{campo} não existe; campos: {', '.join(PLAYER_FIELDS)}")
                return None
            return ("player", campo)
        self.erro(where, f"{text!r} não é um valor: use data.<chave> ou player.<campo>")
        return None

    def template(self, text: str, where: str) -> list:
        partes, pos = [], 0
        for m in re.finditer(r"\{([^{}]*)\}", text):
            if m.start() > pos:
                partes.append(text[pos:m.start()])
            b = self.binding(m.group(1).strip(), where)
            if b:
                partes.append(b)
            pos = m.end()
        if pos < len(text):
            partes.append(text[pos:])
        return partes


def _pair(v) -> bool:
    return isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v)


def _color(v, ctx: _Ctx, where: str, key: str) -> int | None:
    if not isinstance(v, str) or not COLOR_RE.fullmatch(v):
        ctx.erro(where, f"{key} deve ser uma cor \"#RRGGBB\" ou \"#AARRGGBB\" (com transparência)")
        return None
    h = v[1:]
    return int(h, 16) if len(h) == 8 else 0xFF000000 | int(h, 16)


def _control(c, ctx: _Ctx, where: str) -> Control | None:
    if not isinstance(c, dict):
        ctx.erro(where, "cada [[controls]] é uma tabela")
        return None
    kind = c.get("type")
    if kind not in KINDS:
        ctx.erro(where, f"type deve ser um de: {', '.join(KINDS)}")
        return None
    _expect_keys(c, KEYS[kind], f"{ctx.path} {where}", ctx.errors)
    ctl = Control(kind)
    anchor = c.get("anchor", "top_left")
    if anchor not in ANCHORS:
        ctx.erro(where, f"anchor {anchor!r} não existe; âncoras: {', '.join(ANCHORS)}")
    else:
        ctl.anchor = ANCHORS[anchor]
    for key in ("offset", "size"):
        if key in c:
            if not _pair(c[key]):
                ctx.erro(where, f"{key} deve ser [x, y], em pixels da tela")
            else:
                setattr(ctl, key, (float(c[key][0]), float(c[key][1])))
    if "visible" in c:
        v = c["visible"]
        ctl.visible = ctx.binding(v, where) if isinstance(v, str) else None
        if not isinstance(v, str):
            ctx.erro(where, "visible deve ser data.<chave> ou player.<campo> (aparece quando não é 0 nem vazio)")
    p = ctl.props
    if kind == "label":
        text = c.get("text")
        if not isinstance(text, str):
            ctx.erro(where, "label precisa de text = \"...\" (valores entre chaves: {data.x}, {player.health})")
        else:
            p["text"] = ctx.template(text, where)
        p["color"] = _color(c.get("color", "#FFFFFF"), ctx, where, "color") or 0xFFFFFFFF
        shadow = c.get("shadow", True)
        if not isinstance(shadow, bool):
            ctx.erro(where, "shadow deve ser true ou false")
        p["shadow"] = shadow is True
        scale = c.get("scale", 1)
        if isinstance(scale, bool) or not isinstance(scale, (int, float)) or not 0 < scale <= 8:
            ctx.erro(where, "scale deve ser um número de 0 a 8")
            scale = 1
        p["scale"] = float(scale)
    elif kind == "image":
        tex = c.get("texture")
        if not isinstance(tex, str) or not tex.startswith("assets/textures/gui/") or not tex.endswith(".png"):
            ctx.erro(where, "texture deve ser um PNG em assets/textures/gui/")
        elif tex not in ctx.files:
            ctx.erro(where, f"texture aponta para arquivo inexistente: {tex}")
        else:
            png = ctx.files[tex]
            if len(png) >= 24 and png[12:16] == b"IHDR":
                w, h = int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")
                p["png"] = (float(w), float(h))
                if ctl.size is None:
                    ctl.size = p["png"]
            p["sprite"] = f"{ctx.namespace}:{PurePosixPath(tex).relative_to('assets/textures').with_suffix('')}"
        p["color"] = _color(c.get("color", "#FFFFFF"), ctx, where, "color") or 0xFFFFFFFF
    elif kind == "bar":
        if ctl.size is None:
            ctx.erro(where, "bar precisa de size = [largura, altura]")
        value = c.get("value")
        if isinstance(value, str):
            p["value"] = ctx.binding(value, where, "number")
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            p["value"] = ("const", float(value))
        else:
            ctx.erro(where, "bar precisa de value = \"data.<chave>\" ou \"player.<campo>\" (de 0 até max)")
        mx = c.get("max", 1)
        if isinstance(mx, str):
            p["max"] = ctx.binding(mx, where, "number")
        elif isinstance(mx, (int, float)) and not isinstance(mx, bool) and mx > 0:
            p["max"] = ("const", float(mx))
        else:
            ctx.erro(where, "max deve ser um número maior que 0 ou data.<chave>/player.<campo>")
        p["color"] = _color(c.get("color", "#FFFFFF"), ctx, where, "color") or 0xFFFFFFFF
        p["background"] = _color(c.get("background", "#80000000"), ctx, where, "background") or 0x80000000
    elif kind == "item":
        item = c.get("item")
        if isinstance(item, str) and item.startswith("data."):
            b = ctx.binding(item, where)
            if b and ctx.ui.data[b[1]][0] != "string":
                ctx.erro(where, f"'{b[1]}' guarda número; item precisa de um texto com o id do item")
            else:
                p["item"] = b
        elif isinstance(item, str) and ITEM_RE.fullmatch(item):
            p["item"] = ("const", item)
        else:
            ctx.erro(where, "item precisa de item = \"minecraft:diamond\" ou \"data.<chave>\" (texto com o id)")
        if ctl.size is None:
            ctl.size = (16.0, 16.0)
    else:  # panel
        if ctl.size is None:
            ctx.erro(where, "panel precisa de size = [largura, altura]")
        if "color" in c:
            p["color"] = _color(c["color"], ctx, where, "color")
        filhos = c.get("controls", [])
        if not isinstance(filhos, list):
            ctx.erro(where, "[[controls.controls]] são os controles dentro do panel")
            filhos = []
        for i, f in enumerate(filhos):
            ch = _control(f, ctx, f"{where}.controls[{i}]")
            if ch:
                ctl.children.append(ch)
    return ctl


def compile_interface(path: str, data: bytes, namespace: str, files: dict[str, bytes],
                      errors: list[Diagnostic]) -> Interface | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo da interface deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"interface", "data", "controls"}, path, errors)
    ui = Interface(name)
    ctx = _Ctx(path, ui, namespace, files, errors)
    head = doc.get("interface", {})
    if not isinstance(head, dict):
        ctx.erro("", "[interface] deve ser uma tabela")
        head = {}
    _expect_keys(head, {"visible", "hide", "script", "layer"}, path + " [interface]", errors)
    if not isinstance(head.get("visible", True), bool):
        ctx.erro("[interface]", "visible deve ser true ou false")
    else:
        ui.visible = head.get("visible", True)
    hide = head.get("hide", [])
    if not isinstance(hide, list):
        ctx.erro("[interface]", "hide deve ser uma lista, ex.: [\"food_level\"]")
        hide = []
    for layer in hide:
        nome = layer.removeprefix("minecraft:") if isinstance(layer, str) else None
        if nome not in LAYERS:
            ctx.erro("[interface]", f"camada {layer!r} não existe; camadas: {', '.join(LAYERS)}")
        else:
            ui.hide.append(f"minecraft:{nome}")
    layer = head.get("layer", 0)
    if isinstance(layer, bool) or not isinstance(layer, int):
        ctx.erro("[interface]", "layer deve ser um número inteiro")
    else:
        ui.layer = layer
    script = head.get("script")
    if script is not None:
        if not isinstance(script, str) or not script.startswith("scripts/interface/") or not script.endswith(".lua"):
            ctx.erro("[interface]", "script deve ser \"scripts/interface/<nome>.lua\" (dentro de behavior/)")
        elif f"behavior/{script}" not in files:
            ctx.erro("[interface]", f"script aponta para arquivo inexistente: behavior/{script}")
        else:
            ui.script = f"behavior/{script}"
    dados = doc.get("data", {})
    if not isinstance(dados, dict):
        ctx.erro("", "[data] deve ser uma tabela de chave = valor inicial")
        dados = {}
    for key, value in dados.items():
        if not KEY_RE.fullmatch(key):
            ctx.erro("[data]", f"chave {key!r}: use letras minúsculas, números e underscore")
        elif isinstance(value, str):
            ui.data[key] = ("string", value)
        elif isinstance(value, (int, float)) and not isinstance(value, bool):
            ui.data[key] = ("number", float(value))
        else:
            ctx.erro("[data]", f"{key} deve começar com um número ou um texto (para sim/não, use 1 e 0)")
    controls = doc.get("controls", [])
    if not isinstance(controls, list):
        ctx.erro("", "[[controls]] é uma lista de tabelas")
        controls = []
    for i, c in enumerate(controls):
        ctl = _control(c, ctx, f"controls[{i}]")
        if ctl:
            ui.controls.append(ctl)
    if not ui.controls and not ui.script:
        ctx.erro("", "a interface não tem [[controls]] nem script: não desenha nada")
    return ui


# ---------------------------------------------------------------------- Rust


def _f(x: float) -> str:
    return f"{float(x)!r}_f32"


class _Gen:
    def __init__(self, ui: Interface):
        self.ui = ui
        self.nums = ui.keys("number")
        self.txts = ui.keys("string")
        self.n = 0

    def num(self, b) -> str:
        kind, val = b
        if kind == "const":
            return f"{float(val)!r}_f64"
        if kind == "data":
            return f"st.nums[{self.nums.index(val)}]"
        return f"j.{val}"

    def text(self, b) -> str:
        kind, val = b
        if kind == "data" and val in self.txts:
            return f"st.txts[{self.txts.index(val)}].clone()"
        return f"numero({self.num(b)})"

    def cond(self, b) -> str:
        if b[0] == "data" and b[1] in self.txts:
            return f"!st.txts[{self.txts.index(b[1])}].is_empty()"
        return f"{self.num(b)} != 0.0"

    def control(self, c: Control, pai: str, ind: str) -> list[str]:
        self.n += 1
        r = f"r{self.n}"
        out = [f"{ind}{{"]
        i2 = ind + "    "
        if c.visible:
            out.append(f"{i2}if {self.cond(c.visible)} {{")
            i2 += "    "
        p = c.props
        if c.kind == "label":
            parts = [f"String::from({rust_str(x)})" if isinstance(x, str) else self.text(x) for x in p.get("text", [])]
            out.append(f"{i2}let t: String = [{', '.join(parts)}].concat();")
            out.append(f"{i2}let (w, h) = (draw.text_width(&t) * {_f(p['scale'])}, 9.0 * {_f(p['scale'])});")
        else:
            w, h = c.size or (0.0, 0.0)
            out.append(f"{i2}let (w, h) = ({_f(w)}, {_f(h)});")
        ax, ay = c.anchor
        ox, oy = c.offset
        out.append(f"{i2}let {r} = [{pai}[0] + ({pai}[2] - w) * {_f(ax)} + {_f(ox)}, "
                   f"{pai}[1] + ({pai}[3] - h) * {_f(ay)} + {_f(oy)}, w, h];")
        if c.kind == "label":
            out.append(f"{i2}draw.text_scaled(&t, [{r}[0], {r}[1]], {_f(p['scale'])}, 0x{p['color']:08X}, "
                       f"{'true' if p['shadow'] else 'false'});")
        elif c.kind == "image" and "sprite" in p:
            pw, ph = p.get("png", c.size)
            out.append(f"{i2}let _ = draw.sprite({rust_str(p['sprite'])}, [0.0, 0.0, {_f(pw)}, {_f(ph)}], {r}, "
                       f"Some(0x{p['color']:08X}));")
        elif c.kind == "bar" and p.get("value") and p.get("max"):
            out.append(f"{i2}let v = ({self.num(p['value'])} / {self.num(p['max'])}).clamp(0.0, 1.0) as f32;")
            out.append(f"{i2}draw.fill({r}, 0x{p['background']:08X});")
            out.append(f"{i2}draw.fill([{r}[0], {r}[1], {r}[2] * v, {r}[3]], 0x{p['color']:08X});")
        elif c.kind == "item" and p.get("item"):
            b = p["item"]
            item = rust_str(b[1]) if b[0] == "const" else f"&st.txts[{self.txts.index(b[1])}]"
            out.append(f"{i2}desenhar_item(host, draw, {item}, {r});")
        elif c.kind == "panel":
            if p.get("color"):
                out.append(f"{i2}draw.fill({r}, 0x{p['color']:08X});")
            for ch in c.children:
                out += self.control(ch, r, i2)
        if c.visible:
            out.append(f"{ind}    }}")
        out.append(f"{ind}}}")
        return out


def _estado(ui: Interface) -> str:
    nums = ", ".join(f"{float(ui.data[k][1])!r}_f64" for k in ui.keys("number"))
    txts = ", ".join(f"String::from({rust_str(ui.data[k][1])})" for k in ui.keys("string"))
    return (f"Estado {{ visivel: {'true' if ui.visible else 'false'}, nums: vec![{nums}], "
            f"txts: vec![{txts}] }}")


def module_source(uis: list[Interface], namespace: str, scripts: dict[int, str] | None = None) -> str:
    """`src/sm_ui.rs`. `scripts`: índice da interface -> módulo Rust do on_draw (script de interface)."""
    scripts = scripts or {}
    padroes = "\n".join(f"        {i} => {_estado(ui)}," for i, ui in enumerate(uis))
    hides = [(i, layer) for i, ui in enumerate(uis) for layer in ui.hide]
    hide_rows = ", ".join(f"({i}, {rust_str(layer)})" for i, layer in hides)
    funcs, arms = [], []
    for i, ui in enumerate(uis):
        g = _Gen(ui)
        corpo = []
        for c in ui.controls:
            corpo += g.control(c, "tela", "    ")
        if i in scripts:
            corpo.append(f"    let mut t = Tela {{ host, draw: &mut *draw }};\n"
                         f"    crate::{scripts[i]}::desenhar(&mut t, st, j);")
        funcs.append(f"fn ui_{i}(host: &dyn ClientHost, draw: &mut dyn DrawContext, st: &Estado, j: &Jogador, "
                     f"tela: [f32; 4]) {{\n" + "\n".join(corpo) + "\n}\n")
        arms.append(f"            {i} => ui_{i}(host, draw, &estados[{i}], &j, tela),")
    ordem = sorted(range(len(uis)), key=lambda i: uis[i].layer)
    return (TEMPLATE.replace("@N@", str(len(uis))).replace("@PADROES@", padroes)
            .replace("@NH@", str(len(hides))).replace("@HIDES@", hide_rows)
            .replace("@ORDEM@", ", ".join(map(str, ordem))).replace("@ARMS@", "\n".join(arms))
            .replace("@FUNCS@", "\n".join(funcs)).replace("@PAYLOAD@", rust_str(f"{namespace}:sm_ui"))
            .replace("@RESETS@", "\n".join(f"    crate::{m}::reset();" for m in scripts.values())))


TEMPLATE = r'''//! Gerado pelo StarlingNative: as interfaces (HUD) de behavior/interface/.
//! O servidor guarda o estado de cada jogador e manda num pacote; o jogo do jogador desenha no
//! `render_gui_post` e esconde as camadas do HUD do jogo no `gui_layer_pre`.
#![allow(dead_code, unused_variables, unused_mut, unused_parens)]

use std::sync::{Mutex, RwLock};

use mod_api::{ClientHost, DrawContext, EntityRef, Host, PayloadId, PlayerRef, Registrar, ServerHost, ToClient, Wire};

#[derive(Wire)]
pub struct Ui {
    /// 0 mostra, 1 esconde, 2 número em `num`, 3 texto em `text`.
    pub op: u8,
    pub ui: u16,
    pub key: u16,
    pub num: f64,
    pub text: String,
}

#[derive(Clone)]
pub struct Estado {
    pub visivel: bool,
    pub nums: Vec<f64>,
    pub txts: Vec<String>,
}

/// O que o jogo do jogador sabe dele mesmo, lido uma vez por quadro.
#[derive(Clone, Copy, Default)]
pub struct Jogador {
    pub health: f64,
    pub max_health: f64,
    pub absorption: f64,
    pub food: f64,
    pub saturation: f64,
    pub xp_level: f64,
    pub xp_progress: f64,
    pub air: f64,
    pub max_air: f64,
}

const N: usize = @N@;

fn padrao(i: usize) -> Estado {
    match i {
@PADROES@
        _ => Estado { visivel: false, nums: Vec::new(), txts: Vec::new() },
    }
}

/// (interface, camada do HUD do jogo que ela esconde enquanto aparece)
const HIDES: [(usize, &str); @NH@] = [@HIDES@];
/// As interfaces na ordem de desenho (pelo `layer`).
const ORDEM: [usize; N] = [@ORDEM@];

static TOKEN: RwLock<Option<ToClient<Ui>>> = RwLock::new(None);

pub fn register(registrar: &mut dyn Registrar) {
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_client_typed::<Ui>(PayloadId(@PAYLOAD@.into()), |value, _| {
        chegou(value);
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

// ------------------------------------------------------------------ servidor

/// Estado de cada jogador no servidor: (uuid, uma entrada por interface).
static SERVIDOR: Mutex<Vec<(u128, Vec<Estado>)>> = Mutex::new(Vec::new()); // devtools: reset() no server_stopped

pub fn reset() {
    SERVIDOR.lock().unwrap_or_else(|p| p.into_inner()).clear();
}

fn jogador(h: &dyn Host, e: Option<EntityRef>) -> Option<PlayerRef> {
    e.and_then(|e| h.living(e)).and_then(|l| l.player(h))
}

fn enviar(h: &mut dyn ServerHost, p: PlayerRef, ui: Ui) {
    let guard = TOKEN.read().unwrap_or_else(|p| p.into_inner());
    let Some(token) = guard.as_ref() else { return };
    let _ = token.send(h, p, &ui);
}

/// Muda o estado guardado do jogador (sem travar nada além do próprio estado).
fn mudar(p: PlayerRef, ui: usize, f: impl FnOnce(&mut Estado)) {
    if ui >= N {
        return;
    }
    let mut v = SERVIDOR.lock().unwrap_or_else(|p| p.into_inner());
    let uuid = p.uuid();
    let i = match v.iter().position(|x| x.0 == uuid) {
        Some(i) => i,
        None => {
            v.push((uuid, (0..N).map(padrao).collect()));
            v.len() - 1
        }
    };
    f(&mut v[i].1[ui]);
}

pub fn show(h: &mut dyn ServerHost, e: Option<EntityRef>, ui: usize) {
    let Some(p) = jogador(&*h, e) else { return };
    mudar(p, ui, |s| s.visivel = true);
    enviar(h, p, Ui { op: 0, ui: ui as u16, key: 0, num: 0.0, text: String::new() });
}

pub fn hide(h: &mut dyn ServerHost, e: Option<EntityRef>, ui: usize) {
    let Some(p) = jogador(&*h, e) else { return };
    mudar(p, ui, |s| s.visivel = false);
    enviar(h, p, Ui { op: 1, ui: ui as u16, key: 0, num: 0.0, text: String::new() });
}

pub fn set_num(h: &mut dyn ServerHost, e: Option<EntityRef>, ui: usize, key: usize, valor: f64) {
    let Some(p) = jogador(&*h, e) else { return };
    let valor = if valor.is_finite() { valor } else { 0.0 };
    mudar(p, ui, |s| {
        if let Some(x) = s.nums.get_mut(key) {
            *x = valor;
        }
    });
    enviar(h, p, Ui { op: 2, ui: ui as u16, key: key as u16, num: valor, text: String::new() });
}

pub fn set_txt(h: &mut dyn ServerHost, e: Option<EntityRef>, ui: usize, key: usize, valor: &str) {
    let Some(p) = jogador(&*h, e) else { return };
    let valor: String = valor.chars().take(256).collect();
    mudar(p, ui, |s| {
        if let Some(x) = s.txts.get_mut(key) {
            x.clone_from(&valor);
        }
    });
    enviar(h, p, Ui { op: 3, ui: ui as u16, key: key as u16, num: 0.0, text: valor });
}

/// O jogador entrou: o jogo dele começa do padrão; reenvia o que os scripts já mudaram.
pub fn join(h: &mut dyn ServerHost, p: PlayerRef) {
    let estado = {
        let v = SERVIDOR.lock().unwrap_or_else(|p| p.into_inner());
        v.iter().find(|x| x.0 == p.uuid()).map(|x| x.1.clone())
    };
    let Some(estado) = estado else { return };
    for (i, s) in estado.iter().enumerate() {
        let ui = i as u16;
        enviar(h, p, Ui { op: if s.visivel { 0 } else { 1 }, ui, key: 0, num: 0.0, text: String::new() });
        for (k, n) in s.nums.iter().enumerate() {
            enviar(h, p, Ui { op: 2, ui, key: k as u16, num: *n, text: String::new() });
        }
        for (k, t) in s.txts.iter().enumerate() {
            enviar(h, p, Ui { op: 3, ui, key: k as u16, num: 0.0, text: t.clone() });
        }
    }
}

// ------------------------------------------------------------------ cliente

static CLIENTE: Mutex<Vec<Estado>> = Mutex::new(Vec::new()); // devtools: processo (limpo no logout)

fn com_cliente<R>(f: impl FnOnce(&mut Vec<Estado>) -> R) -> R {
    let mut v = CLIENTE.lock().unwrap_or_else(|p| p.into_inner());
    if v.len() != N {
        *v = (0..N).map(padrao).collect();
    }
    f(&mut v)
}

fn chegou(u: Ui) {
    com_cliente(|v| {
        let Some(s) = v.get_mut(usize::from(u.ui)) else { return };
        match u.op {
            0 => s.visivel = true,
            1 => s.visivel = false,
            2 => {
                if let Some(x) = s.nums.get_mut(usize::from(u.key)) {
                    *x = u.num;
                }
            }
            _ => {
                if let Some(x) = s.txts.get_mut(usize::from(u.key)) {
                    *x = u.text;
                }
            }
        }
    });
}

pub fn limpar() {
    CLIENTE.lock().unwrap_or_else(|p| p.into_inner()).clear();
@RESETS@
}

/// Uma interface visível pede para esconder esta camada do HUD do jogo?
pub fn esconde(layer: &str) -> bool {
    if HIDES.is_empty() {
        return false;
    }
    com_cliente(|v| HIDES.iter().any(|(i, l)| *l == layer && v.get(*i).is_some_and(|s| s.visivel)))
}

fn ler_jogador(host: &dyn ClientHost) -> Jogador {
    let h: &dyn Host = host;
    let Some(p) = host.local_player() else { return Jogador::default() };
    let e = p.entity();
    let vivo = h.living(e);
    let comida = p.food(h);
    let xp = p.experience(h);
    Jogador {
        health: vivo.and_then(|l| l.health(h)).unwrap_or(0.0) as f64,
        max_health: vivo.and_then(|l| l.max_health(h)).unwrap_or(20.0) as f64,
        absorption: vivo.and_then(|l| l.absorption(h)).unwrap_or(0.0) as f64,
        food: comida.map(|f| f.level as f64).unwrap_or(0.0),
        saturation: comida.map(|f| f.saturation as f64).unwrap_or(0.0),
        xp_level: xp.map(|x| x.level as f64).unwrap_or(0.0),
        xp_progress: xp.map(|x| x.progress as f64).unwrap_or(0.0),
        air: e.air_supply(h).unwrap_or(300) as f64,
        max_air: 300.0,
    }
}

/// Número como texto: sem casas quando é inteiro, senão uma casa (17.5).
pub fn numero(n: f64) -> String {
    if (n - n.round()).abs() < 1e-9 {
        format!("{}", n.round() as i64)
    } else {
        format!("{:.1}", n)
    }
}

fn desenhar_item(host: &dyn ClientHost, draw: &mut dyn DrawContext, id: &str, r: [f32; 4]) {
    let h: &dyn Host = host;
    let Some(key) = mod_api::Identifier::parse(id).ok().and_then(|id| h.item_key(&id)) else { return };
    let _ = draw.item(key, [r[0], r[1]], r[2].min(r[3]));
}

/// A tela que o on_draw dos scripts de interface recebe (`screen`).
pub struct Tela<'a> {
    pub host: &'a dyn ClientHost,
    pub draw: &'a mut dyn DrawContext,
}

/// Cor sem transparência ("#RRGGBB") vira opaca.
fn cor(c: u32) -> u32 {
    if c >> 24 == 0 { c | 0xFF00_0000 } else { c }
}

impl Tela<'_> {
    pub fn text(&mut self, t: &str, x: f64, y: f64, c: u32) {
        self.draw.text(t, [x as f32, y as f32], cor(c), true);
    }

    pub fn rect(&mut self, x: f64, y: f64, w: f64, h: f64, c: u32) {
        self.draw.fill([x as f32, y as f32, w as f32, h as f32], cor(c));
    }

    pub fn bar(&mut self, x: f64, y: f64, w: f64, h: f64, v: f64, c: u32, fundo: u32) {
        let v = if v.is_finite() { v.clamp(0.0, 1.0) } else { 0.0 };
        self.draw.fill([x as f32, y as f32, w as f32, h as f32], cor(fundo));
        self.draw.fill([x as f32, y as f32, (w * v) as f32, h as f32], cor(c));
    }

    pub fn item(&mut self, id: &str, x: f64, y: f64, s: f64) {
        desenhar_item(self.host, &mut *self.draw, id, [x as f32, y as f32, s as f32, s as f32]);
    }

    pub fn image(&mut self, tex: (&str, f32, f32), x: f64, y: f64, w: f64, h: f64) {
        let _ = self.draw.sprite(tex.0, [0.0, 0.0, tex.1, tex.2], [x as f32, y as f32, w as f32, h as f32], None);
    }

    pub fn width(&self) -> f64 {
        self.draw.size()[0] as f64
    }

    pub fn height(&self) -> f64 {
        self.draw.size()[1] as f64
    }

    pub fn text_width(&self, t: &str) -> f64 {
        self.draw.text_width(t) as f64
    }
}

pub fn desenhar(host: &dyn ClientHost, draw: &mut dyn DrawContext) {
    let estados = com_cliente(|v| v.clone());
    if !estados.iter().any(|s| s.visivel) {
        return;
    }
    let j = ler_jogador(host);
    let [tw, th] = draw.size();
    let tela = [0.0, 0.0, tw, th];
    for i in ORDEM {
        if estados[i].visivel {
            match i {
@ARMS@
                _ => {}
            }
        }
    }
}

@FUNCS@
'''


def toast_module(namespace: str) -> str:
    """`src/sm_aviso.rs`: `player:toast(...)` manda o aviso; o jogo do jogador mostra no canto da tela."""
    return TOAST_TEMPLATE.replace("@PAYLOAD@", rust_str(f"{namespace}:sm_toast"))


TOAST_TEMPLATE = r'''//! Gerado pelo StarlingNative: avisos no canto da tela (`player:toast(...)`).
#![allow(dead_code)]

use std::sync::{Mutex, RwLock};

use mod_api::{ClientHost, EntityRef, Host, ItemStack, ModToast, PayloadId, Registrar, ServerHost, Text, ToClient,
              ToastIcon, Wire};

#[derive(Wire)]
pub struct Aviso {
    pub title: String,
    pub text: String,
    pub item: String,
}

static TOKEN: RwLock<Option<ToClient<Aviso>>> = RwLock::new(None);
/// Avisos que chegaram e esperam o próximo tick do cliente.
static FILA: Mutex<Vec<Aviso>> = Mutex::new(Vec::new()); // devtools: processo (limpo no logout)

pub fn register(registrar: &mut dyn Registrar) {
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_client_typed::<Aviso>(PayloadId(@PAYLOAD@.into()), |value, _| {
        let mut f = FILA.lock().unwrap_or_else(|p| p.into_inner());
        if f.len() < 16 {
            f.push(value);
        }
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

pub fn toast(h: &mut dyn ServerHost, e: Option<EntityRef>, titulo: &str, texto: &str, item: &str) {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return };
    let corta = |s: &str| -> String { s.chars().take(128).collect() };
    let aviso = Aviso { title: corta(titulo), text: corta(texto), item: corta(item) };
    let guard = TOKEN.read().unwrap_or_else(|p| p.into_inner());
    let Some(token) = guard.as_ref() else { return };
    let _ = token.send(h, p, &aviso);
}

pub fn tick(host: &dyn ClientHost) {
    let fila: Vec<Aviso> = std::mem::take(&mut *FILA.lock().unwrap_or_else(|p| p.into_inner()));
    let h: &dyn Host = host;
    for a in fila {
        let mut m = ModToast::new(Text::literal(a.title));
        if !a.text.is_empty() {
            m.description = Some(Text::literal(a.text));
        }
        if let Some(key) = mod_api::Identifier::parse(&a.item).ok().and_then(|id| h.item_key(&id)) {
            m.icon = Some(ToastIcon::Item(ItemStack::of(key)));
        }
        let _ = host.add_toast(m);
    }
}

pub fn limpar() {
    FILA.lock().unwrap_or_else(|p| p.into_inner()).clear();
}
'''
