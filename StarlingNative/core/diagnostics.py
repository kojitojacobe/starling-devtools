"""Tipos de erro compartilhados pelas etapas do compilador."""
from dataclasses import dataclass


@dataclass
class Diagnostic:
    path: str
    message: str


class CompileError(Exception):
    def __init__(self, diagnostics: list[Diagnostic]):
        self.diagnostics = diagnostics
        super().__init__("\n".join(f"{d.path}: {d.message}" for d in diagnostics))
