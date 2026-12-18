"""Pack a starmod folder into .star and .smod.

English name for `empacotar_starmod.py` (same options; run with --help).
Atalho com nome em inglês para `empacotar_starmod.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "../ferramentas/empacotar_starmod.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
