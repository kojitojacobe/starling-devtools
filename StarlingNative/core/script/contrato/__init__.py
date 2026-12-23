"""Contratos do Lua Unbreakable: `mago.target` diz o que as funções de `mago.lua` precisam cumprir.

O compilador roda as funções e os eventos (avaliador.py), num jogo de mentira (mundo.py), e recusa o
mod se uma condição falhar (conferencia.py). Também avisa quando o contrato é fraco: troca um operador do código e vê se alguma condição percebe.
Nada disto vai para o .smod.
"""
from __future__ import annotations

from dataclasses import dataclass

from ...validation.common import diagnostic as _diag
from ..lexer import ScriptError
from .conferencia import Contrato
from .leitor import ler

__all__ = ["Resumo", "check_contracts"]


@dataclass
class Resumo:
    path: str
    funcoes: int
    condicoes: int


def check_contracts(files: dict, compilados: dict, starcfg, errors: list, warnings: list) -> list[Resumo]:
    """Confere todos os behavior/scripts/**/*.target. `compilados`: script -> ScriptResult ou None (com erro)."""
    resumos = []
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
        antes, vistos = len(errors), set()
        conferidos = []
        for bloco in blocos:
            c = Contrato(resultado.compiler, bloco)
            try:
                if bloco.nome in vistos:
                    raise ScriptError(bloco.line, bloco.col, f"'{bloco.nome}' já tem um contrato neste arquivo")
                vistos.add(bloco.nome)
                c.conferir()
            except ScriptError as e:
                c.erros.append(e)
            mostrar = resultado.compiler.mostrar
            errors.extend(_diag(f"{path}:{e.line}:{e.col}", mostrar(e.message)) for e in c.erros)
            warnings.extend(_diag(f"{path}:{e.line}:{e.col}", mostrar(e.message)) for e in c.avisos)
            conferidos.append(c)
        if len(errors) == antes:
            resumos.append(Resumo(path, len(blocos), sum(c.condicoes for c in conferidos)))
    return resumos
