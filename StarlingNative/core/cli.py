from __future__ import annotations

import argparse
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from . import __version__
from .compiler import CompileError, compile_addon
from .i18n import texto, traduzir
from .starconfig import StarConfig


def _log_path(output: Path) -> Path:
    project_root = Path(__file__).resolve().parent.parent
    return project_root / "logs" / f"{output.stem}.log"


def _write_log(path: Path, source: Path, output: Path, status: str, details: list[str], idioma: str) -> bool:
    lines = [
        f"StarlingNative compiler {__version__}",
        f"{texto('inicio', idioma)}: {datetime.now(timezone.utc).isoformat(timespec='seconds')}",
        f"{texto('entrada', idioma)}: {source}",
        f"{texto('saida', idioma)}: {output}",
        f"{texto('status', idioma)}: {status}",
    ]
    lines.extend(details)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    except OSError as exc:
        print(f"{texto('log_falhou', idioma)} {path}: {exc}", file=sys.stderr)
        return False
    return True


def _depuracao(cfg: StarConfig, pacote: dict[str, bytes], log: Path, segundos: float) -> list[str]:
    """Com `debug = true`: a configuração, os arquivos do .smod e o Rust gerado salvo para conferir."""
    il = cfg.idioma_logs
    linhas = [
        f"{texto('depuracao', il)}:",
        f"  {texto('config', il)}: error_language={cfg.idioma_erros} log_language={cfg.idioma_logs} lua={cfg.lua}",
        f"  {texto('tempo', il)}: {segundos:.2f} s",
        f"  {texto('arquivos_pacote', il)}:",
    ]
    for nome in sorted(pacote):
        linhas.append(f"    {nome} ({len(pacote[nome])} B)")
    pasta = log.with_name(f"{log.stem}-rust")
    fontes = {n: d for n, d in pacote.items() if n.endswith(".rs") or n == "Cargo.toml"}
    if fontes:
        shutil.rmtree(pasta, ignore_errors=True)
        for nome, dados in fontes.items():
            destino = pasta / nome
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(dados)
        linhas.append(f"  {texto('fontes_salvas', il)}: {pasta}")
    return linhas


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="starlingnative",
        description="Valida um starmod (.star) e gera o pacote .smod que o Starling carrega.",
    )
    parser.add_argument("zip", type=Path, help="starmod de entrada (arquivo .star)")
    parser.add_argument("-o", "--output", type=Path, help="caminho do .smod (padrão: ao lado do .star)")
    parser.add_argument("--version", action="version", version=f"StarlingNative compiler {__version__}")
    args = parser.parse_args(argv)
    output = args.output if args.output else args.zip.with_suffix(".smod")
    log = _log_path(output)
    info: dict = {}
    inicio = time.monotonic()
    try:
        warnings: list = []
        result = compile_addon(args.zip, args.output, warnings, info)
    except CompileError as exc:
        cfg = info.get("config", StarConfig())
        ie, il = cfg.idioma_erros, cfg.idioma_logs
        print(texto("recusada", il), file=sys.stderr)
        details = []
        for d in exc.diagnostics:
            linha = f"  {d.path}: {traduzir(d.message, ie)}"
            print(linha, file=sys.stderr)
            details.append(linha)
        if _write_log(log, args.zip, output, texto("falha_validacao", il), details, il):
            print(f"{texto('log', il)}: {log}")
        return 1
    except OSError as exc:
        il = info.get("config", StarConfig()).idioma_logs
        print(f"{texto('erro_arquivo', il)}: {exc}", file=sys.stderr)
        if _write_log(log, args.zip, output, texto("erro_arquivo", il), [f"  {exc}"], il):
            print(f"{texto('log', il)}: {log}")
        return 2
    cfg = info.get("config", StarConfig())
    ie, il = cfg.idioma_erros, cfg.idioma_logs
    avisos = [f"  {texto('aviso', il)}: {w.path}: {traduzir(w.message, ie)}" for w in warnings]
    avisos += [f"  {texto('contrato', il)}: {r.path} ({texto('contrato_conta', il).format(r.funcoes, r.condicoes)})"
               for r in info.get("contratos", [])]
    for linha in avisos:
        print(linha)
    print(f"{texto('gerado', il)}: {result}")
    extra = _depuracao(cfg, info.get("pacote", {}), log, time.monotonic() - inicio) if cfg.depuracao else []
    for linha in extra:
        print(linha)
    if _write_log(log, args.zip, result, texto("sucesso", il), avisos + extra + [f"{texto('artefato', il)}: {result}"], il):
        print(f"{texto('log', il)}: {log}")
    return 0
