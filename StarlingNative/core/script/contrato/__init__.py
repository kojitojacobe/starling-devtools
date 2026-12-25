"""Contratos do Lua Unbreakable: `mago.target` diz o que as funções de `mago.lua` precisam cumprir.

O compilador roda as funções e os eventos (avaliador.py), num jogo de mentira (mundo.py), e recusa o
mod se uma condição falhar (conferencia.py). Também avisa quando o contrato é fraco: troca um operador do código e vê se alguma condição percebe.
Nada disto vai para o .smod.
"""
from __future__ import annotations

import multiprocessing
import os
from dataclasses import dataclass

from ...validation.common import diagnostic as _diag
from ..lexer import ScriptError
from . import cache
from .conferencia import Contrato
from .leitor import ler

__all__ = ["Resumo", "check_contracts"]


@dataclass
class Resumo:
    path: str
    funcoes: int
    condicoes: int


MUITOS = 12  # com menos contratos que isso, abrir processos demora mais do que conferir
_FILA: list = []  # (compilador, bloco); os processos filhos herdam a lista pronta


def _conferir(n: int):
    """(erros, avisos, condições) do contrato `n` da fila; cada erro como (linha, coluna, mensagem)."""
    compilador, bloco = _FILA[n]
    c = Contrato(compilador, bloco)
    try:
        c.conferir()
    except ScriptError as e:
        c.erros.append(e)
    return ([(e.line, e.col, compilador.mostrar(e.message)) for e in c.erros],
            [(e.line, e.col, compilador.mostrar(e.message)) for e in c.avisos], c.condicoes)


def _conferir_todos(fila: list) -> list:
    """Um contrato não depende do outro: com muitos, divide entre os núcleos e deixa um livre para o PC."""
    global _FILA
    _FILA = fila
    try:
        nucleos = min(3, (os.cpu_count() or 1) - 1)
        if len(fila) < MUITOS or nucleos < 2 or "fork" not in multiprocessing.get_all_start_methods():
            return [_conferir(n) for n in range(len(fila))]
        with multiprocessing.get_context("fork").Pool(nucleos) as grupo:
            return grupo.map(_conferir, range(len(fila)), chunksize=1)
    finally:
        _FILA = []


def check_contracts(files: dict, compilados: dict, starcfg, errors: list, warnings: list) -> list[Resumo]:
    """Confere todos os behavior/scripts/**/*.target. `compilados`: script -> ScriptResult ou None (com erro)."""
    resumos, fila, arquivos = [], [], []  # arquivos: (path, repetidos, contratos, [script, módulos])
    inicios: dict[str, int] = {}  # onde começam na fila os contratos de cada arquivo
    for path in sorted(p for p in files if p.startswith("behavior/scripts/") and p.endswith(".target")):
        script = path.removesuffix(".target") + ".lua"
        if script not in files:
            errors.append(_diag(path, f"o contrato precisa do script ao lado, com o mesmo nome: {script} não existe"))
            continue
        if not starcfg.unbreakable:
            errors.append(_diag(path, "contratos (.target) só existem no Lua 5.4 Unbreakable: ponha "
                                      "lua = \"5.4-unbreakable\" no starconfig.toml"))
            continue
        try:
            blocos = ler(files[path].decode("utf-8"))
        except UnicodeDecodeError as exc:
            errors.append(_diag(path, f"o contrato precisa estar em UTF-8: {exc}"))
            continue
        except ScriptError as e:
            errors.append(_diag(f"{path}:{e.line}:{e.col}", e.message))
            continue
        if not blocos:
            errors.append(_diag(path, "contrato vazio; escreva nome_da_funcao(parametros), as condições e end"))
            continue
        resultado = compilados.get(script)
        if resultado is None:
            continue  # o script já tem erros próprios
        vistos, novos, repetidos = set(), [], []
        for bloco in blocos:
            if bloco.nome in vistos:
                repetidos.append(_diag(f"{path}:{bloco.line}:{bloco.col}",
                                       f"'{bloco.nome}' já tem um contrato neste arquivo"))
                continue
            vistos.add(bloco.nome)
            novos.append((resultado.compiler, bloco))
        arquivos.append((path, repetidos, novos, [script, resultado.lib_files]))
    com_cache = cache.ligado() and sum(len(a[2]) for a in arquivos) >= MUITOS
    comum = cache.base(files, starcfg) if com_cache else ""
    lembrados, chaves = {}, {}
    for path, _, novos, (script, modulos) in arquivos:
        if com_cache:
            chaves[path] = cache.chave(comum, files, path, script, modulos)
            lembrados[path] = cache.ler(chaves[path])
        if lembrados.get(path) is None:
            inicios[path] = len(fila)
            fila.extend(novos)
    prontos = _conferir_todos(fila)
    if chaves and fila:
        cache.limpar()
    for path, repetidos, novos, _ in arquivos:
        antes, quantos = len(errors), len(novos)
        errors.extend(repetidos)
        meus = lembrados.get(path)
        if meus is None:
            meus = prontos[inicios[path]:inicios[path] + quantos]
            if path in chaves:
                cache.guardar(chaves[path], meus)
        for erros, avisos, _ in meus:
            errors.extend(_diag(f"{path}:{linha}:{coluna}", texto) for linha, coluna, texto in erros)
            warnings.extend(_diag(f"{path}:{linha}:{coluna}", texto) for linha, coluna, texto in avisos)
        if len(errors) == antes:
            resumos.append(Resumo(path, quantos, sum(m[2] for m in meus)))
    return resumos
