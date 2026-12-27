"""Testes dos shaders: filtros de tela, core shaders e shaderpack."""
from __future__ import annotations

import json
import shutil
import struct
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

    def test_textura_de_filtro_pode_ser_maior(self):
        def grande(lado):
            return PNG[:16] + struct.pack(">II", lado, lado) + PNG[24:]
        for caminho, lado, aceita in (("effect", 2048, True), ("effect", 2049, False), ("entity", 513, False)):
            with self.subTest(caminho=caminho, lado=lado), tempfile.TemporaryDirectory() as tmp:
                arquivos = {f"assets/textures/{caminho}/n.png": grande(lado)}
                if aceita:
                    compilar(arquivos, tmp)
                else:
                    with self.assertRaises(CompileError) as c:
                        compilar(arquivos, tmp)
                    self.assertIn("dimensões permitidas", str(c.exception))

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
        self.assertIn("um .vsh precisa do a.fsh ao lado", msg)
        self.assertIn("letras minúsculas", msg)
        self.assertIn("void main()", msg)


FORCA = "void main() {\n  fragColor = mix(texture(InSampler, texCoord), vec4(Tint, 1.0), Strength);\n}\n"
MOB = 'id = "m"\nname = "M"\nbase = "minecraft:zombie"\n'
PNG = b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", 16, 8) + b"\x08\x06\0\0\0"
GBUFFERS = "assets/shaderpack/shaders/gbuffers_basic.fsh"


def mod(arquivos: dict) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        return compilar(arquivos, tmp)


def item(chamada: str) -> dict:
    return {"behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": lua(chamada)}


def rust(pkg: dict) -> str:
    return b"".join(v for k, v in pkg.items() if k.endswith(".rs")).decode()


