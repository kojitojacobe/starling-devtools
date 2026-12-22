#!/usr/bin/env python3
"""Confere a pasta de um starmod sem gerar nada nela e escreve os problemas em JSON (para editores).

    python3 ferramentas/conferir_starmod.py caminho/do/meu_mod

Saída: {"problemas": [{"arquivo", "linha", "coluna", "gravidade", "mensagem"}]}
`linha` e `coluna` começam em 1; valem 0 quando o problema é do arquivo todo. `gravidade` é "erro" ou "aviso".
"""
from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from empacotar_starmod import empacotar  # noqa: E402  (também põe a raiz no sys.path)
from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError, Diagnostic  # noqa: E402
from core.i18n import traduzir  # noqa: E402
from core.starconfig import StarConfig  # noqa: E402


def _problema(d: Diagnostic, gravidade: str, idioma: str) -> dict:
    arquivo, linha, coluna = d.path, 0, 0
    if m := re.fullmatch(r"(.+?):(\d+):(\d+)", d.path):  # scripts e contratos
        arquivo, linha, coluna = m[1], int(m[2]), int(m[3])
    elif m := re.search(r"\(at line (\d+), column (\d+)\)", d.message):  # tomllib
        linha, coluna = int(m[1]), int(m[2])
    return {"arquivo": arquivo, "linha": linha, "coluna": coluna, "gravidade": gravidade,
            "mensagem": traduzir(d.message, idioma)}


def conferir(pasta: Path) -> list[dict]:
    avisos: list[Diagnostic] = []
    erros: list[Diagnostic] = []
    info: dict = {}
    with tempfile.TemporaryDirectory(prefix="starmod-") as tmp:
        star = Path(tmp) / "mod.star"
        empacotar(pasta, star)
        try:
            compile_addon(star, None, avisos, info)
        except CompileError as exc:
            erros = exc.diagnostics
    idioma = info.get("config", StarConfig()).idioma_erros
    return [_problema(d, "erro", idioma) for d in erros] + [_problema(d, "aviso", idioma) for d in avisos]


def main(argv: list[str]) -> int:
    if len(argv) != 1 or not (Path(argv[0]) / "manifest.toml").is_file():
        print("uso: conferir_starmod.py <pasta com manifest.toml>", file=sys.stderr)
        return 2
    print(json.dumps({"problemas": conferir(Path(argv[0]).resolve())}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
