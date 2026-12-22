"""Passa os filtros de um starmod pelo tradutor de GLSL do próprio Starling (naga).

Uso (na pasta do StarlingNative):  python3 testes/checar_shaders.py [addon.star ...]
Sem argumentos, usa o exemplo `filtros`. O `glslangValidator`, que o compilador usa, é mais
permissivo que o naga: só aqui se sabe se o jogo aceita o shader. Precisa do código do Starling em
modding/starling/ e de cargo; a 1ª vez compila o naga (1 a 2 min), depois leva segundos.

As funções de reescrita são lidas de `post_glsl.rs` na hora, para o teste seguir o Starling.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from checar_cargo import sdk  # noqa: E402
from core.compiler import compile_addon  # noqa: E402

PASTA = Path.home() / ".cache" / "starling-devtools" / "checar_shaders"
FUNCOES = ("is_ident", "blank_comments", "declarations", "rewrite", "wrap_main")
MAIN = r'''use naga::ShaderStage;
use naga::front::glsl::{Frontend, InterfaceLimits};
use naga::valid::{Capabilities, ValidationFlags, Validator};
use sunrise_glsl::{Expanded, Includes};

@FUNCOES@

fn passe(vert: &str, frag: &str) -> Result<(), String> {
    let nada = |_: &str| -> Result<Option<String>, String> { Ok(None) };
    let abrir = |texto: &str, nome: &str| -> Result<Expanded, String> {
        let inc = Includes { read: &nada, namespace: "minecraft", folder: "shaders/include/", once: &["moj_import"] };
        sunrise_glsl::expand_includes(texto, nome, "a:shaders/post/", &inc, None).map_err(|e| e.to_string())
    };
    let (mut vs, mut fs) = (abrir(vert, "vert")?, abrir(frag, "frag")?);
    let (mut blocos, mut nomes): (Vec<(String, u32)>, Vec<String>) = Default::default();
    for src in [vs.text(), fs.text()] {
        for (_, _, _, nome, sampler) in declarations(src, 64).map_err(|n| format!("{n} uniforms"))? {
            if sampler {
                if !nomes.contains(&nome) { nomes.push(nome); }
            } else if !blocos.iter().any(|(n, _)| *n == nome) {
                blocos.push((nome, blocos.len() as u32));
            }
        }
    }
    let primeiro = blocos.len() as u32;
    let samplers: Vec<(String, u32)> = nomes.into_iter().zip((primeiro..).step_by(2)).collect();
    rewrite(&mut vs, &blocos, &samplers);
    wrap_main(&mut vs)?;
    rewrite(&mut fs, &blocos, &samplers);
    for (estagio, mut codigo) in [(ShaderStage::Vertex, vs), (ShaderStage::Fragment, fs)] {
        codigo.wrap("#version 450\n", "");
        let codigo = sunrise_glsl::run_directives(&codigo, &[]).map_err(|e| e.to_string())?;
        let opcoes = sunrise_glsl::glsl_options(estagio, InterfaceLimits::WGPU_DEFAULT);
        let modulo = Frontend::default().parse(&opcoes, codigo.text())
            .map_err(|e| format!("{estagio:?}: {}", e.emit_to_string(codigo.text())))?;
        Validator::new(ValidationFlags::all(), Capabilities::empty()).validate(&modulo)
            .map_err(|e| format!("{estagio:?}: {}", e.emit_to_string(codigo.text())))?;
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut falhas = 0;
    for par in args.chunks(3) {
        let ler = |p: &str| std::fs::read_to_string(p).unwrap();
        match passe(&ler(&par[1]), &ler(&par[2])) {
            Ok(()) => println!("ok      {}", par[0]),
            Err(e) => { falhas += 1; println!("RECUSADO {}\n{e}", par[0]); }
        }
    }
    std::process::exit(i32::from(falhas > 0));
}
'''
TELA_CHEIA = """#version 330
layout(location = 0) out vec2 texCoord;
void main() {
    vec2 uv = vec2((gl_VertexIndex << 1) & 2, gl_VertexIndex & 2);
    gl_Position = vec4(uv * 2.0 - 1.0, 0.0, 1.0);
    texCoord = uv;
}
"""


def preparar() -> Path:
    crates = sdk() / "crates"
    fonte = (crates / "sunrise-client-render/src/post_glsl.rs").read_text(encoding="utf-8")
    funcoes = []
    for nome in FUNCOES:
        m = re.search(rf"^fn {nome}\(.*?^\}}", fonte, re.M | re.S)
        if not m:
            sys.exit(f"post_glsl.rs mudou: não achei a função {nome}")
        funcoes.append(m[0])
    (PASTA / "src").mkdir(parents=True, exist_ok=True)
    # O Starling usa um naga próprio, declarado no [patch] do workspace dele.
    remendos = ""
    for nome, tabela in tomllib.loads((sdk() / "Cargo.toml").read_text(encoding="utf-8")).get("patch", {}).get(
            "crates-io", {}).items():
        if nome == "naga":
            campos = {k: str((sdk() / v).resolve()) if k == "path" else v for k, v in tabela.items()}
            remendos = "\n[patch.crates-io]\nnaga = { " + ", ".join(
                f"{k} = {json.dumps(v)}" for k, v in campos.items()) + " }\n"
    (PASTA / "Cargo.toml").write_text(
        '[package]\nname = "checar_shaders"\nversion = "0.1.0"\nedition = "2024"\n\n[workspace]\n\n[dependencies]\n'
        'naga = { version = "=30.0.1", features = ["glsl-in"] }\n'
        f"sunrise-glsl = {{ path = {json.dumps(str(crates / 'sunrise-glsl'))} }}\n" + remendos, encoding="utf-8")
    (PASTA / "src/main.rs").write_text(MAIN.replace("@FUNCOES@", "\n\n".join(funcoes)), encoding="utf-8")
    subprocess.run(["cargo", "build", "--quiet"], cwd=PASTA, check=True)
    return PASTA / "target" / "debug" / "checar_shaders"


def passes(pacote: dict) -> list[tuple[str, str, str]]:
    """(nome, vertex, fragment) de cada passe próprio, com os includes do mod colados."""
    def shader(ident: str, ext: str) -> str:
        ns, nome = ident.split(":")
        texto = pacote[f"assets/{ns}/shaders/{nome}.{ext}"].decode()
        while m := re.search(r"^\s*#include <([a-z0-9_]+):([^>]+)>.*$", texto, re.M):
            texto = texto.replace(m[0], pacote[f"assets/{m[1]}/shaders/include/{m[2]}"].decode(), 1)
        return texto

    achados = {}
    for path, dados in pacote.items():
        if "/post_effect/" not in path:
            continue
        for p in json.loads(dados)["passes"]:
            if not p["fragment_shader"].startswith("minecraft:"):
                vert = p["vertex_shader"]
                achados[p["fragment_shader"]] = (
                    TELA_CHEIA if vert.startswith("minecraft:") else shader(vert, "vsh"),
                    shader(p["fragment_shader"], "fsh"))
    return [(n, v, f) for n, (v, f) in sorted(achados.items())]


def main() -> int:
    programa = preparar()
    falhas = 0
    for alvo in [Path(a) for a in sys.argv[1:]] or [RAIZ / "exemplos/filtros/filtros.star"]:
        info: dict = {}
        with tempfile.TemporaryDirectory() as tmp:
            compile_addon(alvo, Path(tmp) / "x.smod", info=info)
            args = []
            for i, (nome, vert, frag) in enumerate(passes(info["pacote"])):
                for ext, texto in (("vert", vert), ("frag", frag)):
                    (Path(tmp) / f"{i}.{ext}").write_text(texto, encoding="utf-8")
                args += [nome, f"{tmp}/{i}.vert", f"{tmp}/{i}.frag"]
            print(f"{alvo.name}: {len(args) // 3} shaders")
            falhas |= subprocess.run([programa, *args]).returncode
    return falhas


if __name__ == "__main__":
    sys.exit(main())
