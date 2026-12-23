"""`local util = require("lib/util")`: junta os módulos de behavior/scripts/lib/ ao script que os pede.

Tudo acontece na compilação e antes do gerador, que só vê um script: as funções, constantes e classes
do módulo entram com um nome interno (`util__dobro`), e `util.dobro` no script vira esse nome.
`ScriptError.line` de um módulo é uma `Linha`, que sabe de que arquivo veio.
"""
from __future__ import annotations

import re
from dataclasses import fields, is_dataclass

from .lexer import ScriptError, tokenize
from .parser import (Assign, Call, Chunk, Field, Function, IpairsFor, Lambda, Local, Name, Node, NumFor, Parser, Repeat,
                     Str, TypeRef)

PASTA = "behavior/scripts/"
CAMINHO = re.compile(r"lib(/[a-z0-9_]+)+")


class Linha(int):
    """Número de linha que lembra o arquivo do módulo."""

    arquivo = ""


def _linha(n: int, arquivo: str) -> Linha:
    linha = Linha(n)
    linha.arquivo = arquivo
    return linha


def ler(fonte: str, arquivo: str | None, unbreakable: bool) -> Chunk:
    """A árvore de um script; com `arquivo`, os erros apontam para ele."""
    try:
        tokens = tokenize(fonte)
        if arquivo:
            for t in tokens:
                t.line = _linha(t.line, arquivo)
        return Parser(tokens, unbreakable).chunk()
    except ScriptError as e:
        if arquivo:
            e.line = _linha(e.line, arquivo)
        raise


def pedido(no) -> bool:
    return isinstance(no, Call) and isinstance(no.func, Name) and no.func.name == "require"


class Ligador:
    def __init__(self, arquivos: dict, unbreakable: bool):
        self.arquivos = arquivos
        self.unbreakable = unbreakable
        self.usados: set[str] = set()  # arquivos de módulo que entraram
        self.nomes: dict[str, str] = {}  # nome interno -> como se escreve (util.dobro)
        self.exporta: dict[str, dict[str, str]] = {}  # módulo -> {nome: nome interno}
        self.fila: list[str] = []  # módulos sendo lidos, para achar os que se pedem em círculo
        self.juntos = Chunk(vars=None)

    def ligar(self, chunk: Chunk, modulo: str | None = None) -> Chunk:
        """O script pronto para o gerador. `modulo`: o caminho (lib/util), quando ele mesmo é um módulo."""
        if modulo:
            self.fila.append(modulo)
            self.conferir(chunk)
        self.resolver(chunk, {})
        chunk.constants = self.juntos.constants + chunk.constants
        chunk.functions = self.juntos.functions + chunk.functions
        chunk.classes = self.juntos.classes + chunk.classes
        return chunk

    @staticmethod
    def conferir(chunk: Chunk) -> None:
        if chunk.vars is not None:
            raise ScriptError(chunk.vars.line, chunk.vars.col, "um módulo não tem 'vars': cada script guarda as suas; "
                                                               "receba o valor como parâmetro e devolva o novo")
        for f in chunk.functions:
            if f.name.startswith("on_") or f.name == "run":
                raise ScriptError(f.line, f.col, f"'{f.name}' é um evento, e um módulo não tem eventos; dê outro nome "
                                                 "à função e chame-a no evento do script")

    def carregar(self, no: Call) -> str:
        """Lê o módulo de um require (uma vez só) e devolve o caminho dele."""
        if len(no.args) != 1 or not isinstance(no.args[0], Str) or not CAMINHO.fullmatch(no.args[0].value):
            raise ScriptError(no.line, no.col, 'use require("lib/nome"), com o caminho entre aspas e sem .lua; os '
                                               "módulos ficam em behavior/scripts/lib/ (letras minúsculas, números e _)")
        modulo = no.args[0].value
        arquivo = f"{PASTA}{modulo}.lua"
        if modulo in self.fila:
            raise ScriptError(no.line, no.col, "módulos que se pedem em círculo: "
                                               f"{' -> '.join(self.fila[self.fila.index(modulo):] + [modulo])}")
        if modulo in self.exporta:
            return modulo
        if arquivo not in self.arquivos:
            tem = ", ".join(sorted(p[len(PASTA):-4] for p in self.arquivos
                                   if p.startswith(PASTA + "lib/") and p.endswith(".lua"))) or "nenhum"
            raise ScriptError(no.line, no.col, f"o módulo {arquivo} não existe (módulos: {tem})")
        self.usados.add(arquivo)
        try:
            fonte = self.arquivos[arquivo].decode("utf-8")
        except UnicodeDecodeError:
            raise ScriptError(no.line, no.col, f"{arquivo} precisa estar em UTF-8")
        chunk = ler(fonte, arquivo, self.unbreakable)
        self.conferir(chunk)
        self.fila.append(modulo)
        prefixo = modulo.removeprefix("lib/").replace("/", "__") + "__"
        curto = modulo.rsplit("/", 1)[-1]
        proprios = {}
        for d in [c for c in chunk.constants if not pedido(c.value)] + chunk.functions + chunk.classes:
            proprios[d.name] = prefixo + d.name
            self.nomes[prefixo + d.name] = f"{curto}.{d.name}"
        self.resolver(chunk, proprios)
        self.fila.pop()
        self.exporta[modulo] = proprios
        self.juntos.constants += chunk.constants
        self.juntos.functions += chunk.functions
        self.juntos.classes += chunk.classes
        return modulo

    def resolver(self, chunk: Chunk, proprios: dict[str, str]) -> None:
        """Tira os require do chunk e troca os nomes: os do próprio módulo e os `util.nome`."""
        apelidos: dict[str, str] = {}
        ficam = []
        donos = {d.name for d in chunk.functions + chunk.classes}
        for c in chunk.constants:
            if not pedido(c.value):
                ficam.append(c)
                donos.add(c.name)
                continue
            if c.vtype is not None:
                raise ScriptError(c.vtype.line, c.vtype.col, "um módulo não leva tipo: local util = require(\"lib/util\")")
            if c.name in apelidos:
                raise ScriptError(c.line, c.col, f"'{c.name}' já é o nome de outro módulo neste arquivo")
            apelidos[c.name] = self.carregar(c.value)
        for c in chunk.constants:
            if pedido(c.value) and c.name in donos:
                raise ScriptError(c.line, c.col, f"'{c.name}' é o nome de um módulo e de outra coisa neste arquivo; "
                                                 "troque um dos dois")
        chunk.constants = ficam
        if not apelidos and not proprios:
            return
        troca = Troca(self, apelidos, proprios)
        for d in chunk.constants:
            troca.no(d.value, [])
            troca.no(d.vtype, [])
            d.name = proprios.get(d.name, d.name)
        if chunk.vars is not None:
            for _, valor, _, tipo in chunk.vars.items:
                troca.no(valor, [])
                troca.no(tipo, [])
        for f in chunk.functions:
            troca.funcao(f)
            f.name = proprios.get(f.name, f.name)
        for c in chunk.classes:
            for _, tipo, valor, _ in c.fields:
                troca.no(tipo, [])
                troca.no(valor, [])
            for m in c.methods:
                troca.funcao(m)
            c.name = proprios.get(c.name, c.name)


