"""Create a new native (Rust) or content-only Starling mod.

English name for `novo_smod.py` (same options; run with --help).
Atalho com nome em inglês para `novo_smod.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "novo_smod.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
