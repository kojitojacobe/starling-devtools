"""Expressões: nomes, campos, índices e operadores (not, -, #, + .., ==, and/or...)."""
from __future__ import annotations

from .. import api
from ..api import BOOL, ENT, FONTE, ID, LIST, NAMESPACE, NIL, NUM, SELF, STR, VEC, METHODS, MATH_CONST
from ..parser import BinOp, Bool, Call, Field, Index, Lambda, ListCons, Method, Name, Nil, Num, Str, UnOp
from .listas import e_lista
from .comum import POISON, Silent, rust_str, rust_num, Ctx


class Expressoes:
    """Expressões: nomes, campos, índices e operadores (not, -, #, + .., ==, and/or...)."""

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
                if var.type in (STR, LIST) or var.type in self.classes or e_lista(var.type):
                    return f"{var.rust}.clone()", var.type
                return var.rust, var.type
            if node.name in self.consts:
                typ, lit = self.consts[node.name]
                if e_lista(typ):
                    return f"c_{node.name}()", typ
                return (f"String::from(C_{node.name})" if typ == STR else f"C_{node.name}"), typ
            if node.name in ("math", "string", "table"):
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
            return self.indice(node, ctx)
        if isinstance(node, ListCons):
            return self.lista_nova(node, ctx)
        if isinstance(node, Lambda):
            raise self.err(node, "function(...) sem nome só vale dentro dos métodos de lista, como lista:map(function(x) "
                                 "return x * 2 end); para o resto, declare a função no topo do arquivo")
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
            if vtype == STR or vtype in self.classes or e_lista(vtype):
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
        if isinstance(node.obj, Name):
            var = ctx.lookup(node.obj.name)
            if var is not None and var.type in (api.UI_DATA, api.UI_PLAYER, api.FORM_VALUES):
                return self.ui_field(node, var)
        code, typ = self.value(node.obj, ctx)
        if typ in self.classes:
            ftype = self.class_field(typ, node.name, node)
            o = ctx.fresh("o")
            if ftype == ENT:
                read = f"{{ let {o} = {code}; rt::obj_get(&{o}, |x| x.f_{node.name}) }}"
                return (f"{read}.and_then(|i| h.entity(i))", ENT) if ctx.full else (read, ID)
            clone = ".clone()" if ftype == STR or e_lista(ftype) else ""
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

    def ui_field(self, node, var) -> tuple[str, str]:
        """data.chave (o [data] da interface) e player.campo (o próprio jogador) no on_draw."""
        if var.type == api.UI_PLAYER:
            if node.name not in api.UI_PLAYER_FIELDS:
                raise self.err(node, f"player.{node.name} não existe; campos: {', '.join(api.UI_PLAYER_FIELDS)}")
            return f"{var.rust}.{node.name}", NUM
        data = self.ui.data if self.ui else {}
        if var.type == api.FORM_VALUES and node.name not in data:
            raise self.err(node, f"o menu não tem um [[inputs]] com id '{node.name}' "
                                 f"(campos: {', '.join(data) or 'nenhum'})")
        if node.name not in data:
            have = ", ".join(data) or "nenhuma"
            raise self.err(node, f"'{node.name}' não foi declarado em [data] (chaves: {have})")
        typ = data[node.name][0]
        i = self.ui.keys(typ).index(node.name)
        if typ == "number":
            return f"{var.rust}.nums[{i}]", NUM
        if typ == "boolean":
            return f"{var.rust}.flags[{i}]", BOOL
        return f"{var.rust}.txts[{i}].clone()", STR

    def unop(self, node: UnOp, ctx: Ctx) -> tuple[str, str]:
        if node.op == "not":
            return f"!({self.condicao(node.operand, ctx)})", BOOL
        code, typ = self.value(node.operand, ctx)
        if node.op == "-":
            if typ == NUM:
                return f"(-({code}))", NUM
            if typ == VEC:
                return f"rt::v_mul({code}, -1.0)", VEC
            raise self.err(node, f"'-' precisa de número ou vec, não {typ}")
        if e_lista(typ):
            return f"rt::lista_len(&{code})", NUM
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
            # O que o and/or devolve depende dos tipos; o avaliador dos contratos segue esta anotação.
            if e_lista(ta) and self.casa(ta, tb, node):
                ta = tb = self.real(ta)
            self.tipo_logico[id(node)] = ("valor" if ta == tb and ta != NIL else
                                          "entidade" if op == "or" and {ta, tb} in ({ENT, NIL}, {ID, NIL}) else
                                          "booleano")
            opt = self.opcional(node.left, ctx)
            if opt is not None:
                a = self.condicao(node.left, ctx)
            if ta == BOOL and tb == BOOL:
                return f"({a} {'&&' if op == 'and' else '||'} {b})", BOOL
            if opt is not None and ta == tb:
                if op == "and":
                    raise self.err(node, "o item pode faltar na lista; confira antes com if lista[i] ~= nil then")
                x = ctx.fresh("a")
                return f"match {opt[0]} {{ Some({x}) => {x}, None => {b} }}", ta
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
            if opt is None:
                a = self.truthy(a, ta)
            return f"({a} {'&&' if op == 'and' else '||'} {self.condicao(node.right, ctx)})", BOOL
        if op in ("==", "~="):
            self.check_choice(node.left, node.right)
            neg = "!" if op == "~=" else ""
            if NIL in (ta, tb):
                other, ot = (b, tb) if ta == NIL else (a, ta)
                opt = self.opcional(node.right if ta == NIL else node.left, ctx)
                if opt is not None:
                    return f"{neg}({opt[0]}).is_none()", BOOL
                if ot == NIL:
                    return ("true" if op == "==" else "false"), BOOL
                if ot not in (ENT, ID):
                    return ("false" if op == "==" else "true"), BOOL
                return f"{neg}({other}).is_none()", BOOL
            if ta == ENT and tb == ENT:
                return f"{neg}rt::same({a}, {b})", BOOL
            if e_lista(ta) and e_lista(tb):
                if isinstance(node.left, ListCons) or isinstance(node.right, ListCons):
                    raise self.err(node, "duas listas só são iguais quando são a mesma; compare os itens "
                                         "(#t == 0 para saber se está vazia)")
                self.casa(ta, tb, node)
                return f"{neg}std::sync::Arc::ptr_eq(&{a}, &{b})", BOOL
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
