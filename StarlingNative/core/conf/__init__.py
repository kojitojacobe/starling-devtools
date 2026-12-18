"""Opções do mod: `behavior/conf/config.toml` -> menu Opções > Mods > (mod) e `config()` nos scripts.

    [spawn]                                  # um grupo do menu
    title = "Aparecimento"                   # nome do grupo (opcional)

    [spawn.natural]                          # uma opção: config("spawn.natural")
    type = "toggle"
    default = true
    label = "Aparecer sozinho"               # texto no menu (opcional)
    tooltip = "Desligado, só nasce pelo ovo" # dica ao passar o mouse (opcional)

    [spawn.espera]
    type = "range"
    min = 0.5
    max = 30
    step = 0.5                               # opcional; padrão 1
    default = 5

    [spawn.modo]
    type = "choice"
    options = ["facil", "normal", "dificil"] # o script recebe o nome: config("spawn.modo") == "facil"
    option_labels = ["Fácil", "Normal", "Difícil"]  # texto no menu (opcional, na mesma ordem)
    default = "normal"

    [visual.cor_olhos]
    type = "color"
    default = "#FF2020"
    show_when = "spawn.modo == dificil"      # só aparece no menu com essa opção escolhida

O Starling guarda os valores. Os scripts leem um cache, atualizado quando o mundo abre e a cada
mudança; por isso `config()` vale em qualquer evento, até nos que rodam sem o mundo.
Textos (label, tooltip, title, option_labels) vão para o en_us.json gerado; uma chave que o
próprio starmod já traduz em assets/lang/en_us.json não é trocada.
"""
from __future__ import annotations

import math
import re
import struct
from dataclasses import dataclass, field

from ..diagnostics import Diagnostic
from ..script.api import BOOL, NUM, STR
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

PATH = "behavior/conf/config.toml"
NAME_RE = re.compile(r"^[a-z0-9_]{1,30}$")
COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}$")
SHOW_WHEN_RE = re.compile(r"^\s*([a-z0-9_]+\.[a-z0-9_]+)\s*==\s*([a-z0-9_]+)\s*$")
KINDS = ("toggle", "range", "choice", "color")
# Tipo que config() devolve no Lua (cor vira texto "#RRGGBB").
LUA_TYPE = {"toggle": BOOL, "range": NUM, "choice": STR, "color": STR}
KEYS_BY_KIND = {
    "toggle": {"default"},
    "range": {"default", "min", "max", "step"},
    "choice": {"default", "options", "option_labels"},
    "color": {"default"},
}
COMMON_KEYS = {"type", "label", "tooltip", "show_when"}


@dataclass
class Setting:
    key: str  # "grupo.nome": a chave no Starling e o nome em config()
    group: str
    kind: str
    default: object  # bool, float, índice da opção (choice) ou 0xRRGGBB (color)
    label: str
    tooltip: str | None = None
    min: float = 0.0
    max: float = 0.0
    step: float = 1.0
    options: tuple = ()  # nomes das opções (choice)
    option_labels: tuple = ()
    show_when: tuple | None = None  # (chave do choice, índice da opção)

    @property
    def lua_type(self) -> str:
        return LUA_TYPE[self.kind]


@dataclass
class Config:
    settings: list = field(default_factory=list)  # [Setting], na ordem do arquivo
    groups: list = field(default_factory=list)  # [(nome, título)]

    def index(self, key: str) -> int | None:
        for i, s in enumerate(self.settings):
            if s.key == key:
                return i
        return None

    def get(self, key: str) -> Setting | None:
        i = self.index(key)
        return None if i is None else self.settings[i]


def _humanize(name: str) -> str:
    text = name.replace("_", " ").strip()
    return text[:1].upper() + text[1:]


def _number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def lang_keys(ns: str, s: Setting) -> dict[str, str]:
    """Chaves de tradução de uma opção: label, tooltip e uma por opção do choice."""
    base = f"{ns}.config.{s.key}"
    keys = {"label": base, "tooltip": f"{base}.tooltip"}
    for o in s.options:
        keys[f"option.{o}"] = f"{base}.option.{o}"
    return keys


def group_key(ns: str, group: str) -> str:
    return f"{ns}.config.{group}"


