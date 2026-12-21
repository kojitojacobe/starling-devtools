"""Funções de texto: texto:upper(), string.format(...) e afins."""
from __future__ import annotations

from ..api import NUM, STR, STR_METHODS
from ..parser import Str
from .comum import rust_str, Ctx


class Texto:
    """Funções de texto: texto:upper(), string.format(...) e afins."""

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
