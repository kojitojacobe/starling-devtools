"""Menus com botões: a janela de diálogo do próprio jogo (`behavior/forms/<nome>.toml`).

    title = "Loja"
    text = "O que você quer?"      # opcional; :show_form("shop", "outro texto") troca na hora
    columns = 1                    # botões por linha
    exit_text = "Sair"             # opcional; o padrão é o "Cancelar" do jogo, no idioma do jogador

    [[inputs]]                     # opcional: campos que o jogador preenche
    id = "amount"
    type = "slider"                # text | toggle | choice | slider
    label = "Quantidade"
    min = 1
    max = 16

    [[buttons]]
    id = "buy"
    text = "Comprar"

    [screen]                       # opcional: a tela desenhada com um PNG seu, no lugar da janela do jogo
    texture = "assets/textures/gui/shop.png"
    size = [176, 83]               # o tamanho na tela; area = [x, y, l, a] diz que parte do PNG é o fundo
    title_at = [8, 6]
    text_at = [8, 60]
    slots = [[60, 14, 108, 19]]    # onde ficam os botões mostrados, na ordem
    button = [0, 166, 108, 19]     # os desenhos do botão no PNG
    button_hover = [0, 204, 108, 19]
    button_empty = [0, 185, 108, 19]
    items = [{ item = "ruby", at = [15, 47] }]

O script é `behavior/scripts/forms/<nome>.lua`, com `on_submit(player, button, values)`.

Como funciona: `:show_form()` roda `/dialog show @s {...}`. Cada botão roda um comando interno do
mod (`<mod>_form <nome> <botão> <campos...>`), que todo jogador pode usar; por isso o servidor só
aceita a resposta de quem está com aquele menu aberto e confere de novo cada valor. O caminho dos
cliques "custom" do jogo não serve aqui: o hook do Starling não os entrega de forma igual em todo lugar.
"""
from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from ..diagnostics import Diagnostic
from ..script.gerador.comum import rust_str
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
FORM_KEYS = {"title", "text", "columns", "exit_text", "inputs", "buttons", "screen"}
SCREEN_KEYS = {"texture", "size", "area", "title_at", "text_at", "color", "button_color", "slots", "button", "button_hover", "button_empty", "items"}
BUTTON_KEYS = {"id", "text", "tooltip", "width"}
INPUT_KEYS = {
    "text": {"initial", "max_length"},
    "toggle": {"initial"},
    "choice": {"options", "initial"},
    "slider": {"min", "max", "step", "initial"},
}
MAX_BUTTONS, MAX_INPUTS = 64, 16
MARCA = "@SN_BODY@"  # onde o runtime põe o texto


@dataclass
class Input:
    id: str
    type: str  # text | toggle | choice | slider
    label: str
    initial: object = None
    max_length: int = 32
    options: list = field(default_factory=list)
    min: float = 0
    max: float = 1
    step: float = 1


@dataclass
class Screen:
    texture: str
    size: list
    area: list
    title_at: list
    text_at: list
    color: int
    button_color: int
    slots: list
    sprites: list  # normal, com o ponteiro em cima, vazio
    items: list  # [(id, [x, y])]


@dataclass
class Form:
    name: str
    path: str
    title: str
    text: str = ""
    columns: int = 1
    exit_text: str = ""
    inputs: list = field(default_factory=list)
    buttons: list = field(default_factory=list)  # [(id, texto, dica, largura)]

    screen: object = None  # Screen: a tela própria

    @property
    def data(self) -> dict:
        """values.<id> no script: id -> (tipo,)."""
        return {i.id: ({"text": "string", "choice": "string", "toggle": "boolean", "slider": "number"}[i.type],)
                for i in self.inputs}

    def keys(self, typ: str) -> list[str]:
        return [k for k, (t,) in self.data.items() if t == typ]


