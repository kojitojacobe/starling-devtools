"""StarlingNative Script -> Rust.

Recebe a árvore do parser, confere os tipos (cada variável tem um tipo fixo, decidido no
primeiro valor) e escreve um módulo Rust por mob (`src/script_<mob>.rs`), que chama as funções
de `runtime.rs`. Nada roda Lua dentro do jogo: o script é traduzido na compilação.
"""
from __future__ import annotations

from ..lexer import ScriptError
from ..parser import parse
from .comum import ClassInfo, Ctx, ScriptResult, Silent, Var, rust_num, rust_str
from .nucleo import Compiler

__all__ = ["ClassInfo", "Compiler", "Ctx", "ScriptResult", "Silent", "Var", "compile_script", "rust_num", "rust_str"]


def compile_script(path: str, source: str, mod_id: str, mob_id: str,
                   kind: str | None = None, *, events: dict | None = None, script_type: str = "mob",
                   funcs: dict | None = None, screens: list | None = None, anims: list | None = None,
                   config=None, shaders: dict | None = None,
                   starcfg=None, uis: list | None = None, ui=None,
                   gui_textures: dict | None = None) -> tuple[ScriptResult | None, list[ScriptError]]:
    """`kind`: o tipo que o script controla (padrão `mod_id:mob_id`; um mob vanilla passa o id dele).

    Script de interface (`script_type="interface"`): `ui` é a core.interface.Interface dele e
    `gui_textures` os PNGs de assets/textures/gui/ (caminho -> (sprite, largura, altura)).
    """
    try:
        chunk = parse(source, bool(starcfg is not None and getattr(starcfg, "unbreakable", False)))
    except ScriptError as e:
        return None, [e]
    compiler = Compiler(path, mod_id, mob_id, chunk, kind, events, script_type, funcs, screens, anims, config,
                        shaders, starcfg, uis, ui, gui_textures)
    result = compiler.compile()
    return result, compiler.errors
