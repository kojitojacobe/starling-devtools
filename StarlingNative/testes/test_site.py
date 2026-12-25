"""Testes do site de documentação (site/ e docs/referencia_site.py).

Rode na pasta do StarlingNative:  python3 -m unittest discover -s testes -v
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.script import api  # noqa: E402


class MetadadosDaApi(unittest.TestCase):
    def test_so_jogador_bate_com_o_runtime(self):
        """Toda função do runtime que sai cedo quando a entidade não é jogador tem o selo Só jogadores."""
        import re
        src = "".join((RAIZ / "core/script" / f).read_text() for f in ("runtime.rs", "foto.rs"))
        corpos = {}
        for m in re.finditer(r"pub fn (\w+)\s*(?:<[^>]*>)?\(", src):
            fim = src.find("\npub fn ", m.end())
            corpos.setdefault(m.group(1), src[m.end(): fim if fim > 0 else len(src)][:600])
        faltam = []
        for nome, meth in api.METHODS.items():
            f = re.search(r"(?:rt|foto)::(\w+)\(", meth.rust)
            if f and f.group(1) in corpos and not meth.so_jogador and re.search(
                    r"\.player\([^)]*\)\s*\)?\s*else\s*\{\s*return", corpos[f.group(1)]):
                faltam.append(nome)
        self.assertGreater(len(corpos), 100)
        self.assertEqual(faltam, [])

    def test_cliente_marcado(self):
        for nome in ("show_overlay", "hide_overlay", "flash", "show_text", "add_post_effect", "remove_post_effect",
                     "clear_post_effects", "play_animation", "stop_animation", "view_from", "view_reset"):
            with self.subTest(nome):
                self.assertTrue(api.METHODS[nome].cliente)
        for nome in ("give", "tell", "set_block", "explode"):
            with self.subTest(nome):
                self.assertFalse(api.METHODS[nome].cliente)

    def test_so_jogador_marcado(self):
        for nome in ("tell", "give", "action_bar", "set_food", "give_xp"):
            with self.subTest(nome):
                self.assertTrue(api.METHODS[nome].so_jogador)
        for nome in ("set_block", "explode", "health"):
            with self.subTest(nome):
                self.assertFalse(api.METHODS[nome].so_jogador)

    def test_doc_so_jogadores_bate(self):
        for nome, m in api.METHODS.items():
            if "só jogadores" in m.doc:
                with self.subTest(nome):
                    self.assertTrue(m.so_jogador, f"{nome}: o doc diz 'só jogadores'")


def _referencia_site():
    sys.path.insert(0, str(RAIZ / "docs"))
    import referencia_site
    return referencia_site


class ReferenciaDoSite(unittest.TestCase):
    def test_exemplos_usam_valores_reais(self):
        """Exemplo copiado do cartão precisa fazer algo no jogo: nada de "texto" no lugar de um id."""
        from core.script import api
        sys.path.insert(0, str(RAIZ / "docs"))
        import referencia_site as r
        ruins = [n for n, m in api.METHODS.items() if '"texto"' in r.exemplo_auto(n, m)]
        self.assertEqual(ruins, [])
        self.assertIn('"minecraft:diamond"', r.exemplo_auto("give", api.METHODS["give"]))
        self.assertIn('"minecraft:zombie"', r.exemplo_auto("spawn", api.METHODS["spawn"]))

    @classmethod
    def setUpClass(cls):
        import tempfile
        cls.ref = _referencia_site()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.saida = Path(cls.tmp.name) / "src" / "content" / "docs" / "referencia"
        cls.arquivos = cls.ref.gerar_site(cls.saida)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _pagina_de(self, metodo: str) -> str:
        for slug, (_t, _d, nomes) in self.ref.CATEGORIAS.items():
            if metodo in nomes:
                return (self.saida / f"{slug}.mdx").read_text(encoding="utf-8")
        self.fail(f"{metodo} sem categoria")

    def test_todo_metodo_tem_uma_categoria(self):
        donos = {}
        for slug, (_t, _d, nomes) in self.ref.CATEGORIAS.items():
            for nome in nomes:
                self.assertIn(nome, api.METHODS, f"categoria {slug} cita '{nome}', que não existe")
                self.assertNotIn(nome, donos, f"'{nome}' está em {donos.get(nome)} e em {slug}")
                donos[nome] = slug
        faltando = sorted(set(api.METHODS) - set(donos))
        self.assertEqual(faltando, [], f"métodos sem categoria em CATEGORIAS: {faltando}")

    def test_cartao_give(self):
        texto = self._pagina_de("give")
        cartao = texto[texto.index('nome="give"'):]
        cartao = cartao[:cartao.index("</CartaoMetodo>")]
        for trecho in ("`quantidade`", "`number`", "`1`", '"jogador"'):
            self.assertIn(trecho, cartao)

    def test_cartao_tem_titulo_para_o_indice(self):
        """O "Nesta página" só lista títulos Markdown: cada cartão de método traz o seu."""
        cartao = self.ref.cartao_metodo("give", api.METHODS["give"])
        self.assertIn("\n### give\n", cartao)
        self.assertLess(cartao.index("### give"), cartao.index("Põe no inventário"))

    def test_evento_sem_mundo(self):
        texto = (self.saida / "eventos.mdx").read_text(encoding="utf-8")
        for nome, selo in (("on_hurt", '"sem-mundo"'), ("on_tick", '"com-mundo"')):
            cartao = texto[texto.index(f'nome="{nome}"'):]
            cartao = cartao[:cartao.index("</CartaoEvento>")]
            self.assertIn(selo, cartao)

    def test_mdx_escapado(self):
        falso = api.Method((api.Arg("x", api.NUM),), api.UNIT, "", False, "usa {x} e <b> | c")
        texto = self.ref.cartao_metodo("falso", falso)
        corpo = texto.split("```")[0]  # fora do bloco de código
        corpo = corpo[corpo.index(">") + 1:]  # depois da tag de abertura do cartão
        self.assertNotIn("{x}", corpo)
        self.assertNotIn("<b>", corpo)
        self.assertIn("&#123;x&#125;", corpo)
        self.assertIn("&lt;b>", corpo)

    def test_contagens(self):
        import json
        dados = json.loads((self.saida.parents[2] / "data" / "contagens.json").read_text(encoding="utf-8"))
        self.assertEqual(dados["metodos"], len(api.METHODS))

    def test_todo_gatilho_tem_cartao(self):
        import gatilhos_doc as doc
        from core.func import TRIGGER_DOCS
        manuais = {"key", "call", "command", "use_item", "timer"}  # explicados em 07-funcoes.md
        nomes = [n for _t, _f, grupo in doc.GRUPOS.values() for n in grupo]
        self.assertEqual(sorted(nomes), sorted(set(TRIGGER_DOCS) - manuais))
        for slug, (_t, _f, grupo) in doc.GRUPOS.items():
            texto = next(self.saida.rglob(f"{slug}.mdx")).read_text(encoding="utf-8")
            faltam = [n for n in grupo if f"\n### {n}\n" not in texto]
            self.assertEqual(faltam, [], slug)

    def test_gatilho_diz_tudo_o_que_entrega(self):
        import gatilhos_doc as doc
        from core.native.ganchos import EVENTO
        for nome, (_h, _c, _q, _p, id_, valor) in EVENTO.items():
            g = doc.gatilho(nome)
            self.assertEqual((bool(g.id), bool(g.valor)), (bool(id_), bool(valor)), nome)
        self.assertEqual(doc.gatilho("chat_message").id, "o texto escrito")

    def test_padrao_em_lua(self):
        import gerar_referencia
        self.assertEqual(gerar_referencia._padrao("String::new()"), '""')
        self.assertEqual(gerar_referencia._padrao("1.0_f64"), "1")
        self.assertEqual(gerar_referencia._padrao("0.5_f64"), "0.5")
        self.assertEqual(gerar_referencia._padrao("[0.5_f64, 0.5_f64, 0.5_f64]"), "vec(0.5, 0.5, 0.5)")
        self.assertEqual(gerar_referencia._padrao('String::from("minecraft:generic")'), '"minecraft:generic"')

    def test_exemplo_automatico(self):
        self.assertEqual(self.ref.exemplo_auto("give", api.METHODS["give"]), 'jogador:give("minecraft:diamond")')
        self.assertEqual(self.ref.exemplo_auto("health", api.METHODS["health"]), "local r = mob:health()")

    def test_paginas_com_titulo(self):
        for arquivo in self.arquivos:
            if arquivo.suffix == ".mdx":
                with self.subTest(arquivo.name):
                    self.assertTrue(arquivo.read_text(encoding="utf-8").startswith("---\ntitle: "))


class Sincronizar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(RAIZ / "site"))
        import sincronizar
        cls.s = sincronizar
        cls.docs = RAIZ / "docs"

    def conv(self, texto: str, rel: str) -> str:
        return self.s.converter_pagina(texto, self.docs / rel, self.docs)

    def test_titulo_e_ordem(self):
        saida = self.conv("# Itens\n\ntexto\n", "02-conteudo/itens.md")
        self.assertTrue(saida.startswith('---\ntitle: "Itens"\n'))
        self.assertIn("order: 99", saida)
        self.assertNotIn("# Itens", saida)
        self.assertIn("order: 3", self.conv("# Mob\n", "03-scripts/03-scripts-de-mob.md"))

    def test_rotulo_curto_no_menu(self):
        out = self.conv("# Filtros de tela: `assets/shaders/*.fsh`\n", "02-conteudo/filtros-de-tela.md")
        self.assertIn('title: "Filtros de tela: assets/shaders/*.fsh"', out)
        self.assertIn('  label: "Filtros de tela"', out)
        self.assertNotIn("label:", self.conv("# Itens\n", "02-conteudo/itens.md"))

    def test_titulo_sem_crases(self):
        out = self.conv("# Configuração do compilador: `starconfig.toml`\n", "01-comecando/06-starconfig.md")
        self.assertIn('title: "Configuração do compilador: starconfig.toml"', out)

    def test_sem_titulo_recusa(self):
        with self.assertRaises(ValueError) as ctx:
            self.conv("texto sem título\n", "02-conteudo/itens.md")
        self.assertIn("itens.md", str(ctx.exception))

    def test_links(self):
        casos = {
            "[x](../03-scripts/02-linguagem.md#dados-salvos)": "(/starling-devtools/scripts/linguagem/#dados-salvos)",
            "[r](../04-referencia/eventos.md)": "(/starling-devtools/referencia/eventos/)",
            "[r](../04-referencia/)": "(/starling-devtools/referencia/)",
            "[i](itens.md)": "(/starling-devtools/conteudo/itens/)",
            "[s](../../exemplos/pocoes/fonte/manifest.toml)":
                "(https://github.com/kojitojacobe/starling-devtools/blob/main/StarlingNative/exemplos/pocoes/fonte/"
                "manifest.toml)",
            "[w](https://exemplo.com/a.md)": "(https://exemplo.com/a.md)",
            "[a](#secao)": "(#secao)",
        }
        for link, esperado in casos.items():
            with self.subTest(link):
                self.assertIn(esperado, self.conv(f"# T\n\n{link}\n", "02-conteudo/mobs.md"))

    def test_imagens_vao_junto(self):
        saida = self.conv("# T\n\n![x](imagens/intruder-poses.webp)\n", "exemplos/02-intruder.md")
        self.assertIn("![x](./imagens/intruder-poses.webp)", saida)
        with self.assertRaises(ValueError) as ctx:
            self.conv("# T\n\n![x](imagens/nada.webp)\n", "exemplos/02-intruder.md")
        self.assertIn("nada.webp", str(ctx.exception))

    def test_avisos(self):
        saida = self.conv("# T\n\n> [!WARNING]\n> cuidado\n> muito\n\nfim\n", "02-conteudo/mobs.md")
        self.assertIn(":::caution\ncuidado\nmuito\n:::\n", saida)

    def test_codigo_intacto(self):
        saida = self.conv("# T\n\n```lua\n-- [x](itens.md)\n```\n", "02-conteudo/mobs.md")
        self.assertIn("-- [x](itens.md)", saida)

    def test_docs_reais_convertem(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp:
            self.s.sincronizar(self.docs, Path(tmp))
            self.assertTrue((Path(tmp) / "introducao").is_dir())
            self.assertTrue((Path(tmp) / "scripts" / "linguagem.md").is_file())
            self.assertFalse((Path(tmp) / "referencia").exists())
            self.assertTrue((Path(tmp) / "exemplos" / "imagens" / "intruder-poses.webp").is_file())


BLOCO_COM_TITULO = r'```(\w+) title="([^"]+)"\n(.*?)\n```'
MANIFESTO_SEM_GECKOLIB = ('format_version = 1\nid = "pagina"\nname = "Página"\nversion = "0.1.0"\n'
                          'description = "teste"\nauthor = "teste"\nuses_geckolib = false\n')


def _png_16() -> bytes:
    import struct
    import zlib

    def bloco(tipo, dados):
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))
    linhas = b"".join(b"\x00" + b"\xff\x00\x00\xff" * 16 for _ in range(16))
    return (b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", struct.pack(">IIBBBBB", 16, 16, 8, 6, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(linhas)) + bloco(b"IEND", b""))


def compilar_pagina(texto: str, manifesto_padrao: str | None = None, extras: dict[str, str | bytes] | None = None) -> list[str]:
    """Junta os blocos ```x title="caminho"``` de uma página (e os `extras`) num .star e compila; devolve os erros."""
    import re
    import tempfile
    import zipfile
    from core.compiler import compile_addon
    from core.diagnostics import CompileError
    arquivos = dict(extras or {})
    arquivos |= {m.group(2): m.group(3) + "\n" for m in re.finditer(BLOCO_COM_TITULO, texto, re.S)}
    if "manifest.toml" not in arquivos:
        if manifesto_padrao is None:
            return ["a página não tem um bloco title=\"manifest.toml\""]
        arquivos["manifest.toml"] = manifesto_padrao
    pngs = {p for corpo in arquivos.values() if isinstance(corpo, str) for p in re.findall(r"assets/[\w/.-]+\.png", corpo)}
    with tempfile.TemporaryDirectory() as tmp:
        star = Path(tmp) / "pagina.star"
        with zipfile.ZipFile(star, "w") as z:
            for caminho, corpo in arquivos.items():
                z.writestr(caminho, corpo)
            for png in pngs - set(arquivos):
                z.writestr(png, _png_16())
        try:
            compile_addon(star, Path(tmp) / "pagina.smod")
        except CompileError as e:
            return [f"{d.path}: {d.message}" for d in e.diagnostics]
    return []


class PaginasNovas(unittest.TestCase):
    DOCS = RAIZ / "docs"

    def test_tutoriais_compilam(self):
        paginas = [self.DOCS / "01-comecando" / "03-primeiro-starmod.md", *sorted((self.DOCS / "tutoriais").glob("*.md"))]
        self.assertGreaterEqual(len(paginas), 6)
        for pagina in paginas:
            with self.subTest(pagina.name):
                self.assertEqual(compilar_pagina(pagina.read_text(encoding="utf-8")), [])

    def test_exemplo_da_capa_compila(self):
        capa = (RAIZ / "site" / "src" / "content" / "docs" / "index.mdx").read_text(encoding="utf-8")
        self.assertEqual(compilar_pagina(capa, MANIFESTO_SEM_GECKOLIB), [])

    def test_erros_documentados_acontecem(self):
        import re
        texto = (self.DOCS / "avancado" / "05-erros-do-compilador.md").read_text(encoding="utf-8")
        pares = re.findall(r'```lua title="erro"\n(.*?)\n```\n+> \*\*Mensagem:\*\* ([^\n]+)', texto, re.S)
        self.assertGreaterEqual(len(pares), 13)
        from core.script import compile_script
        for codigo, mensagem in pares:
            trecho = mensagem.strip().strip("`")
            with self.subTest(trecho):
                _r, erros = compile_script("erro.lua", codigo + "\n", "m", "m")
                self.assertTrue(any(trecho in e.message for e in erros), [e.message for e in erros])

    def test_secoes_existem(self):
        for pasta in ("tutoriais", "avancado", "exemplos"):
            with self.subTest(pasta):
                self.assertTrue(list((self.DOCS / pasta).glob("*.md")))


if __name__ == "__main__":
    unittest.main()
