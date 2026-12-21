"""Peças usadas por todas as partes do gerador: tipos internos, contexto e escrita de literais Rust."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .. import api
from ..api import BOOL, ENT, FONTE, LIST, NUM, STR, VEC
from ..lexer import ScriptError
from ..parser import ClassDef

POISON = "?"  # tipo de uma variável cuja declaração deu erro
BUILTINS = ("vec", "print", "tostring", "chance", "ipairs", "math", "call", "config")


class Silent(ScriptError):
    """Erro em cascata de outro já relatado: não aparece para o usuário."""


KEY_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
LOOP_LIMIT = 100_000
RUST_TYPE = dict(api.RUST_TYPE)
RUST_TYPE[FONTE] = "&rt::Fonte"

# Lua 5.4 Unbreakable: nome do tipo escrito no script -> tipo interno.
TYPE_NAMES = {"number": NUM, "string": STR, "boolean": BOOL, "entity": ENT, "vec": VEC, "list": LIST,
              "damage_source": FONTE}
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
    uses_screen: bool = False  # chama métodos de tela (precisa de src/sm_tela.rs)
    uses_effect_color: bool = False  # chama :effect_color() (precisa do hook de partícula de efeito)
    uses_photo: bool = False  # chama :take_photo() (precisa de src/sm_foto.rs)
    uses_photo_view: bool = False  # chama :show_photo_list() (foto na tela, no cliente)
    uses_anim: bool = False  # chama :play_animation()/:stop_animation() (precisa de src/sm_anim.rs)
    kind: str = ""  # o que o script controla: id do mob, do item ou nome da função
