"""Testes dos filtros de tela (assets/shaders/)."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))

from core.diagnostics import CompileError  # noqa: E402
from test_compilador import compilar  # noqa: E402

FILTRO = """void main() {
    vec4 c = texture(InSampler, texCoord);
    float pulso = 0.5 + 0.5 * sin(TEMPO * 3.0);
    fragColor = vec4(c.r, c.g * pulso, c.b * pulso, 1.0);
}
"""
ITEM = 'id = "x"\nname = "X"\ntemplate = "minecraft:stick"\n'


def lua(chamada: str) -> str:
    return f"function on_use(jogador)\n  {chamada}\nend\n"


class Filtros(unittest.TestCase):
    def test_filtro_vira_post_effect(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = compilar({"assets/shaders/vermelho.fsh": FILTRO, "behavior/items/x.toml": ITEM,
                            "behavior/scripts/items/x.lua": lua('jogador:add_post_effect("vermelho")')}, tmp)
        fsh = pkg["assets/a/shaders/post/vermelho.fsh"].decode()
        self.assertTrue(fsh.startswith("#version 330"))
        self.assertIn("uniform sampler2D InSampler;", fsh)
        self.assertNotIn("DepthSampler", fsh)
        efeito = json.loads(pkg["assets/a/post_effect/vermelho.json"])
        self.assertEqual(efeito["passes"][0]["fragment_shader"], "a:post/vermelho")
        self.assertEqual(efeito["passes"][1]["output"], "minecraft:main")
        self.assertNotIn("assets/a/shaders/vermelho.fsh", pkg)
        rust = b"".join(v for k, v in pkg.items() if k.endswith(".rs")).decode()
        self.assertIn('String::from("a:vermelho"); rt::add_post_effect(h, s_, &a1)', rust)

    def test_profundidade(self):
        f = "void main() {\n  float d = texture(DepthSampler, texCoord).r;\n  fragColor = vec4(vec3(d), 1.0);\n}\n"
        with tempfile.TemporaryDirectory() as tmp:
            pkg = compilar({"assets/shaders/prof.fsh": f}, tmp)
        efeito = json.loads(pkg["assets/a/post_effect/prof.json"])
        self.assertTrue(any(i.get("use_depth_buffer") for i in efeito["passes"][0]["inputs"]))
        self.assertIn("uniform sampler2D DepthSampler;", pkg["assets/a/shaders/post/prof.fsh"].decode())

    def test_filtro_inexistente(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CompileError) as c:
                compilar({"assets/shaders/vermelho.fsh": FILTRO, "behavior/items/x.toml": ITEM,
                          "behavior/scripts/items/x.lua": lua('jogador:add_post_effect("azul")')}, tmp)
        self.assertIn("filtro 'azul' não existe em assets/shaders/ (filtros: vermelho)", str(c.exception))

    def test_vanilla_e_desligar(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = compilar({"behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": lua(
                'jogador:add_post_effect("minecraft:creeper")\n  jogador:remove_post_effect("minecraft:creeper")'
                "\n  jogador:clear_post_effects()")}, tmp)
        rust = b"".join(v for k, v in pkg.items() if k.endswith(".rs")).decode()
        self.assertIn("rt::clear_post_effects(h, s_)", rust)

    def test_arquivos_errados(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(CompileError) as c:
                compilar({"assets/shaders/a.vsh": "x", "assets/shaders/Feio.fsh": FILTRO,
                          "assets/shaders/vazio.fsh": "// nada\n"}, tmp)
        msg = str(c.exception)
        self.assertIn("só aceita filtros de tela .fsh", msg)
        self.assertIn("letras minúsculas", msg)
        self.assertIn("void main()", msg)


if __name__ == "__main__":
    unittest.main()
