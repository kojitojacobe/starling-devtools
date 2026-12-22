"""As extensões de editor (editor/): dados em dia com o compilador, arquivos no lugar e a conferência.

O servidor é testado em TypeScript: cd editor/servidor && npm ci && npm test
"""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "ferramentas"))

import conferir_starmod  # noqa: E402
import gerar_extensao  # noqa: E402

EXT = RAIZ / "editor/vscode"


class Extensao(unittest.TestCase):
    def test_dados_em_dia(self):
        self.assertEqual((RAIZ / "editor/servidor/dados/api.json").read_text(encoding="utf-8"), gerar_extensao.texto(),
                         "rode: python3 ferramentas/gerar_extensao.py")

    def test_arquivos_do_manifesto_existem(self):
        pacote = json.loads((EXT / "package.json").read_text(encoding="utf-8"))
        partes = pacote["contributes"]
        caminhos = [pacote["icon"], *(g["path"] for g in partes["grammars"])]
        for lingua in partes["languages"]:
            caminhos += lingua["icon"].values()
            caminhos += [lingua["configuration"]] if "configuration" in lingua else []
        for c in caminhos:
            self.assertTrue((EXT / c).is_file(), c)

    def test_cores_conhecem_as_palavras_do_contrato(self):
        gramatica = json.loads((EXT / "syntaxes/target.tmLanguage.json").read_text(encoding="utf-8"))
        regras = " ".join(p.get("match", "") for p in gramatica["patterns"])
        cores = regras.replace(r"\b", " ").replace(r"\s", " ")
        for palavra in ("with", "when", "always", "calls", "then", "end", "result", "self", "entity"):
            self.assertRegex(cores, rf"\b{re.escape(palavra)}\b")

    def test_zed_arquivos_e_nomes_combinam(self):
        zed = RAIZ / "editor/zed"
        manifesto = tomllib.loads((zed / "extension.toml").read_text(encoding="utf-8"))
        (pasta,) = manifesto["languages"]
        lingua = tomllib.loads((zed / pasta / "config.toml").read_text(encoding="utf-8"))
        self.assertIn(lingua["grammar"], manifesto["grammars"])
        self.assertIn(lingua["name"], manifesto["language_servers"]["starlingnative"]["languages"])
        self.assertTrue((zed / "gramatica/src/parser.c").is_file())
        versoes = {manifesto["version"], tomllib.loads((zed / "Cargo.toml").read_text())["package"]["version"],
                   *(json.loads((RAIZ / f"editor/{p}/package.json").read_text())["version"] for p in ("vscode", "servidor"))}
        self.assertEqual(len(versoes), 1, versoes)


class Conferencia(unittest.TestCase):
    """ferramentas/conferir_starmod.py, que os editores chamam."""

    def conferir(self, arquivo: str, antes: str, depois: str) -> list[dict]:
        with tempfile.TemporaryDirectory() as tmp:
            mod = Path(tmp) / "mod"
            shutil.copytree(RAIZ / "exemplos/contratos/fonte", mod)
            f = mod / arquivo
            texto = f.read_text(encoding="utf-8")
            self.assertIn(antes, texto)
            f.write_text(texto.replace(antes, depois, 1), encoding="utf-8")
            nomes = sorted(p.name for p in Path(tmp).rglob("*"))
            problemas = conferir_starmod.conferir(mod)
            self.assertEqual(nomes, sorted(p.name for p in Path(tmp).rglob("*")), "a conferência criou arquivos")
            return problemas

    def test_sem_problemas(self):
        self.assertEqual(self.conferir("manifest.toml", "", ""), [])

    def test_script_com_linha_e_coluna(self):
        (p,) = self.conferir("behavior/scripts/items/amuleto.lua", "jogador:heal(", "jogador:heall(")
        self.assertEqual((p["arquivo"], p["gravidade"]), ("behavior/scripts/items/amuleto.lua", "erro"))
        self.assertGreater(p["linha"], 0)
        self.assertGreater(p["coluna"], 0)

    def test_toml_invalido_tem_linha(self):
        p = self.conferir("manifest.toml", "=", "==")[0]
        self.assertEqual((p["arquivo"], p["linha"]), ("manifest.toml", 1))


if __name__ == "__main__":
    unittest.main()
