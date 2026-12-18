"""Ponto público do compilador StarlingNative."""
from .pipeline import CompileError, Diagnostic, compile_addon

__all__ = ["CompileError", "Diagnostic", "compile_addon"]
