#!/usr/bin/env python3
"""Empacota um native mod Sunrise (.smod = zip plano).

Uso: python3 -I empacotar_smod.py <pasta_do_mod> [saida.smod] [--max-textura N] [--incluir PASTA]...

Regras (nova base, docs/modding/src/reference/manifest.md e
how-to/native-mods/03-data-files.md#package-contents; leitor em
crates/sunrise-mod-package/src/manifest.rs:1100-1560):
- Entram só: sunrise-mod.toml, icon.png, Cargo.toml, Cargo.lock, build.rs,
  src/**.rs|.toml, assets/**, data/** e README*/LICENSE*/LICENCE*/COPYING*/NOTICE* na raiz.
- Ficam de fora .sunrise (SDK local/symlink), target, .git e qualquer outro arquivo.
- Layout plano (sem pasta do mod no topo), sem entradas de diretório, caminhos com '/'.
- Só deflate; modo 0644 em toda entrada (o leitor recusa mode & 0o111 e não-regulares).
- Recusa executáveis por extensão e por cabeçalho, symlinks, data/*/horizon/,
  native/, rust/, sunrise-native.json, horizon-mixin.toml e horizon-mod.toml.
- Confere o manifesto ([native] sunrise = 40 hex minúsculos, api = "0.2") e a
  dependência canônica do SDK no Cargo.toml; todo .json precisa parsear.
- assets/<ns>/ e data/<ns>/ só nos namespaces do mod (o id e os de `namespaces`); minecraft só em
  data/minecraft/tags/ e assets/minecraft/atlases/; c e neoforge só em tags (a cerca de
  how-to/content-mods.md, "Namespaces and limits").
- Texturas (.png) de no máximo 512x512 (regra do projeto; maiores são descartadas sem aviso),
  menos as de assets/<ns>/textures/particle/, que entram em qualquer tamanho.
  `--max-textura N` sobe o limite para um mod cujos assets não podem ser mudados (texturas de
  item vão para o atlas, que aceita até 32768 por lado; as de entidade continuam no limite).
- `--incluir PASTA` (pode repetir) leva uma pasta da raiz como fonte: arquivos que o código lê
  com `include_str!`/`include_bytes!` (o Starling aceita qualquer arquivo de fonte no pacote desde
  25/11; builds anteriores recusam). Esses arquivos não são lidos pelo jogo, então o JSON deles
  não precisa parsear (podem ter comentários, como os packs do TaCZ).
"""
import json
import re
import sys
import tomllib
import zipfile
from pathlib import Path

