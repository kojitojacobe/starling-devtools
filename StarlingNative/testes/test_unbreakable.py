"""Testes do Lua 5.4 Unbreakable (tipos obrigatórios e classes)."""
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

BOM = """
class Conta
  saldo: number = 0
  dono: entity = nil
  nome: string = "?"

  function init(self, nome: string, saldo: number)
    self.nome = nome
    self.saldo = saldo
  end

  function depositar(self, v: number): number
    self.saldo = self.saldo + v
    return self.saldo
  end
end

local LIMITE: number = 100
vars = { usos: number = 0, ultimo: entity = nil }

local function metade(x: number): number
  return x / 2
end

function on_use(jogador: entity): boolean
  local c: Conta = Conta.new("a", 10)
  local mesma: Conta = c
  mesma:depositar(metade(LIMITE))
  c.dono = jogador
  local total: number = c.saldo
  jogador.vars.usos = jogador.vars.usos + 1
  return total > 50
end
"""


def compilar_unb(lua: str, tmp: str, unbreakable: bool = True) -> dict:
    arquivos = {"behavior/items/i.toml": ITEM, "behavior/scripts/items/i.lua": lua}
    if unbreakable:
        arquivos["starconfig.toml"] = UNB
    return compilar(arquivos, tmp)


class Unbreakable(unittest.TestCase):
    def erros(self, lua: str, unbreakable: bool = True) -> list[str]:
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar_unb(lua, tmp, unbreakable)
        return [d.message for d in ctx.exception.diagnostics]

    def assertErro(self, lua: str, trecho: str, unbreakable: bool = True):
        msgs = self.erros(lua, unbreakable)
        self.assertTrue(any(trecho in m for m in msgs), msgs)

    def test_script_tipado_compila(self):
        with tempfile.TemporaryDirectory() as tmp:
            rs = compilar_unb(BOM, tmp)["src/item_i.rs"].decode()
        self.assertIn("pub struct K_Conta {", rs)
        self.assertIn("pub f_dono: Option<u32>,", rs)
        self.assertIn("rt::obj_new(K_Conta::default())", rs)
        self.assertIn("fn m_Conta_depositar_", rs)
        self.assertIn("fn m_Conta_init_", rs)
        self.assertIn("const C_LIMITE: f64 = 100.0_f64;", rs)

    def test_tipos_so_no_unbreakable(self):
        self.assertErro("function on_use(j: entity): boolean\n  return true\nend\n", "5.4-unbreakable", False)
        self.assertErro("class A\n  n: number = 0\nend\n", "5.4-unbreakable", False)

    def test_tipos_obrigatorios(self):
        casos = {
            "function on_use(j)\n  return true\nend\n": "precisa de tipo: j: entity",
            "function on_use(j: entity)\n  return true\nend\n": "escreva function on_use(...): boolean",
            "function on_use(j: entity): boolean\n  local x = 1\n  return true\nend\n": "local x: number",
            "vars = { n = 0 }\nfunction on_use(j: entity): boolean\n  return true\nend\n": "vars.n precisa de tipo",
            "local M = 1\nfunction on_use(j: entity): boolean\n  return true\nend\n": "precisa de tipo",
            ("local function f(x)\n  return 1\nend\nfunction on_use(j: entity): boolean\n  return true\nend\n"):
                "o parâmetro 'x' de 'f' precisa de tipo",
            ("local function f(x: number)\n  return x\nend\nfunction on_use(j: entity): boolean\n  return true\nend\n"):
                "não declara o tipo de retorno",
        }
        for lua, trecho in casos.items():
            with self.subTest(lua):
                self.assertErro(lua, trecho)

    def test_tipos_errados(self):
        casos = {
            'function on_use(j: entity): boolean\n  local x: number = "a"\n  return true\nend\n':
                "declarado number, mas o valor é string",
            "function on_use(j: entity): number\n  return 1\nend\n": "devolve boolean, não number",
            "function on_use(j: number): boolean\n  return true\nend\n": "é entity, não number",
            "function on_use(j: entity): boolean\n  local x: number = nil\n  return true\nend\n": "não aceita nil",
            "function on_use(j: entity): boolean\n  local x: coisa = 1\n  return true\nend\n": "tipo desconhecido 'coisa'",
            ("local function f(x: number): string\n  return x\nend\n"
             "function on_use(j: entity): boolean\n  return true\nend\n"): "devolve string (declarado), não number",
            ("local function f(x: number): number\n  return x\nend\n"
             "function on_use(j: entity): boolean\n  local y: number = f(\"a\")\n  return true\nend\n"):
                "'x' de 'f' é number, não string",
        }
        for lua, trecho in casos.items():
            with self.subTest(lua):
                self.assertErro(lua, trecho)

    def test_funcao_nao_chamada_tambem_e_conferida(self):
        lua = ('local function nunca(x: number): number\n  return x .. "a"\nend\n'
               "function on_use(j: entity): boolean\n  return true\nend\n")
        self.assertErro(lua, "devolve number (declarado), não string")

    def test_erros_de_classe(self):
        base = "function on_use(j: entity): boolean\n  {}\n  return true\nend\n"
        classe = "class A\n  n: number = 0\n  function f(self): number\n    return self.n\n  end\nend\n"
        casos = {
            "local a: A = A.new()\n  a.m = 1": "A não tem o campo 'm'",
            "local a: A = A.new()\n  a.n = \"x\"": "A.n guarda number, não string",
            "local a: A = A.new()\n  a:g()": "A não tem o método :g()",
            "local a: A = A.new(1)": "A.new() não recebe argumentos",
            "local a: A = A.criar()": "crie objetos com A.new",
        }
        for linha, trecho in casos.items():
            with self.subTest(linha):
                self.assertErro(classe + base.format(linha), trecho)
        self.assertErro("class A\n  n = 0\nend\n", "campo 'n' precisa de tipo")
        self.assertErro("class A\n  function f(x: number)\n  end\nend\n", "o 1º parâmetro de um método é self")
        self.assertErro("class A\n  l: list = 0\nend\n", "não pode ser do tipo list")
        self.assertErro("class A\n  function init(self, x: number)\n  end\nend\nvars = { a: A = A.new() }\n",
                        "precisa de argumentos (init)")


if __name__ == "__main__":
    unittest.main()
