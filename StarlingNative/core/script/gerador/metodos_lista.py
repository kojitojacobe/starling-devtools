"""Métodos das listas (`t:map(f)`, `t:filter(f)`, `t:sum()`...) e as funções sem nome que eles recebem.

Uma `function(x) ... end` vira uma closure do Rust escrita no lugar: por isso enxerga as variáveis de
fora. Ela só existe como argumento destes métodos; não vai para variáveis. A lista do :nearby() também
serve: vira uma lista nova de entidades.
"""
from __future__ import annotations

import difflib

from ..api import BOOL, ENT, FONTE, ID, LIST, NIL, NUM, STR, UNIT, LIST_METHODS
from ..parser import Lambda, Method, Name
from .comum import Ctx, Silent, Var
from .listas import DE, e_lista

# Podem não ter resposta (lista vazia, nada encontrado): valem como `t[i]` no if, or e == nil.
PODE_FALTAR = ("find", "random", "min", "max")


class MetodosLista:
    """Métodos das listas e as funções sem nome."""

    def lista_metodo(self, node: Method, recv: str, tipo: str, ctx: Ctx) -> tuple[str, str]:
        nome = node.name
        if nome not in LIST_METHODS:
            perto = difflib.get_close_matches(nome, list(LIST_METHODS), n=2)
            dica = f"; você quis dizer {' ou '.join(':' + p + '()' for p in perto)}?" if perto else ""
            raise self.err(node, f"lista não tem :{nome}() (tem: {', '.join(':' + m for m in LIST_METHODS)}){dica}")
        if nome in PODE_FALTAR:
            code, item = self.lista_talvez(node, recv, tipo, ctx)
            aviso = '""' if item == ENT else self.onde(node)
            return self.valor_lido(f"rt::lista_tirar({code}, MOD_ID, {aviso})", item, ctx)
        lista, item = self.abrir(recv, tipo)
        a = ctx.fresh("a")
        ini = f"let {a} = {lista};"
        if nome in ("map", "filter", "some", "every", "sort_by"):
            f, ret, cria = self.funcao_item(node, item, ctx)
            if nome == "map":
                if ret == UNIT:
                    raise self.err(node.args[0], "a função de :map() precisa devolver o item novo (return ...)")
                if ret in (FONTE, LIST):
                    raise self.err(node.args[0], f"uma lista não guarda {self.nome_tipo(ret)}")
                fim = ".map(|e| e.id())" if ret == ENT else ""
                novo = ENT if ret == ID else ret
                return f"{{ {ini} {cria} rt::lista_map(&{a}, |x, i| {f}(x, i){fim}) }}", DE + novo
            if nome == "sort_by":
                if ret not in (NUM, STR):
                    raise self.err(node.args[0], "a função de :sort_by() precisa devolver número ou texto: o valor que "
                                                 "decide a ordem (use -valor para o maior primeiro)")
                ordem = "x.total_cmp(y)" if ret == NUM else "x.cmp(y)"
                return f"{{ {ini} {cria} rt::lista_por_chave(&{a}, |x, i| {f}(x, i), |x, y| {ordem}) }}", DE + item
            self.quer_bool(node, ret)
            rust = {"filter": "lista_filtrar", "some": "lista_algum", "every": "lista_todos"}[nome]
            return f"{{ {ini} {cria} rt::{rust}(&{a}, |x, i| {f}(x, i)) }}", DE + item if nome == "filter" else BOOL
        if nome == "reduce":
            if len(node.args) != 2:
                raise self.err(node, "use lista:reduce(function(total, item) return ... end, valor inicial)")
            inicial, tipo_ac = self.value(node.args[1], ctx)
            if tipo_ac == NIL:
                tipo_ac = ENT
            f, ret, cria = self.funcao(node, node.args[0], [(tipo_ac, False), (item, True), (NUM, False)], ctx)
            if ret == UNIT or not self.casa(tipo_ac, ret, node.args[0]):
                raise self.err(node.args[0], f"a função de :reduce() precisa devolver {self.nome_tipo(tipo_ac)}, como o "
                                             "valor inicial")
            b = ctx.fresh("a")
            return (f"{{ {ini} let {b}: {self.rt(tipo_ac)} = {inicial}; {cria} "
                    f"rt::lista_reduzir(&{a}, {b}, |t, x, i| {f}(t, x, i)) }}"), self.real(tipo_ac)
        if nome in ("contains", "position"):
            if len(node.args) != 1:
                raise self.err(node, f"use lista:{nome}(valor)")
            valor, _ = self.item_novo(item, node.args[0], ctx)
            igual = "std::sync::Arc::ptr_eq(x, y)" if item in self.classes or e_lista(item) else "x == y"
            b = ctx.fresh("a")
            code = f"{{ {ini} let {b} = {valor}; rt::lista_posicao(&{a}, &{b}, |x, y| {igual}) }}"
            return (f"({code} > 0.0)", BOOL) if nome == "contains" else (code, NUM)
        if nome == "sub":
            if not 1 <= len(node.args) <= 2:
                raise self.err(node, "use lista:sub(primeira, ultima)")
            nums = [self.value(x, ctx) for x in node.args]
            for x, (_, t) in zip(node.args, nums):
                if t != NUM:
                    raise self.err(x, "as posições de :sub() precisam ser números")
            b, c = ctx.fresh("a"), ctx.fresh("a")
            fim = nums[1][0] if len(nums) == 2 else "-1.0_f64"
            return f"{{ {ini} let {b}: f64 = {nums[0][0]}; let {c}: f64 = {fim}; rt::lista_pedaco(&{a}, {b}, {c}) }}", DE + item
        self.sem_args(node)
        if nome == "sum":
            self.so_numeros(node, item)
            return f"{{ {ini} rt::lista_soma(&{a}) }}", NUM
        rust = {"reverse": "lista_inverter", "shuffle": "lista_embaralhar", "copy": "lista_copiar"}[nome]
        return f"{{ {ini} rt::{rust}(&{a}) }}", DE + item

    def lista_talvez(self, node: Method, recv: str, tipo: str, ctx: Ctx) -> tuple[str, str]:
        """find, random, min e max como Option<item>."""
        lista, item = self.abrir(recv, tipo)
        self.tipo_item[id(node)] = item
        a = ctx.fresh("a")
        if node.name == "find":
            f, ret, cria = self.funcao_item(node, item, ctx)
            self.quer_bool(node, ret)
            return f"{{ let {a} = {lista}; {cria} rt::lista_achar(&{a}, |x, i| {f}(x, i)) }}", item
        self.sem_args(node)
        if node.name == "random":
            return f"{{ let {a} = {lista}; rt::lista_sortear(&{a}) }}", item
        self.so_numeros(node, item)
        return f"{{ let {a} = {lista}; rt::lista_extremo(&{a}, f64::{node.name}) }}", item

    # ------------------------------------------------------------ conferências
    def abrir(self, recv: str, tipo: str) -> tuple[str, str]:
        """(código da lista, tipo dos itens); a do :nearby() vira uma lista do script."""
        if tipo == LIST:
            return f"rt::lista(({recv}).into_iter().map(|e| Some(e.id())).collect::<Vec<Option<u32>>>())", ENT
        return recv, self.item_de(tipo)

    def nome_tipo(self, tipo: str) -> str:
        return self.word(tipo) if self.unbreakable else self.real(tipo)

    def sem_args(self, node: Method) -> None:
        if node.args:
            raise self.err(node, f":{node.name}() não recebe argumentos")

    def so_numeros(self, node: Method, item: str) -> None:
        if item != NUM:
            raise self.err(node, f":{node.name}() só vale em listas de números")

    def quer_bool(self, node: Method, ret: str) -> None:
        if ret != BOOL:
            raise self.err(node.args[0], f"a função de :{node.name}() precisa devolver true ou false (ex.: return x > 1)")

    # ------------------------------------------------------------ a função
    def funcao_item(self, node: Method, item: str, ctx: Ctx) -> tuple[str, str, str]:
        if len(node.args) != 1:
            raise self.err(node, f"use lista:{node.name}(function(item) return ... end)")
        return self.funcao(node, node.args[0], [(item, True), (NUM, False)], ctx)

    def funcao(self, node: Method, arg, passa: list, ctx: Ctx) -> tuple[str, str, str]:
        """A função passada a um método -> (nome da closure, tipo devolvido, código que a cria).

        `passa`: (tipo, é item da lista?) de cada parâmetro que o método entrega; item que é entidade chega
        pelo id. A função pode ter menos parâmetros.
        """
        tipos, crus, abre = [], [], []
        for k, (tipo, da_lista) in enumerate(passa):
            cru = f"c{k}_"
            crus.append(f"{cru}: {self.item_rust(tipo) if da_lista else self.rt(tipo)}")
            lido, tipo = self.valor_lido(cru, tipo, ctx) if da_lista else (cru, tipo)
            tipos.append(tipo)
            abre.append(lido)
        nome = ctx.fresh("f")
        if isinstance(arg, Name) and ctx.lookup(arg.name) is None and arg.name in self.functions \
                and arg.name not in self.events:
            fn = self.functions[arg.name]
            self.conferir_params(fn, arg, node, passa, tipos)
            usados = tipos[:len(fn.params)]
            if self.unbreakable:
                usados = [d if e_lista(d) else t for d, t in zip(self.declared_types(fn), usados)]
            rust, ret = self.helper(fn, usados, arg, ctx)
            temps = [f"p{k}_" for k in range(len(usados))]
            corpo = " ".join(f"let {t} = {v};" for t, v in zip(temps, abre))
            corpo += f" {rust}({', '.join((['h'] if ctx.full else []) + ['st'] + temps)})"
        elif isinstance(arg, Lambda):
            self.conferir_params(arg, arg, node, passa, tipos)
            corpo, ret = self.corpo_lambda(arg, tipos, abre, ctx)
        elif isinstance(arg, Name) and ctx.lookup(arg.name) is None:
            raise self.err(arg, f"função desconhecida '{arg.name}'")
        else:
            raise self.err(arg, f":{node.name}() recebe uma função: function(item) return ... end, ou o nome de uma "
                                "função do script")
        seta = f" -> {self.rt(ret)}" if ret != UNIT else ""
        return nome, ret, f"let mut {nome} = |{', '.join(crus)}|{seta} {{ {corpo} }};"

    def conferir_params(self, fn, onde, node: Method, passa: list, tipos: list) -> None:
        if len(fn.params) > len(passa):
            raise self.err(onde, f"a função de :{node.name}() recebe no máximo {len(passa)} parâmetros")
        for nome, tref, tipo in zip(fn.params, fn.param_types, tipos):
            if tref is None:
                continue  # sem tipo escrito, vale o da lista
            quer = self.type_of(tref, f"o parâmetro '{nome}'")
            if not self.fits(quer, tipo):
                raise self.err(tref, f"'{nome}' recebe {self.word(tipo)}, não {tref.name}")

    def corpo_lambda(self, fn: Lambda, tipos: list, abre: list, ctx: Ctx) -> tuple[str, str]:
        escopo = {p: Var(t, f"l_{p}") for p, t in zip(fn.params, tipos)}
        dentro = Ctx(full=ctx.full, returns=None, is_event=False, scopes=ctx.scopes + [escopo], pending=ctx.pending,
                     temp=ctx.temp)
        if fn.ret_type is not None:
            dentro.declared_ret, dentro.ret_type = True, self.type_of(fn.ret_type, "o retorno da função")
        antes = len(self.errors)
        corpo = self.block(fn.body, dentro, 2)
        ctx.temp = dentro.temp
        if len(self.errors) > antes:
            # A mesma expressão pode ser gerada duas vezes (if, or...): cada erro aparece uma só.
            vistos = {(e.line, e.col, e.message) for e in self.errors[:antes]}
            self.errors[antes:] = [e for e in self.errors[antes:] if (e.line, e.col, e.message) not in vistos]
            raise Silent(fn.line, fn.col, "")
        ret = self.tipo_lambda[id(fn)] = dentro.ret_type or UNIT
        lets = " ".join(f"let mut l_{p}: {self.rt(t)} = {v};" for p, t, v in zip(fn.params, tipos, abre))
        fim = f"        {self.rdefault(ret)}\n    " if ret != UNIT else "    "
        return f"{lets}\n{corpo}{fim}", ret
