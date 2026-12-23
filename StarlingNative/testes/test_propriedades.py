"""A seção Propriedades do TOML (docs/propriedades/): os exemplos compilam e nenhuma chave aceita falta."""
from __future__ import annotations

import ast
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_equipamento import png  # noqa: E402
from test_site import MANIFESTO_SEM_GECKOLIB, compilar_pagina  # noqa: E402

from core import conf, damage_types, effects, forms, func, interface, particles, projectiles, screens  # noqa: E402
from core.behaviors import armor, blocks, controls, items, mobs, recipes, trades  # noqa: E402

PAGINAS = RAIZ / "docs/propriedades"
CUBO = '{"parent": "minecraft:block/cube_all", "textures": {"all": "minecraft:block/oak_planks"}}'
COM_GECKOLIB = MANIFESTO_SEM_GECKOLIB.replace("uses_geckolib = false", "uses_geckolib = true")
FILTRO = "void main() { fragColor = %s; }\n"

# página -> módulos do compilador que leem aqueles arquivos
MODULOS = {
    "02-manifesto-e-starconfig": ["compiler/pipeline.py"],
    "03-blocos": ["behaviors/blocks.py"],
    "04-itens": ["behaviors/items.py", "behaviors/armor.py"],
    "05-mobs": ["behaviors/mobs.py", "vanilla/*.py"],
    "06-animacoes": ["behaviors/controls.py"],
    "07-receitas-e-spawn": ["behaviors/recipes.py", "behaviors/spawn_rules.py"],
    "08-efeitos-particulas-e-dano": ["effects/*.py", "particles/*.py", "damage_types/*.py"],
    "09-funcoes": ["func/__init__.py"],
    "10-telas-e-interface": ["screens/*.py", "interface/*.py"],
    "11-opcoes-do-mod": ["conf/*.py"],
    "12-filtros-de-tela": ["shaders/filtros.py"],
    "13-geracao-de-mundo": ["behaviors/worldgen.py"],
    "14-menus": ["forms/__init__.py"],
    "15-trocas": ["behaviors/trades.py"],
    "16-projeteis": ["projectiles/__init__.py"],
}
# valores fixos e chaves que o código guarda em tabelas
VALORES = {
    "03-blocos": [blocks.PROP_TYPES],
    "04-itens": [[t for t in items.TEMPLATE_ATTACK_SPEED], armor.SLOTS, armor.NUMBERS],
    "05-mobs": [mobs.ATTRIBUTES, mobs.LIVING_BASES],
    "06-animacoes": [controls.STATES, controls.MODES],
    "07-receitas-e-spawn": [recipes.COOKING_TYPES, recipes.CRAFTING_CATEGORIES],
    "08-efeitos-particulas-e-dano": [effects.OPERATIONS, particles.ANIMATIONS, damage_types.SCALING, damage_types.EFFECTS],
    "09-funcoes": [func.ARG_TYPES],
    "10-telas-e-interface": [screens.LAYOUTS, screens.ANCHORS, interface.ANCHORS, interface.LAYERS, interface.KINDS,
                             *interface.KEYS.values()],
    "14-menus": [forms.FORM_KEYS, forms.BUTTON_KEYS, forms.INPUT_KEYS, *forms.INPUT_KEYS.values(), {"label", "type"}],
    "16-projeteis": [projectiles.KEYS],
    "15-trocas": [trades.PROFESSIONS, [trades.WANDERING], trades.POOLS],
    "11-opcoes-do-mod": [conf.KINDS, conf.COMMON_KEYS, *conf.KEYS_BY_KIND.values()],
}


def pagina(nome: str) -> str:
    return (PAGINAS / f"{nome}.md").read_text(encoding="utf-8")


def _textos(no: ast.AST) -> set[str]:
    """Os textos de um conjunto escrito no código: {"a", "b"} ou {"a"} | OUTRO."""
    return {n.value for s in ast.walk(no) if isinstance(s, ast.Set) for n in s.elts
            if isinstance(n, ast.Constant) and isinstance(n.value, str)}


