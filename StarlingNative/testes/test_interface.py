"""Testes da interface (behavior/interface/*.toml): o HUD no estilo Bedrock."""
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
from core.interface import compile_interface  # noqa: E402
from test_compilador import MANIFESTO  # noqa: E402

PNG_8x4 = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (8).to_bytes(4, "big") + (4).to_bytes(4, "big")
           + b"\x08\x06\x00\x00\x00" + b"\x00" * 40)

MANA = """
[interface]
hide = ["food_level"]

[data]
mana = 1.0
title = "Mana"

[[controls]]
type = "bar"
anchor = "bottom_middle"
offset = [0, -40]
size = [80, 6]
value = "data.mana"
color = "#4F60E6"

[[controls]]
type = "label"
anchor = "bottom_middle"
offset = [0, -50]
text = "{data.title}: {player.health}/{player.max_health}"

[[controls]]
type = "panel"
anchor = "top_left"
size = [40, 20]

[[controls.controls]]
type = "item"
item = "minecraft:diamond"
anchor = "center"

[[controls.controls]]
type = "image"
texture = "assets/textures/gui/orb.png"
anchor = "top_right"
visible = "data.mana"
"""


def compilar(texto: str, arquivos: dict | None = None):
    erros = []
    ui = compile_interface("behavior/interface/mana.toml", texto.encode(), "mod",
                           {"assets/textures/gui/orb.png": PNG_8x4, **(arquivos or {})}, erros)
    return ui, [e.message for e in erros]


class CompilarInterface(unittest.TestCase):
    def test_interface_completa(self):
        ui, erros = compilar(MANA)
        self.assertEqual(erros, [])
        self.assertEqual(ui.name, "mana")
        self.assertEqual(ui.hide, ["minecraft:food_level"])
        self.assertEqual(ui.data, {"mana": ("number", 1.0), "title": ("string", "Mana")})
        self.assertEqual([c.kind for c in ui.controls], ["bar", "label", "panel"])
        self.assertEqual(ui.controls[0].anchor, (0.5, 1.0))
        self.assertEqual([c.kind for c in ui.controls[2].children], ["item", "image"])
        self.assertEqual(ui.controls[2].children[1].size, (8.0, 4.0))  # padrão: o tamanho do PNG
        self.assertTrue(ui.visible)

    def test_texto_com_valores(self):
        ui, _ = compilar(MANA)
        partes = ui.controls[1].props["text"]
        self.assertEqual(partes, [("data", "title"), ": ", ("player", "health"), "/", ("player", "max_health")])

    def test_ancora_invalida_lista_as_validas(self):
        _, erros = compilar(MANA.replace('anchor = "bottom_middle"', 'anchor = "bottom"', 1))
        self.assertTrue(any("bottom_middle" in e and "top_left" in e for e in erros), erros)

    def test_dado_nao_declarado(self):
        _, erros = compilar(MANA.replace('value = "data.mana"', 'value = "data.vida"'))
        self.assertTrue(any("'vida'" in e and "[data]" in e for e in erros), erros)

    def test_campo_de_jogador_desconhecido(self):
        _, erros = compilar(MANA.replace("{player.health}", "{player.hp}"))
        self.assertTrue(any("player.hp" in e and "health" in e for e in erros), erros)

    def test_camada_desconhecida(self):
        _, erros = compilar(MANA.replace('hide = ["food_level"]', 'hide = ["fome"]'))
        self.assertTrue(any("'fome'" in e and "food_level" in e for e in erros), erros)

    def test_tipo_de_controle_desconhecido(self):
        _, erros = compilar(MANA.replace('type = "bar"', 'type = "progress"'))
        self.assertTrue(any("label, image, bar, item, panel" in e for e in erros), erros)

    def test_barra_precisa_de_tamanho_e_valor(self):
        _, erros = compilar(MANA.replace("size = [80, 6]\n", "").replace('value = "data.mana"\n', ""))
        self.assertTrue(any("bar" in e and "size" in e for e in erros), erros)
        self.assertTrue(any("bar" in e and "value" in e for e in erros), erros)

    def test_valor_de_barra_precisa_ser_numero(self):
        _, erros = compilar(MANA.replace('value = "data.mana"', 'value = "data.title"'))
        self.assertTrue(any("'title'" in e and "número" in e for e in erros), erros)

    def test_imagem_inexistente(self):
        _, erros = compilar(MANA.replace("gui/orb.png", "gui/nada.png"))
        self.assertTrue(any("nada.png" in e for e in erros), erros)

    def test_chave_desconhecida(self):
        _, erros = compilar(MANA.replace('color = "#4F60E6"', 'colour = "#4F60E6"'))
        self.assertTrue(any("colour" in e for e in erros), erros)

    def test_dados_so_numero_ou_texto(self):
        _, erros = compilar(MANA.replace("mana = 1.0", "mana = true"))
        self.assertTrue(any("mana" in e and "número" in e for e in erros), erros)

    def test_script_aponta_para_arquivo(self):
        _, erros = compilar(MANA.replace("[interface]\n", '[interface]\nscript = "scripts/interface/x.lua"\n'))
        self.assertTrue(any("scripts/interface/x.lua" in e for e in erros), erros)
        _, erros = compilar(MANA.replace("[interface]\n", '[interface]\nscript = "scripts/interface/x.lua"\n'),
                            {"behavior/scripts/interface/x.lua": b"function on_draw(screen)\nend\n"})
        self.assertEqual(erros, [])


