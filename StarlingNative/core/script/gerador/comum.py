"""Peças usadas por todas as partes do gerador: tipos internos, contexto e escrita de literais Rust."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .. import api
from ..api import BOOL, ENT, FONTE, LIST, NUM, STR, VEC
from ..lexer import ScriptError
from ..parser import ClassDef

POISON = "?"  # tipo de uma variável cuja declaração deu erro
BUILTINS = ("vec", "print", "tostring", "chance", "ipairs", "math", "call", "config", "table",
            "require")


class Silent(ScriptError):
    """Erro em cascata de outro já relatado: não aparece para o usuário."""


KEY_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
LOOP_LIMIT = 100_000
RUST_TYPE = dict(api.RUST_TYPE)
RUST_TYPE[FONTE] = "&rt::Fonte"
# Parâmetros do on_draw do script de HUD (só servem como screen:x(), data.x e player.x).
RUST_TYPE[api.UI_SCREEN] = "&mut crate::sm_ui::Tela<'_>"
RUST_TYPE[api.UI_DATA] = "&crate::sm_ui::Estado"
RUST_TYPE[api.UI_PLAYER] = "&crate::sm_ui::Jogador"
RUST_TYPE[api.FORM_VALUES] = "&crate::sm_form::Valores"  # values do on_submit (só values.x)
UI_TYPES = (api.UI_SCREEN, api.UI_DATA, api.UI_PLAYER)

# Lua 5.4 Unbreakable: nome do tipo escrito no script -> tipo interno.
TYPE_NAMES = {"number": NUM, "string": STR, "boolean": BOOL, "entity": ENT, "vec": VEC, "list": LIST,
              "damage_source": FONTE,
              "screen": api.UI_SCREEN, "ui_data": api.UI_DATA, "ui_player": api.UI_PLAYER,
              "form_values": api.FORM_VALUES}
TYPE_WORDS = {v: k for k, v in TYPE_NAMES.items()}
# Tipos que um campo de classe guarda (entidade fica guardada pelo id, como em vars).
FIELD_TYPES = (NUM, STR, BOOL, ENT, VEC)


@dataclass
class ClassInfo:
    node: ClassDef
    fields: dict = field(default_factory=dict)  # nome -> (tipo, valor inicial Rust)
    methods: dict = field(default_factory=dict)  # nome -> Function


def rust_str(text: str) -> str:
    out = ['"']
    for ch in text:
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20 or ord(ch) == 0x7F:
            out.append(f"\\u{{{ord(ch):x}}}")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def rust_num(value: float, node=None) -> str:
    if value != value or value in (float("inf"), float("-inf")):
        raise ScriptError(node.line if node else 0, node.col if node else 0, "número fora do intervalo")
    text = repr(float(value))
    return f"{text}_f64"


@dataclass
class Var:
    type: str
    rust: str | None  # None: o self num evento sem host (só vale para .vars e cooldown/age)
    const: bool = False
    pending: str | None = None  # marcador de tipo para `local x = nil`


@dataclass
class Ctx:
    full: bool
    returns: str | None  # tipo esperado (evento) ou None (descobrir)
    is_event: bool
    scopes: list = field(default_factory=lambda: [{}])
    loops: int = 0
    ret_type: str | None = None
    declared_ret: bool = False  # Unbreakable: o tipo de retorno foi declarado (não é descoberto)
    pending: dict = field(default_factory=dict)  # marcador -> tipo resolvido
    temp: int = 0

    def lookup(self, name: str) -> Var | None:
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        return None

    def fresh(self, prefix: str) -> str:
        self.temp += 1
        return f"{prefix}{self.temp}"


@dataclass
class ScriptResult:
    module: str  # nome do módulo Rust (script_<mob>)
    source: str
    events: set
    keys: api.Keys
    uses_overlay: bool = False  # chama métodos de tela (precisa de src/sm_tela.rs)
    uses_effect_color: bool = False  # chama :effect_color() (precisa do hook de partícula de efeito)
    uses_photo: bool = False  # chama :take_photo() (precisa de src/sm_foto.rs)
    uses_photo_view: bool = False  # chama :show_photo_list() (foto na tela, no cliente)
    uses_toast: bool = False  # chama :toast() (precisa de src/sm_aviso.rs)
    uses_boss: bool = False  # chama :show_boss_bar() (precisa de src/sm_boss.rs)
    modules: set = field(default_factory=set)  # de api.METHOD_MODULES (viram src/sm_<nome>.rs)
    lib_files: set = field(default_factory=set)  # módulos de behavior/scripts/lib/ que o script usa
    uses_seat: bool = False  # chama :sit()/:is_seated() (precisa de src/sm_bloco.rs)
    uses_form: bool = False  # chama :show_form() (precisa de src/sm_form.rs)
    uses_projectile: bool = False  # chama :shoot() (precisa de src/sm_projetil.rs)
    uses_ui: bool = False  # chama :show_hud()/:set_hud_value()... (precisa de src/sm_ui.rs)
    uses_anim: bool = False  # chama :play_animation()/:stop_animation() (precisa de src/sm_anim.rs)
    uses_variant: bool = False  # chama :set_variant()/:variant() (precisa de src/sm_variante.rs)
    compiler: object = None  # o Compiler, para conferir o contrato (.target) do script
    kind: str = ""  # o que o script controla: id do mob, do item ou nome da função
