"""Valores de teste das regras `always`: os casos de borda primeiro, depois sorteio com semente fixa."""
from __future__ import annotations

import random
from dataclasses import fields, is_dataclass

from ..parser import Field, Method, Name, Node, Num, Str
from .avaliador import Lista, Objeto, texto
from .mundo import Bicho

NUMEROS = [0.0, 1.0, -1.0, 2.0, 0.5, -0.5, 3.0, 10.0, -10.0, 0.1, 100.0, -100.0, 1e6, -1e6, 1e9]
TEXTOS = ["", "a", "abc", "Olá, mundo", " ", "123", "-1.5", "A_b c"]
CASOS = 300
TENTATIVAS = 6000


def literais(no, saida: set) -> set:
    """Os números e textos escritos no código: os erros costumam morar na borda deles."""
    if isinstance(no, (list, tuple)):
        for x in no:
            literais(x, saida)
    elif isinstance(no, (Num, Str)):
        saida.add(no.value)
    elif isinstance(no, Node) and is_dataclass(no):
        for f in fields(no):
            literais(getattr(no, f.name), saida)
    return saida


def gerar(tipos: list[str], achados: set, semente: int):
    """Tuplas de valores para os parâmetros, sem repetir."""
    sorte = random.Random(semente)
    nums = [v for v in achados if isinstance(v, float)]
    numeros = list(dict.fromkeys(NUMEROS + [x for n in sorted(nums) for x in (n, n - 1, n + 1, n - 0.5, n + 0.5, -n)]))
    textos = list(dict.fromkeys(TEXTOS + sorted(v for v in achados if isinstance(v, str))))

    def numero() -> float:
        r = sorte.random()
        if r < 0.5:
            return sorte.choice(numeros)
        if r < 0.75:
            return float(sorte.randint(-20, 20))
        if r < 0.9:
            return round(sorte.uniform(-1000, 1000), 2)
        return round(sorte.random(), 3)

    def valor(tipo: str):
        if tipo.startswith("{"):
            return Lista(valor(tipo[1:-1]) for _ in range(sorte.choice((0, 1, 1, 2, 3, 4, 6))))
        if tipo == "number":
            return numero()
        if tipo == "string":
            return sorte.choice(textos)
        if tipo == "boolean":
            return sorte.random() < 0.5
        return (numero(), numero(), numero())

    vistos = set()

    def novo(caso: tuple) -> bool:
        if repr(caso) in vistos:
            return False
        vistos.add(repr(caso))
        return True

    # Todos os números iguais entre si: pega as bordas de comparações como `a < b`.
    for n in numeros:
        caso = tuple(n if t == "number" else valor(t) for t in tipos)
        if novo(caso):
            yield caso
    for _ in range(TENTATIVAS):
        caso = tuple(valor(t) for t in tipos)
        if novo(caso):
            yield caso


def custo(caso: tuple) -> float:
    """Quanto o caso é complicado de ler: a mensagem mostra o mais simples que falha."""
    total = 0.0
    for v in caso:
        if isinstance(v, (tuple, Lista)):
            total += len(v) + custo(v)
        elif isinstance(v, bool):
            total += v
        elif isinstance(v, float):
            total += abs(v) + (0.5 if v < 0 else 0) + (50 if v != int(v) else 0)
        else:
            total += len(v)
    return total


def escrever(v) -> str:
    """O valor como se escreve no contrato."""
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'
    if isinstance(v, Bicho):
        return v.nome
    if isinstance(v, Lista):
        return "{" + ", ".join(map(escrever, v)) + "}"
    return v.classe if isinstance(v, Objeto) else texto(v)


def como_escrito(no) -> str:
    """Um alvo do `with` em texto: mob:health(), mob.vars.raiva."""
    if isinstance(no, Name):
        return no.name
    if isinstance(no, Field):
        return f"{como_escrito(no.obj)}.{no.name}"
    return f"{como_escrito(no.obj)}:{no.name}()" if isinstance(no, Method) else "?"
