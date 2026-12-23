"""Comandos (local, if, while, for, return, atribuição) e as mob.vars."""
from __future__ import annotations

from ..api import ENT, FONTE, ID, LIST, NIL, NUM, SELF, UNIT, VEC
from ..lexer import ScriptError
from ..parser import Assign, Break, CallStat, Do, Field, If, Index, IpairsFor, Local, Name, Nil, NumFor, Repeat, Return, While
from .listas import e_lista
from .comum import POISON, Silent, LOOP_LIMIT, rust_str, Var, Ctx


class Comandos:
    """Comandos (local, if, while, for, return, atribuição) e as mob.vars."""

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
            if self.e_table(s.call, ctx):
                return f"{pad}{self.table(s.call, ctx, usado=False)[0]};\n"
            code, typ = self.expr(s.call, ctx)
            if typ == SELF:
                code = code or "()"
            return f"{pad}let _ = {code};\n" if typ != UNIT else f"{pad}{code};\n"
        if isinstance(s, If):
            out = []
            for i, (cond, body) in enumerate(s.branches):
                c = self.condicao(cond, ctx)
                kw = "if" if i == 0 else " else if"
                out.append(f"{pad if i == 0 else ''}{kw} {c} {{\n{self.block(body, ctx, depth + 1)}{pad}}}")
            if s.orelse is not None:
                out.append(f" else {{\n{self.block(s.orelse, ctx, depth + 1)}{pad}}}")
            return "".join(out) + "\n"
        if isinstance(s, While):
            c = self.condicao(s.cond, ctx)
            guard = ctx.fresh("g")
            ctx.loops += 1
            body = self.block(s.body, ctx, depth + 1)
            ctx.loops -= 1
            return (f"{pad}let mut {guard}: u32 = 0;\n{pad}while {c} {{\n"
                    f"{self.guard(guard, s, depth + 1)}{body}{pad}}}\n")
        if isinstance(s, Repeat):
            guard = ctx.fresh("g")
            ctx.loops += 1
            ctx.scopes.append({})
            try:
                body = "".join(self.safe_statement(x, ctx, depth + 1) for x in s.body)
                c = self.condicao(s.cond, ctx)
            finally:
                ctx.scopes.pop()
                ctx.loops -= 1
            return (f"{pad}let mut {guard}: u32 = 0;\n{pad}loop {{\n{self.guard(guard, s, depth + 1)}{body}"
                    f"{pad}    if {c} {{ break; }}\n{pad}}}\n")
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
            if e_lista(typ):
                return self.percorrer(s, code, typ, ctx, depth)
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
        msg = rust_str(f"{getattr(node.line, 'arquivo', self.path)}:{node.line}: laço passou de {LOOP_LIMIT} voltas num tick; parado")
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
            if not self.casa(ctx.ret_type, typ, s):
                raise self.err(s, f"a função devolve {self.word(ctx.ret_type)} (declarado), não {self.word(typ)}")
            return f"{pad}return {code};\n"
        if ctx.ret_type is None:
            ctx.ret_type = typ
        elif not self.casa(ctx.ret_type, typ, s):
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
            if not self.casa(var.type, typ, s):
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
                if not self.casa(vtype, typ, s):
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
        return self.mudar_item(s, ctx, pad)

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
        elif not self.casa(ftype, typ, s):
            raise self.err(s, f"{cls}.{name} guarda {self.word(ftype)}, não {self.word(typ)}")
        else:
            val = a
        return f"{pad}{{ let {o} = {ocode}; let {a} = {code}; rt::obj_set(&{o}, |x| x.f_{name} = {val}); }}\n"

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
