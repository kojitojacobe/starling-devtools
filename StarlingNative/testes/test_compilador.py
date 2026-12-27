"""Testes do compilador StarlingNative (só Python; segundos).

Rode na pasta do StarlingNative:  python3 -m unittest discover -s testes -v
Para compilar o Rust gerado de verdade: python3 testes/checar_cargo.py
"""
from __future__ import annotations

import json
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sons import ogg  # noqa: E402
from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402
from core.script import compile_script  # noqa: E402

EXEMPLOS = [
    "exemplos/zumbi_cacador_abelhas/zumbi_cacador_abelhas.star",
    "exemplos/bloco_sorteio/bloco_sorteio.star",
    "exemplos/script_completo/script_completo.star",
    "exemplos/zumbi_vida_infinita/zumbi_vida_infinita.star",
    "exemplos/mob_zumbi/mob_zumbi.star",
    "exemplos/ferramentas_esmeralda/ferramentas_esmeralda.star",
    "exemplos/vanilla_zumbi_forte/vanilla_zumbi_forte.star",
    "exemplos/script_eventos/script_eventos.star",
    "exemplos/itens_e_funcoes/itens_e_funcoes.star",
    "exemplos/pocoes/pocoes.star",
    "exemplos/mob_animado/mob_animado.star",
    "exemplos/opcoes/opcoes.star",
    "exemplos/dados_salvos/dados_salvos.star",
    "exemplos/lua_unbreakable/lua_unbreakable.star",
    "exemplos/eventos_novos/eventos_novos.star",
    "exemplos/interface_mana/interface_mana.star",
    "exemplos/blocos_avancados/blocos_avancados.star",
    "exemplos/comandos_uteis/comandos_uteis.star",
    "exemplos/reacoes/reacoes.star",
    "exemplos/filtros/filtros.star",
    "exemplos/contratos/contratos.star",
    "exemplos/shaderpack_simples/shaderpack_simples.star",
    "exemplos/minerio_rubi/minerio_rubi.star",
    "exemplos/listas/listas.star",
    "exemplos/loja_npc/loja_npc.star",
    "exemplos/armario/armario.star",
    "exemplos/armadura_rubi/armadura_rubi.star",
    "exemplos/cozinha/cozinha.star",
    "exemplos/magia/magia.star",
]

# (script, trecho esperado na mensagem de erro)
ERROS = [
    ("function on_tick(mob)\n  mob:atack(mob:target(), 3)\nend", "você quis dizer :attack()"),
    ("function on_hurt(mob, dano, fonte)\n  mob:heal(2)\nend", "precisa do mundo"),
    ("function on_tick(mob)\n  mob.vars.raiva = true\nend", "não foi declarado em 'vars"),
    ('vars = { n = 0 }\nfunction on_tick(mob)\n  mob.vars.n = "oi"\nend', "guarda número, não texto"),
    ("function on_tick(mob)\n  contador = 1\nend", "variáveis globais não existem"),
    ("function on_update(mob)\nend", "evento desconhecido"),
    ("function on_tick(mob)\n  if mob:is_day() then\n    mob:jump()\nend", "esperado 'end'"),
    ('function on_tick(mob)\n  local p = "minecraft:smoke"\n  mob:particles(p)\nend', "texto escrito direto"),
    ("local function f(x)\n  return f(x)\nend\nfunction on_tick(mob)\n  local y = f(1)\nend", "recursão"),
    ('function on_tick(mob)\n  print("dia: " .. mob:is_day())\nend', "use tostring()"),
    ("function on_tick(mob)\n  local t = {a = 1}\nend", "só guarda itens em ordem"),
    ("function on_tick(mob)\n  goto fim\nend", "goto não é suportado"),
    ('function on_tick(mob)\n  mob:add_effect("Speed")\nend', "id inválido"),
]


class Exemplos(unittest.TestCase):
    def test_exemplos_compilam(self):
        for rel in EXEMPLOS:
            with self.subTest(rel), tempfile.TemporaryDirectory() as tmp:
                saida = compile_addon(RAIZ / rel, Path(tmp) / "x.smod")
                with zipfile.ZipFile(saida) as z:
                    nomes = z.namelist()
                    self.assertIn("sunrise-mod.toml", nomes)
                    self.assertFalse(any(n.startswith("runtime/") for n in nomes), "Lua não vai mais no .smod")
                    if "Cargo.toml" in nomes:
                        cargo = z.read("Cargo.toml").decode()
                        self.assertNotIn("mlua", cargo)
                        self.assertNotIn("rustgeckolib", cargo)
                        lib = z.read("src/lib.rs").decode()
                        self.assertNotIn("rustgeckolib::", lib)
                        if "use crate::geckolib" in lib:
                            self.assertIn("src/geckolib/mod.rs", nomes)

    def test_script_vira_rust(self):
        with tempfile.TemporaryDirectory() as tmp:
            saida = compile_addon(RAIZ / EXEMPLOS[0], Path(tmp) / "x.smod")
            with zipfile.ZipFile(saida) as z:
                self.assertIn("src/sm_rt.rs", z.namelist())
                mod = z.read("src/script_zumbi_cacador_abelhas.rs").decode()
                lib = z.read("src/lib.rs").decode()
        self.assertIn("fn ev_on_tick", mod)
        self.assertIn("fn server_stopped", lib)
        self.assertIn("remove_target_goal", lib)


class ErrosDeScript(unittest.TestCase):
    def test_mensagens(self):
        for fonte, trecho in ERROS:
            with self.subTest(trecho):
                resultado, erros = compile_script("x.lua", fonte, "m", "x")
                self.assertIsNone(resultado)
                self.assertTrue(any(trecho in e.message for e in erros), [e.message for e in erros])

    def test_varios_erros_de_uma_vez(self):
        fonte = 'function on_tick(mob)\n  mob:atack()\n  mob:heal("x")\n  local a = mob:voar()\n  print(a + 1)\nend'
        _, erros = compile_script("x.lua", fonte, "m", "x")
        self.assertEqual([e.line for e in erros], [2, 3, 4])  # a linha 5 é cascata e não aparece

    def test_addon_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "a.star"
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr("manifest.toml", 'format_version = 1\nid = "a"\nname = "A"\nversion = "1.0.0"\n'
                                            'description = "a"\nauthor = "a"\nuses_geckolib = false\n')
                z.writestr("behavior/mobs/m.toml", 'id = "m"\nbase = "minecraft:zombie"\n')
                z.writestr("behavior/scripts/mobs/m.lua", "function on_tick(mob)\n  mob:voar()\nend\n")
            with self.assertRaises(CompileError) as ctx:
                compile_addon(zpath, Path(tmp) / "a.smod")
            self.assertIn("behavior/scripts/mobs/m.lua:2:6", str(ctx.exception.diagnostics[0].path))


MANIFESTO = ('format_version = 1\nid = "a"\nname = "A"\nversion = "1.0.0"\n'
             'description = "a"\nauthor = "a"\nuses_geckolib = false\n')


def compilar(arquivos: dict[str, bytes | str], tmp: str, avisos: list | None = None) -> dict[str, bytes]:
    """Monta um .star com `arquivos` (mais o manifesto) e devolve o conteúdo do .smod."""
    zpath = Path(tmp) / "a.star"
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr("manifest.toml", MANIFESTO)
        for nome, dado in arquivos.items():
            z.writestr(nome, dado)
    saida = compile_addon(zpath, Path(tmp) / "a.smod", avisos)
    with zipfile.ZipFile(saida) as z:
        return {n: z.read(n) for n in z.namelist()}


class Formato(unittest.TestCase):
    def test_gerador_sem_metodo_repetido(self):
        """Cada parte do gerador (core/script/gerador/) tem métodos próprios; um nome repetido esconderia o outro."""
        from core.script.gerador import Compiler
        dono = {}
        for parte in Compiler.__mro__:
            if parte is object:
                continue
            for nome in vars(parte):
                if nome.startswith("__"):
                    continue
                self.assertNotIn(nome, dono, f"'{nome}' está em {dono.get(nome)} e em {parte.__name__}")
                dono[nome] = parte.__name__

    def test_so_aceita_star(self):
        with tempfile.TemporaryDirectory() as tmp:
            zpath = Path(tmp) / "a.zip"
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr("manifest.toml", MANIFESTO)
            with self.assertRaises(CompileError) as ctx:
                compile_addon(zpath, Path(tmp) / "a.smod")
            self.assertIn(".star", ctx.exception.diagnostics[0].message)


