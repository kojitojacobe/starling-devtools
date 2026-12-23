"""Roda funções de um script já conferido, no computador, com as mesmas contas do Rust gerado.

Serve só para os contratos (`.target`): nada daqui vai para o .smod. Cada operação copia o que o
gerador escreve (`gerador/`) e o que `runtime.rs` faz, inclusive onde isso é diferente do Lua
(tonumber devolve 0, `and`/`or` de tipos diferentes viram booleano, laços param em LOOP_LIMIT).
`testes/checar_contratos.py` compara os dois lados.

Valores: float, str, bool, tupla de 3 floats (vec), Objeto (classe e fonte de dano), Bicho ou None
(entity), Lista (as do script) e list de Bicho (:nearby). O que as entidades respondem fica em mundo.py.
"""
from __future__ import annotations

import math
import random
import re
from decimal import Decimal

from ..api import ENT
from ..gerador.comum import LOOP_LIMIT
from ..gerador.listas import e_lista
from ..parser import (Assign, BinOp, Bool, Break, Call, CallStat, Do, Field, If, Index, IpairsFor, Lambda, ListCons, Local, Method,
                      Name,
                      Nil, Num, NumFor, Repeat, Return, Str, UnOp, While)
from .mundo import Bicho, Mundo

NAN, INF = float("nan"), float("inf")
ESPACOS = "\t\n\x0b\x0c\r \x85\xa0\u1680\u2028\u2029\u202f\u205f\u3000" + "".join(map(chr, range(0x2000, 0x200B)))
PASSOS_POR_CHAMADA = 250_000


class Pesado(Exception):
    """A função passou de PASSOS_POR_CHAMADA comandos numa chamada só."""


class Objeto:
    __slots__ = ("classe", "campos")

    def __init__(self, classe: str, campos: dict):
        self.classe = classe
        self.campos = campos


class Lista(list):
    """Uma lista do script: quem recebe a lista recebe a mesma. Só é igual a ela mesma."""


def copia(v):
    return Lista(map(copia, v)) if isinstance(v, Lista) else v


# ---------------------------------------------------------------- contas (f64 do Rust)

def dividir(a: float, b: float) -> float:
    if b == 0.0:
        if a == 0.0 or a != a:
            return NAN
        return math.copysign(INF, a) * math.copysign(1.0, b)
    return a / b


def potencia(a: float, b: float) -> float:
    try:
        return math.pow(a, b)
    except OverflowError:
        return -INF if a < 0 and b % 2 == 1 else INF
    except ValueError:
        if a == 0.0:  # 0 ^ negativo
            return -INF if math.copysign(1.0, a) < 0 and b % 2 == 1 else INF
        return NAN  # negativo ^ quebrado


def _inteiro(f):
    def conta(x: float) -> float:
        return math.copysign(float(f(x)), x) if f(x) == 0 else float(f(x))
    return lambda x: conta(x) if math.isfinite(x) else x


def _tenta(f, fora=lambda x: NAN):
    def conta(x: float) -> float:
        try:
            return f(x)
        except (ValueError, OverflowError):
            return fora(x)
    return conta


piso = _inteiro(math.floor)
MATH = {
    "floor": piso, "ceil": _inteiro(math.ceil), "abs": abs, "sqrt": _tenta(math.sqrt),
    "sin": _tenta(math.sin), "cos": _tenta(math.cos), "tan": _tenta(math.tan),
    "exp": _tenta(math.exp, lambda x: INF), "log": _tenta(math.log, lambda x: -INF if x == 0.0 else NAN),
}


def resto(a: float, b: float) -> float:
    return a - piso(dividir(a, b)) * b


def menor(a: float, b: float) -> float:
    return b if a != a else a if b != b else min(a, b)


def maior(a: float, b: float) -> float:
    return b if a != a else a if b != b else max(a, b)


