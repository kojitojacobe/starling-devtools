"""Etapa 2: armadura com bônus de conjunto, trocas de aldeão, comida e situações de animação."""
from __future__ import annotations

import json
import re
import struct
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from core.behaviors import controls  # noqa: E402
from core.native.librs import STATE_CONDITIONS  # noqa: E402
from core.script import api  # noqa: E402
from test_blocos import compilar_mod  # noqa: E402

MANIFESTO = ('format_version = 1\nid = "joias"\nname = "Joias"\nversion = "0.1.0"\n'
             'description = "a"\nauthors = ["a"]\nuses_geckolib = false\n')


def png(w: int, h: int) -> bytes:
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", w, h) + b"\x08\x06\0\0\0" + b"\0" * 20


def peca(slot: str, resto: str = "", material: str = "ruby") -> str:
    return f'name = "Peça"\n[armor]\nslot = "{slot}"\nmaterial = "{material}"\n{resto}'


def compilar(**arquivos):
    base = {"manifest.toml": MANIFESTO, "assets/textures/armor/ruby.png": png(64, 32),
            "assets/textures/armor/ruby_legs.png": png(64, 32)}
    base.update({k: v for k, v in arquivos.pop("arquivos", {}).items()})
    base.update({f"behavior/items/{n}.toml": t for n, t in arquivos.items()})
    return compilar_mod(base)


class Base(unittest.TestCase):
    def recusa(self, trecho: str, **arquivos):
        erros, _ = compilar(**arquivos)
        self.assertIn(trecho, "\n".join(str(e) for e in erros))


class Armadura(Base):
    def test_peca_completa(self):
        erros, pacote = compilar(elmo=peca("head", 'defense = 3\ntoughness = 2\nrepair_item = "ruby"\n'),
                                 calca=peca("legs", "defense = 6\n"))
        self.assertEqual(erros, [])
        elmo = json.loads(pacote["data/joias/sunrise/item/elmo.json"])
        self.assertEqual(elmo["template"], "minecraft:iron_helmet")
        c = elmo["components"]
        self.assertEqual((c["minecraft:equippable"]["slot"], c["minecraft:equippable"]["asset_id"]), ("head", "joias:ruby"))
        self.assertEqual(c["minecraft:repairable"], {"items": "joias:ruby"})
        self.assertEqual([(m["type"], m["amount"], m["slot"], m["id"]) for m in c["minecraft:attribute_modifiers"]],
                         [("minecraft:armor", 3.0, "head", "minecraft:armor.helmet"),
                          ("minecraft:armor_toughness", 2.0, "head", "minecraft:armor.helmet")])
        visual = json.loads(pacote["assets/joias/equipment/ruby.json"])
        self.assertEqual(visual, {"layers": {k: [{"texture": "joias:ruby"}] for k in ("humanoid", "humanoid_leggings")}})
        for camada in visual["layers"]:
            self.assertIn(f"assets/joias/textures/entity/equipment/{camada}/ruby.png", pacote)
        self.assertEqual(json.loads(pacote["data/minecraft/tags/item/head_armor.json"]), {"values": ["joias:elmo"]})
        self.assertNotIn("src/sm_armadura.rs", pacote)

    def test_material_do_jogo_dispensa_textura(self):
        erros, pacote = compilar(elmo=peca("head", material="minecraft:diamond"))
        self.assertEqual(erros, [])
        self.assertIn("minecraft:diamond", str(pacote["data/joias/sunrise/item/elmo.json"]))
        self.assertFalse([p for p in pacote if "/equipment/" in p])

    def test_bonus_do_conjunto(self):
        bonus = '[armor.set_bonus]\neffects = [{ effect = "minecraft:speed", level = 2 }]\n'
        erros, pacote = compilar(elmo=peca("head"), bota=peca("feet", bonus))
        self.assertEqual(erros, [])
        rust = str(pacote["src/sm_armadura.rs"])
        self.assertRegex(rust, r"Head, &\[.{0,2}joias:elmo")
        self.assertRegex(rust, r"minecraft:speed.{0,2}, 1\)")
        self.assertIn("sm_armadura::tick(host)", str(pacote["src/lib.rs"]))

    def test_erros(self):
        bonus = '[armor.set_bonus]\neffects = [{ effect = "minecraft:speed" }]\n'
        self.recusa("slot obrigatório: head, chest, legs, feet", x=peca("cabeca"))
        self.recusa("falta a textura do corpo em assets/textures/armor/prata.png", x=peca("head", material="prata"))
        self.recusa("material do jogo desconhecido", x=peca("head", material="minecraft:ruby"))
        self.recusa("defense deve ser um número de 0 a 30", x=peca("head", "defense = 99\n"))
        self.recusa("tem uma peça só", x=peca("head", bonus))
        self.recusa("escreva em uma peça só", x=peca("head", bonus), y=peca("feet", bonus))
        self.recusa("campo desconhecido 'defence'", x=peca("head", "defence = 2\n"))
        self.recusa("use 64x32", arquivos={"assets/textures/armor/ruby.png": png(64, 64)}, x=peca("head"))


