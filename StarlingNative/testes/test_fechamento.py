"""Livros, conquistas, profissões, casas de vila e a tela própria dos menus."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_equipamento import png  # noqa: E402
from test_variantes import compilar  # noqa: E402

GUI = {"assets/textures/gui/book.png": png(64, 64)}
LIVRO = '''title = "Livro"
texture = "assets/textures/gui/book.png"
size = [390, 245]
[[chapters]]
id = "a"
title = "Capítulo"
pages = ["linha 1\\nlinha 2", "outra"]
images = [{ page = 2, texture = "assets/textures/gui/book.png", area = [0, 0, 8, 8], at = [10, 20, 16, 16] }]
items = [{ item = ["minecraft:stone", "minecraft:dirt"], at = [30, 40], size = 32 }]
'''
ABRIR = 'function on_interact(mob, item, player)\n  player:open_book("guia", "a")\nend\n'
BLOCO = 'name = "Mesa"\ntemplate = "minecraft:stone"\nmodel = "assets/models/block/mesa.json"\n'
MODELO = json.dumps({"parent": "minecraft:block/cube_all", "textures": {"all": "minecraft:block/stone"}}).encode()
MESA = {"behavior/blocks/mesa.toml": BLOCO, "assets/models/block/mesa.json": MODELO}
TELA = '''title = "Mesa"
[[buttons]]
id = "a"
text = "A"
[screen]
texture = "assets/textures/gui/book.png"
size = [64, 40]
slots = [[4, 4, 30, 10]]
button = [0, 40, 30, 10]
button_hover = [0, 50, 30, 10]
button_empty = [30, 40, 30, 10]
items = [{ item = "minecraft:stone", at = [40, 4] }]
'''


class Fechamento(unittest.TestCase):
    def certo(self, extras, lua=None):
        erros, pacote = compilar("", lua=lua, **extras)
        self.assertEqual([str(e) for e in erros], [])
        return pacote

    def recusa(self, trecho, extras, lua=None):
        erros, _ = compilar("", lua=lua, **extras)
        self.assertTrue(any(trecho in str(e) for e in erros), [str(e) for e in erros])

    def test_livro(self):
        p = self.certo({**GUI, "behavior/books/guia.toml": LIVRO}, ABRIR)
        fonte = p["src/sm_livro.rs"].decode()
        self.assertIn('(1, "joias:gui/book", [0.0, 0.0, 8.0, 8.0], [10.0, 20.0, 16.0, 16.0])', fonte)
        self.assertIn('(0, &["minecraft:stone", "minecraft:dirt"], [30.0, 40.0], 32.0)', fonte)
        self.assertIn("sm_livro::register(registrar);", p["src/lib.rs"].decode())
        self.assertEqual(json.loads(p["data/joias/sunrise/menu/book.json"]), {"slots": 0, "player_inventory": False})
        lang = json.loads(p["assets/joias/lang/en_us.json"])
        self.assertEqual(lang["joias.book.guia.a.0"], "linha 1\nlinha 2")

    def test_livro_recusas(self):
        self.recusa("PNG de assets/textures/gui/", {"behavior/books/guia.toml": LIVRO})
        self.recusa("página do capítulo", {**GUI, "behavior/books/guia.toml": LIVRO.replace("page = 2", "page = 3")})
        self.recusa("não existe em behavior/books/", {}, ABRIR)

    def test_conquistas(self):
        base = {"behavior/advancements/root.toml": 'title = "R"\ndescription = "d"\nicon = "minecraft:stone"\nbackground = "gui/book"\n[when]\njoined = true\n',
                "behavior/advancements/kill.toml": 'title = "K"\ndescription = "d"\nicon = "minecraft:stone"\nparent = "root"\nframe = "goal"\n[when]\nkilled = ["vulto"]\n',
                "behavior/advancements/feito.toml": 'title = "F"\ndescription = "d"\nicon = "minecraft:stone"\nparent = "kill"\n', **GUI}
        p = self.certo(base)
        k = json.loads(p["data/joias/advancement/kill.json"])
        self.assertEqual(k["parent"], "joias:root")
        self.assertEqual(k["criteria"]["killed_0"]["conditions"]["entity"]["predicate"], {"minecraft:entity_type": "joias:vulto"})
        self.assertEqual(json.loads(p["data/joias/advancement/feito.json"])["criteria"], {"script": {"trigger": "minecraft:impossible"}})
        self.assertEqual(json.loads(p["data/joias/advancement/root.json"])["display"]["background"], "joias:gui/book")
        self.recusa("precisa de background", {"behavior/advancements/root.toml": base["behavior/advancements/feito.toml"].replace('parent = "kill"\n', "")})
        self.recusa("não existe no starmod", {**base, "behavior/advancements/kill.toml": base["behavior/advancements/kill.toml"].replace("vulto", "nada")})
        self.recusa("dá a volta", {"behavior/advancements/a.toml": base["behavior/advancements/feito.toml"].replace("kill", "a")})

    def test_profissao(self):
        prof = {**MESA, "assets/textures/entity/villager/profession/escriba.png": png(64, 64),
                "behavior/professions/escriba.toml": 'name = "Escriba"\nworkstation = "mesa"\n',
                "behavior/trades/escriba.toml": 'profession = "escriba"\n[[trades]]\nlevel = 2\nwants = "minecraft:paper"\ngives = "minecraft:emerald"\n'}
        p = self.certo(prof)
        self.assertEqual(json.loads(p["data/joias/trade_set/escriba/level_2.json"])["trades"], "#joias:escriba/level_2")
        self.assertIn("data/joias/tags/villager_trade/escriba/level_2.json", p)
        lib = p["src/lib.rs"].decode()
        self.assertIn("fn register_villager_professions", lib)
        self.assertIn('(2, mod_api::TradeSetKey(mod_api::Identifier::parse("joias:escriba/level_2")?))', lib)
        self.assertEqual(json.loads(p["assets/joias/lang/en_us.json"])["entity.minecraft.villager.joias:escriba"], "Escriba")
        self.recusa("falta a roupa", {k: v for k, v in prof.items() if not k.endswith(".png")})

    def test_saque_no_bau_do_jogo(self):
        saque = 'add_to = ["minecraft:chests/simple_dungeon"]\nchance = 0.35\n[[items]]\nitem = "minecraft:paper"\n'
        lib = self.certo({"behavior/loot/papel.toml": saque})["src/lib.rs"].decode()
        self.assertIn("fn loot_table_load", lib)
        self.assertIn('"minecraft:chests/simple_dungeon" => &["{', lib)
        self.assertIn('\\"value\\": \\"joias:papel\\", \\"weight\\": 3500', lib)
        self.recusa("chance só vale com add_to", {"behavior/loot/papel.toml": 'chance = 1\n[[items]]\nitem = "minecraft:paper"\n'})
        self.recusa("chance deve ser", {"behavior/loot/papel.toml": saque.replace("0.35", "2")})

    def test_casa_de_vila(self):
        self.recusa("structure é obrigatório", {"behavior/village_houses/a.toml": 'structure = "a"\nvillages = ["snowy"]\n'})

    def test_tela_do_menu(self):
        lua = 'function on_interact(mob, item, player)\n  player:show_form("shop")\nend\n'
        extras = {**GUI, "behavior/forms/shop.toml": TELA, "behavior/scripts/forms/shop.lua": "function on_submit(player, button, values)\n  player:tell(button)\nend\n"}
        p = self.certo(extras, lua)
        self.assertIn("lugares: &[[4.0, 4.0, 30.0, 10.0]]", p["src/sm_form_tela.rs"].decode())
        self.assertIn("sm_form_tela::tela_de(menu)", p["src/sm_form.rs"].decode())
        self.assertIn("in sm_form_tela::toques()", p["src/lib.rs"].decode())
        self.recusa("tire os [[inputs]]", {**extras, "behavior/forms/shop.toml": TELA + '[[inputs]]\nid = "n"\ntype = "toggle"\nlabel = "x"\n'}, lua)


if __name__ == "__main__":
    unittest.main()
