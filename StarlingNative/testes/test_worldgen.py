"""behavior/worldgen/: minérios que nascem no mundo."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402

MANIFESTO = ('format_version = 1\nid = "joias"\nname = "Joias"\nversion = "0.1.0"\n'
             'description = "a"\nauthors = ["a"]\nuses_geckolib = false\n')
BLOCO = 'name = "Minério"\ntemplate = "minecraft:iron_ore"\n'
RUBI = ('block = "ruby_ore"\nbiomes = "#minecraft:is_overworld"\nheight = [-64, 16]\n'
        "vein_size = 6\nper_chunk = 4\n")


def compilar(toml: str, **outros):
    return compilar_mod({
        "manifest.toml": MANIFESTO,
        "behavior/blocks/ruby_ore.toml": BLOCO,
        "behavior/blocks/deepslate_ruby_ore.toml": BLOCO,
        "behavior/worldgen/ruby.toml": toml,
        **outros,
    })


class Minerios(unittest.TestCase):
    def gerado(self, toml: str) -> tuple[dict, dict, dict]:
        erros, pacote = compilar(toml)
        self.assertEqual(erros, [])
        return tuple(json.loads(pacote[f"data/joias/{p}.json"]) for p in (
            "worldgen/feature/ore_ruby", "worldgen/placed_feature/ore_ruby", "neoforge/biome_modifier/ore_ruby"))

    def test_formato_que_o_starling_le(self):
        # O mesmo desenho de content_root_generates_a_biome_modifier_ore, do código do Starling.
        minerio, lugar, bioma = self.gerado(RUBI)
        alvo = lambda tag: {"target": {"predicate_type": "minecraft:tag_match", "tag": tag}, "state": "joias:ruby_ore"}
        self.assertEqual(minerio, {
            "type": "minecraft:ore", "size": 6, "discard_chance_on_air_exposure": 0.0,
            "targets": [alvo("minecraft:stone_ore_replaceables"), alvo("minecraft:deepslate_ore_replaceables")]})
        self.assertEqual(lugar, {"feature": "joias:ore_ruby", "placement": [
            {"type": "minecraft:count", "count": 4}, {"type": "minecraft:in_square"},
            {"type": "minecraft:height_range", "height": {"type": "minecraft:uniform", "min_inclusive": {"absolute": -64},
                                                          "max_inclusive": {"absolute": 16}}},
            {"type": "minecraft:biome"}]})
        self.assertEqual(bioma, {"type": "neoforge:add_features", "biomes": "#minecraft:is_overworld",
                                 "features": "joias:ore_ruby", "step": "underground_ores"})

    def test_bloco_de_ardosia(self):
        minerio, _, _ = self.gerado(RUBI + 'deepslate_block = "deepslate_ruby_ore"\n')
        self.assertEqual([a["state"] for a in minerio["targets"]], ["joias:ruby_ore", "joias:deepslate_ruby_ore"])

    def test_outro_bloco_para_substituir(self):
        minerio, _, _ = self.gerado(RUBI + 'replaces = ["minecraft:netherrack", "#minecraft:base_stone_nether"]\n')
        self.assertEqual([a["target"] for a in minerio["targets"]], [
            {"predicate_type": "minecraft:block_match", "block": "minecraft:netherrack"},
            {"predicate_type": "minecraft:tag_match", "tag": "minecraft:base_stone_nether"}])

    def test_bloco_do_jogo(self):
        minerio, _, _ = self.gerado(RUBI.replace('"ruby_ore"', '"minecraft:diamond_ore"'))
        self.assertEqual(minerio["targets"][0]["state"], "minecraft:diamond_ore")

    def test_erros(self):
        casos = {
            RUBI.replace('"ruby_ore"', '"rubi"'): "não existe em behavior/blocks/",
            RUBI + 'deepslate_block = "outro"\n': "não existe em behavior/blocks/",
            RUBI.replace('block = "ruby_ore"\n', ""): "block obrigatório",
            RUBI.replace('biomes = "#minecraft:is_overworld"\n', ""): "biomes obrigatório",
            RUBI.replace("[-64, 16]", "[16, -64]"): "height",
            RUBI.replace("[-64, 16]", "[1, 2, 3]"): "height",
            RUBI.replace("[-64, 16]", "[-9999, 3]"): "height",
            RUBI.replace("vein_size = 6", "vein_size = 65"): "vein_size",
            RUBI.replace("vein_size = 6", "vein_size = true"): "vein_size",
            RUBI.replace("per_chunk = 4", "per_chunk = 0"): "per_chunk",
            RUBI + "replaces = []\n": "replaces",
            RUBI + 'replaces = "pedra"\n': "replaces",
            RUBI + 'replaces = "minecraft:stone"\ndeepslate_block = "deepslate_ruby_ore"\n': "não combina",
            RUBI + "veins = 3\n": "veins",
        }
        for toml, trecho in casos.items():
            with self.subTest(trecho, toml=toml):
                erros, _ = compilar(toml)
                self.assertTrue(any(trecho in e for e in erros), erros)

    def test_id_repetido(self):
        erros, _ = compilar(RUBI, **{"behavior/worldgen/outro.toml": 'id = "ruby"\n' + RUBI})
        self.assertTrue(any("duplicado" in e for e in erros), erros)

    def test_lista_com_tag_vira_or(self):
        """Lista com #tag dentro não é um conjunto válido: o Starling pula a regra ("not a biome holder") e o mob nunca nasce."""
        lista = '["minecraft:desert", "#minecraft:is_forest"]'
        quer = {"type": "neoforge:or", "values": ["minecraft:desert", "#minecraft:is_forest"]}
        regra = f'biomes = {lista}\nmob = "minecraft:cow"\nweight = 1\nmin_count = 1\nmax_count = 1\n'
        tira = f'operation = "remove_spawns"\nbiomes = ["minecraft:desert", "minecraft:plains"]\nentity_types = {lista}\n'
        erros, p = compilar(RUBI.replace('"#minecraft:is_overworld"', lista),
                            **{"behavior/spawn_rules/vaca.toml": regra, "behavior/spawn_rules/tira.toml": tira})
        self.assertEqual(erros, [])
        ler = lambda nome: json.loads(p[f"data/joias/neoforge/biome_modifier/{nome}.json"])  # noqa: E731
        self.assertEqual((ler("vaca")["biomes"], ler("ore_ruby")["biomes"], ler("tira")["entity_types"]), (quer, quer, quer))
        self.assertEqual(ler("tira")["biomes"], ["minecraft:desert", "minecraft:plains"])

    def test_nao_apaga_regra_de_spawn(self):
        regra = 'biomes = "minecraft:plains"\nmob = "minecraft:cow"\nweight = 1\nmin_count = 1\nmax_count = 1\n'
        erros, _ = compilar(RUBI, **{"behavior/spawn_rules/ore_ruby.toml": regra})
        self.assertTrue(any("ore_ruby" in e for e in erros), erros)



