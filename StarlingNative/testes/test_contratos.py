"""Testes dos contratos (.target) do Lua 5.4 Unbreakable."""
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
SCRIPT = "behavior/scripts/items/i.lua"
ALVO = "behavior/scripts/items/i.target"

LUA = """
class Mago
  mana: number = 100
  function init(self, m: number)
    self.mana = m
  end
  function gastar(self, custo: number): boolean
    if self.mana < custo then return false end
    self.mana = self.mana - custo
    return true
  end
  function zerar(self)
    self.mana = 0
  end
end
local function dano(base: number, armadura: number): number
  return base - armadura
end
local function dado(n: number): number
  return math.random(n)
end
local function terco(x: number): number
  return x / 3
end
local function saudar(nome: string, alto: boolean): string
  if alto then return nome:upper() .. "!" end
  return nome
end
local function eterno(n: number): number
  local x: number = 0
  while true do
    for i = 1, 1000 do x = x + n end
  end
  return x
end
local function cura(e: entity): number
  return 1
end
local function mundo(x: number): number
  local e: entity = nil
  e:heal(x)
  return x
end
function on_use(jogador: entity): boolean
  return dano(1, 2) > 0
end
"""


def rodar(alvo: str, lua: str = LUA, unbreakable: bool = True, nome: str = ALVO) -> tuple[list, list, dict]:
    """(erros, avisos, arquivos do .smod)"""
    arquivos = {"behavior/items/i.toml": ITEM, SCRIPT: lua, nome: alvo}
    if unbreakable:
        arquivos["starconfig.toml"] = 'lua = "5.4-unbreakable"\n'
    avisos: list = []
    with tempfile.TemporaryDirectory() as tmp:
        try:
            pacote = compilar(arquivos, tmp, avisos)
            return [], [a.message for a in avisos], pacote
        except CompileError as e:
            return [f"{d.path}: {d.message}" for d in e.diagnostics], [a.message for a in avisos], {}