class OvoDeSpawn(unittest.TestCase):
    def test_cores(self):
        import json
        from core.spawn_egg import egg_png
        mob = 'id = "m"\nbase = "minecraft:zombie"\n[spawn_egg]\nbase_color = "#3B5B2A"\nspot_color = "#8FBF5A"\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/mobs/m.toml": mob}, tmp)
        self.assertEqual(pacote["assets/a/textures/item/m_spawn_egg.png"], egg_png("#3B5B2A", "#8FBF5A"))
        modelo = json.loads(pacote["assets/a/models/item/m_spawn_egg.json"])
        self.assertEqual(modelo["textures"], {"layer0": "a:item/m_spawn_egg"})

    def test_textura(self):
        import json
        from core.spawn_egg import egg_png
        mob = 'id = "m"\nbase = "minecraft:zombie"\n[spawn_egg]\ntexture = "assets/textures/item/ovo.png"\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/mobs/m.toml": mob, "assets/textures/item/ovo.png": egg_png("#000000", "#333333")}, tmp)
        modelo = json.loads(pacote["assets/a/models/item/m_spawn_egg.json"])
        self.assertEqual(modelo["textures"], {"layer0": "a:item/ovo"})
        self.assertNotIn("tints", json.loads(pacote["assets/a/items/m_spawn_egg.json"])["model"])

    def test_cor_invalida(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n[spawn_egg]\nbase_color = "verde"\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/mobs/m.toml": mob}, tmp)
        self.assertTrue(any("#RRGGBB" in d.message for d in ctx.exception.diagnostics))


class MobsVanilla(unittest.TestCase):
    ZUMBI = ('target = "minecraft:zombie"\n[attributes]\n"minecraft:max_health" = 40\n'
             '[drops]\nmode = "add"\n[[drops.items]]\nitem = "minecraft:bone"\nchance = 0.5\n')

    def test_add_gera_codigo(self):
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/vanilla/zombie.toml": self.ZUMBI}, tmp)
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn living_drops", lib)
        self.assertIn('set_attribute_base(host, "minecraft:max_health", 40.0)', lib)
        self.assertIn("RandomState::new()", lib)          # senão os drops saem iguais cada vez que o jogo abre
        self.assertNotIn("data/minecraft/loot_table/entities/zombie.json", pacote)

    def test_replace_troca_loot_e_avisa(self):
        toml = self.ZUMBI.replace('mode = "add"', 'mode = "replace"')
        avisos: list = []
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/vanilla/zombie.toml": toml}, tmp, avisos)
        self.assertIn("data/minecraft/loot_table/entities/zombie.json", pacote)
        self.assertTrue(any("replace" in a.message for a in avisos))

    def test_script_vanilla(self):
        lua = "function on_tick(mob)\n  mob:jump()\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/vanilla/zombie.toml": self.ZUMBI,
                               "behavior/scripts/vanilla/zombie.lua": lua}, tmp)
        self.assertIn('pub const KIND: &str = "minecraft:zombie";', pacote["src/script_vanilla_zombie.rs"].decode())

    def test_script_sem_toml(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/scripts/vanilla/creeper.lua": "function on_tick(mob)\nend\n"}, tmp)
        self.assertTrue(any("creeper.toml" in d.message for d in ctx.exception.diagnostics))

    def test_mesmo_alvo_duas_vezes(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/vanilla/a.toml": self.ZUMBI, "behavior/vanilla/b.toml": self.ZUMBI}, tmp)
        self.assertTrue(any("já é modificado" in d.message for d in ctx.exception.diagnostics))

    def test_textura(self):
        from core.spawn_egg import egg_png
        toml = 'target = "minecraft:zombie"\n[visual]\ntexture = "assets/textures/entity/z.png"\nreplaces = "entity/zombie/zombie"\n'
        png = egg_png("#000000", "#ffffff")
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/vanilla/zombie.toml": toml, "assets/textures/entity/z.png": png}, tmp)
        self.assertEqual(pacote["assets/minecraft/textures/entity/zombie/zombie.png"], png)


class ItensFuncoesTelas(unittest.TestCase):
    ITEM = 'id = "varinha"\nname = "Varinha"\ntemplate = "minecraft:stick"\n'

    def test_script_de_item(self):
        lua = "function on_use(jogador)\n  jogador:give(\"minecraft:apple\")\n  return true\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/items/varinha.toml": self.ITEM,
                               "behavior/scripts/items/varinha.lua": lua}, tmp)
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn right_click_item", lib)
        self.assertIn('pub const KIND: &str = "a:varinha";', pacote["src/item_varinha.rs"].decode())

    def test_item_inexistente(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/scripts/items/nada.lua": "function on_use(j)\nend\n"}, tmp)
        self.assertTrue(any("'nada' não existe" in d.message for d in ctx.exception.diagnostics))

    def test_funcao_com_comando(self):
        toml = ('script = "scripts/func/f.lua"\n[[trigger]]\ntype = "command"\ncommand = "f"\n'
                'args = [{ name = "n", type = "integer" }]\n')
        lua = "function run(jogador, n)\n  jogador:tell(tostring(n))\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/func/f.toml": toml, "behavior/scripts/func/f.lua": lua}, tmp)
        lib = pacote["src/lib.rs"].decode()
        self.assertIn('Command::op("f <n:integer>", 0)', lib)
        self.assertIn('arg_num(c, "n")', lib)

    def test_funcao_sem_run(self):
        toml = 'script = "scripts/func/f.lua"\n[[trigger]]\ntype = "call"\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/func/f.toml": toml, "behavior/scripts/func/f.lua": "function x()\nend\n"}, tmp)
        self.assertTrue(any("function run" in d.message for d in ctx.exception.diagnostics))

    def test_call_desconhecida(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        lua = 'function on_tick(mob)\n  call("nada", mob)\nend\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/mobs/m.toml": mob, "behavior/scripts/mobs/m.lua": lua}, tmp)
        self.assertTrue(any("função 'nada' não existe" in d.message for d in ctx.exception.diagnostics))

    def test_tela(self):
        from core.spawn_egg import egg_png
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        lua = 'function on_tick(mob)\n  local p = mob:nearest("player", 8)\n  p:show_overlay("susto", 20)\nend\n'
        tela = 'image = "assets/textures/gui/susto.png"\nlayout = "fill"\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/mobs/m.toml": mob, "behavior/scripts/mobs/m.lua": lua,
                               "behavior/overlays/susto.toml": tela,
                               "assets/textures/gui/susto.png": egg_png("#000000", "#ffffff")}, tmp)
        self.assertIn('sprites: &["a:gui/susto"]', pacote["src/sm_tela.rs"].decode())
        self.assertIn("fn render_gui_post", pacote["src/lib.rs"].decode())

    def test_tela_inexistente(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        lua = 'function on_tick(mob)\n  mob:show_overlay("nada")\nend\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/mobs/m.toml": mob, "behavior/scripts/mobs/m.lua": lua}, tmp)
        self.assertTrue(any("overlay 'nada' não existe" in d.message for d in ctx.exception.diagnostics))


class PocoesEfeitosParticulas(unittest.TestCase):
    def _icone(self):
        from core.spawn_egg import _png
        return _png([[(255, 0, 0, 255)] * 18 for _ in range(18)])

    def test_particula(self):
        from core.spawn_egg import _png
        toml = ('textures = ["assets/textures/particle/p.png"]\nanimation = "loop"\n'
                'frame_ticks = 2\nlifetime = 20\nsize = [0.1, 0.0]\n')
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/particles/p.toml": toml,
                               "assets/textures/particle/p.png": _png([[(0, 0, 0, 255)]])}, tmp)
        j = json.loads(pacote["assets/a/particles/p.json"])
        self.assertEqual(j["textures"], ["a:p"])
        self.assertEqual(j["sunrise:behaviour"]["frame_ticks"], 2)
        self.assertIn("assets/a/textures/particle/p.png", pacote)

    def test_particula_sempre_visivel(self):
        from core.spawn_egg import _png
        toml = ('textures = ["assets/textures/particle/p.png"]\nanimation = "loop"\nframe_ticks = 3\n'
                'lifetime = 20\nsize = [0.1, 0.0]\nalways_visible = true\n')
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/particles/p.toml": toml,
                               "assets/textures/particle/p.png": _png([[(0, 0, 0, 255)]])}, tmp)
        self.assertNotIn("sunrise:behaviour", json.loads(pacote["assets/a/particles/p.json"]))
        rust = pacote["src/sm_particula.rs"].decode()
        self.assertIn('id: "a:p", quadros: Quadros::Repete(3), vida: Some(20_i32)', rust)
        self.assertIn("sm_particula::providers(event)", pacote["src/lib.rs"].decode())
        self.assertNotIn("sm_rt::", pacote["src/lib.rs"].decode())        # sem scripts não há sm_rt

    def test_particula_invalida(self):
        toml = 'textures = ["assets/textures/particle/x.png"]\nframe_ticks = 3\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/particles/p.toml": toml}, tmp)
        msgs = [d.message for d in ctx.exception.diagnostics]
        self.assertTrue(any("inexistente" in m for m in msgs))
        self.assertTrue(any("frame_ticks só vale" in m for m in msgs))

    def test_efeito_com_icone_e_modificadores(self):
        toml = ('name = "Paralisia"\ncategory = "harmful"\ncolor = "#660000"\n'
                'icon = "assets/textures/mob_effect/p.png"\n'
                '[[modifiers]]\nattribute = "minecraft:movement_speed"\namount = -1.0\n')
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/effects/paralisia.toml": toml,
                               "assets/textures/mob_effect/p.png": self._icone()}, tmp)
        j = json.loads(pacote["data/a/sunrise/mob_effect/paralisia.json"])
        self.assertEqual(j["color"], 0x660000)
        self.assertEqual(j["attribute_modifiers"][0]["operation"], "add_multiplied_total")
        self.assertIn("assets/a/textures/mob_effect/paralisia.png", pacote)
        self.assertEqual(json.loads(pacote["assets/a/lang/en_us.json"])["effect.a.paralisia"], "Paralisia")
        self.assertNotIn("src/lib.rs", pacote)  # só dados, sem código

    def test_pocao_com_script_de_efeito(self):
        efeito = 'color = "#00FF00"\nparticle_color = "#FF0000"\nicon = "assets/textures/mob_effect/v.png"\n'
        pocao = '[potion]\ncolor = "#00FF00"\neffects = [{ effect = "a:veneno", seconds = 5, level = 2 }]\n'
        lua = 'function on_tick(alvo, nivel)\n  alvo:heal(-1)\nend\nfunction on_removed(alvo)\n  alvo:clear_effects()\nend\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/effects/veneno.toml": efeito, "behavior/items/frasco.toml": pocao,
                               "behavior/scripts/effects/veneno.lua": lua,
                               "assets/textures/mob_effect/v.png": self._icone()}, tmp)
        item = json.loads(pacote["data/a/sunrise/item/frasco.json"])
        self.assertEqual(item["template"], "minecraft:potion")
        efs = item["components"]["minecraft:potion_contents"]["custom_effects"]
        self.assertEqual(efs, [{"id": "a:veneno", "duration": 100, "amplifier": 1}])
        # o Starling só aplica potion_contents no minecraft:potion: os efeitos vão no consumível
        cons = item["components"]["minecraft:consumable"]
        self.assertEqual(cons["on_consume_effects"], [{"type": "minecraft:apply_effects", "effects": efs}])
        self.assertEqual(cons["animation"], "drink")
        self.assertEqual(item["components"]["minecraft:use_remainder"]["id"], "minecraft:glass_bottle")
        self.assertIn("minecraft:potion", pacote["assets/a/items/frasco.json"].decode())
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("fn mob_effect_added", lib)
        self.assertIn("ParticleOptions::dust", lib)
        self.assertIn("effect_veneno::on_removed", lib)

    def test_script_de_efeito_sem_efeito(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/scripts/effects/nada.lua": "function on_added(a, n)\nend\n"}, tmp)
        self.assertTrue(any("'nada' não existe" in d.message for d in ctx.exception.diagnostics))

    def test_effect_color(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        lua = 'function on_spawn(mob)\n  mob:effect_color("minecraft:slowness", "#8B0000")\n  mob:add_effect("minecraft:slowness", 100, 6)\nend\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/mobs/m.toml": mob, "behavior/scripts/mobs/m.lua": lua}, tmp)
        lib = pacote["src/lib.rs"].decode()
        self.assertIn("sm_rt::effect_color_of", lib)


def _bicho(controls: str | None, lua: str | None = None) -> dict:
    """O mob do exemplo mob_animado (modelo, animações, textura) com outro controls/script."""
    base = Path(__file__).resolve().parents[1] / "exemplos/mob_animado/fonte"
    arquivos = {str(f.relative_to(base)): f.read_bytes() for f in base.rglob("*")
                if f.is_file() and "behavior/controls" not in str(f) and "behavior/scripts" not in str(f)
                and f.name != "manifest.toml"}
    if controls is not None:
        arquivos["behavior/controls/bicho.toml"] = controls
    if lua is not None:
        arquivos["behavior/scripts/mobs/bicho.lua"] = lua
    return arquivos


def compilar_gecko(arquivos: dict, tmp: str) -> dict[str, bytes]:
    zpath = Path(tmp) / "a.star"
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr("manifest.toml", MANIFESTO.replace("uses_geckolib = false", "uses_geckolib = true"))
        for nome, dado in arquivos.items():
            z.writestr(nome, dado)
    saida = compile_addon(zpath, Path(tmp) / "a.smod")
    with zipfile.ZipFile(saida) as z:
        return {n: z.read(n) for n in z.namelist()}


class ControlesDeAnimacao(unittest.TestCase):
    def erros(self, controls, lua=None):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar_gecko(_bicho(controls, lua), tmp)
        return [d.message for d in ctx.exception.diagnostics]

    def test_estados_modos_e_opcoes(self):
        controls = ('mob = "bicho"\nspeed = 1.5\neasing = "easeOutBounce"\nrun_threshold = 0.4\n'
                    '[when]\nidle = "idle"\nmoving = "walk"\nrunning = "run"\ncrouching = "walk"\n'
                    'sleeping = { animation = "idle", mode = "hold" }\nhurt = { animation = "attack", mode = "once" }\n'
                    '[render]\nhead_bone = "cabeca"\nkeyframe_sounds = false\nhurt_tint = false\n')
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar_gecko(_bicho(controls), tmp)["src/lib.rs"].decode()
        self.assertIn("s.limb_swing_amount.abs() > 0.4_f32", lib)
        self.assertIn("mod_api::Pose::Crouching", lib)
        self.assertIn('s.hold_anim("animation.bicho.idle")', lib)
        self.assertIn('s.play_once_anim("animation.bicho.attack")', lib)
        self.assertIn(".speed(1.5)", lib)
        self.assertIn('Easing::from_name("easeOutBounce")', lib)
        self.assertIn('.head_bone("cabeca")', lib)
        self.assertIn(".auto_sounds(false)", lib)
        self.assertIn(".hurt_tint(false)", lib)
        # ordem padrão: dormir antes de agachar, correr antes de andar
        self.assertLess(lib.index("Pose::Sleeping"), lib.index("Pose::Crouching"))
        self.assertLess(lib.index("limb_swing_amount.abs()"), lib.index("s.is_moving()"))

    def test_ordem_propria(self):
        controls = ('mob = "bicho"\norder = ["moving", "running"]\n'
                    '[when]\nidle = "idle"\nmoving = "walk"\nrunning = "run"\n')
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar_gecko(_bicho(controls), tmp)["src/lib.rs"].decode()
        self.assertLess(lib.index("s.is_moving()"), lib.index("limb_swing_amount.abs()"))

    def test_gatilhos_e_script(self):
        controls = ('mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n'
                    '[triggers]\nrugido = "roar"\nfurioso = { animation = "angry", mode = "loop" }\n')
        lua = 'function on_tick(mob)\n  mob:play_animation("rugido")\n  mob:stop_animation()\nend\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar_gecko(_bicho(controls, lua), tmp)
        lib = pacote["src/lib.rs"].decode()
        self.assertIn('AnimationController::triggers_only("acoes"', lib)
        self.assertIn('RawAnimation::looping("animation.bicho.angry")', lib)
        self.assertIn('geckolib::sync::register(registrar, "a")', lib)
        self.assertIn("mod sm_anim", lib)
        self.assertIn('let a1 = "rugido"; crate::sm_anim::play(h, s_, a1)', pacote["src/script_bicho.rs"].decode())

    def test_gatilho_so_em_alguns_ossos(self):
        controls = ('mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n[triggers]\nrugido = "roar"\n'
                    'sopro = { animation = "angry", mode = "loop", bones = ["cabeca"] }\n')
        lua = ('function on_tick(mob)\n  mob:play_animation("sopro")\n  mob:stop_animation("sopro")\n'
               '  mob:set_entity_number("faces", mob:render_stat("faces"))\nend\n')
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar_gecko(_bicho(controls, lua), tmp)
        lib, script = pacote["src/lib.rs"].decode(), pacote["src/script_bicho.rs"].decode()
        depois = lib.split('triggers_only("acoes_sopro", 2)')[1]
        self.assertIn('.only_bones(&["cabeca"])', depois)
        self.assertIn('.fade_out(2)', depois)
        self.assertNotIn('"sopro"', lib.split('triggers_only("acoes_sopro", 2)')[0].split('triggers_only("acoes"')[1])
        self.assertIn("crate::sm_anim::stop(h, s_, ", script)
        self.assertIn("crate::sm_anim::stat(", script)
        msgs = self.erros(controls.replace('"cabeca"', '"rabo"'), 'function on_tick(mob)\n  mob:render_stat("fps")\nend\n')
        self.assertTrue(any("precisa ser um destes" in m for m in msgs) or any("osso 'rabo'" in m for m in msgs))

    def test_corpo_e_distancia(self):
        base = 'mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n[render]\n'
        controls = base + ('part_light = true\n[render.look]\nbones = ["cabeca"]\nmax_yaw = 50\n'
                           '[[render.trail]]\nbones = ["cabeca"]\ndelay = 5\n'
                           '[render.lean]\nbone = "cabeca"\nduring = ["run"]\n'
                           '[render.lod]\nglow_distance = 20\nmax_distance = 90\nanimate = [{ distance = 10, every = 3 }]\n'
                           'hide = [{ distance = 12, bones = ["cabeca"] }]\n')
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar_gecko(_bicho(controls), tmp)["src/lib.rs"].decode()
        for trecho in ('.aim(geckolib::Aim::new(&["cabeca"]).limits(50.0, 60.0))',
                       '.trail(geckolib::Trail::new(&["cabeca"]).strength(1.0).delay(5.0).max_angle(60.0))',
                       '.lean(geckolib::Lean::new("cabeca").roll(20.0).pitch(20.0).during(&["animation.bicho.run"]))',
                       '.lod(geckolib::Lod::new().by_scale().animate_every(10.0, 3).smooth().hide_bones(12.0, &["cabeca"])'
                       '.layers_until(20.0).max_distance(90.0))', '.part_light(true)'):
            self.assertIn(trecho, lib)
        for ruim, trecho in (
                ('head_bone = "cabeca"\n[render.look]\nbones = ["cabeca"]\n', "não os dois"),
                ('[render.look]\nbones = "cabeca"\n', "bones deve ser uma lista"),
                ('[render.look]\nbones = ["rabo"]\n', "osso 'rabo' não existe"),
                ('[render.trail]\nbones = ["cabeca"]\n', "[[render.trail]]"),
                ('[[render.trail]]\nbones = ["cabeca"]\ndelay = 0\n', "delay deve ser um número"),
                ('[render.lean]\nbone = "cabeca"\nduring = ["nadar"]\n', "[animations].nadar"),
                ('[render.lean]\nroll = 5\n', "bone é obrigatório"),
                ('[render.lod]\nanimate = [{ distance = 9, every = 1 }]\n', "every deve ser"),
                ('[render.lod]\nhide = [{ bones = ["cabeca"] }]\n', "distance é obrigatória"),
                ('part_light = 1\n', "part_light deve ser")):
            self.assertIn(trecho, " | ".join(self.erros(base + ruim)), ruim)

    def test_gatilho_inexistente(self):
        controls = 'mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n[triggers]\nrugido = "roar"\n'
        msgs = self.erros(controls, 'function on_tick(mob)\n  mob:play_animation("pulo")\nend\n')
        self.assertTrue(any("gatilho de animação 'pulo' não existe" in m and "rugido" in m for m in msgs))

    def test_erros_de_controle(self):
        controls = ('mob = "bicho"\neasing = "rapido"\nspeed = 0\norder = ["moving"]\n'
                    '[when]\nidle = "idle"\nmoving = "walk"\nrunning = { animation = "run", mode = "sempre" }\n'
                    'voando = "idle"\nattack = "attack"\n[triggers]\nx = "nao_existe"\n[render]\nhead_bone = "rabo"\n')
        msgs = " | ".join(self.erros(controls))
        for trecho in ("easing desconhecido", "speed deve ser", "mode deve ser", "estado desconhecido 'voando'",
                       "se chama 'attacking'"):
            self.assertIn(trecho, msgs)

    def test_animacao_e_osso_inexistentes(self):
        controls = ('mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n'
                    '[triggers]\nx = "nao_existe"\n[render]\nhead_bone = "rabo"\n')
        msgs = " | ".join(self.erros(controls))
        self.assertIn("[triggers].x aponta para [animations].nao_existe", msgs)
        self.assertIn("osso 'rabo' não existe", msgs)


class Revisao(unittest.TestCase):
    def test_controls_sem_visual_gecko(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        ctrl = 'mob = "m"\n[when]\nidle = "idle"\nmoving = "walk"\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar_gecko({"behavior/mobs/m.toml": mob, "behavior/controls/m.toml": ctrl}, tmp)
        self.assertTrue(any("não tem visual GeckoLib" in d.message for d in ctx.exception.diagnostics))

    def test_comando_repetido(self):
        f = 'script = "scripts/func/x.lua"\n[[trigger]]\ntype = "command"\ncommand = "oi"\n'
        lua = "function run(jogador)\nend\n"
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/func/a.toml": f, "behavior/func/b.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)
        self.assertTrue(any("/oi já é declarado" in d.message for d in ctx.exception.diagnostics))

    def test_so_efeito_declara_registros(self):
        from core.spawn_egg import _png
        ef = 'color = "#FF0000"\nicon = "assets/textures/mob_effect/i.png"\n'
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/effects/e.toml": ef,
                               "assets/textures/mob_effect/i.png": _png([[(0, 0, 0, 255)] * 18] * 18)}, tmp)
        self.assertIn('capabilities = ["registries"]', pacote["sunrise-mod.toml"].decode())

    def test_gatilho_sem_uso_avisa(self):
        ctrl = 'mob = "bicho"\n[when]\nidle = "idle"\nmoving = "walk"\n[triggers]\nrugido = "roar"\n'
        avisos = []
        with tempfile.TemporaryDirectory() as tmp:
            arquivos = _bicho(ctrl)
            zpath = Path(tmp) / "a.star"
            with zipfile.ZipFile(zpath, "w") as z:
                z.writestr("manifest.toml", MANIFESTO.replace("uses_geckolib = false", "uses_geckolib = true"))
                for nome, dado in arquivos.items():
                    z.writestr(nome, dado)
            compile_addon(zpath, Path(tmp) / "a.smod", avisos)
        self.assertTrue(any("nenhum script chama :play_animation" in d.message for d in avisos))


