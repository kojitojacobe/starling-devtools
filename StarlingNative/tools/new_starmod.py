"""Create a new starmod (TOML + Lua) folder.

English name for `novo_starmod.py` (same options; run with --help).
Atalho com nome em inglês para `novo_starmod.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "../ferramentas/novo_starmod.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
