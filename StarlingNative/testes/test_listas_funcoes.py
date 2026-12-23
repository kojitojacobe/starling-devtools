"""Funções sem nome e os métodos de lista (:map, :filter, :reduce...)."""
from __future__ import annotations

import unittest

from test_listas import Base


class Metodos(Base):
    def test_map_filter_reduce(self):
        src = self.rust(self.uso("""
  local n = {1, 2, 3}
  local bonus = 2
  local d = n:map(function(x, i) return x * bonus + i end)
  local nomes = n:map(function(x) return "n" .. x end)
  local p = d:filter(function(x) return x > 3 end)
  local soma = p:reduce(function(total, x) return total + x end, 0)
  j:action_bar(table.concat(nomes, ",") .. soma)"""))
        for t in ("rt::lista_map(", "rt::lista_filtrar(", "rt::lista_reduzir(", "l_nomes: rt::Lista<String>"):
            self.assertIn(t, src)

    def test_entidades_do_nearby(self):
        src = self.rust(self.uso("""
  local fracos = j:nearby("minecraft:zombie", 10):filter(function(e) return e:health() < 5 end)
  local vidas = fracos:map(function(e) return e:health() end)
  local alvo = fracos:sort_by(function(e) return e:health() end):find(function(e) return e:health() > 1 end)
  if alvo ~= nil then alvo:heal(vidas:sum()) end"""))
        self.assertIn("rt::Lista<Option<u32>>", src)
        self.assertIn("rt::lista_por_chave(", src)

    def test_funcao_do_script_e_de_modulo(self):
        src = self.rust('local util = require("lib/util")\nlocal function dobro(x) return x * 2 end\n' + self.uso("""
  j:heal({1, 2}:map(dobro):map(util.mais):sum())"""), util="function mais(x) return x + 1 end")
        self.assertIn("u_dobro_", src)
        self.assertIn("u_util__mais_", src)

    def test_item_que_pode_faltar(self):
        src = self.rust(self.uso("""
  local t = {4, 5}
  local a = t:find(function(x) return x > 9 end) or 7
  if t:max() == nil then j:heal(1) end
  if t:random() then j:heal(a) end"""))
        self.assertIn("rt::lista_achar(", src)
        self.assertIn(".is_none()", src)

    def test_outros(self):
        self.rust(self.uso("""
  local t = {"b", "a", "c"}
  if t:contains("a") and t:position("c") == 3 then j:heal(1) end
  if t:some(function(x) return x == "a" end) and t:every(function(x) return #x == 1 end) then j:heal(1) end
  j:action_bar(table.concat(t:reverse():sub(1, 2):shuffle():copy(), " "))"""))

    def test_muda_variavel_de_fora(self):
        self.rust("vars = { n = 0 }\n" + self.uso("""
  local total = 0
  local r = {1, 2}:map(function(x)
    total = total + x
    j.vars.n = j.vars.n + 1
    if x > 1 then return true end
    return false
  end)
  j:heal(total + #r)"""))

    def test_erros(self):
        for corpo, trecho in (
            ("local t = {1}:map(function(x) j:heal(x) end)", "precisa devolver"),
            ("local t = {1}:filter(function(x) return x end)", "true ou false"),
            ("local t = {1}:reduce(function(a, x) return 'a' end, 0)", "número"),
            ("local t = {1}:reduce(function(a, x) return a end)", "valor inicial"),
            ("local t = {1}:map(1)", "function(item)"),
            ("local t = {1}:map(nada)", "nada"),
            ("local t = {1}:map(function(a, b, c) return a end)", "no máximo 2"),
            ("local t = {1}:mapa(function(a) return a end)", ":map"),
            ("local t = {'a'}:sum()", "números"),
            ("local f = function(x) return x end", "métodos de lista"),
            ("local t = {1}:map(function(x) return naotem end)", "naotem"),
            ("local t = {{1}}:sort_by(function(x) return x end)", "número ou texto"),
        ):
            with self.subTest(corpo):
                self.assertIn(trecho, self.erros(self.uso(corpo)))

    def test_erro_dentro_da_funcao_aparece_uma_vez(self):
        e = self.erros(self.uso("local t = {1}\nif t:find(function(x) return x:nada() end) then j:heal(1) end"))
        self.assertEqual(len(e.splitlines()), 1, e)

    def test_unbreakable(self):
        src = self.rust("""
local function dobro(x: number): number return x * 2 end
function on_use(j: entity): boolean
  local t: {number} = {1, 2}
  local a: {string} = t:map(dobro):map(function(x: number): string return "n" .. x end)
  local b: {number} = t:filter(function(x) return x > 1 end)
  j:action_bar(table.concat(a, ",") .. #b)
  return true
end
""", unb=True)
        self.assertIn("rt::lista_map(", src)
        e = self.erros("function on_use(j: entity): boolean\n  local t: {number} = {1}:map(function(x: string) return 1 end)\nend\n",
                       unb=True)
        self.assertIn("'x'", e)


if __name__ == "__main__":
    unittest.main()
