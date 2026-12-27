"""Testes dos métodos que moram em core/script/metodos/ (cada arquivo só entra no mod que usa um deles).

Rode na pasta do StarlingNative:  python3 -m unittest discover -s testes -v
Para compilar o Rust de todos eles de verdade: python3 testes/checar_cargo.py --metodos
"""
from __future__ import annotations

import base64
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))

import referencia_site  # noqa: E402
from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402
from core.script import api  # noqa: E402

METODOS = {n: m for n, m in api.METHODS.items() if api.used_modules(m.rust)}
MANIFESTO = ('format_version = 1\nid = "teste_metodos"\nname = "Teste"\nversion = "0.1.0"\n'
             'description = "Teste."\nauthors = ["StarlingNative"]\nuses_geckolib = false\n')
FUNCAO = 'script = "scripts/func/teste.lua"\n\n[[trigger]]\ntype = "command"\ncommand = "teste"\n'

LIVRO = {"assets/textures/gui/book.png": base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="),
         "behavior/books/bestiary.toml": 'title = "Livro"\ntexture = "assets/textures/gui/book.png"\nsize = [390, 245]\n'
                                         '[[chapters]]\nid = "a"\ntitle = "A"\npages = ["um"]\nitems = [{ item = "minecraft:stone", at = [9, 9] }]\n'}


def chamadas(nome: str) -> list[str]:
    """O exemplo do site (sem os opcionais) e a chamada com todos os argumentos."""
    curta = referencia_site.exemplo_auto(nome, METODOS[nome])
    return [curta, referencia_site.exemplo_auto(nome, METODOS[nome], completo=True)]


def script(nomes) -> str:
    linhas = ["function run(jogador)", '  local mob = jogador:nearest("*", 8)', "  local alvo = mob"]
    for nome in nomes:
        for c in chamadas(nome):
            linhas.append(f"  if jogador:is_alive() then {c} end")
    return "\n".join([*linhas, "end"]) + "\n"


def montar(lua: str, destino: Path) -> Path:
    """Um .star com o comando /teste rodando esse script."""
    arquivos = {"manifest.toml": MANIFESTO, **(LIVRO if "open_book" in lua else {}), "behavior/func/teste.toml": FUNCAO, "behavior/scripts/func/teste.lua": lua}
    with zipfile.ZipFile(destino, "w") as z:
        for caminho, texto in arquivos.items():
            z.writestr(caminho, texto)
    return destino


def compilar(lua: str) -> dict[str, str]:
    with tempfile.TemporaryDirectory() as tmp:
        smod = compile_addon(montar(lua, Path(tmp) / "t.star"), Path(tmp) / "t.smod")
        with zipfile.ZipFile(smod) as z:
            return {n: z.read(n).decode() for n in z.namelist() if n.endswith(".rs")}


class Sorteio(unittest.TestCase):
    def test_comeca_do_relogio(self):
        """Com um número fixo, todo sorteio sairia igual cada vez que o jogo abre."""
        rust = (RAIZ / "core/script/runtime.rs").read_text(encoding="utf-8")
        self.assertIn("static RNG: AtomicU64 = AtomicU64::new(0);", rust)
        self.assertRegex(rust, r"if x == 0 \{\s*x = semente\(\);")
        self.assertIn("SystemTime::now()", rust)


class Metodos(unittest.TestCase):
    def test_todos_compilam_para_rust(self):
        pacote = compilar(script(METODOS))
        for nome in api.METHOD_MODULES:
            self.assertIn(f"src/sm_{nome}.rs", pacote)
            self.assertIn(f"mod sm_{nome};", pacote["src/lib.rs"])
        gerado = "".join(pacote.values())
        for nome, m in METODOS.items():
            self.assertIn(m.rust.split("(")[0] + "(", gerado, nome)

    def test_modulo_so_entra_quando_usado(self):
        pacote = compilar('function run(jogador)\n  jogador:tell("oi")\nend\n')
        self.assertEqual([n for n in api.METHOD_MODULES if f"src/sm_{n}.rs" in pacote], [])
        pacote = compilar("function run(jogador)\n  jogador:tell(jogador:pose())\nend\n")
        self.assertEqual([n for n in api.METHOD_MODULES if f"src/sm_{n}.rs" in pacote], ["entidade"])

    def test_funcoes_rust_existem_com_os_mesmos_argumentos(self):
        for nome, m in METODOS.items():
            (modulo,) = api.used_modules(m.rust)
            fonte = (RAIZ / "core/script/metodos" / f"{modulo}.rs").read_text(encoding="utf-8")
            with self.subTest(nome):
                achou = re.search(rf"^pub fn {nome}\((.*?)\) ?(?:->|\{{)", fonte, re.S | re.M)
                self.assertIsNotNone(achou, f"{modulo}.rs não tem pub fn {nome}")
                self.assertEqual(achou[1].startswith("h: &dyn Host"), "&*h" in m.rust)

    def test_toda_funcao_publica_tem_metodo(self):
        for modulo in api.METHOD_MODULES:
            fonte = (RAIZ / "core/script/metodos" / f"{modulo}.rs").read_text(encoding="utf-8")
            for nome in re.findall(r"^pub fn (\w+)", fonte, re.M):
                self.assertIn(nome, METODOS)

    def test_erros(self):
        casos = {
            'jogador:add_modifier("minecraft:armor", "x", 1, "vezes")': "multiply_base",
            'jogador:stat("minado", "minecraft:stone")': "picked_up",
            'jogador:set_team_color("azuis", "azul")': "dark_blue",
            'jogador:set_path_cost("agua", 8)': "water",
            'jogador:start_using_item("esquerda")': "main",
            "jogador:teleport_dimension(\"minecraft:the_nether\")": "faltou o argumento 'destino'",
            "jogador:is_leashd()": "is_leashed",
            'jogador:give_levels("dez")': "niveis",
        }
        for chamada, trecho in casos.items():
            with self.subTest(chamada), self.assertRaises(CompileError) as erro:
                compilar(f"function run(jogador)\n  {chamada}\nend\n")
            self.assertIn(trecho, "\n".join(str(d) for d in erro.exception.diagnostics))


if __name__ == "__main__":
    unittest.main()