class Saques(unittest.TestCase):
    def compilar(self, toml: str):
        return compilar_mod({"manifest.toml": MANIFESTO, "behavior/loot/tesouro.toml": toml})

    def test_formato_que_o_jogo_le(self):
        erros, pacote = self.compilar('rolls = [1, 4]\n[[items]]\nitem = "minecraft:diamond_sword"\ncount = 1\n'
                                      'enchant = [20, 30]\nweight = 5\n[[items]]\nweight = 2\n')
        self.assertEqual(erros, [])
        saque = json.loads(pacote["data/joias/loot_table/tesouro.json"])["pools"][0]
        self.assertEqual(saque["rolls"], {"type": "minecraft:uniform", "min": 1, "max": 4})
        espada, nada = saque["entries"]
        self.assertEqual([m["type"] for m in espada["modifier"]], ["minecraft:set_count", "minecraft:enchant_with_levels"])
        self.assertEqual((espada["weight"], nada), (5, {"type": "minecraft:empty", "weight": 2}))

    def test_erros(self):
        for toml, trecho in {"rolls = 1\n": "items obrigatório", '[[items]]\nitem = "x y"\n': "id de um item",
                             '[[items]]\nitem = "a"\ncount = [3, 1]\n': "count", "[[items]]\ncount = 2\n": "precisam de item",
                             '[[items]]\nitem = "a"\nweight = [1, 2]\n': "um número só"}.items():
            with self.subTest(trecho):
                erros, _ = self.compilar(toml)
                self.assertTrue(any(trecho in e for e in erros), erros)


if __name__ == "__main__":
    unittest.main()
