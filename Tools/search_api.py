"""Search the Starling mod API (crates) for a name, method or text.

English name for `buscar_api.py` (same options; run with --help).
Atalho com nome em inglês para `buscar_api.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "buscar_api.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
