"""Moldes de estrutura (behavior/structures/*.nbt) e saque de baús do jogo."""
from __future__ import annotations

import gzip
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO  # noqa: E402

MOLDE = gzip.compress(b"\x0a\x00\x00\x09\x00\x04size\x03\x00\x00\x00\x00\x09\x00\x07palette\x0a\x00\x00\x00\x00"
                      b"\x09\x00\x06blocks\x0a\x00\x00\x00\x00\x00")


def compilar(nome: str, dados: bytes, script: str = "function run(p)\nend\n"):
    return compilar_mod({"manifest.toml": MANIFESTO, f"behavior/structures/{nome}": dados,
                         "behavior/func/obra.toml": b'script = "scripts/func/obra.lua"\n[[trigger]]\ntype = "command"\ncommand = "obra"\n',
                         "behavior/scripts/func/obra.lua": script.encode()})



class Moldes(unittest.TestCase):
    def test_vai_para_a_pasta_do_jogo(self):
        erros, pacote = compilar("templo.nbt", MOLDE)
        self.assertEqual(erros, [])
        self.assertEqual([p for p in pacote if p.endswith("/structure/templo.nbt")], [next(p for p in pacote if "/structure/" in p)])

    def test_recusa_o_que_nao_e_molde(self):
        for nome, dados, trecho in (("templo.nbt", b"nada", "bloco de estrutura"), ("Templo.nbt", MOLDE, "nome do molde"),
                                    ("templo.toml", b"a = 1\n", ".nbt")):
            erros, _ = compilar(nome, dados)
            self.assertTrue(any(trecho in str(e) for e in erros), (nome, erros))


class SaqueDeBau(unittest.TestCase):
    def test_bau_do_jogo_recebe_a_tabela_pelos_dados(self):
        """set_loot_table recusa os baús do jogo (Ok(false)); sem o merge_data eles ficavam vazios."""
        erros, pacote = compilar("a.nbt", MOLDE, 'function run(p)\n  p:set_container_loot(p:pos(), "minecraft:chests/simple_dungeon")\nend\n')
        self.assertEqual(erros, [])
        fonte = next(d.decode() for p, d in pacote.items() if p.endswith("sm_terreno.rs"))
        corpo = fonte.split("fn set_container_loot")[1].split("\npub fn ")[0]
        self.assertIn("merge_data", corpo)
        self.assertIn('"LootTableSeed"', corpo)


if __name__ == "__main__":
    unittest.main()