class RecursosDoBoiled(unittest.TestCase):
    """Recursos genéricos acrescentados para portar o Boiled One."""

    MOB = ('id = "m"\nbase = "minecraft:zombie"\nsize = [0.6, 4.5, 3.8]\npersistent = true\n'
           'convert = false\nimmune = ["minecraft:fall", "a:fervura"]\n')

    def test_regras_do_mob_viram_hooks(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"behavior/mobs/m.toml": self.MOB}, tmp)
        lib = out["src/lib.rs"].decode()
        self.assertIn('Some("a:m") => [0.6_f32, 4.5_f32, 3.8_f32]', lib)
        self.assertIn("Despawn::Deny", lib)
        self.assertIn("fn living_conversion_pre", lib)
        self.assertIn('matches!(event.source.damage_type, "a:fervura" | "minecraft:fall")', lib)

    def test_regras_invalidas(self):
        mob = ('id = "m"\nbase = "minecraft:zombie"\nsize = [0, 2]\npersistent = "sim"\n'
               'immune = ["fall"]\n')
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/mobs/m.toml": mob}, tmp)
        msgs = " | ".join(d.message for d in ctx.exception.diagnostics)
        self.assertIn("size deve", msgs)
        self.assertIn("persistent deve", msgs)
        self.assertIn("immune deve", msgs)

    def test_altura_dos_olhos_padrao(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\nsize = [1, 2]\n'
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar({"behavior/mobs/m.toml": mob}, tmp)["src/lib.rs"].decode()
        self.assertIn("[1.0_f32, 2.0_f32, 1.7_f32]", lib)

    def test_brilho(self):
        arquivos = _bicho(None)
        mob = arquivos["behavior/mobs/bicho.toml"]
        mob = (mob.decode() if isinstance(mob, bytes) else mob).replace(
            "[visual]\n", '[visual]\nglow = "assets/textures/entity/bicho.png"\n')
        arquivos["behavior/mobs/bicho.toml"] = mob
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar_gecko(arquivos, tmp)["src/lib.rs"].decode()
        self.assertIn('.glow_layer("a:entity/bicho")', lib)

    def test_tipo_de_dano(self):
        d = ('death_message = "%1$s ferveu"\ndeath_message_player = "%1$s ferveu por %2$s"\n'
             'exhaustion = 0.8\neffects = "burning"\n')
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"behavior/damage_types/fervura.toml": d}, tmp)
        dado = json.loads(out["data/a/damage_type/fervura.json"])
        self.assertEqual(dado, {"message_id": "a.fervura", "exhaustion": 0.8, "scaling": "never", "effects": "burning"})
        lang = json.loads(out["assets/a/lang/en_us.json"])
        self.assertEqual(lang["death.attack.a.fervura"], "%1$s ferveu")
        self.assertEqual(lang["death.attack.a.fervura.player"], "%1$s ferveu por %2$s")

    def test_tipo_de_dano_invalido(self):
        d = 'death_message = "sem nome"\nscaling = "às vezes"\neffects = "fogo"\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/damage_types/x.toml": d}, tmp)
        msgs = " | ".join(d.message for d in ctx.exception.diagnostics)
        for trecho in ("death_message", "scaling", "effects"):
            self.assertIn(trecho, msgs)

    def test_gatilhos_de_cama(self):
        f = 'script = "scripts/func/x.lua"\n[[trigger]]\ntype = "sleep"\n[[trigger]]\ntype = "wake"\n'
        lua = "function run(jogador)\n  if jogador:is_sleeping() then\n    jogador:tell(jogador:gamemode())\n  end\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)["src/lib.rs"].decode()
        self.assertIn("fn can_player_sleep", lib)
        self.assertIn("fn player_bed_leave", lib)

    def test_gatilhos_novos_e_metodos_novos(self):
        f = 'script = "scripts/func/x.lua"\n' + "".join(
            f'[[trigger]]\ntype = "{t}"\n' for t in ("craft", "level_up", "advancement", "toss", "chat"))
        lua = ("function run(jogador)\n"
               "  if jogador:fall_distance() > 3 or jogador:under_water() or jogador:frozen_ticks() > 0 then\n"
               "    jogador:extinguish()\n    jogador:set_frozen_ticks(0)\n  end\n"
               "  if jogador:has_passengers() then\n    jogador:eject_passengers()\n  end\n"
               "  jogador:set_silent(false)\n  jogador:set_invulnerable(false)\n"
               "  jogador:set_xp_level(jogador:xp_level() + 1)\nend\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)
        lib = out["src/lib.rs"].decode()
        for hook in ("fn item_crafted", "fn player_level_change", "fn player_advancement_done",
                     "fn item_toss(&self, host: &mut dyn ServerHost, event: &mut ItemTossEvent) -> Flow",
                     "fn server_chat(&self, host: &mut dyn ServerHost, event: &mut ServerChatEvent<'_>) -> Flow",
                     "if event.to <= event.from {\n            return;"):
            self.assertIn(hook, lib)
        src = "".join(v.decode() for k, v in out.items() if k.startswith("src/") and k.endswith(".rs"))
        for fn in ("rt::fall_distance(", "rt::under_water(", "rt::frozen_ticks(", "rt::has_passengers(",
                   "rt::extinguish(", "rt::set_frozen_ticks(", "rt::eject_passengers(", "rt::set_silent(",
                   "rt::set_invulnerable(", "rt::set_xp_level("):
            self.assertIn(fn, src)

    def test_vinte_gatilhos_do_jogador(self):
        from core.func import PLAYER_TRIGGERS
        from core.native.librs import PLAYER_HOOKS
        self.assertEqual(set(PLAYER_TRIGGERS), set(PLAYER_HOOKS))
        novos = ("enchant", "brew", "smith", "anvil", "shear", "gamemode", "teleport", "sprint", "fly",
                 "elytra_boost", "riptide", "egg", "bucket_mob", "open_container", "pickup_xp", "set_spawn",
                 "swap_hands", "name_entity", "recipe_unlock", "mend")
        f = 'script = "scripts/func/x.lua"\n' + "".join(f'[[trigger]]\ntype = "{t}"\n' for t in novos)
        lua = "function run(jogador)\n  jogador:tell(\"oi\")\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)["src/lib.rs"].decode()
        for t in novos:
            self.assertIn(f"fn {PLAYER_HOOKS[t][0]}(&self, host", lib)
        self.assertIn("if !event.flying {\n            return Flow::Continue;", lib)
        self.assertIn("if !event.sprinting {\n            return;", lib)

    def test_terceira_leva(self):
        from core.func import PLAYER_TRIGGERS
        from core.native.librs import PLAYER_HOOKS
        self.assertEqual(set(PLAYER_TRIGGERS), set(PLAYER_HOOKS))
        f = 'script = "scripts/func/x.lua"\n' + "".join(
            f'[[trigger]]\ntype = "{t}"\n' for t in ("fish", "sign_book", "xp_gain", "hotbar", "bed_enter"))
        lua = ("function run(jogador)\n"
               "  if jogador:is_invisible() or jogador:is_glowing() or jogador:is_silent() or jogador:is_riding()"
               " or jogador:hit_wall() or jogador:is_blocking() then\n"
               "    jogador:tell(jogador:difficulty() .. jogador:ticks_lived() .. jogador:fire_ticks())\n  end\n"
               "  if jogador:day() > 3 and jogador:selected_slot() == 1 and jogador:absorption() < 4 then\n"
               "    jogador:set_absorption(4)\n    jogador:set_weather(\"thunder\", 60)\n  end\n"
               "  jogador:set_rotation(jogador:yaw() + 90, jogador:pitch())\n"
               "  jogador:set_sprinting(true)\n  jogador:show_name(true)\n  jogador:set_persistent(true)\nend\n")
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)
        lib = out["src/lib.rs"].decode()
        self.assertIn("if !(event.state == 2) {\n            return Flow::Continue;", lib)
        self.assertIn("event: &mut PlayerSwitchHotbarSlotPostEvent)", lib)
        src = "".join(v.decode() for k, v in out.items() if k.startswith("src/") and k.endswith(".rs"))
        for fn in ("rt::is_invisible(", "rt::is_glowing(", "rt::is_silent(", "rt::is_riding(", "rt::ticks_lived(",
                   "rt::fire_ticks(", "rt::yaw(", "rt::pitch(", "rt::hit_wall(", "rt::absorption(",
                   "rt::is_blocking(", "rt::day(", "rt::difficulty(", "rt::selected_slot(", "rt::set_sprinting(",
                   "rt::show_name(", "rt::set_rotation(", "rt::set_persistent(", "rt::set_absorption(",
                   "rt::set_weather("):
            self.assertIn(fn, src)
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua":
                      "function run(jogador)\n  jogador:set_weather(\"snow\")\nend\n"}, tmp)
        self.assertTrue(any("thunder" in d.message for d in ctx.exception.diagnostics))

    def test_gatilhos_da_110(self):
        from core.func import PLAYER_TRIGGERS
        from core.native.librs import PLAYER_HOOKS
        self.assertEqual(set(PLAYER_TRIGGERS), set(PLAYER_HOOKS))
        novos = ("stop_digging", "creative_item", "grindstone", "advancement_step", "swing", "beacon",
                 "item_cooldown", "lectern_page", "loom", "map", "open_sign", "pick_block", "recipe_book",
                 "spectate", "stonecutter", "lectern_take", "end_gateway", "age_lock", "level_down", "siege")
        self.assertEqual(len(novos), 20)
        f = 'script = "scripts/func/x.lua"\n' + "".join(f'[[trigger]]\ntype = "{t}"\n' for t in novos)
        lua = "function run(jogador)\n  jogador:tell(\"oi\")\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)["src/lib.rs"].decode()
        for t in novos:
            self.assertEqual(lib.count(f"fn {PLAYER_HOOKS[t][0]}(&self, host"), 1, t)
        # condições: só o critério ganho e só quando perde níveis
        self.assertIn("if !matches!(event.progress_type, mod_api::ProgressType::Grant) {\n            return;", lib)
        self.assertIn("if event.levels >= 0 {\n            return Flow::Continue;", lib)
        # quem devolve Flow só observa
        self.assertIn("fn village_siege(&self, host: &mut dyn ServerHost, event: &mut VillageSiegeEvent<'_>) -> Flow", lib)

    def test_sons_sem_sounds_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"assets/sounds/tbo/grito.ogg": ogg()}, tmp)
        eventos = json.loads(out["assets/a/sounds.json"])
        self.assertEqual(eventos, {"tbo.grito": {"sounds": [{"name": "a:tbo/grito"}]}})

    def test_sounds_json_com_arquivo_faltando(self):
        sj = '{"x": {"sounds": [{"name": "a:nao_tem"}]}}'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"assets/sounds.json": sj, "assets/sounds/outro.ogg": ogg()}, tmp)
        self.assertTrue(any("a:nao_tem" in d.message for d in ctx.exception.diagnostics))

    def test_mesma_raiz_em_funcoes_diferentes(self):
        f = 'script = "scripts/func/x.lua"\n[[trigger]]\ntype = "command"\ncommand = "boiled {}"\n'
        lua = "function run(jogador)\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            compilar({"behavior/func/a.toml": f.format("spawn"), "behavior/func/b.toml": f.format("reset"),
                      "behavior/scripts/func/x.lua": lua}, tmp)


