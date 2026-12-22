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
from test_interface import compilar_mod  # noqa: E402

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


if __name__ == "__main__":
    unittest.main()


class GatilhosNovos(unittest.TestCase):
    """Os 10 gatilhos da 1.3.0 ligam o hook certo e acham o jogador do jeito certo."""

    def compilar(self, gatilho):
        arquivos = {
            "manifest.toml": 'format_version = 1\nid = "a"\nname = "A"\nversion = "0.1.0"\n'
                             'description = "a"\nauthors = ["a"]\nuses_geckolib = false\n',
            "behavior/func/f.toml": f'[func]\nscript = "scripts/func/f.lua"\n\n[[trigger]]\ntype = "{gatilho}"\n',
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
