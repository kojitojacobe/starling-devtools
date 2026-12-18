"""Filtros de tela: `assets/shaders/<nome>.fsh`.

Cada arquivo vira um efeito de pós-processamento do Minecraft (o mesmo tipo da visão do
creeper): o fragment shader vai para `assets/<mod>/shaders/post/<nome>.fsh` e o compilador
gera `assets/<mod>/post_effect/<nome>.json` com dois passes (o filtro e a cópia de volta para
a tela). O script liga e desliga com `jogador:add_post_effect("<nome>")`.

Sem `#version` no arquivo, o compilador põe o cabeçalho padrão: `InSampler` (a imagem do
jogo), `texCoord`, `fragColor`, o bloco `Globals` (com `GameTime` e `ScreenSize`) e `TEMPO`
(segundos, volta a 0 a cada 20 minutos). Se o shader usar `DepthSampler`, ele também recebe a
profundidade da cena.
"""
from __future__ import annotations

import json
import re
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..validation.common import diagnostic

PASTA = "assets/shaders/"
NOME_RE = re.compile(r"^[a-z0-9_]{1,64}$")

CABECALHO = """#version 330

uniform sampler2D InSampler;
{profundidade}
in vec2 texCoord;
out vec4 fragColor;

layout(std140) uniform Globals {{
    ivec3 CameraBlockPos;
    float GlintAlpha;
    vec3 CameraOffset;
    float GameTime;
    vec2 ScreenSize;
    int MenuBlurRadius;
    int UseRgss;
}};

#define TEMPO (GameTime * 1200.0)

"""


def _efeito(ns: str, nome: str, profundidade: bool) -> bytes:
    entradas = [{"sampler_name": "In", "target": "minecraft:main"}]
    if profundidade:
        entradas.append({"sampler_name": "Depth", "target": "minecraft:main", "use_depth_buffer": True})
    efeito = {
        "targets": {"swap": {}},
        "passes": [
            {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": f"{ns}:post/{nome}",
             "inputs": entradas, "output": "swap"},
            {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "minecraft:post/blit",
             "inputs": [{"sampler_name": "In", "target": "swap"}], "output": "minecraft:main",
             "uniforms": {"BlitConfig": [{"name": "ColorModulate", "type": "vec4", "value": [1.0, 1.0, 1.0, 1.0]}]}},
        ],
    }
    return (json.dumps(efeito, indent=2) + "\n").encode()


def compile_shaders(files: dict[str, bytes], ns: str, generated: dict[str, bytes],
                    errors: list[Diagnostic]) -> list[str]:
    """Gera os filtros e devolve os nomes, em ordem."""
    nomes = []
    for path in sorted(p for p in files if p.startswith(PASTA)):
        p = PurePosixPath(path)
        if p.suffix != ".fsh" or len(p.parts) != 3:
            errors.append(diagnostic(path, "assets/shaders/ só aceita filtros de tela .fsh, sem subpastas"))
            continue
        if not NOME_RE.fullmatch(p.stem):
            errors.append(diagnostic(path, "o nome do arquivo do filtro deve usar letras minúsculas, números e underscore"))
            continue
        try:
            fonte = files[path].decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(diagnostic(path, f"o filtro precisa estar em UTF-8: {exc}"))
            continue
        if not re.search(r"\bvoid\s+main\s*\(", fonte):
            errors.append(diagnostic(path, "o filtro precisa de 'void main()', que escreve a cor em fragColor"))
            continue
        profundidade = "DepthSampler" in fonte
        if "#version" not in fonte:
            cab = CABECALHO.format(profundidade="uniform sampler2D DepthSampler;" if profundidade else "")
            fonte = cab + fonte
        elif "InSampler" not in fonte:
            errors.append(diagnostic(path, "com #version próprio, declare 'uniform sampler2D InSampler;' (a imagem do jogo)"))
            continue
        generated[f"assets/{ns}/shaders/post/{p.stem}.fsh"] = fonte.encode()
        generated[f"assets/{ns}/post_effect/{p.stem}.json"] = _efeito(ns, p.stem, profundidade)
        nomes.append(p.stem)
    return nomes
