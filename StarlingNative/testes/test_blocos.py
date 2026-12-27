"""Testes dos recursos de bloco: rotation, shape, collision e seat nos blocos (1.3.0)."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))

from core.behaviors.blocks import compile_block, rotate_box  # noqa: E402
from test_hud import compilar_mod  # noqa: E402

MODELO = json.dumps({"textures": {"all": "minecraft:block/oak_planks"},
                     "elements": [{"from": [0, 0, 0], "to": [16, 8, 16],
                                   "faces": {"up": {"texture": "#all"}}}]})
BASE = 'id = "cadeira"\ntemplate = "minecraft:oak_planks"\nmodel = "assets/models/block/cadeira.json"\n'


def bloco(extra: str) -> tuple[list[str], dict, dict]:
    """Compila um bloco com o modelo de teste; devolve (erros, declaração, blockstate)."""
    files = {"assets/models/block/cadeira.json": MODELO.encode()}
    out: dict[str, bytes] = {}
    errors: list = []
    compile_block("behavior/blocks/cadeira.toml", (BASE + extra).encode(), "a", files, out, errors,
                  lambda path, msg: msg)
    decl = json.loads(out.get("data/a/sunrise/block/cadeira.json", b"{}"))
    estado = json.loads(out.get("assets/a/blockstates/cadeira.json", b"{}"))
    return errors, decl, estado


class Rotacao(unittest.TestCase):
    def test_horizontal_cria_facing_e_quatro_variantes(self):
        erros, decl, estado = bloco('rotation = "horizontal"\n')
        self.assertEqual(erros, [])
        self.assertEqual(decl["state_properties"],
                         {"facing": {"type": "enum", "values": ["north", "south", "east", "west"]}})
        giros = {k: v.get("y", 0) for k, v in estado["variants"].items()}
        self.assertEqual(giros, {"facing=north": 0, "facing=east": 90, "facing=south": 180, "facing=west": 270})

    def test_sem_rotation_continua_uma_variante(self):
        erros, decl, estado = bloco("")
        self.assertEqual(erros, [])
        self.assertNotIn("state_properties", decl)
        self.assertEqual(list(estado["variants"]), [""])

    def test_valor_invalido(self):
        erros, _, _ = bloco('rotation = "vertical"\n')
        self.assertTrue(any("rotation" in e and "horizontal" in e for e in erros), erros)

    def test_rotation_com_texture_tambem_gira(self):
        files = {"assets/textures/block/x.png": b"png"}
        out: dict[str, bytes] = {}
        errors: list = []
        compile_block("behavior/blocks/x.toml",
                      b'id = "x"\ntemplate = "minecraft:stone"\ntexture = "assets/textures/block/x.png"\nrotation = "horizontal"\n',
                      "a", files, out, errors, lambda path, msg: msg)
        self.assertEqual(errors, [])
        self.assertEqual(len(json.loads(out["assets/a/blockstates/x.json"])["variants"]), 4)


class Quebra(unittest.TestCase):
    """tool, tool_level, tags, silk_touch, fortune e count_per."""
    COMUM = 'template = "minecraft:iron_ore"\n'

    def mod(self, extra: str):
        erros, pacote = compilar_mod({"behavior/blocks/rubi.toml": self.COMUM + extra})
        return erros, {k: json.loads(v) for k, v in pacote.items() if k.startswith("data/")}

    def test_ferramenta_e_tags(self):
        erros, dados = self.mod('tool = "pickaxe"\ntool_level = "iron"\ntags = ["c:ores"]\n')
        self.assertEqual(erros, [])
        for caminho in ("minecraft/tags/block/mineable/pickaxe", "minecraft/tags/block/needs_iron_tool",
                        "c/tags/block/ores", "c/tags/item/ores"):
            self.assertEqual(dados[f"data/{caminho}.json"], {"values": ["a:rubi"]})

    def test_toque_suave_e_fortuna(self):
        erros, dados = self.mod('silk_touch = true\n[[drops]]\nitem = "minecraft:emerald"\nfortune = true\n')
        self.assertEqual(erros, [])
        sorteio, inteiro = dados["data/a/loot_table/blocks/rubi.json"]["pools"]
        self.assertEqual(sorteio["condition"]["terms"][1]["type"], "minecraft:inverted")
        self.assertEqual(sorteio["entries"][0]["modifier"][0]["formula"], "minecraft:ore_drops")
        self.assertEqual(inteiro["entries"][0]["name"], "a:rubi")
        self.assertEqual(inteiro["condition"]["type"], "minecraft:match_tool")

    def test_quantidade_por_camada(self):
        erros, dados = self.mod('[[drops]]\nitem = "minecraft:gold_nugget"\ncount = 2\ncount_per = "layers"\n')
        self.assertEqual(erros, [])
        mods = dados["data/a/loot_table/blocks/rubi.json"]["pools"][0]["entries"][0]["modifier"]
        self.assertEqual([m["count"] for m in mods], [2, 4, 6, 8, 10, 12, 14, 16])
        self.assertEqual(mods[2]["condition"]["state"], {"layers": "3"})

    def test_formato_antigo_nao_volta(self):
        # O 26.3 ignora calado as listas conditions e functions.
        _, dados = self.mod('silk_touch = true\n[[drops]]\nitem = "minecraft:coal"\ncount = [1, 3]\n')
        texto = json.dumps(dados["data/a/loot_table/blocks/rubi.json"])
        for velho in ('"conditions"', '"functions"', '"function"'):
            self.assertNotIn(velho, texto)

    def test_erros(self):
        for extra, trecho in (('tool = "sword"\n', "tool inválido"), ('tool_level = "iron"\n', "precisa de tool"),
                              ('tool = "axe"\ntool_level = "wood"\n', "tool_level inválido"),
                              ('tags = "c:ores"\n', "tags deve ser"), ('tags = ["#c:ores"]\n', "tags deve ser"),
                              ("silk_touch = true\n", "silk_touch = true só vale"), ("silk_touch = 1\n", "silk_touch deve ser"),
                              ('[[drops]]\nitem = "minecraft:coal"\nfortune = 1\n', "fortune deve ser"),
                              ('[[drops]]\nitem = "minecraft:coal"\ncount_per = "facing"\n', "count_per inválido")):
            with self.subTest(extra):
                erros, _ = self.mod(extra)
                self.assertIn(trecho, "\n".join(erros))


class EstadosProprios(unittest.TestCase):
    ESTADO = json.dumps({"variants": {"layers=1": {"model": "a:block/pilha1"}, "layers=2": {"model": "minecraft:block/stone"}}})
    TOML = ('template = "minecraft:snow"\nmodel = "assets/models/block/pilha1.json"\n'
            'blockstate = "assets/blockstates/pilha.json"\n')

    def mod(self, toml: str | None = None, estado: str | None = None, **mais):
        return compilar_mod({"behavior/blocks/pilha.toml": toml or self.TOML, "assets/models/block/pilha1.json": MODELO,
                             "assets/blockstates/pilha.json": estado or self.ESTADO, **mais})

    def test_blockstate_do_jogo(self):
        erros, pacote = self.mod()
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["assets/a/blockstates/pilha.json"]), json.loads(self.ESTADO))
        self.assertIn("assets/a/models/block/pilha1.json", pacote)
        self.assertIn("assets/a/items/pilha.json", pacote)

    def test_erros(self):
        for toml, estado, trecho in (
                (self.TOML.replace("pilha.json", "nada.json"), None, "blockstate não existe"),
                (self.TOML.replace("assets/blockstates/", "assets/"), None, "blockstate deve apontar"),
                (self.TOML.split("model =")[0] + 'blockstate = "assets/blockstates/pilha.json"\n', None, "model é obrigatório"),
                (self.TOML + 'rotation = "horizontal"\n', None, "use rotation ou blockstate"),
                (None, "{}", "variants ou multipart"), (None, '{"variants": {}}', "nenhum model"),
                (None, '{"variants": {"": {"model": "b:block/x"}}}', "use 'a:block/"),
                (None, '{"variants": {"": {"model": "a:block/x"}}}', "model não existe")):
            with self.subTest(trecho):
                erros, _ = self.mod(toml, estado)
                self.assertIn(trecho, "\n".join(erros))


class Forma(unittest.TestCase):
    def test_girar_caixa(self):
        # Uma caixa encostada no norte (z de 0 a 2) vai para o leste (x de 14 a 16) quando gira 90°.
        self.assertEqual(rotate_box([0, 0, 0, 16, 4, 2], "east"), [14, 0, 0, 16, 4, 16])
        self.assertEqual(rotate_box([0, 0, 0, 16, 4, 2], "south"), [0, 0, 14, 16, 4, 16])
        self.assertEqual(rotate_box([0, 0, 0, 16, 4, 2], "west"), [0, 0, 0, 2, 4, 16])
        self.assertEqual(rotate_box([0, 0, 0, 16, 4, 2], "north"), [0, 0, 0, 16, 4, 2])

    def test_shape_sem_rotation_vira_default_em_blocos(self):
        erros, decl, _ = bloco("shape = [[0, 0, 0, 16, 8, 16]]\n")
        self.assertEqual(erros, [])
        self.assertEqual(decl["shapes"], {"default": [[0, 0, 0, 1, 0.5, 1]]})
        self.assertNotIn("collision_shapes", decl)

    def test_shape_com_rotation_tem_uma_forma_por_lado(self):
        erros, decl, _ = bloco('rotation = "horizontal"\nshape = [[0, 0, 0, 16, 4, 2]]\n')
        self.assertEqual(erros, [])
        self.assertEqual(decl["shapes"]["properties"], ["facing"])
        self.assertEqual(decl["shapes"]["values"]["east"], [[0.875, 0, 0, 1, 0.25, 1]])
        self.assertEqual(set(decl["shapes"]["values"]), {"north", "south", "east", "west"})

    def test_collision_separada(self):
        erros, decl, _ = bloco("shape = [[0, 0, 0, 16, 16, 16]]\ncollision = [[0, 0, 0, 16, 8, 16]]\n")
        self.assertEqual(erros, [])
        self.assertEqual(decl["collision_shapes"], {"default": [[0, 0, 0, 1, 0.5, 1]]})

    def test_collision_vazia_atravessa(self):
        erros, decl, _ = bloco("collision = []\n")
        self.assertEqual(erros, [])
        self.assertEqual(decl["collision_shapes"], {"default": []})

    def test_caixa_invalida(self):
        for valor in ("[[0, 0, 0, 16, 8]]", "[[8, 0, 0, 4, 8, 16]]", '[["a", 0, 0, 16, 8, 16]]', "[[0, 0, 0, 16, 99, 16]]"):
            erros, _, _ = bloco(f"shape = {valor}\n")
            self.assertTrue(any("shape" in e for e in erros), (valor, erros))


class Assento(unittest.TestCase):
    def test_seat_valido(self):
        erros, _, _ = bloco("seat = 0.4\n")
        self.assertEqual(erros, [])

    def test_seat_fora_do_limite(self):
        for valor in ("-1", "3", '"alto"', "true"):
            erros, _, _ = bloco(f"seat = {valor}\n")
            self.assertTrue(any("seat" in e for e in erros), (valor, erros))


CADEIRA = ('id = "cadeira"\nname = "Cadeira"\ntemplate = "minecraft:oak_planks"\n'
           'model = "assets/models/block/cadeira.json"\nrotation = "horizontal"\n'
           'shape = [[2, 0, 2, 14, 10, 14]]\nseat = 0.4\n')


class MovelNoMod(unittest.TestCase):
    def arquivos(self, bloco_toml: str = CADEIRA) -> dict:
        return {"behavior/blocks/cadeira.toml": bloco_toml, "assets/models/block/cadeira.json": MODELO}

    def test_rotation_liga_a_parte_de_bloco(self):
        erros, pacote = compilar_mod(self.arquivos())
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("mod sm_bloco;", lib)
        self.assertIn('sm_bloco::register(registrar, "a", &["a:cadeira"]', lib)
        self.assertIn("src/sm_bloco.rs", pacote)

    def test_seat_senta_no_clique(self):
        erros, pacote = compilar_mod(self.arquivos())
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn right_click_block", lib)
        self.assertIn('sm_bloco::sit_on_block(host, e, p, &bloco)', lib)
        self.assertIn("sm_bloco::tick(host)", lib)
        self.assertIn('("a:cadeira", 0.4_f64)', pacote["src/sm_bloco.rs"].decode())

    def test_sem_script_nao_leva_a_ponte_dos_scripts(self):
        erros, pacote = compilar_mod(self.arquivos())
        self.assertEqual(erros, [])
        self.assertNotIn("sm_rt", pacote["src/sm_bloco.rs"].decode())

    def test_bloco_comum_nao_puxa_o_modulo(self):
        comum = 'id = "cadeira"\ntemplate = "minecraft:oak_planks"\nmodel = "assets/models/block/cadeira.json"\n'
        erros, pacote = compilar_mod(self.arquivos(comum))
        self.assertEqual(erros, [])
        self.assertNotIn("src/sm_bloco.rs", pacote)


class LigadosEstandarteECortador(unittest.TestCase):
    MANIFESTO = """format_version = 1
