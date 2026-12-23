"""Eventos e funções do script: parâmetros, tipos declarados e as funções auxiliares geradas."""
from __future__ import annotations

from .. import api
from ..api import ENT, FONTE, ID, SELF, UNIT
from ..lexer import ScriptError
from ..parser import Function
from .comum import Silent, RUST_TYPE, Var, Ctx


class Funcoes:
    """Eventos e funções do script: parâmetros, tipos declarados e as funções auxiliares geradas."""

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

    def check_uncalled(self) -> None:
        """Unbreakable: confere também as funções e métodos que nenhum evento chamou (com mundo)."""
        ctx = Ctx(full=True, returns=None, is_event=False)
        alvos = [(None, f) for n, f in self.functions.items() if n not in self.events]
        for cls, info in self.classes.items():
            alvos += [(cls, m) for m in info.methods.values()]
        for cls, f in alvos:
            try:
                types = self.declared_types(f, cls)
                if self.script_type == "lib":  # quem usa o módulo pode passar o próprio mob
                    types = [SELF if t == ENT else t for t in types]
                if any(k[0] == cls and k[1] == f.name for k in self.helpers):
                    continue
                if FONTE in types:
                    continue
                self.helper(f, types, f, ctx, cls)
            except ScriptError as e:
                if not isinstance(e, Silent):
                    self.errors.append(e)
