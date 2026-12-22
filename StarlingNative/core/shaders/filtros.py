"""Filtros de tela: `assets/shaders/<nome>.fsh` e/ou `<nome>.toml`.

Cada filtro vira `assets/<mod>/post_effect/<nome>.json`, o formato de efeito do Minecraft. Com
`levels`, vira também `<nome>/1.json`, `<nome>/2.json`...: o servidor só manda para o jogador o
*nome* dos filtros ligados, então cada força precisa ser um filtro próprio.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field

from ..validation.common import diagnostic, expect_keys, parse_toml
from . import glsl

NOME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
SAMPLER_RE = re.compile(r"^[A-Z][A-Za-z0-9]*Sampler$")
VALOR_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]*$")
TELA = "screen"
MAX_NIVEIS = 16
MAX_PASSES = 16
BLOCO_BYTES = 128  # limite do Starling para um bloco de valores
RESERVADOS = {"Strength", "InSampler", "DepthSampler", "TIME", "TEMPO", "texCoord", "fragColor", "OutSize", "InSize",
              "CameraBlockPos", "GlintAlpha", "CameraOffset", "GameTime", "ScreenSize", "MenuBlurRadius", "UseRgss"}


@dataclass
class Passe:
    fsh: str  # arquivo do starmod
    vsh: str | None
    destino: str  # nome do shader gerado, sem extensão
    entrada: str = TELA
    saida: str = TELA
    entradas: dict = field(default_factory=dict)  # sampler -> alvo
    valores: dict = field(default_factory=dict)
    bilinear: bool = False


def _numeros(v) -> list[float] | None:
    lista = v if isinstance(v, list) else [v]
    if not 1 <= len(lista) <= 4 or (isinstance(v, list) and len(v) < 2):
        return None
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for x in lista):
        return None
    return [float(x) for x in lista]


def _valores(tabela, onde: str, path: str, errors: list) -> dict:
    if not isinstance(tabela, dict):
        errors.append(diagnostic(path, f"{onde} precisa ser uma tabela"))
        return {}
    saida = {}
    for nome, v in tabela.items():
        numeros = _numeros(v)
        if not VALOR_RE.fullmatch(nome) or nome in RESERVADOS or nome.startswith(("gl", "Poly")):
            errors.append(diagnostic(path, f"{onde}: nome '{nome}' inválido ou reservado; use letras e números, ex.: Glow"))
        elif numeros is None:
            errors.append(diagnostic(path, f"{onde}.{nome} deve ser um número ou uma lista de 2 a 4 números"))
        else:
            saida[nome] = numeros
    return saida


def _tamanho(valores: list) -> int:
    n = 0
    for _, v in valores:
        alinhamento = {1: 4, 2: 8, 3: 16, 4: 16}[len(v)]
        n = (n + alinhamento - 1) // alinhamento * alinhamento + 4 * len(v)
    return n


def _uniforms(valores: list, forca: float) -> dict:
    lista = []
    for nome, v in valores:
        v = [forca] if nome == "Strength" else v
        lista.append({"name": nome, "type": glsl.TIPOS[len(v)], "value": v[0] if len(v) == 1 else v})
    return {"FilterConfig": lista}


def _copia(origem: str, destino: str) -> dict:
    return {"vertex_shader": "minecraft:core/screenquad", "fragment_shader": "minecraft:post/blit",
            "inputs": [{"sampler_name": "In", "target": origem}], "output": destino,
            "uniforms": {"BlitConfig": [{"name": "ColorModulate", "type": "vec4", "value": [1.0, 1.0, 1.0, 1.0]}]}}


def _alvo(nome: str) -> str:
    return "minecraft:main" if nome == TELA else nome


class Filtro:
    def __init__(self, nome: str, ns: str, files: dict, fontes: dict, includes: dict, errors: list):
        self.nome, self.ns, self.files, self.fontes, self.includes, self.errors = (
            nome, ns, files, fontes, includes, errors)
        self.path = f"assets/shaders/{nome}.toml"
        self.niveis = 0
        self.valores: dict = {}
        self.texturas: dict = {}  # sampler -> (id, largura, altura)
        self.alvos: dict = {}
        self.passes: list[Passe] = []
        self.usados: set[str] = set()

    def falha(self, mensagem: str, path: str | None = None) -> None:
        self.errors.append(diagnostic(path or self.path, mensagem))

    # ---- leitura
    def ler(self) -> None:
        proprio = f"assets/shaders/{self.nome}.fsh"
        vsh = f"assets/shaders/{self.nome}.vsh"
        cfg = parse_toml(self.files[self.path], self.path, self.errors) if self.path in self.files else {}
        expect_keys(cfg, {"levels", "bilinear", "values", "textures", "targets", "passes"}, self.path, self.errors)
        niveis = cfg.get("levels", 0)
        if "levels" in cfg and (isinstance(niveis, bool) or not isinstance(niveis, int) or not 2 <= niveis <= MAX_NIVEIS):
            self.falha(f"levels deve ser um inteiro de 2 a {MAX_NIVEIS}")
            niveis = 0
        self.niveis = niveis
        self.valores = _valores(cfg.get("values", {}), "[values]", self.path, self.errors)
        self._texturas(cfg.get("textures", {}))
        self._alvos(cfg.get("targets", {}))
        bilinear = self._bool(cfg, "bilinear", "bilinear")
        lista = cfg.get("passes")
        if lista is None:
            if proprio not in self.fontes:
                self.falha(f"falta o shader: crie {proprio} ou descreva os [[passes]]")
                return
            self.passes = [Passe(proprio, vsh if vsh in self.fontes else None, self.nome, bilinear=bilinear)]
            return
        if proprio in self.fontes or vsh in self.fontes:
            self.falha(f"com [[passes]], os shaders ficam em assets/shaders/passes/; tire {self.nome}.fsh/.vsh")
        if "bilinear" in cfg:
            self.falha("com [[passes]], escreva bilinear dentro de cada passe")
        if not isinstance(lista, list) or not lista or not all(isinstance(p, dict) for p in lista):
            self.falha("passes deve ser uma lista de tabelas [[passes]]")
            return
        if len(lista) > MAX_PASSES:
            self.falha(f"no máximo {MAX_PASSES} passes por filtro")
            return
        for i, p in enumerate(lista, 1):
            self._passe(i, p)
        if self.passes and not any(p.saida == TELA for p in self.passes):
            self.falha('nenhum passe escreve na tela; o último precisa de output = "screen"')

    def _bool(self, tabela: dict, chave: str, onde: str) -> bool:
        v = tabela.get(chave, False)
        if not isinstance(v, bool):
            self.falha(f"{onde} deve ser true ou false")
            return False
        return v

    def _texturas(self, tabela) -> None:
        if not isinstance(tabela, dict):
            self.falha("[textures] precisa ser uma tabela")
            return
        for sampler, png in tabela.items():
            if not SAMPLER_RE.fullmatch(sampler) or sampler in RESERVADOS:
                self.falha(f"[textures]: nome '{sampler}' inválido; comece com maiúscula e termine em Sampler, ex.: NoiseSampler")
            elif not isinstance(png, str) or not png.startswith("assets/textures/effect/") or not png.endswith(".png"):
                self.falha(f"[textures].{sampler} deve ser um PNG de assets/textures/effect/")
            elif png not in self.files:
                self.falha(f"[textures].{sampler} aponta para arquivo inexistente: {png}")
            elif len(self.files[png]) >= 24:
                d = self.files[png]
                local = png.removeprefix("assets/textures/effect/").removesuffix(".png")
                self.texturas[sampler] = (f"{self.ns}:{local}", int.from_bytes(d[16:20], "big"),
                                          int.from_bytes(d[20:24], "big"))

    def _alvos(self, tabela) -> None:
        if not isinstance(tabela, dict):
            self.falha("[targets] precisa ser uma tabela")
            return
        for nome, t in tabela.items():
            if not NOME_RE.fullmatch(nome) or nome in (TELA, "main") or nome.startswith("swap"):
                self.falha(f"[targets]: nome '{nome}' inválido ou reservado; use letras minúsculas, números e underscore")
                continue
            if not isinstance(t, dict):
                self.falha(f"[targets.{nome}] precisa ser uma tabela")
                continue
            expect_keys(t, {"width", "height", "persistent"}, f"{self.path} [targets.{nome}]", self.errors)
            alvo = {}
            for lado in ("width", "height"):
                if lado in t:
                    v = t[lado]
                    if isinstance(v, bool) or not isinstance(v, int) or not 1 <= v <= 4096:
                        self.falha(f"[targets.{nome}].{lado} deve ser um inteiro de 1 a 4096")
                    else:
                        alvo[lado] = v
            if self._bool(t, "persistent", f"[targets.{nome}].persistent"):
                alvo["persistent"] = True
            self.alvos[nome] = alvo

    def _confere_alvo(self, v, onde: str) -> str | None:
        if v == TELA or (isinstance(v, str) and v in self.alvos):
            return v
        self.falha(f"{onde}: '{v}' não existe; valores: {', '.join([TELA, *self.alvos])}")
        return None

    def _passe(self, i: int, p: dict) -> None:
        onde = f"[[passes]] #{i}"
        expect_keys(p, {"shader", "input", "output", "inputs", "values", "bilinear"}, f"{self.path} {onde}", self.errors)
        shader = p.get("shader")
        fsh = f"assets/shaders/passes/{shader}.fsh"
        if not isinstance(shader, str) or fsh not in self.fontes:
            tem = sorted(k.split("/")[-1][:-4] for k in self.fontes
                         if k.startswith("assets/shaders/passes/") and k.endswith(".fsh"))
            self.falha(f"{onde}: shader '{shader}' não existe em assets/shaders/passes/ (shaders: {', '.join(tem) or 'nenhum'})")
            return
        self.usados.add(fsh)
        vsh = f"assets/shaders/passes/{shader}.vsh"
        if vsh in self.fontes:
            self.usados.add(vsh)
        entrada = self._confere_alvo(p.get("input", TELA), f"{onde}.input")
        saida = self._confere_alvo(p.get("output", TELA), f"{onde}.output")
        entradas = {}
        extras = p.get("inputs", {})
        if not isinstance(extras, dict):
            self.falha(f"{onde}.inputs precisa ser uma tabela")
            extras = {}
        for sampler, alvo in extras.items():
            if not SAMPLER_RE.fullmatch(sampler) or sampler in RESERVADOS or sampler in self.texturas:
                self.falha(f"{onde}.inputs: nome '{sampler}' inválido ou repetido; comece com maiúscula e termine em Sampler")
            elif self._confere_alvo(alvo, f"{onde}.inputs.{sampler}"):
                entradas[sampler] = alvo
        if entrada is None or saida is None:
            return
        for lido in [entrada, *entradas.values()]:
            antes = any(a.saida == lido for a in self.passes)
            if lido != TELA and not antes and not self.alvos[lido].get("persistent"):
                self.falha(f"{onde} lê '{lido}' antes de algum passe escrever nele")
        self.passes.append(Passe(fsh, vsh if vsh in self.fontes else None, f"passes/{self.nome}_{i}", entrada, saida,
                                 entradas, _valores(p.get("values", {}), f"{onde}.values", self.path, self.errors),
                                 self._bool(p, "bilinear", f"{onde}.bilinear")))

    # ---- geração
    def gerar(self, generated: dict) -> bool:
        feitos, usados, tem_forca = [], set(), False
        for p in self.passes:
            r = self._estagios(p, generated)
            if r is None:
                return False
            feitos.append(r)
            usados |= r[2]
            tem_forca |= any(n == "Strength" for n, _ in r[1])
        for nome in [*self.valores, *self.texturas]:
            if nome not in usados:
                self.falha(f"'{nome}' está no arquivo, mas nenhum shader do filtro usa")
        if self.niveis and not tem_forca:
            self.falha("com levels, o shader precisa usar Strength (a força, de 0 a 1)")
        base = f"assets/{self.ns}/post_effect/{self.nome}"
        generated[base + ".json"] = self._json(feitos, 1.0)
        for i in range(1, self.niveis):
            generated[f"{base}/{i}.json"] = self._json(feitos, round(i / self.niveis, 6))
        return True

    def _estagios(self, p: Passe, generated: dict):
        """Escreve os shaders do passe e devolve (entradas do JSON, valores, nomes usados)."""
        linhas, codigo, ok = {}, {}, True
        for estagio, path in (("frag", p.fsh), ("vert", p.vsh)):
            if path is None:
                continue
            linhas[estagio], erros = glsl.expandir(path, self.fontes[path], self.includes)
            for arquivo, n, mensagem in erros:
                self.falha(mensagem, f"{arquivo}:{n}")
                ok = False
            codigo[estagio] = glsl.sem_comentarios("\n".join(t for _, _, t in linhas[estagio]))
            if not re.search(r"\bvoid\s+main\s*\(", codigo[estagio]):
                self.falha("o filtro precisa de 'void main()', que escreve a cor em fragColor" if estagio == "frag"
                          else "o vertex shader precisa de 'void main()'; comece com fullscreen();", path)
                ok = False
        if not ok:
            return None
        tudo = "\n".join(codigo.values())
        frag = codigo["frag"]
        if "#version" in frag and "InSampler" not in frag and not p.entradas:
            self.falha("com #version próprio, declare 'uniform sampler2D InSampler;' (a imagem do jogo)", p.fsh)
            return None
        entradas = [{"sampler_name": "In", "target": _alvo(p.entrada)}]
        samplers = ["InSampler"]
        if glsl.usa(frag, "DepthSampler") or glsl.usa_cena(frag):
            entradas.append({"sampler_name": "Depth", "target": "minecraft:main", "use_depth_buffer": True})
            samplers.append("DepthSampler")
        for sampler, alvo in p.entradas.items():
            if glsl.usa(frag, sampler):
                entradas.append({"sampler_name": sampler.removesuffix("Sampler"), "target": _alvo(alvo)})
                samplers.append(sampler)
            else:
                self.falha(f"{sampler} está em inputs, mas o shader não usa", p.fsh)
        for sampler, (local, w, h) in self.texturas.items():
            if glsl.usa(frag, sampler):
                entradas.append({"sampler_name": sampler.removesuffix("Sampler"), "location": local,
                                 "width": w, "height": h})
                samplers.append(sampler)
        if p.bilinear:
            for e in entradas:
                if not e.get("use_depth_buffer"):
                    e["bilinear"] = True
        for nome in p.valores:
            if not glsl.usa(tudo, nome):
                self.falha(f"'{nome}' está em values, mas o shader não usa", p.fsh)
        valores = [("Strength", [1.0])] if glsl.usa(tudo, "Strength") else []
        valores += [(n, v) for n, v in {**self.valores, **p.valores}.items() if glsl.usa(tudo, n)]
        if _tamanho(valores) > BLOCO_BYTES:
            self.falha(f"os valores do shader passam de {BLOCO_BYTES} bytes (cabem uns 30 números)")
        for estagio, ext in (("frag", "fsh"), ("vert", "vsh")):
            path = p.fsh if estagio == "frag" else p.vsh
            if path is None:
                continue
            cab = ""
            if not re.search(r"^\s*#\s*version\b", codigo[estagio], re.M):
                cab = (glsl.cabecalho_fragmento(codigo[estagio], samplers, valores) if estagio == "frag"
                       else glsl.cabecalho_vertice(codigo[estagio], valores))
            for arquivo, n, mensagem in glsl.conferir(cab, linhas[estagio], estagio):
                self.falha(f"erro no GLSL: {mensagem}", f"{arquivo}:{n}")
            generated[f"assets/{self.ns}/shaders/post/{p.destino}.{ext}"] = (
                cab + glsl.com_namespace(self.fontes[path], self.ns)).encode()
        return entradas, valores, set(samplers) | {n for n, _ in valores}

    def _json(self, feitos: list, forca: float) -> bytes:
        alvos = {n: dict(t) for n, t in self.alvos.items()}
        passes = []
        for p, (entradas, valores, _) in zip(self.passes, feitos):
            saida = _alvo(p.saida)
            # Um passe não pode ler e escrever o mesmo alvo: escreve num provisório e copia.
            troca = any(e.get("target") == saida and not e.get("use_depth_buffer") for e in entradas)
            provisorio = "swap" if p.saida == TELA else f"swap_{p.saida}"
            passe = {"vertex_shader": f"{self.ns}:post/{p.destino}" if p.vsh else "minecraft:core/screenquad",
                     "fragment_shader": f"{self.ns}:post/{p.destino}", "inputs": entradas,
                     "output": provisorio if troca else saida}
            if valores:
                passe["uniforms"] = _uniforms(valores, forca)
            passes.append(passe)
            if troca:
                # Do tamanho do alvo: em tela cheia, gastaria GPU à toa.
                tamanho = {k: v for k, v in self.alvos.get(p.saida, {}).items() if k != "persistent"}
                alvos.setdefault(provisorio, tamanho)
                passes.append(_copia(provisorio, saida))
        return (json.dumps({"targets": alvos, "passes": passes}, indent=2) + "\n").encode()