def para_i64(n: float) -> int:
    if n != n:
        return 0
    if math.isinf(n):
        return 2**63 - 1 if n > 0 else -2**63
    return max(-2**63, min(2**63 - 1, math.trunc(n)))


def vezes(v: tuple, k: float) -> tuple:
    return (v[0] * k, v[1] * k, v[2] * k)


def tamanho(v: tuple) -> float:
    return math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])


def unitario(v: tuple) -> tuple:
    t = tamanho(v)
    return (0.0, 0.0, 0.0) if t < 1e-9 else vezes(v, dividir(1.0, t))


# ---------------------------------------------------------------- textos

def texto_num(n: float) -> str:
    if n != n:
        return "NaN"
    if math.isinf(n):
        return "inf" if n > 0 else "-inf"
    if n == math.trunc(n) and abs(n) < 1e15:
        return str(int(n))
    t = format(Decimal(repr(n)), "f")
    return t[:-2] if t.endswith(".0") else t


def texto(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float):
        return texto_num(v)
    if isinstance(v, tuple):
        return "vec(" + ", ".join(map(texto_num, v)) + ")"
    if isinstance(v, Objeto):
        return v.classe
    if isinstance(v, Bicho):
        return "entidade"
    if isinstance(v, list):
        return f"lista({len(v)})"
    return "nil" if v is None else v


def _posicao(i: float, n: int, fim: bool) -> int:
    k = para_i64(math.floor(i) if math.isfinite(i) else i)
    k = n + k + 1 if k < 0 else 1 if k == 0 and not fim else k
    return max(0, min(n, k))


def pedaco(s: str, i: float, j: float) -> str:
    a, b = max(1, _posicao(i, len(s), False)), _posicao(j, len(s), True)
    return s[a - 1:b] if a <= b else ""


def repetir(s: str, n: float, sep: str) -> str:
    vezes_ = int(min(math.floor(n), 100_000)) if math.isfinite(n) and n >= 1.0 else 0
    return sep.join([s] * vezes_)


def posicao(s: str, parte: str, de: float) -> float:
    a = max(1, _posicao(de, len(s), False))
    b = s[a - 1:].find(parte)
    return float(a + b) if b >= 0 else 0.0