id = "m"
name = "M"
version = "1.0.0"
description = "d"
author = "a"
uses_geckolib = false
"""
    BLOCO = ('name = "Vidro"\ntemplate = "minecraft:chorus_plant"\nmodel = "assets/models/block/v.json"\n'
             'blockstate = "assets/blockstates/v.json"\nconnects_to = "self"\n')
    ARQUIVOS = {
        "assets/models/block/v.json": b'{"parent": "minecraft:block/cube_all", "textures": {"all": "minecraft:block/glass"}}',
        "assets/blockstates/v.json": b'{"multipart": [{"apply": {"model": "m:block/v"}}]}',
    }

    def test_bloco_que_se_liga(self):
        erros, pacote = compilar_mod({"manifest.toml": self.MANIFESTO, "behavior/blocks/v.toml": self.BLOCO, **self.ARQUIVOS})
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["data/m/sunrise/block/v.json"])["connects_to"], "#m:connects/v")
        self.assertEqual(json.loads(pacote["data/m/tags/block/connects/v.json"])["values"], ["m:v"])
        ruim = self.BLOCO.replace("chorus_plant", "glass")
        self.assertTrue(compilar_mod({"manifest.toml": self.MANIFESTO, "behavior/blocks/v.toml": ruim, **self.ARQUIVOS})[0])

    def test_textura_animada(self):
        from test_equipamento import png
        bloco = 'name = "Brasa"\ntemplate = "minecraft:stone"\ntexture = "assets/textures/block/b.png"\n'
        meta = "assets/textures/block/b.png.mcmeta"
        base = {"manifest.toml": self.MANIFESTO, "behavior/blocks/b.toml": bloco, "assets/textures/block/b.png": png(16, 64)}
        erros, pacote = compilar_mod({**base, meta: b'{"animation": {"frametime": 4, "frames": [0, 1, {"index": 3, "time": 9}]}}'})
        self.assertEqual(erros, [])
        self.assertIn("assets/m/textures/block/b.png.mcmeta", pacote)
        for ruim in (b"{", b"[]", b"{}", b'{"animation": {"frametime": 0}}', b'{"animation": {"frames": [4]}}', b'{"animation": {"height": 48}}'):
            self.assertTrue(compilar_mod({**base, meta: ruim})[0], ruim)
        self.assertTrue(compilar_mod({**base, "assets/textures/block/outra.png.mcmeta": b'{"animation": {}}'})[0])

    def test_sons_proprios(self):
        from sons import ogg
        from test_equipamento import png
        bloco = 'name = "Ouro"\ntemplate = "minecraft:stone"\ntexture = "assets/textures/block/o.png"\n'
        som = 'sounds = { like = "minecraft:iron_chain", step = "pisa", break = "minecraft:block.stone.break" }\n'
        base = {"manifest.toml": self.MANIFESTO, "assets/textures/block/o.png": png(16, 16),
                "assets/sounds.json": b'{"pisa": {"sounds": ["m:pisa"]}}', "assets/sounds/pisa.ogg": ogg()}
        erros, pacote = compilar_mod({**base, "behavior/blocks/o.toml": bloco + som})
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["data/m/sunrise/block/o.json"])["properties"]["sounds"], "minecraft:iron_chain")
        lib = pacote["src/lib.rs"].decode()
        self.assertIn('sm_som::Sons::new([Some("minecraft:block.stone.break"), Some("m:pisa"), None, None, None])', lib)
        for ruim in ('sounds = { like = "minecraft:stone" }\n', 'sounds = { pisar = "pisa" }\n', 'sounds = { step = "nao_existe" }\n',
                     'sounds = { step = "pisa", like = "m:o" }\n'):
            self.assertTrue(compilar_mod({**base, "behavior/blocks/o.toml": bloco + ruim})[0], ruim)

    def test_estandarte_e_cortador(self):
        from test_equipamento import png
        toml = 'name = "Dragon"\ntexture = "assets/textures/entity/banner/d.png"\nshield_texture = "assets/textures/entity/shield/d.png"\n'
        corte = 'type = "stonecutting"\ningredients = "minecraft:stone"\nresult = "minecraft:stone_bricks"\ncount = 2\n'
        base = {"manifest.toml": self.MANIFESTO, "behavior/banner_patterns/d.toml": toml, "behavior/recipes/corte.toml": corte,
                "assets/textures/entity/banner/d.png": png(64, 64), "assets/textures/entity/shield/d.png": png(64, 64)}
        erros, pacote = compilar_mod(base)
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["data/m/banner_pattern/d.json"])["asset_id"], "m:d")
        self.assertIn("block.m.banner.d.red", json.loads(pacote["assets/m/lang/en_us.json"]))
        receita = json.loads(pacote["data/m/recipe/corte.json"])
        self.assertEqual((receita["type"], receita["result"]["count"]), ("minecraft:stonecutting", 2))
        self.assertTrue(compilar_mod({**base, "behavior/recipes/corte.toml": corte + 'experience = 1.0\n'})[0])


if __name__ == "__main__":
    unittest.main()


class GatilhosNovos(unittest.TestCase):
    """Os 10 gatilhos da 1.3.0 ligam o hook certo e acham o jogador do jeito certo."""

    def compilar(self, gatilho):
        arquivos = {
            "manifest.toml": 'format_version = 1\nid = "a"\nname = "A"\nversion = "0.1.0"\n'
                             'description = "a"\nauthors = ["a"]\nuses_geckolib = false\n',
            "behavior/func/f.toml": f'script = "scripts/func/f.lua"\n\n[[trigger]]\ntype = "{gatilho}"\n',
            "behavior/scripts/func/f.lua": 'function run(jogador)\n  jogador:tell("oi")\nend\n',
        }
        erros, pacote = compilar_mod(arquivos)
        self.assertEqual(erros, [])
        return pacote["src/lib.rs"].decode()

    def test_cada_gatilho_liga_seu_hook(self):
        casos = {
            "kill": ("fn living_death_post(", "event.credited_player.and_then"),
            "armor_hurt": ("fn armor_hurt(", "event.player.and_then"),
            "feed": ("fn entity_enter_love_mode(", "event.player.and_then"),
            "breed": ("fn baby_entity_spawn(", "event.player.and_then"),
            "food_change": ("fn food_level_changed(", "if event.to == event.from"),
            "close_container": ("fn player_container_close(", "Some(event.player)"),
            "tnt": ("fn tnt_primed(", "event: &mut TntPrimedEvent)"),
            "lightning": ("fn lightning_strike(", "event.player.and_then"),
            "break_hanging": ("fn hanging_break(", "event.player.and_then"),
            "world_loaded": ("fn player_client_loaded_world(", "host.player(event.player)"),
        }
        for gatilho, (hook, detalhe) in casos.items():
            with self.subTest(gatilho):
                lib = self.compilar(gatilho)
                self.assertIn(hook, lib)
                self.assertIn(detalhe, lib)
