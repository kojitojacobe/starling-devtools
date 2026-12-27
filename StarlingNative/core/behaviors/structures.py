"""Moldes de estrutura: behavior/structures/<id>.nbt vira <mod>:<id>, para :place_structure() e /place template.

São os arquivos que o bloco de estrutura do jogo salva; aqui só se confere se o arquivo é um deles.
"""
from __future__ import annotations

import gzip
import io
import zlib
from pathlib import Path

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic
from .spawn_rules import ID_RE

LIMITE = 8 * 1024 * 1024
ABERTO = 64 * 1024 * 1024


def compile_structure(path: str, data: bytes, namespace: str, errors: list[Diagnostic]) -> dict[str, bytes]:
    name = Path(path).stem
    if path.count("/") != 2 or not ID_RE.fullmatch(name):
        errors.append(diagnostic(path, "o nome do molde só pode ter letras minúsculas, números e _, direto em behavior/structures/"))
        return {}
    if len(data) > LIMITE:
        errors.append(diagnostic(path, "o molde de estrutura excede o limite de 8 MiB"))
        return {}
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(data)) as f:
            nbt = f.read(ABERTO + 1)
    except (OSError, EOFError, zlib.error):
        nbt = b""
    # a raiz é um compound (10) com size, palette (ou palettes) e blocks
    if len(nbt) > ABERTO or nbt[:1] != b"\x0a" or not all(chave in nbt for chave in (b"\x00\x04size", b"palette", b"\x00\x06blocks")):
        errors.append(diagnostic(path, "isto não é um molde de estrutura; use o .nbt que o bloco de estrutura do jogo salva"))
        return {}
    return {f"data/{namespace}/structure/{name}.nbt": data}