class Trocas(Base):
    RUBI = 'template = "minecraft:emerald"\n'

    def trocar(self, corpo: str, profissao: str = "farmer"):
        return compilar(ruby=self.RUBI, arquivos={
            "behavior/trades/loja.toml": f'profession = "{profissao}"\n[[trades]]\n{corpo}'})

    def test_formato_do_jogo(self):
        erros, pacote = self.trocar('level = 3\nwants = { item = "minecraft:emerald", count = 5 }\n'
                                    'also_wants = "ruby"\ngives = { item = "ruby", count = 2 }\nmax_uses = 4\nxp = 10\n')
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["data/joias/villager_trade/loja_1.json"]), {
            "wants": {"id": "minecraft:emerald", "count": 5}, "additional_wants": {"id": "joias:ruby", "count": 1},
            "gives": {"id": "joias:ruby", "count": 2}, "max_uses": 4, "xp": 10, "reputation_discount": 0.05})
        self.assertEqual(json.loads(pacote["data/minecraft/tags/villager_trade/farmer/level_3.json"]),
                         {"values": ["joias:loja_1"]})

    def test_comerciante_ambulante(self):
        erros, pacote = self.trocar('pool = "uncommon"\nwants = "minecraft:emerald"\ngives = "ruby"\n', "wandering_trader")
        self.assertEqual(erros, [])
        self.assertIn("data/minecraft/tags/villager_trade/wandering_trader/uncommon.json", pacote)

    def test_erros(self):
        par = 'wants = "minecraft:emerald"\ngives = "ruby"\n'
        for corpo, profissao, trecho in (
                (par, "fazendeiro", "profession obrigatório: armorer"),
                (par + "level = 6\n", "farmer", "level deve ser um inteiro de 1 a 5"),
                (par + 'pool = "common"\n', "farmer", "use level"),
                (par + "level = 1\n", "wandering_trader", "use pool"),
                ('wants = "minecraft:emerald"\n', "farmer", "gives obrigatório"),
                ('wants = "esmeralda"\ngives = "ruby"\n', "farmer", "o item 'esmeralda' não existe"),
                ('wants = { item = "ruby", count = 65 }\ngives = "ruby"\n', "farmer", "count deve ser um inteiro de 1 a 64")):
            with self.subTest(trecho):
                erros, _ = self.trocar(corpo, profissao)
                self.assertIn(trecho, "\n".join(str(e) for e in erros))


class Animacoes(unittest.TestCase):
    def test_toda_situacao_tem_condicao_e_lugar_na_ordem(self):
        self.assertEqual(set(controls.STATE_ORDER), set(controls.STATES) - {"idle"})
        self.assertEqual(len(controls.STATE_ORDER), len(set(controls.STATE_ORDER)))
        self.assertEqual(set(STATE_CONDITIONS), set(controls.STATES) - {"idle"})
        self.assertLessEqual(len(controls.SERVER_STATES), 32)

    def test_o_servidor_calcula_todas_as_dele(self):
        rust = (RAIZ / "core/script/estado.rs").read_text(encoding="utf-8")
        calculadas = set(re.findall(r'^        "(\w+)" =>', rust, re.M))
        self.assertEqual(calculadas, set(controls.SERVER_STATES))

    def test_attack_aponta_o_nome_certo(self):
        erros: list = []
        controls.parse_control("behavior/controls/x.toml", b'mob = "x"\n[when]\nidle = "a"\nmoving = "a"\nattack = "a"\n', erros)
        self.assertIn("'attacking'", str(erros[0]))


class Comida(unittest.TestCase):
    def test_mais_de_cinquenta_metodos(self):
        self.assertGreaterEqual(len([m for m in api.METHODS.values() if "sm_comida::" in m.rust]), 50)


if __name__ == "__main__":
    unittest.main()