def chaves_aceitas(arquivo: Path) -> set[str]:
    """As chaves que o módulo confere: `allowed = {...}`, `set(x) - {...}` e expect_keys(..., {...})."""
    chaves: set[str] = set()
    for no in ast.walk(ast.parse(arquivo.read_text(encoding="utf-8"))):
        if isinstance(no, ast.Assign) and any(isinstance(a, ast.Name) and a.id == "allowed" for a in no.targets):
            chaves |= _textos(no.value)
        elif isinstance(no, ast.BinOp) and isinstance(no.op, ast.Sub) and "set" in ast.unparse(no.left)[:4]:
            chaves |= _textos(no.right)
        elif isinstance(no, ast.Call) and ast.unparse(no.func).endswith(AJUDANTE):
            for a in no.args:
                chaves |= _textos(a)
    return chaves


AJUDANTE = "expect_keys"


class Propriedades(unittest.TestCase):
    def compila(self, nome: str, manifesto: str = MANIFESTO_SEM_GECKOLIB, extras: dict | None = None, texto: str = "") -> None:
        self.assertEqual(compilar_pagina(texto or pagina(nome), manifesto, extras), [])

    def test_toda_pagina_tem_modulo(self):
        self.assertEqual({p.stem for p in PAGINAS.glob("*.md")} - {"01-como-ler"}, set(MODULOS))

    def test_nenhuma_chave_falta(self):
        for nome, padroes in MODULOS.items():
            texto = pagina(nome)
            arquivos = [f for p in padroes for f in (RAIZ / "core").glob(p)]
            chaves = set().union(*(chaves_aceitas(f) for f in arquivos), *VALORES.get(nome, []))
            self.assertGreater(len(chaves), 3, nome)
            faltam = [c for c in sorted(chaves) if not re.search(rf"[`\".\[]{re.escape(c)}[`\"\]]", texto)]
            with self.subTest(nome):
                self.assertEqual(faltam, [])

    def test_exemplos_compilam(self):
        extras = {"03-blocos": {"assets/models/block/cadeira.json": CUBO},
                  "04-itens": {"assets/textures/armor/ruby.png": png(64, 32)}}
        for nome in MODULOS:
            if nome not in ("06-animacoes", "12-filtros-de-tela"):
                with self.subTest(nome):
                    self.compila(nome, extras=extras.get(nome))

    def test_animacoes_e_modelo_do_blockbench(self):
        fonte = RAIZ / "exemplos/mob_animado/fonte"
        base = {f.relative_to(fonte).as_posix(): f.read_bytes() for f in fonte.rglob("*") if f.is_file()
                and "scripts" not in f.parts and f.name != "manifest.toml"}
        self.compila("06-animacoes", COM_GECKOLIB, base)
        visual = next(b for b in re.findall(r"```toml\n(.*?)\n```", pagina("05-mobs"), re.S) if "[animations]" in b)
        mob = '[entity]\nid = "bicho"\nbase = "minecraft:zombie"\n' + visual
        del base["behavior/controls/bicho.toml"]
        self.compila("05-mobs", COM_GECKOLIB, {**base, "behavior/mobs/bicho.toml": mob}, texto="sem blocos")

    def test_filtros(self):
        um, varios = re.findall(r"```toml\n(.*?)\n```", pagina("12-filtros-de-tela"), re.S)
        self.compila("12-filtros-de-tela", extras={
            "assets/shaders/um.toml": um,
            "assets/shaders/um.fsh": FILTRO % ("texture(InSampler, texCoord) * Strength * Density * vec4(FogColorRgb, 1.0)"
                                               " * texture(NoiseSampler, texCoord)"),
            "assets/shaders/varios.toml": varios,
            "assets/shaders/passes/misturar.fsh": FILTRO % "mix(texture(InSampler, texCoord), texture(LastSampler, texCoord), Mix)",
            "assets/shaders/passes/copiar.fsh": FILTRO % "texture(InSampler, texCoord)",
        }, texto="sem blocos")


if __name__ == "__main__":
    unittest.main()
