"""O formato até a 2.0.0 (core/compat.py) e a conferência dos sons (core/validation/sound.py)."""
from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))

from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402
from sons import ogg  # noqa: E402
from core.spawn_egg import egg_png  # noqa: E402
from test_hud import star  # noqa: E402

PNG = egg_png("#000000", "#ffffff")
MOB = "function on_tick(mob)\n  local p = mob:nearest(\"player\", 8)\n  p:{0}(\"susto\", 20)\n  p:{1}(\"mana\", \"mana\", 5)\nend\n"
TOPO = {
    "mobs/m.toml": 'base = "minecraft:zombie"\n\n[spawn_egg]\nbase_color = "#3B5B2A"\nspot_color = "#8FBF5A"\n',
    "vanilla/zombie.toml": 'target = "minecraft:zombie"\n\n[attributes]\n"minecraft:max_health" = 40\n',
    "effects/lento.toml": 'color = "#00FF00"\nicon = "assets/textures/mob_effect/e.png"\n\n[[modifiers]]\n'
                          'attribute = "minecraft:movement_speed"\namount = -0.5\n',
    "particles/p.toml": 'textures = ["assets/textures/particle/p.png"]\n',
    "damage_types/d.toml": 'death_message = "%1$s caiu"\n',
    "func/f.toml": 'script = "scripts/func/f.lua"\n\n[[trigger]]\ntype = "join"\n',
}
HUD = 'script = "scripts/{0}/mana.lua"\n\n[data]\nmana = 1\n'
ASSETS = {"assets/textures/gui/susto.png": PNG, "assets/textures/mob_effect/e.png": PNG,
          "assets/textures/particle/p.png": PNG}
COMUM = {"behavior/scripts/func/f.lua": "function run(jogador)\nend\n", **ASSETS}
DESENHO = "function on_draw(screen, data, player)\n  screen:rect(1, 1, 5, 5, \"#FF0000\")\nend\n"
NOVO = {
    **COMUM, **{f"behavior/{k}": v for k, v in TOPO.items()},
    "behavior/hud/mana.toml": HUD.format("hud"), "behavior/scripts/hud/mana.lua": DESENHO,
    "behavior/overlays/susto.toml": 'image = "assets/textures/gui/susto.png"\n',
    "behavior/scripts/mobs/m.lua": MOB.format("show_overlay", "set_hud_value"),
}
CABECALHO = {"mobs": "entity", "vanilla": "vanilla", "effects": "effect", "particles": "particle",
             "damage_types": "damage_type", "func": "func"}
ANTIGO = {
    **COMUM,
    **{f"behavior/{k}": f"[{CABECALHO[k.split('/')[0]]}]\n"
       + v.replace("[spawn_egg]", "[entity.spawn_egg]").replace("[[modifiers]]", "[[effect.modifiers]]")
       for k, v in TOPO.items()},
    "behavior/interface/mana.toml": "[interface]\n" + HUD.format("interface"),
    "behavior/scripts/interface/mana.lua": DESENHO,
    "behavior/screens/susto.toml": '[screen]\nimage = "assets/textures/gui/susto.png"\n',
    "behavior/scripts/m.lua": MOB.format("show_screen", "set_ui_value"),
}


def compilar(arquivos: dict) -> tuple[list, list, dict]:
    """(erros, avisos, arquivos do .smod)"""
    avisos: list = []
    with tempfile.TemporaryDirectory() as tmp:
        p = star(arquivos, tmp)
        try:
            compile_addon(p, p.with_suffix(".smod"), avisos)
        except CompileError as e:
            return e.diagnostics, avisos, {}
        with zipfile.ZipFile(p.with_suffix(".smod")) as z:
            return [], avisos, {n: z.read(n) for n in z.namelist()}


