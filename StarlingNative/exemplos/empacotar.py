"""Refaz o .star (e o .smod) de cada exemplo a partir da pasta fonte/.

Uso, na pasta do StarlingNative:
    python3 exemplos/empacotar.py              # todos
    python3 exemplos/empacotar.py mob_zumbi    # só um
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402


def empacotar(pasta: Path) -> bool:
    fonte = pasta / "fonte"
    star = pasta / f"{pasta.name}.star"
    with zipfile.ZipFile(star, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(fonte.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(fonte).as_posix())
    try:
        compile_addon(star, star.with_suffix(".smod"))
    except CompileError as exc:
        print(f"{pasta.name}: recusado")
        for d in exc.diagnostics:
            print(f"  {d.path}: {d.message}")
        return False
    print(f"{pasta.name}: {star.name} e {star.with_suffix('.smod').name}")
    return True


def main() -> int:
    base = RAIZ / "exemplos"
    pastas = [base / n for n in sys.argv[1:]] or sorted(p for p in base.iterdir() if (p / "fonte").is_dir())
    return 0 if all([empacotar(p) for p in pastas]) else 1


if __name__ == "__main__":
    sys.exit(main())
