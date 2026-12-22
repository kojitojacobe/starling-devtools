"""Shaderpack inteiro dentro do starmod (`assets/shaderpack/`) e core shaders do Minecraft.

O pack (formato Iris/OptiFine, GLSL) vai embutido no `.smod`. Ao abrir o jogo, o mod o copia para
`shaderpacks/native-<mod>`; com esse nome, desligar o mod na aba Mods pausa o pack. O jogador
escolhe o pack uma vez em Options > Sunrise Settings > Shaders.
"""
from __future__ import annotations

import hashlib
import json
import re

from ..validation.common import diagnostic

PASTA = "assets/shaderpack/"
CAMINHO_RE = re.compile(r"^[A-Za-z0-9_.\-/]+$")
# Os únicos core shaders que o Starling lê de pacotes (os outros ele desenha com código próprio).
CORE = {"sky": ("vsh", "fsh"), "stars": ("vsh", "fsh"), "clouds": ("vsh", "fsh"), "text": ("vsh", "fsh"),
        "rendertype_lines": ("vsh", "fsh"), "lightmap": ("fsh",)}


def compile_pack(files: dict, ns: str, generated: dict, errors: list, warnings: list) -> list[tuple[str, str]]:
    """Devolve [(caminho no pack, caminho no .smod)]; vazio sem pack."""
    dentro = {p.removeprefix(PASTA): d for p, d in sorted(files.items()) if p.startswith(PASTA)}
    if not dentro:
        return []
    if not any(p.startswith("shaders/") and p.endswith((".fsh", ".csh")) for p in dentro):
        errors.append(diagnostic(PASTA, "o shaderpack precisa da pasta shaders/ com os programas "
                                        "(ex.: assets/shaderpack/shaders/final.fsh)"))
    pares = []
    for caminho, dados in dentro.items():
        if not CAMINHO_RE.fullmatch(caminho):
            errors.append(diagnostic(PASTA + caminho, "nomes do shaderpack só podem ter letras, números, _, . e -"))
            continue
        # O .smod só aceita minúsculas; o nome original (lang/en_US.lang) volta na instalação.
        guardado = f"assets/{ns}/shaderpack/{caminho.lower()}"
        generated[guardado] = dados
        pares.append((caminho, guardado))
    # A mesma ordem de reserva do Iris; o Starling não desenha o terreno sem um deles.
    if not any(re.fullmatch(r"shaders/(world-?\d+/)?gbuffers_(terrain|terrain_solid|textured_lit|textured|basic)\.fsh", c)
               for c in dentro):
        warnings.append(diagnostic(PASTA, "o shaderpack não tem gbuffers_terrain, _textured_lit, _textured nem _basic; "
                                          "no Starling o terreno ficaria invisível"))
    _chaves_sem_teste(dentro, warnings)
    return pares


def _chaves_sem_teste(dentro: dict, warnings: list) -> None:
    """O Starling só reconhece uma opção liga/desliga que algum shader testa com #ifdef/#ifndef."""
    texto = "\n".join(d.decode("utf-8", "replace") for p, d in dentro.items()
                      if p.endswith((".fsh", ".vsh", ".gsh", ".csh", ".glsl")))
    props = dentro.get("shaders/shaders.properties", b"").decode("utf-8", "replace")
    for linha in re.findall(r"^\s*program\.[\w/.]+\.enabled\s*=\s*(.+)$", props, re.M):
        for nome in re.findall(r"[A-Za-z_]\w*", linha):
            if nome in ("true", "false") or not re.search(rf"^\s*(//)?\s*#define\s+{nome}\s*(//.*)?$", texto, re.M):
                continue
            if not re.search(rf"#\s*(ifdef|ifndef)\s+{nome}\b", texto):
                warnings.append(diagnostic(PASTA + "shaders/shaders.properties",
                                           f"a opção {nome} liga um programa, mas nenhum shader a testa com #ifdef "
                                           f"{nome}; no Starling ela ficaria sempre desligada"))


def compile_core(files: dict, generated: dict, errors: list, warnings: list) -> None:
    for path in sorted(p for p in files if p.startswith("assets/shaders/core/")):
        nome, _, ext = path.removeprefix("assets/shaders/core/").rpartition(".")
        if ext not in CORE.get(nome, ()):
            aceitos = ", ".join(f"{n}.{e}" for n, exts in CORE.items() for e in exts)
            errors.append(diagnostic(path, f"o Starling não lê este core shader; aceitos: {aceitos}"))
            continue
        texto = files[path].decode("utf-8", "replace")
        if "#version" not in texto or not re.search(r"\bvoid\s+main\s*\(", texto):
            errors.append(diagnostic(path, "um core shader precisa ser o arquivo inteiro, com #version e void main(); "
                                           "comece copiando o do Minecraft"))
            continue
        warnings.append(diagnostic(path, "troca um shader do Minecraft; se tiver erro, o jogo pode não abrir com o mod "
                                         "ligado (teste antes de publicar)"))
        generated[f"assets/minecraft/shaders/core/{nome}.{ext}"] = files[path]


def module_source(ns: str, pares: list, generated: dict) -> str:
    """`src/sm_pack.rs`: os arquivos do pack e a cópia para a pasta do jogo."""
    soma = hashlib.sha256()
    for caminho, guardado in pares:
        soma.update(caminho.encode() + b"\0" + generated[guardado] + b"\0")
    linhas = "\n".join(f"    ({json.dumps(c)}, include_bytes!({json.dumps('../' + g)}))," for c, g in pares)
    return f'''//! Gerado pelo compilador StarlingNative: o shaderpack de assets/shaderpack/.

use std::{{fs, io, path::Path}};

const PASTA: &str = "native-{ns}";
/// Guarda a versão instalada; também marca a pasta como criada por este mod.
const MARCA: &str = ".starlingnative-version";
const VERSAO: &str = "{soma.hexdigest()[:16]}";
const ARQUIVOS: &[(&str, &[u8])] = &[
{linhas}
];

/// Copia o pack para `shaderpacks/`, se ele não estiver lá ou se mudou.
pub fn instalar(jogo: &Path) {{
    let alvo = jogo.join("shaderpacks").join(PASTA);
    if let Err(erro) = copiar(&alvo) {{
        eprintln!("[{ns}] shaderpack não instalado em {{}}: {{erro}}", alvo.display());
    }}
}}

fn copiar(alvo: &Path) -> io::Result<()> {{
    let marca = alvo.join(MARCA);
    if let Ok(instalada) = fs::read_to_string(&marca) {{
        if instalada.trim() == VERSAO {{
            return Ok(());
        }}
        // Versão antiga deste mod. As opções do jogador ficam fora da pasta, em <pack>.txt.
        fs::remove_dir_all(alvo)?;
    }}
    for (caminho, dados) in ARQUIVOS {{
        let arquivo = alvo.join(caminho);
        if let Some(pasta) = arquivo.parent() {{
            fs::create_dir_all(pasta)?;
        }}
        fs::write(arquivo, dados)?;
    }}
    fs::write(marca, VERSAO)
}}
'''
