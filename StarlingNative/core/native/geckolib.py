"""Cópia embutida da RustGeckoLib (DevTools/lib/RustGeckoLib) dentro do mod gerado.

A biblioteca não é um crate do crates.io nem um mod instalado à parte: cada mod leva a própria
cópia em `src/geckolib/` (é assim que a nuvem do celular compila). A licença vai junto.
"""
from __future__ import annotations

from pathlib import Path

LIB_DIR = Path(__file__).resolve().parents[3] / "lib" / "RustGeckoLib"


def version() -> str:
    try:
        return (LIB_DIR / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "?"


def embedded_files() -> dict[str, bytes]:
    """Arquivos a pôr no .smod: `src/geckolib/*.rs` e a licença."""
    src = LIB_DIR / "geckolib"
    if not (src / "mod.rs").is_file():
        raise FileNotFoundError(f"RustGeckoLib não encontrada em {src}")
    files = {f"src/geckolib/{p.name}": p.read_bytes() for p in sorted(src.glob("*.rs"))}
    for name, target in (("LICENSE", "LICENSE-RustGeckoLib"), ("NOTICE.md", "NOTICE-RustGeckoLib.md")):
        path = LIB_DIR / name
        if path.is_file():
            files[target] = path.read_bytes()
    return files


def credits() -> str:
    return (f"Bibliotecas: RustGeckoLib {version()} (embutida; adaptação do GeckoLib de Gecko e equipe "
            "GeckoLib, licença MIT; port de Kojito Jacobe e Claude/Anthropic).")
