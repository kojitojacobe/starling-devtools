"""Primitivas de validação compartilhadas por manifest e behaviors."""
from __future__ import annotations

import tomllib
from typing import Any

from ..diagnostics import Diagnostic


def diagnostic(path: str, message: str) -> Diagnostic:
    return Diagnostic(path, message)


def parse_toml(data: bytes, path: str, errors: list[Diagnostic]) -> dict[str, Any]:
    try:
        value = tomllib.loads(data.decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("a raiz precisa ser uma tabela TOML")
        return value
    except (UnicodeDecodeError, tomllib.TOMLDecodeError, ValueError) as exc:
        errors.append(diagnostic(path, f"TOML inválido: {exc}"))
        return {}


def expect_keys(obj: dict[str, Any], allowed: set[str], path: str, errors: list[Diagnostic]) -> None:
    for key in sorted(set(obj) - allowed):
        errors.append(diagnostic(path, f"campo desconhecido '{key}'"))