class Troca:
    """Percorre a árvore com os escopos (uma variável local esconde o nome do topo) e troca os nomes."""

    def __init__(self, ligador: Ligador, apelidos: dict[str, str], proprios: dict[str, str]):
        self.l = ligador
        self.apelidos = apelidos
        self.proprios = proprios

    def membro(self, no, apelido: str, nome: str) -> str:
        tem = self.l.exporta[self.apelidos[apelido]]
        if nome not in tem:
            raise ScriptError(no.line, no.col, f"{apelido}.{nome} não existe em {self.apelidos[apelido]}.lua "
                                               f"(tem: {', '.join(tem) or 'nada'})")
        return tem[nome]

    def funcao(self, f: Function) -> None:
        for t in [*f.param_types, f.ret_type]:
            self.no(t, [])
        self.bloco(f.body, [set(f.params)])

    def bloco(self, comandos: list, escopos: list, novo: set | None = None) -> None:
        escopos = escopos + [set() if novo is None else novo]
        for s in comandos:
            self.no(s, escopos)

    def no(self, n, escopos: list) -> None:
        if isinstance(n, (list, tuple)):  # listas de expressões e os ramos do if: [(condição, bloco)]
            for x in n:
                if isinstance(x, list):
                    self.bloco(x, escopos)
                else:
                    self.no(x, escopos)
            return
        if not (isinstance(n, Node) and is_dataclass(n)):
            return
        local = lambda nome: any(nome in e for e in escopos)  # noqa: E731
        if isinstance(n, TypeRef):
            self.tipo(n)
        elif isinstance(n, Name):
            if local(n.name):
                return
            if n.name in self.apelidos:
                raise ScriptError(n.line, n.col, f"'{n.name}' é um módulo, não um valor; use {n.name}.nome")
            n.name = self.proprios.get(n.name, n.name)
        elif isinstance(n, Field) and isinstance(n.obj, Name) and n.obj.name in self.apelidos and not local(n.obj.name):
            nome = self.membro(n, n.obj.name, n.name)
            # O nó Field vira Name no lugar, para quem já aponta para ele.
            n.__class__, n.__dict__ = Name, {"line": n.line, "col": n.col, "name": nome}
        elif isinstance(n, Local):
            self.no(n.value, escopos)
            self.no(n.vtype, escopos)
            escopos[-1].add(n.name)
        elif isinstance(n, Assign):
            self.no(n.value, escopos)
            self.no(n.target, escopos)
        elif isinstance(n, Lambda):
            for t in [*n.param_types, n.ret_type]:
                self.no(t, [])
            self.bloco(n.body, escopos, set(n.params))
        elif isinstance(n, NumFor):
            for x in (n.start, n.stop, n.step):
                self.no(x, escopos)
            self.bloco(n.body, escopos, {n.var})
        elif isinstance(n, IpairsFor):
            self.no(n.iterable, escopos)
            self.bloco(n.body, escopos, {n.index, n.value})
        elif isinstance(n, Repeat):  # o until enxerga as variáveis do corpo
            dentro = escopos + [set()]
            for s in n.body:
                self.no(s, dentro)
            self.no(n.cond, dentro)
        else:
            for f in fields(n):
                v = getattr(n, f.name)
                if f.name in ("body", "orelse") and v is not None:
                    self.bloco(v, escopos)
                else:
                    self.no(v, escopos)

    def tipo(self, t: TypeRef) -> None:
        if t.item is not None:
            self.tipo(t.item)
            t.name = "{" + t.item.name + "}"
        elif "." in t.name:
            apelido, nome = t.name.split(".", 1)
            if apelido not in self.apelidos:
                raise ScriptError(t.line, t.col, f"tipo desconhecido '{t.name}': '{apelido}' não é um módulo deste arquivo")
            t.name = self.membro(t, apelido, nome)
        else:
            t.name = self.proprios.get(t.name, t.name)