def _numero(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _screen(path: str, raw, form: Form, textures: dict, namespace: str, errors: list[Diagnostic]) -> Screen | None:
    antes = len(errors)

    def falha(msg):
        errors.append(_diag(path, f"[screen]: {msg}"))

    if not isinstance(raw, dict):
        falha("deve ser uma tabela")
        return None
    _expect_keys(raw, SCREEN_KEYS, f"{path} [screen]", errors)

    def nums(k, n, padrao=None):
        v = raw.get(k, padrao)
        if not isinstance(v, list) or len(v) != n or not all(_numero(x) and abs(x) <= 4096 for x in v):
            falha(f"{k} deve ter {n} números")
            return [0] * n
        return v

    def cor(k, padrao):
        v = raw.get(k, padrao)
        if not isinstance(v, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", v):
            falha(f'{k} deve ser uma cor no formato "#RRGGBB"')
            return 0
        return 0xFF000000 | int(v[1:], 16)

    if raw.get("texture") not in textures:
        falha("texture deve ser um PNG de assets/textures/gui/ que exista")
    if form.inputs:
        falha("a tela própria só tem botões; tire os [[inputs]]")
    if not form.buttons:
        falha("a tela própria precisa de [[buttons]]")
    size = nums("size", 2)
    slots = raw.get("slots")
    if not isinstance(slots, list) or not 1 <= len(slots) <= 64 or not all(
            isinstance(s, list) and len(s) == 4 and all(map(_numero, s)) for s in slots):
        falha("slots é obrigatório: onde ficam os botões, cada um [x, y, largura, altura]")
        slots = []
    itens = []
    for x in raw.get("items", []) if isinstance(raw.get("items", []), list) else [None]:
        if not isinstance(x, dict) or set(x) != {"item", "at"} or not isinstance(x["item"], str) or not isinstance(
                x["at"], list) or len(x["at"]) != 2 or not all(map(_numero, x["at"])):
            falha('items é uma lista de { item = "id", at = [x, y] }')
            continue
        itens.append((x["item"] if ":" in x["item"] else f"{namespace}:{x['item']}", x["at"]))
    tela = Screen(textures.get(raw.get("texture"), ("",))[0], size, nums("area", 4, [0, 0, *size]), nums("title_at", 2, [8, 6]),
                  nums("text_at", 2, [8, 18]), cor("color", "#404040"), cor("button_color", "#FFFFFF"), slots,
                  [nums(k, 4) for k in ("button", "button_hover", "button_empty")], itens)
    return tela if len(errors) == antes else None


def compile_form(path: str, data: bytes, errors: list[Diagnostic], textures: dict | None = None,
                 namespace: str = "minecraft") -> Form | None:
    antes = len(errors)
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo do menu usa letras minúsculas, números e underscore, "
                                  "começa com letra e tem até 32 caracteres"))
        return None
    raw = _parse_toml(data, path, errors)
    if not raw:
        if len(errors) == antes:
            errors.append(_diag(path, "title é obrigatório (o título do menu)"))
        return None
    _expect_keys(raw, FORM_KEYS, path, errors)

    def texto(obj, key, onde, padrao=None, linhas=False):
        if key not in obj and padrao is not None:
            return padrao
        v = obj.get(key)
        if not isinstance(v, str) or not v.strip():
            errors.append(_diag(path, f"{onde}{key} é obrigatório e deve ser um texto" if padrao is None
                                else f"{onde}{key} deve ser um texto não vazio"))
            return ""
        if any(ord(c) < 32 and not (linhas and c == "\n") for c in v):
            errors.append(_diag(path, f"{onde}{key} não aceita caracteres de controle"
                                + ("" if linhas else " nem quebra de linha")))
        return v

    form = Form(name, path, texto(raw, "title", ""), texto(raw, "text", "", "", True),
                exit_text=texto(raw, "exit_text", "", ""))
    columns = raw.get("columns", 1)
    if not isinstance(columns, int) or isinstance(columns, bool) or not 1 <= columns <= 4:
        errors.append(_diag(path, "columns deve ser inteiro entre 1 e 4 (botões por linha)"))
    else:
        form.columns = columns

    def lista(key, limite):
        v = raw.get(key, [])
        if not isinstance(v, list) or not all(isinstance(x, dict) for x in v):
            errors.append(_diag(path, f"{key} é uma lista: escreva [[{key}]] para cada um"))
            return []
        if len(v) > limite:
            errors.append(_diag(path, f"um menu aceita até {limite} [[{key}]]"))
        return v

    def ident(obj, onde, usados):
        i = obj.get("id")
        if not isinstance(i, str) or not NAME_RE.fullmatch(i):
            errors.append(_diag(path, f"{onde}id é obrigatório: letras minúsculas, números e underscore, "
                                      "começando com letra"))
            return ""
        if i in usados:
            errors.append(_diag(path, f"{onde}id repetido: '{i}'"))
        usados.add(i)
        return i

    usados: set = set()
    for n, b in enumerate(lista("buttons", MAX_BUTTONS), 1):
        onde = f"[[buttons]] nº {n}: "
        for k in sorted(set(b) - BUTTON_KEYS):
            errors.append(_diag(path, f"{onde}campo desconhecido '{k}' (use {', '.join(sorted(BUTTON_KEYS))})"))
        largura = b.get("width", 200)
        if not isinstance(largura, int) or isinstance(largura, bool) or not 20 <= largura <= 400:
            errors.append(_diag(path, f"{onde}width deve ser inteiro entre 20 e 400"))
        form.buttons.append((ident(b, onde, usados), texto(b, "text", onde), texto(b, "tooltip", onde, ""), largura))
    usados = set()
    for n, i in enumerate(lista("inputs", MAX_INPUTS), 1):
        campo = _input(path, i, f"[[inputs]] nº {n}: ", ident, texto, usados, errors)
        if campo:
            form.inputs.append(campo)
    if form.inputs and not form.buttons:
        errors.append(_diag(path, "o menu tem [[inputs]], mas nenhum [[buttons]] para o jogador enviar"))
    if "screen" in raw:
        form.screen = _screen(path, raw["screen"], form, textures or {}, namespace, errors)
    return form if len(errors) == antes else None