class FormatoAntigo(unittest.TestCase):
    def test_da_o_mesmo_mod_que_o_novo(self):
        erros, avisos_novo, novo = compilar(NOVO)
        self.assertEqual(erros, [])
        erros, avisos, antigo = compilar(ANTIGO)
        self.assertEqual(erros, [])
        self.assertEqual(sorted(novo), sorted(antigo))
        for nome in novo:
            with self.subTest(nome):
                self.assertEqual(novo[nome], antigo[nome])
        self.assertEqual([a for a in avisos_novo if "mudou de nome" in a.message or "não é mais preciso" in a.message], [])
        textos = "\n".join(f"{a.path}: {a.message}" for a in avisos)
        for parte in ("behavior/interface/: ", "behavior/screens/: ", "scripts/mobs/", ":show_screen()", ":set_ui_value()",
                      *(f"[{c}] não é mais preciso" for c in (*CABECALHO.values(), "interface", "screen"))):
            with self.subTest(parte):
                self.assertIn(parte, textos)

    def test_os_dois_lugares_ao_mesmo_tempo(self):
        for velho, novo in (("behavior/interface/mana.toml", "behavior/hud/mana.toml"),
                            ("behavior/scripts/m.lua", "behavior/scripts/mobs/m.lua")):
            with self.subTest(velho):
                erros, _, _ = compilar({**NOVO, velho: ANTIGO[velho]})
                self.assertTrue(any(e.path == velho and novo in e.message for e in erros), erros)

    def test_chave_repetida_no_topo_e_no_cabecalho(self):
        erros, _, _ = compilar({"behavior/mobs/m.toml": 'base = "minecraft:wolf"\n[entity]\nbase = "minecraft:cat"\n'})
        self.assertTrue(any("'base'" in e.message and "[entity]" in e.message for e in erros), erros)

    def test_erros_mostram_o_caminho_do_star(self):
        erros, _, _ = compilar({**ANTIGO, "behavior/scripts/m.lua": "function on_tick(mob)\n  mob:voar()\nend\n"})
        self.assertTrue(any(e.path.startswith("behavior/scripts/m.lua:2") for e in erros), erros)
        erros, _, _ = compilar({**ANTIGO, "behavior/interface/mana.toml": '[interface]\nvisible = 3\n'})
        self.assertTrue(any(e.path.startswith("behavior/interface/mana.toml") for e in erros), erros)

    def test_script_de_funcao_fica_onde_esta(self):
        arquivos = {"behavior/func/f.toml": 'script = "scripts/solto.lua"\n[[trigger]]\ntype = "join"\n',
                    "behavior/scripts/solto.lua": "function run(jogador)\nend\n"}
        erros, avisos, _ = compilar(arquivos)
        self.assertEqual((erros, avisos), ([], []))

    def test_funcao_com_o_nome_de_um_metodo_antigo(self):
        """Uma função comum chamada show_ui não impede a troca do :show_ui() da API."""
        lua = ("local function show_ui(j)\n  j:show_ui(\"mana\")\nend\n"
               "function run(jogador)\n  show_ui(jogador)\nend\n")
        erros, avisos, _ = compilar({**ANTIGO, "behavior/func/f.toml": 'script = "scripts/func/f.lua"\n[[trigger]]\ntype = "join"\n',
                                     "behavior/scripts/func/f.lua": lua})
        self.assertEqual(erros, [])
        self.assertTrue(any("show_hud" in a.message for a in avisos), avisos)

    def test_metodo_de_classe_do_mod_nao_muda_de_nome(self):
        lua = ("class Placar\n  n: number = 0\n  function show_ui(self): number\n    return self.n\n  end\nend\n"
               "vars = { p: Placar = Placar.new() }\n"
               "function on_tick(mob: entity)\n  local n: number = mob.vars.p:show_ui()\nend\n")
        erros, avisos, _ = compilar({"starconfig.toml": 'lua = "5.4-unbreakable"\n', "behavior/mobs/m.toml": TOPO["mobs/m.toml"],
                                     "behavior/scripts/mobs/m.lua": lua})
        self.assertEqual((erros, avisos), ([], []))


class Sons(unittest.TestCase):
    def som(self, nome: str, dados: bytes) -> tuple[list[str], list[str]]:
        erros, avisos, _ = compilar({f"assets/sounds/{nome}": dados})
        return [e.message for e in erros], [a.message for a in avisos]

    def test_vorbis_mono_passa(self):
        self.assertEqual(self.som("a.ogg", ogg()), ([], []))

    def test_estereo_so_avisa(self):
        erros, avisos = self.som("a.ogg", ogg(canais=2))
        self.assertEqual(erros, [])
        self.assertTrue(any("estéreo" in a for a in avisos), avisos)

    def test_recusados(self):
        for nome, dados, trecho in (("a.ogg", b"placeholder", "não é um som Ogg"), ("a.ogg", b"", "não é um som Ogg"),
                                    ("a.ogg", b"OggS", "incompleto"), ("a.ogg", ogg(b"OpusHead" + bytes(11)), "Opus"),
                                    ("a.ogg", ogg()[:36], "incompleto"),
                                    ("a.wav", b"RIFF", "só toca sons .ogg"), ("a.mp3", b"ID3", "só toca sons .ogg")):
            with self.subTest(nome=nome, dados=dados[:8]):
                erros, _ = self.som(nome, dados)
                self.assertTrue(any(trecho in e for e in erros), erros)


if __name__ == "__main__":
    unittest.main()
