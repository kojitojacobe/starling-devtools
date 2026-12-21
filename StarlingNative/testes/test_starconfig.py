"""Testes do starconfig.toml e do idioma das mensagens."""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "testes"))
sys.path.insert(0, str(RAIZ / "ferramentas"))

from core.cli import main as cli_main  # noqa: E402
from core.compiler import compile_addon  # noqa: E402
from core.diagnostics import CompileError  # noqa: E402
from core.i18n import traduzir  # noqa: E402
from test_compilador import MANIFESTO  # noqa: E402

LUA_ERRADO = "function on_use(jogador)\n  jogador:tell(contador)\nend\n"
ITEM = 'id = "x"\nname = "X"\ntemplate = "minecraft:stick"\n'


def star(arquivos: dict[str, str], tmp: str) -> Path:
    p = Path(tmp) / "a.star"
    with zipfile.ZipFile(p, "w") as z:
        for n, d in {"manifest.toml": MANIFESTO, **arquivos}.items():
            z.writestr(n, d)
    return p


def rodar_cli(p: Path) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        cod = cli_main([str(p), "-o", str(p.with_suffix(".smod"))])
    return cod, out.getvalue(), err.getvalue()


class StarConfig(unittest.TestCase):
    def test_catalogo_completo(self):
        from i18n_extrair import faltando
        self.assertEqual(faltando(), {}, "rode ferramentas/i18n_extrair.py e traduza as mensagens novas")

    def test_sem_starconfig_fica_em_portugues(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = star({"behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": LUA_ERRADO}, tmp)
            cod, _, err = rodar_cli(p)
        self.assertEqual(cod, 1)
        self.assertIn("Compilação recusada", err)
        self.assertIn("variável desconhecida 'contador'", err)

    def test_erros_e_logs_em_ingles(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = star({"starconfig.toml": 'idioma_erros = "en"\nidioma_logs = "en"\n',
                      "behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": LUA_ERRADO}, tmp)
            cod, _, err = rodar_cli(p)
        self.assertEqual(cod, 1)
        self.assertIn("Compilation refused", err)
        self.assertIn("unknown variable 'contador'", err)

    def test_chaves_em_ingles(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = star({"starconfig.toml": 'error_language = "en"\nlog_language = "en"\ndebug = false\n',
                      "behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": LUA_ERRADO}, tmp)
            cod, _, err = rodar_cli(p)
        self.assertEqual(cod, 1)
        self.assertIn("Compilation refused", err)
        self.assertIn("unknown variable 'contador'", err)

    def test_nomes_antigos_funcionam_com_aviso(self):
        from core.starconfig import ler
        erros, avisos = [], []
        cfg = ler({"starconfig.toml": b'idioma_erros = "en"\ndepuracao = true\n'}, erros, avisos)
        self.assertEqual(erros, [])
        self.assertEqual((cfg.idioma_erros, cfg.depuracao), ("en", True))
        textos = " | ".join(a.message for a in avisos)
        self.assertIn("use error_language", textos)
        self.assertIn("use debug", textos)

    def test_nome_antigo_e_novo_juntos(self):
        from core.starconfig import ler
        erros = []
        ler({"starconfig.toml": b'idioma_erros = "en"\nerror_language = "pt"\n'}, erros, [])
        self.assertIn("error_language", " | ".join(e.message for e in erros))

    def test_campos_invalidos(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = star({"starconfig.toml": 'depuracao = "sim"\nlua = "5.1"\nidioma = "pt"\n'}, tmp)
            with self.assertRaises(CompileError) as c:
                compile_addon(p, p.with_suffix(".smod"))
        msgs = " | ".join(d.message for d in c.exception.diagnostics)
        self.assertIn("depuracao deve ser true ou false", msgs)
        self.assertIn('lua deve ser "5.4"', msgs)
        self.assertIn("campo desconhecido 'idioma'", msgs)

    def test_depuracao_mostra_o_pacote(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok = "function on_use(jogador)\n  jogador:tell(\"oi\")\nend\n"
            p = star({"starconfig.toml": "depuracao = true\n",
                      "behavior/items/x.toml": ITEM, "behavior/scripts/items/x.lua": ok}, tmp)
            cod, out, _ = rodar_cli(p)
        self.assertEqual(cod, 0, out)
        self.assertIn("Depuração:", out)
        self.assertIn("src/lib.rs", out)
        self.assertIn("lua=5.4", out)

    def test_traducao_com_valores(self):
        self.assertEqual(traduzir("argumento 2: esperado entidade ou vec, veio texto", "en"),
                         "argument 2: expected entity or vec, got text")
        self.assertEqual(traduzir("mensagem que não existe no catálogo", "en"), "mensagem que não existe no catálogo")

    def test_nomes_do_usuario_nao_sao_traduzidos(self):
        # "jogador", "ponto", "lista" também são palavras da lista VALORES; como nome de variável, ficam.
        self.assertEqual(
            traduzir("o parâmetro 'jogador' de on_use precisa de tipo: jogador: entity", "en"),
            "parameter 'jogador' of on_use needs a type: jogador: entity")


if __name__ == "__main__":
    unittest.main()