def _input(path, raw, onde, ident, texto, usados, errors) -> Input | None:
    def erro(msg):
        errors.append(_diag(path, onde + msg))

    tipo = raw.get("type")
    if tipo not in INPUT_KEYS:
        erro(f"type deve ser um destes: {', '.join(INPUT_KEYS)}")
        return None
    aceitos = {"id", "type", "label"} | INPUT_KEYS[tipo]
    for k in sorted(set(raw) - aceitos):
        erro(f"campo desconhecido '{k}' em type = \"{tipo}\" (use {', '.join(sorted(aceitos))})")
    campo = Input(ident(raw, onde, usados), tipo, texto(raw, "label", onde))
    inicial = raw.get("initial")
    if tipo == "text":
        limite = raw.get("max_length", 32)
        if not isinstance(limite, int) or isinstance(limite, bool) or not 1 <= limite <= 256:
            erro("max_length deve ser inteiro entre 1 e 256")
            return None
        campo.max_length = limite
        campo.initial = inicial if inicial is not None else ""
        if not isinstance(campo.initial, str) or len(campo.initial) > limite or any(ord(c) < 32 for c in campo.initial):
            erro(f"initial deve ser um texto de uma linha com até {limite} caracteres (max_length)")
    elif tipo == "toggle":
        campo.initial = inicial if inicial is not None else False
        if not isinstance(campo.initial, bool):
            erro("initial deve ser true ou false")
    elif tipo == "choice":
        ops = raw.get("options")
        if (not isinstance(ops, list) or not 2 <= len(ops) <= 64 or len(set(map(str, ops))) != len(ops)
                or not all(isinstance(o, str) and o.strip() and not re.search(r'["\'\\\x00-\x1f]', o) for o in ops)):
            erro('options deve ser uma lista de 2 a 64 textos diferentes, sem aspas nem barra invertida, '
                 'ex.: ["fácil", "difícil"]')
            return None
        campo.options = ops
        campo.initial = inicial if inicial is not None else ops[0]
        if campo.initial not in ops:
            erro(f"initial deve ser uma das options: {', '.join(ops)}")
    else:
        lo, hi, passo = raw.get("min"), raw.get("max"), raw.get("step", 1)
        if not _numero(lo) or not _numero(hi) or not lo < hi or max(abs(lo), abs(hi)) > 1_000_000:
            erro("slider precisa de min e max (números, min menor que max, até 1000000)")
            return None
        if not _numero(passo) or not 0 < passo <= hi - lo:
            erro("step deve ser maior que 0 e no máximo max - min")
            return None
        campo.min, campo.max, campo.step = lo, hi, passo
        campo.initial = inicial if inicial is not None else lo
        if not _numero(campo.initial) or not lo <= campo.initial <= hi:
            erro("initial deve ficar entre min e max")
    return campo


# ---------------------------------------------------------------- Rust


def command_name(mod_id: str) -> str:
    return f"{mod_id}_form"


def dialog(form: Form, mod_id: str) -> dict:
    """O diálogo, sem o corpo (o texto entra na hora, no lugar de MARCA)."""
    d: dict = {"type": "minecraft:multi_action" if form.buttons else "minecraft:notice",
               "title": {"text": form.title}, "pause": False, "after_action": "close", "body": MARCA}
    if form.inputs:
        d["inputs"] = [_input_json(i) for i in form.inputs]
    sair = {"label": {"text": form.exit_text} if form.exit_text else
            {"translate": "gui.cancel" if form.buttons else "gui.ok"}, "width": 200}
    if not form.buttons:
        d["action"] = sair
        return d
    d["columns"] = form.columns
    d["exit_action"] = sair
    d["actions"] = []
    for n, (_id, texto, dica, largura) in enumerate(form.buttons):
        linha = f"{command_name(mod_id)} {form.name} {n}"
        if form.inputs:
            acao = {"type": "minecraft:dynamic/run_command",
                    "template": linha + "".join(f' "$({i.id})"' for i in form.inputs)}
        else:
            acao = {"type": "minecraft:run_command", "command": linha}
        botao = {"label": {"text": texto}, "width": largura, "action": acao}
        if dica:
            botao["tooltip"] = {"text": dica}
        d["actions"].append(botao)
    return d


