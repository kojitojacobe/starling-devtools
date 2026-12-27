"""StarlingNative Script -> Rust.

Recebe a árvore do parser, confere os tipos (cada variável tem um tipo fixo, decidido no
primeiro valor) e escreve um módulo Rust por mob (`src/script_<mob>.rs`), que chama as funções
de `runtime.rs`. Nada roda Lua dentro do jogo: o script é traduzido na compilação.
"""
from __future__ import annotations

from ..lexer import ScriptError
from ..modulos import PASTA, Ligador, ler
from .comum import ClassInfo, Ctx, ScriptResult, Silent, Var, rust_num, rust_str
from .nucleo import Compiler

__all__ = ["ClassInfo", "Compiler", "Ctx", "ScriptResult", "Silent", "Var", "compile_script", "rust_num", "rust_str"]


def compile_script(path: str, source: str, mod_id: str, mob_id: str,
                   kind: str | None = None, *, events: dict | None = None, script_type: str = "mob",
                   funcs: dict | None = None, overlays: list | None = None, anims: list | None = None,
                   config=None, shaders: dict | None = None,
                   starcfg=None, uis: list | None = None, ui=None,
                   gui_textures: dict | None = None, files: dict | None = None,
                   forms: list | None = None, projectiles: list | None = None,
                   variants: list | None = None, layers: list | None = None, books: list | None = None) -> tuple[ScriptResult | None, list[ScriptError]]:
    """`kind`: o tipo que o script controla (padrão `mod_id:mob_id`; um mob vanilla passa o id dele).

    Script de HUD (`script_type="hud"`): `ui` é a core.hud.Hud dele e
    `gui_textures` os PNGs de assets/textures/gui/ (caminho -> (sprite, largura, altura)).
    Script de menu (`script_type="form"`): `ui` é o core.forms.Form dele; `forms`, todos os menus.
    `files`: os arquivos do starmod, de onde saem os módulos do require.
    """
    unbreakable = bool(starcfg is not None and getattr(starcfg, "unbreakable", False))
    ligador = Ligador(files or {}, unbreakable)
    try:
        lib = script_type == "lib"
        chunk = ligador.ligar(ler(source, None, unbreakable), path[len(PASTA):-len(".lua")] if lib else None)
    except ScriptError as e:
        return None, [e]
    vazias: dict[int, str] = {}
    while True:  # cada passada descobre o tipo de mais algumas `{}` (listas.py); sem novidade, acabou
        compiler = Compiler(path, mod_id, mob_id, chunk, kind, events, script_type, funcs, overlays, anims, config,
                            shaders, starcfg, uis, ui, gui_textures, forms, projectiles, variants, layers, books)
        compiler.vazias, compiler.nomes = vazias, ligador.nomes
        result = compiler.compile()
        if not compiler.descobriu:
            break
    if result:
        result.lib_files = ligador.usados
    for e in compiler.errors:
        e.message = compiler.mostrar(e.message)
    return result, compiler.errors