class OpcoesDoMod(unittest.TestCase):
    """behavior/conf/config.toml e config() nos scripts."""

    CONF = (
        '[geral]\ntitle = "Geral"\n'
        '[geral.ligado]\ntype = "toggle"\ndefault = true\ntooltip = "Liga tudo"\n'
        '[geral.modo]\ntype = "choice"\noptions = ["facil", "dificil"]\ndefault = "dificil"\n'
        '[geral.forca]\ntype = "range"\nmin = 1\nmax = 10\ndefault = 3\n'
        '[geral.cor]\ntype = "color"\ndefault = "#FF0000"\nshow_when = "geral.modo == dificil"\n'
    )
    MOB = 'id = "m"\nbase = "minecraft:zombie"\n'

    def compilar_mob(self, lua, conf=None, tmp=None, avisos=None):
        arquivos = {"behavior/mobs/m.toml": self.MOB, "behavior/scripts/mobs/m.lua": lua}
        if conf is not False:
            arquivos["behavior/conf/config.toml"] = conf or self.CONF
        return compilar(arquivos, tmp, avisos)

    def erros(self, lua=None, conf=None):
        lua = lua or 'function on_tick(mob)\n  print(tostring(config("geral.forca")))\nend\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            self.compilar_mob(lua, conf, tmp)
        return " | ".join(d.message for d in ctx.exception.diagnostics)

    def test_opcoes_viram_menu_e_cache(self):
        lua = ('function on_tick(mob)\n'
               '  if config("geral.ligado") and config("geral.modo") == "dificil" then\n'
               '    mob:flash(config("geral.cor"), config("geral.forca"))\n  end\nend\n'
               'function on_hurt(mob, dano, fonte)\n  return dano * config("geral.forca")\nend\n')
        with tempfile.TemporaryDirectory() as tmp:
            out = self.compilar_mob(lua, tmp=tmp)
        conf = out["src/sm_conf.rs"].decode()
        lib = out["src/lib.rs"].decode()
        script = out["src/script_m.rs"].decode()
        self.assertIn('SettingSpec::choice("geral.modo", "a.config.geral.modo", '
                      '["a.config.geral.modo.option.facil", "a.config.geral.modo.option.dificil"], 1)', conf)
        self.assertIn('SettingSpec::range("geral.forca", "a.config.geral.forca", 1.0, 10.0, 1.0, 3.0)', conf)
        self.assertIn('r.show_setting_when_choice("geral.cor", "geral.modo", 1)', conf)
        self.assertIn("sm_conf::register(registrar);", lib)
        self.assertIn("fn setting_changed", lib)
        self.assertIn("fn server_started", lib)
        self.assertIn("crate::sm_conf::cor(3)", script)
        self.assertIn("crate::sm_conf::numero(2)", script)  # também no on_hurt, que roda sem o mundo
        lang = json.loads(out["assets/a/lang/en_us.json"])
        self.assertEqual(lang["a.config.geral"], "Geral")
        self.assertEqual(lang["a.config.geral.ligado.tooltip"], "Liga tudo")
        self.assertEqual(lang["a.config.geral.forca"], "Forca")
        self.assertEqual(lang["a.config.geral.modo.option.dificil"], "Dificil")

    def test_traducao_do_starmod_vale(self):
        lang = json.dumps({"a.config.geral.forca": "Força do golpe"})
        lua = 'function on_tick(mob)\n  print(tostring(config("geral.forca")))\nend\n'
        with tempfile.TemporaryDirectory() as tmp:
            out = compilar({"behavior/mobs/m.toml": self.MOB, "behavior/scripts/mobs/m.lua": lua,
                            "behavior/conf/config.toml": self.CONF, "assets/lang/en_us.json": lang}, tmp)
        self.assertEqual(json.loads(out["assets/a/lang/en_us.json"])["a.config.geral.forca"], "Força do golpe")

    def test_erros_no_script(self):
        casos = [
            ('function on_tick(mob)\n  local x = config("geral.nada")\nend\n', "'geral.nada' não existe"),
            ('function on_tick(mob)\n  local n = "geral.forca"\n  local x = config(n)\nend\n', "entre aspas"),
            ('function on_tick(mob)\n  if config("geral.modo") == "dificl" then\n  end\nend\n',
             "não é opção de geral.modo"),
            ('function on_tick(mob)\n  mob:flash(config("geral.forca"))\nend\n', "precisa de uma cor"),
            ('function on_tick(mob)\n  if config("geral.forca") == true then\n  end\nend\n', "sempre falsa"),
            ("local function config(x)\n  return x\nend\nfunction on_tick(mob)\nend\n", "função do StarlingNative"),
        ]
        for lua, trecho in casos:
            with self.subTest(trecho):
                self.assertIn(trecho, self.erros(lua))

    def test_sem_config_toml(self):
        lua = 'function on_tick(mob)\n  local x = config("geral.forca")\nend\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            self.compilar_mob(lua, False, tmp)
        self.assertTrue(any("não tem behavior/conf/config.toml" in d.message for d in ctx.exception.diagnostics))

    def test_erros_no_toml(self):
        casos = [
            ('[g.x]\ntype = "range"\nmin = 5\nmax = 1\ndefault = 2\n', "min < max"),
            ('[g.x]\ntype = "range"\nmin = 0\nmax = 10\ndefault = 20\n', "entre min e max"),
            ('[g.x]\ntype = "range"\nmin = 0\nmax = 10\nstep = 0\ndefault = 2\n', "step deve ser"),
            ('[g.x]\ntype = "choice"\noptions = ["a", "b"]\ndefault = "c"\n', "uma das options"),
            ('[g.x]\ntype = "choice"\noptions = ["Fácil", "b"]\ndefault = "b"\n', "option_labels"),
            ('[g.x]\ntype = "color"\ndefault = "vermelho"\n', "#RRGGBB"),
            ('[g.x]\ntype = "toggle"\n', "default obrigatório"),
            ('[g.x]\ntype = "botao"\ndefault = 1\n', "type obrigatório"),
            ('[g.x]\ntype = "toggle"\ndefault = true\nshow_when = "g.y == a"\n', "declarado antes"),
            ('[g.y]\ntype = "toggle"\ndefault = true\n[g.x]\ntype = "toggle"\ndefault = true\n'
             'show_when = "g.y == a"\n', "só um choice"),
            ('[g]\ntitle = "G"\n', "não tem opções"),
            ('[g]\nligado = true\n', "o único texto solto"),
            ('[g.x]\ntype = "toggle"\ndefault = true\nmin = 1\n', "min"),
        ]
        for conf, trecho in casos:
            with self.subTest(trecho):
                self.assertIn(trecho, self.erros(conf=conf))

    def test_arquivo_com_outro_nome(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/conf/opcoes.toml": self.CONF}, tmp)
        self.assertTrue(any("behavior/conf/config.toml" in d.message for d in ctx.exception.diagnostics))

    def test_opcoes_sem_uso_avisa(self):
        avisos = []
        with tempfile.TemporaryDirectory() as tmp:
            self.compilar_mob("function on_tick(mob)\nend\n", tmp=tmp, avisos=avisos)
        self.assertTrue(any("nenhum script lê config()" in d.message for d in avisos))


class EventosDoJogadorEMetodos(unittest.TestCase):
    def test_eventos_do_jogador(self):
        f = ('script = "scripts/func/x.lua"\n'
             + "".join(f'[[trigger]]\ntype = "{t}"\n' for t in ("join", "leave", "respawn", "dimension")))
        lua = "function run(jogador)\n  jogador:broadcast(jogador:name())\nend\n"
        with tempfile.TemporaryDirectory() as tmp:
            lib = compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua}, tmp)["src/lib.rs"].decode()
        for hook in ("player_logged_in", "player_logged_out", "player_respawned", "player_changed_dimension"):
            self.assertIn(f"fn {hook}(", lib)

    def test_gatilho_desconhecido_lista_os_validos(self):
        f = 'script = "scripts/func/x.lua"\n[[trigger]]\ntype = "entrar"\n'
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": "function run(j)\nend\n"}, tmp)
        self.assertTrue(any("join" in d.message and "respawn" in d.message for d in ctx.exception.diagnostics))

    def test_metodos_novos(self):
        mob = 'id = "m"\nbase = "minecraft:zombie"\n'
        lua = ("function on_tick(mob)\n"
               "  local p = mob:nearest(\"player\", 8)\n"
               "  if p ~= nil and p:food() < 5 and p:xp_level() >= 0 and p:air() > 0 then\n"
               "    p:set_food(20)\n    p:give_xp(3)\n    p:set_air(300)\n  end\n"
               "  if mob:block_light(mob) + mob:sky_light(mob) > 20 and not mob:is_baby() then\n"
               "    mob:set_baby(true)\n  end\n"
               "  if mob:vehicle() == nil and p ~= nil and not p:is_sprinting() and not p:is_swimming() then\n"
               "    mob:ride(p)\n  else\n    mob:dismount()\n  end\nend\n")
        with tempfile.TemporaryDirectory() as tmp:
            src = compilar({"behavior/mobs/m.toml": mob, "behavior/scripts/mobs/m.lua": lua}, tmp)["src/script_m.rs"].decode()
        for fn in ("food", "set_food", "give_xp", "set_air", "block_light", "sky_light", "is_baby", "set_baby",
                   "vehicle", "ride", "dismount", "is_sprinting", "is_swimming", "xp_level", "air"):
            self.assertIn(f"rt::{fn}(", src)


