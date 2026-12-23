"""Montagem do arquivo Rust final: struct de estado, funções públicas e classes."""
from __future__ import annotations

from .. import api
from ..api import BOOL, ENT, ID, NUM, STR, VEC
from .comum import rust_str
from .listas import e_lista


class Modulo:
    """Montagem do arquivo Rust final: struct de estado, funções públicas e classes."""

    def other_wrappers(self, events: set) -> list[str]:
        """Funções públicas dos scripts de item (estado por jogador) e de função (estado global)."""
        rust_in = {VEC: ("[f64; 3]", "{}"), STR: ("&str", "{}.to_string()"), ENT: ("rt::Ent", "{}"),
                   NUM: ("f64", "{}"), BOOL: ("bool", "{}"), api.FORM_VALUES: ("&crate::sm_form::Valores", "{}")}
        out = []
        for ev in sorted(events):
            spec = self.events[ev]
            extra = spec.params[1:]
            names = [f"p{i}" for i in range(len(extra))]
            if self.script_type == "func":
                params = ["e: rt::Ent"] + [f"{n}: {'String' if t == STR else rust_in[t][0]}" for n, t in zip(names, extra)]
                args = ["e"] + names
                key = "0"
                fn = "run"
            else:
                params = ["e: EntityRef"] + [f"{n}: {rust_in[t][0]}" for n, t in zip(names, extra)]
                args = ["Some(e)"] + [rust_in[t][1].format(n) for n, t in zip(names, extra)]
                key = "e.id()"
                fn = ev  # on_use, on_break...: "use" e "break" são palavras reservadas do Rust
            ret = f" -> Option<{api.RUST_TYPE[spec.returns]}>" if spec.returns else ""
            call = f"ev_{ev}(h, &mut st, {', '.join(args)})"
            out += [f"pub fn {fn}(h: &mut dyn ServerHost, {', '.join(params)}){ret} {{",
                    f"    let mut st = STATE.take({key});",
                    "    st.age = rt::now();" if self.script_type != "mob" else "",  # a do mob conta os ticks dele
                    f"    let r = {call};" if ret else f"    {call};",
                    f"    STATE.put({key}, st);"] + (["    r"] if ret else []) + ["}"]
        return out

    def light_wrappers(self, events: set) -> list[str]:
        """Funções públicas dos eventos de mob sem mundo: só o id da entidade e o estado do script."""
        rust_in = {ID: ("Option<u32>", "{}"), VEC: ("[f64; 3]", "{}"), STR: ("&str", "{}.to_string()"),
                   NUM: ("f64", "{}"), BOOL: ("bool", "{}")}
        out = []
        for ev in sorted(events):
            spec = self.events[ev]
            extra = [(f"p{i}", *rust_in[t]) for i, t in enumerate(spec.params[1:])]
            ret = f" -> Option<{api.RUST_TYPE[spec.returns]}>" if spec.returns else ""
            call = f"ev_{ev}({', '.join(['&mut st'] + [conv.format(n) for n, _, conv in extra])})"
            out += [f"pub fn {ev}({', '.join(['id: u32'] + [f'{n}: {t}' for n, t, _ in extra])}){ret} {{",
                    "    let mut st = STATE.take(id);",
                    f"    let r = {call};" if ret else f"    {call};",
                    "    STATE.put(id, st);"] + (["    r"] if ret else []) + ["}"]
        return out

    def class_structs(self) -> list[str]:
        """Uma struct Rust por classe; o objeto é `rt::Obj<K_Nome>` (referência, como uma tabela do Lua)."""
        out = []
        for name, info in self.classes.items():
            out.append(f"/// class {name} (Lua 5.4 Unbreakable)")
            out.append(f"pub struct K_{name} {{")
            for f, (typ, _) in info.fields.items():
                out.append(f"    pub f_{f}: {'Option<u32>' if typ == ENT else self.rt(typ)},")
            out += ["}", "", f"impl Default for K_{name} {{", "    fn default() -> Self {", "        Self {"]
            for f, (_, init) in info.fields.items():
                out.append(f"            f_{f}: {init},")
            out += ["        }", "    }", "}", ""]
        return out

    def module_source(self, events: set) -> str:
        consts = []
        for name, (typ, lit) in sorted(self.consts.items()):
            if e_lista(typ):  # cada leitura é uma cópia: o script nunca muda a constante
                consts.append(f"fn c_{name}() -> {self.rt(typ)} {{ {lit} }}")
                continue
            rtype = "&str" if typ == STR else api.RUST_TYPE[typ]
            consts.append(f"const C_{name}: {rtype} = {lit};")
        fields = ["    pub age: f64,"]
        inits = ["            age: 0.0,"]
        for name, (typ, init) in self.vars.items():
            rtype = "Option<u32>" if typ == ENT else self.rt(typ)
            fields.append(f"    pub v_{name}: {rtype},")
            inits.append(f"            v_{name}: {init},")
        n = len(self.cooldowns)
        fields.append(f"    pub cd: [f64; {n}],")
        inits.append(f"            cd: [0.0; {n}],")
        kind = self.kind
        if self.script_type == "interface":
            return self.interface_source(consts, fields, inits)
        wrappers = [
            "/// Um tick do servidor: conta a idade e roda o on_tick.",
            "pub fn tick(h: &mut dyn ServerHost, e: EntityRef) {",
            "    let mut st = STATE.take(e.id());",
            "    st.age += 1.0;",
            "    ev_on_tick(h, &mut st, Some(e));" if "on_tick" in events else "",
            "    STATE.put(e.id(), st);",
            "}",
        ]
        if "on_spawn" in events:
            wrappers += ["pub fn spawn(h: &mut dyn ServerHost, e: EntityRef) {",
                         "    let mut st = STATE.take(e.id());",
                         "    ev_on_spawn(h, &mut st, Some(e));",
                         "    STATE.put(e.id(), st);", "}"]
        if "on_death" in events:
            wrappers += ["pub fn death(h: &mut dyn ServerHost, e: EntityRef, fonte: &rt::Fonte) {",
                         "    let mut st = STATE.take(e.id());",
                         "    ev_on_death(h, &mut st, Some(e), fonte);",
                         "    STATE.put(e.id(), st);", "}"]
        if "on_hurt" in events:
            wrappers += ["pub fn hurt(id: u32, dano: f64, fonte: &rt::Fonte) -> Option<f64> {",
                         "    let mut st = STATE.take(id);",
                         "    let r = ev_on_hurt(&mut st, dano, fonte);",
                         "    STATE.put(id, st);", "    r", "}"]
        if "on_attack" in events:
            wrappers += ["pub fn attack(id: u32, alvo: u32, dano: f64, tipo: &str) -> Option<f64> {",
                         "    let mut st = STATE.take(id);",
                         "    let r = ev_on_attack(&mut st, Some(alvo), dano, tipo.to_string());",
                         "    STATE.put(id, st);", "    r", "}"]
        # Eventos com mundo (ServerHost): (evento, função pública, parâmetros, argumentos do ev_).
        full_extra = {
            "on_load": ("load", "", ""),
            "on_kill": ("kill", ", vitima: u32, tipo: &str", ", Some(vitima), tipo.to_string()"),
            "on_lightning": ("lightning", "", ""),
            "on_interact": ("interact", ", item: &str, jogador: rt::Ent", ", item.to_string(), jogador"),
            "on_mount": ("mount", ", veiculo: rt::Ent, montando: bool", ", veiculo, montando"),
            "on_ridden": ("ridden", ", passageiro: rt::Ent, montando: bool", ", passageiro, montando"),
            "on_tame": ("tame", ", jogador: rt::Ent", ", jogador"),
            "on_breed": ("breed", ", parceiro: rt::Ent, filhote: rt::Ent", ", parceiro, filhote"),
            "on_projectile": ("projectile", ", projetil: rt::Ent, tipo: &str", ", projetil, tipo.to_string()"),
            "on_equip": ("equip", ", encaixe: &str, item: &str", ", encaixe.to_string(), item.to_string()"),
            "on_xp_drop": ("xp_drop", ", quantidade: f64", ", quantidade"),
            "on_teleport": ("teleport", ", de: [f64; 3], para: [f64; 3]", ", de, para"),
        }
        for ev, (fn, params, args) in full_extra.items():
            if ev not in events:
                continue
            spec = self.events[ev]
            ret = f" -> Option<{api.RUST_TYPE[spec.returns]}>" if spec.returns else ""
            call = f"ev_{ev}(h, &mut st, Some(e){args})"
            wrappers += [f"pub fn {fn}(h: &mut dyn ServerHost, e: EntityRef{params}){ret} {{",
                         "    let mut st = STATE.take(e.id());",
                         f"    let r = {call};" if ret else f"    {call};",
                         "    STATE.put(e.id(), st);"] + (["    r"] if ret else []) + ["}"]
        # Eventos só com o estado: (função pública, parâmetros, argumentos, tipo devolvido).
        light = {
            "on_heal": ("heal", "quanto: f64", "quanto", "f64"),
            "on_fall": ("fall", "distancia: f64", "distancia", "f64"),
            "on_target": ("target", "alvo: Option<u32>", "alvo", "bool"),
            "on_knockback": ("knockback", "forca: f64", "forca", "f64"),
            "on_totem": ("totem", "", "", "bool"),
            "on_drown": ("drown", "dano: f64", "dano", "f64"),
        }
        for ev, (fn, params, args, rtype) in light.items():
            if ev not in events:
                continue
            sep = ", " if params else ""
            wrappers += [f"pub fn {fn}(id: u32{sep}{params}) -> Option<{rtype}> {{",
                         "    let mut st = STATE.take(id);",
                         f"    let r = ev_{ev}(&mut st{sep}{args});",
                         "    STATE.put(id, st);", "    r", "}"]
        novos = events & set(api.MOB_HOOK_EVENTS)
        wrappers += self.other_wrappers({ev for ev in novos if self.events[ev].full})
        wrappers += self.light_wrappers({ev for ev in novos if not self.events[ev].full})
        if self.script_type != "mob":
            wrappers = self.other_wrappers({ev for ev in events if self.events[ev].full})
            wrappers += self.light_wrappers({ev for ev in events if not self.events[ev].full})
        wrappers += ["pub fn leave(id: u32) {", "    STATE.remove(id);", "}",
                     "pub fn reset() {", "    STATE.reset();", "}"]
        return "\n".join([
            f"//! Gerado pelo StarlingNative a partir de {self.path}. Edite o script, não este arquivo.",
            "#![allow(unused_mut, unused_variables, unused_assignments, unused_parens, unused_braces, unused_imports,",
            "         unreachable_code, non_snake_case, non_camel_case_types, non_upper_case_globals, dead_code, clippy::all)]",
            "",
            "use crate::sm_rt as rt;",
            "use mod_api::{EntityRef, ServerHost};",
            "",
            f"pub const KIND: &str = {rust_str(kind)};",
            f"const MOD_ID: &str = {rust_str(self.mod_id)};",
            *consts,
            "",
            *self.class_structs(),
            "pub struct St {",
            *fields,
            "}",
            "",
            "impl Default for St {",
            "    fn default() -> Self {",
            "        Self {",
            *inits,
            "        }",
            "    }",
            "}",
            "",
            "pub static STATE: rt::Table<St> = rt::Table::new();",
            "",
            *[w for w in wrappers if w != ""],
            "",
            *self.event_sources,
            *self.helper_sources,
        ]) + "\n"

    def interface_source(self, consts: list[str], fields: list[str], inits: list[str]) -> str:
        """Script de interface: roda no jogo do jogador, a cada quadro, sem mundo; um estado só."""
        return "\n".join([
            f"//! Gerado pelo StarlingNative a partir de {self.path}. Edite o script, não este arquivo.",
            "//! Roda no jogo do jogador (cliente), a cada quadro: só desenha.",
            "#![allow(unused_mut, unused_variables, unused_assignments, unused_parens, unused_braces, unused_imports,",
            "         unreachable_code, non_snake_case, non_camel_case_types, non_upper_case_globals, dead_code, clippy::all)]",
            "",
            "use std::sync::Mutex;",
            "",
            "use crate::sm_rt as rt;",
            "",
            f"const MOD_ID: &str = {rust_str(self.mod_id)};",
            *consts,
            "",
            *self.class_structs(),
            "pub struct St {",
            *fields,
            "}",
            "",
            "impl Default for St {",
            "    fn default() -> Self {",
            "        Self {",
            *inits,
            "        }",
            "    }",
            "}",
            "",
            "static STATE: Mutex<Option<St>> = Mutex::new(None); // devtools: processo (limpo no logout)",
            "",
            "pub fn desenhar(tela: &mut crate::sm_ui::Tela<'_>, d: &crate::sm_ui::Estado, j: &crate::sm_ui::Jogador) {",
            "    let mut g = STATE.lock().unwrap_or_else(|p| p.into_inner());",
            "    let st = g.get_or_insert_with(St::default);",
            "    ev_on_draw(st, tela, d, j);",
            "}",
            "",
            "pub fn reset() {",
            "    *STATE.lock().unwrap_or_else(|p| p.into_inner()) = None;",
            "}",
            "",
            *self.event_sources,
            *self.helper_sources,
        ]) + "\n"
