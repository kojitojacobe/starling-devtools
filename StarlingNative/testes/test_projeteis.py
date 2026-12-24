"""Etapa 3: projéteis próprios (behavior/projectiles/), os scripts deles e o :shoot()."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO, png  # noqa: E402

VISUAL = 'texture = "assets/textures/item/bola.png"\n'
ITEM = 'name = "Pedra"\ntemplate = "minecraft:stick"\n'
FUNC = 'script = "scripts/func/f.lua"\n[[trigger]]\ntype = "command"\ncommand = "f"\n'
ATIRA = 'function run(jogador)\n  jogador:shoot("bola")\nend\n'


def compilar(toml: str = VISUAL, atira: str | None = None, **arquivos):
    base = {"manifest.toml": MANIFESTO, "assets/textures/item/bola.png": png(16, 16),
            "behavior/projectiles/bola.toml": toml}
    if atira:
        base |= {"behavior/func/f.toml": FUNC, "behavior/scripts/func/f.lua": atira}
    base |= arquivos.pop("arquivos", {})
    return compilar_mod(base)


class Projeteis(unittest.TestCase):
    def recusa(self, trecho: str, *args, **kw):
        erros, _ = compilar(*args, **kw)
        self.assertIn(trecho, "\n".join(str(e) for e in erros))

    def test_so_dados(self):
        erros, pacote = compilar('item = "pedra"\ndamage = 4\n', arquivos={"behavior/items/pedra.toml": ITEM})
        self.assertEqual(erros, [])
        self.assertEqual(json.loads(pacote["data/joias/sunrise/entity_type/bola.json"]),
                         {"template": "minecraft:snowball", "item": "joias:pedra", "damage": 4.0})
        self.assertNotIn("Cargo.toml", pacote)  # nada além da bola de neve: não precisa compilar no aparelho

    def test_com_textura_cria_o_item_fora_da_aba(self):
        erros, pacote = compilar('name = "Bola"\n' + VISUAL, ATIRA)
        self.assertEqual(erros, [])
        self.assertIn("data/joias/sunrise/item/bola.json", pacote)
        self.assertNotIn("data/joias/sunrise/creative_tab/simplemod_items.json", pacote)
        self.assertEqual(json.loads(pacote["assets/joias/lang/en_us.json"])["entity.joias.bola"], "Bola")

    def test_tabela_do_rust(self):
        toml = VISUAL + ('damage = 6\nspeed = 2\ngravity = false\nlifetime = 4\npierce = 2\nfire_seconds = 3\n'
                         'trail = "minecraft:flame"\neffects = [{ effect = "minecraft:poison", level = 2, seconds = 3 }]\n'
                         '[explosion]\npower = 2\nfire = true\n')
        erros, pacote = compilar(toml, ATIRA)
        self.assertEqual(erros, [])
        rs = str(pacote["src/sm_projetil.rs"])
        for trecho in ('tipo: "joias:bola"', "gravidade: false", "vida: 80", "atravessa: 2", "fogo: 60",
                       '("minecraft:poison", 60, 1)', "explosao: Some((2.0, true, false))", 'rastro: "minecraft:flame"'):
            self.assertIn(trecho, rs)
        self.assertNotIn("/*ON_", rs)

    def test_sem_script_nao_usa_o_runtime(self):
        erros, pacote = compilar('item = "pedra"\ntrail = "minecraft:flame"\n',
                                 arquivos={"behavior/items/pedra.toml": ITEM})
        self.assertEqual(erros, [])
        self.assertNotIn("sm_rt", str(pacote["src/sm_projetil.rs"]))
        self.assertIn("fn server_stopped", str(pacote["src/lib.rs"]))

    def test_eventos(self):
        lua = ("vars = { n = 0 }\nfunction on_launch(p, dono)\n  p.vars.n = 1\nend\nfunction on_tick(p)\n  p.vars.n = p.vars.n + 1\nend\n"
               "function on_hit(p, alvo, dono)\n  return p.vars.n > 3\nend\nfunction on_hit_block(p, ponto, bloco, dono)\n"
               '  return bloco ~= "minecraft:glass"\nend\nfunction on_expire(p)\n  p:explode(1)\nend\n')
        erros, pacote = compilar(VISUAL, ATIRA, arquivos={"behavior/scripts/projectiles/bola.lua": lua})
        self.assertEqual(erros, [])
        rs = str(pacote["src/sm_projetil.rs"])
        for ev in ("on_launch", "on_tick", "on_hit", "on_hit_block", "on_expire", "leave"):
            self.assertIn(f"projectile_bola::{ev}(", rs)

    def test_o_mob_pode_recusar_antes(self):
        """on_projectile do mob vem antes do impacto: um tiro recusado não gasta o projétil."""
        mob = 'id = "alvo"\nbase = "minecraft:zombie"\n'
        lua = "function on_projectile(mob, projetil, tipo)\n  return false\nend\n"
        erros, pacote = compilar(VISUAL, ATIRA, arquivos={"behavior/mobs/alvo.toml": mob, "behavior/scripts/mobs/alvo.lua": lua})
        self.assertEqual(erros, [])
        lib = str(pacote["src/lib.rs"])
        self.assertEqual(lib.count("fn projectile_impact("), 1)
        self.assertLess(lib.index("script_alvo::projectile("), lib.index("sm_projetil::impact(host, event)"))
        # Num bloco não há mob atingido: o impacto do projétil precisa rodar do mesmo jeito.
        self.assertNotIn("return Flow::Continue", lib[lib.index("fn projectile_impact("):lib.index("sm_projetil::impact(host, event)")])

    def test_atirar(self):
        for chamada in ('j:shoot("bola", j:nearest("*", 8))', 'j:shoot("bola", j:pos(), 15)', 'j:shoot("bola")'):
            erros, _ = compilar(VISUAL, f"function run(j)\n  local t = {chamada}\n  if t ~= nil then t:set_silent(true) end\nend\n")
            self.assertEqual(erros, [], chamada)
        self.recusa("não existe em behavior/projectiles/", VISUAL, 'function run(j)\n  j:shoot("outra")\nend\n')
        self.recusa("entre aspas", VISUAL, 'function run(j)\n  j:shoot(j:name())\nend\n')

    def test_erros(self):
        pedra = {"behavior/items/pedra.toml": ITEM}
        self.recusa("falta a aparência", "damage = 1\n")
        self.recusa("não os dois", 'item = "pedra"\n' + VISUAL, arquivos=pedra)
        self.recusa("deve ser o id de um item seu", 'item = "minecraft:stone"\n')
        self.recusa("já existe um item ou bloco 'bola'", VISUAL, arquivos={"behavior/items/bola.toml": ITEM})
        self.recusa("speed deve ser", VISUAL + "speed = 0\n")
        self.recusa("pierce deve ser", VISUAL + "pierce = 1.5\n")
        self.recusa("gravity deve ser", VISUAL + "gravity = 0.5\n")
        self.recusa("trail deve ser um id", VISUAL + 'trail = "chama"\n')
        self.recusa("não existe em behavior/particles/", VISUAL + 'trail = "joias:chama"\n')
        self.recusa("[explosion].power", VISUAL + "[explosion]\nfire = true\n")
        self.recusa("campo desconhecido 'dano'", VISUAL + "dano = 3\n")
        self.recusa("effects[0].seconds", VISUAL + 'effects = [{ effect = "minecraft:speed", seconds = 0 }]\n')
        self.recusa("já é do projétil", 'item = "pedra"\n',
                    arquivos=pedra | {"behavior/projectiles/outra.toml": 'item = "pedra"\n'})
        self.recusa("já existe um mob 'bola'",
                    arquivos={"behavior/mobs/bola.toml": 'id = "bola"\nbase = "minecraft:zombie"\n'})
        self.recusa("deve ser o de um projétil", arquivos={"behavior/scripts/projectiles/x.lua": "function on_tick(p)\nend\n"})


if __name__ == "__main__":
    unittest.main()