class Contratos(unittest.TestCase):
    def passa(self, alvo, **kw):
        erros, _, pacote = rodar(alvo, **kw)
        self.assertEqual(erros, [])
        return pacote

    def falha(self, alvo, trecho, **kw):
        erros, _, _ = rodar(alvo, **kw)
        self.assertTrue(any(trecho in e for e in erros), f"{trecho!r} não está em {erros}")
        return erros

    def test_cumprido_e_fora_do_smod(self):
        com = self.passa("dano(base, armadura)\n  (10, 3) == 7  -- comentário\n  (3, 10) < 0\nend\n")
        self.assertFalse([n for n in com if n.endswith(".target")])
        with tempfile.TemporaryDirectory() as tmp:
            sem = compilar({"behavior/items/i.toml": ITEM, SCRIPT: LUA,
                            "starconfig.toml": 'lua = "5.4-unbreakable"\n'}, tmp)
        self.assertEqual(com, sem)  # o contrato não muda nada no mod

    def test_operador_trocado(self):
        erros = self.falha("dano(base, armadura)\n  (1, 1) == 0\nend\n", "(1, 1) == 0; com (base = 1, armadura = 1), "
                           "result = 2", lua=LUA.replace("base - armadura", "base + armadura"))
        self.assertTrue(erros[0].startswith(ALVO + ":2:3"), erros)

    def test_regra_mostra_entrada_simples(self):
        erros = self.falha("dano(base, armadura)\n  when base >= 0 and armadura >= 0\n  always result >= 0\nend\n",
                           "always result >= 0; com (base = 0, armadura = ")
        self.assertEqual(len(erros), 1)

    def test_when_soma_e_so_vale_abaixo(self):
        self.passa("dano(base, armadura)\n  when base >= 0 and armadura >= 0\n  when armadura <= base\n"
                   "  always result >= 0\nend\n")
        self.falha("dano(base, armadura)\n  always result >= 0\n  when armadura <= base\nend\n", "não cumpre")
        self.falha("dano(base, armadura)\n  when base > 5 and base < 4\n  always result > 1\nend\n",
                   "nenhum valor testado")

    def test_classe(self):
        self.passa("Mago.gastar(custo)\n  with mana = 50\n  (30) == true\n  (51) == false\n  with mana = 60\n"
                   "  (51) == true\n  when custo >= 0\n  always self.mana >= 0\nend\n"
                   "Mago.zerar()\n  always self.mana == 0\nend\nMago.init(m)\n  always self.mana == m\nend\n")
        self.falha("Mago.gastar(custo)\n  always self.mana <= 100\nend\n", "self.mana = 10")  # custo negativo
        self.falha("Mago.zerar()\n  () == 0\nend\n", "não devolve valor")
        self.falha("Mago.gastar(custo)\n  with magia = 1\n  (1) == true\nend\n", "não tem o campo 'magia'")

    def test_arredondamento_sorte_e_textos(self):
        self.passa("terco(x)\n  (0.3) == 0.1\n  always result * 3 == x\nend\n"
                   "dado(n)\n  when n >= 1\n  always result >= 1 and result <= n\nend\n"
                   'saudar(nome, alto)\n  ("olá", true) == "OLÁ!"\n  always #result >= #nome\nend\n')
        self.falha("dado(n)\n  (6) == 3\nend\n", "não cumpre")

    def test_contrato_fraco(self):
        _, avisos, _ = rodar("dano(base, armadura)\n  (5, 0) == 5\nend\n")
        self.assertTrue(any("'-' virasse '+'; teste também a entrada" in a for a in avisos), avisos)
        _, avisos, _ = rodar("dano(base, armadura)\n  (5, 3) == 2\nend\n")
        self.assertEqual([a for a in avisos if "contrato" in a], [])

    def test_laco_sem_fim_nao_trava(self):
        self.falha("eterno(n)\n  (1) == 1\nend\n", "não termina com (n = 1)")
        erros, avisos, _ = rodar("eterno(n)\n  always result > 0\nend\n")
        self.assertEqual(erros, [])
        self.assertTrue(any("é pesada" in a for a in avisos), avisos)

    def test_erros_do_arquivo(self):
        for alvo, trecho in (
            ("cura(e)\n  (nil) == 1\nend", "entidades e a fonte de dano ficam de fora"),
            ("danos(base)\n  (1) == 1\nend", "não tem a função 'danos'"),
            ("Bruxo.x()\n  () == 1\nend", "não tem a classe 'Bruxo'"),
            ("Mago.voar()\n  () == 1\nend", "Mago não tem o método 'voar'"),
            ("dano(a, b)\n  (1, 2) == 1\nend", "são (base, armadura), não (a, b)"),
            ("dano(base, armadura)\n  (1) == 1\nend", "recebe 2 argumento(s), não 1"),
            ('dano(base, armadura)\n  ("a", 1) == 1\nend', "'base' de 'dano' é number, não string"),
            ('dano(base, armadura)\n  (1, 1) == "a"\nend', "sempre falsa"),
            ("dano(base, armadura)\n  always result\nend", "precisa dar true ou false, não number"),
            ("dano(base, armadura)\n  with x = 1\n  (1, 1) == 0\nend", "with aceita nome = entity("),
            ("dano(base, armadura)\n  (1, 1) == 0 0\nend", "sobrou"),
            ("dano(base, armadura)\n  (1, 1)\nend", "depois das entradas vem =="),
            ("dano(base, armadura)\n  sempre result > 0\nend", "num contrato só valem"),
            ("dano(base, armadura)\n  (1, 1) == 0", "falta o 'end'"),
            ("dano(base, armadura)\nend", "não tem nenhuma condição"),
            ("dano(base, armadura)\n  (1, 1) == 0\nend\n" * 2, "já tem um contrato"),
            ("dano\n  (1, 1) == 0\nend", "esperado o começo de um contrato"),
            ("-- nada\n", "contrato vazio"),
        ):
            with self.subTest(alvo=alvo):
                self.falha(alvo, trecho)

    def test_precisa_do_script_e_do_unbreakable(self):
        bom = "dano(base, armadura)\n  (1, 1) == 0\nend\n"
        self.falha(bom, "i2.lua não existe", nome="behavior/scripts/items/i2.target")
        self.falha(bom, "só existem no Lua 5.4 Unbreakable", unbreakable=False,
                   lua="function on_use(jogador)\nend\n")

    def test_script_com_erro_nao_repete(self):
        erros = self.falha("dano(base, armadura)\n  (1, 1) == 0\nend\n", "variável desconhecida",
                           lua=LUA.replace("base - armadura", "base - armadur"))
        self.assertFalse([e for e in erros if ".target" in e])


