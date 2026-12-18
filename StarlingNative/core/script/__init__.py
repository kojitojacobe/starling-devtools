"""StarlingNative Script: Lua (subconjunto) traduzido para Rust na compilação."""
from .gerador import ScriptResult, compile_script
from .lexer import ScriptError

__all__ = ["ScriptResult", "ScriptError", "compile_script"]
