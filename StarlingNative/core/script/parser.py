"""Parser do StarlingNative Script: tokens -> árvore (AST).

Subconjunto de Lua 5.4 aceito:
- topo do arquivo: `vars = { ... }`, `local NOME = literal` (constantes) e funções;
- comandos: local, atribuição, chamada, if/elseif/else, while, repeat/until,
  for numérico, for ... in ipairs(...), return, break, do ... end;
- expressões: nil, true, false, números, textos, variáveis, campos (a.b),
  índices (lista[i]), chamadas f(...) e métodos obj:metodo(...),
  operadores aritméticos, comparação, `..`, and/or/not, `#`.
Tabelas `{...}` são a declaração `vars` ou listas (`{1, 2, 3}`), sem chaves.
`local util = require("lib/util")` no topo é resolvido por modulos.py antes do gerador.

No Lua 5.4 Unbreakable (`lua = "5.4-unbreakable"` no starconfig.toml) também valem tipos
(`local x: number = 1`, `function f(a: vec): boolean`, `vars = { n: number = 0 }`) e classes
(`class Nome ... end`, com campos tipados e métodos).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from .lexer import ScriptError, Token, tokenize


# ---------------------------------------------------------------- nós

@dataclass
class Node:
    line: int
    col: int


@dataclass
class TypeRef(Node):
    name: str  # number, string, boolean, entity, vec, list, damage_source ou o nome de uma classe
    item: Optional["TypeRef"] = None  # `{number}`: o tipo dos itens da lista


@dataclass
class Nil(Node): pass


@dataclass
class Bool(Node):
    value: bool


@dataclass
class Num(Node):
    value: float


@dataclass
class Str(Node):
    value: str


@dataclass
class Name(Node):
    name: str


@dataclass
class Field(Node):
    obj: Node
    name: str


@dataclass
class Index(Node):
    obj: Node
    key: Node


@dataclass
class Call(Node):
    func: Node
    args: list


@dataclass
class Method(Node):
    obj: Node
    name: str
    args: list


@dataclass
class BinOp(Node):
    op: str
    left: Node
    right: Node


@dataclass
class UnOp(Node):
    op: str
    operand: Node


@dataclass
class TableCons(Node):
    items: list  # [(nome, expr, token, TypeRef ou None)]


@dataclass
class ListCons(Node):
    items: list  # [expr]


@dataclass
class Lambda(Node):
    """`function(x) ... end` passada a um método de lista."""
    params: list
    body: list
    param_types: list = field(default_factory=list)
    ret_type: Optional[TypeRef] = None


@dataclass
class Local(Node):
    name: str
    value: Optional[Node]
    vtype: Optional[TypeRef] = None


@dataclass
class Assign(Node):
    target: Node
    value: Node


@dataclass
class CallStat(Node):
    call: Node


@dataclass
class If(Node):
    branches: list  # [(cond, bloco)]
    orelse: Optional[list]


@dataclass
class While(Node):
    cond: Node
    body: list


@dataclass
class Repeat(Node):
    body: list
    cond: Node


@dataclass
class NumFor(Node):
    var: str
    start: Node
    stop: Node
    step: Optional[Node]
    body: list


@dataclass
class IpairsFor(Node):
    index: str
    value: str
    iterable: Node
    body: list


@dataclass
class Return(Node):
    value: Optional[Node]


@dataclass
class Break(Node): pass


@dataclass
class Do(Node):
    body: list


@dataclass
class Function(Node):
    name: str
    params: list
    body: list
    is_local: bool
    param_types: list = field(default_factory=list)  # TypeRef ou None, um por parâmetro
    ret_type: Optional[TypeRef] = None


@dataclass
class ClassDef(Node):
    name: str
    fields: list  # [(nome, TypeRef, expr, token)]
    methods: list  # [Function]


@dataclass
class Chunk:
    vars: Optional[TableCons]
    constants: list = field(default_factory=list)  # [Local]
    functions: list = field(default_factory=list)  # [Function]
    classes: list = field(default_factory=list)  # [ClassDef]


# ---------------------------------------------------------------- parser

BINARY_PRIORITY = {
    "or": (1, 1), "and": (2, 2),
    "<": (3, 3), ">": (3, 3), "<=": (3, 3), ">=": (3, 3), "~=": (3, 3), "==": (3, 3),
    "..": (9, 8),  # associa à direita
    "+": (10, 10), "-": (10, 10),
    "*": (11, 11), "/": (11, 11), "//": (11, 11), "%": (11, 11),
    "^": (14, 13),  # associa à direita
}
UNARY_PRIORITY = 12


class Parser:
    def __init__(self, tokens: list[Token], unbreakable: bool = False):
        self.tokens = tokens
        self.pos = 0
        self.unbreakable = unbreakable

    # utilidades
    @property
    def tok(self) -> Token:
        return self.tokens[self.pos]

    def peek(self, offset: int = 1) -> Token:
        return self.tokens[min(self.pos + offset, len(self.tokens) - 1)]

    def error(self, message: str, tok: Token | None = None) -> ScriptError:
        tok = tok or self.tok
        return ScriptError(tok.line, tok.col, message)

    def check(self, kind: str, value=None) -> bool:
        t = self.tok
        return t.kind == kind and (value is None or t.value == value)

    def accept(self, kind: str, value=None) -> Token | None:
        if self.check(kind, value):
            t = self.tok
            self.pos += 1
            return t
        return None

    def expect(self, kind: str, value=None, what: str | None = None) -> Token:
        t = self.accept(kind, value)
        if t is None:
            wanted = what or (f"'{value}'" if value else kind)
            raise self.error(f"esperado {wanted}, encontrado {self.describe(self.tok)}")
        return t

    @staticmethod
    def describe(t: Token) -> str:
        if t.kind == "eof":
            return "fim do arquivo"
        if t.kind == "string":
            return f"texto {t.value!r}"
        return f"'{t.value}'"

    def name(self) -> str:
        return self.expect("name", what="um nome").value

    def opt_type(self) -> TypeRef | None:
        """`: tipo` depois de um nome (só no Unbreakable)."""
        t = self.tok
        if not self.accept("symbol", ":"):
            return None
        if not self.unbreakable:
            raise self.error("tipo ': ...' só existe no Lua 5.4 Unbreakable: ponha lua = \"5.4-unbreakable\" "
                             "no starconfig.toml", t)
        return self.type_name()

    def type_name(self) -> TypeRef:
        tt = self.tok
        if self.accept("symbol", "{"):
            item = self.type_name()
            self.expect("symbol", "}", what="'}' fechando o tipo da lista, ex.: {number}")
            return TypeRef(tt.line, tt.col, "{" + item.name + "}", item)
        if tt.kind == "keyword" and tt.value == "nil":
            raise self.error("'nil' não é um tipo; uma função que não devolve nada fica sem ': tipo'", tt)
        nome = self.expect("name", what="um tipo (number, string, boolean, entity, "
                                        "vec, list, {number} ou uma classe)").value
        if self.accept("symbol", "."):  # classe de um módulo: util.Mago
            nome += "." + self.name()
        return TypeRef(tt.line, tt.col, nome)

    # topo do arquivo
    def chunk(self) -> Chunk:
        result = Chunk(vars=None)
        while not self.check("eof"):
            t = self.tok
            if t.kind == "name" and t.value == "vars" and self.peek().kind == "symbol" and self.peek().value == "=":
                if result.vars is not None:
                    raise self.error("'vars' declarado duas vezes")
                self.pos += 2
                if not self.check("symbol", "{"):
                    raise self.error("vars precisa ser uma tabela: vars = { nome = valor, ... }")
                result.vars = self.table()
            elif t.kind == "name" and t.value == "class" and self.peek().kind == "name":
                if not self.unbreakable:
                    raise self.error("'class' só existe no Lua 5.4 Unbreakable: ponha lua = \"5.4-unbreakable\" "
                                     "no starconfig.toml")
                self.pos += 1
                result.classes.append(self.classdef(t))
            elif self.accept("keyword", "function"):
                result.functions.append(self.funcbody(t, self.name(), is_local=False))
            elif self.accept("keyword", "local"):
                if self.accept("keyword", "function"):
                    result.functions.append(self.funcbody(t, self.name(), is_local=True))
                else:
                    name = self.name()
                    vtype = self.opt_type()
                    self.expect("symbol", "=", what="'=' (constantes no topo precisam de valor)")
                    result.constants.append(Local(t.line, t.col, name, self.expr(), vtype))
            else:
                if self.unbreakable:
                    raise self.error("no topo do arquivo só valem: 'vars = {...}', 'local NOME = valor', funções e "
                                     f"classes (encontrado {self.describe(t)})")
                raise self.error(
                    "no topo do arquivo só valem: 'vars = {...}', 'local NOME = valor' e funções "
                    f"(encontrado {self.describe(t)})"
                )
            self.accept("symbol", ";")
        return result

    def funcbody(self, start: Token, name: str, is_local: bool) -> Function:
        if self.check("symbol", ".") or self.check("symbol", ":"):
            if self.unbreakable:
                raise self.error("funções com '.' ou ':' no nome não são suportadas; use um nome simples "
                                 "(métodos ficam dentro de 'class Nome ... end')")
            raise self.error("funções com '.' ou ':' no nome não são suportadas; use um nome simples")
        self.expect("symbol", "(")
        params: list[str] = []
        types: list = []
        if not self.check("symbol", ")"):
            params.append(self.name())
            types.append(self.opt_type())
            while self.accept("symbol", ","):
                params.append(self.name())
                types.append(self.opt_type())
        self.expect("symbol", ")")
        ret = self.opt_type()
        body = self.block()
        self.expect("keyword", "end", what="'end' fechando a função")
        return Function(start.line, start.col, name, params, body, is_local, types, ret)

    def classdef(self, start: Token) -> ClassDef:
        name = self.name()
        fields, methods = [], []
        while not self.check("keyword", "end"):
            t = self.tok
            if self.check("eof"):
                raise self.error(f"esperado 'end' fechando a classe {name}")
            if self.accept("keyword", "function"):
                methods.append(self.funcbody(t, self.name(), is_local=False))
            elif t.kind == "name":
                self.pos += 1
                vtype = self.opt_type()
                if vtype is None:
                    raise self.error(f"campo '{t.value}' precisa de tipo: {t.value}: number = 0")
                self.expect("symbol", "=", what=f"'=' com o valor inicial de '{t.value}'")
                fields.append((t.value, vtype, self.expr(), t))
            else:
                raise self.error("dentro de 'class' só valem campos (nome: tipo = valor) e métodos (function)")
            self.accept("symbol", ";")
        self.expect("keyword", "end")
        return ClassDef(start.line, start.col, name, fields, methods)

    # blocos e comandos
    def block(self) -> list:
        stats = []
        while not (self.check("eof") or self.check("keyword", "end") or self.check("keyword", "else")
                   or self.check("keyword", "elseif") or self.check("keyword", "until")):
            if self.check("keyword", "return"):
                t = self.tok
                self.pos += 1
                value = None
                if not (self.check("eof") or self.check("keyword", "end") or self.check("keyword", "else")
                        or self.check("keyword", "elseif") or self.check("keyword", "until")
                        or self.check("symbol", ";")):
                    value = self.expr()
                    if self.check("symbol", ","):
                        raise self.error("return com vários valores não é suportado")
                self.accept("symbol", ";")
                stats.append(Return(t.line, t.col, value))
                if not (self.check("eof") or self.check("keyword", "end") or self.check("keyword", "else")
                        or self.check("keyword", "elseif") or self.check("keyword", "until")):
                    raise self.error("'return' precisa ser o último comando do bloco")
                break
            stat = self.statement()
            if stat is not None:
                stats.append(stat)
        return stats

    def statement(self):
        t = self.tok
        if self.accept("symbol", ";"):
            return None
        if self.accept("keyword", "local"):
            if self.check("keyword", "function"):
                raise self.error("funções locais só no topo do arquivo")
            name = self.name()
            vtype = self.opt_type()
            if self.check("symbol", ","):
                raise self.error("declare uma variável por 'local'")
            value = self.expr() if self.accept("symbol", "=") else None
            return Local(t.line, t.col, name, value, vtype)
        if self.accept("keyword", "if"):
            branches = []
            cond = self.expr()
            self.expect("keyword", "then")
            branches.append((cond, self.block()))
            orelse = None
            while True:
                if self.accept("keyword", "elseif"):
                    cond = self.expr()
                    self.expect("keyword", "then")
                    branches.append((cond, self.block()))
                elif self.accept("keyword", "else"):
                    orelse = self.block()
                    self.expect("keyword", "end", what="'end' fechando o if")
                    break
                else:
                    self.expect("keyword", "end", what="'end' fechando o if")
                    break
            return If(t.line, t.col, branches, orelse)
        if self.accept("keyword", "while"):
            cond = self.expr()
            self.expect("keyword", "do")
            body = self.block()
            self.expect("keyword", "end", what="'end' fechando o while")
            return While(t.line, t.col, cond, body)
        if self.accept("keyword", "repeat"):
            body = self.block()
            self.expect("keyword", "until")
            return Repeat(t.line, t.col, body, self.expr())
        if self.accept("keyword", "do"):
            body = self.block()
            self.expect("keyword", "end", what="'end' fechando o do")
            return Do(t.line, t.col, body)
        if self.accept("keyword", "for"):
            first = self.name()
            if self.accept("symbol", "="):
                start = self.expr()
                self.expect("symbol", ",")
                stop = self.expr()
                step = self.expr() if self.accept("symbol", ",") else None
                self.expect("keyword", "do")
                body = self.block()
                self.expect("keyword", "end", what="'end' fechando o for")
                return NumFor(t.line, t.col, first, start, stop, step, body)
            self.expect("symbol", ",", what="'=' ou ', valor in ipairs(...)'")
            second = self.name()
            self.expect("keyword", "in")
            it = self.tok
            call = self.expr()
            if not (isinstance(call, Call) and isinstance(call.func, Name) and call.func.name == "ipairs" and len(call.args) == 1):
                raise self.error("o for genérico só aceita 'for i, v in ipairs(lista) do'", it)
            self.expect("keyword", "do")
            body = self.block()
            self.expect("keyword", "end", what="'end' fechando o for")
            return IpairsFor(t.line, t.col, first, second, call.args[0], body)
        if self.accept("keyword", "break"):
            return Break(t.line, t.col)
        if self.check("keyword", "function"):
            raise self.error("funções só no topo do arquivo")
        expr = self.suffixed()
        if self.accept("symbol", "="):
            if not isinstance(expr, (Name, Field, Index)):
                raise self.error("só dá para atribuir a uma variável ou campo", t)
            value = self.expr()
            return Assign(t.line, t.col, expr, value)
        if self.check("symbol", ","):
            raise self.error("atribuição múltipla (a, b = ...) não é suportada")
        if not isinstance(expr, (Call, Method)):
            raise self.error("comando inválido: esperado atribuição ou chamada de função", t)
        return CallStat(t.line, t.col, expr)

    # expressões
    def expr(self, limit: int = 0) -> Node:
        t = self.tok
        if (t.kind == "keyword" and t.value == "not") or (t.kind == "symbol" and t.value in ("-", "#")):
            self.pos += 1
            operand = self.expr(UNARY_PRIORITY)
            left: Node = UnOp(t.line, t.col, t.value, operand)
        else:
            left = self.simple()
        while True:
            op_tok = self.tok
            op = op_tok.value if op_tok.kind in ("symbol", "keyword") else None
            if op not in BINARY_PRIORITY or BINARY_PRIORITY[op][0] <= limit:
                break
            self.pos += 1
            right = self.expr(BINARY_PRIORITY[op][1])
            left = BinOp(op_tok.line, op_tok.col, op, left, right)
        return left

    def simple(self) -> Node:
        t = self.tok
        if t.kind == "number":
            self.pos += 1
            return Num(t.line, t.col, t.value)
        if t.kind == "string":
            self.pos += 1
            return Str(t.line, t.col, t.value)
        if t.kind == "keyword":
            if t.value == "nil":
                self.pos += 1
                return Nil(t.line, t.col)
            if t.value in ("true", "false"):
                self.pos += 1
                return Bool(t.line, t.col, t.value == "true")
            if t.value == "function":
                self.pos += 1
                if self.tok.kind == "name":
                    raise self.error("funções com nome só no topo do arquivo; aqui use function(x) ... end")
                f = self.funcbody(t, "", is_local=True)
                return Lambda(t.line, t.col, f.params, f.body, f.param_types, f.ret_type)
        return self.suffixed()

    def primary(self) -> Node:
        t = self.tok
        if self.accept("symbol", "("):
            e = self.expr()
            self.expect("symbol", ")")
            return e
        if self.check("symbol", "{"):
            return self.listcons()
        if t.kind == "name":
            self.pos += 1
            return Name(t.line, t.col, t.value)
        raise self.error(f"expressão esperada, encontrado {self.describe(t)}")

    def suffixed(self) -> Node:
        e = self.primary()
        if isinstance(e, ListCons) and not self.check("symbol", ":"):
            return e  # {1, 2}:map(...) vale; {1, 2}[1] e {1, 2}(...) não existem
        while True:
            t = self.tok
            if self.accept("symbol", "."):
                e = Field(t.line, t.col, e, self.name())
            elif self.accept("symbol", "["):
                key = self.expr()
                self.expect("symbol", "]")
                e = Index(t.line, t.col, e, key)
            elif self.accept("symbol", ":"):
                name = self.name()
                e = Method(t.line, t.col, e, name, self.call_args())
            elif self.check("symbol", "(") or self.check("string"):
                e = Call(t.line, t.col, e, self.call_args())
            else:
                return e

    def call_args(self) -> list:
        t = self.tok
        if t.kind == "string":
            self.pos += 1
            return [Str(t.line, t.col, t.value)]
        self.expect("symbol", "(")
        args = []
        if not self.check("symbol", ")"):
            args.append(self.expr())
            while self.accept("symbol", ","):
                args.append(self.expr())
        self.expect("symbol", ")")
        return args

    def listcons(self) -> ListCons:
        t = self.expect("symbol", "{")
        items = []
        while not self.check("symbol", "}"):
            chave = self.check("symbol", "[") or self.tok.kind == "name" and self.peek().value == "=" \
                and self.peek().kind == "symbol"
            if chave:
                raise self.error("uma lista {...} só guarda itens em ordem, sem chaves: {1, 2, 3}; para juntar "
                                 "campos com nome use 'class' (Lua 5.4 Unbreakable)")
            items.append(self.expr())
            if not self.accept("symbol", ",") and not self.accept("symbol", ";"):
                break
        self.expect("symbol", "}", what="'}' fechando a lista")
        return ListCons(t.line, t.col, items)

    def table(self) -> TableCons:
        t = self.expect("symbol", "{")
        items = []
        while not self.check("symbol", "}"):
            key_tok = self.tok
            key = self.name()
            vtype = self.opt_type()
            self.expect("symbol", "=", what=f"'=' depois de '{key}' (vars = {{ nome = valor }})")
            items.append((key, self.expr(), key_tok, vtype))
            if not self.accept("symbol", ",") and not self.accept("symbol", ";"):
                break
        self.expect("symbol", "}")
        return TableCons(t.line, t.col, items)


def parse(source: str, unbreakable: bool = False) -> Chunk:
    return Parser(tokenize(source), unbreakable).chunk()
