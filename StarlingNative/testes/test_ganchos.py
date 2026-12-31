"""Testes dos ganchos da 2.0.0 (core/native/ganchos.py): gatilhos pela fila, estados do jogador e
eventos de mob, item, bloco e efeito.

Para compilar o Rust de todos eles de verdade: python3 testes/checar_cargo.py --ganchos
"""
from __future__ import annotations

import re
import sys
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))

from core import func  # noqa: E402
from core.native import ganchos  # noqa: E402
from core.native.assinaturas import ASSINATURAS  # noqa: E402
from core.script import api  # noqa: E402
from core.spawn_egg import egg_png  # noqa: E402
from test_hud import compilar_mod  # noqa: E402

FILA = (*ganchos.EVENTO, *ganchos.ESTADO)
MANIFESTO = ('format_version = 1\nid = "ganchos"\nname = "Ganchos"\nversion = "0.1.0"\n'
             'description = "Teste."\nauthors = ["StarlingNative"]\nuses_geckolib = false\n')
VANILLA = 'target = "minecraft:{0}"\n'
BLOCO = 'id = "piso"\ntemplate = "minecraft:stone"\ntexture = "assets/textures/block/piso.png"\n'
VALOR = {api.NUM: "1", api.BOOL: "false"}
EFEITO = 'category = "harmful"\ncolor = "#3366ff"\n'
LER = '  jogador:tell(jogador:event_id() .. jogador:event_value() .. jogador:event_pos().x)\n'


def funcao(gatilhos) -> dict[str, str]:
    """Uma função com esses gatilhos, que lê os dados do acontecimento."""
    toml = 'script = "scripts/func/f.lua"\n' + "".join(f'\n[[trigger]]\ntype = "{g}"\n' for g in gatilhos)
    return {"behavior/func/f.toml": toml, "behavior/scripts/func/f.lua": f"function run(jogador)\n{LER}end\n"}


def script(eventos: dict) -> str:
    """Um script com todos esses eventos, que usa cada parâmetro e devolve um valor."""
    saida = ["vars = { soma = 0, texto = \"\" }"]
    for nome, ev in eventos.items():
        corpo, v = [], f"{ev.names[0]}.vars"
        for pnome, tipo in zip(ev.names[1:], ev.params[1:]):
            if tipo == api.NUM:
                corpo.append(f"  {v}.soma = {v}.soma + {pnome}")
            elif tipo == api.STR:
                corpo.append(f"  {v}.texto = {pnome}")
            elif tipo == api.VEC:
                corpo.append(f"  {v}.soma = {v}.soma + {pnome}.x")
            elif tipo == api.BOOL:
                corpo.append(f"  if {pnome} then {v}.soma = 0 end")
            elif tipo == api.ENT and ev.full:
                corpo.append(f"  if {pnome} ~= nil then {pnome}:set_fire(1) end")
        if ev.returns:
            corpo.append(f"  if {v}.soma > 5 then return {VALOR[ev.returns]} end")
        saida.append("\n".join([f"function {nome}({', '.join(ev.names)})", *corpo, "end"]))
    return "\n\n".join(saida) + "\n"


def addon(antigos: bool) -> dict:
    """Um mod com todos os ganchos; `antigos` soma os gatilhos e eventos que já existiam (mesmos hooks)."""
    novos_item = {n: e for n, e in api.ITEM_EVENTS.items() if n in ganchos.ITEM or n in ganchos.VESTIDO}
    novos_bloco = {n: e for n, e in api.BLOCK_EVENTS.items() if n in (*ganchos.BLOCO, *ganchos.PASSOS, ganchos.BLOCO_EXPLOSAO)}
    novos_efeito = {n: e for n, e in api.EFFECT_EVENTS.items() if n in ganchos.EFEITO or n in ganchos.EFEITO_LEVE}
    efeito = script(api.EFFECT_EVENTS if antigos else novos_efeito)
    sem_foto = {n: e for n, e in api.ITEM_EVENTS.items() if n != "on_screenshot"}
    mob = script(api.EVENTS if antigos else api.MOB_HOOK_EVENTS)
    return {
        "manifest.toml": MANIFESTO,
        **funcao((*func.PLAYER_TRIGGERS, *FILA) if antigos else FILA),
        "behavior/vanilla/zombie.toml": VANILLA.format("zombie"),
        "behavior/vanilla/creeper.toml": VANILLA.format("creeper"),
        "behavior/scripts/vanilla/zombie.lua": mob,
        "behavior/scripts/vanilla/creeper.lua": mob,
        "behavior/scripts/items/vanilla/stick.lua": script(sem_foto if antigos else novos_item),
        "behavior/scripts/items/vanilla/bow.lua": script(sem_foto if antigos else novos_item),
        "behavior/effects/frio.toml": EFEITO,
        "behavior/effects/calor.toml": EFEITO,
        "behavior/scripts/effects/frio.lua": efeito,
        "behavior/scripts/effects/calor.lua": efeito,
        "behavior/blocks/piso.toml": BLOCO,
        "assets/textures/block/piso.png": egg_png("#000000", "#ffffff"),
        "behavior/scripts/blocks/piso.lua": script(api.BLOCK_EVENTS if antigos else novos_bloco),
    }