GUARDA = """
class Conta
  n: number = 0
end
vars = { raiva: number = 0, quem: entity = nil, conta: Conta = Conta.new() }
local function ferido(e: entity): boolean
  return e:health() < 10
end
function on_hurt(mob: entity, dano: number, fonte: damage_source): number
  mob.vars.raiva = mob.vars.raiva + 1
  mob.vars.quem = fonte.attacker
  if fonte.damage_type == "minecraft:fall" then return 0 end
  if dano > 5 then return 5 end
  return dano
end
function on_tick(mob: entity)
  if ferido(mob) then
    mob:move_to(vec(0, 0, 0), 1.5)
    return
  end
  local a: entity = mob:nearest("player", 16)
  if a ~= nil and mob:distance(a) < 2 and mob:cooldown("golpe", 20) then
    if mob:attack(a, 4) and not a:is_alive() then
      mob.vars.conta.n = mob.vars.conta.n + 1
      mob:heal(2)
    end
  end
  for i, e in ipairs(mob:nearby("minecraft:bee", 8)) do e:push(vec(0, i, 0)) end
  if #mob:nearby("*", 4) > 3 then mob:nearby("*", 4)[2]:jump() end
end
function on_death(mob: entity, fonte: damage_source)
  if mob:biome() == "minecraft:desert" then mob:drop_item("minecraft:apple", 1) end
  mob:set_world_number("mortes", mob:world_number("mortes") + 1.4)
  if chance(0.5) then mob:jump() end
end
"""


class Eventos(unittest.TestCase):
    def erros(self, alvo: str, lua: str = GUARDA) -> list[str]:
        arquivos = {"behavior/mobs/guarda.toml": 'id = "guarda"\nbase = "minecraft:zombie"\n',
                    "behavior/scripts/mobs/guarda.lua": lua, "behavior/scripts/mobs/guarda.target": alvo,
                    "starconfig.toml": 'lua = "5.4-unbreakable"\n'}
        with tempfile.TemporaryDirectory() as tmp:
            try:
                compilar(arquivos, tmp)
            except CompileError as e:
                return [d.message for d in e.diagnostics]
        return []

    def falha(self, alvo, trecho, **kw):
        erros = self.erros(alvo, **kw)
        self.assertTrue(any(trecho in e for e in erros), f"{trecho!r} não está em {erros}")

    def test_dano_vars_e_fonte(self):
        alvo = ("on_hurt(mob, dano, fonte)\n  (10) == 5\n  (3) == 3\n  with mob.vars.raiva = 2\n"
                "  (10) then mob.vars.raiva == 3\n  with j = entity(\"minecraft:player\"), fonte.attacker = j\n"
                "  (3) then mob.vars.quem == j\n  always result <= 5\n"
                "  with fonte.damage_type = \"minecraft:fall\"\n  always result == 0\nend\n")
        self.assertEqual(self.erros(alvo), [])
        self.falha(alvo, "(10) == 5; com (dano = 10), result = 6", lua=GUARDA.replace("return 5", "return 6"))

    def test_decisoes(self):
        alvo = """on_tick(mob)
  never calls mob:attack
  with j = entity("minecraft:player"), j:pos() = vec(1, 0, 0)
  () calls mob:attack(j, 4)
  () never calls mob:heal
  () then j:health() == 16
  with j:health() = 3, mob:health() = 15
  () calls mob:heal(2)
  () then mob:health() == 17 and mob.vars.conta.n == 1
  with mob.vars.conta.n = 7
  () then mob.vars.conta.n == 8
  with mob:cooldown("golpe") = false
  () never calls mob:attack
  with mob:cooldown("golpe") = true, j:pos() = vec(5, 0, 0)
  () never calls mob:attack
  with a = entity("minecraft:bee"), b = entity("minecraft:bee"), a:pos() = vec(2, 0, 0)
  () calls a:push(vec(0, 2, 0))
  () calls b:push(vec(0, 1, 0))
  with j:pos() = vec(3, 0, 0), c = entity("minecraft:cow"), c:pos() = vec(1, 0, 0)
  () calls c:jump
  with mob:health() = 5
  () calls mob:move_to(vec(0, 0, 0), 1.5)
  never calls mob:attack
end
ferido(e)
  with e:health() = 9
  () == true
  with e:health() = 10
  () == false
end
"""
        self.assertEqual(self.erros(alvo), [])
        self.falha(alvo, "() never calls mob:attack; com ()", lua=GUARDA.replace("mob:distance(a) < 2", "true"))
        self.falha(alvo, "calls = [mob:move_to(vec(0, 0, 0), 1.5)]", lua=GUARDA.replace("e:health() < 10", "true"))

    def test_pede_o_valor_que_falta(self):
        self.falha("on_death(mob, fonte)\n  () calls mob:drop_item\nend\n",
                   'quanto vale mob:biome() (linha 32 do script); escreva acima: with mob:biome() = valor')
        base = 'on_death(mob, fonte)\n  with mob:biome() = "minecraft:desert"\n'
        self.assertEqual(self.erros(base + '  () calls mob:drop_item("minecraft:apple")\n'
                                    # os números salvos no mundo são inteiros, como no jogo
                                    '  () then mob:world_number("mortes") == 1\n'
                                    '  with mob:world_number("mortes") = 4\n'
                                    '  () then mob:world_number("mortes") == 5\nend\n'), [])
        self.falha(base + "  () calls mob:jump\nend\n", "não cumpre")  # chance(0.5): precisa valer sempre
        self.falha(base + "  never calls mob:jump\nend\n", "não cumpre")

    def test_erros_de_escrita(self):
        for item, trecho in (
            ("() calls mob:health", "só lê o jogo"), ("() calls x:heal", "não é uma entidade deste contrato"),
            ("() calls mob:hel(2)", "você quis dizer"), ('() calls mob:heal("a")', "precisa ser número"),
            ("() calls mob:heal(1, 2)", "recebe até 1"), ("() calls mob", "esperado ':' e o método"),
            ("() then mob:heal(2)", "muda o jogo"), ("() then mob:cooldown(\"x\", 1)", "muda o jogo"),
            ("() == 1", "não devolve valor"), ("(1) calls mob:heal", "ficam de fora"),
            ('with mob:health() = "a"', "mob:health() é number, não string"),
            ("with mob:nearby() = 1", "não tem um valor"), ("with mob:helth() = 1", "você quis dizer"),
            ("with mob:heal() = 1", "não tem um valor"), ("with mob.vars.x = 1", "não foi declarado"),
            ("with mob:health(1) = 1", "recebe até 0"), ("with x = 1", "with aceita nome"),
        ):
            with self.subTest(item=item):
                self.falha(f"on_tick(mob)\n  {item}\n  () calls mob:heal\nend\n", trecho)


