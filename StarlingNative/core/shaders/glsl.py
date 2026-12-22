"""O GLSL dos filtros: cabeçalho automático, `#include` e conferência na compilação.

O cabeçalho só declara o que o shader usa. A conferência usa o `glslangValidator`, se ele
estiver instalado; sem ele, um erro de GLSL só aparece no log do jogo.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

INCLUDE_RE = re.compile(r'^[ \t]*#[ \t]*(?:include|moj_import)[ \t]*(<[^>\n]*>|"[^"\n]*")[^\n]*$', re.M)
NOME_INCLUDE_RE = re.compile(r"^[a-z0-9_]+(?:/[a-z0-9_]+)*\.glsl$")

VERSAO = "#version 330\n#extension GL_ARB_separate_shader_objects : require\n\n"

GLOBALS = """layout(std140) uniform Globals {
    ivec3 CameraBlockPos;
    float GlintAlpha;
    vec3 CameraOffset;
    float GameTime;
    vec2 ScreenSize;
    int MenuBlurRadius;
    int UseRgss;
};
"""
# O bloco que o Starling preenche para qualquer filtro que o declare (mesmos nomes e ordem).
MUNDO = """layout(std140) uniform PolyGlobals {
    mat4 PolyProjMat;
    mat4 PolyModelViewMat;
    float PolySunAngle;
    float PolyDayTime;
    float PolyDeltaTime;
    ivec3 PolyPlayerBlockPos;
    vec3 PolyPlayerOffset;
};
"""
# Profundidade do Minecraft 26.3: 1 encostado na câmera, 0 no céu.
CENA = """vec3 scenePosition(vec2 uv) {
    float d = max(texture(DepthSampler, uv).r, 1.0e-6);
    vec4 v = inverse(PolyProjMat) * vec4(uv * 2.0 - 1.0, d, 1.0);
    return (inverse(PolyModelViewMat) * vec4(v.xyz / v.w, 1.0)).xyz;
}
float sceneDistance(vec2 uv) {
    float d = max(texture(DepthSampler, uv).r, 1.0e-6);
    vec4 v = inverse(PolyProjMat) * vec4(uv * 2.0 - 1.0, d, 1.0);
    return length(v.xyz / v.w);
}
"""
TELA_CHEIA = """void fullscreen() {
    vec2 uv = vec2((gl_VertexIndex << 1) & 2, gl_VertexIndex & 2);
    gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0);
    texCoord = uv;
}
"""
TIPOS = {1: "float", 2: "vec2", 3: "vec3", 4: "vec4"}


def sem_comentarios(src: str) -> str:
    """Troca comentários por espaços, sem mudar o número das linhas."""
    return re.sub(r"//[^\n]*|/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m[0]), src, flags=re.S)


def usa(codigo: str, nome: str) -> bool:
    return re.search(rf"\b{re.escape(nome)}\b", codigo) is not None


def expandir(path: str, src: str, includes: dict[str, str], pilha: tuple = ()) -> tuple[list, list]:
    """Cola os `#include <arquivo.glsl>`. Devolve ([(arquivo, linha, texto)], [(arquivo, linha, erro)])."""
    linhas, erros = [], []
    limpo = sem_comentarios(src).split("\n")
    for n, texto in enumerate(src.split("\n"), 1):
        m = INCLUDE_RE.match(limpo[n - 1])
        if not m:
            linhas.append((path, n, texto))
            continue
        alvo = m[1][1:-1]
        if m[1][0] == '"':
            erros.append((path, n, "escreva o include entre < >, ex.: #include <cores.glsl>"))
        elif alvo.startswith("minecraft:"):
            linhas.append((path, n, texto))
        elif alvo not in includes:
            tem = ", ".join(sorted(includes)) or "nenhum"
            erros.append((path, n, f"include '{alvo}' não existe em assets/shaders/include/ (arquivos: {tem})"))
        elif alvo in pilha:
            erros.append((path, n, f"include '{alvo}' inclui a si mesmo"))
        else:
            dentro, mais = expandir(f"assets/shaders/include/{alvo}", includes[alvo], includes, pilha + (alvo,))
            linhas += dentro
            erros += mais
    return linhas, erros


def com_namespace(src: str, ns: str) -> str:
    """`#include <cores.glsl>` -> `#include <mod:cores.glsl>`, como o Starling procura."""
    limpo, partes, fim = sem_comentarios(src), [], 0
    for m in INCLUDE_RE.finditer(limpo):
        alvo = m[1][1:-1]
        if ":" not in alvo:
            partes += [src[fim:m.start()], f"#include <{ns}:{alvo}>"]
            fim = m.end()
    return "".join(partes) + src[fim:]


def _bloco(valores: list[tuple[str, list[float]]]) -> str:
    if not valores:
        return ""
    return ("layout(std140) uniform FilterConfig {\n"
            + "".join(f"    {TIPOS[len(v)]} {n};\n" for n, v in valores) + "};\n")


def _tempo(codigo: str) -> str:
    # TEMPO é o nome da 1.3.0; continua valendo.
    return "".join(f"#define {n} (GameTime * 1200.0)\n" for n in ("TIME", "TEMPO")
                   if usa(codigo, n) and not re.search(rf"#\s*define\s+{n}\b", codigo))


def cabecalho_fragmento(codigo: str, samplers: list[str], valores: list) -> str:
    partes = [VERSAO]
    partes += [f"uniform sampler2D {s};\n" for s in samplers]
    partes.append("layout(location = 0) in vec2 texCoord;\nlayout(location = 0) out vec4 fragColor;\n\n")
    tamanhos = [s.removesuffix("Sampler") + "Size" for s in samplers]
    if any(usa(codigo, t) for t in tamanhos + ["OutSize"]):
        partes.append("layout(std140) uniform SamplerInfo {\n    vec2 OutSize;\n"
                      + "".join(f"    vec2 {t};\n" for t in tamanhos) + "};\n")
    partes += [GLOBALS, _bloco(valores)]
    if usa_mundo(codigo):
        partes.append(MUNDO)
    if usa_cena(codigo):
        partes.append(CENA)
    return "".join(partes) + _tempo(codigo) + "\n"


def cabecalho_vertice(codigo: str, valores: list) -> str:
    return (VERSAO + "layout(location = 0) out vec2 texCoord;\n\n" + GLOBALS + _bloco(valores)
            + (MUNDO if usa_mundo(codigo) else "") + TELA_CHEIA + _tempo(codigo) + "\n")


def usa_cena(codigo: str) -> bool:
    return usa(codigo, "scenePosition") or usa(codigo, "sceneDistance")


def usa_mundo(codigo: str) -> bool:
    return usa_cena(codigo) or re.search(r"\bPoly(ProjMat|ModelViewMat|SunAngle|DayTime|DeltaTime|PlayerBlockPos"
                                         r"|PlayerOffset)\b", codigo) is not None


def conferir(cabecalho: str, linhas: list, estagio: str) -> list[tuple[str, int, str]]:
    """Erros do glslangValidator, já no arquivo e na linha do autor. Vazio sem o programa."""
    programa = shutil.which("glslangValidator")
    if not programa or any(INCLUDE_RE.match(t) for _, _, t in linhas):
        return []  # include do Minecraft: o texto dele não está aqui para conferir
    antes = cabecalho.count("\n")
    with tempfile.TemporaryDirectory() as tmp:
        fonte = Path(tmp) / f"x.{estagio}"
        fonte.write_text(cabecalho + "\n".join(t for _, _, t in linhas) + "\n", encoding="utf-8")
        try:
            r = subprocess.run([programa, "-V", "--auto-map-bindings", "--auto-map-locations",
                                "-o", str(Path(tmp) / "x.spv"), str(fonte)],
                               capture_output=True, text=True, timeout=20, cwd=tmp)
        except (OSError, subprocess.TimeoutExpired):
            return []
    if r.returncode == 0:
        return []
    erros = []
    for m in re.finditer(r"^ERROR: [^\n]*?:(\d+): ([^\n]*)$", r.stdout, re.M):
        i = int(m[1]) - antes - 1
        if "compilation terminated" in m[2]:
            continue
        arquivo, linha, _ = linhas[min(max(i, 0), len(linhas) - 1)]
        erros.append((arquivo, linha, m[2].strip()))
    if not erros:  # erro de ligação, sem linha
        resto = [t for t in r.stdout.splitlines() if t.startswith("ERROR")]
        if resto:
            erros.append((linhas[0][0], 1, resto[0].removeprefix("ERROR:").strip()))
    return erros[:5]