class Fotos(unittest.TestCase):
    ITEM = 'name = "Cam"\ntemplate = "minecraft:paper"\n'

    def compilar_camera(self, lua, extra=None):
        arquivos = {"behavior/items/cam.toml": self.ITEM, "behavior/scripts/items/cam.lua": lua, **(extra or {})}
        with tempfile.TemporaryDirectory() as tmp:
            return compilar(arquivos, tmp)

    def test_take_photo_liga_o_modulo(self):
        lua = ("function on_use(jogador)\n"
               "  if jogador:offhand_item() == \"minecraft:paper\" and not jogador:item_cooldown(\"t:cam\") then\n"
               "    jogador:take_photo(\"t:cam\", true, \"Foto\")\n    jogador:damage_offhand(1)\n"
               "    jogador:set_item_cooldown(\"t:cam\", 20)\n  end\n  return true\nend\n")
        pkg = self.compilar_camera(lua)
        lib = pkg["src/lib.rs"].decode()
        self.assertIn("src/sm_foto.rs", pkg)
        self.assertIn("mod sm_foto;", lib)
        self.assertIn("sm_foto::tick(host);", lib)
        self.assertIn("sm_foto::reset();", lib)
        for hook in ("player_logged_out", "player_respawned", "player_changed_dimension"):
            self.assertIn(f"fn {hook}(", lib)
        self.assertNotIn("fn player_logged_in(", lib)

    def test_foto_escondida_liga_o_modulo(self):
        lua = ("function on_use(jogador)\n"
               "  if jogador:has_hidden_photo() then\n    jogador:give_hidden_photo(\"Foto\")\n"
               "  elseif jogador:is_crouching() then\n    jogador:drop_hidden_photo(jogador:pos(), \"Foto\")\n"
               "  else\n    jogador:take_photo_from(vec(1, 66, 1), jogador:eye_pos())\n  end\n  return true\nend\n")
        pkg = self.compilar_camera(lua)
        self.assertIn("src/sm_foto.rs", pkg)
        self.assertIn("src/sm_foto/flagra.rs", pkg)
        self.assertIn("sm_foto::tick(host);", pkg["src/lib.rs"].decode())
        script = "".join(v.decode() for k, v in pkg.items() if k.endswith(".rs"))
        for chamada in ("take_photo_from", "has_hidden_photo", "drop_hidden_photo", "give_hidden_photo"):
            self.assertIn(f"crate::sm_foto::{chamada}(", script)

    def test_sem_foto_sem_modulo(self):
        pkg = self.compilar_camera("function on_use(jogador)\n  jogador:tell(\"oi\")\n  return true\nend\n")
        self.assertNotIn("src/sm_foto.rs", pkg)
        self.assertNotIn("sm_foto", pkg["src/lib.rs"].decode())

    def test_hook_de_jogador_compartilhado(self):
        # Uma função com gatilho leave e as fotos usam o mesmo hook: ele aparece uma vez só.
        f = 'script = "scripts/func/x.lua"\n[[trigger]]\ntype = "leave"\n'
        lua_f = "function run(jogador)\n  jogador:broadcast(jogador:name())\nend\n"
        pkg = self.compilar_camera("function on_use(jogador)\n  jogador:take_photo()\n  return true\nend\n",
                                   {"behavior/func/x.toml": f, "behavior/scripts/func/x.lua": lua_f})
        lib = pkg["src/lib.rs"].decode()
        self.assertEqual(lib.count("fn player_logged_out("), 1)
        bloco = lib.split("fn player_logged_out(")[1].split("\n    }")[0]
        self.assertIn("sm_foto::esquecer(event.player);", bloco)
        self.assertIn("::run(host", bloco)

