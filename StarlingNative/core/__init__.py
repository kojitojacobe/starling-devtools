"""Compilador declarativo StarlingNative para pacotes Sunrise (.smod)."""

from pathlib import Path as _Path


def _versao() -> str:
    """A versão da DevTools inteira (arquivo DevTools/VERSION): um número só para tudo."""
    arquivo = _Path(__file__).resolve().parents[2] / "VERSION"
    try:
        return arquivo.read_text(encoding="utf-8").strip() or "1.0.0"
    except OSError:
        return "1.0.0"


__version__ = _versao()
