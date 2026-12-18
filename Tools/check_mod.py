"""Check a native Starling mod (fast checks, optional --cargo).

English name for `compilar.py` (same options; run with --help).
Atalho com nome em inglês para `compilar.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "compilar.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
