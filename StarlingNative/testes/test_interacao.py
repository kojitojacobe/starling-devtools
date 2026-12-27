"""Etapa de interação: menus com botões (forms), blocos com storage e teclas."""
from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_hud import compilar_mod  # noqa: E402

FUNC = 'script = "scripts/func/abrir.lua"\n\n[[trigger]]\ntype = "command"\ncommand = "abrir"\n'
MENU = 'title = "Loja"\n[[buttons]]\nid = "buy"\ntext = "Comprar"\n'
CAMPO = '[[inputs]]\nid = "amount"\ntype = "slider"\nlabel = "Quantos"\nmin = 1\nmax = 16\n'
ABRIR = 'function run(jogador)\n  jogador:show_form("shop")\nend\n'
SCRIPT = 'function on_submit(player, button, values)\n  if button == "buy" then player:heal(1) end\nend\n'


def menu(toml: str = MENU, script: str | None = SCRIPT, abrir: str = ABRIR, **outros):
    arquivos = {"behavior/forms/shop.toml": toml, "behavior/func/abrir.toml": FUNC,
                "behavior/scripts/func/abrir.lua": abrir, **outros}
    if script is not None:
        arquivos["behavior/scripts/forms/shop.lua"] = script
    return compilar_mod(arquivos)


def dialogo(pacote: dict) -> dict:
    """O diálogo que o mod manda, montado como o form.rs monta (sem texto)."""
    fonte = pacote["src/sm_form.rs"].decode()
    antes, meio, fim = (json.loads(re.search(rf'^        {c}: (".*"),$', fonte, re.M)[1]) for c in ("antes", "meio", "fim"))
    acoes = json.loads(re.search(r"^        acoes: &(\[.*\]),$", fonte, re.M)[1])
    return json.loads(antes + "[]" + meio + ", ".join(acoes) + fim)


class Menus(unittest.TestCase):
    def recusa(self, trecho: str, *args, **kw):
        erros, _ = menu(*args, **kw)
        self.assertTrue(any(trecho in e for e in erros), erros)

    def test_menu_simples(self):
        erros, pacote = menu()
        self.assertEqual(erros, [])
        d = dialogo(pacote)
        self.assertEqual(d["type"], "minecraft:multi_action")
        acao = d["actions"][0]["action"]
        self.assertEqual(acao["type"], "minecraft:run_command")
        self.assertRegex(acao["command"], r"^[a-z0-9_]+_form shop 0$")
        self.assertIn("sm_form::reset()", pacote["src/lib.rs"].decode())

    def test_campos_vao_no_comando(self):
        script = SCRIPT.replace("heal(1)", "heal(values.amount)")
        erros, pacote = menu(MENU + CAMPO, script)
        self.assertEqual(erros, [])
        acao = dialogo(pacote)["actions"][0]["action"]
        self.assertEqual(acao["type"], "minecraft:dynamic/run_command")
        self.assertTrue(acao["template"].endswith(' 0 "$(amount)"'))
        # O servidor confere o valor de novo: o comando pode ser digitado à mão.
        self.assertIn('sm_form::numero(&arg_txt(c, "amount"), 1.0_f64, 16.0_f64, 1.0_f64)', pacote["src/lib.rs"].decode())

    def test_aviso_sem_botoes_nao_pede_script(self):
        erros, pacote = menu('title = "Oi"\ntext = "Olá"\n', None)
        self.assertEqual(erros, [])
        self.assertEqual(dialogo(pacote)["type"], "minecraft:notice")

    def test_texto_com_aspas(self):
        erros, pacote = menu(MENU.replace('"Loja"', "'Loja do \"Zé\" \\ cia'"))
        self.assertEqual(erros, [])
        self.assertEqual(dialogo(pacote)["title"]["text"], 'Loja do "Zé" \\ cia')

    def test_unbreakable(self):
        cfg = {"starconfig.toml": 'lua = "5.4-unbreakable"\n'}
        tipado = ("function on_submit(player: entity, button: string, values: form_values)\n"
                  "  local n: number = values.amount\n  player:heal(n)\nend\n")
        erros, _ = menu(MENU + CAMPO, tipado, "function run(jogador: entity)\n  jogador:show_form(\"shop\")\nend\n", **cfg)
        self.assertEqual(erros, [])

    def test_erros(self):
        self.recusa("title é obrigatório", "columns = 1\n")
        self.recusa("falta o script", script=None)
        self.recusa("id repetido: 'buy'", MENU + '[[buttons]]\nid = "buy"\ntext = "x"\n')
        self.recusa("campo desconhecido 'label'", MENU + 'label = "x"\n')
        self.recusa("nenhum [[buttons]]", 'title = "x"\n' + CAMPO)
        self.recusa("type deve ser um destes", MENU + CAMPO.replace("slider", "number"))
        self.recusa("min menor que max", MENU + CAMPO.replace("min = 1", "min = 20"))
        self.recusa("sem aspas", MENU + '[[inputs]]\nid = "c"\ntype = "choice"\nlabel = "C"\noptions = ["a\'b", "c"]\n')
        self.recusa("menu 'loja' não existe", abrir=ABRIR.replace("shop", "loja"))
        self.recusa("não tem um [[inputs]] com id 'qtd'", script=SCRIPT.replace("heal(1)", "heal(values.qtd)"))
        self.recusa("precisa de 'function on_submit", script="local x = 1\n")
        self.recusa("deve ser o de um menu", **{"behavior/scripts/forms/outro.lua": SCRIPT})


