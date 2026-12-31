"""A versão da DevTools é uma só, e o molde de mod em Rust ensina o jeito que não trava o servidor."""
from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

STARLINGNATIVE = Path(__file__).resolve().parents[1]
DEVTOOLS = STARLINGNATIVE.parent
sys.path.insert(0, str(STARLINGNATIVE))

from core import __version__  # noqa: E402


class Versao(unittest.TestCase):
    def test_mesmo_numero_em_todo_lugar(self):
        """A 2.3.0 saiu com o VERSION vazio, e o compilador dizia ser a 1.0.0."""
        changelog = re.search(r"^## DevTools (\S+)", (DEVTOOLS / "CHANGELOG.md").read_text(encoding="utf-8"), re.M)[1]
        self.assertEqual((DEVTOOLS / "VERSION").read_text(encoding="utf-8").strip(), changelog)
        self.assertEqual(__version__, changelog)
        for nome, rotulo in (("README.md", "Version"), ("README.pt-BR.md", "Versão")):
            self.assertIn(f"| **{rotulo}** | {changelog} (", (DEVTOOLS / nome).read_text(encoding="utf-8"))


class TickLento(unittest.TestCase):
    def test_molde_e_skills_nao_ensinam_entity_tick(self):
        """entity_tick_pre/post faz o jogo parar em cada mob do mundo: só pode aparecer para dizer que não se usa."""
        textos = [DEVTOOLS / "Tools/novo_smod.py", *sorted((DEVTOOLS / "skills").glob("*/SKILL.md")),
                  DEVTOOLS / "Documentacao/Lacunas/README.md", DEVTOOLS / "Documentacao/Basicas/README.md"]
        for texto in textos:
            for n, linha in enumerate(texto.read_text(encoding="utf-8").splitlines(), 1):
                if "entity_tick_p" in linha:
                    self.assertRegex(linha.lower(), r"nunca|não use", f"{texto.name}:{n}")


if __name__ == "__main__":
    unittest.main()
