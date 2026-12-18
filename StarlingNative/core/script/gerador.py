"""StarlingNative Script -> Rust.

Recebe a árvore do parser, confere os tipos (cada variável tem um tipo fixo, decidido no
primeiro valor) e escreve um módulo Rust por mob (`src/script_<mob>.rs`), que chama as funções
de `runtime.rs`. Nada roda Lua dentro do jogo: o script é traduzido na compilação.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field

from . import api
from .api import (BOOL, ENT, FONTE, ID, LIST, NAMESPACE, NIL, NUM, SELF, STR, UNIT, VEC, EVENTS,
                  METHODS, PT, PARTICLE, EFFECT, LITERAL, STATE_METHODS, VEC_METHODS, STR_METHODS, MATH_1, MATH_CONST)
from .lexer import ScriptError
from .parser import (Assign, BinOp, Bool, Break, Call, CallStat, Chunk, ClassDef, Do, Field, Function, If, Index,
                     IpairsFor, Local, Method, Name, Nil, Num, NumFor, Repeat, Return, Str, UnOp, While, parse)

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


class Compiler:
    def __init__(self, path: str, mod_id: str, mob_id: str, chunk: Chunk, kind: str | None = None,
                 events: dict | None = None, script_type: str = "mob", funcs: dict | None = None,
                 screens: list | None = None, anims: list | None = None, config=None,
                 shaders: list | None = None, starcfg=None):
        self.config = config  # core.conf.Config (behavior/conf/config.toml) ou None
        self.shaders = shaders or []  # filtros de tela de assets/shaders/
        self.starcfg = starcfg  # core.starconfig.StarConfig ou None
        self.anims = anims or []  # nomes dos gatilhos de animação ([triggers] dos controls)
        self.uses_anim = False
        self.events = events if events is not None else EVENTS
        self.script_type = script_type  # "mob", "item", "block", "func" ou "effect"
        self.funcs = funcs or {}  # nome -> tipos dos argumentos do run (para call)
        self.screens = screens or []  # nomes das telas, na ordem do índice
        self.uses_screen = False
        self.uses_effect_color = False
        self.uses_photo = False
        self.uses_photo_view = False
        self.path = path
        self.mod_id = mod_id
        self.mob_id = mob_id
        self.kind = kind or f"{mod_id}:{mob_id}"
        self.chunk = chunk
        self.errors: list[ScriptError] = []
        self.keys = api.Keys()
        self.vars: dict[str, tuple[str, str]] = {}  # nome -> (tipo, valor inicial Rust)
        self.consts: dict[str, tuple[str, str]] = {}  # nome -> (tipo, literal Rust)
        self.functions: dict[str, Function] = {}
        self.helpers: dict[tuple, tuple[str, str]] = {}  # chave -> (nome Rust, tipo de retorno)
        self.in_progress: set = set()
        self.helper_sources: list[str] = []
        self.event_sources: list[str] = []
        self.cooldowns: dict[str, int] = {}
        self.unbreakable = bool(starcfg is not None and getattr(starcfg, "unbreakable", False))
        self.classes: dict[str, ClassInfo] = {}

    # ------------------------------------------------------------ utilidades
    def err(self, node, message: str) -> ScriptError:
        return ScriptError(node.line, node.col, message)

    def rt(self, typ: str) -> str:
        """Tipo Rust de um tipo do script (classes viram `rt::Obj<K_Nome>`)."""
        if typ in self.classes:
            return f"rt::Obj<K_{typ}>"
        return RUST_TYPE[typ]

    def rdefault(self, typ: str) -> str:
        if typ in self.classes:
            return f"rt::obj_new(K_{typ}::default())"
        return api.RUST_DEFAULT[typ]

    def type_of(self, tref, what: str, allow=None) -> str:
        """Tipo interno de um `: tipo` escrito no script (Unbreakable)."""
        if tref.name in TYPE_NAMES:
            typ = TYPE_NAMES[tref.name]
        elif tref.name in self.classes:
            typ = tref.name
        else:
            nomes = ", ".join(list(TYPE_NAMES) + sorted(self.classes))
            raise self.err(tref, f"tipo desconhecido '{tref.name}' em {what} (tipos: {nomes})")
        if allow is not None and typ not in allow:
            raise self.err(tref, f"{what} não pode ser do tipo {tref.name}")
        return typ

    @staticmethod
    def word(typ: str) -> str:
        """Nome do tipo como se escreve no Unbreakable (para mensagens)."""
        if typ == ID or typ == SELF:
            return "entity"
        return TYPE_WORDS.get(typ, typ)

    @staticmethod
    def fits(declared: str, actual: str) -> bool:
        """O valor `actual` cabe numa variável/parâmetro declarado `declared`?"""
        if declared == actual:
            return True
        return declared == ENT and actual in (SELF, ID, NIL)

    def truthy(self, code: str, typ: str) -> str:
        if typ == BOOL:
            return code
        if typ in (ENT, ID):
            return f"({code}).is_some()"
        if typ == NIL:
            return "false"
        return f"{{ let _ = {code}; true }}"

    def value(self, node, ctx: Ctx) -> tuple[str, str]:
        """Expressão como valor (self vira a entidade)."""
        code, typ = self.expr(node, ctx)
        if typ == SELF:
            if code is None:
                raise self.err(node, "neste evento (sem acesso ao mundo) o mob só serve para mob.vars, "
                                     "mob:cooldown() e mob:age(); guarde o que precisar em mob.vars e use no on_tick")
            return code, ENT
        if typ == NAMESPACE:
            raise self.err(node, "'math' e 'string' sozinhos não são valores; use math.floor(x), string.upper(t), ...")
        if typ == UNIT:
            raise self.err(node, "esta chamada não devolve valor")
        return code, typ

    def to_text(self, code: str, typ: str, node) -> str:
        if typ == STR:
            return code
        if typ == NUM:
            return f"rt::fmt_num({code})"
        if typ == BOOL:
            return f"({code}).to_string()"
        if typ == VEC:
            return f"rt::fmt_vec({code})"
        if typ == ENT:
            return f'(if ({code}).is_some() {{ String::from("entidade") }} else {{ String::from("nil") }})'
        if typ == ID:
            return f'(match {code} {{ Some(i) => format!("entidade #{{i}}"), None => String::from("nil") }})'
        if typ == NIL:
            return 'String::from("nil")'
        if typ == LIST:
            return f'format!("lista({{}})", ({code}).len())'
        if typ in self.classes:
            return f'{{ let _ = {code}; String::from({rust_str(typ)}) }}'
        raise self.err(node, f"não dá para converter {typ} em texto")

    # ------------------------------------------------------------ topo do arquivo
    def literal(self, node, allow_nil: bool, allow_vec: bool) -> tuple[str, str]:
        if isinstance(node, Num):
            return NUM, rust_num(node.value, node)
        if isinstance(node, UnOp) and node.op == "-" and isinstance(node.operand, Num):
            return NUM, rust_num(-node.operand.value, node)
        if isinstance(node, Bool):
            return BOOL, "true" if node.value else "false"
        if isinstance(node, Str):
            return STR, rust_str(node.value)
        if isinstance(node, Nil) and allow_nil:
            return ENT, "None"
        if allow_vec and isinstance(node, Call) and isinstance(node.func, Name) and node.func.name == "vec" and len(node.args) == 3:
            parts = [self.literal(a, False, False) for a in node.args]
            if all(t == NUM for t, _ in parts):
                return VEC, "[" + ", ".join(c for _, c in parts) + "]"
        raise self.err(node, "valor inicial precisa ser um literal: número, texto, true/false"
                             + (", nil (entidade) ou vec(x, y, z)" if allow_nil else ""))

    def typed_literal(self, expr, tref, what: str, allow_nil: bool, allow_vec: bool, allow_class: bool):
        """Valor inicial literal; no Unbreakable confere com o tipo declarado."""
        if not self.unbreakable:
            return self.literal(expr, allow_nil, allow_vec)
        if tref is None:
            raise self.err(expr, f"{what} precisa de tipo no Lua 5.4 Unbreakable (ex.: nome: number = 0)")
        typ = self.type_of(tref, what)
        if typ in self.classes:
            if not allow_class:
                raise self.err(tref, f"{what} não pode guardar uma classe")
            if not (isinstance(expr, Call) and isinstance(expr.func, Field) and isinstance(expr.func.obj, Name)
                    and expr.func.obj.name == typ and expr.func.name == "new" and not expr.args):
                raise self.err(expr, f"o valor inicial de {what} precisa ser {typ}.new()")
            init = self.classes[typ].methods.get("init")
            if init is not None and len(init.params) > 1:
                raise self.err(expr, f"{typ}.new() precisa de argumentos (init), então não serve de valor inicial; "
                                     "crie o objeto num evento")
            return typ, f"rt::obj_new(K_{typ}::default())"
        if typ == ENT and isinstance(expr, Nil) and allow_nil:
            return ENT, "None"
        got, code = self.literal(expr, allow_nil and typ == ENT, allow_vec)
        if got != typ:
            raise self.err(expr, f"{what} foi declarado {tref.name}, mas o valor é {self.word(got)}")
        return typ, code

    def compile_classes(self) -> None:
        for c in self.chunk.classes:
            if c.name in self.classes or c.name in TYPE_NAMES or c.name in BUILTINS or c.name in ("math", "string"):
                self.errors.append(self.err(c, f"nome de classe inválido ou repetido: '{c.name}'"))
                continue
            self.classes[c.name] = ClassInfo(c)
        for name, info in self.classes.items():
            c = info.node
            for fname, tref, expr, tok in c.fields:
                if fname in info.fields:
                    self.errors.append(ScriptError(tok.line, tok.col, f"campo '{fname}' repetido em {name}"))
                    continue
                try:
                    typ = self.type_of(tref, f"o campo {name}.{fname}", FIELD_TYPES)
                    typ, init = self.typed_literal(expr, tref, f"o campo {name}.{fname}", True, True, False)
                except ScriptError as e:
                    self.errors.append(e)
                    continue
                if typ == STR:
                    init = f"String::from({init})"
                info.fields[fname] = (typ, init)
            for m in c.methods:
                if m.name in info.methods or m.name == "new":
                    self.errors.append(self.err(m, f"método '{m.name}' repetido ou reservado em {name}"))
                    continue
                if not m.params or m.params[0] != "self":
                    self.errors.append(self.err(m, f"o 1º parâmetro de um método é self: function {m.name}(self, ...)"))
                    continue
                if m.param_types and m.param_types[0] is not None:
                    self.errors.append(self.err(m.param_types[0], "self não leva tipo (já é a própria classe)"))
                    continue
                if m.name == "init" and m.ret_type is not None:
                    self.errors.append(self.err(m.ret_type, "init não devolve valor"))
                    continue
                info.methods[m.name] = m

    def compile(self) -> ScriptResult | None:
        chunk = self.chunk
        self.compile_classes()
        if chunk.vars is not None:
            for name, expr, tok, tref in chunk.vars.items:
                if name in self.vars:
                    self.errors.append(ScriptError(tok.line, tok.col, f"vars.{name} declarado duas vezes"))
                    continue
                try:
                    if self.unbreakable and tref is None:
                        raise ScriptError(tok.line, tok.col, f"vars.{name} precisa de tipo no Lua 5.4 Unbreakable "
                                                             f"(ex.: {name}: number = 0)")
                    typ, init = self.typed_literal(expr, tref, f"vars.{name}", True, True, True)
                except ScriptError as e:
                    self.errors.append(e)
                    self.vars[name] = (POISON, "")
                    continue
                if typ == STR:
                    init = f"String::from({init})"
                self.vars[name] = (typ, init)
        for c in chunk.constants:
            if c.name in self.consts:
                self.errors.append(self.err(c, f"constante '{c.name}' declarada duas vezes"))
                continue
            try:
                self.consts[c.name] = self.typed_literal(c.value, c.vtype, f"a constante '{c.name}'",
                                                         False, False, False)
            except ScriptError as e:
                self.errors.append(e)
        for f in chunk.functions:
            if f.name in self.functions:
                self.errors.append(self.err(f, f"função '{f.name}' declarada duas vezes"))
            elif f.name in BUILTINS:
                self.errors.append(self.err(f, f"'{f.name}' é uma função do StarlingNative; escolha outro nome"))
            else:
                self.functions[f.name] = f
            if (f.name.startswith("on_") or f.name == "run") and f.name not in self.events:
                self.errors.append(self.err(f, f"evento desconhecido '{f.name}'; eventos deste script: "
                                               f"{', '.join(self.events)}"))
        if self.script_type == "func" and "run" not in self.functions:
            self.errors.append(ScriptError(1, 1, "o script de uma função precisa de 'function run(jogador)'"))
        events = set()
        for name, f in self.functions.items():
            if name not in self.events:
                continue
            ev = self.events[name]
            if f.is_local:
                self.errors.append(self.err(f, f"o evento {name} não pode ser 'local function'"))
                continue
            if len(f.params) > len(ev.params):
                self.errors.append(self.err(f, f"{name} recebe no máximo {len(ev.params)} parâmetro(s)"))
                continue
            before = len(self.errors)
            try:
                source = self.compile_event(name, f, ev)
            except ScriptError as e:
                self.errors.append(e)
                continue
            if len(self.errors) == before:
                self.event_sources.append(source)
                events.add(name)
        if self.unbreakable:
            self.check_uncalled()
        if self.errors:
            return None
        module = {"mob": f"script_{self.mob_id}", "item": f"item_{self.mob_id}", "block": f"block_{self.mob_id}",
                  "func": f"func_{self.mob_id}", "effect": f"effect_{self.mob_id}"}[self.script_type]
        return ScriptResult(module, self.module_source(events), events, self.keys, uses_screen=self.uses_screen,
                            uses_effect_color=self.uses_effect_color, uses_anim=self.uses_anim, kind=self.kind,
                            uses_photo=self.uses_photo, uses_photo_view=self.uses_photo_view)

    # ------------------------------------------------------------ funções
    def bind_params(self, f: Function, types: list[str], ctx: Ctx) -> list[str]:
        """Liga os parâmetros; devolve os parâmetros Rust."""
        params = []
        for pname, ptype in zip(f.params, types):
            rust = f"l_{pname}"
            if ptype == SELF:
                if ctx.full:
                    ctx.scopes[0][pname] = Var(SELF, rust)
                    params.append(f"{rust}: rt::Ent")
                else:
                    ctx.scopes[0][pname] = Var(SELF, None)
            else:
                ctx.scopes[0][pname] = Var(ptype, rust)
                params.append(f"mut {rust}: {self.rt(ptype)}" if ptype != FONTE else f"{rust}: &rt::Fonte")
        return params

    def check_event_types(self, name: str, f: Function, ev: api.Event) -> None:
        """Unbreakable: os tipos escritos no evento precisam bater com o que o jogo passa."""
        for i, pname in enumerate(f.params):
            tref = f.param_types[i] if i < len(f.param_types) else None
            want = ev.params[i]
            if tref is None:
                raise self.err(f, f"o parâmetro '{pname}' de {name} precisa de tipo: {pname}: {self.word(want)}")
            typ = self.type_of(tref, f"o parâmetro '{pname}'")
            if not (typ == want or (typ == ENT and want in (SELF, ID))):
                raise self.err(tref, f"o parâmetro '{pname}' de {name} é {self.word(want)}, não {tref.name}")
        if ev.returns and f.ret_type is None:
            raise self.err(f, f"{name} devolve {self.word(ev.returns)}: escreva function {name}(...): "
                              f"{self.word(ev.returns)}")
        if f.ret_type is not None:
            if not ev.returns:
                raise self.err(f.ret_type, f"{name} não devolve valor; tire o ': {f.ret_type.name}'")
            typ = self.type_of(f.ret_type, f"o retorno de {name}")
            if typ != ev.returns:
                raise self.err(f.ret_type, f"{name} devolve {self.word(ev.returns)}, não {f.ret_type.name}")

    def compile_event(self, name: str, f: Function, ev: api.Event) -> str:
        if self.unbreakable:
            self.check_event_types(name, f, ev)
        ctx = Ctx(full=ev.full, returns=ev.returns, is_event=True)
        types = list(ev.params[: len(f.params)])
        params = self.bind_params(f, types, ctx)
        # parâmetros que o script não declarou ainda existem na assinatura Rust
        sig_params = []
        for i, ptype in enumerate(ev.params):
            if i < len(f.params):
                continue
            if ptype == SELF:
                if ev.full:
                    sig_params.append(f"_self{i}: rt::Ent")
            elif ptype == FONTE:
                sig_params.append(f"_p{i}: &rt::Fonte")
            else:
                sig_params.append(f"_p{i}: {self.rt(ptype)}")
        if not ev.full and not (f.params and types[0] == SELF):
            pass
        if ev.full and not f.params:
            params = []
        all_params = params + sig_params
        head = ["h: &mut dyn ServerHost"] if ev.full else []
        head.append("st: &mut St")
        body = self.block(f.body, ctx, 1)
        ret = f" -> Option<{RUST_TYPE[ev.returns]}>" if ev.returns else ""
        tail = "    None\n" if ev.returns else ""
        source = f"fn ev_{name}({', '.join(head + all_params)}){ret} {{\n{body}{tail}}}\n"
        return self.resolve_pending(source, ctx)

    def resolve_pending(self, source: str, ctx: Ctx) -> str:
        for marker, typ in ctx.pending.items():
            rust = self.rt(typ) if typ else RUST_TYPE[ENT]
            source = source.replace(marker, f": {rust}")
        return source

    def declared_types(self, f: Function, cls: str | None = None) -> list[str]:
        """Unbreakable: os tipos declarados dos parâmetros (self = a classe)."""
        out = []
        for i, pname in enumerate(f.params):
            tref = f.param_types[i] if i < len(f.param_types) else None
            if cls is not None and i == 0:
                out.append(cls)
                continue
            if tref is None:
                raise self.err(f, f"o parâmetro '{pname}' de '{f.name}' precisa de tipo no Lua 5.4 Unbreakable "
                                  f"(ex.: {pname}: number)")
            out.append(self.type_of(tref, f"o parâmetro '{pname}'"))
        return out

    def helper(self, f: Function, types: list[str], node, ctx: Ctx, cls: str | None = None) -> tuple[str, str]:
        key = (cls, f.name, tuple(types), ctx.full)
        if key in self.helpers:
            return self.helpers[key]
        if key in self.in_progress:
            raise self.err(node, f"recursão ('{f.name}' chamando a si mesma) não é suportada")
        self.in_progress.add(key)
        hctx = Ctx(full=ctx.full, returns=None, is_event=False)
        if self.unbreakable:
            hctx.declared_ret = True
            hctx.ret_type = self.type_of(f.ret_type, f"o retorno de '{f.name}'") if f.ret_type else UNIT
            if hctx.ret_type == FONTE:
                raise self.err(f.ret_type, "não dá para devolver a fonte de dano")
        params = self.bind_params(f, types, hctx)
        try:
            body = self.block(f.body, hctx, 1)
        finally:
            self.in_progress.discard(key)
        ret = hctx.ret_type or UNIT
        prefix = f"m_{cls}_" if cls else "u_"
        rust_name = f"{prefix}{f.name}_{len(self.helpers)}"
        head = ["h: &mut dyn ServerHost"] if ctx.full else []
        head.append("st: &mut St")
        ret_sig = f" -> {self.rt(ret)}" if ret != UNIT else ""
        tail = f"    {self.rdefault(ret)}\n" if ret != UNIT else ""
        source = f"fn {rust_name}({', '.join(head + params)}){ret_sig} {{\n{body}{tail}}}\n"
        self.helper_sources.append(self.resolve_pending(source, hctx))
        self.helpers[key] = (rust_name, ret)
        return rust_name, ret

    # ------------------------------------------------------------ comandos
    def block(self, stats: list, ctx: Ctx, depth: int) -> str:
        ctx.scopes.append({})
        try:
            return "".join(self.safe_statement(s, ctx, depth) for s in stats)
        finally:
            ctx.scopes.pop()

    def safe_statement(self, s, ctx: Ctx, depth: int) -> str:
        """Um comando; com erro, anota e segue, para mostrar todos os erros de uma vez."""
        try:
            return self.statement(s, ctx, depth)
        except ScriptError as e:
            if not isinstance(e, Silent):
                self.errors.append(e)
            if isinstance(s, Local):
                ctx.scopes[-1][s.name] = Var(POISON, None)
            return ""

    def statement(self, s, ctx: Ctx, depth: int) -> str:
        pad = "    " * depth
        if isinstance(s, Local):
            if s.value is None:
                raise self.err(s, f"dê um valor inicial a '{s.name}' (use nil para guardar uma entidade depois)")
            if self.unbreakable:
                return self.typed_local(s, ctx, pad)
            rust = f"l_{s.name}"
            if isinstance(s.value, Nil):
                marker = f"/*T{len(ctx.pending)}_{id(s)}*/"
                ctx.pending[marker] = None
                ctx.scopes[-1][s.name] = Var(NIL, rust, pending=marker)
                return f"{pad}let mut {rust}{marker} = None;\n"
            code, typ = self.expr(s.value, ctx)
            if typ == SELF:
                ctx.scopes[-1][s.name] = Var(SELF, rust if code is not None else None)
                return f"{pad}let {rust}: rt::Ent = {code};\n" if code is not None else ""
            code, typ = self.value(s.value, ctx)
            ctx.scopes[-1][s.name] = Var(typ, rust)
            return f"{pad}let mut {rust}: {self.rt(typ)} = {code};\n"
        if isinstance(s, Assign):
            return self.assign(s, ctx, pad)
        if isinstance(s, CallStat):
            code, typ = self.expr(s.call, ctx)
            if typ == SELF:
                code = code or "()"
            return f"{pad}let _ = {code};\n" if typ != UNIT else f"{pad}{code};\n"
        if isinstance(s, If):
            out = []
            for i, (cond, body) in enumerate(s.branches):
                c, t = self.value(cond, ctx)
                kw = "if" if i == 0 else " else if"
                out.append(f"{pad if i == 0 else ''}{kw} {self.truthy(c, t)} {{\n{self.block(body, ctx, depth + 1)}{pad}}}")
            if s.orelse is not None:
                out.append(f" else {{\n{self.block(s.orelse, ctx, depth + 1)}{pad}}}")
            return "".join(out) + "\n"
        if isinstance(s, While):
            c, t = self.value(s.cond, ctx)
            guard = ctx.fresh("g")
            ctx.loops += 1
            body = self.block(s.body, ctx, depth + 1)
            ctx.loops -= 1
            return (f"{pad}let mut {guard}: u32 = 0;\n{pad}while {self.truthy(c, t)} {{\n"
                    f"{self.guard(guard, s, depth + 1)}{body}{pad}}}\n")
        if isinstance(s, Repeat):
            guard = ctx.fresh("g")
            ctx.loops += 1
            ctx.scopes.append({})
            try:
                body = "".join(self.safe_statement(x, ctx, depth + 1) for x in s.body)
                c, t = self.value(s.cond, ctx)
            finally:
                ctx.scopes.pop()
                ctx.loops -= 1
            return (f"{pad}let mut {guard}: u32 = 0;\n{pad}loop {{\n{self.guard(guard, s, depth + 1)}{body}"
                    f"{pad}    if {self.truthy(c, t)} {{ break; }}\n{pad}}}\n")
        if isinstance(s, NumFor):
            start, t1 = self.value(s.start, ctx)
            stop, t2 = self.value(s.stop, ctx)
            step, t3 = self.value(s.step, ctx) if s.step else ("1.0_f64", NUM)
            if NUM not in (t1,) or t2 != NUM or t3 != NUM:
                raise self.err(s, "o for numérico precisa de números")
            i, lim, inc = ctx.fresh("fi"), ctx.fresh("fl"), ctx.fresh("fs")
            guard = ctx.fresh("g")
            ctx.loops += 1
            ctx.scopes.append({s.var: Var(NUM, f"l_{s.var}")})
            try:
                body = "".join(self.safe_statement(x, ctx, depth + 2) for x in s.body)
            finally:
                ctx.scopes.pop()
                ctx.loops -= 1
            return (f"{pad}{{\n{pad}    let mut {i}: f64 = {start};\n{pad}    let {lim}: f64 = {stop};\n"
                    f"{pad}    let {inc}: f64 = {step};\n{pad}    let mut {guard}: u32 = 0;\n"
                    f"{pad}    while ({inc} > 0.0 && {i} <= {lim}) || ({inc} < 0.0 && {i} >= {lim}) {{\n"
                    f"{self.guard(guard, s, depth + 2)}"
                    f"{pad}        let mut l_{s.var}: f64 = {i};\n{pad}        {i} += {inc};\n{body}{pad}    }}\n{pad}}}\n")
        if isinstance(s, IpairsFor):
            code, typ = self.value(s.iterable, ctx)
            if typ != LIST:
                raise self.err(s, f"ipairs precisa de uma lista (como mob:nearby(...)), não {typ}")
            k, v = ctx.fresh("k"), ctx.fresh("v")
            ctx.loops += 1
            ctx.scopes.append({s.index: Var(NUM, f"l_{s.index}"), s.value: Var(ENT, f"l_{s.value}")})
            try:
                body = "".join(self.safe_statement(x, ctx, depth + 1) for x in s.body)
            finally:
                ctx.scopes.pop()
                ctx.loops -= 1
            return (f"{pad}for ({k}, {v}) in ({code}).into_iter().enumerate() {{\n"
                    f"{pad}    let mut l_{s.index}: f64 = ({k} + 1) as f64;\n"
                    f"{pad}    let mut l_{s.value}: rt::Ent = Some({v});\n{body}{pad}}}\n")
        if isinstance(s, Do):
            return f"{pad}{{\n{self.block(s.body, ctx, depth + 1)}{pad}}}\n"
        if isinstance(s, Break):
            if ctx.loops == 0:
                raise self.err(s, "'break' fora de um laço")
            return f"{pad}break;\n"
        if isinstance(s, Return):
            return self.ret(s, ctx, pad)
        raise self.err(s, "comando não suportado")

    def typed_local(self, s: Local, ctx: Ctx, pad: str) -> str:
        """`local nome: tipo = valor` (Lua 5.4 Unbreakable)."""
        rust = f"l_{s.name}"
        if s.vtype is None:
            raise self.err(s, f"'{s.name}' precisa de tipo no Lua 5.4 Unbreakable: local {s.name}: number = ...")
        want = self.type_of(s.vtype, f"'{s.name}'")
        if want == FONTE:
            raise self.err(s.vtype, "a fonte de dano não vai para variáveis; use fonte.damage_type ou fonte.attacker")
        if isinstance(s.value, Nil):
            if want != ENT:
                raise self.err(s.value, f"'{s.name}' é {s.vtype.name} e não aceita nil (só entity aceita)")
            ctx.scopes[-1][s.name] = Var(ENT, rust)
            return f"{pad}let mut {rust}: rt::Ent = None;\n"
        code, typ = self.expr(s.value, ctx)
        if typ == SELF:
            if want != ENT:
                raise self.err(s.value, f"'{s.name}' foi declarado {s.vtype.name}, mas o valor é entity")
            ctx.scopes[-1][s.name] = Var(SELF, rust if code is not None else None)
            return f"{pad}let {rust}: rt::Ent = {code};\n" if code is not None else ""
        code, typ = self.value(s.value, ctx)
        if not self.fits(want, typ):
            raise self.err(s.value, f"'{s.name}' foi declarado {s.vtype.name}, mas o valor é {self.word(typ)}")
        if typ == ID:
            want = ID
        ctx.scopes[-1][s.name] = Var(want, rust)
        return f"{pad}let mut {rust}: {self.rt(want)} = {code};\n"

    def guard(self, guard: str, node, depth: int) -> str:
        pad = "    " * depth
        msg = rust_str(f"{self.path}:{node.line}: laço passou de {LOOP_LIMIT} voltas num tick; parado")
        return (f"{pad}{guard} += 1;\n{pad}if {guard} > {LOOP_LIMIT} {{ rt::log(MOD_ID, {msg}); break; }}\n")

    def ret(self, s: Return, ctx: Ctx, pad: str) -> str:
        if ctx.is_event:
            if s.value is None:
                return f"{pad}return{' None' if ctx.returns else ''};\n"
            if ctx.returns is None:
                raise self.err(s, "este evento não devolve valor")
            code, typ = self.value(s.value, ctx)
            if typ == NIL:
                return f"{pad}return None;\n"
            if typ != ctx.returns:
                raise self.err(s, f"este evento devolve {ctx.returns}, não {typ}")
            return f"{pad}return Some({code});\n"
        if s.value is None:
            if ctx.ret_type not in (None, UNIT):
                return f"{pad}return {self.rdefault(ctx.ret_type)};\n"
            ctx.ret_type = UNIT
            return f"{pad}return;\n"
        code, typ = self.value(s.value, ctx)
        if typ == NIL:
            typ, code = ENT, "None"
        if typ in (FONTE,):
            raise self.err(s, "não dá para devolver a fonte de dano; devolva fonte.damage_type ou fonte.attacker")
        if ctx.declared_ret:
            if ctx.ret_type == UNIT:
                raise self.err(s, f"a função não declara o tipo de retorno; escreva function nome(...): "
                                  f"{self.word(typ)}")
            if typ != ctx.ret_type:
                raise self.err(s, f"a função devolve {self.word(ctx.ret_type)} (declarado), não {self.word(typ)}")
            return f"{pad}return {code};\n"
        if ctx.ret_type is None:
            ctx.ret_type = typ
        elif ctx.ret_type != typ:
            raise self.err(s, f"a função já devolve {ctx.ret_type}; aqui devolve {typ}")
        return f"{pad}return {code};\n"

    def assign(self, s: Assign, ctx: Ctx, pad: str) -> str:
        t = s.target
        if isinstance(t, Name):
            var = ctx.lookup(t.name)
            if var is None:
                if t.name in self.consts:
                    raise self.err(s, f"'{t.name}' é uma constante")
                raise self.err(s, f"variável '{t.name}' não declarada; use 'local {t.name} = ...' "
                                  "(variáveis globais não existem; para guardar entre ticks use mob.vars)")
            if var.type == SELF:
                raise self.err(s, f"'{t.name}' é o próprio mob; não dá para trocar")
            code, typ = self.value(s.value, ctx)
            if var.pending is not None:
                resolved = ctx.pending.get(var.pending)
                if typ == NIL:
                    return f"{pad}{var.rust} = None;\n"
                if typ not in (ENT, ID):
                    raise self.err(s, f"'{t.name}' começou com nil, então só guarda entidade (não {typ})")
                if resolved is not None and resolved != typ:
                    raise self.err(s, f"'{t.name}' já guarda {resolved}")
                ctx.pending[var.pending] = typ
                return f"{pad}{var.rust} = {code};\n"
            if typ == NIL and var.type in (ENT, ID):
                return f"{pad}{var.rust} = None;\n"
            if typ != var.type:
                raise self.err(s, f"'{t.name}' guarda {var.type}; não dá para pôr {typ}")
            return f"{pad}{var.rust} = {code};\n"
        if isinstance(t, Field):
            if self.is_vars(t.obj, ctx):
                vtype = self.var_type(t, ctx)
                code, typ = self.value(s.value, ctx)
                tmp = ctx.fresh("a")
                if vtype == ENT:
                    if typ == NIL:
                        return f"{pad}st.v_{t.name} = None;\n"
                    if typ == ENT:
                        return f"{pad}{{ let {tmp} = {code}; st.v_{t.name} = {tmp}.map(|e| e.id()); }}\n"
                    if typ == ID:
                        return f"{pad}{{ let {tmp} = {code}; st.v_{t.name} = {tmp}; }}\n"
                    raise self.err(s, f"mob.vars.{t.name} guarda entidade, não {typ}")
                if typ != vtype:
                    raise self.err(s, f"mob.vars.{t.name} guarda {vtype}, não {typ}")
                return f"{pad}{{ let {tmp} = {code}; st.v_{t.name} = {tmp}; }}\n"
            if isinstance(t.obj, Name) and t.name in ("x", "y", "z"):
                var = ctx.lookup(t.obj.name)
                if var is not None and var.type == VEC:
                    code, typ = self.value(s.value, ctx)
                    if typ != NUM:
                        raise self.err(s, f"{t.obj.name}.{t.name} é número")
                    return f"{pad}{var.rust}[{'xyz'.index(t.name)}] = {code};\n"
            if self.classes:
                ocode, otyp = self.value(t.obj, ctx)
                if otyp in self.classes:
                    return self.assign_field(s, otyp, ocode, t.name, ctx, pad)
            if self.unbreakable:
                raise self.err(s, "só dá para atribuir a variáveis locais, a mob.vars.nome, a v.x/v.y/v.z e a "
                                  "campos de objeto (obj.campo)")
            raise self.err(s, "só dá para atribuir a variáveis locais, a mob.vars.nome e a v.x/v.y/v.z")
        raise self.err(s, "não dá para atribuir a um índice de lista")

    def class_field(self, cls: str, name: str, node) -> str:
        info = self.classes[cls]
        if name not in info.fields:
            have = ", ".join(info.fields) or "nenhum"
            hint = f" (é um método: obj:{name}(...))" if name in info.methods else ""
            raise self.err(node, f"{cls} não tem o campo '{name}'{hint} (campos: {have})")
        return info.fields[name][0]

    def assign_field(self, s: Assign, cls: str, ocode: str, name: str, ctx: Ctx, pad: str) -> str:
        ftype = self.class_field(cls, name, s.target)
        code, typ = self.value(s.value, ctx)
        o, a = ctx.fresh("o"), ctx.fresh("a")
        if ftype == ENT:
            if typ == NIL:
                val = "None"
            elif typ == ENT:
                val = f"{a}.map(|e| e.id())"
            elif typ == ID:
                val = a
            else:
                raise self.err(s, f"{cls}.{name} guarda entity, não {self.word(typ)}")
        elif typ != ftype:
            raise self.err(s, f"{cls}.{name} guarda {self.word(ftype)}, não {self.word(typ)}")
        else:
            val = a
        return f"{pad}{{ let {o} = {ocode}; let {a} = {code}; rt::obj_set(&{o}, |x| x.f_{name} = {val}); }}\n"

    # ------------------------------------------------------------ vars do mob
    def is_vars(self, node, ctx: Ctx) -> bool:
        if isinstance(node, Field) and node.name == "vars" and isinstance(node.obj, Name):
            var = ctx.lookup(node.obj.name)
            if var is not None and var.type == SELF:
                return True
            raise self.err(node, "'.vars' só existe no próprio mob (o 1º parâmetro do evento)")
        return False

    def var_type(self, node: Field, ctx: Ctx) -> str:
        if node.name not in self.vars:
            known = ", ".join(sorted(self.vars)) or "nenhuma"
            raise self.err(node, f"mob.vars.{node.name} não foi declarado em 'vars = {{...}}' no topo (declaradas: {known})")
        if self.vars[node.name][0] == POISON:
            raise Silent(node.line, node.col, "")
        return self.vars[node.name][0]

    # ------------------------------------------------------------ expressões
    def expr(self, node, ctx: Ctx) -> tuple[str | None, str]:
        if isinstance(node, Nil):
            return "None", NIL
        if isinstance(node, Bool):
            return ("true" if node.value else "false"), BOOL
        if isinstance(node, Num):
            return rust_num(node.value, node), NUM
        if isinstance(node, Str):
            return f"String::from({rust_str(node.value)})", STR
        if isinstance(node, Name):
            var = ctx.lookup(node.name)
            if var is not None:
                if var.type == POISON:
                    raise Silent(node.line, node.col, "")
                if var.type == SELF:
                    return var.rust, SELF
                if var.pending is not None:
                    typ = ctx.pending.get(var.pending) or ENT
                    return var.rust, typ
                if var.type in (STR, LIST) or var.type in self.classes:
                    return f"{var.rust}.clone()", var.type
                return var.rust, var.type
            if node.name in self.consts:
                typ, lit = self.consts[node.name]
                return (f"String::from(C_{node.name})" if typ == STR else f"C_{node.name}"), typ
            if node.name in ("math", "string"):
                return None, NAMESPACE
            hint = ""
            if node.name in METHODS:
                hint = f" (é um método: mob:{node.name}(...))"
            elif node.name in ("self", "this"):
                hint = " (o mob é o 1º parâmetro do evento, ex.: function on_tick(mob))"
            raise self.err(node, f"variável desconhecida '{node.name}'{hint}")
        if isinstance(node, Field):
            return self.field(node, ctx)
        if isinstance(node, Index):
            lst, lt = self.value(node.obj, ctx)
            key, kt = self.value(node.key, ctx)
            if lt != LIST or kt != NUM:
                raise self.err(node, "índice só vale em lista com número: lista[1]")
            a, b = ctx.fresh("a"), ctx.fresh("a")
            return (f"{{ let {a} = {lst}; let {b}: f64 = {key}; "
                    f"if {b} >= 1.0 {{ {a}.get({b} as usize - 1).copied() }} else {{ None }} }}"), ENT
        if isinstance(node, Call):
            return self.call(node, ctx)
        if isinstance(node, Method):
            return self.method(node, ctx)
        if isinstance(node, UnOp):
            return self.unop(node, ctx)
        if isinstance(node, BinOp):
            return self.binop(node, ctx)
        raise self.err(node, "expressão não suportada")

    def field(self, node: Field, ctx: Ctx) -> tuple[str, str]:
        if isinstance(node.obj, Name) and node.obj.name == "math" and ctx.lookup("math") is None:
            if node.name in MATH_CONST:
                return MATH_CONST[node.name], NUM
            raise self.err(node, f"math.{node.name} não existe (constantes: {', '.join(MATH_CONST)})")
        if self.is_vars(node.obj, ctx):
            vtype = self.var_type(node, ctx)
            if vtype == ENT:
                if ctx.full:
                    return f"st.v_{node.name}.and_then(|i| h.entity(i))", ENT
                return f"st.v_{node.name}", ID
            if vtype == STR or vtype in self.classes:
                return f"st.v_{node.name}.clone()", vtype
            return f"st.v_{node.name}", vtype
        if isinstance(node.obj, Name):
            var = ctx.lookup(node.obj.name)
            if var is not None and var.type == SELF:
                if node.name == "vars":
                    raise self.err(node, f"use {node.obj.name}.vars.nome (a tabela vars inteira não é um valor)")
                raise self.err(node, f"'{node.obj.name}.{node.name}' não existe; use {node.obj.name}:{node.name}() "
                                     f"para métodos ou {node.obj.name}.vars.{node.name} para variáveis")
        if isinstance(node.obj, Name) and node.obj.name in self.classes and ctx.lookup(node.obj.name) is None:
            raise self.err(node, f"{node.obj.name}.{node.name}: da classe só se usa {node.obj.name}.new(...)")
        code, typ = self.value(node.obj, ctx)
        if typ in self.classes:
            ftype = self.class_field(typ, node.name, node)
            o = ctx.fresh("o")
            if ftype == ENT:
                read = f"{{ let {o} = {code}; rt::obj_get(&{o}, |x| x.f_{node.name}) }}"
                return (f"{read}.and_then(|i| h.entity(i))", ENT) if ctx.full else (read, ID)
            clone = ".clone()" if ftype == STR else ""
            return f"{{ let {o} = {code}; rt::obj_get(&{o}, |x| x.f_{node.name}{clone}) }}", ftype
        if typ == VEC and node.name in ("x", "y", "z"):
            return f"({code})[{'xyz'.index(node.name)}]", NUM
        if typ == FONTE:
            if node.name == "damage_type":
                return f"{code}.damage_type.clone()", STR
            if node.name == "attacker":
                if ctx.full:
                    return f"{code}.attacker.and_then(|i| h.entity(i))", ENT
                return f"{code}.attacker", ID
            raise self.err(node, "a fonte de dano tem só .damage_type e .attacker")
        raise self.err(node, f"{typ} não tem o campo '{node.name}'")

    def unop(self, node: UnOp, ctx: Ctx) -> tuple[str, str]:
        code, typ = self.value(node.operand, ctx)
        if node.op == "not":
            return f"!({self.truthy(code, typ)})", BOOL
        if node.op == "-":
            if typ == NUM:
                return f"(-({code}))", NUM
            if typ == VEC:
                return f"rt::v_mul({code}, -1.0)", VEC
            raise self.err(node, f"'-' precisa de número ou vec, não {typ}")
        if typ == LIST:
            return f"(({code}).len() as f64)", NUM
        if typ == STR:
            return f"(({code}).chars().count() as f64)", NUM
        raise self.err(node, f"'#' precisa de lista ou texto, não {typ}")

    def binop(self, node: BinOp, ctx: Ctx) -> tuple[str, str]:
        op = node.op
        a, ta = self.value(node.left, ctx)
        b, tb = self.value(node.right, ctx)
        if op in ("and", "or"):
            if ta == BOOL and tb == BOOL:
                return f"({a} {'&&' if op == 'and' else '||'} {b})", BOOL
            if ta == tb and ta not in (NIL,):
                x = ctx.fresh("a")
                if op == "or":
                    return f"{{ let {x} = {a}; if {self.truthy(x, ta)} {{ {x} }} else {{ {b} }} }}", ta
                return f"{{ let {x} = {a}; if {self.truthy(x, ta)} {{ {b} }} else {{ {x} }} }}", ta
            if {ta, tb} in ({ENT, NIL}, {ID, NIL}) and op == "or":
                real = ta if ta != NIL else tb
                if ta == NIL:
                    return b, real
                return a, real
            return f"({self.truthy(a, ta)} {'&&' if op == 'and' else '||'} {self.truthy(b, tb)})", BOOL
        if op in ("==", "~="):
            self.check_choice(node.left, node.right)
            neg = "!" if op == "~=" else ""
            if NIL in (ta, tb):
                other, ot = (b, tb) if ta == NIL else (a, ta)
                if ot == NIL:
                    return ("true" if op == "==" else "false"), BOOL
                if ot not in (ENT, ID):
                    return ("false" if op == "==" else "true"), BOOL
                return f"{neg}({other}).is_none()", BOOL
            if ta == ENT and tb == ENT:
                return f"{neg}rt::same({a}, {b})", BOOL
            if ta != tb:
                raise self.err(node, f"comparação entre {ta} e {tb} é sempre falsa no Lua; confira o script")
            if ta in (NUM, STR, BOOL, VEC, ID):
                return f"({a} {'==' if op == '==' else '!='} {b})", BOOL
            if ta in self.classes:
                return f"{neg}std::sync::Arc::ptr_eq(&{a}, &{b})", BOOL
            raise self.err(node, f"não dá para comparar {ta}")
        if op in ("<", ">", "<=", ">="):
            if ta == NUM and tb == NUM:
                return f"({a} {op} {b})", BOOL
            if ta == STR and tb == STR:
                return f"({a} {op} {b})", BOOL
            raise self.err(node, f"'{op}' precisa de dois números (veio {ta} e {tb})")
        if op == "..":
            if ta not in (STR, NUM) or tb not in (STR, NUM):
                raise self.err(node, f"'..' junta texto e número; para {ta if ta not in (STR, NUM) else tb} use tostring()")
            return f"format!(\"{{}}{{}}\", {self.to_text(a, ta, node)}, {self.to_text(b, tb, node)})", STR
        if ta == NUM and tb == NUM:
            if op in ("+", "-", "*", "/"):
                return f"({a} {op} {b})", NUM
            if op == "//":
                return f"(({a}) / ({b})).floor()", NUM
            if op == "%":
                return f"rt::lua_mod({a}, {b})", NUM
            if op == "^":
                return f"({a}).powf({b})", NUM
        if ta == VEC and tb == VEC and op in ("+", "-"):
            return f"rt::v_{'add' if op == '+' else 'sub'}({a}, {b})", VEC
        if op == "*" and {ta, tb} == {VEC, NUM}:
            v, n = (a, b) if ta == VEC else (b, a)
            return f"rt::v_mul({v}, {n})", VEC
        if op == "/" and ta == VEC and tb == NUM:
            return f"rt::v_mul({a}, 1.0 / ({b}))", VEC
        raise self.err(node, f"'{op}' não funciona entre {ta} e {tb}")

    # ------------------------------------------------------------ chamadas
    def call(self, node: Call, ctx: Ctx) -> tuple[str, str]:
        f = node.func
        if isinstance(f, Field) and isinstance(f.obj, Name) and f.obj.name == "math" and ctx.lookup("math") is None:
            return self.math(f.name, node, ctx)
        if isinstance(f, Field) and isinstance(f.obj, Name) and f.obj.name == "string" and ctx.lookup("string") is None:
            if not node.args:
                raise self.err(node, f"string.{f.name}() precisa do texto como 1º argumento")
            return self.str_method(f.name, node.args[0], node.args[1:], node, ctx)
        if (isinstance(f, Field) and isinstance(f.obj, Name) and f.obj.name in self.classes
                and ctx.lookup(f.obj.name) is None):
            if f.name != "new":
                raise self.err(node, f"{f.obj.name}.{f.name}() não existe; crie objetos com {f.obj.name}.new(...)")
            return self.new_object(f.obj.name, node, ctx)
        if not isinstance(f, Name):
            raise self.err(node, "só dá para chamar funções pelo nome (ou métodos com ':')")
        name = f.name
        if ctx.lookup(name) is not None:
            raise self.err(node, f"'{name}' é uma variável, não uma função")
        args = [self.value(a, ctx) for a in node.args]
        if name == "print":
            parts = [self.to_text(c, t, node) for c, t in args]
            if not parts:
                return 'rt::log(MOD_ID, "")', UNIT
            temps = [ctx.fresh("p") for _ in parts]
            lets = " ".join(f"let {t} = {p};" for t, p in zip(temps, parts))
            return f"{{ {lets} rt::log(MOD_ID, &[{', '.join(temps)}].join(\" \")) }}", UNIT
        if name == "tonumber":
            self.arity(node, args, 1, 1)
            if args[0][1] == NUM:
                return args[0][0], NUM
            self.need(node, args, [STR])
            return f"rt::s_number(&{args[0][0]}).unwrap_or(0.0)", NUM
        if name == "tostring":
            self.arity(node, args, 1, 1)
            return self.to_text(args[0][0], args[0][1], node), STR
        if name == "vec":
            self.arity(node, args, 3, 3)
            self.need(node, args, [NUM, NUM, NUM])
            return f"[{args[0][0]}, {args[1][0]}, {args[2][0]}]", VEC
        if name == "chance":
            self.arity(node, args, 1, 1)
            self.need(node, args, [NUM])
            return f"(rt::rand01() < ({args[0][0]}))", BOOL
        if name == "ipairs":
            raise self.err(node, "ipairs só dentro de 'for i, v in ipairs(lista) do'")
        if name == "call":
            return self.call_func(node, args, ctx)
        if name == "config":
            return self.config_value(node)
        if name in self.events:
            raise self.err(node, f"'{name}' é um evento: quem chama é o jogo")
        if name not in self.functions:
            hint = f" (é um método: mob:{name}(...))" if name in METHODS else ""
            raise self.err(node, f"função desconhecida '{name}'{hint}")
        fn = self.functions[name]
        if len(node.args) != len(fn.params):
            raise self.err(node, f"'{name}' recebe {len(fn.params)} argumento(s), não {len(node.args)}")
        if self.unbreakable:
            return self.typed_call(fn, None, None, node.args, node, ctx)
        types, codes = [], []
        for arg_node, (code, typ) in zip(node.args, [self.expr(a, ctx) for a in node.args]):
            if typ == NIL:
                raise self.err(arg_node, "não passe nil direto para uma função; passe uma variável")
            if typ in (UNIT, NAMESPACE):
                raise self.err(arg_node, "argumento sem valor")
            types.append(typ)
            if typ == SELF and code is None:
                continue
            codes.append(code)
        rust_name, ret = self.helper(fn, types, node, ctx)
        temps = [ctx.fresh("a") for _ in codes]
        lets = " ".join(f"let {t} = {c};" for t, c in zip(temps, codes))
        head = ["h"] if ctx.full else []
        call = f"{rust_name}({', '.join(head + ['st'] + temps)})"
        return f"{{ {lets} {call} }}", ret

    def typed_call(self, fn: Function, cls: str | None, recv: str | None, arg_nodes, node,
                   ctx: Ctx) -> tuple[str, str]:
        """Chamada de função ou método com tipos declarados (Unbreakable)."""
        declared = self.declared_types(fn, cls)
        want = declared[1:] if cls else declared
        names = fn.params[1:] if cls else fn.params
        if len(arg_nodes) != len(want):
            raise self.err(node, f"'{fn.name}' recebe {len(want)} argumento(s), não {len(arg_nodes)}")
        types, codes = ([cls], [recv]) if cls else ([], [])
        for arg_node, pname, dtype in zip(arg_nodes, names, want):
            code, typ = self.expr(arg_node, ctx)
            if typ in (UNIT, NAMESPACE):
                raise self.err(arg_node, "argumento sem valor")
            if not self.fits(dtype, typ):
                raise self.err(arg_node, f"'{pname}' de '{fn.name}' é {self.word(dtype)}, não {self.word(typ)}")
            if typ == NIL:
                code, typ = "None", ENT
            types.append(typ)
            if typ == SELF and code is None:
                continue
            codes.append(code)
        rust_name, ret = self.helper(fn, types, node, ctx, cls)
        temps = [ctx.fresh("a") for _ in codes]
        lets = " ".join(f"let {t} = {c};" for t, c in zip(temps, codes))
        head = ["h"] if ctx.full else []
        return f"{{ {lets} {rust_name}({', '.join(head + ['st'] + temps)}) }}", ret

    def new_object(self, cls: str, node: Call, ctx: Ctx) -> tuple[str, str]:
        """`Classe.new(...)`: objeto com os valores iniciais dos campos; com init, roda o init."""
        info = self.classes[cls]
        o = ctx.fresh("o")
        make = f"rt::obj_new(K_{cls}::default())"
        init = info.methods.get("init")
        if init is None:
            if node.args:
                raise self.err(node, f"{cls}.new() não recebe argumentos ({cls} não tem function init(self, ...))")
            return make, cls
        code, _ = self.typed_call(init, cls, f"{o}.clone()", node.args, node, ctx)
        return f"{{ let {o} = {make}; {code}; {o} }}", cls

    def class_method(self, node: Method, cls: str, recv: str, ctx: Ctx) -> tuple[str, str]:
        info = self.classes[cls]
        fn = info.methods.get(node.name)
        if fn is None:
            have = ", ".join(n for n in info.methods if n != "init") or "nenhum"
            hint = f" ({node.name} é um campo: obj.{node.name})" if node.name in info.fields else ""
            raise self.err(node, f"{cls} não tem o método :{node.name}(){hint} (métodos: {have})")
        if node.name == "init":
            raise self.err(node, f"init roda sozinho em {cls}.new(...); não chame direto")
        return self.typed_call(fn, cls, recv, node.args, node, ctx)

    def check_uncalled(self) -> None:
        """Unbreakable: confere também as funções e métodos que nenhum evento chamou (com mundo)."""
        ctx = Ctx(full=True, returns=None, is_event=False)
        alvos = [(None, f) for n, f in self.functions.items() if n not in self.events]
        for cls, info in self.classes.items():
            alvos += [(cls, m) for m in info.methods.values()]
        for cls, f in alvos:
            try:
                types = self.declared_types(f, cls)
                if any(k[0] == cls and k[1] == f.name for k in self.helpers):
                    continue
                if FONTE in types:
                    continue
                self.helper(f, types, f, ctx, cls)
            except ScriptError as e:
                if not isinstance(e, Silent):
                    self.errors.append(e)

    def call_func(self, node, args, ctx: Ctx) -> tuple[str, str]:
        """`call("nome", jogador, ...)`: roda o `run` de uma função de behavior/func/."""
        if not node.args or not isinstance(node.args[0], Str):
            raise self.err(node, 'use call("nome_da_funcao", jogador), com o nome entre aspas')
        name = node.args[0].value
        if name not in self.funcs:
            have = ", ".join(sorted(self.funcs)) or "nenhuma"
            raise self.err(node, f"função '{name}' não existe em behavior/func/ (funções: {have})")
        if not ctx.full:
            raise self.err(node, "call() precisa do mundo, e este evento roda sem acesso a ele")
        if self.script_type == "func" and name == self.mob_id.removeprefix("func_"):
            raise self.err(node, "uma função não pode chamar a si mesma")
        types = self.funcs[name]
        rest = args[1:]
        if not rest:
            raise self.err(node, f'call("{name}", jogador): faltou a entidade (pode ser nil)')
        if len(rest) > 1 + len(types):
            raise self.err(node, f"call(\"{name}\") recebe a entidade e até {len(types)} argumento(s)")
        ent_code, ent_type = rest[0]
        if ent_type == SELF:
            if ent_code is None:
                raise self.err(node, "neste evento a entidade não está disponível")
        elif ent_type == NIL:
            ent_code = "None"
        elif ent_type != ENT:
            raise self.err(node, f"call(): o 2º argumento precisa ser uma entidade, não {ent_type}")
        codes = [ent_code]
        for i, want in enumerate(types):
            if i + 1 < len(rest):
                code, typ = rest[i + 1]
                if typ != want:
                    raise self.err(node, f"call(\"{name}\"): argumento {i + 2} precisa ser {want}, não {typ}")
                codes.append(code)
            else:
                codes.append(self.rdefault(want))
        temps = [ctx.fresh("a") for _ in codes]
        lets = " ".join(f"let {t} = {c};" for t, c in zip(temps, codes))
        return f"{{ {lets} crate::func_{name}::run(h, {', '.join(temps)}) }}", UNIT

    def config_setting(self, node):
        """A opção de `config("grupo.nome")` (o nó já precisa ser essa chamada)."""
        if len(node.args) != 1 or not isinstance(node.args[0], Str):
            raise self.err(node, 'use config("grupo.nome"), com o nome da opção entre aspas')
        key = node.args[0].value
        if self.config is None:
            raise self.err(node, "config(): o starmod não tem behavior/conf/config.toml")
        setting = self.config.get(key)
        if setting is None:
            have = ", ".join(s.key for s in self.config.settings)
            raise self.err(node, f"opção '{key}' não existe em behavior/conf/config.toml (opções: {have})")
        return self.config.index(key), setting

    def config_value(self, node) -> tuple[str, str]:
        """`config("grupo.nome")`: toggle -> booleano, range -> número, choice -> nome da opção, cor -> "#RRGGBB"."""
        i, setting = self.config_setting(node)
        fn = {"toggle": "liga", "range": "numero", "choice": "opcao", "color": "cor_texto"}[setting.kind]
        return f"crate::sm_conf::{fn}({i})", setting.lua_type

    @staticmethod
    def is_config_call(node) -> bool:
        return isinstance(node, Call) and isinstance(node.func, Name) and node.func.name == "config"

    def check_choice(self, a, b) -> None:
        """`config("x.modo") == "dificil"`: o texto precisa ser uma das opções do choice."""
        for call, other in ((a, b), (b, a)):
            if self.is_config_call(call) and isinstance(other, Str):
                _, setting = self.config_setting(call)
                if setting.kind == "choice" and other.value not in setting.options:
                    raise self.err(other, f"'{other.value}' não é opção de {setting.key} "
                                          f"({', '.join(setting.options)}); a comparação seria sempre falsa")

    def arity(self, node, args, lo, hi):
        if not lo <= len(args) <= hi:
            want = str(lo) if lo == hi else f"{lo} a {hi}"
            raise self.err(node, f"esperado(s) {want} argumento(s), veio {len(args)}")

    def need(self, node, args, types):
        for i, ((_, t), want) in enumerate(zip(args, types)):
            if t != want:
                raise self.err(node, f"argumento {i + 1}: esperado {want}, veio {t}")

    def math(self, name: str, node: Call, ctx: Ctx) -> tuple[str, str]:
        args = [self.value(a, ctx) for a in node.args]
        self.need(node, args, [NUM] * len(args))
        c = [a for a, _ in args]
        if name == "random":
            self.arity(node, args, 0, 2)
            if not c:
                return "rt::rand01()", NUM
            if len(c) == 1:
                return f"rt::rand_int(1.0, {c[0]})", NUM
            return f"rt::rand_int({c[0]}, {c[1]})", NUM
        if name in MATH_1:
            self.arity(node, args, 1, 1)
            return f"({c[0]}).{MATH_1[name]}()", NUM
        if name in ("min", "max"):
            if len(c) < 2:
                raise self.err(node, f"math.{name} precisa de 2 ou mais números")
            out = c[0]
            for x in c[1:]:
                out = f"({out}).{name}({x})"
            return out, NUM
        if name == "atan":
            self.arity(node, args, 1, 2)
            return (f"({c[0]}).atan()" if len(c) == 1 else f"({c[0]}).atan2({c[1]})"), NUM
        raise self.err(node, f"math.{name} não existe")

    def method(self, node: Method, ctx: Ctx) -> tuple[str, str]:
        recv_code, recv_type = self.expr(node.obj, ctx)
        if recv_type == SELF and node.name in STATE_METHODS:
            return self.state_method(node, ctx)
        if node.name in STATE_METHODS:
            raise self.err(node, f":{node.name}() só vale no próprio mob (o 1º parâmetro do evento)")
        if recv_type == STR:
            return self.str_method(node.name, node.obj, node.args, node, ctx)
        if recv_type == VEC:
            if node.name not in VEC_METHODS:
                raise self.err(node, f"vec não tem :{node.name}() (tem {', '.join(VEC_METHODS)}; e .x .y .z)")
            _, ret, rust = VEC_METHODS[node.name]
            if node.args:
                raise self.err(node, f":{node.name}() não recebe argumentos")
            return rust.replace("{s}", recv_code), ret
        if recv_type in self.classes:
            return self.class_method(node, recv_type, recv_code, ctx)
        if recv_type not in (SELF, ENT, ID):
            raise self.err(node, f"{recv_type} não tem métodos")
        if node.name not in METHODS:
            raise self.err(node, f"método desconhecido :{node.name}()" + self.suggest(node.name))
        if not ctx.full:
            raise self.err(node, f":{node.name}() precisa do mundo, e este evento roda sem acesso a ele; "
                                 "guarde o que precisar em mob.vars e faça no on_tick")
        if recv_type == ID:
            raise self.err(node, "esta entidade só tem o id aqui; guarde em mob.vars e use no on_tick")
        m = METHODS[node.name]
        if len(node.args) > len(m.args):
            raise self.err(node, f":{node.name}() recebe até {len(m.args)} argumento(s): {self.signature(node.name)}")
        lets = [f"let s_ = {recv_code};"]
        names = []
        for i, spec in enumerate(m.args):
            temp = ctx.fresh("a")
            if i >= len(node.args):
                if spec.default is None:
                    raise self.err(node, f"faltou o argumento '{spec.name}': {self.signature(node.name)}")
                lets.append(f"let {temp} = {spec.default};")
                names.append(temp)
                continue
            arg = node.args[i]
            lets.append(f"let {temp} = {self.arg(arg, spec, node.name, ctx)};")
            names.append(temp)
        if "sm_tela" in m.rust:
            self.uses_screen = True
        if "sm_anim" in m.rust:
            self.uses_anim = True
        if "sm_foto" in m.rust:
            self.uses_photo = True
        if "show_photo_list" in m.rust:
            self.uses_photo_view = True
        if "rt::effect_color" in m.rust:
            self.uses_effect_color = True
            self.keys.particles.add("minecraft:dust")
        rust = m.rust.replace("{s}", "s_")
        for i, temp in enumerate(names):
            rust = rust.replace("{" + str(i) + "}", temp)
        return f"{{ {' '.join(lets)} {rust} }}", m.returns

    def arg(self, arg, spec: api.Arg, method: str, ctx: Ctx) -> str:
        if spec.kind == api.ANIM:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do gatilho entre aspas")
            if arg.value not in self.anims:
                have = ", ".join(self.anims) or "nenhum"
                raise self.err(arg, f"gatilho de animação '{arg.value}' não existe em [triggers] de behavior/controls/ "
                                    f"(gatilhos: {have})")
            return json.dumps(arg.value)
        if spec.kind == api.HAND:
            if not isinstance(arg, Str) or arg.value not in ("main", "off"):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser \"main\" (mão principal) ou "
                                    f"\"off\" (mão secundária), escrito direto entre aspas")
            return json.dumps(arg.value)
        if spec.kind == api.SHADER:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do filtro entre aspas")
            nome = arg.value
            if nome.startswith("minecraft:"):
                if not KEY_RE.match(nome):
                    raise self.err(arg, f"id inválido {nome!r}; use namespace:nome, ex.: minecraft:smoke")
                return f"String::from({rust_str(nome)})"
            nome = nome.removeprefix(f"{self.mod_id}:")
            if nome not in self.shaders:
                have = ", ".join(self.shaders) or "nenhum"
                raise self.err(arg, f"filtro '{nome}' não existe em assets/shaders/ (filtros: {have})")
            return f"String::from({rust_str(f'{self.mod_id}:{nome}')})"
        if spec.kind == api.SCREEN:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome da tela entre aspas")
            if arg.value not in self.screens:
                have = ", ".join(self.screens) or "nenhuma"
                raise self.err(arg, f"tela '{arg.value}' não existe em behavior/screens/ (telas: {have})")
            return f"{self.screens.index(arg.value)}_usize"
        if spec.kind == api.COLOR:
            if self.is_config_call(arg):
                i, setting = self.config_setting(arg)
                if setting.kind != "color":
                    raise self.err(arg, f"'{spec.name}' de :{method}() precisa de uma cor; {setting.key} é {setting.kind}")
                return f"crate::sm_conf::cor({i})"
            if not isinstance(arg, Str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", arg.value):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser uma cor entre aspas, ex.: \"#FF0000\"")
            return f"0x{arg.value[1:].upper()}_u32"
        if spec.kind in (PARTICLE, EFFECT, LITERAL):
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser um texto escrito direto, entre aspas")
            escolhas = api.LITERAL_CHOICES.get((method, spec.name))
            if escolhas and arg.value not in escolhas:
                raise self.err(arg, f"'{spec.name}' de :{method}() não aceita {arg.value!r}; valores: "
                                    f"{', '.join(repr(c) for c in escolhas)}")
            if spec.kind in (PARTICLE, EFFECT):
                if not KEY_RE.match(arg.value):
                    raise self.err(arg, f"id inválido {arg.value!r}; use namespace:nome, ex.: minecraft:smoke")
                (self.keys.particles if spec.kind == PARTICLE else self.keys.effects).add(arg.value)
            return f"String::from({rust_str(arg.value)})"
        code, typ = self.value(arg, ctx)
        if spec.kind == PT:
            if typ == ENT:
                return f"rt::Pt::E({code})"
            if typ == VEC:
                return f"rt::Pt::V({code})"
            raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser entidade ou vec, não {typ}")
        if spec.kind == ENT and typ == NIL:
            return "None"
        if typ != spec.kind:
            raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser {spec.kind}, não {typ}")
        return code

    def state_method(self, node: Method, ctx: Ctx) -> tuple[str, str]:
        if node.name == "age":
            if node.args:
                raise self.err(node, ":age() não recebe argumentos")
            return "st.age", NUM
        if len(node.args) != 2 or not isinstance(node.args[0], Str):
            raise self.err(node, 'use mob:cooldown("nome", ticks), com o nome entre aspas')
        name = node.args[0].value
        slot = self.cooldowns.setdefault(name, len(self.cooldowns))
        ticks, typ = self.value(node.args[1], ctx)
        if typ != NUM:
            raise self.err(node, "ticks de :cooldown() precisa ser número")
        t, age = ctx.fresh("a"), ctx.fresh("a")
        return f"{{ let {t} = {ticks}; let {age} = st.age; rt::cooldown(&mut st.cd[{slot}], {age}, {t}) }}", BOOL

    # ------------------------------------------------------------ texto
    def str_method(self, name: str, recv, arg_nodes, node, ctx: Ctx) -> tuple[str, str]:
        """`texto:nome(...)` e `string.nome(texto, ...)`."""
        if name == "find":
            raise self.err(node, "find devolve nil quando não acha, e o starmod não tem número opcional; "
                                 "use texto:contains(parte) para testar ou texto:position(parte) (0 se não achar)")
        if name in ("match", "gmatch", "byte", "char"):
            raise self.err(node, f"string.{name} não existe no starmod (padrões do Lua não são suportados); "
                                 f"funções de texto: {', '.join(STR_METHODS)}")
        if name not in STR_METHODS:
            raise self.err(node, f"texto não tem :{name}() (tem {', '.join(STR_METHODS)})")
        if name == "format":
            return self.str_format(recv, arg_nodes, node, ctx)
        params, ret, rust, _doc, _lua = STR_METHODS[name]
        if name == "gsub" and len(arg_nodes) >= 1 and isinstance(arg_nodes[0], Str):
            magicos = sorted({c for c in arg_nodes[0].value if c in "^$()%.[]*+-?"})
            if magicos:
                raise self.err(arg_nodes[0], f"gsub do starmod troca texto literal, sem padrões do Lua, e "
                                             f"'{arg_nodes[0].value}' tem {' '.join(magicos)}, que no Lua seriam "
                                             f"padrão; use :replace(de, para) para trocar literalmente")
        code, typ = self.value(recv, ctx)
        if typ != STR:
            raise self.err(node, f"string.{name}: o 1º argumento precisa ser texto, não {typ}")
        obrig = sum(1 for _, _, d in params if d is None)
        if not obrig <= len(arg_nodes) <= len(params):
            want = str(obrig) if obrig == len(params) else f"{obrig} a {len(params)}"
            raise self.err(node, f":{name}() recebe {want} argumento(s), veio {len(arg_nodes)}")
        codes = [code]
        for i, (pnome, ptipo, padrao) in enumerate(params):
            if i < len(arg_nodes):
                c, t = self.value(arg_nodes[i], ctx)
                if t != ptipo:
                    raise self.err(arg_nodes[i], f":{name}(): '{pnome}' precisa ser {ptipo}, não {t}")
                codes.append(c)
            else:
                codes.append(padrao)
        temps = [ctx.fresh("a") for _ in codes]
        lets = " ".join(f"let {t} = {c};" for t, c in zip(temps, codes))
        body = rust.replace("{s}", temps[0])
        for i, t in enumerate(temps[1:]):
            body = body.replace("{%d}" % i, t)
        return f"{{ {lets} {body} }}", ret

    def str_format(self, fmt_node, arg_nodes, node, ctx: Ctx) -> tuple[str, str]:
        """string.format com o formato fixo: vira um format!() do Rust na compilação."""
        import re
        if not isinstance(fmt_node, Str):
            raise self.err(node, 'string.format precisa do formato escrito direto, ex.: string.format("%d/%d", a, b)')
        fmt = fmt_node.value
        spec = re.compile(r"%([-0]?)(\d*)(?:\.(\d+))?([a-zA-Z%])")
        out, args, pos, n = [], [], 0, 0
        for m in spec.finditer(fmt):
            out.append(fmt[pos:m.start()].replace("{", "{{").replace("}", "}}"))
            pos = m.end()
            flag, larg, prec, conv = m.groups()
            if conv == "%":
                out.append("%")
                continue
            if conv not in "disfxX":
                raise self.err(fmt_node, f"string.format: %{conv} não é suportado (use %s %d %i %f %x %X %%)")
            if n >= len(arg_nodes):
                raise self.err(node, f"string.format: o formato pede mais valores do que os {len(arg_nodes)} passados")
            c, t = self.value(arg_nodes[n], ctx)
            n += 1
            alin = "<" if flag == "-" else (">" if conv == "s" or flag != "0" else "")
            zero = "0" if flag == "0" and conv != "s" else ""
            larg = larg or ""
            if conv == "s":
                args.append(self.to_text(c, t, node))
                out.append("{:" + alin + larg + (f".{prec}" if prec else "") + "}")
                continue
            if t != NUM:
                raise self.err(arg_nodes[n - 1], f"string.format: %{conv} precisa de número, não {t}")
            if conv == "f":
                args.append(f"({c})")
                out.append("{:" + alin + zero + larg + f".{prec or 6}" + "}")
            else:
                args.append(f"rt::s_int({c})")
                out.append("{:" + alin + zero + larg + ("x" if conv == "x" else "X" if conv == "X" else "") + "}")
        out.append(fmt[pos:].replace("{", "{{").replace("}", "}}"))
        if n < len(arg_nodes):
            raise self.err(node, f"string.format: {len(arg_nodes) - n} valor(es) sobrando para o formato")
        literal = rust_str("".join(out))
        if not args:
            return f"format!({literal})", STR
        temps = [ctx.fresh("a") for _ in args]
        lets = " ".join(f"let {t} = {c};" for t, c in zip(temps, args))
        return f"{{ {lets} format!({literal}, {', '.join(temps)}) }}", STR

    def signature(self, name: str) -> str:
        m = METHODS[name]
        parts = [f"{a.name}{'?' if a.default else ''}" for a in m.args]
        return f":{name}({', '.join(parts)})"

    @staticmethod
    def suggest(name: str) -> str:
        import difflib
        close = difflib.get_close_matches(name, list(METHODS) + list(STATE_METHODS), n=3)
        return f"; você quis dizer {', '.join(':' + c + '()' for c in close)}?" if close else ""

    # ------------------------------------------------------------ módulo
    def other_wrappers(self, events: set) -> list[str]:
        """Funções públicas dos scripts de item (estado por jogador) e de função (estado global)."""
        rust_in = {VEC: ("[f64; 3]", "{}"), STR: ("&str", "{}.to_string()"), ENT: ("rt::Ent", "{}"),
                   NUM: ("f64", "{}"), BOOL: ("bool", "{}")}
        out = []
        for ev in sorted(events):
            spec = self.events[ev]
            extra = spec.params[1:]
            names = [f"p{i}" for i in range(len(extra))]
            if self.script_type == "func":
                params = ["e: rt::Ent"] + [f"{n}: {'String' if t == STR else rust_in[t][0]}" for n, t in zip(names, extra)]
                args = ["e"] + names
                key = "0"
                fn = "run"
            else:
                params = ["e: EntityRef"] + [f"{n}: {rust_in[t][0]}" for n, t in zip(names, extra)]
                args = ["Some(e)"] + [rust_in[t][1].format(n) for n, t in zip(names, extra)]
                key = "e.id()"
                fn = ev  # on_use, on_break...: "use" e "break" são palavras reservadas do Rust
            ret = f" -> Option<{api.RUST_TYPE[spec.returns]}>" if spec.returns else ""
            call = f"ev_{ev}(h, &mut st, {', '.join(args)})"
            out += [f"pub fn {fn}(h: &mut dyn ServerHost, {', '.join(params)}){ret} {{",
                    f"    let mut st = STATE.take({key});",
                    "    st.age = rt::now();",
                    f"    let r = {call};" if ret else f"    {call};",
                    f"    STATE.put({key}, st);"] + (["    r"] if ret else []) + ["}"]
        return out

    def class_structs(self) -> list[str]:
        """Uma struct Rust por classe; o objeto é `rt::Obj<K_Nome>` (referência, como uma tabela do Lua)."""
        out = []
        for name, info in self.classes.items():
            out.append(f"/// class {name} (Lua 5.4 Unbreakable)")
            out.append(f"pub struct K_{name} {{")
            for f, (typ, _) in info.fields.items():
                out.append(f"    pub f_{f}: {'Option<u32>' if typ == ENT else self.rt(typ)},")
            out += ["}", "", f"impl Default for K_{name} {{", "    fn default() -> Self {", "        Self {"]
            for f, (_, init) in info.fields.items():
                out.append(f"            f_{f}: {init},")
            out += ["        }", "    }", "}", ""]
        return out

    def module_source(self, events: set) -> str:
        consts = []
        for name, (typ, lit) in sorted(self.consts.items()):
            rtype = "&str" if typ == STR else api.RUST_TYPE[typ]
            consts.append(f"const C_{name}: {rtype} = {lit};")
        fields = ["    pub age: f64,"]
        inits = ["            age: 0.0,"]
        for name, (typ, init) in self.vars.items():
            rtype = "Option<u32>" if typ == ENT else self.rt(typ)
            fields.append(f"    pub v_{name}: {rtype},")
            inits.append(f"            v_{name}: {init},")
        n = len(self.cooldowns)
        fields.append(f"    pub cd: [f64; {n}],")
        inits.append(f"            cd: [0.0; {n}],")
        kind = self.kind
        wrappers = [
            "/// Um tick do servidor: conta a idade e roda o on_tick.",
            "pub fn tick(h: &mut dyn ServerHost, e: EntityRef) {",
            "    let mut st = STATE.take(e.id());",
            "    st.age += 1.0;",
            "    ev_on_tick(h, &mut st, Some(e));" if "on_tick" in events else "",
            "    STATE.put(e.id(), st);",
            "}",
        ]
        if "on_spawn" in events:
            wrappers += ["pub fn spawn(h: &mut dyn ServerHost, e: EntityRef) {",
                         "    let mut st = STATE.take(e.id());",
                         "    ev_on_spawn(h, &mut st, Some(e));",
                         "    STATE.put(e.id(), st);", "}"]
        if "on_death" in events:
            wrappers += ["pub fn death(h: &mut dyn ServerHost, e: EntityRef, fonte: &rt::Fonte) {",
                         "    let mut st = STATE.take(e.id());",
                         "    ev_on_death(h, &mut st, Some(e), fonte);",
                         "    STATE.put(e.id(), st);", "}"]
        if "on_hurt" in events:
            wrappers += ["pub fn hurt(id: u32, dano: f64, fonte: &rt::Fonte) -> Option<f64> {",
                         "    let mut st = STATE.take(id);",
                         "    let r = ev_on_hurt(&mut st, dano, fonte);",
                         "    STATE.put(id, st);", "    r", "}"]
        if "on_attack" in events:
            wrappers += ["pub fn attack(id: u32, alvo: u32, dano: f64, tipo: &str) -> Option<f64> {",
                         "    let mut st = STATE.take(id);",
                         "    let r = ev_on_attack(&mut st, Some(alvo), dano, tipo.to_string());",
                         "    STATE.put(id, st);", "    r", "}"]
        # Eventos com mundo (ServerHost): (evento, função pública, parâmetros, argumentos do ev_).
        full_extra = {
            "on_load": ("load", "", ""),
            "on_kill": ("kill", ", vitima: u32, tipo: &str", ", Some(vitima), tipo.to_string()"),
            "on_lightning": ("lightning", "", ""),
            "on_interact": ("interact", ", item: &str, jogador: rt::Ent", ", item.to_string(), jogador"),
            "on_mount": ("mount", ", veiculo: rt::Ent, montando: bool", ", veiculo, montando"),
            "on_ridden": ("ridden", ", passageiro: rt::Ent, montando: bool", ", passageiro, montando"),
            "on_tame": ("tame", ", jogador: rt::Ent", ", jogador"),
            "on_breed": ("breed", ", parceiro: rt::Ent, filhote: rt::Ent", ", parceiro, filhote"),
            "on_projectile": ("projectile", ", projetil: rt::Ent, tipo: &str", ", projetil, tipo.to_string()"),
            "on_equip": ("equip", ", encaixe: &str, item: &str", ", encaixe.to_string(), item.to_string()"),
            "on_xp_drop": ("xp_drop", ", quantidade: f64", ", quantidade"),
            "on_teleport": ("teleport", ", de: [f64; 3], para: [f64; 3]", ", de, para"),
        }
        for ev, (fn, params, args) in full_extra.items():
            if ev not in events:
                continue
            spec = self.events[ev]
            ret = f" -> Option<{api.RUST_TYPE[spec.returns]}>" if spec.returns else ""
            call = f"ev_{ev}(h, &mut st, Some(e){args})"
            wrappers += [f"pub fn {fn}(h: &mut dyn ServerHost, e: EntityRef{params}){ret} {{",
                         "    let mut st = STATE.take(e.id());",
                         f"    let r = {call};" if ret else f"    {call};",
                         "    STATE.put(e.id(), st);"] + (["    r"] if ret else []) + ["}"]
        # Eventos só com o estado: (função pública, parâmetros, argumentos, tipo devolvido).
        light = {
            "on_heal": ("heal", "quanto: f64", "quanto", "f64"),
            "on_fall": ("fall", "distancia: f64", "distancia", "f64"),
            "on_target": ("target", "alvo: Option<u32>", "alvo", "bool"),
            "on_knockback": ("knockback", "forca: f64", "forca", "f64"),
            "on_totem": ("totem", "", "", "bool"),
            "on_drown": ("drown", "dano: f64", "dano", "f64"),
        }
        for ev, (fn, params, args, rtype) in light.items():
            if ev not in events:
                continue
            sep = ", " if params else ""
            wrappers += [f"pub fn {fn}(id: u32{sep}{params}) -> Option<{rtype}> {{",
                         "    let mut st = STATE.take(id);",
                         f"    let r = ev_{ev}(&mut st{sep}{args});",
                         "    STATE.put(id, st);", "    r", "}"]
        if self.script_type != "mob":
            wrappers = self.other_wrappers(events)
        wrappers += ["pub fn leave(id: u32) {", "    STATE.remove(id);", "}",
                     "pub fn reset() {", "    STATE.reset();", "}"]
        return "\n".join([
            f"//! Gerado pelo StarlingNative a partir de {self.path}. Edite o script, não este arquivo.",
            "#![allow(unused_mut, unused_variables, unused_assignments, unused_parens, unused_braces, unused_imports,",
            "         unreachable_code, non_snake_case, non_camel_case_types, dead_code, clippy::all)]",
            "",
            "use crate::sm_rt as rt;",
            "use mod_api::{EntityRef, ServerHost};",
            "",
            f"pub const KIND: &str = {rust_str(kind)};",
            f"const MOD_ID: &str = {rust_str(self.mod_id)};",
            *consts,
            "",
            *self.class_structs(),
            "pub struct St {",
            *fields,
            "}",
            "",
            "impl Default for St {",
            "    fn default() -> Self {",
            "        Self {",
            *inits,
            "        }",
            "    }",
            "}",
            "",
            "pub static STATE: rt::Table<St> = rt::Table::new();",
            "",
            *[w for w in wrappers if w != ""],
            "",
            *self.event_sources,
            *self.helper_sources,
        ]) + "\n"


def compile_script(path: str, source: str, mod_id: str, mob_id: str,
                   kind: str | None = None, *, events: dict | None = None, script_type: str = "mob",
                   funcs: dict | None = None, screens: list | None = None, anims: list | None = None,
                   config=None, shaders: list | None = None,
                   starcfg=None) -> tuple[ScriptResult | None, list[ScriptError]]:
    """`kind`: o tipo que o script controla (padrão `mod_id:mob_id`; um mob vanilla passa o id dele)."""
    try:
        chunk = parse(source, bool(starcfg is not None and getattr(starcfg, "unbreakable", False)))
    except ScriptError as e:
        return None, [e]
    compiler = Compiler(path, mod_id, mob_id, chunk, kind, events, script_type, funcs, screens, anims, config,
                        shaders, starcfg)
    result = compiler.compile()
    return result, compiler.errors
