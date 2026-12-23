"""Confere os sons de assets/sounds/: o Starling só toca Ogg Vorbis."""
from __future__ import annotations

from ..diagnostics import Diagnostic
from .common import diagnostic as _diag

PASTA = "assets/sounds/"
# começo do primeiro pacote dentro do Ogg -> o que ele é
OUTROS = {b"OpusHead": "Opus", b"\x7fFLAC": "FLAC", b"Speex   ": "Speex"}


def _pacote(data: bytes) -> bytes:
    """O começo do primeiro pacote do Ogg (depois do cabeçalho da página e da tabela de segmentos)."""
    return data[27 + data[26]:][:30] if len(data) > 27 else b""


def conferir_sons(files: dict[str, bytes], errors: list[Diagnostic], warnings: list[Diagnostic]) -> None:
    estereo = []
    for path, data in sorted(files.items()):
        if not path.startswith(PASTA):
            continue
        if not path.endswith(".ogg"):
            errors.append(_diag(path, "o jogo só toca sons .ogg; exporte como Ogg Vorbis (no Audacity, por exemplo)"))
            continue
        if not data.startswith(b"OggS"):
            errors.append(_diag(path, "este arquivo não é um som Ogg de verdade, só tem o nome; exporte como Ogg Vorbis (no Audacity, por exemplo)"))
            continue
        pacote = _pacote(data)
        outro = next((nome for marca, nome in OUTROS.items() if pacote.startswith(marca)), None)
        if outro:
            errors.append(_diag(path, f"o som está em {outro}, e o jogo só toca Ogg Vorbis; exporte de novo nesse formato"))
        elif not pacote.startswith(b"\x01vorbis") or len(pacote) < 16 or not pacote[11] \
                or not int.from_bytes(pacote[12:16], "little"):
            errors.append(_diag(path, "o som Ogg está incompleto ou estragado; exporte de novo como Ogg Vorbis"))
        elif pacote[11] > 1:
            estereo.append(path)
    if estereo:
        warnings.append(_diag(estereo[0], "som estéreo toca igual em todo lugar, sem distância nem direção. Para música, "
                                          "tudo bem; para mobs e blocos, exporte em mono (sons estéreo no mod: "
                                          f"{len(estereo)})"))
