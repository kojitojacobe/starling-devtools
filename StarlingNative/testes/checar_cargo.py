"""Compila os exemplos e roda o `cargo check` de verdade no Rust gerado.

Uso (na pasta do StarlingNative):  python3 testes/checar_cargo.py [addon.star ...]
Sem argumentos, usa os exemplos de test_compilador.py; com --metodos, um mod que chama todos os
métodos de core/script/metodos/; com --ganchos, três mods com todos os gatilhos e eventos
de core/native/ganchos.py (só eles, junto com os antigos, e com um script de cada tipo). Precisa do código do Starling em
modding/starling/ e de cargo; a 1ª vez compila o SDK (10 a 15 min), depois leva segundos.

Cuidado que este script resolve: o .smod grava datas fixas (zip determinístico). Extraído,
cada arquivo parece mais velho que o build anterior e o cargo reaproveita o resultado antigo.
Por isso a data dos arquivos extraídos é atualizada antes do cargo.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MODDING = RAIZ.parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from core.compiler import compile_addon  # noqa: E402
from test_compilador import EXEMPLOS  # noqa: E402
from test_ganchos import addon, addon_simples, gravar  # noqa: E402
from test_metodos import METODOS, montar, script  # noqa: E402


def sdk() -> Path:
    for p in sorted((MODDING / "starling").glob("**/crates/sunrise-mod-api/Cargo.toml"), reverse=True):
        return p.parents[2]
    sys.exit("código do Starling não encontrado em modding/starling/")


def main() -> int:
    if "--metodos" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            return checar([montar(script(METODOS), Path(tmp) / "metodos.star")])
    if "--ganchos" in sys.argv:
        with tempfile.TemporaryDirectory() as tmp:
            mods = {"ganchos": addon(False), "ganchos_e_antigos": addon(True), "ganchos_simples": addon_simples()}
            return checar([gravar(arquivos, Path(tmp) / f"{nome}.star") for nome, arquivos in mods.items()])
    return checar([Path(a) for a in sys.argv[1:]] or [RAIZ / e for e in EXEMPLOS])


def checar(alvos: list[Path]) -> int:
    falhas = 0
    # Sempre a mesma pasta: o SDK é ligado a partir de dentro do mod, e um caminho novo a cada
    # exemplo faz o cargo recompilar o SDK inteiro (minutos por exemplo).
    pasta = Path.home() / ".cache" / "starling-devtools" / "checar_cargo" / "mod"
    for zip_path in alvos:
        with tempfile.TemporaryDirectory() as tmp:
            smod = compile_addon(zip_path, Path(tmp) / "mod.smod")
            if pasta.exists():
                shutil.rmtree(pasta)
            pasta.mkdir(parents=True)
            with zipfile.ZipFile(smod) as z:
                if "Cargo.toml" not in z.namelist():
                    print(f"== {zip_path.name}: só conteúdo, nada a compilar", flush=True)
                    continue
                z.extractall(pasta)
            for f in pasta.rglob("*"):
                if f.is_file():
                    os.utime(f)
            print(f"== {zip_path.name}", flush=True)
            r = subprocess.run([sys.executable, "-I", str(MODDING / "DevTools/Tools/compilar.py"), str(pasta),
                                "--cargo", "--avisos", "--sdk", str(sdk())], capture_output=True, text=True)
            linhas = [l for l in r.stdout.splitlines() if "cargo check:" in l or l.startswith(("error", "warning"))]
            print("\n".join(linhas) or r.stdout[-2000:], flush=True)
            if r.returncode != 0 or not any("cargo check: 0 erro(s)" in l for l in linhas):
                falhas += 1
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
