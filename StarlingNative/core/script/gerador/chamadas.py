"""Chamadas de função: print/vec/chance..., funções do script, objetos, call(), config() e math."""
from __future__ import annotations

from ..api import BOOL, ENT, NAMESPACE, NIL, NUM, SELF, STR, UNIT, VEC, METHODS, MATH_1
from ..parser import Call, Field, Function, Method, Name, Str
from .listas import e_lista
from .comum import Ctx


class Chamadas:
    """Chamadas de função: print/vec/chance..., funções do script, objetos, call(), config() e math."""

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
        if self.e_table(node, ctx):
            return self.table(node, ctx)
        if not isinstance(f, Name):
            raise self.err(node, "só dá para chamar funções pelo nome (ou métodos com ':')")
        name = f.name
        if ctx.lookup(name) is not None:
            raise self.err(node, f"'{name}' é uma variável, não uma função")
        if name == "require":
            raise self.err(node, 'require só no topo do arquivo: local util = require("lib/util")')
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
            if e_lista(dtype):
                typ = dtype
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
