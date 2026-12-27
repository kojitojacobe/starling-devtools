"""Fundo da tela de título (behavior/title/)."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO, png  # noqa: E402

A, B = "assets/textures/gui/title/a.png", "assets/textures/gui/title/b.png"
FUNDO = f"""
[[layer]]
image = "{A}"
margin = [50, 0]
[pictures]
images = ["{A}", "{B}"]
count = [1, 2]
places = [[0.1, 0.2], [0.6, 0.2]]
every = 40
fade = 10
[flip]
images = ["{B}"]
"""


def compilar(toml: str, **mais):
    return compilar_mod({"manifest.toml": MANIFESTO, "behavior/title/fundo.toml": toml,
                         A: png(64, 32), B: png(128, 128), **mais})


class Titulo(unittest.TestCase):
    def test_desenha_so_na_tela_principal(self):
        erros, pacote = compilar(FUNDO)
        self.assertEqual(erros, [])
        lib, fonte = pacote["src/lib.rs"].decode(), pacote["src/sm_titulo.rs"].decode()
        self.assertIn("fn screen_render_background(", lib)
        self.assertIn('event.screen.id == "title"', lib)
        self.assertIn("sm_titulo::tick();", lib)
        self.assertIn(":gui/title/a\", 64.0_f32, 32.0_f32), [50.0_f32, 0.0_f32])", fonte)
        self.assertNotRegex(fonte, r"@[A-Z_]+@")

    def test_erros(self):
        for troca, por, trecho in (("fade = 10", "fade = 30", "pictures.fade"), (B, "assets/textures/gui/title/c.png", "inexistente"),
                                   ("count = [1, 2]", "count = [3, 2]", "pictures.count"), ("places", "lugares", "lugares")):
            erros, _ = compilar(FUNDO.replace(troca, por))
            self.assertTrue(any(trecho in str(e) for e in erros), (troca, erros))

    def test_um_so_por_mod(self):
        erros, _ = compilar(FUNDO, **{"behavior/title/outro.toml": FUNDO})
        self.assertTrue(any("behavior/title/" in str(e) for e in erros), erros)

    def test_texto_e_frases(self):
        erros, pacote = compilar('text = "Mod 1.0"\ntext_color = "#FFFF55"\n' + FUNDO, **{"assets/texts/splashes.txt": b"Oi!\n"})
        self.assertEqual(erros, [])
        fonte = pacote["src/sm_titulo.rs"].decode()
        self.assertIn('const TEXT: &str = "Mod 1.0";', fonte)
        self.assertIn("0xFFFFFF55", fonte)
        self.assertTrue(any(p.endswith("/texts/splashes.txt") for p in pacote))
        self.assertTrue(compilar('text_color = "red"\n' + FUNDO)[0])


if __name__ == "__main__":
    unittest.main()
