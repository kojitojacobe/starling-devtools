"""Copia para DevTools/crates/starling-<versão>/ os crates da API de mods do Starling.

Uso:
    python3 -I DevTools/Tools/atualizar_crates.py <checkout_starling> <versão> [--out <OUT_DIR>]

  <checkout_starling>  pasta com crates/sunrise-mod-vocab (ex.: starling/starling-preview-2026.12.05(...)/...)
  <versão>             nome da pasta: 12.05 -> crates/starling-12.05
  --out                OUT_DIR do build de sunrise-mod-vocab com os arquivos gerados
                       (mod_api_generated.rs etc.). Sem ele, procura no cache de build da DevTools
                       (~/.cache/starling-devtools/target) o mais novo compilado a partir desse checkout.
                       O cache só tem esses arquivos depois de um cargo check de algum mod contra o SDK
                       (ex.: python3 DevTools/StarlingNative/testes/checar_cargo.py).

Copia os crates de CRATES (a API de mods e os dois que ela reexporta) sem testes, mais os arquivos
gerados (gerado/), e escreve VERSAO.toml. Uma pasta de versão que já existe é recusada: apague-a
antes de refazer.
"""
from __future__ import annotations

import argparse
import datetime
import shutil
import sys
from pathlib import Path

DEVTOOLS = Path(__file__).resolve().parents[1]
CRATES = ("sunrise-mod-api", "sunrise-mod-vocab", "sunrise-mod-api-macros",
          # reexportados por mod_api: Compound/Tag/Identifier/BlockPos (core), Holder/AttachmentError (runtime)
          "sunrise-core", "sunrise-mod-runtime")
IGNORAR = shutil.ignore_patterns("tests", "*_tests.rs", "*_tests", "examples", "target", ".git")
CACHE = Path.home() / ".cache/starling-devtools/target/debug/build/sunrise-mod-vocab"


def out_do_cache(checkout: Path) -> Path | None:
    """O OUT_DIR mais novo do cache cujo build leu este checkout."""
    marca = str(checkout.resolve())
    escapada = marca.replace(" ", "\\ ")  # o .d do cargo escreve espaço como "\ "
    usados = any(escapada in d.read_text(errors="ignore") for d in CACHE.glob("*/out/*.d"))
    candidatos = sorted(CACHE.glob("*/out/mod_api_generated.rs"), key=lambda p: p.stat().st_mtime)
    if not candidatos:
        return None
    if not usados:
        print(f"aviso: não achei no cache um build que cite {marca}; confira se o OUT_DIR é dessa versão")
    return candidatos[-1].parent


def caminho(p: Path) -> str:
    """O checkout relativo à pasta modding/, se estiver dentro dela."""
    try:
        return p.resolve().relative_to(DEVTOOLS.parent).as_posix()
    except ValueError:
        return p.resolve().name  # fora de modding/: só o nome, sem a pasta pessoal


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("checkout", type=Path)
    ap.add_argument("versao")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    fonte = a.checkout / "crates"
    if not (fonte / "sunrise-mod-vocab").is_dir():
        sys.exit(f"{fonte} não tem sunrise-mod-vocab: aponte para a raiz do checkout do Starling")
    destino = DEVTOOLS / "crates" / f"starling-{a.versao}"
    if destino.exists():
        sys.exit(f"{destino} já existe; apague antes de refazer")
    out = a.out or out_do_cache(a.checkout)
    if out is None or not (out / "mod_api_generated.rs").exists():
        sys.exit("sem os arquivos gerados: rode um cargo check de algum mod contra este SDK e passe --out")
    for c in CRATES:
        shutil.copytree(fonte / c, destino / c, ignore=IGNORAR)
    (destino / "gerado").mkdir()
    raiz = str(a.checkout.resolve())
    for f in sorted(out.glob("*.rs")):
        # os arquivos gerados citam o checkout com caminho absoluto (#[path = "..."]): troca por
        # <starling> para não publicar a pasta de quem copiou
        texto = f.read_text(encoding="utf-8").replace(raiz, "<starling>")
        (destino / "gerado" / f.name).write_text(texto, encoding="utf-8")
    # a licença do Starling vai junto (PolyForm Shield: quem recebe uma cópia recebe os termos)
    for nome in ("LICENSE", "LICENSING.md", "THIRD_PARTY_NOTICES.md"):
        if (a.checkout / nome).exists():
            shutil.copy2(a.checkout / nome, destino / nome)
    (destino / "VERSAO.toml").write_text(
        f'starling = "{a.versao}"\n'
        f'checkout = "{caminho(a.checkout)}"\n'
        f'copiado_em = "{datetime.date.today().isoformat()}"\n'
        f'crates = {list(CRATES)!r}\n'.replace("'", '"')
        + 'gerado = "OUT_DIR do build de sunrise-mod-vocab (mod_api_generated*.rs etc.)"\n',
        encoding="utf-8")
    print(f"pronto: {destino}\nescreva/atualize o INDICE.md (copie o da versão anterior e confira os caminhos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
