"""Overlays, tremor da câmera e vista de outro ponto."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO, png  # noqa: E402

FUNCAO = 'script = "scripts/func/teste.lua"\n[[trigger]]\ntype = "command"\ncommand = "teste"\n'


def compilar(corpo: str, **arquivos):
    return compilar_mod({"manifest.toml": MANIFESTO, "behavior/func/teste.toml": FUNCAO,
                         "behavior/scripts/func/teste.lua": f"function run(player)\n  {corpo}\nend\n", **arquivos})


class Camera(unittest.TestCase):
    def test_tremor(self):
        erros, pacote = compilar("player:shake_screen(0.6, 20)")
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn compute_camera_angles(", lib)
        self.assertIn("sm_tela::tremor(host, event.partial)", lib)

    def test_silencio_so_deixa_os_sons_do_mod(self):
        erros, pacote = compilar("player:mute_world(200)")
        self.assertEqual(erros, [])
        self.assertIn("sm_tela::cala(&event.original.identifier)", pacote["src/lib.rs"].decode())
        tela = pacote["src/sm_tela.rs"].decode()
        self.assertNotIn("@MOD@", tela)
        self.assertRegex(tela, r'!som\.starts_with\("[a-z0-9_]+:"\)')

    def test_vista_fica_no_ponto_exato(self):
        erros, pacote = compilar("player:view_from(player:pos(), player:pos() + vec(1, 0, 0), 40)")
        self.assertEqual(erros, [])
        self.assertIn("sm_tela::ponto_da_camera(host, event.partial)", pacote["src/lib.rs"].decode())
        self.assertNotIn("eye_height", pacote["src/sm_tela.rs"].decode())      # o olho não entra no piso

    def test_olhar_em_volta(self):
        erros, pacote = compilar("player:view_from(player:pos(), player:pos() + vec(1, 0, 0), 40, 180, 30)")
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn player_turn(", lib)
        self.assertIn("sm_tela::girar(host, event.x, event.y)", lib)
        self.assertIn("sm_tela::olhar(host)", lib)

    def test_vista_desliza(self):
        erros, pacote = compilar("player:view_to(player:pos() + vec(0, 70, 0), player:pos(), 60)")
        self.assertEqual(erros, [])
        self.assertIn("sm_tela::view_to(", pacote["src/sm_teste.rs"].decode() if "src/sm_teste.rs" in pacote
                      else "".join(v.decode() for k, v in pacote.items() if k.endswith(".rs")))
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("sm_tela::rumo(host, event.partial)", lib)
        self.assertLess(lib.index("sm_tela::rumo("), lib.index("sm_tela::olhar("))       # primeiro o rumo, depois o dedo

    def test_mod_sem_tela_nao_mexe_na_camera(self):
        erros, pacote = compilar("player:heal(1)")
        self.assertEqual(erros, [])
        self.assertNotIn("camera", pacote["src/lib.rs"].decode())


class Pedacos(unittest.TestCase):
    def overlay(self, image: str, tamanho=(480, 405), **extra):
        nomes = ["a1", "a2", "b1", "b2"]
        imagens = {f"assets/textures/gui/{n}.png": png(*tamanho) for n in nomes}
        return compilar('player:show_overlay("pagina", 40)', **{"behavior/overlays/pagina.toml": image, **imagens, **extra})

    def test_quatro_pedacos_viram_uma_imagem(self):
        g = "assets/textures/gui/"
        erros, pacote = self.overlay(f'image = [["{g}a1.png", "{g}a2.png"], ["{g}b1.png", "{g}b2.png"]]')
        self.assertEqual(erros, [])
        tela = pacote["src/sm_tela.rs"].decode()
        self.assertIn('sprites: &["joias:gui/a1", "joias:gui/a2", "joias:gui/b1", "joias:gui/b2"], columns: 2, '
                      "w: 960.0_f32, h: 810.0_f32", tela)

    def test_uma_imagem_so_continua_igual(self):
        erros, pacote = self.overlay('image = "assets/textures/gui/a1.png"')
        self.assertEqual(erros, [])
        self.assertIn('sprites: &["joias:gui/a1"], columns: 1, w: 480.0_f32', pacote["src/sm_tela.rs"].decode())

    def test_esconder_os_botoes(self):
        g = 'image = "assets/textures/gui/a1.png"\n'
        erros, pacote = self.overlay(g + "hide_buttons = true")
        self.assertEqual(erros, [])
        self.assertIn("hide_hud: false, hide_buttons: true }", pacote["src/sm_tela.rs"].decode())
        self.assertIn("sm_tela::limpar(host)", pacote["src/lib.rs"].decode())    # sair do mundo devolve os botões
        self.assertIn("hide_buttons deve ser", str(self.overlay(g + "hide_buttons = 1")[0]))

    def test_erros(self):
        g = "assets/textures/gui/"
        casos = {
            f'image = [["{g}a1.png", "{g}a2.png"], ["{g}b1.png"]]': "mesmo número",
            f'image = [["{g}a1.png", "{g}nada.png"]]': "inexistente",
            f'image = [["{g}a1.png", "{g}a2.png"]]\nframes = 3': "frames",
        }
        for toml, esperado in casos.items():
            self.assertTrue([e for e in self.overlay(toml)[0] if esperado in str(e)], toml)
        diferente = self.overlay(f'image = [["{g}a1.png", "{g}a2.png"]]', **{f"{g}a2.png": png(64, 64)})[0]
        self.assertTrue([e for e in diferente if "mesmo tamanho" in str(e)])


if __name__ == "__main__":
    unittest.main()
