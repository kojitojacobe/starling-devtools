"""Listas do script: `{1, 2, 3}`, `t[i]`, `t[i] = v`, `#t`, ipairs e table.insert/remove/concat/sort.

Uma lista é `rt::Lista<T>` (referência, como uma tabela do Lua). O tipo dela é "lista de número",
"lista de lista de texto"... e uma `{}` ainda sem tipo é "lista vazia#<nó>". Quando algo entra nela, o
tipo fica em `self.vazias` e o script é compilado de novo (`compile_script`), já sabendo a resposta.
O tipo antigo "lista" (api.LIST) é o que `mob:nearby()` devolve: entidades, só para leitura.
"""
from __future__ import annotations

import re

from ..api import BOOL, ENT, FONTE, ID, LIST, NIL, NUM, SELF, STR, UNIT
from ..lexer import ScriptError
from ..parser import Assign, Call, Field, Index, IpairsFor, ListCons, Method, Name
from .comum import UI_TYPES, Ctx, Silent, Var, rust_str

DE = "lista de "
VAZIA = "lista vazia#"
FUNCOES = ("insert", "remove", "concat", "sort")


def e_lista(typ: str | None) -> bool:
    return typ is not None and typ.startswith((DE, VAZIA))


class Listas:
    """Listas do script: criação, leitura, escrita, tipos e a biblioteca `table`."""

    # ------------------------------------------------------------ tipos
    def real(self, typ: str) -> str:
        """O tipo com as `{}` já descobertas no lugar."""
        while (m := re.search(VAZIA + r"(\d+)", typ)) and int(m.group(1)) in self.vazias:
            typ = typ.replace(m.group(0), DE + self.vazias[int(m.group(1))], 1)
        return typ

    def item_de(self, typ: str) -> str:
        """O tipo dos itens; de uma `{}` ainda sem tipo, desiste em silêncio (esta passada se repete)."""
        typ = self.real(typ)
        if typ.startswith(VAZIA):
            raise Silent(0, 0, "")
        return typ.removeprefix(DE)

    def descobrir(self, vazia: str, item: str, node) -> None:
        if vazia in re.findall(VAZIA + r"\d+", self.real(item)):
            raise self.err(node, "uma lista não pode guardar ela mesma")
        self.vazias[int(vazia.removeprefix(VAZIA))] = item
        self.descobriu = True

    def casa(self, quer: str, tem: str, node=None) -> bool:
        """`tem` serve onde se espera `quer`? Uma `{}` sem tipo assume o do outro lado."""
        quer, tem = self.real(quer), self.real(tem)
        if quer == tem:
            return True
        if not (e_lista(quer) and e_lista(tem)):
            return False
        if tem.startswith(VAZIA):
            if not quer.startswith(VAZIA):
                self.descobrir(tem, self.item_de(quer), node)
            return True
        if quer.startswith(VAZIA):
            self.descobrir(quer, self.item_de(tem), node)
            return True
        return self.casa(self.item_de(quer), self.item_de(tem), node)

    def item_rust(self, item: str) -> str:
        return "Option<u32>" if item == ENT else self.rt(item)

    def valor_lido(self, code: str, item: str, ctx: Ctx) -> tuple[str, str]:
        """Um item tirado da lista: a entidade é guardada pelo id."""
        if item != ENT:
            return code, item
        return (f"({code}).and_then(|i| h.entity(i))", ENT) if ctx.full else (code, ID)

    def item_novo(self, item: str | None, node, ctx: Ctx) -> tuple[str, str]:
        """(código, tipo) de um valor que vai para dentro de uma lista de `item` (None: decide agora)."""
        code, typ = self.value(node, ctx)
        if typ == NIL:
            raise self.err(node, "nil não entra numa lista; para tirar um item use table.remove(lista, posicao)")
        if typ in (FONTE, LIST) or typ in UI_TYPES:
            raise self.err(node, f"uma lista não guarda {self.word(typ) if self.unbreakable else typ}")
        if typ == ENT:
            code = f"({code}).map(|e| e.id())"
        elif typ == ID:
            typ = ENT
        if item is not None and not self.casa(item, typ, node):
            lista = DE + item
            raise self.err(node, f"esta lista é {self.word(lista) if self.unbreakable else lista}; não dá para pôr "
                                 f"{self.word(typ) if self.unbreakable else typ}")
        return code, typ

    # ------------------------------------------------------------ criar e ler
    def lista_nova(self, node: ListCons, ctx: Ctx) -> tuple[str, str]:
        if not node.items:
            self.criadas[id(node)] = node
            typ = self.real(f"{VAZIA}{id(node)}")
            return "rt::lista(Vec::new())", typ
        item, codes = None, []
        for x in node.items:
            code, typ = self.item_novo(item, x, ctx)
            item = item or typ
            codes.append(code)
        return f"rt::lista(vec![{', '.join(codes)}])", DE + item

    def lista_literal(self, node: ListCons) -> tuple[str, str]:
        """Lista do topo do arquivo (vars, constantes, campos): só literais dentro. (tipo, código)"""
        if not node.items:
            self.criadas[id(node)] = node
            return self.real(f"{VAZIA}{id(node)}"), "rt::lista(Vec::new())"
        item, codes = None, []
        for x in node.items:
            typ, code = self.literal(x, False, True)
            if item is not None and not self.casa(item, typ, x):
                lista = DE + item
                raise self.err(x, f"esta lista é {self.word(lista) if self.unbreakable else lista}; não dá para pôr "
                                  f"{self.word(typ) if self.unbreakable else typ}")
            item = item or typ
            codes.append(f"String::from({code})" if typ == STR else code)
        return DE + item, f"rt::lista(vec![{', '.join(codes)}])"

    def lista_alvo(self, node, ctx: Ctx) -> tuple[str, str]:
        """A lista que uma escrita muda: não pode ser constante nem a do nearby."""
        if isinstance(node, Name) and ctx.lookup(node.name) is None and node.name in self.consts:
            raise self.err(node, f"'{node.name}' é uma constante; copie antes (local t = {node.name}) e mude a cópia")
        code, typ = self.value(node, ctx)
        if typ == LIST:
            raise self.err(node, "a lista de :nearby() e outros métodos é só de leitura; crie uma com {} e use "
                                 "table.insert")
        if not e_lista(typ):
            raise self.err(node, f"isto precisa ser uma lista, não {self.word(typ) if self.unbreakable else typ}")
        return code, typ

    def onde(self, node) -> str:
        """Texto Rust com o lugar no script, para os avisos do log."""
        return rust_str(f"{getattr(node.line, 'arquivo', self.path)}:{node.line}")

    def indice(self, node: Index, ctx: Ctx) -> tuple[str, str]:
        lst, lt = self.value(node.obj, ctx)
        key, kt = self.value(node.key, ctx)
        if not (lt == LIST or e_lista(lt)) or kt != NUM:
            raise self.err(node, "índice só vale em lista com número: lista[1]")
        a, b = ctx.fresh("a"), ctx.fresh("a")
        if lt == LIST:
            return (f"{{ let {a} = {lst}; let {b}: f64 = {key}; "
                    f"if {b} >= 1.0 {{ {a}.get({b} as usize - 1).copied() }} else {{ None }} }}"), ENT
        item = self.item_de(lt)
        self.tipo_item[id(node)] = item
        aviso = '""' if item == ENT else self.onde(node)
        return self.valor_lido(f"{{ let {a} = {lst}; let {b}: f64 = {key}; rt::lista_ler(&{a}, {b}, MOD_ID, {aviso}) }}",
                               item, ctx)

    def opcional(self, node, ctx: Ctx) -> tuple[str, str] | None:
        """`t[i]` e `table.remove(t)` onde a falta do item importa (if, not, or, == nil): (Option<T>, tipo)."""
        if isinstance(node, Index):
            lst, lt = self.value(node.obj, ctx)
            if not e_lista(lt):
                return None
            self.expr(node, ctx)  # confere e anota o tipo
            key, _ = self.value(node.key, ctx)
            a, b = ctx.fresh("a"), ctx.fresh("a")
            code, item = f"{{ let {a} = {lst}; let {b}: f64 = {key}; rt::lista_opt(&{a}, {b}) }}", self.item_de(lt)
        elif self.e_table(node, ctx) and node.func.name == "remove":
            code, item = self.tirar(node, ctx)
        elif isinstance(node, Method) and node.name in ("find", "random", "min", "max"):
            lst, lt = self.value(node.obj, ctx)
            if lt != LIST and not e_lista(lt):
                return None
            code, item = self.lista_talvez(node, lst, lt, ctx)
        else:
            return None
        return None if item == ENT else (code, item)

    def condicao(self, node, ctx: Ctx) -> str:
        """A expressão como condição (bool do Rust)."""
        opt = self.opcional(node, ctx)
        if opt is None:
            return self.truthy(*self.value(node, ctx))
        return f"({opt[0]}).unwrap_or(false)" if opt[1] == BOOL else f"({opt[0]}).is_some()"

    # ------------------------------------------------------------ escrever e percorrer
    def mudar_item(self, s: Assign, ctx: Ctx, pad: str) -> str:
        t = s.target
        lst, lt = self.lista_alvo(t.obj, ctx)
        key, kt = self.value(t.key, ctx)
        if kt != NUM:
            raise self.err(t, "índice só vale em lista com número: lista[1]")
        code, item = self.item_novo(None, s.value, ctx)
        if not self.casa(lt, DE + item, s.value):
            self.item_novo(self.item_de(lt), s.value, ctx)  # dá o erro com os dois tipos
        a, b, c = ctx.fresh("a"), ctx.fresh("a"), ctx.fresh("a")
        return (f"{pad}{{ let {a} = {lst}; let {b}: f64 = {key}; let {c} = {code}; "
                f"rt::lista_mudar(&{a}, {b}, {c}, MOD_ID, {self.onde(t)}); }}\n")

    def percorrer(self, s: IpairsFor, code: str, typ: str, ctx: Ctx, depth: int) -> str:
        """ipairs numa lista do script: lê a lista a cada volta, como o Lua."""
        pad = "    " * depth
        item = self.item_de(typ)
        l, k, v, guard = ctx.fresh("l"), ctx.fresh("k"), ctx.fresh("v"), ctx.fresh("g")
        lido, tipo = self.valor_lido(v, item, ctx)
        ctx.loops += 1
        ctx.scopes.append({s.index: Var(NUM, f"l_{s.index}"), s.value: Var(tipo, f"l_{s.value}")})
        try:
            body = "".join(self.safe_statement(x, ctx, depth + 2) for x in s.body)
        finally:
            ctx.scopes.pop()
            ctx.loops -= 1
        return (f"{pad}{{\n{pad}    let {l} = {code};\n{pad}    let mut {k}: f64 = 0.0;\n"
                f"{pad}    let mut {guard}: u32 = 0;\n{pad}    loop {{\n{pad}        {k} += 1.0;\n"
                f"{pad}        let Some({v}) = rt::lista_opt(&{l}, {k}) else {{ break }};\n"
                f"{self.guard(guard, s, depth + 2)}"
                f"{pad}        let mut l_{s.index}: f64 = {k};\n"
                f"{pad}        let mut l_{s.value}: {self.rt(tipo)} = {lido};\n{body}{pad}    }}\n{pad}}}\n")

    # ------------------------------------------------------------ table.*
    @staticmethod
    def e_table(node, ctx: Ctx) -> bool:
        return (isinstance(node, Call) and isinstance(node.func, Field) and isinstance(node.func.obj, Name)
                and node.func.obj.name == "table" and ctx.lookup("table") is None)

    def tirar(self, node: Call, ctx: Ctx) -> tuple[str, str]:
        """table.remove como Option<T>."""
        if not 1 <= len(node.args) <= 2:
            raise self.err(node, "use table.remove(lista) ou table.remove(lista, posicao)")
        lst, lt = self.lista_alvo(node.args[0], ctx)
        item = self.item_de(lt)
        self.tipo_item[id(node)] = item
        a, b = ctx.fresh("a"), ctx.fresh("a")
        pos = "None"
        if len(node.args) == 2:
            code, typ = self.value(node.args[1], ctx)
            if typ != NUM:
                raise self.err(node.args[1], "a posição em table.remove precisa ser número")
            pos = f"Some({code})"
        return f"{{ let {a} = {lst}; let {b}: Option<f64> = {pos}; rt::lista_tirar_opt(&{a}, {b}) }}", item

    def table(self, node: Call, ctx: Ctx, usado: bool = True) -> tuple[str, str]:
        nome, args = node.func.name, node.args
        if nome not in FUNCOES:
            raise self.err(node, f"table.{nome} não existe (tem: {', '.join('table.' + f for f in FUNCOES)})")
        if nome == "remove":
            code, item = self.tirar(node, ctx)
            if not usado:
                return f"{{ let _ = {code}; }}", UNIT
            aviso = '""' if item == ENT else self.onde(node)
            return self.valor_lido(f"rt::lista_tirar({code}, MOD_ID, {aviso})", item, ctx)
        if nome == "insert":
            if not 2 <= len(args) <= 3:
                raise self.err(node, "use table.insert(lista, valor) ou table.insert(lista, posicao, valor)")
            lst, lt = self.lista_alvo(args[0], ctx)
            a, b, c = ctx.fresh("a"), ctx.fresh("a"), ctx.fresh("a")
            pos = "None"
            if len(args) == 3:
                code, typ = self.value(args[1], ctx)
                if typ != NUM:
                    raise self.err(args[1], "a posição em table.insert precisa ser número")
                pos = f"Some({code})"
            code, item = self.item_novo(None, args[-1], ctx)
            if not self.casa(lt, DE + item, args[-1]):
                self.item_novo(self.item_de(lt), args[-1], ctx)  # dá o erro com os dois tipos
            return (f"{{ let {a} = {lst}; let {b}: Option<f64> = {pos}; let {c} = {code}; "
                    f"rt::lista_por(&{a}, {b}, {c}, MOD_ID, {self.onde(node)}) }}"), UNIT
        if nome == "sort":
            if len(args) != 1:
                raise self.err(node, "use table.sort(lista): do menor ao maior; para outra ordem, use lista:sort_by(function(x) return ... end)")
            lst, lt = self.lista_alvo(args[0], ctx)
            item = self.item_de(lt)
            if item not in (NUM, STR):
                raise self.err(node, "table.sort só ordena listas de números ou de textos")
            ordem = "x.total_cmp(y)" if item == NUM else "x.cmp(y)"
            return f"rt::lista_ordenar(&{lst}, |x, y| {ordem})", UNIT
        if not 1 <= len(args) <= 2:
            raise self.err(node, 'use table.concat(lista) ou table.concat(lista, ", ")')
        lst, lt = self.value(args[0], ctx)
        if not e_lista(lt):
            raise self.err(args[0], "table.concat precisa de uma lista de números ou de textos")
        item = self.item_de(lt)
        if item not in (NUM, STR):
            raise self.err(node, "table.concat só junta listas de números ou de textos")
        sep = "String::new()"
        if len(args) == 2:
            sep, typ = self.value(args[1], ctx)
            if typ != STR:
                raise self.err(args[1], "o separador de table.concat precisa ser texto")
        a, b = ctx.fresh("a"), ctx.fresh("a")
        texto = "rt::fmt_num(*x)" if item == NUM else "x.clone()"
        return f"{{ let {a} = {lst}; let {b}: String = {sep}; rt::lista_juntar(&{a}, &{b}, |x| {texto}) }}", STR

    def conferir_vazias(self) -> None:
        """No fim: toda `{}` precisa ter ganhado um tipo."""
        for chave, node in self.criadas.items():
            if chave not in self.vazias:
                self.errors.append(ScriptError(node.line, node.col, "não dá para saber o que esta lista guarda: "
                                                                    "nada entra nela neste script; ponha um item com "
                                                                    "table.insert(lista, valor) ou comece com um: {0}"))

    def mostrar(self, mensagem: str) -> str:
        """A mensagem como o usuário escreve as coisas: sem os nomes internos de módulo e de lista."""
        mensagem = re.sub(VAZIA + r"\d+", "lista vazia", mensagem)
        for interno in sorted(self.nomes, key=len, reverse=True):
            mensagem = re.sub(rf"\b{interno}\b", self.nomes[interno], mensagem)
        return mensagem