class Pedaco(unittest.TestCase):
    def test_comeco_depois_do_fim_nao_devolve_nada(self):
        """Como no Lua; o runtime.rs faz a mesma conta (testes/checar_contratos.py compara os dois)."""
        from core.script.contrato.avaliador import pedaco
        casos = {(5.0, 9.0): "", (4.0, 9.0): "", (3.0, 9.0): "c", (0.0, 2.0): "ab", (-2.0, -1.0): "bc", (-9.0, 1.0): "a"}
        for (i, j), esperado in casos.items():
            self.assertEqual(pedaco("abc", i, j), esperado, (i, j))


class Cache(unittest.TestCase):
    """O cache só pode mudar o tempo: a segunda compilação diz o mesmo que a primeira."""

    LUA = ("local function dobro(n: number): number\n  return n * 2\nend\n"
           "function on_use(jogador: entity): boolean\n  return dobro(1) > 0\nend\n")

    def compilar_com(self, lua: str, pasta: Path) -> list:
        from unittest import mock
        import core.script.contrato as contrato
        with mock.patch.object(contrato.cache, "PASTA", pasta), mock.patch.object(contrato, "MUITOS", 1), \
                mock.patch.object(contrato, "_conferir", wraps=contrato._conferir) as conferir, \
                mock.patch.object(contrato.os, "cpu_count", return_value=1):
            erros, _, _ = rodar("dobro(n)\n  (2) == 4\nend\n", lua)
        return [erros, conferir.call_count]

    def test_lembra_e_percebe_mudanca(self):
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp) / "contratos"
            certo = self.LUA
            self.assertEqual(self.compilar_com(certo, pasta), [[], 1])
            self.assertEqual(self.compilar_com(certo, pasta), [[], 0])            # lembrou
            errado = certo.replace("n * 2", "n * 3")
            primeira = self.compilar_com(errado, pasta)                           # mudou: roda de novo
            self.assertEqual(primeira[1], 1)
            self.assertTrue(primeira[0])
            self.assertEqual(self.compilar_com(errado, pasta), [primeira[0], 0])  # e o erro também fica


if __name__ == "__main__":
    unittest.main()