SKIP_DIRS = {".git", "target", ".sunrise"}
EXTRA_DIRS: set = set()
ROOT_FILES = {"sunrise-mod.toml", "icon.png", "Cargo.toml", "Cargo.lock", "build.rs"}
DOC_PREFIXES = ("README", "LICENSE", "LICENCE", "COPYING", "NOTICE")
EXEC_EXT = {"exe", "dll", "so", "dylib", "class", "jar", "com", "bat", "cmd", "ps1", "wasm"}
EXEC_MAGIC = (b"\x7fELF", b"\0asm", b"\xfe\xed\xfa\xce", b"\xce\xfa\xed\xfe", b"\xfe\xed\xfa\xcf",
              b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xbe\xba\xfe\xca")
SDK_DEP = 'sunrise-mod-api = { path = ".sunrise/sdk/api/crates/sunrise-mod-api" }'
FIXED_DATE = (2026, 1, 1, 0, 0, 0)
MAX_TEXTURA = 512


def wanted(rel: str) -> bool:
    parts = rel.split("/")
    if parts[0] in SKIP_DIRS:
        return False
    if rel in ROOT_FILES:
        return True
    if len(parts) == 1:
        return rel.startswith(DOC_PREFIXES)
    if parts[0] == "src":
        return rel.endswith((".rs", ".toml"))
    if parts[0] in EXTRA_DIRS:
        return True
    return parts[0] in ("assets", "data")


def walk(root: Path):
    """Arquivos relativos, sem descer em SKIP_DIRS (nem seguir o symlink do SDK)."""
    out = []
    stack = [root]
    while stack:
        d = stack.pop()
        for p in d.iterdir():
            rel = p.relative_to(root).as_posix()
            if p.is_symlink():
                if rel.split("/")[0] in SKIP_DIRS:
                    continue
                out.append(rel)  # recusado depois, se for escolhido
            elif p.is_dir():
                if p.name in SKIP_DIRS and d == root:
                    continue
                if p.name in (".git", "target"):
                    continue
                stack.append(p)
            else:
                out.append(rel)
    return sorted(out)


def fail(msg: str) -> None:
    sys.exit(f"ERRO: {msg}")


def check_manifest(mod: Path) -> dict:
    if (mod / "horizon-mod.toml").exists():
        fail("horizon-mod.toml presente: este é um projeto .hmod (use sunrise-mod.toml)")
    path = mod / "sunrise-mod.toml"
    if not path.is_file():
        fail(f"{mod} não tem sunrise-mod.toml")
    man = tomllib.loads(path.read_text())
    # Opcional: sem o campo, o Starling 12.05 usa a linha atual ("0.2"); com ele, tem de ser essa.
    if "api" in man and man["api"] != "0.2":
        fail(f'api deve ser "0.2" ou ficar de fora (achado {man.get("api")!r})')
    # O launcher compara `capabilities` com o que o código do mod usa: uma lista que não
    # bate (até a vazia) faz o Starling recusar o .smod. Na dúvida, deixe a linha de fora.
    if "capabilities" in man and not man["capabilities"]:
        fail("capabilities = [] faz o Starling recusar o mod: apague a linha (ele calcula sozinho)")
    native = man.get("native")
    if (mod / "Cargo.toml").is_file():
        if not isinstance(native, dict):
            fail("mod com Cargo.toml precisa de [native]")
        pin = native.get("sunrise", "")
        if not re.fullmatch(r"[0-9a-f]{40}", pin):
            fail(f"[native] sunrise precisa de 40 hex minúsculos (achado {pin!r})")
        if "horizon" in native:
            fail("[native] horizon= é da base antiga; use sunrise=")
        cargo = (mod / "Cargo.toml").read_text()
        if SDK_DEP not in cargo:
            fail(f"Cargo.toml precisa da dependência canônica (E_SDK_SOURCE):\n  {SDK_DEP}")
        if "horizon-mod-api" in cargo:
            fail("Cargo.toml ainda cita horizon-mod-api")
    return man


def check_entry(mod: Path, rel: str) -> None:
    p = mod / rel
    parts = rel.split("/")
    if "\\" in rel or ":" in rel or any(x in ("", ".", "..") for x in parts):
        fail(f"{rel}: caminho inválido")
    if p.is_symlink() or not p.is_file():
        fail(f"{rel}: não é arquivo regular (symlink?)")
    if p.stat().st_mode & 0o111:
        print(f"  aviso: {rel} tem bit de execução no disco; vai como 0644")
    ext = rel.rsplit("/", 1)[-1].rpartition(".")[2].lower() if "." in parts[-1] else ""
    if ext in EXEC_EXT:
        fail(f"{rel}: extensão executável")
    head = p.read_bytes()[:4]
    if head.startswith(EXEC_MAGIC) or head.startswith(b"MZ") or (head.startswith(b"#!") and head[2:3] != b"["):
        fail(f"{rel}: cabeçalho de executável")
    # Depois de assets/ ou data/, o Starling só aceita caracteres de resource location.
    if parts[0] in ("assets", "data") and not all(re.fullmatch(r"[a-z0-9_.\-]+", x) for x in parts[1:]):
        fail(f"{rel}: depois de assets/ ou data/ os nomes só podem ter a-z, 0-9, _ . - (sem maiúsculas)")
    if len(parts) >= 3 and parts[0] == "data" and parts[2] == "horizon":
        fail(f"{rel}: pasta data/<ns>/horizon/ é da base antiga (use sunrise/)")
    if rel.endswith(".png"):
        cab = p.read_bytes()[:24]
        if cab[:8] != b"\x89PNG\r\n\x1a\n" or cab[12:16] != b"IHDR":
            fail(f"{rel}: não é um PNG válido")
        w, h = int.from_bytes(cab[16:20], "big"), int.from_bytes(cab[20:24], "big")
        # Texturas de partícula entram em qualquer tamanho (o atlas de partículas e o da interface
        # aceitam; sunrise-client-render/src/hud/atlas_pack.rs).
        particula = len(parts) >= 4 and parts[2] == "textures" and parts[3] == "particle"
        if not particula and (w > MAX_TEXTURA or h > MAX_TEXTURA):
            fail(f"{rel}: textura {w}x{h}; o máximo é {MAX_TEXTURA}x{MAX_TEXTURA}")
    if rel.endswith(".json") and parts[0] in ("assets", "data"):
        try:
            # utf-8-sig: o Starling ignora o BOM no início (sunrise-assets/src/blockstate.rs, model.rs,
            # item_model.rs; sunrise-game-data/src/lang.rs).
            json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, UnicodeDecodeError) as e:
            fail(f"{rel}: JSON inválido ({e})")