def numero(s: str) -> float | None:
    t = s.strip(ESPACOS)
    neg = t.startswith("-")
    corpo = t[1:] if t[:1] in ("-", "+") else t
    if corpo[:2] in ("0x", "0X"):
        if not re.fullmatch(r"[+-]?[0-9a-fA-F]+", corpo[2:]):
            return None
        i = int(corpo[2:], 16)
        if not -2**63 <= i < 2**63:
            return None
        v = float(i)
    else:
        if not re.fullmatch(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?", corpo, re.ASCII):
            return None
        v = float(corpo)
    return -v if neg else v


def formatar(fmt: str, valores: list) -> str:
    """string.format com as mesmas regras de gerador/texto.py."""
    fila = iter(valores)

    def troca(m: re.Match) -> str:
        flag, larg, prec, conv = m.groups()
        if conv == "%":
            return "%"
        v = next(fila)
        if conv == "s":
            t = texto(v)
            t = t[:int(prec)] if prec else t
        elif conv == "f":
            t = format(v, f".{prec or 6}f") if math.isfinite(v) else texto_num(v)
        else:
            i = para_i64(v)
            t = str(i) if conv in "di" else format(i & (2**64 - 1), conv)
        larg = int(larg or 0)
        if flag == "-":
            return t.ljust(larg)
        if flag == "0" and conv != "s" and not (conv == "f" and not math.isfinite(v)):
            return t.zfill(larg)
        return t.rjust(larg)
    return re.sub(r"%([-0]?)(\d*)(?:\.(\d+))?([a-zA-Z%])", troca, fmt)


TEXTO = {
    "len": lambda s: float(len(s)), "upper": lambda s: s.upper(), "lower": lambda s: s.lower(),
    "reverse": lambda s: s[::-1], "sub": lambda s, i, j=-1.0: pedaco(s, i, j),
    "rep": lambda s, n, sep="": repetir(s, n, sep), "gsub": lambda s, a, b: s.replace(a, b),
    "replace": lambda s, a, b: s.replace(a, b), "contains": lambda s, p: p in s,
    "starts_with": lambda s, p: s.startswith(p), "ends_with": lambda s, p: s.endswith(p),
    "position": lambda s, p, de=1.0: posicao(s, p, de), "trim": lambda s: s.strip(ESPACOS),
    "is_number": lambda s: numero(s) is not None,
}
VETOR = {"length": tamanho, "normalize": unitario}
PADRAO = {"number": 0.0, "string": "", "boolean": False, "vec": (0.0, 0.0, 0.0), "entity": None}


def verdade(v) -> bool:
    """Como no Lua: só nil e false são falsos."""
    return v is not None and v is not False


def iguais(a, b) -> bool:
    if isinstance(a, (Objeto, Bicho, Lista)) or isinstance(b, (Objeto, Bicho, Lista)):
        return a is b
    if type(a) is not type(b):
        return False
    return all(x == y for x, y in zip(a, b)) if isinstance(a, tuple) else a == b


def ordem(v):
    """A chave de ordenação igual ao total_cmp do Rust (NaN no fim, -0 antes de 0)."""
    return (v != v, v, math.copysign(1.0, v)) if isinstance(v, float) else v


def posicao_na_lista(i: float) -> int | None:
    return int(i) - 1 if 1.0 <= i < 1e9 and i == int(i) else None


# ---------------------------------------------------------------- avaliador

PARAR = object()  # `break`


class Avaliador:
    """Roda funções do script de um `Compiler` que terminou sem erros."""

    def __init__(self, compiler):
        self.c = compiler
        self.mundo = Mundo()
        self.sorte = random.Random(0)
        self.usou_sorte = False
        self.passos = 0  # comandos desta chamada
        self.total = 0  # comandos desde o começo
        self.folga: float | None = None  # nas condições do contrato, a tolerância de arredondamento
        self.consts = {k.name: self.expr(k.value, []) for k in compiler.chunk.constants}

    def comecar(self, semente: int) -> None:
        self.sorte = random.Random(semente)
        self.passos = 0

    def passo(self) -> None:
        self.passos += 1
        self.total += 1
        if self.passos > PASSOS_POR_CHAMADA:
            raise Pesado

    # funções e classes
    def novo(self, classe: str) -> Objeto:
        campos = self.c.classes[classe].node.fields
        return Objeto(classe, {nome: self.expr(valor, []) for nome, _, valor, _ in campos})

    def chamar(self, f, args: list):
        self.passo()
        folga, self.folga = self.folga, None
        try:
            r = self.bloco(f.body, [dict(zip(f.params, args))])
        finally:
            self.folga = folga
        if isinstance(r, tuple) and r[1] is not PARAR:
            return r[1]
        if f.ret_type is None or f.name in self.c.events:
            return None  # um evento que não devolve nada deixa o jogo como estava
        nome = f.ret_type.name
        if f.ret_type.item is not None:
            return Lista()
        return self.novo(nome) if nome in self.c.classes else PADRAO[nome]

    # comandos: devolvem None (segue), PARAR (break) ou ("return", valor)
    def bloco(self, comandos: list, env: list, escopo: dict | None = None):
        env.append({} if escopo is None else escopo)
        try:
            for s in comandos:
                r = self.comando(s, env)
                if r is not None:
                    return r
        finally:
            env.pop()
        return None

    def comando(self, s, env: list):
        self.passo()
        if isinstance(s, Local):
            env[-1][s.name] = self.expr(s.value, env)
        elif isinstance(s, Assign):
            self.atribuir(s, env)
        elif isinstance(s, CallStat):
            self.expr(s.call, env)
        elif isinstance(s, Return):
            if s.value is None:
                return ("return", PARAR)  # quem chamou devolve o valor padrão
            return ("return", self.expr(s.value, env))
        elif isinstance(s, If):
            for cond, corpo in s.branches:
                if self.condicao(cond, env):
                    return self.bloco(corpo, env)
            if s.orelse is not None:
                return self.bloco(s.orelse, env)
        elif isinstance(s, Do):
            return self.bloco(s.body, env)
        elif isinstance(s, Break):
            return PARAR
        elif isinstance(s, While):
            voltas = 0
            while self.condicao(s.cond, env):
                voltas += 1
                if voltas > LOOP_LIMIT:
                    break
                r = self.bloco(s.body, env)
                if r is PARAR:
                    break
                if r is not None:
                    return r
        elif isinstance(s, Repeat):
            for _ in range(LOOP_LIMIT):
                self.passo()
                env.append({})  # a condição do until enxerga as variáveis do corpo
                try:
                    r = None
                    for x in s.body:
                        r = self.comando(x, env)
                        if r is not None:
                            break
                    if r is None and self.condicao(s.cond, env):
                        r = PARAR
                finally:
                    env.pop()
                if r is PARAR:
                    break
                if r is not None:
                    return r
        elif isinstance(s, NumFor):
            i, fim = self.expr(s.start, env), self.expr(s.stop, env)
            inc = self.expr(s.step, env) if s.step else 1.0
            voltas = 0
            while (inc > 0.0 and i <= fim) or (inc < 0.0 and i >= fim):
                voltas += 1
                if voltas > LOOP_LIMIT:
                    break
                atual, i = i, i + inc
                self.passo()
                r = self.bloco(s.body, env, {s.var: atual})
                if r is PARAR:
                    break
                if r is not None:
                    return r
        elif isinstance(s, IpairsFor):
            itens = self.expr(s.iterable, env)
            # A lista do script é lida a cada volta (pode mudar no meio); a do :nearby() é fixa.
            for k, bicho in enumerate(itens if isinstance(itens, Lista) else list(itens)):
                if k >= LOOP_LIMIT:
                    break
                self.passo()
                r = self.bloco(s.body, env, {s.index: float(k + 1), s.value: bicho})
                if r is PARAR:
                    break
                if r is not None:
                    return r
        else:
            raise TypeError(type(s).__name__)
        return None

    def atribuir(self, s: Assign, env: list) -> None:
        t = s.target
        if isinstance(t, Name):
            valor = self.expr(s.value, env)
            next(e for e in reversed(env) if t.name in e)[t.name] = valor
            return
        if isinstance(t, Index):
            lista, i, valor = self.expr(t.obj, env), self.expr(t.key, env), self.expr(s.value, env)
            k = posicao_na_lista(i)
            if k is not None and k < len(lista):
                lista[k] = valor
            elif k == len(lista):
                lista.append(valor)
            return
        if isinstance(t.obj, Name) and isinstance(self.expr(t.obj, env), tuple):
            valor = self.expr(s.value, env)
            escopo = next(e for e in reversed(env) if t.obj.name in e)
            v = list(escopo[t.obj.name])
            v["xyz".index(t.name)] = valor
            escopo[t.obj.name] = tuple(v)
            return
        self.campos(t.obj, env)[t.name] = self.expr(s.value, env)

    def campos(self, no, env: list) -> dict:
        """Onde ficam os campos de `no`: um objeto de classe, a fonte de dano ou `mob.vars`."""
        if isinstance(no, Field) and no.name == "vars":
            dono = self.expr(no.obj, env)
            if isinstance(dono, Bicho):
                return dono.vars
        return self.expr(no, env).campos

    # expressões
    def expr(self, n, env: list):
        if isinstance(n, (Num, Str, Bool)):
            return n.value
        if isinstance(n, Nil):
            return None
        if isinstance(n, Name):
            for e in reversed(env):
                if n.name in e:
                    return e[n.name]
            return copia(self.consts[n.name])
        if isinstance(n, ListCons):
            return Lista(self.expr(x, env) for x in n.items)
        if isinstance(n, BinOp):
            return self.binop(n, env)
        if isinstance(n, UnOp):
            if n.op == "not":
                return not self.condicao(n.operand, env)
            v = self.expr(n.operand, env)
            if n.op == "#":
                return float(len(v))
            return vezes(v, -1.0) if isinstance(v, tuple) else -v
        if isinstance(n, Field):
            if self.modulo(n.obj, "math", env):
                return math.pi if n.name == "pi" else INF
            if isinstance(n.obj, Field) and n.obj.name == "vars":
                return self.campos(n.obj, env)[n.name]
            v = self.expr(n.obj, env)
            return v["xyz".index(n.name)] if isinstance(v, tuple) else v.campos[n.name]
        if isinstance(n, Index):
            lista, i = self.expr(n.obj, env), self.expr(n.key, env)
            if isinstance(lista, Lista):
                k = posicao_na_lista(i)
                return lista[k] if k is not None and k < len(lista) else self.falta(n)
            return lista[int(i) - 1] if 1.0 <= i < len(lista) + 1 else None
        if isinstance(n, Call):
            return self.chamada(n, env)
        if isinstance(n, Method):
            v = self.expr(n.obj, env)
            if isinstance(v, list):
                return self.metodo_lista(n, v, [self.funcao(a, env) for a in n.args])
            args = [self.expr(a, env) for a in n.args]
            if isinstance(v, str):
                return self.metodo_texto(n.name, v, args)
            if isinstance(v, tuple):
                return VETOR[n.name](v)
            if isinstance(v, Objeto):
                return self.chamar(self.c.classes[v.classe].methods[n.name], [v] + args)
            if n.name == "cooldown":
                return self.mundo.esperar(v, *args)
            if n.name == "age":
                return self.mundo.idade(v)
            return self.mundo.chamar(v, n.name, args, n.line)
        raise TypeError(type(n).__name__)

    def funcao(self, n, env: list):
        """O argumento de um método de lista: uma função vira algo que o Python chama; o resto é um valor."""
        if isinstance(n, Lambda):
            pass
        elif isinstance(n, Name) and n.name in self.c.functions and not any(n.name in e for e in env):
            f = self.c.functions[n.name]
            return lambda *args: self.chamar(f, list(args[:len(f.params)]))
        else:
            return self.expr(n, env)

        def rodar(*args):
            self.passo()
            folga, self.folga = self.folga, None
            try:
                r = self.bloco(n.body, env, dict(zip(n.params, args)))
            finally:
                self.folga = folga
            if isinstance(r, tuple) and r[1] is not PARAR:
                return r[1]
            return self.vazio_de(self.c.tipo_lambda.get(id(n)))
        return rodar

    def vazio_de(self, tipo: str | None):
        """O valor de uma função que acaba sem return, como o Rust."""
        if tipo is None or tipo == ENT:
            return None
        if e_lista(tipo):
            return Lista()
        return self.novo(tipo) if tipo in self.c.classes else PADRAO.get(self.c.word(tipo))

    def metodo_lista(self, n: Method, lista: list, a: list):
        """Os métodos de gerador/metodos_lista.py. Trabalham numa cópia, como o Rust."""
        nome, itens = n.name, list(lista)
        com_pos = [(x, float(i + 1)) for i, x in enumerate(itens)]
        if nome == "map":
            return Lista(a[0](x, i) for x, i in com_pos)
        if nome == "filter":
            return Lista(x for x, i in com_pos if a[0](x, i))
        if nome == "reduce":
            total = a[1]
            for x, i in com_pos:
                total = a[0](total, x, i)
            return total
        if nome == "some":
            return any(a[0](x, i) for x, i in com_pos)
        if nome == "every":
            return all(a[0](x, i) for x, i in com_pos)
        if nome == "sort_by":
            chaves = [(a[0](x, i), x) for x, i in com_pos]
            return Lista(x for _, x in sorted(chaves, key=lambda c: ordem(c[0])))
        if nome in ("contains", "position"):
            onde = next((i for x, i in com_pos if iguais(x, a[0])), 0.0)
            return onde if nome == "position" else onde > 0.0
        if nome == "sub":
            de = max(1, _posicao(a[0], len(itens), False))
            ate = _posicao(a[1] if len(a) == 2 else -1.0, len(itens), True)
            return Lista(itens[de - 1:ate] if de <= ate else [])
        if nome == "reverse":
            return Lista(itens[::-1])
        if nome == "copy":
            return Lista(itens)
        if nome == "shuffle":
            for i in range(len(itens) - 1, 0, -1):
                k = int(self.sortear() * (i + 1))
                itens[i], itens[k] = itens[k], itens[i]
            return Lista(itens)
        if nome == "sum":
            total = 0.0
            for x in itens:
                total += x
            return total
        if nome == "find":
            for x, i in com_pos:
                if a[0](x, i):
                    return x
            return self.falta(n)
        if not itens:
            return self.falta(n)
        if nome == "random":
            return itens[int(self.sortear() * len(itens))]
        r = itens[0]
        for x in itens[1:]:
            r = menor(r, x) if nome == "min" else maior(r, x)
        return r

    def falta(self, n):
        """O valor de `t[i]` ou table.remove(t) sem o item: o vazio do tipo, como o Rust."""
        item = self.c.tipo_item[id(n)]
        if item == ENT:
            return None
        if e_lista(item):
            return Lista()
        return self.novo(item) if item in self.c.classes else PADRAO[self.c.word(item)]

    def talvez(self, n, env: list):
        """O valor, com None no lugar do item que falta na lista (if, not, or, == nil)."""
        if id(n) not in self.c.tipo_item:
            return self.expr(n, env)
        falta, self.falta = self.falta, lambda no: None if no is n else falta(no)
        try:
            return self.expr(n, env)
        finally:
            self.falta = falta

    def condicao(self, n, env: list) -> bool:
        return verdade(self.talvez(n, env))

    @staticmethod
    def modulo(n, nome: str, env: list) -> bool:
        return isinstance(n, Name) and n.name == nome and not any(nome in e for e in env)

    @staticmethod
    def metodo_texto(nome: str, s: str, args: list):
        return formatar(s, args) if nome == "format" else TEXTO[nome](s, *args)

    def chamada(self, n: Call, env: list):
        f = n.func
        args = [self.expr(a, env) for a in n.args]
        if isinstance(f, Field):
            if self.modulo(f.obj, "math", env):
                return self.math(f.name, args)
            if self.modulo(f.obj, "string", env):
                return self.metodo_texto(f.name, args[0], args[1:])
            if self.modulo(f.obj, "table", env):
                return self.table(n, args)
            obj = self.novo(f.obj.name)  # Classe.new(...)
            init = self.c.classes[f.obj.name].methods.get("init")
            if init is not None:
                self.chamar(init, [obj] + args)
            return obj
        nome = f.name
        if nome in ("print", "call"):
            return None  # call(): a outra função não roda no contrato
        if nome == "tostring":
            return texto(args[0])
        if nome == "tonumber":
            return args[0] if isinstance(args[0], float) else numero(args[0]) or 0.0
        if nome == "vec":
            return tuple(args)
        if nome == "chance":
            return self.sortear() < args[0]
        if nome == "config":
            return self.config(args[0])
        if nome in self.c.functions:
            return self.chamar(self.c.functions[nome], args)
        raise TypeError(nome)

    def table(self, n: Call, a: list):
        nome, lista = n.func.name, a[0]
        if nome == "concat":
            return (a[1] if len(a) == 2 else "").join(map(texto, lista))
        if nome == "sort":
            lista.sort(key=ordem)
            return None
        if nome == "insert":
            k = posicao_na_lista(a[1]) if len(a) == 3 else len(lista)
            if k is not None and k <= len(lista):
                lista.insert(k, a[-1])
            return None
        k = posicao_na_lista(a[1]) if len(a) == 2 else len(lista) - 1
        return lista.pop(k) if k is not None and 0 <= k < len(lista) else self.falta(n)

    def config(self, chave: str):
        """O valor padrão da opção (o que vale antes de o jogador mexer no menu)."""
        s = self.c.config.get(chave)
        if s.kind == "toggle":
            return bool(s.default)
        if s.kind == "range":
            return float(s.default)
        return s.options[s.default] if s.kind == "choice" else f"#{s.default:06X}"

    def sortear(self) -> float:
        self.usou_sorte = True
        return self.sorte.random()

    def math(self, nome: str, a: list) -> float:
        if nome == "random":
            if not a:
                return self.sortear()
            lo, hi = (1.0, piso(a[0])) if len(a) == 1 else (piso(a[0]), piso(a[1]))
            return lo if hi < lo else menor(lo + piso(self.sortear() * (hi - lo + 1.0)), hi)
        if nome in ("min", "max"):
            r = a[0]
            for x in a[1:]:
                r = menor(r, x) if nome == "min" else maior(r, x)
            return r
        if nome == "atan":
            return math.atan(a[0]) if len(a) == 1 else math.atan2(a[0], a[1])
        return MATH[nome](a[0])

    def binop(self, n: BinOp, env: list):
        op = n.op
        a = self.talvez(n.left, env)
        if op in ("and", "or"):
            modo = self.c.tipo_logico.get(id(n), "valor")
            if modo == "entidade":
                return a if a is not None else self.expr(n.right, env)
            sai = verdade(a) == (op == "or")  # não precisa do outro lado
            if modo == "valor":
                if a is None and id(n.left) in self.c.tipo_item:
                    a = False  # só acontece entre booleanos: o gerador recusa os outros
                return a if sai else self.expr(n.right, env)
            return op == "or" if sai else self.condicao(n.right, env)
        nulo = op in ("==", "~=") and (isinstance(n.left, Nil) or isinstance(n.right, Nil))
        if a is None and not nulo and id(n.left) in self.c.tipo_item:
            a = self.falta(n.left)
        b = self.talvez(n.right, env) if nulo else self.expr(n.right, env)
        if op in ("==", "~="):
            return (iguais(a, b) or self.perto(a, b)) == (op == "==")
        if op == "..":
            return texto(a) + texto(b)
        if op == "<":
            return a < b
        if op == ">":
            return a > b
        if op == "<=":
            return a <= b or self.perto(a, b)
        if op == ">=":
            return a >= b or self.perto(a, b)
        va, vb = isinstance(a, tuple), isinstance(b, tuple)
        if va or vb:
            if op == "+" and va and vb:
                return tuple(x + y for x, y in zip(a, b))
            if op == "-" and va and vb:
                return tuple(x - y for x, y in zip(a, b))
            if op == "*" and va != vb:
                return vezes(a, b) if va else vezes(b, a)
            if op == "/" and va and not vb:
                return vezes(a, dividir(1.0, b))
            raise TypeError(op)
        if op == "+":
            return a + b
        if op == "-":
            return a - b
        if op == "*":
            return a * b
        if op == "/":
            return dividir(a, b)
        if op == "//":
            return piso(dividir(a, b))
        if op == "%":
            return resto(a, b)
        return potencia(a, b)

    def perto(self, a, b) -> bool:
        """Só nas condições do contrato: 0.1 + 0.2 vale 0.3."""
        if self.folga is None:
            return False
        if isinstance(a, tuple) and isinstance(b, tuple):
            return all(self.perto(x, y) for x, y in zip(a, b))
        if type(a) is not float or type(b) is not float or not (math.isfinite(a) and math.isfinite(b)):
            return False
        return abs(a - b) <= max(1e-9 * max(abs(a), abs(b)), 1e-12 * self.folga)