class Blocos(unittest.TestCase):
    BLOCO = 'name = "B"\ntemplate = "minecraft:stone"\n'

    def loot(self, extra="", arquivos=None):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = compilar({"behavior/blocks/b.toml": self.BLOCO + extra, **(arquivos or {})}, tmp)
        nome = next((n for n in pkg if n.endswith("loot_table/blocks/b.json")), None)
        return json.loads(pkg[nome]) if nome else None, pkg

    def test_solta_a_si_mesmo_por_padrao(self):
        loot, _ = self.loot()
        entrada = loot["pools"][0]["entries"][0]
        self.assertTrue(entrada["name"].endswith(":b"))
        self.assertEqual(loot["pools"][0]["condition"], {"type": "minecraft:survives_explosion"})

    def test_sem_drops(self):
        loot, _ = self.loot('drops = "none"\n')
        self.assertIsNone(loot)
        loot, _ = self.loot("item = false\n")
        self.assertIsNone(loot)

    def test_sorteio(self):
        extra = ('drop_rolls = 2\n[[drops]]\nitem = "minecraft:coal"\nweight = 9\ncount = [1, 3]\n'
                 '[[drops]]\nitem = "minecraft:diamond"\n')
        loot, _ = self.loot(extra)
        pool = loot["pools"][0]
        self.assertEqual(pool["rolls"], 2)
        self.assertEqual([e["weight"] for e in pool["entries"]], [9, 1])
        self.assertEqual(pool["entries"][0]["modifier"][0]["count"], {"type": "minecraft:uniform", "min": 1, "max": 3})
        self.assertNotIn("modifier", pool["entries"][1])

    def test_drops_invalidos(self):
        for extra, trecho in [('drops = "tudo"\n', "drops deve ser"),
                              ('[[drops]]\nitem = "minecraft:coal"\nweight = 0\n', "weight"),
                              ('[[drops]]\nitem = "minecraft:coal"\ncount = [3, 1]\n', "count"),
                              ('[[drops]]\nitem = "minecraft:coal"\nchance = 0.5\n', "chance"),
                              ('[[drops]]\nitem = "a:nao_existe"\n', "inexistente")]:
            with self.subTest(extra), tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
                compilar({"behavior/blocks/b.toml": self.BLOCO + extra}, tmp)
            self.assertTrue(any(trecho in d.message for d in ctx.exception.diagnostics),
                            [d.message for d in ctx.exception.diagnostics])

    def test_script_de_bloco(self):
        lua = ("function on_use(jogador, ponto)\n  jogador:drop_at(ponto, \"minecraft:coal\")\n  return true\nend\n"
               "function on_break(jogador, ponto)\n  return jogador:count_item(\"minecraft:coal\") > 0\nend\n"
               "function on_place(jogador, ponto)\n  return jogador:take_item(\"minecraft:coal\", 2)\nend\n")
        _, pkg = self.loot(arquivos={"behavior/scripts/blocks/b.lua": lua})
        lib = pkg["src/lib.rs"].decode()
        for hook in ("fn right_click_block(", "fn break_block(", "fn entity_place("):
            self.assertIn(hook, lib)
        self.assertIn("block_b::on_use(host, e, centro)", lib)
        self.assertIn("src/block_b.rs", pkg)

    def test_script_de_bloco_inexistente(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/scripts/blocks/x.lua": "function on_use(j, p)\n  return true\nend\n"}, tmp)
        self.assertTrue(any("behavior/blocks/" in d.message for d in ctx.exception.diagnostics))



class Modelo3D(unittest.TestCase):
    from core.spawn_egg import egg_png
    PNG = egg_png("#000000", "#333333")
    MODELO = json.dumps({"textures": {"t": "a:item/cam/corpo"}, "elements": [{"from": [0, 0, 0], "to": [4, 4, 4], "faces": {}}],
                         "render_type": "minecraft:cutout"})

    def test_modelo_e_icone(self):
        with tempfile.TemporaryDirectory() as tmp:
            pkg = compilar({"behavior/items/c.toml": 'name = "C"\ntemplate = "minecraft:paper"\n'
                            'model = "assets/models/item/c.json"\ntexture = "assets/textures/item/c_gui.png"\n',
                            "assets/models/item/c.json": self.MODELO,
                            "assets/textures/item/cam/corpo.png": self.PNG, "assets/textures/item/c_gui.png": self.PNG}, tmp)
        definicao = json.loads(pkg["assets/a/items/c.json"])["model"]
        self.assertEqual(definicao["property"], "minecraft:display_context")
        self.assertEqual(definicao["fallback"]["model"], "a:item/c")
        self.assertIn("assets/a/textures/item/cam/corpo.png", pkg)
        self.assertNotIn("render_type", json.loads(pkg["assets/a/models/item/c.json"]))

    def test_textura_do_modelo_faltando(self):
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
            compilar({"behavior/items/c.toml": 'name = "C"\ntemplate = "minecraft:paper"\nmodel = "assets/models/item/c.json"\n',
                      "assets/models/item/c.json": self.MODELO}, tmp)
        self.assertTrue(any("cam/corpo.png" in d.message for d in ctx.exception.diagnostics))


class DadosNoItem(unittest.TestCase):
    ITEM = 'name = "I"\ntemplate = "minecraft:paper"\n'

    def compilar_item(self, lua):
        with tempfile.TemporaryDirectory() as tmp:
            return compilar({"behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": lua}, tmp)

    def test_metodos(self):
        lua = ("function on_use(jogador)\n"
               "  local n = jogador:item_number(\"main\", \"usos\") + 1\n"
               "  jogador:set_item_number(\"main\", \"usos\", n)\n"
               "  jogador:set_item_data(\"off\", \"dono\", jogador:name())\n"
               "  if jogador:item_data(\"off\", \"dono\") ~= \"\" then\n"
               "    jogador:convert_item(\"main\", \"minecraft:stick\")\n  end\n"
               "  if jogador:photo_count(\"off\") < 16 then\n    jogador:take_photo_into(\"off\")\n  end\n"
               "  jogador:print_photo(\"off\", 1, \"t:i\", \"Foto\")\n  return true\nend\n")
        pkg = self.compilar_item(lua)
        src = pkg["src/item_i.rs"].decode()
        for fn in ("rt::item_number(", "rt::set_item_number(", "rt::set_item_data(", "rt::item_data(", "rt::convert_item(",
                   "crate::sm_foto::photo_count(", "crate::sm_foto::take_photo_into(", "crate::sm_foto::print_photo("):
            self.assertIn(fn, src)
        self.assertIn("src/sm_foto.rs", pkg)

    def test_funcoes_de_texto(self):
        lua = ("function on_use(jogador)\n"
               "  local nome = jogador:name()\n"
               "  local t = nome:upper() .. string.lower(nome) .. nome:sub(2, -2) .. nome:rep(2, \",\") .. nome:reverse()\n"
               "  t = t:gsub(\"ab\", \"x\"):replace(\".\", \",\"):trim()\n"
               "  if t:contains(\"x\") and t:starts_with(\"A\") and not t:ends_with(\"z\") and t:position(\"x\", 2) > 0 then\n"
               "    jogador:action_bar(string.format(\"%-8s|%05.1f|%d|%x|%%\", nome, 2.5, #t, 255))\n"
               "  end\n"
               "  if (\"12\"):is_number() then\n    jogador:set_item_number(\"main\", \"n\", tonumber(\" 0x1F \") + tonumber(5))\n  end\n"
               "  return true\nend\n")
        src = self.compilar_item(lua)["src/item_i.rs"].decode()
        for fn in ("to_uppercase()", "to_lowercase()", "rt::s_sub(", "rt::s_rep(", "rt::s_position(", "rt::s_number(",
                   ".replace(", ".contains(", '"{:<8}|{:05.1}|{:>}|{:>x}|%"'):
            self.assertIn(fn, src)

    def test_texto_erros(self):
        casos = {
            'local n = ("a"):find("a")': "contains",
            'local n = ("a.b"):gsub(".", ",")': ":replace",
            'local n = string.format("%q", "a")': "%q",
            'local n = string.format("%d %d", 1)': "mais valores",
            'local f = "%d"\n  local n = string.format(f, 1)': "formato escrito direto",
            'local n = ("a"):sub("x")': "precisa ser número",
            'local n = ("a"):pad(3)': "tem len",
        }
        for linha, trecho in casos.items():
            lua = f"function on_use(jogador)\n  {linha}\n  return true\nend\n"
            with self.subTest(linha), tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
                compilar({"behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": lua}, tmp)
            self.assertTrue(any(trecho in d.message for d in ctx.exception.diagnostics),
                            [d.message for d in ctx.exception.diagnostics])

    def test_mao_invalida(self):
        for mao in ('"offhand"', "x"):
            lua = f"function on_use(jogador)\n  local x = \"off\"\n  jogador:set_item_number({mao}, \"k\", 1)\n  return true\nend\n"
            with self.subTest(mao), tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
                compilar({"behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": lua}, tmp)
            self.assertTrue(any('"main"' in d.message and '"off"' in d.message for d in ctx.exception.diagnostics))

    def test_apis_de_dados_usam_o_id_do_mod(self):
        lua = ('function on_use(jogador)\n  jogador:set_world_number("k", jogador:add_entity_number("m") + 1)\n'
               '  jogador:set_player_text("c", jogador:player_text("c") .. "x")\n  return true\nend\n')
        with tempfile.TemporaryDirectory() as tmp:
            pacote = compilar({"behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": lua}, tmp)
        rs = pacote["src/item_i.rs"].decode()
        for f in ("rt::set_world_number(h, MOD_ID", "rt::add_entity_number(h, s_, MOD_ID",
                  "rt::player_text(&*h, s_, MOD_ID", "rt::set_player_text(h, s_, MOD_ID"):
            self.assertIn(f, rs)

    def test_modo_e_encaixe_invalidos(self):
        casos = {
            'jogador:set_gamemode("flying")': "'survival'",
            'local x = jogador:equipment("helmet")': "'head'",
            'jogador:set_equipment("boots", "minecraft:diamond_boots")': "'feet'",
        }
        for linha, trecho in casos.items():
            lua = f"function on_use(jogador)\n  {linha}\n  return true\nend\n"
            with self.subTest(linha), tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError) as ctx:
                compilar({"behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": lua}, tmp)
            self.assertTrue(any(trecho in d.message for d in ctx.exception.diagnostics),
                            [d.message for d in ctx.exception.diagnostics])


