"""Gera core/native/assinaturas.py: a assinatura dos hooks que core/native/ganchos.py usa.

Rode na pasta do StarlingNative, depois de pôr um hook novo na tabela:  python3 ferramentas/gerar_assinaturas.py
Lê a API publicada em DevTools/crates/ (a versão mais nova).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "core/native/assinaturas.py"


def main() -> int:
    fonte = sorted((RAIZ.parent / "crates").glob("starling-*/gerado/mod_api_generated.rs"))[-1].read_text(encoding="utf-8")
    tabela = (RAIZ / "core/native/ganchos.py").read_text(encoding="utf-8")
    hooks = set(re.findall(r'": \(\s*"([a-z_]+)"', tabela)) | {"explosion_detonate"}
    linhas = []
    for hook in sorted(hooks):
        m = re.search(rf"fn {hook}\(&self, \w+: (.*?), event_?: &mut ([\w]+(?:<[^>]*>)?)\)\s*(?:-> (.*?))?\s*\{{ let", fonte)
        if m is None:
            sys.exit(f"o Starling não tem o hook {hook}")
        linhas.append(f'    "{hook}": ("{m[1]}", "{m[2]}", "{(m[3] or "").replace("mod_api :: ", "").strip()}"),')
    SAIDA.write_text('"""Gerado por ferramentas/gerar_assinaturas.py. Hook -> (host, evento, retorno)."""\n'
                     "ASSINATURAS = {\n" + "\n".join(linhas) + "\n}\n", encoding="utf-8")
    print(f"{len(linhas)} hooks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