def star(arquivos: dict[str, str | bytes], tmp: str) -> Path:
    p = Path(tmp) / "a.star"
    with zipfile.ZipFile(p, "w") as z:
        for n, d in {"manifest.toml": MANIFESTO, **arquivos}.items():
            z.writestr(n, d)
    return p


def compilar_mod(arquivos: dict) -> tuple[list[str], dict[str, bytes]]:
    with tempfile.TemporaryDirectory() as tmp:
        p = star(arquivos, tmp)
        try:
            compile_addon(p, p.with_suffix(".smod"))
        except CompileError as e:
            return [d.message for d in e.diagnostics], {}
        with zipfile.ZipFile(p.with_suffix(".smod")) as z:
            return [], {n: z.read(n) for n in z.namelist()}


ITEM = 'id = "x"\nname = "X"\ntemplate = "minecraft:stick"\n'


class InterfaceNoMod(unittest.TestCase):
    def arquivos(self, lua: str) -> dict:
        return {"behavior/interface/mana.toml": MANA, "assets/textures/gui/orb.png": PNG_8x4,
                "behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": lua}

    def test_metodos_do_servidor(self):
        lua = ('function on_use(jogador)\n  jogador:set_ui_value("mana", "mana", 0.5)\n'
               '  jogador:set_ui_text("mana", "title", "Energia")\n  jogador:show_ui("mana")\n'
               '  jogador:hide_ui("mana")\n  return true\nend\n')
        erros, smod = self.compilado(lua)
        self.assertEqual(erros, [])
        rs = smod["src/sm_ui.rs"].decode()
        self.assertIn("minecraft:food_level", rs)
        self.assertIn("mod_api::Identifier::parse", rs)

    def compilado(self, lua):
        return compilar_mod(self.arquivos(lua))

    def test_interface_desconhecida(self):
        erros, _ = self.compilado('function on_use(j)\n  j:show_ui("vida")\n  return true\nend\n')
        self.assertTrue(any("'vida'" in e and "mana" in e for e in erros), erros)

    def test_chave_desconhecida_no_script(self):
        erros, _ = self.compilado('function on_use(j)\n  j:set_ui_value("mana", "vida", 1)\n  return true\nend\n')
        self.assertTrue(any("'vida'" in e and "[data]" in e for e in erros), erros)

    def test_tipo_errado_no_script(self):
        erros, _ = self.compilado('function on_use(j)\n  j:set_ui_value("mana", "title", 1)\n  return true\nend\n')
        self.assertTrue(any("'title'" in e and "set_ui_text" in e for e in erros), erros)
        erros, _ = self.compilado('function on_use(j)\n  j:set_ui_text("mana", "mana", "x")\n  return true\nend\n')
        self.assertTrue(any("'mana'" in e and "set_ui_value" in e for e in erros), erros)

    def test_interface_sem_script_funciona_sozinha(self):
        """Só com o TOML (vida e fome do próprio jogador), sem nenhum script: o HUD já aparece."""
        arquivos = {"behavior/interface/vida.toml": '[[controls]]\ntype = "label"\nanchor = "top_left"\n'
                                                   'text = "{player.health}"\n'}
        erros, smod = compilar_mod(arquivos)
        self.assertEqual(erros, [])
        self.assertIn("src/sm_ui.rs", smod)