class Completo(unittest.TestCase):
    def recusa(self, arquivos: dict, *trechos: str) -> None:
        with self.assertRaises(CompileError) as c:
            mod(arquivos)
        for t in trechos:
            self.assertIn(t, str(c.exception))

    def test_forca_e_valores(self):
        cfg = "levels = 4\n[values]\nTint = [1, 0, 0]\n"
        pkg = mod({"assets/shaders/v.fsh": FORCA, "assets/shaders/v.toml": cfg,
                   **item('jogador:set_post_effect_strength("v", jogador:post_effect_strength("v") + 0.25)')})
        def bloco(nome):
            return json.loads(pkg[f"assets/a/post_effect/{nome}.json"])["passes"][0]["uniforms"]["FilterConfig"]
        self.assertEqual(bloco("v"), [{"name": "Strength", "type": "float", "value": 1.0},
                                      {"name": "Tint", "type": "vec3", "value": [1.0, 0.0, 0.0]}])
        self.assertEqual([bloco(f"v/{i}")[0]["value"] for i in (1, 2, 3)], [0.25, 0.5, 0.75])
        self.assertNotIn("assets/a/post_effect/v/4.json", pkg)
        self.assertIn("    float Strength;\n    vec3 Tint;\n", pkg["assets/a/shaders/post/v.fsh"].decode())
        self.assertIn('(String::from("a:v"), 4_i32)', rust(pkg))
        self.assertIn('("a:v_level_4", "a:v")', rust(pkg))  # compiladas antes de ligar
        self.assertNotIn("assets/a/shaders/v.toml", pkg)

    def test_forca_sem_levels(self):
        self.recusa({"assets/shaders/v.fsh": FILTRO, **item('jogador:set_post_effect_strength("v", 1)')},
                    "o filtro 'v' não tem força; ponha levels = 8")
        self.recusa({"assets/shaders/v.fsh": FILTRO, "assets/shaders/v.toml": "levels = 4\n"}, "precisa usar Strength")
        self.recusa({"assets/shaders/v.fsh": FILTRO, "assets/shaders/v.toml": "levels = 99\n"}, "de 2 a 16")

    def test_passes_e_alvos(self):
        cfg = ('[targets.pequeno]\nwidth = 64\nheight = 32\n[[passes]]\nshader = "p"\noutput = "pequeno"\n'
               '[[passes]]\nshader = "p"\ninput = "pequeno"\noutput = "pequeno"\nbilinear = true\n'
               '[[passes]]\nshader = "soma"\ninputs = { GlowSampler = "pequeno" }\n')
        soma = "void main() { fragColor = texture(InSampler, texCoord) + texture(GlowSampler, texCoord); }\n"
        pkg = mod({"assets/shaders/b.toml": cfg, "assets/shaders/passes/p.fsh": FILTRO,
                   "assets/shaders/passes/soma.fsh": soma})
        e = json.loads(pkg["assets/a/post_effect/b.json"])
        saidas = [p["output"] for p in e["passes"]]
        self.assertEqual(saidas, ["pequeno", "swap_pequeno", "pequeno", "swap", "minecraft:main"])
        self.assertEqual(e["targets"]["swap_pequeno"], {"width": 64, "height": 32})
        for p in e["passes"]:  # o Starling recusa um passe que lê a cor do alvo em que escreve
            self.assertNotIn(p["output"], [i.get("target") for i in p["inputs"] if not i.get("use_depth_buffer")])
        self.assertTrue(e["passes"][1]["inputs"][0]["bilinear"])

    def test_passes_errados(self):
        passe = {"assets/shaders/passes/p.fsh": FILTRO}
        self.recusa({"assets/shaders/b.toml": '[[passes]]\nshader = "q"\n', **passe}, "(shaders: p)")
        self.recusa({"assets/shaders/b.toml": '[[passes]]\nshader = "p"\ninput = "nada"\n', **passe}, "valores: screen")
        self.recusa({"assets/shaders/b.toml": '[targets.t]\n[[passes]]\nshader = "p"\ninput = "t"\n', **passe},
                    "antes de algum passe escrever")
        self.recusa({"assets/shaders/b.toml": '[targets.t]\n[[passes]]\nshader = "p"\noutput = "t"\n', **passe},
                    "nenhum passe escreve na tela")
        self.recusa(passe, "nenhum filtro usa este shader")
        self.recusa({"assets/shaders/b.toml": "nivel = 3\n"}, "campo desconhecido 'nivel'", "falta o shader")

    def test_textura_include_e_vertex(self):
        fonte = ("#include <cor.glsl>\nvoid main() {\n  fragColor = vec4(cor() * texture(NoiseSampler, texCoord).rgb"
                 " + texture(InSampler, texCoord).rgb, 1.0);\n}\n")
        base = {"assets/shaders/t.fsh": fonte, "assets/textures/effect/n.png": PNG,
                "assets/shaders/t.vsh": "void main() {\n  fullscreen();\n}\n",
                "assets/shaders/t.toml": '[textures]\nNoiseSampler = "assets/textures/effect/n.png"\n'}
        pkg = mod({**base, "assets/shaders/include/cor.glsl": "vec3 cor() { return vec3(1.0); }\n"})
        passe = json.loads(pkg["assets/a/post_effect/t.json"])["passes"][0]
        self.assertIn({"sampler_name": "Noise", "location": "a:n", "width": 16, "height": 8}, passe["inputs"])
        self.assertEqual(passe["vertex_shader"], "a:post/t")
        self.assertIn("#include <a:cor.glsl>", pkg["assets/a/shaders/post/t.fsh"].decode())
        self.assertIn("assets/a/shaders/include/cor.glsl", pkg)
        self.recusa(base, "t.fsh:1: include 'cor.glsl' não existe")

    def test_cena_puxa_profundidade(self):
        pkg = mod({"assets/shaders/c.fsh": "void main() { fragColor = vec4(vec3(sceneDistance(texCoord)), 1.0); }\n"})
        fsh = pkg["assets/a/shaders/post/c.fsh"].decode()
        self.assertIn("uniform sampler2D DepthSampler;", fsh)
        self.assertIn("uniform PolyGlobals", fsh)
        self.assertNotIn("PolyGlobals", mod({"assets/shaders/v.fsh": FILTRO})["assets/a/shaders/post/v.fsh"].decode())

    @unittest.skipUnless(shutil.which("glslangValidator"), "precisa do glslangValidator")
    def test_erro_de_glsl_tem_a_linha_do_autor(self):
        self.recusa({"assets/shaders/e.fsh": "void main() {\n  vec4 c = texture(InSampler, texCoord);\n"
                                             "  fragColor = c * naoExiste;\n}\n"},
                    "assets/shaders/e.fsh:3: erro no GLSL", "naoExiste")

    def test_visao_do_mob(self):
        pkg = mod({"assets/shaders/v.fsh": FILTRO, "behavior/mobs/m.toml": MOB + 'spectator_shader = "v"\n'})
        self.assertIn('("a:m", "a:v")', rust(pkg))
        pkg = mod({"behavior/mobs/m.toml": MOB + 'spectator_shader = "minecraft:creeper"\n'})
        self.assertIn('("a:m", "minecraft:creeper")', rust(pkg))
        self.recusa({"behavior/mobs/m.toml": MOB + 'spectator_shader = "v"\n'}, "filtro 'v' não existe")

    def test_core_shader(self):
        ceu = "#version 330\nvoid main() {}\n"
        pkg = mod({"assets/shaders/core/sky.fsh": ceu})
        self.assertEqual(pkg["assets/minecraft/shaders/core/sky.fsh"].decode(), ceu)
        self.recusa({"assets/shaders/core/terrain.fsh": ceu}, "aceitos: sky.vsh, sky.fsh")
        self.recusa({"assets/shaders/core/sky.fsh": "void main() {}\n"}, "o arquivo inteiro")

    def test_shaderpack(self):
        pkg = mod({GBUFFERS: "void main() {}\n", "assets/shaderpack/shaders/lang/pt_BR.lang": "a=b\n"})
        fonte = pkg["src/sm_pack.rs"].decode()
        self.assertIn('("shaders/lang/pt_BR.lang", include_bytes!("../assets/a/shaderpack/shaders/lang/pt_br.lang"))', fonte)
        self.assertIn('"native-a"', fonte)
        self.assertIn("sm_pack::instalar", rust(pkg))
        self.recusa({"assets/shaderpack/final.fsh": "x"}, "precisa da pasta shaders/")

    def test_avisos_do_shaderpack(self):
        from core.shaders.pacote import compile_pack
        avisos: list = []
        compile_pack({"assets/shaderpack/shaders/final.fsh": b"#define BLOOM\n",
                      "assets/shaderpack/shaders/shaders.properties": b"program.composite.enabled = BLOOM\n"},
                     "a", {}, [], avisos)
        texto = " ".join(a.message for a in avisos)
        self.assertIn("terreno ficaria invisível", texto)
        self.assertIn("BLOOM", texto)
        self.assertEqual(mod({GBUFFERS: "void main() {}\n"}).keys() & {"src/sm_pack.rs"}, {"src/sm_pack.rs"})


if __name__ == "__main__":
    unittest.main()
