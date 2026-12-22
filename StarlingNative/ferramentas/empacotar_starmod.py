"""Empacota a pasta de um starmod em .star e compila o .smod.

Uso:
    python3 empacotar_starmod.py caminho/do/meu_mod
    python3 empacotar_starmod.py caminho/do/meu_mod --saida ~/Downloads
    python3 empacotar_starmod.py caminho/do/meu_mod --so-star     # só o .star, sem compilar

A pasta precisa ter manifest.toml na raiz. Saem, por padrão ao lado da pasta:
    <id>-<versão>.star   (o código-fonte, um zip comum)
    <id>-<versão>.smod   (o que o Starling carrega)
Só entram manifest.toml, starconfig.toml, assets/ e behavior/ (LEIA-ME e notas ficam fora).
Arquivos ignorados: .gitkeep, .DS_Store, Thumbs.db, *.bak, *~ e pastas ocultas.
Código de saída: 0 ok, 1 erro no mod (lista os erros), 2 erro de arquivo.
"""
from __future__ import annotations

import argparse
import sys
import tomllib
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402
from core.i18n import texto, traduzir  # noqa: E402
from core.starconfig import StarConfig  # noqa: E402

IGNORAR = {".gitkeep", ".DS_Store", "Thumbs.db"}


def entra(rel: Path) -> bool:
    # O formato só aceita manifest.toml, starconfig.toml, assets/ e behavior/ na raiz; o resto
    # (LEIA-ME, notas) fica fora.
    if rel.as_posix() not in ("manifest.toml", "starconfig.toml") and rel.parts[0] not in ("assets", "behavior"):
        return False
    if any(p.startswith(".") for p in rel.parts[:-1]):
        return False
    n = rel.name
    return n not in IGNORAR and not n.endswith((".bak", "~"))


def empacotar(pasta: Path, star: Path) -> int:
    """Escreve a pasta do starmod no arquivo .star e devolve quantos arquivos entraram."""
    n = 0
    with zipfile.ZipFile(star, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(pasta.rglob("*")):
            rel = f.relative_to(pasta)
            if f.is_file() and not f.is_symlink() and entra(rel):
                z.write(f, rel.as_posix())
                n += 1
    return n


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Empacota um starmod (.star) e compila o .smod.")
    ap.add_argument("pasta", type=Path, help="pasta do starmod (a que tem manifest.toml)")
    ap.add_argument("--saida", type=Path, help="pasta de saída (padrão: ao lado da pasta do mod)")
    ap.add_argument("--so-star", action="store_true", help="só gera o .star, sem compilar")
    a = ap.parse_args(argv)
    pasta = a.pasta.expanduser().resolve()
    manifesto = pasta / "manifest.toml"
    if not manifesto.is_file():
        print(f"{pasta} não tem manifest.toml (crie um com novo_starmod.py)", file=sys.stderr)
        return 2
    try:
        m = tomllib.loads(manifesto.read_text(encoding="utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as exc:
        print(f"manifest.toml com erro: {exc}", file=sys.stderr)
        return 1
    mod_id, versao = str(m.get("id", pasta.name)), str(m.get("version", "0.0.0"))
    saida = (a.saida.expanduser() if a.saida else pasta.parent).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    star = saida / f"{mod_id}-{versao}.star"
    n = empacotar(pasta, star)
    print(f".star: {star} ({n} arquivos)", flush=True)
    if a.so_star:
        return 0
    avisos: list = []
    info: dict = {}
    try:
        smod = compile_addon(star, star.with_suffix(".smod"), avisos, info)
    except CompileError as exc:
        cfg = info.get("config", StarConfig())
        print(texto("recusada", cfg.idioma_logs), file=sys.stderr)
        for d in exc.diagnostics:
            print(f"  {d.path}: {traduzir(d.message, cfg.idioma_erros)}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"{texto('erro_arquivo', info.get('config', StarConfig()).idioma_logs)}: {exc}", file=sys.stderr)
        return 2
    cfg = info.get("config", StarConfig())
    for w in avisos:
        print(f"{texto('aviso', cfg.idioma_logs)}: {w.path}: {traduzir(w.message, cfg.idioma_erros)}")
    print(f".smod: {smod if isinstance(smod, (str, Path)) else star.with_suffix('.smod')}")
    print("Instale o .smod no launcher (aba Mods > importar) e clique em Compilar se ele pedir.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
