#!/usr/bin/env python3
"""Monta a extensão do Zed (editor/zed/starlingnative-zed.zip), pronta para extrair na pasta de extensões.

    python3 ferramentas/empacotar_zed.py

Precisa de:
- Node, com `npm ci` já feito em editor/servidor/ (o servidor é compilado aqui);
- Rust com o alvo WebAssembly: rustup target add wasm32-wasip2;
- tree-sitter (npm i -g tree-sitter-cli; na 1ª vez ele baixa uns 180 MB). Outro caminho: variável TREE_SITTER.

O tema de ícones é uma cópia do Material Icon Theme do Zed com os dois ícones dos starmods a mais, porque o Zed
usa um tema de ícones por vez. A cópia é baixada na versão abaixo; se já tiver o .tar.gz, passe em TEMA_TGZ.
"""
from __future__ import annotations

import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tomllib
import urllib.request
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ZED = RAIZ / "editor/zed"
SAIDA = ZED / "starlingnative-zed.zip"
TEMA = "1.3.2"
TEMA_URL = f"https://codeload.github.com/zed-extensions/material-icon-theme/tar.gz/refs/tags/v{TEMA}"
NOME_DO_TEMA = "Material + StarlingNative"


def rodar(*cmd: str, pasta: Path, **ambiente: str) -> None:
    subprocess.run([shutil.which(cmd[0]) or cmd[0], *cmd[1:]], cwd=pasta, check=True, env={**os.environ, **ambiente})


def sem_caminhos_do_pc() -> str:
    """Opções do rustc que trocam as pastas deste computador (com o nome do usuário) por nomes neutros."""
    trocas = [(Path.home(), "/pc"), (RAIZ, "/StarlingNative")]  # se duas servem, vale a última
    return "\x1f".join(f"--remap-path-prefix={de}={para}" for de, para in trocas)


def conferir_dados_pessoais(arquivos: dict[str, bytes]) -> None:
    casa = str(Path.home()).encode()
    com_caminho = [nome for nome, dados in arquivos.items() if casa in dados]
    if com_caminho:
        raise SystemExit(f"o pacote mostraria a pasta {casa.decode()} em: {', '.join(com_caminho)}")


def tema_de_icones() -> dict[str, bytes]:
    """Os arquivos do tema: o JSON, os ícones que ele usa, os nossos dois e as licenças."""
    local = os.environ.get("TEMA_TGZ")
    if local:
        dados = Path(local).read_bytes()
    else:
        with urllib.request.urlopen(TEMA_URL, timeout=60) as r:
            dados = r.read()
    saida: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(dados)) as tar:
        for m in tar.getmembers():
            nome = m.name.partition("/")[2]
            if m.isfile() and nome.startswith("icons/"):
                saida[nome] = tar.extractfile(m).read()
            elif m.isfile() and nome == "LICENSE":
                saida["icons/LICENSE-tema-do-zed"] = tar.extractfile(m).read()
            elif m.isfile() and nome == "icon_themes/material-icon-theme.json":
                tema = json.load(tar.extractfile(m))
    tema["name"] = NOME_DO_TEMA
    original = copy.deepcopy(tema["themes"][0])
    original["name"] = NOME_DO_TEMA
    for tipo in ("target", "star"):
        saida[f"icons/starmod-{tipo}.svg"] = (RAIZ / f"editor/vscode/icones/{tipo}.svg").read_bytes()
        original["file_icons"][f"starmod-{tipo}"] = {"path": f"./icons/starmod-{tipo}.svg"}
        original["file_suffixes"][tipo] = f"starmod-{tipo}"
    tema["themes"] = [original]
    saida["icon_themes/starlingnative.json"] = json.dumps(tema, ensure_ascii=False).encode()
    return saida


def main() -> int:
    manifesto = tomllib.loads((ZED / "extension.toml").read_text(encoding="utf-8"))
    arquivos = tema_de_icones()
    rodar("npm", "run", "build", pasta=RAIZ / "editor/servidor")
    alvo = Path(os.environ.get("CARGO_TARGET_DIR", ZED / "target"))
    rodar("cargo", "build", "--release", "--target", "wasm32-wasip2", pasta=ZED,
          CARGO_ENCODED_RUSTFLAGS=sem_caminhos_do_pc())
    arquivos["extension.wasm"] = (alvo / "wasm32-wasip2/release/starlingnative_zed.wasm").read_bytes()
    gramatica = ZED / "starmod_target.wasm"
    rodar(os.environ.get("TREE_SITTER", "tree-sitter"), "build", "--wasm", "-o", str(gramatica), ".", pasta=ZED / "gramatica")
    arquivos["grammars/starmod_target.wasm"] = gramatica.read_bytes()
    for f in [ZED / "extension.toml", ZED / "README.md", *(ZED / "languages").rglob("*.*")]:
        arquivos[f.relative_to(ZED).as_posix()] = f.read_bytes()
    for nome in ("LICENSE", "NOTICE.md"):
        arquivos[nome] = (RAIZ.parent / nome).read_bytes()
    conferir_dados_pessoais(arquivos)
    with zipfile.ZipFile(SAIDA, "w", zipfile.ZIP_DEFLATED) as z:
        # Ícones por último: com o Zed aberto, ele lê a pasta no meio da extração e guarda no índice só o que já
        # chegou. Quando os ícones vinham antes de languages/, os .target ficavam sem cores.
        for nome in sorted(arquivos, key=lambda n: (n.startswith("icons/"), n)):
            z.writestr(f"{manifesto['id']}/{nome}", arquivos[nome])
    print(f"{SAIDA}: versão {manifesto['version']}, {len(arquivos)} arquivos, {SAIDA.stat().st_size // 1024} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