def check_namespaces(man: dict, chosen: list) -> None:
    """A cerca de namespaces do Starling: o leitor recusa o pacote inteiro se um arquivo cair fora."""
    own = {man.get("id")} | set(man.get("namespaces", []))
    for rel in chosen:
        parts = rel.split("/")
        if parts[0] not in ("assets", "data") or len(parts) < 3:
            continue
        ns = parts[1]
        if ns in own:
            continue
        if parts[0] == "data" and ns in ("minecraft", "c", "neoforge") and parts[2] == "tags":
            continue
        if parts[0] == "assets" and ns == "minecraft" and parts[2] == "atlases":
            continue
        if parts[0] == "data" and ns == "sunrise" and parts[2] == "tags":
            continue
        fail(f"{rel}: namespace '{ns}' não é do mod; declare em sunrise-mod.toml: namespaces = [\"{ns}\"]")


def main() -> None:
    global MAX_TEXTURA
    args = sys.argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return
    if "--max-textura" in args:
        k = args.index("--max-textura")
        try:
            MAX_TEXTURA = int(args[k + 1])
        except (IndexError, ValueError):
            sys.exit("--max-textura precisa de um número (ex.: --max-textura 1024)")
        del args[k:k + 2]
    while "--incluir" in args:
        k = args.index("--incluir")
        if k + 1 >= len(args):
            sys.exit("--incluir precisa de uma pasta da raiz do mod (ex.: --incluir pack)")
        nome = args[k + 1].strip("/")
        if "/" in nome or nome in SKIP_DIRS or nome in ("src", "assets", "data", "native", "rust"):
            sys.exit(f"--incluir {nome}: precisa ser uma pasta da raiz que não seja src, assets, data, native, rust nem {sorted(SKIP_DIRS)}")
        EXTRA_DIRS.add(nome)
        del args[k:k + 2]
    if len(args) < 1:
        sys.exit(__doc__)
    mod = Path(args[0]).resolve()
    man = check_manifest(mod)
    out = Path(args[1]).resolve() if len(args) > 1 else mod.parent / f"{mod.name}.smod"
    for bad in ("native", "rust", "sunrise-native.json", "horizon-mixin.toml"):
        if (mod / bad).exists():
            fail(f"{bad}: caminho de entrada antigo, recusado pelo leitor")
    files = walk(mod)
    chosen = [f for f in files if wanted(f)]
    for rel in chosen:
        check_entry(mod, rel)
    check_namespaces(man, chosen)
    tmp = out.with_suffix(out.suffix + ".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in chosen:
            info = zipfile.ZipInfo(rel, date_time=FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # Unix, para o modo valer
            info.external_attr = (0o100644 << 16)
            z.writestr(info, (mod / rel).read_bytes())
    # Verificação do que foi gravado.
    with zipfile.ZipFile(tmp) as z:
        names = z.namelist()
        assert len(names) == len(set(names)) == len(chosen)
        for i in z.infolist():
            assert not i.is_dir() and i.compress_type in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
            assert (i.external_attr >> 16) & 0o111 == 0
            assert not any(n.split("/")[0] in SKIP_DIRS for n in [i.filename])
        assert z.testzip() is None
    tmp.replace(out)
    left_out = [f for f in files if f not in chosen]
    print(f"{out}  ({len(chosen)} arquivos, {out.stat().st_size // 1024} KiB) "
          f"id={man.get('id')} version={man.get('version')} sunrise={man.get('native', {}).get('sunrise', '-')}")
    for f in left_out:
        print(f"  fora do pacote: {f}")


if __name__ == "__main__":
    main()