def _input_json(i: Input) -> dict:
    base = {"key": i.id, "label": {"text": i.label}}
    if i.type == "text":
        return {"type": "minecraft:text", **base, "initial": i.initial, "max_length": i.max_length}
    if i.type == "toggle":
        return {"type": "minecraft:boolean", **base, "initial": i.initial, "on_true": "true", "on_false": "false"}
    if i.type == "choice":
        return {"type": "minecraft:single_option", **base,
                "options": [{"id": o, "display": {"text": o}, "initial": o == i.initial} for o in i.options]}
    return {"type": "minecraft:number_range", **base, "start": i.min, "end": i.max, "step": i.step,
            "initial": i.initial}


def usage(form: Form, mod_id: str) -> str:
    return " ".join([f"{command_name(mod_id)} {form.name}", "<button:integer>", *(f"<{i.id}:string>" for i in form.inputs)])


def _num(v) -> str:
    return f"{float(v)!r}_f64"


def values_rust(form: Form) -> str:
    """O `Valores` do on_submit, lido dos argumentos do comando e conferido de novo no servidor."""
    nums, txts, flags = [], [], []
    for i in form.inputs:
        lido = f"&arg_txt(c, {rust_str(i.id)})"
        if i.type == "slider":
            nums.append(f"sm_form::numero({lido}, {_num(i.min)}, {_num(i.max)}, {_num(i.initial)})")
        elif i.type == "toggle":
            flags.append(f'arg_txt(c, {rust_str(i.id)}) == "true"')
        elif i.type == "text":
            txts.append(f"sm_form::texto({lido}, {i.max_length})")
        else:
            ops = ", ".join(rust_str(o) for o in i.options)
            txts.append(f"sm_form::opcao({lido}, &[{ops}], {rust_str(i.initial)})")
    return (f"sm_form::Valores {{ nums: vec![{', '.join(nums)}], txts: vec![{', '.join(txts)}], "
            f"flags: vec![{', '.join(flags)}] }}")


TELA = """if let Some((qual, _)) = crate::sm_form_tela::tela_de(menu) {
        let botoes: Vec<usize> = (0..m.botoes.len()).filter(|&i| quais.is_empty() || quais.contains(&m.botoes[i])).collect();
        let abriu = crate::sm_form_tela::abrir(h, ent, qual, texto, &botoes);
        if !abriu {
            abertos().get_or_insert_with(HashMap::new).remove(&ent.id());
        }
        return abriu;
    }"""


def screen_module(forms: list[Form], mod_id: str) -> str:
    def nums(v) -> str:
        return "[" + ", ".join(repr(float(x)) for x in v) + "]"

    linhas = []
    for i, f in enumerate(forms):
        t = f.screen
        if t:
            itens = ", ".join(f"({rust_str(x)}, {nums(at)})" for x, at in t.items)
            linhas.append(
                f"    Tela {{\n        menu: {i}, textura: {rust_str(t.texture)}, tamanho: {nums(t.size)}, area: {nums(t.area)},\n"
                f"        titulo: {rust_str(f.title)}, titulo_em: {nums(t.title_at)}, texto_em: {nums(t.text_at)}, cor: {t.color:#010x}, "
                f"cor_botao: {t.button_color:#010x},\n        lugares: &[{', '.join(map(nums, t.slots))}],\n"
                f"        desenhos: [{', '.join(map(nums, t.sprites))}],\n        textos: &[{', '.join(rust_str(b[1]) for b in f.buttons)}],\n"
                f"        itens: &[{itens}],\n    }},")
    fonte = Path(__file__).with_name("tela.rs").read_text(encoding="utf-8")
    return fonte.replace("/*MOD*/", mod_id).replace("/*TELAS*/", "\n" + "\n".join(linhas) + "\n")


def module_source(forms: list[Form], mod_id: str) -> str:
    linhas = []
    for f in forms:
        d = dialog(f, mod_id)
        acoes = [json.dumps(a, ensure_ascii=False) for a in d.pop("actions", [])]
        if acoes:
            d["actions"] = [MARCA]  # os botões entram na hora: o script pode mostrar só alguns
        antes, meio, *fim = json.dumps(d, ensure_ascii=False).split(json.dumps(MARCA))
        botoes = ", ".join(rust_str(b[0]) for b in f.buttons)
        linhas.append(f"    Menu {{\n        antes: {rust_str(antes)},\n        meio: {rust_str(meio)},\n        fim: {rust_str(''.join(fim))},\n"
                      f"        acoes: &[{', '.join(map(rust_str, acoes))}],\n"
                      f"        texto: {rust_str(f.text)},\n        botoes: &[{botoes}],\n    }},")
    fonte = (Path(__file__).with_name("form.rs")).read_text(encoding="utf-8")
    return fonte.replace("/*MENUS*/", "\n" + "\n".join(linhas) + "\n").replace("/*TELA*/", TELA if any(f.screen for f in forms) else "")
