"""Montarias: `seats` no mob e `:move_input()` no script."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO  # noqa: E402

MOB = 'name = "Montaria"\nbase = "minecraft:wolf"\n%s\n'
LUA = """function on_tick(mob)
  for _, jogador in ipairs(mob:passengers()) do
    mob:set_velocity(jogador:move_input())
  end
end
"""


def compilar(topo: str = "", lua: str | None = None):
    base = {"manifest.toml": MANIFESTO, "behavior/mobs/montaria.toml": MOB % topo}
    if lua:
        base["behavior/scripts/mobs/montaria.lua"] = lua
    return compilar_mod(base)


class Montaria(unittest.TestCase):
    def test_lugares_viram_dados(self):
        erros, pacote = compilar("seats = [[0, 1.2, 0.3], [0, 1, -0.6]]")
        self.assertEqual(erros, [])
        (dados,) = [v for k, v in pacote.items() if k.endswith("entity_type/montaria.json")]
        self.assertEqual(json.loads(dados)["passenger_attachments"], [[0, 1.2, 0.3], [0, 1, -0.6]])

    def test_lugares_errados(self):
        for ruim in ("[]", "[0, 1, 0]", "[[0, 1]]", "[[0, 40, 0]]", '[["a", 1, 0]]', "1", "[[true, 1, 0]]"):
            with self.subTest(ruim):
                erros, _ = compilar(f"seats = {ruim}")
                self.assertIn("seats deve ser uma lista", "\n".join(map(str, erros)))

    def test_move_input_liga_cliente_e_servidor(self):
        erros, pacote = compilar(lua=LUA)
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        for trecho in ("mod sm_controle;", 'sm_controle::register(registrar, "joias");', "sm_controle::tick(host);",
                       "sm_controle::ler(event.input);", "sm_controle::reset();"):
            self.assertIn(trecho, lib)

    def test_sem_move_input_nada_entra(self):
        erros, pacote = compilar(lua="function on_tick(mob)\n  mob:stop()\nend\n")
        self.assertEqual(erros, [])
        self.assertNotIn("src/sm_controle.rs", pacote)
        self.assertNotIn("movement_input_update", pacote["src/lib.rs"].decode())


if __name__ == "__main__":
    unittest.main()