def addon_simples() -> dict:
    """Os mesmos ganchos com um script de cada tipo (o Rust gerado muda quando só um mob usa o evento)."""
    return {n: v for n, v in addon(False).items() if "creeper" not in n and "calor" not in n and not n.endswith("bow.lua")}


def gravar(arquivos: dict, destino: Path) -> Path:
    with zipfile.ZipFile(destino, "w") as z:
        for nome, dados in arquivos.items():
            z.writestr(nome, dados)
    return destino


def metodos(lib: str) -> list[str]:
    return re.findall(r"^    fn (\w+)\(&self", lib, re.M)


class Ganchos(unittest.TestCase):
    def lib(self, arquivos: dict) -> str:
        erros, pacote = compilar_mod({"manifest.toml": MANIFESTO, **arquivos})
        self.assertEqual(erros, [])
        self.pacote = pacote
        return pacote["src/lib.rs"].decode()

    def test_quantos_sao(self):
        """200 ganchos (125 gatilhos e 75 eventos), mais 50 eventos e o use_block; na 2.2.0, 329 gatilhos e 50 eventos."""
        self.assertEqual(len(FILA), 126 + 300 + 29)
        item = [*ganchos.ITEM, *ganchos.VESTIDO]
        bloco = [*ganchos.BLOCO, *ganchos.PASSOS, ganchos.BLOCO_EXPLOSAO]
        efeito = [*ganchos.EFEITO, *ganchos.EFEITO_LEVE]
        self.assertEqual([len(api.MOB_HOOK_EVENTS), len(item), len(bloco), len(efeito)],
                         [50 + 15 + 37, 15 + 12 + 1, 10 + 8 + 3, 15 + 9])
        for nomes, tabela in ((item, api.ITEM_EVENTS), (bloco, api.BLOCK_EVENTS), (efeito, api.EFFECT_EVENTS)):
            self.assertEqual([n for n in nomes if n not in tabela], [])
        for nome, ev in api.EFFECT_EVENTS.items():
            self.assertEqual(ev.full, nome not in ganchos.EFEITO_LEVE, nome)

    def test_a_idade_do_mob_nao_pula_nos_eventos(self):
        """mob:age() e :cooldown() contam os ticks do mob; só item, bloco e efeito usam o relógio do servidor."""
        relogio = "st.age = rt::now();"
        self.lib({"behavior/vanilla/zombie.toml": VANILLA.format("zombie"),
                  "behavior/scripts/vanilla/zombie.lua": script({"on_tamed": api.EVENTS["on_tamed"]})})
        self.assertFalse([n for n, d in self.pacote.items() if n.endswith("zombie.rs") and relogio in d.decode()])

    def test_tabelas_iguais(self):
        docs = {**func.QUEUED_TRIGGERS, **func.STATE_TRIGGERS, **func.WORLD_TRIGGERS, **func.GLOBAL_TRIGGERS}
        self.assertEqual(set(docs), set(FILA))
        self.assertFalse(set(docs) & set(func.PLAYER_TRIGGERS))
        self.assertEqual({*ganchos.MOB, *ganchos.MOB_LEVE, *ganchos.MOB_ESTADO, ganchos.MOB_EXPLOSAO}, set(api.MOB_HOOK_EVENTS))
        for ev in ganchos.MOB_LEVE:
            self.assertFalse(api.EVENTS[ev].full, ev)
        for ev in (*ganchos.MOB, *ganchos.MOB_ESTADO, ganchos.MOB_EXPLOSAO):
            self.assertTrue(api.EVENTS[ev].full, ev)

    def test_quem_recebe_o_gatilho_e_o_que_a_documentacao_diz(self):
        for nome, (_, _, quem, *_) in ganchos.EVENTO.items():
            tabela = {"P:": func.WORLD_TRIGGERS, "PE": func.WORLD_TRIGGERS, "T:": func.GLOBAL_TRIGGERS}.get(
                quem[:2], func.QUEUED_TRIGGERS)
            self.assertIn(nome, tabela)

    def test_cada_gatilho_liga_o_seu_hook(self):
        for nome, (hook, *_) in ganchos.EVENTO.items():
            with self.subTest(nome):
                lib = self.lib(funcao([nome]))
                self.assertIn(f"    fn {hook}(&self, ", lib)
                self.assertIn(f"// gatilho {nome}\n", lib)
                self.assertIn("sm_evento::rodar(host, despachar_evento);", lib)
                self.assertIn("src/sm_evento.rs", self.pacote)

    def test_estados_sao_lidos_no_tick(self):
        lib = self.lib(funcao(ganchos.ESTADO))
        fonte = (RAIZ / "core/script/metodos/evento.rs").read_text(encoding="utf-8")
        for i, nome in enumerate(ganchos.ESTADO):
            self.assertIn(f'({i}, "{nome}")', lib)
            self.assertIn(f'"{nome}" =>', fonte)  # sem isso o estado nunca mudaria

    def test_nenhum_metodo_repetido(self):
        for antigos in (False, True):
            lib = self.lib(addon(antigos))
            nomes = metodos(lib)
            self.assertEqual(len(nomes), len(set(nomes)), sorted(n for n in nomes if nomes.count(n) > 1))
            for tabela in (ganchos.EVENTO, ganchos.MOB, ganchos.MOB_LEVE, ganchos.ITEM, ganchos.BLOCO, ganchos.EFEITO,
                           ganchos.EFEITO_LEVE):
                for linha in tabela.values():
                    self.assertIn(linha[0], nomes)

    def test_divide_o_hook_com_o_que_ja_existia(self):
        arquivos = {**funcao(["attack"]),
                    "behavior/scripts/items/vanilla/stick.lua": "function on_hit(jogador, alvo)\n  return false\nend\n"}
        lib = self.lib(arquivos)
        self.assertEqual(lib.count("fn attack_entity("), 1)
        self.assertIn("// gatilho attack", lib)
        self.assertIn("::on_hit(host, e, alvo)", lib)

    def test_modulo_so_entra_quando_usado(self):
        self.lib({"behavior/func/f.toml": 'script = "scripts/func/f.lua"\n\n[[trigger]]\ntype = "join"\n',
                  "behavior/scripts/func/f.lua": 'function run(jogador)\n  jogador:tell("oi")\nend\n'})
        self.assertNotIn("src/sm_evento.rs", self.pacote)

    def test_assinaturas_em_dia(self):
        usados = {linha[0] for t in (ganchos.EVENTO, ganchos.MOB, ganchos.MOB_LEVE, ganchos.ITEM, ganchos.BLOCO,
                                        ganchos.EFEITO, ganchos.EFEITO_LEVE)
                  for linha in t.values()} | {"explosion_detonate"}
        usados |= {"entity_leave_level", "server_stopped"}  # as partes do corpo e o dano a mais (librs.py)
        self.assertEqual(usados, set(ASSINATURAS))

    def test_erros(self):
        erros, _ = compilar_mod({"manifest.toml": MANIFESTO, **funcao(["sneek"])})
        self.assertTrue(any("sneak" in e for e in erros), erros)
        erros, _ = compilar_mod({"manifest.toml": MANIFESTO,
                                 "behavior/vanilla/zombie.toml": VANILLA.format("zombie"),
                                 "behavior/scripts/vanilla/zombie.lua": "function on_jumpp(mob)\nend\n"})
        self.assertTrue(any("on_jump" in e for e in erros), erros)
        # on_jump não tem acesso ao mundo: mexer nele é erro, não silêncio
        erros, _ = compilar_mod({"manifest.toml": MANIFESTO,
                                 "behavior/vanilla/zombie.toml": VANILLA.format("zombie"),
                                 "behavior/scripts/vanilla/zombie.lua": "function on_jump(mob)\n  mob:set_fire(1)\nend\n"})
        self.assertTrue(any("set_fire" in e for e in erros), erros)


if __name__ == "__main__":
    unittest.main()
