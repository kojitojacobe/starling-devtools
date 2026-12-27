"""A classe Compiler: junta as partes do gerador e roda a compilação de um script."""
from __future__ import annotations

from .. import api
from ..api import BOOL, ENT, FONTE, ID, LIST, NAMESPACE, NIL, NUM, SELF, STR, UNIT, VEC, EVENTS
from ..lexer import ScriptError
from ..parser import Chunk, Function
from .comum import POISON, BUILTINS, RUST_TYPE, TYPE_NAMES, TYPE_WORDS, UI_TYPES, ClassInfo, rust_str, Ctx, ScriptResult
from .declaracoes import Declaracoes
from .funcoes import Funcoes
from .comandos import Comandos
from .expressoes import Expressoes
from .chamadas import Chamadas
from .metodos import Metodos
from .texto import Texto
from .modulo import Modulo
from .listas import DE, VAZIA, Listas, e_lista
from .metodos_lista import MetodosLista


class Compiler(Declaracoes, Funcoes, Comandos, Expressoes, Chamadas, Metodos, Texto, Listas, MetodosLista, Modulo):
    """Um script Lua -> um módulo Rust. Cada parte (mixin) fica no seu arquivo; ver README.md desta pasta."""

    def __init__(self, path: str, mod_id: str, mob_id: str, chunk: Chunk, kind: str | None = None,
                 events: dict | None = None, script_type: str = "mob", funcs: dict | None = None,
                 overlays: list | None = None, anims: list | None = None, config=None,
                 shaders: dict | None = None, starcfg=None, uis: list | None = None, ui=None,
                 gui_textures: dict | None = None, forms: list | None = None,
                 projectiles: list | None = None, variants: list | None = None,
                 layers: list | None = None, books: list | None = None):
        self.books = books or []  # nomes de behavior/books/, na ordem do índice
        self.config = config  # core.conf.Config (behavior/conf/config.toml) ou None
        self.shaders = shaders or {}  # filtros de tela de assets/shaders/ -> níveis de força
        self.starcfg = starcfg  # core.starconfig.StarConfig ou None
        self.anims = anims or []  # nomes dos gatilhos de animação ([triggers] dos controls)
        self.uses_anim = False
        self.events = events if events is not None else EVENTS
        self.script_type = script_type  # "mob", "item", "block", "func" ou "effect"
        self.funcs = funcs or {}  # nome -> tipos dos argumentos do run (para call)
        self.overlays = overlays or []  # nomes dos overlays, na ordem do índice
        self.uses_overlay = False
        self.uis = uis or []  # core.hud.Hud, na ordem do índice
        self.uses_ui = False
        self.forms = forms or []  # core.forms.Form, na ordem do índice
        self.uses_form = False
        self.projectiles = projectiles or []  # nomes de behavior/projectiles/, na ordem do índice
        self.uses_projectile = False
        self.variants = variants or []  # nomes de [visual.variants] dos mobs
        self.layers = layers or []  # camadas de [visual.layers] com options
        self.uses_variant = False
        self.uses_boss = False
        self.modules: set[str] = set()  # módulos de core/script/metodos/ que o script usa
        self.uses_seat = False
        self.uses_toast = False
        self.ui = ui  # script de HUD: o HUD dele ([data]); de menu: o menu dele
        self.gui_textures = gui_textures or {}  # caminho -> (sprite, largura, altura)
        self.uses_effect_color = False
        self.uses_photo = False
        self.uses_photo_view = False
        self.path = path
        self.mod_id = mod_id
        self.mob_id = mob_id
        self.kind = kind or f"{mod_id}:{mob_id}"
        self.chunk = chunk
        self.errors: list[ScriptError] = []
        self.keys = api.Keys()
        self.vars: dict[str, tuple[str, str]] = {}  # nome -> (tipo, valor inicial Rust)
        self.consts: dict[str, tuple[str, str]] = {}  # nome -> (tipo, literal Rust)
        self.functions: dict[str, Function] = {}
        self.helpers: dict[tuple, tuple[str, str]] = {}  # chave -> (nome Rust, tipo de retorno)
        self.in_progress: set = set()
        self.helper_sources: list[str] = []
        self.event_sources: list[str] = []
        self.cooldowns: dict[str, int] = {}
        self.unbreakable = bool(starcfg is not None and getattr(starcfg, "unbreakable", False))
        self.classes: dict[str, ClassInfo] = {}
        self.tipo_logico: dict[int, str] = {}  # id do nó and/or -> valor, entidade ou booleano
        # Listas (listas.py)
        self.vazias: dict[int, str] = {}  # id do nó `{}` -> tipo dos itens, descoberto pelo uso
        self.criadas: dict[int, object] = {}  # id do nó `{}` -> nó
        self.descobriu = False  # esta passada descobriu o tipo de alguma `{}`: compile de novo
        self.tipo_item: dict[int, str] = {}  # id do nó `t[i]`/`table.remove` -> tipo do item
        self.tipo_lambda: dict[int, str] = {}  # id do nó `function(...)` -> tipo que ela devolve
        self.nomes: dict[str, str] = {}  # nome interno de módulo -> como se escreve (util.dobro)

    # ------------------------------------------------------------ utilidades
    def err(self, node, message: str) -> ScriptError:
        return ScriptError(node.line, node.col, message)

    def rt(self, typ: str) -> str:
        """Tipo Rust de um tipo do script (classes viram `rt::Obj<K_Nome>`)."""
        if typ in self.classes:
            return f"rt::Obj<K_{typ}>"
        if e_lista(typ):
            typ = self.real(typ)
            return "rt::Lista<?>" if typ.startswith(VAZIA) else f"rt::Lista<{self.item_rust(self.item_de(typ))}>"
        return RUST_TYPE[typ]

    def rdefault(self, typ: str) -> str:
        if typ in self.classes:
            return f"rt::obj_new(K_{typ}::default())"
        if e_lista(typ):
            return "rt::lista(Vec::new())"
        return api.RUST_DEFAULT[typ]

    def type_of(self, tref, what: str, allow=None) -> str:
        """Tipo interno de um `: tipo` escrito no script (Unbreakable)."""
        if tref.item is not None:
            item = self.type_of(tref.item, what)
            if item in (FONTE, LIST) or item in UI_TYPES:
                raise self.err(tref.item, f"uma lista não guarda {tref.item.name}")
            return DE + item
        if tref.name in TYPE_NAMES:
            typ = TYPE_NAMES[tref.name]
        elif tref.name in self.classes:
            typ = tref.name
        else:
            nomes = ", ".join(list(TYPE_NAMES) + sorted(self.classes))
            raise self.err(tref, f"tipo desconhecido '{tref.name}' em {what} (tipos: {nomes})")
        if allow is not None and typ not in allow:
            raise self.err(tref, f"{what} não pode ser do tipo {tref.name}")
        return typ

    def word(self, typ: str) -> str:
        """Nome do tipo como se escreve no Unbreakable (para mensagens)."""
        if typ == ID or typ == SELF:
            return "entity"
        if e_lista(typ):
            typ = self.real(typ)
            return "{}" if typ.startswith(VAZIA) else "{" + self.word(self.item_de(typ)) + "}"
        return TYPE_WORDS.get(typ, typ)

    def fits(self, declared: str, actual: str) -> bool:
        """O valor `actual` cabe numa variável/parâmetro declarado `declared`?"""
        if self.casa(declared, actual):
            return True
        return declared == ENT and actual in (SELF, ID, NIL)

    def truthy(self, code: str, typ: str) -> str:
        if typ == BOOL:
            return code
        if typ in (ENT, ID):
            return f"({code}).is_some()"
        if typ == NIL:
            return "false"
        return f"{{ let _ = {code}; true }}"

    def value(self, node, ctx: Ctx) -> tuple[str, str]:
        """Expressão como valor (self vira a entidade)."""
        code, typ = self.expr(node, ctx)
        if typ == SELF:
            if code is None:
                raise self.err(node, "neste evento (sem acesso ao mundo) o mob só serve para mob.vars, "
                                     "mob:cooldown() e mob:age(); guarde o que precisar em mob.vars e use no on_tick")
            return code, ENT
        if typ == NAMESPACE:
            raise self.err(node, "'math' e 'string' sozinhos não são valores; use math.floor(x), string.upper(t), ...")
        if typ == UNIT:
            raise self.err(node, "esta chamada não devolve valor")
        if typ in UI_TYPES:
            raise self.err(node, "screen, data e player só servem como screen:metodo(...), data.chave e "
                                 "player.campo; não vão para variáveis nem para funções")
        return code, typ

    def to_text(self, code: str, typ: str, node) -> str:
        if typ == STR:
            return code
        if typ == NUM:
            return f"rt::fmt_num({code})"
        if typ == BOOL:
            return f"({code}).to_string()"
        if typ == VEC:
            return f"rt::fmt_vec({code})"
        if typ == ENT:
            return f'(if ({code}).is_some() {{ String::from("entidade") }} else {{ String::from("nil") }})'
        if typ == ID:
            return f'(match {code} {{ Some(i) => format!("entidade #{{i}}"), None => String::from("nil") }})'
        if typ == NIL:
            return 'String::from("nil")'
        if typ == LIST:
            return f'format!("lista({{}})", ({code}).len())'
        if e_lista(typ):
            return f'format!("lista({{}})", rt::lista_len(&{code}) as i64)'
        if typ in self.classes:
            return f'{{ let _ = {code}; String::from({rust_str(typ)}) }}'
        raise self.err(node, f"não dá para converter {typ} em texto")

    def compile(self) -> ScriptResult | None:
        chunk = self.chunk
        self.compile_classes()
        if chunk.vars is not None:
            for name, expr, tok, tref in chunk.vars.items:
                if name in self.vars:
                    self.errors.append(ScriptError(tok.line, tok.col, f"vars.{name} declarado duas vezes"))
                    continue
                try:
                    if self.unbreakable and tref is None:
                        raise ScriptError(tok.line, tok.col, f"vars.{name} precisa de tipo no Lua 5.4 Unbreakable "
                                                             f"(ex.: {name}: number = 0)")
                    typ, init = self.typed_literal(expr, tref, f"vars.{name}", True, True, True)
                except ScriptError as e:
                    self.errors.append(e)
                    self.vars[name] = (POISON, "")
                    continue
                if typ == STR:
                    init = f"String::from({init})"
                self.vars[name] = (typ, init)
        for c in chunk.constants:
            if c.name in self.consts:
                self.errors.append(self.err(c, f"constante '{c.name}' declarada duas vezes"))
                continue
            try:
                self.consts[c.name] = self.typed_literal(c.value, c.vtype, f"a constante '{c.name}'",
                                                         False, False, False)
            except ScriptError as e:
                self.errors.append(e)
        for f in chunk.functions:
            if f.name in self.functions:
                self.errors.append(self.err(f, f"função '{f.name}' declarada duas vezes"))
            elif f.name in BUILTINS:
                self.errors.append(self.err(f, f"'{f.name}' é uma função do StarlingNative; escolha outro nome"))
            else:
                self.functions[f.name] = f
            if (f.name.startswith("on_") or f.name == "run") and f.name not in self.events:
                self.errors.append(self.err(f, f"evento desconhecido '{f.name}'; eventos deste script: "
                                               f"{', '.join(self.events)}"))
        if self.script_type == "hud" and "on_draw" not in self.functions:
            self.errors.append(ScriptError(1, 1, "o script de HUD precisa de "
                                                 "'function on_draw(screen, data, player)'"))
        if self.script_type == "func" and "run" not in self.functions:
            self.errors.append(ScriptError(1, 1, "o script de uma função precisa de 'function run(jogador)'"))
        if self.script_type == "form" and "on_submit" not in self.functions:
            self.errors.append(ScriptError(1, 1, "o script de um menu precisa de "
                                                 "'function on_submit(player, button, values)'"))
        events = set()
        for name, f in self.functions.items():
            if name not in self.events:
                continue
            ev = self.events[name]
            if f.is_local:
                self.errors.append(self.err(f, f"o evento {name} não pode ser 'local function'"))
                continue
            if len(f.params) > len(ev.params):
                self.errors.append(self.err(f, f"{name} recebe no máximo {len(ev.params)} parâmetro(s)"))
                continue
            before = len(self.errors)
            try:
                source = self.compile_event(name, f, ev)
            except ScriptError as e:
                self.errors.append(e)
                continue
            if len(self.errors) == before:
                self.event_sources.append(source)
                events.add(name)
        if self.unbreakable:
            self.check_uncalled()
        self.conferir_vazias()
        if self.errors:
            return None
        module = {"mob": f"script_{self.mob_id}", "item": f"item_{self.mob_id}", "block": f"block_{self.mob_id}",
                  "func": f"func_{self.mob_id}", "effect": f"effect_{self.mob_id}",
                  "form": f"form_{self.mob_id}", "projectile": f"projectile_{self.mob_id}",
                  "hud": f"ui_{self.mob_id}", "lib": f"lib_{self.mob_id}"}[self.script_type]
        return ScriptResult(module, self.module_source(events), events, self.keys, uses_overlay=self.uses_overlay,
                            uses_effect_color=self.uses_effect_color, uses_anim=self.uses_anim, uses_variant=self.uses_variant, kind=self.kind,
                            uses_photo=self.uses_photo, uses_photo_view=self.uses_photo_view,
                            uses_ui=self.uses_ui, uses_form=self.uses_form, uses_projectile=self.uses_projectile, uses_boss=self.uses_boss, modules=self.modules, uses_seat=self.uses_seat,
                            uses_toast=self.uses_toast, compiler=self)
