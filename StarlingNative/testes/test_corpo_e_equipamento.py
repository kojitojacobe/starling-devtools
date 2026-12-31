"""2.3.0: partes do corpo, armadura 3D, dano extra, distribuição dos minérios e abas do criativo."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_blocos import compilar_mod  # noqa: E402
from test_equipamento import MANIFESTO, png  # noqa: E402

COM_GECKO = MANIFESTO.replace("uses_geckolib = false", "uses_geckolib = true")
GEO = json.dumps({"format_version": "1.12.0", "minecraft:geometry": [{
    "description": {"identifier": "geometry.x", "texture_width": 64, "texture_height": 64},
    "bones": [{"name": n, "pivot": [0, 24, 0]} for n in ("armorHead", "armorLeggingTorso")]}]})
MOB = 'name = "Bicho"\nbase = "minecraft:wolf"\n'
PARTE = "[[hitboxes]]\nposition = [0, 0.6, 1.5]\nsize = 0.5\n"
ITEM = 'name = "X"\ntemplate = "minecraft:iron_sword"\n'


class Base(unittest.TestCase):
    def compila(self, manifesto=MANIFESTO, **arquivos):
        erros, pacote = compilar_mod({"manifest.toml": manifesto, **arquivos.pop("mais", {}),
                                      **{f"behavior/{k.replace('__', '/')}.toml": v for k, v in arquivos.items()}})
        return "\n".join(erros), pacote


class Partes(Base):
    def test_partes_viram_codigo(self):
        lua = "function on_interact(mob, item, jogador)\n  return true\nend\n"
        erros, p = self.compila(mobs__bicho=MOB + PARTE + 'name = "head"\ndamage = 1.5\n',
                                mais={"behavior/scripts/mobs/bicho.lua": lua})
        self.assertEqual(erros, "")
        self.assertIn('("joias:bicho", &[[0.0, 0.6, 1.5, 0.5, 1.5]])', p["src/sm_parte.rs"].decode())
        lib = p["src/lib.rs"].decode()
        for trecho in ("mod sm_parte;", "sm_parte::register(registrar);", "sm_parte::varrer(host);", "sm_parte::reset();",
                       "sm_parte::tick(host, e, kind);", "sm_parte::dono(&*host, event.entity as u32)"):
            self.assertIn(trecho, lib)

    def test_mob_sem_partes_nao_leva_o_modulo(self):
        _, p = self.compila(mobs__bicho=MOB + "size = [1, 1]\n")
        self.assertNotIn("src/sm_parte.rs", p)

    def test_erros(self):
        for ruim, trecho in (("hitboxes = []\n", "hitboxes deve ser"), ("[[hitboxes]]\nsize = 1\n", "position obrigatório"),
                             ("[[hitboxes]]\nposition = [0, 1, 0]\nsize = 9\n", "size obrigatório"),
                             (PARTE + "damage = -1\n", "damage deve ser"), (PARTE + "cor = 1\n", "cor"),
                             (PARTE + "name = 1\n", "name deve ser texto")):
            with self.subTest(ruim):
                self.assertIn(trecho, self.compila(mobs__bicho=MOB + ruim)[0])


class TickSoDosNossos(Base):
    """entity_tick_post é tudo ou nada: quem o ouve faz o jogo parar em CADA mob do mundo (medido: 0,8 ms por mob)."""

    def test_mob_com_script_e_partes(self):
        lua = "function on_tick(mob)\n  mob:stop()\nend\n"
        erros, pacote = self.compila(mobs__bicho=MOB + PARTE, mais={"behavior/scripts/mobs/bicho.lua": lua})
        self.assertEqual(erros, "")
        lib = pacote["src/lib.rs"].decode()
        self.assertNotIn("fn entity_tick_post", lib)
        self.assertNotIn("fn entity_tick_pre", lib)
        self.assertIn("fn level_tick_post(", lib)
        for trecho in ("sm_tick::da_vez(&*host, event.level)", "sm_tick::entrou(event.subject.id(), event.kind, event.dimension);",
                       "sm_tick::saiu(event.entity, event.dimension);", "sm_tick::reset();", "script_bicho::tick(host, e);"):
            self.assertIn(trecho, lib)
        self.assertIn('&["joias:bicho"]', pacote["src/sm_tick.rs"].decode())

    def test_so_partes(self):
        _, pacote = self.compila(mobs__bicho=MOB + PARTE)
        self.assertIn("src/sm_tick.rs", pacote)
        self.assertNotIn("fn entity_tick_post", pacote["src/lib.rs"].decode())


class ComponentesComCampo(Base):
    def test_pilha_e_raridade_usam_o_campo(self):
        """Como componente, o Starling recusa o conteúdo do mod inteiro (check_components, em sunrise-mod-package)."""
        for campo, valor in (("max_stack_size", "1"), ("rarity", '"epic"')):
            erros, _ = self.compila(items__x=ITEM + f'[components]\n"minecraft:{campo}" = {valor}\n')
            self.assertIn(f"use o campo {campo}", erros)
            erros, _ = self.compila(items__x=ITEM + f"{campo} = {valor}\n")
            self.assertEqual(erros, "")


class TagsDoForge(Base):
    def test_receita_com_tag_do_forge(self):
        """O Starling só conhece as tags comuns como c:, e uma receita recusada impede o mundo de abrir."""
        receita = 'type = "shapeless"\nresult = "minecraft:stick"\ningredients = ["#%s"]\n'
        erros, _ = self.compila(recipes__x=receita % "forge:slimeballs")
        self.assertIn("a tag #forge:slimeballs não existe no Starling", erros)
        erros, p = self.compila(recipes__x=receita % "c:slime_balls")
        self.assertEqual(erros, "")
        pega = json.loads(p["data/joias/advancement/recipes/x.json"])["criteria"]["has_ingredient_0"]
        self.assertEqual(pega["conditions"]["items"], [{"items": "#c:slime_balls"}])


class Armadura3D(Base):
    TOML = ('name = "Elmo"\n[armor]\nslot = "head"\nmaterial = "escama"\nmodel = "assets/geo/armor/escama.geo.json"\n')

    def arquivos(self):
        return {"assets/geo/armor/escama.geo.json": GEO, "assets/textures/armor/escama.png": png(64, 64),
                "assets/textures/armor/escama_legs.png": png(64, 64)}

    def test_quem_desenha_e_a_biblioteca(self):
        erros, p = self.compila(COM_GECKO, items__elmo=self.TOML, items__calca=self.TOML.replace('"head"', '"legs"'),
                                mais=self.arquivos())
        self.assertEqual(erros, "")
        veste = json.loads(p["data/joias/sunrise/item/elmo.json"])["components"]["minecraft:equippable"]
        self.assertNotIn("asset_id", veste)
        self.assertFalse([k for k in p if "/equipment/" in k])
        lib = p["src/lib.rs"].decode()
        self.assertIn('GeoArmorRenderer::new("joias:geo/armor/escama.geo.json", "joias:entity/armor/escama").items(&["joias:elmo"])', lib)
        self.assertIn('"joias:entity/armor/escama_legs").items(&["joias:calca"])', lib)
        for trecho in ('geckolib::armor::register(registrar, "joias");', "geckolib::armor::register_layers(event);",
                       "geckolib::armor::server_tick(host);"):
            self.assertIn(trecho, lib)
        # O atlas do jogo só carrega textures/entity/ dos mods: fora dali a armadura fica invisível.
        for nome in ("escama", "escama_legs"):
            self.assertEqual(p[f"assets/joias/textures/entity/armor/{nome}.png"], png(64, 64))

    def test_erros(self):
        for manifesto, toml, trecho in (
                (MANIFESTO, self.TOML, "model requer uses_geckolib"),
                (COM_GECKO, self.TOML.replace("escama.geo", "nada.geo"), "model deve apontar"),
                (COM_GECKO, self.TOML.replace('"escama"', '"outro"'), "falta a textura do model"),
                (COM_GECKO, self.TOML.replace('"head"', '"feet"'), "precisa de um destes ossos"),
                (COM_GECKO, self.TOML.replace('"escama"', '"minecraft:iron"'), "um material seu"),
                (COM_GECKO, self.TOML + 'equip_sound = "x"\n', "equip_sound deve ser"),
                (COM_GECKO, self.TOML.split("model")[0] + 'texture = "assets/textures/armor/escama.png"\n', "texture só vale com model")):
            with self.subTest(trecho):
                self.assertIn(trecho, self.compila(manifesto, items__elmo=toml, mais=self.arquivos())[0])


class DanoExtraETags(Base):
    def test_soma_no_golpe(self):
        erros, p = self.compila(items__espada=ITEM + 'tags = ["c:swords"]\n[[damage_bonus]]\ntarget = "#minecraft:undead"\namount = 2\n'
                                                     '[[damage_bonus]]\ntarget = "minecraft:pig"\namount = 1.5\n')
        self.assertEqual(erros, "")
        lib = p["src/lib.rs"].decode()
        self.assertIn('("joias:espada", "#minecraft:undead", 2.0), ("joias:espada", "minecraft:pig", 1.5)', lib)
        for trecho in ("sm_dano::tick(&*host);", "sm_dano::a_mais(arma, event.kind)", "sm_dano::reset();"):
            self.assertIn(trecho, lib)
        self.assertEqual(json.loads(p["data/c/tags/item/swords.json"]), {"values": ["joias:espada"]})

    def test_erros(self):
        for ruim, trecho in (("damage_bonus = 2\n", "damage_bonus deve ser"),
                             ('[[damage_bonus]]\ntarget = "zumbi"\namount = 1\n', "target deve ser"),
                             ('[[damage_bonus]]\ntarget = "minecraft:pig"\namount = 0\n', "amount deve ser"),
                             ('[[damage_bonus]]\ntarget = "minecraft:pig"\namount = 1\nx = 1\n', "campo desconhecido"),
                             ("tags = []\n", "tags deve ser")):
            with self.subTest(ruim):
                self.assertIn(trecho, self.compila(items__espada=ITEM + ruim)[0])


class Experiencia(Base):
    BLOCO = 'name = "Safira"\ntemplate = "minecraft:stone"\n'

    def test_xp(self):
        erros, p = self.compila(blocks__safira=self.BLOCO + "xp = [3, 7]\n")
        self.assertEqual(erros, "")
        self.assertIn("registrar.block_part(bloco, sm_xp::Xp(3, 7));", p["src/lib.rs"].decode())

    def test_erro(self):
        for ruim in ("3", "[7, 3]", "[0, 2000]"):
            self.assertIn("xp deve ser", self.compila(blocks__safira=self.BLOCO + f"xp = {ruim}\n")[0])


class VoltaAoNormal(Base):
    BLOCO = 'name = "Terra queimada"\ntemplate = "minecraft:dirt"\n'

    def test_estado_e_parte(self):
        erros, p = self.compila(blocks__queimada=self.BLOCO + 'revert = { to = "minecraft:dirt", chance = 3 }\n')
        self.assertEqual(erros, "")
        d = json.loads(p["data/joias/sunrise/block/queimada.json"])
        self.assertEqual(d["state_properties"], {"reverting": {"type": "boolean"}})
        self.assertEqual(d["default_state"], {"reverting": "false"})
        self.assertEqual(d["properties"]["random_ticks"], {"property": "reverting", "values": ["true"]})
        self.assertIn('registrar.block_part(bloco, sm_volta::Volta("minecraft:dirt", 3));', p["src/lib.rs"].decode())

    def test_erro(self):
        for ruim in ('"minecraft:dirt"', '{ to = "terra" }', '{ to = "minecraft:dirt", chance = 0 }', "{ chance = 2 }"):
            self.assertIn("revert deve ser", self.compila(blocks__queimada=self.BLOCO + f"revert = {ruim}\n")[0])
        self.assertIn("tire random_ticks", self.compila(
            blocks__queimada=self.BLOCO + 'random_ticks = true\nrevert = { to = "minecraft:dirt" }\n')[0])


class Minerio(Base):
    ORE = 'block = "minecraft:gold_block"\nbiomes = "#minecraft:is_overworld"\nheight = [-16, 112]\nvein_size = 4\nper_chunk = 4\n'

    def test_meio_e_ar(self):
        erros, p = self.compila(worldgen__ouro=self.ORE + 'distribution = "middle"\nair_exposure = 0.5\n')
        self.assertEqual(erros, "")
        colocado = json.loads(p["data/joias/worldgen/placed_feature/ore_ouro.json"])
        self.assertEqual(colocado["placement"][2]["height"]["type"], "minecraft:trapezoid")
        self.assertEqual(json.loads(p["data/joias/worldgen/feature/ore_ouro.json"])["discard_chance_on_air_exposure"], 0.5)

    def test_erros(self):
        self.assertIn("distribution inválido", self.compila(worldgen__ouro=self.ORE + 'distribution = "x"\n')[0])
        self.assertIn("air_exposure deve ser", self.compila(worldgen__ouro=self.ORE + "air_exposure = 2\n")[0])


class Abas(Base):
    def test_ordem_e_sobra(self):
        erros, p = self.compila(items__b=ITEM, items__a=ITEM, items__c=ITEM,
                                creative_tabs__armas='name = "Armas"\nitems = ["b", "minecraft:stick", "a"]\n')
        self.assertEqual(erros, "")
        aba = json.loads(p["data/joias/sunrise/creative_tab/armas.json"])
        self.assertEqual(aba, {"title": "itemGroup.joias.armas", "icon": "joias:b", "items": ["joias:b", "minecraft:stick", "joias:a"]})
        self.assertEqual(json.loads(p["data/joias/sunrise/creative_tab/simplemod_items.json"])["items"], ["joias:c"])
        self.assertEqual(json.loads(p["assets/joias/lang/en_us.json"])["itemGroup.joias.armas"], "Armas")

    def test_tudo_listado_nao_cria_a_aba_automatica(self):
        _, p = self.compila(items__a=ITEM, creative_tabs__armas='name = "Armas"\nitems = ["a"]\n')
        self.assertNotIn("data/joias/sunrise/creative_tab/simplemod_items.json", p)

    def test_erros(self):
        for toml, trecho in (('items = ["a"]\n', "name obrigatório"), ('name = "A"\n', "items obrigatório"),
                             ('name = "A"\nitems = ["z"]\n', "não existe no starmod"),
                             ('name = "A"\nitems = ["a", "a"]\n', "item repetido"), ('name = "A"\nitems = [1]\n', "deve ser o id"),
                             ('id = "simplemod_items"\nname = "A"\nitems = ["a"]\n', "repetido ou reservado")):
            with self.subTest(trecho):
                self.assertIn(trecho, self.compila(items__a=ITEM, creative_tabs__x=toml)[0])


if __name__ == "__main__":
    unittest.main()