DESENHO = """
function on_draw(screen, data, player)
  local largura = screen:width()
  screen:rect(4, 4, 60, 10, "#202040")
  screen:bar(5, 5, 58, 8, data.mana, "#4F60E6")
  screen:text(data.title .. " " .. math.floor(player.health), 4, 16)
  screen:item("minecraft:diamond", largura - 20, 4)
  screen:image("assets/textures/gui/orb.png", 70, 4, 8, 4)
  if player.food < 6 then
    screen:text("Fome!", 4, 28, "#FF5555")
  end
end
"""


class ScriptDeInterface(unittest.TestCase):
    def arquivos(self, lua: str) -> dict:
        toml = MANA.replace("[interface]\n", '[interface]\nscript = "scripts/interface/mana.lua"\n')
        return {"behavior/interface/mana.toml": toml, "assets/textures/gui/orb.png": PNG_8x4,
                "behavior/scripts/interface/mana.lua": lua}

    def test_on_draw_compila(self):
        erros, smod = compilar_mod(self.arquivos(DESENHO))
        self.assertEqual(erros, [])
        self.assertIn("src/ui_mana.rs", smod)
        self.assertIn("crate::ui_mana::desenhar(&mut t, st, j)", smod["src/sm_ui.rs"].decode())
        lib = smod["src/lib.rs"].decode()
        self.assertIn("mod ui_mana;", lib)
        self.assertIn("mod sm_rt;", lib)

    def test_metodos_de_mundo_sao_recusados(self):
        erros, _ = compilar_mod(self.arquivos("function on_draw(screen, data, player)\n"
                                              "  player:give(\"minecraft:diamond\")\nend\n"))
        self.assertTrue(any("data e player não têm métodos" in e for e in erros), erros)

    def test_screen_nao_vai_para_variavel(self):
        erros, _ = compilar_mod(self.arquivos("function on_draw(screen)\n  local s = screen\nend\n"))
        self.assertTrue(any("não vão para variáveis" in e for e in erros), erros)

    def test_metodo_de_screen_desconhecido(self):
        erros, _ = compilar_mod(self.arquivos("function on_draw(screen)\n  screen:circle(1, 2)\nend\n"))
        self.assertTrue(any("screen não tem :circle()" in e for e in erros), erros)

    def test_dado_desconhecido(self):
        erros, _ = compilar_mod(self.arquivos("function on_draw(screen, data)\n  screen:text(data.vida, 1, 1)\nend\n"))
        self.assertTrue(any("'vida'" in e for e in erros), erros)

    def test_campo_de_jogador_desconhecido(self):
        erros, _ = compilar_mod(self.arquivos("function on_draw(screen, data, player)\n"
                                              "  screen:bar(1, 1, 9, 9, player.mana, \"#FFFFFF\")\nend\n"))
        self.assertTrue(any("player.mana" in e for e in erros), erros)

    def test_imagem_que_nao_existe(self):
        erros, _ = compilar_mod(self.arquivos('function on_draw(screen)\n'
                                              '  screen:image("assets/textures/gui/x.png", 1, 1, 8, 8)\nend\n'))
        self.assertTrue(any("x.png" in e and "orb.png" in e for e in erros), erros)

    def test_precisa_de_on_draw(self):
        erros, _ = compilar_mod(self.arquivos("function desenhar(screen)\nend\n"))
        self.assertTrue(any("on_draw" in e for e in erros), erros)

    def test_script_sem_interface(self):
        erros, _ = compilar_mod({"behavior/scripts/interface/solto.lua": "function on_draw(screen)\nend\n"})
        self.assertTrue(any("nenhuma interface" in e for e in erros), erros)


if __name__ == "__main__":
    unittest.main()


MOB = '[entity]\nid = "rei"\nbase = "minecraft:zombie"\n'


