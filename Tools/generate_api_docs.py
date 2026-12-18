"""Generate Documentacao/API from the Starling source.

English name for `gerar_api_docs.py` (same options; run with --help).
Atalho com nome em inglês para `gerar_api_docs.py`: as opções são as mesmas.
"""
import runpy
import sys
from pathlib import Path

ORIGINAL = Path(__file__).resolve().parent / "gerar_api_docs.py"
sys.argv[0] = str(ORIGINAL)
runpy.run_path(str(ORIGINAL.resolve()), run_name="__main__")
