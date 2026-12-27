"""O item na mão ([visual.held_item]), o baú de mob (:open_storage) e menus com só alguns botões."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_variantes import compilar  # noqa: E402

MAO = '[visual.held_item]\nbone = "body"\n'
MENU = {"behavior/forms/shop.toml": 'title = "Loja"\n[[buttons]]\nid = "a"\ntext = "A"\n[[buttons]]\nid = "b"\ntext = "B"\n',
        "behavior/scripts/forms/shop.lua": "function on_submit(player, button, values)\n  player:tell(button)\nend\n"}


class MaoEBau(unittest.TestCase):
    def recusa(self, trecho, extra):
        erros, _ = compilar(extra, lua=None)
        self.assertTrue(any(trecho in str(e) for e in erros), erros)

    def test_item_na_mao(self):
        erros, pacote = compilar(MAO + 'offset = [0, -16, 8]\ndisplay = "ground"\n[visual.offhand_item]\nbone = "body"\n', lua=None)
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn('.at_bone("body", |e, draw| sm_mao::desenhar', lib)
        self.assertIn("lugar: [0.0, -1.0, 0.5]", lib)
        self.assertIn("ItemDisplayContext::Ground", lib)
        self.assertIn("ThirdPersonLeftHand", lib)
        self.assertIn("sm_mao::client_tick(host);", lib)
        self.assertIn("src/sm_mao.rs", pacote)

    def test_sem_item_nada_entra(self):
        _, pacote = compilar("", lua=None)
        self.assertNotIn("src/sm_mao.rs", pacote)

    def test_recusas(self):
        self.recusa("bone é obrigatório", "[visual.held_item]\nscale = 1\n")
        self.recusa("o osso 'braco'", '[visual.held_item]\nbone = "braco"\n')
        self.recusa("três números", MAO + "offset = [1, 2]\n")
        self.recusa("scale deve ser", MAO + "scale = 0\n")
        self.recusa("display deve ser", MAO + 'display = "mao"\n')

    def test_bau_de_mob(self):
        erros, pacote = compilar("", lua='function on_interact(mob, item, player)\n  mob:open_storage(player, 2, "Bolsa")\nend\n'
                                         "function on_death(mob)\n  mob:drop_storage()\nend\n")
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        for linha in ("sm_guarda::register(registrar);", "sm_guarda::reset();", "sm_guarda::abriu(host", "sm_guarda::fechou(u)"):
            self.assertIn(linha, lib)
        menus = [p for p in pacote if "/sunrise/menu/mob_storage_" in p]
        self.assertEqual(len(menus), 6)
        self.assertNotIn("/*MOD*/", pacote["src/sm_guarda.rs"].decode())

    def test_mob_dentro_do_item(self):
        erros, pacote = compilar("", lua='function on_interact(mob, item, player)\n  if mob:pack_into("minecraft:stick", mob:name()) then return end\n'
                                         "  local novo = player:unpack_held(player:pos())\nend\n")
        self.assertEqual(erros, [])
        self.assertIn("mod sm_embrulho;", pacote["src/lib.rs"].decode())
        self.assertIn("pub fn pack_into", pacote["src/sm_embrulho.rs"].decode())

    def test_menu_com_alguns_botoes(self):
        erros, pacote = compilar("", lua='function on_interact(mob, item, player)\n  player:show_form("shop", "Oi", "a")\nend\n', **MENU)
        self.assertEqual(erros, [])
        fonte = pacote["src/sm_form.rs"].decode()
        self.assertIn('botoes: &["a", "b"]', fonte)
        self.assertEqual(fonte.count("minecraft:run_command"), 2)
        self.assertNotIn("SM_", fonte.split("static ABERTOS")[0].split("MENUS")[1])


if __name__ == "__main__":
    unittest.main()
