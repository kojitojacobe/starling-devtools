"""Trocas de operador no código (`+` por `-`...), para descobrir contratos que não percebem um erro."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import fields, is_dataclass

from ..parser import BinOp, Call, Field, Name, Node

OPERADORES = {"+": "-", "-": "+", "*": "/", "/": "*", "//": "*", "%": "/", "<": "<=", "<=": "<", ">": ">=", ">=": ">",
              "==": "~=", "~=": "==", "and": "or", "or": "and"}
MATH = {"min": "max", "max": "min", "floor": "ceil", "ceil": "floor"}


def achar(no) -> list[tuple]:
    """[(nó, atributo, valor trocado)] de tudo o que dá para trocar dentro de `no`, na ordem do código."""
    if isinstance(no, (list, tuple)):
        return [t for x in no for t in achar(x)]
    if not (isinstance(no, Node) and is_dataclass(no)):
        return []
    saida = [t for f in fields(no) for t in achar(getattr(no, f.name))]
    if isinstance(no, BinOp) and no.op in OPERADORES:
        saida.append((no, "op", OPERADORES[no.op]))
    elif isinstance(no, Call) and isinstance(no.func, Field) and isinstance(no.func.obj, Name) \
            and no.func.obj.name == "math" and no.func.name in MATH:
        saida.append((no.func, "name", MATH[no.func.name]))
    return saida


@contextmanager
def trocado(no, atributo: str, valor: str):
    antes = getattr(no, atributo)
    setattr(no, atributo, valor)
    try:
        yield
    finally:
        setattr(no, atributo, antes)