def compile_config(path: str, data: bytes, namespace: str, lang: dict, errors: list[Diagnostic]) -> Config | None:
    """Valida o config.toml; põe os textos em `lang` (sem trocar os já traduzidos)."""
    if path != PATH:
        errors.append(_diag(path, f"as opções do mod ficam num arquivo só: {PATH}"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    if not doc:
        errors.append(_diag(path, "arquivo vazio; declare pelo menos um grupo, ex.: [geral.ligado]"))
        return None
    conf = Config()
    for group, body in doc.items():
        where = f"{path} [{group}]"
        if not NAME_RE.fullmatch(group):
            errors.append(_diag(where, "nome de grupo: letras minúsculas, números e underscore (até 30)"))
            continue
        if not isinstance(body, dict):
            errors.append(_diag(where, f"{group} precisa ser um grupo: [{group}] com opções [{group}.<nome>]"))
            continue
        title = body.get("title", _humanize(group))
        if not isinstance(title, str) or not title.strip():
            errors.append(_diag(where, "title deve ser um texto"))
            title = _humanize(group)
        lang.setdefault(group_key(namespace, group), title)
        found = False
        for name, spec in body.items():
            if name == "title":
                continue
            if not isinstance(spec, dict):
                errors.append(_diag(where, f"'{name}' deve ser uma opção [{group}.{name}] com type e default "
                                           "(o único texto solto num grupo é title)"))
                continue
            found = True
            setting = _setting(f"{path} [{group}.{name}]", group, name, spec, conf, errors)
            if setting:
                conf.settings.append(setting)
                for slot, key in lang_keys(namespace, setting).items():
                    if slot == "label":
                        lang.setdefault(key, setting.label)
                    elif slot == "tooltip":
                        if setting.tooltip:
                            lang.setdefault(key, setting.tooltip)
                    else:
                        i = setting.options.index(slot.removeprefix("option."))
                        lang.setdefault(key, setting.option_labels[i])
        if not found:
            errors.append(_diag(where, f"o grupo não tem opções; declare [{group}.<nome>] com type e default"))
        conf.groups.append((group, title))
    return conf if conf.settings else None


def _setting(where: str, group: str, name: str, spec: dict, conf: Config, errors: list) -> Setting | None:
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(where, "nome da opção: letras minúsculas, números e underscore (até 30)"))
        return None
    kind = spec.get("type")
    if kind not in KINDS:
        errors.append(_diag(where, f"type obrigatório: {', '.join(KINDS)}"))
        return None
    _expect_keys(spec, COMMON_KEYS | KEYS_BY_KIND[kind], where, errors)
    label = spec.get("label", _humanize(name))
    if not isinstance(label, str) or not label.strip():
        errors.append(_diag(where, "label deve ser um texto"))
        label = _humanize(name)
    tooltip = spec.get("tooltip")
    if tooltip is not None and (not isinstance(tooltip, str) or not tooltip.strip()):
        errors.append(_diag(where, "tooltip deve ser um texto"))
        tooltip = None
    s = Setting(f"{group}.{name}", group, kind, None, label, tooltip)
    if "default" not in spec:
        errors.append(_diag(where, "default obrigatório (o valor antes de o jogador mexer)"))
        return None
    d = spec["default"]
    if kind == "toggle":
        if not isinstance(d, bool):
            errors.append(_diag(where, "default de um toggle é true ou false"))
            return None
        s.default = d
    elif kind == "range":
        lo, hi, step = spec.get("min"), spec.get("max"), spec.get("step", 1)
        if not (_number(lo) and _number(hi)) or lo >= hi:
            errors.append(_diag(where, "range precisa de min e max numéricos, com min < max"))
            return None
        if not _number(step) or step <= 0 or step > hi - lo:
            errors.append(_diag(where, f"step deve ser > 0 e no máximo max - min ({hi - lo:g})"))
            return None
        if not _number(d) or not lo <= d <= hi:
            errors.append(_diag(where, f"default deve ser um número entre min e max ({lo:g} a {hi:g})"))
            return None
        s.min, s.max, s.step, s.default = float(lo), float(hi), float(step), float(d)
    elif kind == "choice":
        options = spec.get("options")
        if not isinstance(options, list) or len(options) < 2 \
                or not all(isinstance(o, str) and NAME_RE.fullmatch(o) for o in options):
            errors.append(_diag(where, "options: lista com 2 ou mais nomes em minúsculas, ex.: [\"facil\", \"dificil\"] "
                                       "(o texto do menu vai em option_labels)"))
            return None
        if len(set(options)) != len(options):
            errors.append(_diag(where, "options tem nomes repetidos"))
            return None
        labels = spec.get("option_labels", [_humanize(o) for o in options])
        if not isinstance(labels, list) or len(labels) != len(options) \
                or not all(isinstance(t, str) and t.strip() for t in labels):
            errors.append(_diag(where, f"option_labels deve ter {len(options)} textos, na ordem de options"))
            labels = [_humanize(o) for o in options]
        if d not in options:
            errors.append(_diag(where, f"default deve ser uma das options: {', '.join(options)}"))
            return None
        s.options, s.option_labels, s.default = tuple(options), tuple(labels), options.index(d)
    else:
        if not isinstance(d, str) or not COLOR_RE.fullmatch(d):
            errors.append(_diag(where, "default de uma cor é \"#RRGGBB\", ex.: \"#FF2020\""))
            return None
        s.default = int(d[1:], 16)
    show = spec.get("show_when")
    if show is not None:
        m = SHOW_WHEN_RE.fullmatch(show) if isinstance(show, str) else None
        if not m:
            errors.append(_diag(where, "show_when deve ser \"grupo.opcao == nome\", ex.: \"spawn.modo == dificil\""))
            return None
        ctrl = conf.get(m.group(1))
        if ctrl is None:
            errors.append(_diag(where, f"show_when: '{m.group(1)}' precisa ser um choice declarado antes desta opção"))
            return None
        if ctrl.kind != "choice":
            errors.append(_diag(where, f"show_when: '{m.group(1)}' é um {ctrl.kind}; só um choice controla o menu"))
            return None
        if m.group(2) not in ctrl.options:
            errors.append(_diag(where, f"show_when: '{m.group(2)}' não é opção de {ctrl.key} "
                                       f"({', '.join(ctrl.options)})"))
            return None
        s.show_when = (ctrl.key, ctrl.options.index(m.group(2)))
    return s


# ------------------------------------------------------------------ Rust (src/sm_conf.rs)

def _rs(text: str) -> str:
    from ..script.gerador import rust_str
    return rust_str(text)


def _bits(s: Setting) -> int:
    if s.kind == "toggle":
        return int(bool(s.default))
    if s.kind == "range":
        return struct.unpack("<Q", struct.pack("<d", s.default))[0]
    return int(s.default)  # índice do choice ou 0xRRGGBB


def _spec(ns: str, s: Setting) -> str:
    keys = lang_keys(ns, s)
    head = f"{_rs(s.key)}, {_rs(keys['label'])}"
    if s.kind == "toggle":
        code = f"SettingSpec::toggle({head}, {'true' if s.default else 'false'})"
    elif s.kind == "range":
        code = f"SettingSpec::range({head}, {s.min!r}, {s.max!r}, {s.step!r}, {s.default!r})"
    elif s.kind == "choice":
        opts = ", ".join(_rs(keys[f"option.{o}"]) for o in s.options)
        code = f"SettingSpec::choice({head}, [{opts}], {s.default})"
    else:
        code = f"SettingSpec::color({head}, 0x{s.default:06X})"
    if s.tooltip:
        code += f".tooltip({_rs(keys['tooltip'])})"
    return code


def module_source(conf: Config, ns: str) -> str:
    n = len(conf.settings)
    kinds = {"toggle": 0, "range": 1, "choice": 2, "color": 3}
    register = [f"        {_spec(ns, s)}," for s in conf.settings]
    groups = [f"    let _ = r.categorize_setting({_rs(s.key)}, {_rs(group_key(ns, s.group))});" for s in conf.settings]
    shows = [f"    let _ = r.show_setting_when_choice({_rs(s.key)}, {_rs(s.show_when[0])}, {s.show_when[1]});"
             for s in conf.settings if s.show_when]
    options = ", ".join("&[" + ", ".join(_rs(o) for o in s.options) + "]" for s in conf.settings)
    return "\n".join([
        f"//! Gerado pelo StarlingNative a partir de {PATH}: as opções do mod (Opções > Mods).",
        "//! Os scripts leem um cache, atualizado quando o mundo abre e a cada mudança de opção.",
        "#![allow(dead_code)]",
        "",
        "use std::sync::OnceLock;",
        "use std::sync::atomic::{AtomicU64, Ordering};",
        "",
        "use mod_api::{Host, Registrar, SettingKey, SettingSpec, SettingValue};",
        "",
        f"const N: usize = {n};",
        f"const CHAVES: [&str; N] = [{', '.join(_rs(s.key) for s in conf.settings)}];",
        "/// 0 toggle, 1 range, 2 choice, 3 color.",
        f"const TIPOS: [u8; N] = [{', '.join(str(kinds[s.kind]) for s in conf.settings)}];",
        f"const OPCOES: [&[&str]; N] = [{options}];",
        "static KEYS: [OnceLock<SettingKey>; N] = [const { OnceLock::new() }; N];",
        "/// Valor atual de cada opção: toggle 0/1, range em bits de f64, índice do choice, cor 0xRRGGBB.",
        "static VALORES: [AtomicU64; N] = [",
        *[f"    AtomicU64::new(0x{_bits(s):X}), // {s.key}" for s in conf.settings],
        "];",
        "",
        "pub fn register(r: &mut dyn Registrar) {",
        "    let specs = [",
        *register,
        "    ];",
        "    for (i, spec) in specs.into_iter().enumerate() {",
        "        if let Ok(key) = r.register_setting(spec) {",
        "            let _ = KEYS[i].set(key);",
        "        }",
        "    }",
        *groups,
        *shows,
        "}",
        "",
        "fn guardar(i: usize, v: SettingValue) {",
        "    let bits = match v {",
        "        SettingValue::Toggle(b) => b as u64,",
        "        SettingValue::Range(x) if x.is_finite() => x.to_bits(),",
        "        SettingValue::Choice(c) if c < OPCOES[i].len() => c as u64,",
        "        SettingValue::Color(c) => (c & 0xFF_FFFF) as u64,",
        "        _ => return,",
        "    };",
        "    VALORES[i].store(bits, Ordering::Relaxed);",
        "}",
        "",
        "/// Lê todas as opções (o mundo abriu).",
        "pub fn atualizar(h: &dyn Host) {",
        "    for i in 0..N {",
        "        let Some(&k) = KEYS[i].get() else { continue };",
        "        let v = match TIPOS[i] {",
        "            0 => h.setting_bool(k).ok().map(SettingValue::Toggle),",
        "            1 => h.setting_f64(k).ok().map(SettingValue::Range),",
        "            2 => h.setting_choice(k).ok().map(|c| SettingValue::Choice(c as usize)),",
        "            _ => h.setting_color(k).ok().map(SettingValue::Color),",
        "        };",
        "        if let Some(v) = v {",
        "            guardar(i, v);",
        "        }",
        "    }",
        "}",
        "",
        "/// Uma opção mudou (menu, comando ou recarga das opções).",
        "pub fn mudou(chave: &str, v: SettingValue) {",
        "    if let Some(i) = CHAVES.iter().position(|c| *c == chave) {",
        "        guardar(i, v);",
        "    }",
        "}",
        "",
        "fn bits(i: usize) -> u64 {",
        "    VALORES[i].load(Ordering::Relaxed)",
        "}",
        "",
        "pub fn liga(i: usize) -> bool {",
        "    bits(i) != 0",
        "}",
        "",
        "pub fn numero(i: usize) -> f64 {",
        "    f64::from_bits(bits(i))",
        "}",
        "",
        "pub fn opcao(i: usize) -> String {",
        "    OPCOES[i].get(bits(i) as usize).copied().unwrap_or(\"\").to_string()",
        "}",
        "",
        "pub fn cor(i: usize) -> u32 {",
        "    bits(i) as u32",
        "}",
        "",
        "pub fn cor_texto(i: usize) -> String {",
        "    format!(\"#{:06X}\", cor(i))",
        "}",
    ]) + "\n"