class Documentacao(unittest.TestCase):
    def test_referencia_em_dia(self):
        sys.path.insert(0, str(RAIZ / "docs"))
        import gerar_referencia
        for nome, texto in gerar_referencia.gerar().items():
            with self.subTest(nome):
                atual = (RAIZ / "docs" / "04-referencia" / nome).read_text(encoding="utf-8")
                self.assertEqual(atual, texto, "rode python3 docs/gerar_referencia.py")

    def test_links_entre_paginas(self):
        import re
        paginas = [RAIZ / "README.md", RAIZ / "README.pt-BR.md", *sorted((RAIZ / "docs").rglob("*.md"))]
        for pagina in paginas:
            texto = pagina.read_text(encoding="utf-8")
            for alvo in re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", texto):
                if alvo.startswith(("http://", "https://")):
                    continue
                with self.subTest(f"{pagina.relative_to(RAIZ)} -> {alvo}"):
                    from urllib.parse import unquote
                    self.assertTrue((pagina.parent / unquote(alvo)).exists())


if __name__ == "__main__":
    unittest.main()


class EventosNovos110(unittest.TestCase):
    """Os 21 eventos da 1.1.0: cada um gera o seu hook, uma vez só."""
    MOB = 'id = "m"\nbase = "minecraft:wolf"\n'
    ITEM = 'name = "I"\ntemplate = "minecraft:bow"\n'
    MOB_LUA = ("function on_mount(mob, v, s)\n  return true\nend\n"
               "function on_ridden(mob, p, s)\n  return true\nend\n"
               "function on_tame(mob, j)\n  return false\nend\n"
               "function on_breed(mob, p, f)\nend\n"
               "function on_projectile(mob, p, t)\n  return t ~= \"minecraft:arrow\"\nend\n"
               "function on_equip(mob, e, i)\nend\n"
               "function on_xp_drop(mob, n)\n  return n * 2\nend\n"
               "function on_teleport(mob, de, para)\nend\n"
               "function on_knockback(mob, f)\n  return f / 2\nend\n"
               "function on_totem(mob)\n  return true\nend\n"
               "function on_drown(mob, d)\n  return 0\nend\n")
    ITEM_LUA = ("function on_use_start(j)\n  return true\nend\n"
                "function on_using(j, n)\nend\n"
                "function on_release(j, n)\n  return true\nend\n"
                "function on_toss(j)\n  return false\nend\n"
                "function on_pickup(j, n)\nend\n"
                "function on_craft(j, n)\nend\n"
                "function on_smelt(j, n)\nend\n"
                "function on_broken(j)\nend\n"
                "function on_select(j, n)\nend\n"
                "function on_critical(j, t, m)\n  return m * 2\nend\n")
    HOOKS = ("entity_mount", "animal_tame", "entity_breed", "projectile_impact", "living_equipment_change",
             "living_experience_drop", "entity_teleport", "living_knockback", "living_use_totem", "living_drown",
             "living_entity_use_item_start", "living_entity_use_item_tick", "living_entity_use_item_stop",
             "item_toss", "item_picked_up_post", "item_crafted", "item_smelted", "player_destroy_item",
             "player_switch_hotbar_slot_post", "critical_hit")

    def compilar_tudo(self, extra=None):
        arquivos = {"behavior/mobs/m.toml": self.MOB, "behavior/scripts/mobs/m.lua": self.MOB_LUA,
                    "behavior/items/i.toml": self.ITEM, "behavior/scripts/items/i.lua": self.ITEM_LUA}
        arquivos.update(extra or {})
        with tempfile.TemporaryDirectory() as tmp:
            return compilar(arquivos, tmp)

    def test_cada_evento_gera_o_hook(self):
        lib = self.compilar_tudo()["src/lib.rs"].decode()
        for hook in self.HOOKS:
            self.assertEqual(lib.count(f"fn {hook}("), 1, hook)

    def test_divide_o_hook_com_os_gatilhos_das_funcoes(self):
        func = ('script = "scripts/func/f.lua"\n'
                + "".join(f'[[trigger]]\ntype = "{t}"\n' for t in ("toss", "craft", "hotbar", "pickup_item")))
        lib = self.compilar_tudo({"behavior/func/f.toml": func,
                                  "behavior/scripts/func/f.lua": "function run(j)\nend\n"})["src/lib.rs"].decode()
        for hook in ("item_toss", "item_crafted", "player_switch_hotbar_slot_post", "item_picked_up_post"):
            self.assertEqual(lib.count(f"fn {hook}("), 1, hook)
        toss = lib[lib.index("fn item_toss("):]
        toss = toss[:toss.index("\n    }\n")]
        self.assertIn("item_i::on_toss(", toss)
        self.assertIn("func_f::run(", toss)

    def test_retorno_errado_e_recusado(self):
        lua = "function on_xp_drop(mob, n)\n  return \"muito\"\nend\n"
        with tempfile.TemporaryDirectory() as tmp, self.assertRaises(CompileError):
            compilar({"behavior/mobs/m.toml": self.MOB, "behavior/scripts/mobs/m.lua": lua}, tmp)