class BarraDeChefe(unittest.TestCase):
    def compilar(self, lua: str):
        return compilar_mod({"behavior/mobs/rei.toml": MOB, "behavior/scripts/rei.lua": lua})

    def test_mostrar_e_esconder(self):
        erros, smod = self.compilar('function on_spawn(mob)\n  mob:show_boss_bar("Rei Zumbi", "red", "notched_10")\nend\n'
                                    'function on_tick(mob)\n  if mob:health() < 5 then\n    mob:hide_boss_bar()\n'
                                    '  end\nend\n')
        self.assertEqual(erros, [])
        self.assertIn("src/sm_boss.rs", smod)
        lib = smod["src/lib.rs"].decode()
        self.assertIn("sm_boss::tick(host);", lib)
        self.assertIn("sm_boss::limpar_salvas(host", lib)
        self.assertIn("sm_boss::reset();", lib)
        self.assertNotIn("sm_foto", lib)  # a barra não pode puxar código das fotos

    def test_padroes(self):
        erros, smod = self.compilar('function on_spawn(mob)\n  mob:show_boss_bar("Rei")\nend\n')
        self.assertEqual(erros, [])
        self.assertIn('"purple"', smod["src/script_rei.rs"].decode())

    def test_cor_invalida(self):
        erros, _ = self.compilar('function on_spawn(mob)\n  mob:show_boss_bar("Rei", "orange")\nend\n')
        self.assertTrue(any("'orange'" in e and "'purple'" in e for e in erros), erros)

    def test_estilo_invalido(self):
        erros, _ = self.compilar('function on_spawn(mob)\n  mob:show_boss_bar("Rei", "red", "dots")\nend\n')
        self.assertTrue(any("'dots'" in e and "'notched_6'" in e for e in erros), erros)

    def test_sem_barra_nao_inclui_modulo(self):
        erros, smod = self.compilar('function on_spawn(mob)\n  mob:set_glowing(true)\nend\n')
        self.assertNotIn("src/sm_boss.rs", smod)


class AvisoEPlacar(unittest.TestCase):
    def compilar(self, lua: str):
        return compilar_mod({"behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": lua})

    def test_aviso(self):
        erros, smod = self.compilar('function on_use(j)\n  j:toast("Conquista!", "Você achou o rubi", "minecraft:emerald")\n'
                                    '  j:toast("Só título")\n  return true\nend\n')
        self.assertEqual(erros, [])
        self.assertIn("src/sm_aviso.rs", smod)
        lib = smod["src/lib.rs"].decode()
        self.assertIn("sm_aviso::register(registrar);", lib)
        self.assertIn("sm_aviso::tick(host);", lib)
        self.assertIn("sm_aviso::limpar();", lib)
        self.assertIn('"a:sm_toast"', smod["src/sm_aviso.rs"].decode())

    def test_placar(self):
        erros, smod = self.compilar('function on_use(j)\n  j:set_sidebar("Missão", "Zumbis: 3/10\\nOuro: 5")\n'
                                    '  j:clear_sidebar()\n  return true\nend\n')
        self.assertEqual(erros, [])
        self.assertNotIn("src/sm_aviso.rs", smod)
        self.assertIn("rt::set_sidebar(h,", smod["src/item_x.rs"].decode())


class PaginaDaInterface(unittest.TestCase):
    """O código da página docs/02-conteudo/interface.md compila de verdade."""

    def test_codigo_da_pagina_compila(self):
        import re
        texto = (RAIZ / "docs/02-conteudo/interface.md").read_text(encoding="utf-8")
        blocos = re.findall(r"```(toml|lua)\n(.*?)```", texto, re.S)
        tomls = [b for k, b in blocos if k == "toml"]
        luas = [b for k, b in blocos if k == "lua"]
        mana = next(b for b in tomls if "behavior/interface/mana.toml" in b)
        vida = next(b for b in tomls if "behavior/interface/vida.toml" in b)
        desenho = next(b for b in luas if "function on_draw" in b)
        servidor = [b for b in luas if "function" not in b]
        corpo = "\n".join(servidor).replace("mob:", "jogador:")
        arquivos = {
            "behavior/interface/mana.toml": mana, "behavior/interface/vida.toml": vida,
            "behavior/scripts/interface/mana.lua": desenho,
            "behavior/items/x.toml": ITEM,
            "behavior/scripts/items/x.lua": "function on_use(jogador)\n" + corpo + "\n  return true\nend\n",
        }
        erros, smod = compilar_mod(arquivos)
        self.assertEqual(erros, [])
        self.assertIn("src/ui_mana.rs", smod)
