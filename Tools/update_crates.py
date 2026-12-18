"""Copy the API crates from a new Starling checkout.

English name for `atualizar_crates.py` (same options; run with --help).
Atalho com nome em inglês para `atualizar_crates.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "atualizar_crates.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
