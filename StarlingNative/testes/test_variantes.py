"""Várias aparências no mesmo mob: [visual.variants], :set_variant() e billboard."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO, png  # noqa: E402

GEO = json.dumps({"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.v", "texture_width": 16, "texture_height": 16},
    "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [
        {"origin": [-8, 0, 0], "size": [16, 16, 0], "uv": {"north": {"uv": [0, 0], "uv_size": [16, 16]}}}]}]}]}).encode()
ANIM = json.dumps({"format_version": "1.8.0", "animations": {"v.idle": {"loop": True, "animation_length": 1}}}).encode()
MOB = """name = "Vulto"
base = "minecraft:zombie"
[visual]
texture = "assets/textures/entity/v.png"
model = "assets/geo/entity/v.geo.json"
animation = "assets/animations/entity/v.animation.json"
%s
[animations]
idle = "v.idle"
walk = "v.idle"
"""
ANDAR = """[visual.variants.walking]
texture = ["assets/textures/entity/a1.png", "assets/textures/entity/a2.png"]
glow = "assets/textures/entity/a1.png"
frame_time = 5
"""
LUA = 'function on_tick(mob)\n  if mob:variant() == "default" then\n    mob:set_variant("walking")\n  end\nend\n'


def compilar(extra: str = ANDAR, lua: str | None = LUA, **arquivos):
    base = {"manifest.toml": MANIFESTO.replace("uses_geckolib = false", "uses_geckolib = true"), "behavior/mobs/vulto.toml": MOB % extra,
            "assets/geo/entity/v.geo.json": GEO, "assets/geo/entity/baixo.geo.json": GEO,
            "assets/animations/entity/v.animation.json": ANIM}
    base |= {f"assets/textures/entity/{n}.png": png(16, 16) for n in ("v", "a1", "a2")}
    if lua:
        base["behavior/scripts/mobs/vulto.lua"] = lua
    return compilar_mod(base | arquivos)


class Variantes(unittest.TestCase):
    def recusa(self, trecho: str, *args, **kw):
        erros, _ = compilar(*args, **kw)
        self.assertIn(trecho, "\n".join(str(e) for e in erros))

    def test_tabela_e_ligacao(self):
        erros, pacote = compilar()
        self.assertEqual(erros, [])
        self.assertIn('Variante { mob: "joias:vulto", nome: "walking", modelo: None, texturas: &["joias:entity/a1", '
                      '"joias:entity/a2"], brilhos: &["joias:entity/a1"], ticks: 5.0 }',
                      pacote["src/sm_variante.rs"].decode())
        lib = pacote["src/lib.rs"].decode()
        for trecho in ("mod sm_variante;", "sm_variante::register(registrar);", "sm_variante::client_tick(host);",
                       '.look_for(|e| sm_variante::aparencia("joias:vulto", e))'):
            self.assertIn(trecho, lib)
        self.assertNotIn("render_frame_pre", lib)
        self.assertIn('sm_variante::set(h, s_, a', pacote["src/script_vulto.rs"].decode())

    def test_modelo_proprio(self):
        erros, pacote = compilar('[visual.variants.low]\ntexture = "assets/textures/entity/a1.png"\n'
                                 'model = "assets/geo/entity/baixo.geo.json"\n',
                                 LUA.replace("walking", "low"))
        self.assertEqual(erros, [])
        self.assertIn('modelo: Some("joias:geo/entity/baixo.geo.json")', pacote["src/sm_variante.rs"].decode())

    def test_sem_script_compila_sem_pontes(self):
        erros, pacote = compilar(lua=None)
        self.assertEqual(erros, [])
        self.assertNotIn("sm_rt", pacote["src/sm_variante.rs"].decode())

    def test_billboard(self):
        erros, pacote = compilar("billboard = true\n", lua=None)
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertIn(".billboard(true)", lib)
        self.assertIn("geckolib::frame(&*host);", lib)
        self.assertNotIn("src/sm_variante.rs", pacote)
        self.recusa("billboard deve ser true ou false", 'billboard = "sim"\n')

    def test_recusas(self):
        t = '[visual.variants.%s]\ntexture = "assets/textures/entity/a1.png"\n'
        self.recusa("texture é obrigatório", "[visual.variants.x]\n")
        self.recusa("não existe", '[visual.variants.x]\ntexture = "assets/textures/entity/nada.png"\n')
        self.recusa("nome inválido", t % "default")
        self.recusa("nome inválido", t % "Andar")
        self.recusa("chave desconhecida 'textura'", t % "x" + 'textura = "a"\n')
        self.recusa("model deve apontar", t % "x" + 'model = "assets/geo/entity/nada.geo.json"\n')
        self.recusa("frame_time só vale", t % "x" + "frame_time = 3\n")
        self.recusa("ticks de 1 a 1200", ANDAR.replace("= 5", "= 0"))
        self.recusa("glow tem 3 imagens", ANDAR.replace('glow = "assets/textures/entity/a1.png"', "glow = [" + ", ".join(
            ['"assets/textures/entity/a1.png"'] * 3) + "]"))
        self.recusa("a variante 'correr' não existe", lua=LUA.replace("walking", "correr"))
        self.recusa("precisa de [visual.variants.nome]", extra="")

    def test_nome_calculado(self):
        erros, pacote = compilar(lua=LUA.replace('"walking"', '"walk" .. "ing"'))
        self.assertEqual(erros, [])
        self.assertRegex(pacote["src/script_vulto.rs"].decode(), r"let a\d+ = &")

    def test_contrato_le_o_que_o_script_trocou(self):
        lua = LUA.replace("on_tick(mob)", "on_tick(mob: entity)")
        alvo = 'on_tick(mob)\n  with mob:variant() = "default"\n  () then mob:variant() == "%s"\nend\n'
        cfg = {"starconfig.toml": 'lua = "5.4-unbreakable"\n'}
        erros, _ = compilar(lua=lua, **cfg, **{"behavior/scripts/mobs/vulto.target": alvo % "walking"})
        self.assertEqual(erros, [])
        self.recusa("não cumpre o contrato", lua=lua, **cfg, **{"behavior/scripts/mobs/vulto.target": alvo % "default"})


if __name__ == "__main__":
    unittest.main()
