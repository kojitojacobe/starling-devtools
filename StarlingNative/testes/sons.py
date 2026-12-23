"""Cabeçalhos de som para os testes: o começo de um arquivo Ogg, sem áudio."""


def ogg(pacote: bytes | None = None, canais: int = 1) -> bytes:
    """Uma página Ogg com `pacote` (padrão: o cabeçalho de identificação do Vorbis)."""
    if pacote is None:
        pacote = b"\x01vorbis" + bytes(4) + bytes([canais]) + (44100).to_bytes(4, "little") + bytes(12) + b"\xb8\x01"
    return b"OggS" + bytes(22) + b"\x01" + bytes([len(pacote)]) + pacote
