"""Guarda o resultado dos contratos entre uma compilação e outra.

A chave é o conteúdo de tudo o que pode mudar o resultado: o contrato, o script, os módulos que ele usa, os .toml do
mod, os nomes dos arquivos e o próprio compilador. Mudou uma letra, a chave é outra e o contrato roda de novo.
Sem poder ler ou escrever, a compilação segue normal, só mais lenta. Para desligar: STARLING_SEM_CACHE=1.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

PASTA = Path.home() / ".cache" / "starling-devtools" / "contratos"
GUARDAR_DIAS = 30


def _somar(*partes) -> str:
    h = hashlib.sha256()
    for p in partes:
        p = p if isinstance(p, bytes) else str(p).encode()
        h.update(len(p).to_bytes(8, "big") + p)
    return h.hexdigest()


def ligado() -> bool:
    return not os.environ.get("STARLING_SEM_CACHE")


def base(files: dict, starcfg) -> str:
    """O que vale para todos os contratos do mod."""
    nucleo = Path(__file__).resolve().parents[2]
    partes = [sys.version, repr(starcfg)]
    for f in sorted(nucleo.rglob("*.py")):
        partes += [f.relative_to(nucleo).as_posix(), f.read_bytes()]
    for nome in sorted(files):
        partes.append(nome)
        if nome.endswith(".toml"):
            partes.append(files[nome])
    return _somar(*partes)


def chave(comum: str, files: dict, alvo: str, script: str, modulos) -> str:
    partes = [comum]
    for nome in [alvo, script, *sorted(modulos)]:
        partes += [nome, files[nome]]
    return _somar(*partes)


def ler(nome: str) -> list | None:
    """Um resultado por contrato do arquivo, como _conferir devolve; None se não há."""
    arquivo = PASTA / f"{nome}.json"
    try:
        dados = json.loads(arquivo.read_text(encoding="utf-8"))
        prontos = [([tuple(e) for e in erros], [tuple(a) for a in avisos], int(n)) for erros, avisos, n in dados]
        os.utime(arquivo)
        return prontos
    except (OSError, ValueError, TypeError):
        return None


def guardar(nome: str, prontos: list) -> None:
    try:
        PASTA.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=PASTA, suffix=".tmp", delete=False) as f:
            json.dump(prontos, f, ensure_ascii=False)
        os.replace(f.name, PASTA / f"{nome}.json")
    except OSError:
        pass


def limpar() -> None:
    """Apaga o que ninguém usa há um mês."""
    limite = time.time() - GUARDAR_DIAS * 86400
    try:
        for f in PASTA.iterdir():
            if f.suffix in (".json", ".tmp") and f.stat().st_mtime < limite:
                f.unlink()
    except OSError:
        pass
