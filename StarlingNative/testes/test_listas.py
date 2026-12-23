"""Listas do script ({1, 2, 3}, #t, table.insert...) e require de behavior/scripts/lib/."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))

from core.diagnostics import CompileError  # noqa: E402
from test_compilador import compilar  # noqa: E402

ITEM = 'id = "i"\nname = "I"\ntemplate = "minecraft:stick"\n'
UNB = 'lua = "5.4-unbreakable"\n'


class Base(unittest.TestCase):
    def gerar(self, lua: str, unb: bool = False, **libs: str) -> dict:
        extra = {"behavior/items/i.toml": ITEM, "behavior/scripts/items/i.lua": lua}
        for nome, fonte in libs.items():
            nome = nome.replace("__", "/")
            extra[f"behavior/scripts/lib/{nome}" + ("" if "." in nome else ".lua")] = fonte
        if unb:
            extra["starconfig.toml"] = UNB
        with tempfile.TemporaryDirectory() as tmp:
            return compilar(extra, tmp)

    def rust(self, lua: str, unb: bool = False, **libs: str) -> str:
        return self.gerar(lua, unb, **libs)["src/item_i.rs"].decode()

    def erros(self, lua: str, unb: bool = False, **libs: str) -> str:
        with self.assertRaises(CompileError) as cm:
            self.gerar(lua, unb, **libs)
        return "\n".join(f"{d.path}: {d.message}" for d in cm.exception.diagnostics)

    def uso(self, corpo: str) -> str:
        return f"function on_use(j)\n{corpo}\nend\n"


class Listas(Base):
    def test_operacoes(self):
        src = self.rust("local NOMES = {'a', 'b'}\nvars = { pontos = {1, 2}, vistos = {} }\n" + self.uso("""
  local t = {1, 2, 3}
  t[1] = 5
  t[#t + 1] = 9
  table.insert(t, 4)
  table.insert(t, 1, 0)
  local ultimo = table.remove(t)
  table.remove(t, 1)
  table.sort(t)
  for i, v in ipairs(t) do j:action_bar(i .. ": " .. v) end
  for i, n in ipairs(NOMES) do j:action_bar(n) end
  table.insert(j.vars.pontos, ultimo)
  table.insert(j.vars.vistos, j)
  for i, e in ipairs(j.vars.vistos) do e:heal(1) end
  j:action_bar(table.concat(t, ", ") .. NOMES[1])"""))
        for trecho in ("rt::Lista<f64>", "rt::Lista<Option<u32>>", "fn c_NOMES() -> rt::Lista<String>",
                       "rt::lista_por(", "rt::lista_tirar(", "rt::lista_juntar(", "rt::lista_mudar("):
            self.assertIn(trecho, src)

    def test_lista_vazia_descobre_o_tipo(self):
        src = self.rust("function guarda(t, x) table.insert(t, x) end\n" + self.uso("""
  local t = {}
  for i, v in ipairs(t) do j:action_bar(v:upper()) end
  guarda(t, "a")
  local g = {}
  local linha = {}
  table.insert(linha, 1)
  table.insert(g, linha)
  j:action_bar(tostring(g[1][1]))"""))
        self.assertIn("rt::Lista<String>", src)
        self.assertIn("rt::Lista<rt::Lista<f64>>", src)
        self.assertNotIn("?>", src)

    def test_nil_de_lista(self):
        src = self.rust(self.uso("""
  local t = {1}
  if t[2] == nil then j:heal(1) end
  if t[2] then j:heal(1) end
  if not t[3] then j:heal(1) end
  local x = t[2] or 7
  while table.remove(t) ~= nil do j:heal(1) end
  j:heal(x)"""))
        self.assertGreaterEqual(src.count("rt::lista_opt("), 4)
        self.assertIn("rt::lista_tirar_opt(", src)

    def test_erros(self):
        for corpo, trecho in (
            ("local t = {}", "não dá para saber o que esta lista guarda"),
            ("local t = {1, 'a'}", "lista de número"),
            ("local t = {1}\ntable.insert(t, 'a')", "lista de número"),
            ("local t = {1}\nt[1] = 'a'", "lista de número"),
            ("local t = {1, nil}", "nil não entra numa lista"),
            ("local t = {1}\nt[1] = nil", "table.remove"),
            ("local t = {a = 1}", "só guarda itens em ordem"),
            ("local t = j:nearby('minecraft:bee', 5)\ntable.insert(t, j)", "só de leitura"),
            ("table.insert(C, 2)", "constante"),
            ("C[1] = 2", "constante"),
            ("local t = {1}\ntable.foo(t)", "table.foo não existe"),
            ("local t = {}\ntable.insert(t, t)", "ela mesma"),
            ("local t = {j}\ntable.sort(t)", "table.sort"),
            ("if {1} == {1} then j:heal(1) end", "compare os itens"),
        ):
            with self.subTest(corpo):
                e = self.erros("local C = {1}\n" + self.uso(corpo))
                self.assertIn(trecho, e)
                self.assertNotIn("vazia#", e)

    def test_unbreakable(self):
        src = self.rust("""
class Slot
  item: string = ""
  marcas: {number} = {}
end
vars = { slots: {Slot} = {}, grade: {{number}} = {{1, 2}, {}} }
local function soma(t: {number}): number
  local total: number = 0
  for i, v in ipairs(t) do total = total + v end
  return total
end
local function nova(): {string}
  return {}
end
function on_use(j: entity): boolean
  local s: Slot = Slot.new()
  table.insert(s.marcas, 3)
  table.insert(j.vars.slots, s)
  j.vars.slots[1].item = "a"
  local n: {string} = nova()
  n = {}
  return soma({}) + soma(j.vars.grade[1]) > #n
end
""", True)
        self.assertIn("rt::Lista<rt::Obj<K_Slot>>", src)
        self.assertIn("rt::Lista<rt::Lista<f64>>", src)
        e = self.erros("function on_use(j: entity): boolean\n  local t: {number} = {'a'}\n  return true\nend\n", True)
        self.assertIn("{number}", e)
        self.assertIn("{string}", e)


UTIL = """
local DOBRO = 2
local nomes = require("lib/nomes")
function dobro(x) return x * DOBRO end
function ola(quem) return nomes.saudar(quem) .. dobro(1) end
"""
NOMES = "function saudar(q) return 'oi ' .. q end\n"


class Require(Base):
    def test_usa_funcoes_e_constantes(self):
        src = self.rust("local util = require('lib/util')\n" + self.uso(
            "local dobro = 1\nj:action_bar(util.ola('a') .. util.dobro(dobro) .. util.DOBRO)"), util=UTIL, nomes=NOMES)
        self.assertIn("fn u_util__dobro_", src)
        self.assertIn("C_util__DOBRO", src)

    def test_subpasta_e_unbreakable(self):
        lib = ("class Mago\n  mana: number = 1\n  function gastar(self, q: number): number\n"
               "    self.mana = self.mana - q\n    return self.mana\n  end\nend\n"
               "function novo(): Mago\n  return Mago.new()\nend\n")
        src = self.rust('local m = require("lib/magia/mago")\nfunction on_use(j: entity): boolean\n'
                        "  local a: m.Mago = m.novo()\n  local b: {m.Mago} = {a, m.Mago.new()}\n"
                        "  return b[1]:gastar(1) > 0\nend\n", True, magia__mago=lib)
        self.assertIn("K_magia__mago__Mago", src)

    def test_erros(self):
        chama = "local util = require('lib/util')\n" + self.uso("j:action_bar(tostring(util.dobro(1)))")
        for lua, libs, trecho in (
            (chama, {}, "lib/util.lua não existe"),
            (chama, {"util": "function outra() return 1 end\n"}, "util.dobro não existe"),
            (chama, {"util": "vars = { a = 1 }\nfunction dobro(x) return x end\n"}, "vars"),
            (chama, {"util": "function dobro(x) return x end\nfunction on_use(j) end\n"}, "evento"),
            (chama, {"util": "local a = require('lib/a')\nfunction dobro(x) return x end\n",
                     "a": "local u = require('lib/util')\n"}, "em círculo"),
            ("local util = require('mobs/x')\n" + self.uso(""), {}, "lib/"),
            (self.uso("local u = require('lib/util')"), {"util": UTIL, "nomes": NOMES}, "no topo"),
            ("local util = require('lib/util')\n" + self.uso("local x = util"), {"util": NOMES}, "util.nome"),
        ):
            with self.subTest(trecho):
                self.assertIn(trecho, self.erros(lua, **libs))

    def test_erro_aponta_o_arquivo_do_modulo(self):
        e = self.erros("local util = require('lib/util')\n" + self.uso("j:heal(util.dobro(1))"),
                       util="function dobro(x)\n  return x .. y\nend\n")
        self.assertIn("behavior/scripts/lib/util.lua:2:", e)
        self.assertNotIn("util__", e)

    def test_contrato_de_modulo_com_lista(self):
        lib = ("function soma(t: {number}): number\n  local s: number = 0\n"
               "  for i, v in ipairs(t) do s = s + v end\n  return s + (t[99] or 0)\nend\n"
               "function tira(t: {number}): {number}\n  table.remove(t)\n  return t\nend\n")
        lua = ("local u = require('lib/u')\nfunction on_use(j: entity): boolean\n"
               "  return u.soma({1}) > 0\nend\n")
        bom = ("soma(t)\n  ({1, 2, 3}) == 6\n  ({}) == 0\n  ({5}) == 5\nend\n"
               "tira(t)\n  ({1, 2}) then result[1] == 1 and #result == 1 and #t == 1\nend\n")
        ruim = bom.replace("== 6", "== 7")
        try:
            self.gerar(lua, True, **{"u": lib, "u.target": bom})
        except CompileError as exc:
            self.fail("\n".join(d.message for d in exc.diagnostics))
        self.assertIn("{1, 2, 3}", self.erros(lua, True, **{"u": lib, "u.target": ruim}))


if __name__ == "__main__":
    unittest.main()
