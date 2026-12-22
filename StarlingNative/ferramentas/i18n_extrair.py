#!/usr/bin/env python3
"""Lista as mensagens de erro do compilador que ainda não têm tradução em core/i18n_en.py.

    python3 ferramentas/i18n_extrair.py

Ao criar uma mensagem nova no core, rode isto e acrescente a tradução no catálogo. O teste
`test_catalogo_completo` falha enquanto faltar alguma.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

# função -> posição do argumento com a mensagem
CHAMADAS = {"_diag": 1, "diag": 1, "diagnostic": 1, "Diagnostic": 1, "ScriptError": 2, "Silent": 2, "err": 1, "error": 0,
            "erro": 1,  # ctx.erro(onde, mensagem) da interface
            "falha": 0}  # self.falha(mensagem, arquivo) dos filtros de tela


def modelo(n: ast.AST) -> str | None:
    """O texto da mensagem com {} no lugar das partes que mudam."""
    if isinstance(n, ast.Constant):
        return n.value if isinstance(n.value, str) else None
    if isinstance(n, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in n.values)
    if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
        a, b = modelo(n.left), modelo(n.right)
        if a is None and b is None:
            return None
        return (a if a is not None else "{}") + (b if b is not None else "{}")
    return None


def mensagens() -> dict[str, str]:
    achadas: dict[str, str] = {}
    for p in sorted((RAIZ / "core").rglob("*.py")):
        if p.name.startswith("i18n"):
            continue
        arvore = ast.parse(p.read_text(encoding="utf-8"))
        for n in ast.walk(arvore):
            if not isinstance(n, ast.Call):
                continue
            nome = getattr(n.func, "id", None) or getattr(n.func, "attr", None)
            if nome not in CHAMADAS:
                continue
            i = CHAMADAS[nome]
            if i < len(n.args):
                m = modelo(n.args[i])
                if m and m.strip():
                    achadas.setdefault(m, f"{p.relative_to(RAIZ)}:{n.lineno}")
    # mensagens guardadas em tabelas
    from core.script.lexer import UNSUPPORTED
    for m in UNSUPPORTED.values():
        achadas.setdefault(m, "core/script/lexer.py (UNSUPPORTED)")
    return achadas


def faltando() -> dict[str, str]:
    from core.i18n_en import EN
    return {m: onde for m, onde in mensagens().items() if m not in EN}


if __name__ == "__main__":
    f = faltando()
    for m, onde in sorted(f.items()):
        print(f"{onde}: {m!r}")
    print(f"{len(f)} mensagem(ns) sem tradução" if f else "todas as mensagens têm tradução")
    raise SystemExit(1 if f else 0)