class Armazenamento(unittest.TestCase):
    def bloco(self, extra: str, template: str = "crafting_table"):
        return compilar_mod({"behavior/blocks/armario.toml": f'name = "A"\ntemplate = "minecraft:{template}"\n{extra}'})

    def test_registra(self):
        erros, pacote = self.bloco("storage = 27\n")
        self.assertEqual(erros, [])
        lib = pacote["src/lib.rs"].decode()
        self.assertRegex(lib, r'\("[a-z0-9_]+:armario", 27\)')
        self.assertIn('block_entity_type("storage")', lib)

    def test_erros(self):
        for extra, template, trecho in (("storage = 20\n", "crafting_table", "storage deve ser 9, 18"),
                                        ("storage = true\n", "crafting_table", "storage deve ser"),
                                        ("storage = 27\n", "stone", "template precisa ser um destes"),
                                        ("storage = 27\nseat = 0.5\n", "crafting_table", "storage ou seat")):
            erros, _ = self.bloco(extra, template)
            self.assertTrue(any(trecho in e for e in erros), (extra, erros))

    def test_metodos(self):
        erros, pacote = compilar_mod({
            "behavior/func/abrir.toml": FUNC,
            "behavior/scripts/func/abrir.lua":
                "function run(jogador)\n  local p = jogador:looking_at(5)\n"
                '  local n = jogador:add_container_item(p, "minecraft:dirt", 5)\n'
                '  print(n .. jogador:container_item(p, 1) .. jogador:take_container_item(p, "minecraft:dirt"))\nend\n'})
        self.assertEqual(erros, [])
        self.assertIn("src/sm_bau.rs", pacote)


class Teclas(unittest.TestCase):
    def func(self, *teclas: str):
        gatilhos = "".join(f'\n[[trigger]]\ntype = "key"\n{t}\n' for t in teclas)
        return compilar_mod({"behavior/func/abrir.toml": FUNC + gatilhos,
                             "behavior/scripts/func/abrir.lua": "function run(jogador)\n  jogador:heal(1)\nend\n"})

    def test_registra(self):
        erros, pacote = self.func('key = "r"\nname = "Curar"', 'key = "f6"\nname = "Curar 2"')
        self.assertEqual(erros, [])
        fonte = pacote["src/sm_tecla.rs"].decode()
        self.assertIn('("abrir_0", "key.keyboard.r"', fonte)
        self.assertIn('("abrir_1", "key.keyboard.f6"', fonte)
        self.assertIn("1 => func_abrir::run", pacote["src/lib.rs"].decode())
        lang = next(v for k, v in pacote.items() if k.endswith("lang/en_us.json"))
        self.assertIn("Curar 2", json.loads(lang).values())

    def test_erros(self):
        for t, trecho in (('key = "R"\nname = "x"', "key deve ser"), ('key = "f13"\nname = "x"', "key deve ser"),
                          ('key = "r"', "name é obrigatório")):
            erros, _ = self.func(t)
            self.assertTrue(any(trecho in e for e in erros), erros)


if __name__ == "__main__":
    unittest.main()
