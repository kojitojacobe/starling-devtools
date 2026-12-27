"""Métodos de entidade (mob:metodo(...)), conferência dos argumentos e :cooldown()/:age()."""
from __future__ import annotations

import json
import re

from .. import api
from ..api import BOOL, ENT, ID, NIL, NUM, SELF, STR, VEC, METHODS, PT, PARTICLE, EFFECT, LITERAL, STATE_METHODS, VEC_METHODS
from ..parser import Method, Str
from .comum import KEY_RE, rust_str, Ctx
from .listas import e_lista


class Metodos:
    """Métodos de entidade (mob:metodo(...)), conferência dos argumentos e :cooldown()/:age()."""

    def method(self, node: Method, ctx: Ctx) -> tuple[str, str]:
        recv_code, recv_type = self.expr(node.obj, ctx)
        if recv_type == SELF and node.name in STATE_METHODS:
            return self.state_method(node, ctx)
        if node.name in STATE_METHODS:
            raise self.err(node, f":{node.name}() só vale no próprio mob (o 1º parâmetro do evento)")
        if recv_type == api.UI_SCREEN:
            return self.screen_method(node, recv_code, ctx)
        if recv_type in (api.UI_DATA, api.UI_PLAYER, api.FORM_VALUES):
            raise self.err(node, "data e player não têm métodos; leia os campos (data.chave, player.health)")
        if recv_type == STR:
            return self.str_method(node.name, node.obj, node.args, node, ctx)
        if recv_type == VEC:
            if node.name not in VEC_METHODS:
                raise self.err(node, f"vec não tem :{node.name}() (tem {', '.join(VEC_METHODS)}; e .x .y .z)")
            _, ret, rust = VEC_METHODS[node.name]
            if node.args:
                raise self.err(node, f":{node.name}() não recebe argumentos")
            return rust.replace("{s}", recv_code), ret
        if recv_type == api.LIST or e_lista(recv_type):
            return self.lista_metodo(node, recv_code, recv_type, ctx)
        if recv_type in self.classes:
            return self.class_method(node, recv_type, recv_code, ctx)
        if recv_type not in (SELF, ENT, ID):
            raise self.err(node, f"{recv_type} não tem métodos")
        if node.name not in METHODS:
            raise self.err(node, f"método desconhecido :{node.name}()" + self.suggest(node.name))
        if not ctx.full:
            raise self.err(node, f":{node.name}() precisa do mundo, e este evento roda sem acesso a ele; "
                                 "guarde o que precisar em mob.vars e faça no on_tick")
        if recv_type == ID:
            raise self.err(node, "esta entidade só tem o id aqui; guarde em mob.vars e use no on_tick")
        m = METHODS[node.name]
        if len(node.args) > len(m.args):
            raise self.err(node, f":{node.name}() recebe até {len(m.args)} argumento(s): {self.signature(node.name)}")
        lets = [f"let s_ = {recv_code};"]
        names = []
        for i, spec in enumerate(m.args):
            temp = ctx.fresh("a")
            if i >= len(node.args):
                if spec.default is None:
                    raise self.err(node, f"faltou o argumento '{spec.name}': {self.signature(node.name)}")
                lets.append(f"let {temp} = {spec.default};")
                names.append(temp)
                continue
            arg = node.args[i]
            lets.append(f"let {temp} = {self.arg(arg, spec, node.name, ctx)};")
            names.append(temp)
        if "sm_tela" in m.rust:
            self.uses_overlay = True
        if "sm_aviso" in m.rust:
            self.uses_toast = True
        self.modules |= api.used_modules(m.rust)
        if "sm_boss" in m.rust:
            self.uses_boss = True
        if "sm_bloco" in m.rust:
            self.uses_seat = True
        if "sm_ui" in m.rust:
            self.uses_ui = True
        if "sm_form" in m.rust:
            self.uses_form = True
        if "sm_projetil" in m.rust:
            self.uses_projectile = True
        if "sm_anim" in m.rust:
            self.uses_anim = True
        if "sm_variante" in m.rust:
            if node.name in ("set_layer", "layer"):
                if not self.layers:
                    raise self.err(node, f":{node.name}() precisa de options em alguma [visual.layers.nome] de behavior/mobs/")
            elif not self.variants:
                raise self.err(node, f":{node.name}() precisa de [visual.variants.nome] em algum mob de behavior/mobs/")
            self.uses_variant = True
        if "sm_foto" in m.rust:
            self.uses_photo = True
        if "show_photo_list" in m.rust:
            self.uses_photo_view = True
        if "rt::effect_color" in m.rust:
            self.uses_effect_color = True
            self.keys.particles.add("minecraft:dust")
        rust = m.rust.replace("{s}", "s_")
        for i, temp in enumerate(names):
            rust = rust.replace("{" + str(i) + "}", temp)
        return f"{{ {' '.join(lets)} {rust} }}", m.returns

    def screen_method(self, node: Method, recv_code: str, ctx: Ctx) -> tuple[str, str]:
        """screen:text(...), screen:bar(...)... no on_draw do script de HUD."""
        if node.name not in api.SCREEN_METHODS:
            raise self.err(node, f"screen não tem :{node.name}() (tem {', '.join(api.SCREEN_METHODS)})")
        args, ret, rust, _ = api.SCREEN_METHODS[node.name]
        if len(node.args) > len(args):
            raise self.err(node, f"screen:{node.name}() recebe até {len(args)} argumento(s)")
        lets, names = [], []
        for i, spec in enumerate(args):
            temp = ctx.fresh("a")
            if i >= len(node.args):
                if spec.default is None:
                    raise self.err(node, f"faltou o argumento '{spec.name}' de screen:{node.name}()")
                lets.append(f"let {temp} = {spec.default};")
            else:
                lets.append(f"let {temp} = {self.arg(node.args[i], spec, node.name, ctx)};")
            names.append(temp)
        code = rust.replace("{s}", recv_code)
        for i, temp in enumerate(names):
            code = code.replace("{" + str(i) + "}", temp)
        return f"{{ {' '.join(lets)} {code} }}", ret

    def arg(self, arg, spec: api.Arg, method: str, ctx: Ctx) -> str:
        if spec.kind == api.ANIM:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do gatilho entre aspas")
            if arg.value not in self.anims:
                have = ", ".join(self.anims) or "nenhum"
                raise self.err(arg, f"gatilho de animação '{arg.value}' não existe em [triggers] de behavior/controls/ "
                                    f"(gatilhos: {have})")
            return json.dumps(arg.value)
        if spec.kind == api.VARIANT:
            if not isinstance(arg, Str):  # um texto calculado: nome errado mostra a aparência normal
                return "&" + self.arg(arg, api.Arg(spec.name, api.STR), method, ctx)
            if arg.value not in ("default", *self.variants):
                raise self.err(arg, f"a variante '{arg.value}' não existe em [visual.variants] de nenhum mob "
                                    f"(variantes: default, {', '.join(self.variants)})")
            return json.dumps(arg.value)
        if spec.kind == api.LAYER:
            if not isinstance(arg, Str):
                return "&" + self.arg(arg, api.Arg(spec.name, api.STR), method, ctx)
            if arg.value not in self.layers:
                raise self.err(arg, f"a camada '{arg.value}' não tem options em [visual.layers] de nenhum mob "
                                    f"(camadas: {', '.join(self.layers)})")
            return json.dumps(arg.value)
        if spec.kind == api.RENDER_STAT:
            if not isinstance(arg, Str) or arg.value not in api.RENDER_STATS:
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser um destes, entre aspas: "
                                    f"{', '.join(api.RENDER_STATS)}")
            return json.dumps(arg.value)
        if spec.kind == api.HAND:
            if not isinstance(arg, Str) or arg.value not in ("main", "off"):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser \"main\" (mão principal) ou "
                                    f"\"off\" (mão secundária), escrito direto entre aspas")
            return json.dumps(arg.value)
        if spec.kind in (api.SHADER, api.SHADER_LEVELS):
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do filtro entre aspas")
            nome = arg.value
            if nome.startswith("minecraft:") and spec.kind == api.SHADER:
                if not KEY_RE.match(nome):
                    raise self.err(arg, f"id inválido {nome!r}; use namespace:nome, ex.: minecraft:smoke")
                return f"String::from({rust_str(nome)})"
            nome = nome.removeprefix(f"{self.mod_id}:")
            if nome not in self.shaders:
                have = ", ".join(self.shaders) or "nenhum"
                raise self.err(arg, f"filtro '{nome}' não existe em assets/shaders/ (filtros: {have})")
            if spec.kind == api.SHADER_LEVELS:
                if not self.shaders[nome]:
                    raise self.err(arg, f"o filtro '{nome}' não tem força; ponha levels = 8 em assets/shaders/{nome}.toml "
                                        "e use Strength no shader")
                return f"(String::from({rust_str(f'{self.mod_id}:{nome}')}), {self.shaders[nome]}_i32)"
            return f"String::from({rust_str(f'{self.mod_id}:{nome}')})"
        if spec.kind == api.GUI_TEXTURE:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o caminho do PNG entre aspas, "
                                    "ex.: \"assets/textures/gui/orbe.png\"")
            if arg.value not in self.gui_textures:
                have = ", ".join(sorted(self.gui_textures)) or "nenhuma"
                raise self.err(arg, f"textura '{arg.value}' não existe em assets/textures/gui/ (texturas: {have})")
            sprite, w, h = self.gui_textures[arg.value]
            return f"({rust_str(sprite)}, {float(w)!r}_f32, {float(h)!r}_f32)"
        if spec.kind == api.HUD:
            nomes = [u.name for u in self.uis]
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do HUD entre aspas")
            if arg.value not in nomes:
                have = ", ".join(nomes) or "nenhum"
                raise self.err(arg, f"HUD '{arg.value}' não existe em behavior/hud/ (HUDs: {have})")
            self.ui_atual = self.uis[nomes.index(arg.value)]
            return f"{nomes.index(arg.value)}_usize"
        if spec.kind == api.FORM:
            nomes = [f.name for f in self.forms]
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do menu entre aspas")
            if arg.value not in nomes:
                have = ", ".join(nomes) or "nenhum"
                raise self.err(arg, f"menu '{arg.value}' não existe em behavior/forms/ (menus: {have})")
            return f"{nomes.index(arg.value)}_usize"
        if spec.kind == api.BOOK:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do livro entre aspas")
            if arg.value not in self.books:
                have = ", ".join(self.books) or "nenhum"
                raise self.err(arg, f"livro '{arg.value}' não existe em behavior/books/ (livros: {have})")
            return f"{self.books.index(arg.value)}_usize"
        if spec.kind == api.PROJECTILE:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do projétil entre aspas")
            if arg.value not in self.projectiles:
                have = ", ".join(self.projectiles) or "nenhum"
                raise self.err(arg, f"projétil '{arg.value}' não existe em behavior/projectiles/ (projéteis: {have})")
            return f"{self.projectiles.index(arg.value)}_usize"
        if spec.kind in (api.UI_NUM, api.UI_TXT):
            ui = self.ui_atual
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser uma chave do [data] entre aspas")
            if arg.value not in ui.data:
                have = ", ".join(ui.data) or "nenhuma"
                raise self.err(arg, f"'{arg.value}' não foi declarado no [data] do HUD '{ui.name}' "
                                    f"(chaves: {have})")
            typ = "number" if spec.kind == api.UI_NUM else "string"
            if ui.data[arg.value][0] != typ:
                if typ == "number":
                    raise self.err(arg, f"'{arg.value}' guarda texto; use :set_hud_text()")
                raise self.err(arg, f"'{arg.value}' guarda número; use :set_hud_value()")
            return f"{ui.keys(typ).index(arg.value)}_usize"
        if spec.kind == api.OVERLAY:
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser o nome do overlay entre aspas")
            if arg.value not in self.overlays:
                have = ", ".join(self.overlays) or "nenhum"
                raise self.err(arg, f"overlay '{arg.value}' não existe em behavior/overlays/ (overlays: {have})")
            return f"{self.overlays.index(arg.value)}_usize"
        if spec.kind == api.COLOR:
            if self.is_config_call(arg):
                i, setting = self.config_setting(arg)
                if setting.kind != "color":
                    raise self.err(arg, f"'{spec.name}' de :{method}() precisa de uma cor; {setting.key} é {setting.kind}")
                return f"crate::sm_conf::cor({i})"
            if not isinstance(arg, Str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", arg.value):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser uma cor entre aspas, ex.: \"#FF0000\"")
            return f"0x{arg.value[1:].upper()}_u32"
        if spec.kind in (PARTICLE, EFFECT, LITERAL):
            if not isinstance(arg, Str):
                raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser um texto escrito direto, entre aspas")
            escolhas = api.LITERAL_CHOICES.get((method, spec.name))
            if escolhas and arg.value not in escolhas:
                raise self.err(arg, f"'{spec.name}' de :{method}() não aceita {arg.value!r}; valores: "
                                    f"{', '.join(repr(c) for c in escolhas)}")
            if spec.kind in (PARTICLE, EFFECT):
                if not KEY_RE.match(arg.value):
                    raise self.err(arg, f"id inválido {arg.value!r}; use namespace:nome, ex.: minecraft:smoke")
                (self.keys.particles if spec.kind == PARTICLE else self.keys.effects).add(arg.value)
            return f"String::from({rust_str(arg.value)})"
        code, typ = self.value(arg, ctx)
        if spec.kind == PT:
            if typ == ENT:
                return f"rt::Pt::E({code})"
            if typ == VEC:
                return f"rt::Pt::V({code})"
            raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser entidade ou vec, não {typ}")
        if spec.kind == ENT and typ == NIL:
            return "None"
        if typ != spec.kind:
            raise self.err(arg, f"'{spec.name}' de :{method}() precisa ser {spec.kind}, não {typ}")
        return code

    def state_method(self, node: Method, ctx: Ctx) -> tuple[str, str]:
        if node.name == "age":
            if node.args:
                raise self.err(node, ":age() não recebe argumentos")
            return "st.age", NUM
        if len(node.args) != 2 or not isinstance(node.args[0], Str):
            raise self.err(node, 'use mob:cooldown("nome", ticks), com o nome entre aspas')
        name = node.args[0].value
        slot = self.cooldowns.setdefault(name, len(self.cooldowns))
        ticks, typ = self.value(node.args[1], ctx)
        if typ != NUM:
            raise self.err(node, "ticks de :cooldown() precisa ser número")
        t, age = ctx.fresh("a"), ctx.fresh("a")
        return f"{{ let {t} = {ticks}; let {age} = st.age; rt::cooldown(&mut st.cd[{slot}], {age}, {t}) }}", BOOL

    def signature(self, name: str) -> str:
        m = METHODS[name]
        parts = [f"{a.name}{'?' if a.default else ''}" for a in m.args]
        return f":{name}({', '.join(parts)})"

    @staticmethod
    def suggest(name: str) -> str:
        import difflib
        close = difflib.get_close_matches(name, list(METHODS) + list(STATE_METHODS), n=3)
        return f"; você quis dizer {', '.join(':' + c + '()' for c in close)}?" if close else ""
