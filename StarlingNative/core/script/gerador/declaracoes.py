"""Topo do script: valores literais (vars, constantes) e as classes do Unbreakable."""
from __future__ import annotations

from ..api import BOOL, ENT, NUM, STR, VEC
from ..lexer import ScriptError
from ..parser import Bool, Call, Field, ListCons, Name, Nil, Num, Str, UnOp
from .listas import e_lista
from .comum import BUILTINS, TYPE_NAMES, FIELD_TYPES, ClassInfo, rust_str, rust_num


class Declaracoes:
    """Topo do script: valores literais (vars, constantes) e as classes do Unbreakable."""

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
        if isinstance(node, ListCons):
            return self.lista_literal(node)
        raise self.err(node, "valor inicial precisa ser um literal: número, texto, true/false ou uma lista deles"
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
        if not self.casa(typ, got, expr):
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
