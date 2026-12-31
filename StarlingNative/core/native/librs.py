"""Monta o `src/lib.rs` e o `Cargo.toml` do mod gerado.

Junta três coisas, cada uma só quando o addon usa:
- renderizadores GeckoLib dos mobs (com a cópia embutida da RustGeckoLib);
- `invulnerable = true` dos mobs (dano zerado);
- scripts Lua traduzidos (`src/script_<mob>.rs` + `src/sm_rt.rs`).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from . import ganchos
from ..behaviors.controls import SERVER_STATES, STATE_ORDER
from ..script.gerador import ScriptResult, rust_str


@dataclass
class GeckoMob:
    entity_id: str  # namespace:id
    model: str  # namespace:geo/...geo.json
    texture: str  # namespace:entity/...
    animation: str  # namespace:animations/...animation.json
    states: dict  # estado -> (nome da animação no JSON, modo loop/once/hold)
    controller: str = "locomotion"
    transition_ticks: int = 5
    speed: float = 1.0
    easing: str | None = None
    run_threshold: float = 0.6
    order: tuple = ()  # vazio = STATE_ORDER
    triggers: dict = field(default_factory=dict)  # nome -> (animação, modo)
    trigger_transition: int = 2
    trigger_bones: dict = field(default_factory=dict)  # nome do gatilho -> só estes ossos
    render: str = ""  # as chamadas de [render] que core/behaviors/render.py monta
    head_bone: str | None = None
    death_rotation: float | None = None
    keyframe_sounds: bool = True
    hurt_tint: bool = True
    glow: str | None = None  # sprite da camada que brilha ([visual].glow)
    billboard: bool = False  # sempre de frente para quem olha ([visual].billboard)
    translucent: bool = False  # mistura com o que está atrás, como vidro ([visual].translucent)
    held_items: list = field(default_factory=list)  # [(secundária, osso, lugar, giro, escala, desenho)]
    variants: list = field(default_factory=list)  # [core.behaviors.variants.Variant], com ids de asset
    layer_options: list = field(default_factory=list)  # [(camada, opção, sprite, brilha, região)]


@dataclass
class MobRule:
    """[entity] size/persistent/convert/immune: hooks gerados para o tipo `kind`."""
    kind: str
    size: tuple | None = None  # (largura, altura, olhos)
    persistent: bool = False
    no_convert: bool = False
    immune: list = field(default_factory=list)


# Estados de animação: condição Rust sobre o `AnimationState` da RustGeckoLib.
_LIVING = "s.entity.and_then(|e| e.living.as_ref())"
_POSE = _LIVING + ".is_some_and(|l| matches!(l.pose, mod_api::Pose::{}))"
STATE_CONDITIONS = {
    "dead": f"{_LIVING}.is_some_and(|l| l.death_time > 0.0)",
    "hurt": f"{_LIVING}.is_some_and(|l| l.has_red_overlay)",
    "in_water": f"{_LIVING}.is_some_and(|l| l.is_in_water)",
    "baby": f"{_LIVING}.is_some_and(|l| l.is_baby)",
    "crouching": _POSE.format("Crouching"),
    "sleeping": _POSE.format("Sleeping"),
    "swimming": _POSE.format("Swimming"),
    "sitting": _POSE.format("Sitting"),
    "flying": _POSE.format("FallFlying"),
    "running": "s.limb_swing_amount.abs() > {run}_f32",
    "moving": "s.is_moving()",
    "looking_up": f"{_LIVING}.is_some_and(|l| l.x_rot < -30.0)",
    "looking_down": f"{_LIVING}.is_some_and(|l| l.x_rot > 30.0)",
    "upside_down": f"{_LIVING}.is_some_and(|l| l.is_upside_down)",
    "roaring": _POSE.format("Roaring"),
    "sniffing": _POSE.format("Sniffing"),
    "emerging": _POSE.format("Emerging"),
    "digging": _POSE.format("Digging"),
    "long_jumping": _POSE.format("LongJumping"),
    "spinning": _POSE.format("SpinAttack"),
    **{nome: f'sm_estado::tem(s.entity_id, "{nome}")' for nome in SERVER_STATES},
}
_PLAY = {"loop": "loop_anim", "once": "play_once_anim", "hold": "hold_anim"}
_RAW = {"loop": "RawAnimation::looping({})", "once": "RawAnimation::begin().then_play_once({})",
        "hold": "RawAnimation::begin().then_play_and_hold({})"}


@dataclass
class NativeParts:
    mod_id: str
    gecko: list = field(default_factory=list)  # [GeckoMob]
    gecko_armor: list = field(default_factory=list)  # [(modelo, sprite, [itens])] de [armor] model
    hitboxes: dict = field(default_factory=dict)  # mob -> [(lado, altura, frente, tamanho, dano)] (src/sm_parte.rs)
    block_sounds: dict = field(default_factory=dict)  # id do bloco -> os sons próprios (quebrar, pisar, pôr, bater, cair)
    block_xp: dict = field(default_factory=dict)  # id do bloco -> (mínimo, máximo) de experiência
    block_reverts: dict = field(default_factory=dict)  # id do bloco -> (bloco a que volta, 1 chance em N)
    damage_bonus: list = field(default_factory=list)  # [(item, alvo ou #tag, quanto)]
    invulnerable: list = field(default_factory=list)  # ["namespace:id"]
    scripts: list = field(default_factory=list)  # [ScriptResult]
    strip_ai: list = field(default_factory=list)  # [(namespace:id, tira goals, tira alvos)]
    vanilla: list = field(default_factory=list)  # [core.vanilla.VanillaMob]
    items: list = field(default_factory=list)  # [ScriptResult] scripts de item (kind = id do item)
    blocks: list = field(default_factory=list)  # [ScriptResult] scripts de bloco (kind = id do bloco)
    funcs: list = field(default_factory=list)  # [(core.func.Func, ScriptResult)]
    overlays: list = field(default_factory=list)  # [core.overlays.Overlay]
    uses_overlay: bool = False
    title: bool = False  # behavior/title/ (src/sm_titulo.rs)
    uis: list = field(default_factory=list)  # [core.hud.Hud] (behavior/hud/)
    forms: list = field(default_factory=list)  # [core.forms.Form] (src/sm_form.rs)
    form_scripts: list = field(default_factory=list)  # [(índice do menu, ScriptResult)]
    professions: list = field(default_factory=list)  # [core.behaviors.professions.Profession]
    loot_extras: list = field(default_factory=list)  # [(saque do jogo, grupo)] (core.behaviors.loot)
    projectiles: list = field(default_factory=list)  # [core.projectiles.Projectile] (src/sm_projetil.rs)
    projectile_scripts: list = field(default_factory=list)  # [(índice do projétil, ScriptResult)]
    uses_toast: bool = False  # scripts chamam :toast() (src/sm_aviso.rs)
    modules: set = field(default_factory=set)  # de api.METHOD_MODULES que os scripts usam (src/sm_<nome>.rs)
    armor_bonus: bool = False  # algum [armor.set_bonus] (src/sm_armadura.rs)
    uses_boss: bool = False  # scripts chamam :show_boss_bar() (src/sm_boss.rs)
    block_storage: dict = field(default_factory=dict)  # id do bloco -> espaços (storage)
    block_features: dict = field(default_factory=dict)  # id do bloco -> (gira, altura do assento ou None)
    uses_seat: bool = False  # scripts chamam :sit()/:is_seated() (src/sm_bloco.rs)
    uses_ui: bool = False  # scripts chamam :show_hud()/:set_hud_value()...
    ui_scripts: dict = field(default_factory=dict)  # índice do HUD -> módulo do on_draw
    effects: list = field(default_factory=list)  # [core.effects.Effect]
    effect_scripts: list = field(default_factory=list)  # [(Effect, ScriptResult)]
    uses_effect_color: bool = False
    uses_photo: bool = False  # scripts chamam :take_photo() (src/sm_foto.rs)
    uses_photo_view: bool = False  # scripts chamam :show_photo_list() (foto desenhada no HUD)
    uses_anim: bool = False  # scripts chamam :play_animation()/:stop_animation()
    mob_rules: list = field(default_factory=list)  # [MobRule]
    forced_particles: bool = False  # alguma partícula com always_visible (src/sm_particula.rs)
    config: object = None  # core.conf.Config (behavior/conf/config.toml)
    spectator_shaders: list = field(default_factory=list)  # [(entidade, efeito)] de [entity] spectator_shader
    shader_levels: dict = field(default_factory=dict)  # filtro -> níveis de força
    uses_pack: bool = False  # assets/shaderpack/ (src/sm_pack.rs)

    @property
    def server_states(self) -> dict:
        """Mobs com situações de animação que o servidor calcula: id -> nomes (src/sm_estado.rs)."""
        usadas = {m.entity_id: [n for n in SERVER_STATES if n in m.states] for m in self.gecko}
        return {i: nomes for i, nomes in usadas.items() if nomes}

    @property
    def variants(self) -> bool:
        """Algum mob tem outras aparências (src/sm_variante.rs)."""
        return any(m.variants or m.layer_options for m in self.gecko)

    @property
    def seats(self) -> dict:
        return {i: s for i, (_, s) in self.block_features.items() if s is not None}

    @property
    def uses_bloco(self) -> bool:
        return self.uses_seat or any(g or s is not None for g, s in self.block_features.values())

    @property
    def needed(self) -> bool:
        return bool(self.gecko or self.gecko_armor or self.hitboxes or self.damage_bonus or self.block_xp or self.block_sounds or self.block_reverts or self.invulnerable or self.scripts or self.strip_ai or self.items or self.blocks
                    or self.funcs or self.form_scripts or self.professions or self.projectiles
                    or self.uses_overlay or self.title or self.uis or self.effect_scripts or self.config or self.uses_effect_color or self.mob_rules
                    or self.armor_bonus or self.uses_photo or self.uses_bloco or self.block_storage
                    or self.spectator_shaders or self.shader_levels or self.uses_pack or self.forced_particles
                    or any(e.particle or e.particle_color is not None for e in self.effects)
                    or any(v.attributes or v.add_drops for v in self.vanilla))


def tipos_com_tick(parts, scripts) -> list[str]:
    """Os mobs do mod que precisam de um tick no servidor (src/sm_tick.rs)."""
    return sorted({s.kind for s in scripts} | set(parts.server_states) | set(parts.hitboxes))


def cargo_toml(mod_id: str, version: str) -> str:
    return (
        "[package]\n"
        f'name = "mod-{mod_id.replace("_", "-")}"\n'
        f'version = "{version}"\n'
        'edition = "2024"\n\n'
        "[dependencies]\n"
        'sunrise-mod-api = { path = ".sunrise/sdk/api/crates/sunrise-mod-api" }\n'
    )


def armor_table(sets: list) -> str:
    """Os conjuntos de armadura (core.behaviors.armor.ArmorSet) como a lista de sm_armadura."""
    lugar = {"head": "Head", "chest": "Chest", "legs": "Legs", "feet": "Feet"}
    linhas = []
    for c in sets:
        pecas = ", ".join(
            f"(EquipmentSlot::{r}, &[{', '.join(json.dumps(p.item) for p in c.pieces if p.slot == s)}])"
            for s, r in lugar.items() if any(p.slot == s for p in c.pieces))
        bonus = ", ".join(f"({json.dumps(e)}, {n})" for e, n in c.bonus)
        linhas.append(f"\n    Conjunto {{ material: {json.dumps(c.material)}, pecas: &[{pecas}], bonus: &[{bonus}] }},")
    return "".join(linhas) + ("\n" if linhas else "")


def _controller(m: GeckoMob) -> str:
    branches = []
    for state in (m.order or STATE_ORDER):
        if state in m.states:
            anim, mode = m.states[state]
            cond = STATE_CONDITIONS[state].replace("{run}", repr(float(m.run_threshold)))
            branches.append(f"if {cond} {{ s.{_PLAY[mode]}({json.dumps(anim)}) }}")
    anim, mode = m.states["idle"]
    fallback = f"s.{_PLAY[mode]}({json.dumps(anim)})"
    body = " else ".join(branches + [f"{{ {fallback} }}"]) if branches else fallback
    out = (f"AnimationController::new({json.dumps(m.controller)}, {m.transition_ticks}, "
           f"|s: &mut AnimationState<'_>| {body})")
    if m.speed != 1.0:
        out += f"\n                    .speed({float(m.speed)!r})"
    if m.easing:
        out += f"\n                    .override_easing(Easing::from_name({json.dumps(m.easing)}))"
    return out


def _renderer_extras(m: GeckoMob) -> str:
    """Gatilhos e opções do [render] dos controls. Os gatilhos ficam no controlador "acoes", um de cada
    vez; os que têm `bones` ganham um controlador só deles, por cima, e tocam junto com os outros."""
    out = ""
    groups = [("acoes", (), {n: t for n, t in m.triggers.items() if n not in m.trigger_bones})]
    groups += [(f"acoes_{n}", bones, {n: m.triggers[n]}) for n, bones in m.trigger_bones.items() if n in m.triggers]
    for name, bones, triggers in groups:
        if not triggers:
            continue
        only = f"\n                    .only_bones(&[{', '.join(json.dumps(b) for b in bones)}])" if bones else ""
        fade = f"\n                    .fade_out({m.trigger_transition})" if m.trigger_transition else ""
        trig = "".join(f"\n                    .triggerable({json.dumps(n)}, {_RAW[mode].format(json.dumps(a))})"
                       for n, (a, mode) in sorted(triggers.items()))
        out += (f"\n                .controller(AnimationController::triggers_only({json.dumps(name)}, {m.trigger_transition})"
                f"{only}{fade}{trig})")
    if m.glow:
        out += f"\n                .glow_layer({json.dumps(m.glow)})"
    if m.billboard:
        out += "\n                .billboard(true)"
    for off, bone, place, turn, scale, mode in m.held_items:
        out += (f"\n                .at_bone({json.dumps(bone)}, |e, draw| sm_mao::desenhar(e, draw, &sm_mao::Ajuste {{ "
                f"secundaria: {str(off).lower()}, lugar: {[float(n) for n in place]}, giro: {[float(n) for n in turn]}, "
                f"escala: {float(scale)!r}, modo: mod_api::ItemDisplayContext::{mode} }}))")
    if m.variants or m.layer_options:
        out += f"\n                .look_for(|e| sm_variante::aparencia({json.dumps(m.entity_id)}, e))"
    if m.head_bone:
        out += f"\n                .head_bone({json.dumps(m.head_bone)})"
    if m.death_rotation is not None:
        out += f"\n                .death_rotation({float(m.death_rotation)!r})"
    if not m.keyframe_sounds:
        out += "\n                .auto_sounds(false)"
    if not m.hurt_tint:
        out += "\n                .hurt_tint(false)"
    return out + m.render


def _dispatch(scripts: list, event: str, id_expr: str, call: str, indent: str = "        ") -> str:
    """`match` pelo índice do script dono da entidade (para eventos que não trazem o tipo)."""
    arms = "\n".join(f"{indent}    Some({i}) => {call.format(m=s.module)}," for i, s in enumerate(scripts)
                     if event in s.events)
    return f"{indent}match sm_rt::kind_of({id_expr}) {{\n{arms}\n{indent}    _ => None,\n{indent}}}"


def _more_events(scripts: list, methods: list, imports: set, hitboxes: bool = False) -> None:
    """Hooks dos eventos on_lightning, on_interact, on_heal, on_fall e on_target."""
    has = lambda ev: any(ev in s.events for s in scripts)  # noqa: E731
    if has("on_lightning"):
        imports.add("EntityStruckByLightningEvent")
        arms = "\n".join(f"            Some({i}) => {s.module}::lightning(host, event.entity),"
                         for i, s in enumerate(scripts) if "on_lightning" in s.events)
        methods.append(
            "    fn entity_struck_by_lightning(&self, host: &mut dyn ServerHost, event: &mut EntityStruckByLightningEvent) -> Flow {\n"
            "        match sm_rt::kind_of(event.entity.id()) {\n"
            f"{arms}\n            _ => {{}}\n        }}\n        Flow::Continue\n    }}")
    if has("on_interact"):
        imports |= {"EntityInteractEvent", "Hand", "InteractionResult"}
        arms = "\n".join(
            f"        if {'tipo' if hitboxes else 'event.kind'} == {s.module}::KIND && {s.module}::interact(host, e, &item, jogador) == Some(true) {{\n"
            "            return Some(InteractionResult::Success);\n        }"
            for s in scripts if "on_interact" in s.events)
        methods.append(
            "    /// Clique direito no mob (mão principal, no servidor).\n"
            "    fn entity_interact(&self, host: HostSide<'_>, event: &mut EntityInteractEvent<'_>) -> Option<InteractionResult> {\n"
            "        let HostSide::Server(host) = host else { return None };\n"
            "        if event.hand != Hand::Main {\n            return None;\n        }\n"
            + ("        // Clicar numa parte do corpo vale como clicar no mob.\n"
               "        let e = sm_parte::dono(&*host, event.entity as u32).or_else(|| host.entity(event.entity as u32))?;\n"
               "        let tipo = sm_rt::type_of(&*host, Some(e));\n"
               "        // Quem está montado mira por entre as partes: o clique segue para o item na mão.\n"
               "        if e.id() != event.entity as u32\n"
               "            && sm_rt::quem_clicou(&*host, e).and_then(|j| j.vehicle(&*host)).is_some_and(|v| v.id() == e.id())\n"
               "        {\n            return None;\n        }\n" if hitboxes else
               "        let e = host.entity(event.entity as u32)?;\n") +
            "        let item = event\n            .stack\n            .and_then(|s| s.item().id(&*host).map(str::to_string))\n"
            "            .unwrap_or_else(|| \"minecraft:air\".to_string());\n"
            "        let jogador = sm_rt::quem_clicou(&*host, e);\n"
            f"{arms}\n        None\n    }}")
    if has("on_heal"):
        imports |= {"LivingHealEvent", "LoopContext"}
        methods.append(
            "    fn living_heal(&self, _: &dyn LoopContext, event: &mut LivingHealEvent<'_>) -> Flow {\n"
            "        let novo = " + _dispatch(scripts, "on_heal", "event.entity", "{m}::heal(event.entity, event.amount as f64)").lstrip() + ";\n"
            "        match novo {\n            Some(c) if c <= 0.0 => Flow::Cancel,\n"
            "            Some(c) => {\n                event.amount = c as f32;\n                Flow::Continue\n            }\n"
            "            None => Flow::Continue,\n        }\n    }")
    if has("on_fall"):
        imports |= {"LivingFallEvent", "LoopContext"}
        methods.append(
            "    fn living_fall(&self, _: &dyn LoopContext, event: &mut LivingFallEvent<'_>) -> Flow {\n"
            "        let novo = " + _dispatch(scripts, "on_fall", "event.entity", "{m}::fall(event.entity, event.distance)").lstrip() + ";\n"
            "        match novo {\n            Some(d) if d <= 0.0 => Flow::Cancel,\n"
            "            Some(d) => {\n                event.distance = d;\n                Flow::Continue\n            }\n"
            "            None => Flow::Continue,\n        }\n    }")
    if has("on_target"):
        imports |= {"LivingChangeTargetEvent", "Host"}
        methods.append(
            "    fn living_change_target(&self, _: &dyn Host, event: &mut LivingChangeTargetEvent<'_>) -> Flow {\n"
            "        let Some(alvo) = event.new_target.as_ref().map(|l| l.id()) else { return Flow::Continue };\n"
            "        let id = event.mob.entity().id();\n"
            "        let aceita = " + _dispatch(scripts, "on_target", "id", "{m}::target(id, Some(alvo))").lstrip() + ";\n"
            "        if aceita == Some(false) {\n            return Flow::Cancel;\n        }\n        Flow::Continue\n    }")


# Nome do encaixe de equipamento como o script vê (on_equip).
_SLOT_NAMES = (
    "            mod_api::EquipmentSlot::MainHand => \"main\",\n"
    "            mod_api::EquipmentSlot::OffHand => \"off\",\n"
    "            mod_api::EquipmentSlot::Head => \"head\",\n"
    "            mod_api::EquipmentSlot::Chest => \"chest\",\n"
    "            mod_api::EquipmentSlot::Legs => \"legs\",\n"
    "            mod_api::EquipmentSlot::Feet => \"feet\",\n"
    "            mod_api::EquipmentSlot::Body => \"body\",\n"
    "            mod_api::EquipmentSlot::Saddle => \"saddle\",\n")


def _mob_events_110(scripts: list, methods: list, imports: set) -> None:
    """Eventos de mob da 1.1.0: on_mount, on_ridden, on_tame, on_breed, on_projectile, on_equip,
    on_xp_drop, on_teleport, on_knockback, on_totem e on_drown."""
    has = lambda ev: [s for s in scripts if ev in s.events]  # noqa: E731
    if has("on_mount") or has("on_ridden"):
        imports |= {"EntityMountEvent", "Flow"}
        body = [f"        if event.kind == {s.module}::KIND\n"
                "            && let Some(e) = host.entity(event.entity)\n"
                f"            && {s.module}::mount(host, e, veiculo, event.mounting) == Some(false)\n"
                "        {\n            return Flow::Cancel;\n        }" for s in has("on_mount")]
        body += [f"        if event.vehicle_kind == {s.module}::KIND\n"
                 "            && let Some(e) = veiculo\n"
                 f"            && {s.module}::ridden(host, e, passageiro, event.mounting) == Some(false)\n"
                 "        {\n            return Flow::Cancel;\n        }" for s in has("on_ridden")]
        methods.append(
            "    /// on_mount (o mob sobe ou desce) e on_ridden (sobem ou descem do mob).\n"
            "    fn entity_mount(&self, host: &mut dyn ServerHost, event: &mut EntityMountEvent<'_>) -> Flow {\n"
            "        let veiculo = host.entity(event.vehicle);\n"
            "        let passageiro = host.entity(event.entity);\n"
            "        let _ = (veiculo, passageiro);\n"
            + "\n".join(body) + "\n        Flow::Continue\n    }")
    if has("on_tame"):
        imports |= {"AnimalTameEvent", "Flow"}
        body = "\n".join(
            f"        if event.kind == {s.module}::KIND && {s.module}::tame(host, e, jogador) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has("on_tame"))
        methods.append(
            "    /// on_tame: a tentativa de domar deu certo (antes de o mob ficar domado).\n"
            "    fn animal_tame(&self, host: &mut dyn ServerHost, event: &mut AnimalTameEvent<'_>) -> Flow {\n"
            "        let Some(e) = host.entity(event.entity) else { return Flow::Continue };\n"
            "        let jogador = host.entity(event.tamer_entity_id as u32);\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_breed"):
        imports |= {"EntityBreedEvent"}
        arms = "\n".join(f"            Some({i}) => {s.module}::breed(host, e, parceiro, filhote),"
                         for i, s in enumerate(scripts) if "on_breed" in s.events)
        methods.append(
            "    /// on_breed: dois mobs cruzaram.\n"
            "    fn entity_breed(&self, host: &mut dyn ServerHost, event: &mut EntityBreedEvent) {\n"
            "        let Some(e) = host.entity(event.parent) else { return };\n"
            "        let parceiro = host.entity(event.partner);\n"
            "        let filhote = event.child.and_then(|id| host.entity(id));\n"
            "        match sm_rt::kind_of(event.parent) {\n"
            f"{arms}\n            _ => {{}}\n        }}\n    }}")
    if has("on_projectile"):
        imports |= {"ProjectileImpactEvent", "Flow"}
        body = "\n".join(
            f"            if event.entity_kind == {s.module}::KIND && {s.module}::projectile(host, e, projetil, event.kind) == Some(false) {{\n"
            "                return Flow::Cancel;\n            }" for s in has("on_projectile"))
        methods.append(
            "    /// on_projectile: um projétil vai acertar o mob.\n"
            "    fn projectile_impact(&self, host: &mut dyn ServerHost, event: &mut ProjectileImpactEvent<'_>) -> Flow {\n"
            "        if let Some(e) = event.entity.and_then(|id| host.entity(id)) {\n"
            "            let projetil = host.entity(event.projectile);\n"
            f"{body}\n        }}\n        Flow::Continue\n    }}")
    if has("on_equip"):
        imports |= {"LivingEquipmentChangeEvent"}
        arms = "\n".join(f"            Some({i}) => {s.module}::equip(host, e, encaixe, &item),"
                         for i, s in enumerate(scripts) if "on_equip" in s.events)
        methods.append(
            "    /// on_equip: um encaixe do equipamento do mob mudou.\n"
            "    fn living_equipment_change(&self, host: &mut dyn ServerHost, event: &mut LivingEquipmentChangeEvent<'_>) {\n"
            "        let e = event.entity.entity();\n"
            "        let Some(dono) = sm_rt::kind_of(e.id()) else { return };\n"
            "        let item = event\n            .to\n            .as_ref()\n"
            "            .and_then(|v| v.item().id(&*host).map(str::to_string))\n"
            "            .unwrap_or_else(|| \"minecraft:air\".to_string());\n"
            "        let encaixe = match event.slot {\n" + _SLOT_NAMES + "        };\n"
            "        match Some(dono) {\n"
            f"{arms}\n            _ => {{}}\n        }}\n    }}")
    if has("on_xp_drop"):
        imports |= {"LivingExperienceDropEvent", "Flow"}
        body = "\n".join(
            f"        if event.kind == {s.module}::KIND\n"
            f"            && let Some(n) = {s.module}::xp_drop(host, e, f64::from(event.amount))\n"
            "        {\n            event.amount = n.max(0.0).round() as i32;\n        }" for s in has("on_xp_drop"))
        methods.append(
            "    /// on_xp_drop: o mob morreu e vai soltar experiência.\n"
            "    fn living_experience_drop(&self, host: &mut dyn ServerHost, event: &mut LivingExperienceDropEvent<'_>) -> Flow {\n"
            "        let Some(e) = host.entity(event.entity) else { return Flow::Continue };\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_teleport"):
        imports |= {"EntityTeleportEvent"}
        arms = "\n".join(f"            Some({i}) => {s.module}::teleport(host, e, event.from, event.to),"
                         for i, s in enumerate(scripts) if "on_teleport" in s.events)
        methods.append(
            "    /// on_teleport: o mob foi teleportado.\n"
            "    fn entity_teleport(&self, host: &mut dyn ServerHost, event: &mut EntityTeleportEvent<'_>) {\n"
            "        let Some(e) = host.entity(event.entity) else { return };\n"
            "        match sm_rt::kind_of(event.entity) {\n"
            f"{arms}\n            _ => {{}}\n        }}\n    }}")
    if has("on_knockback"):
        imports |= {"LivingKnockbackEvent", "LevelRandomHost", "Flow"}
        body = "\n".join(
            f"        if event.kind == {s.module}::KIND\n"
            f"            && let Some(f) = {s.module}::knockback(event.entity as u32, f64::from(event.strength))\n"
            "        {\n            if f <= 0.0 {\n                return Flow::Cancel;\n            }\n"
            "            event.strength = f as f32;\n        }" for s in has("on_knockback"))
        methods.append(
            "    /// on_knockback: o mob vai ser empurrado por um golpe.\n"
            "    fn living_knockback(&self, _: &mut dyn LevelRandomHost, event: &mut LivingKnockbackEvent<'_>) -> Flow {\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_totem"):
        imports |= {"LivingUseTotemEvent", "HitHost", "Flow"}
        body = "\n".join(
            f"        if event.kind == {s.module}::KIND && {s.module}::totem(event.entity as u32) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has("on_totem"))
        methods.append(
            "    /// on_totem: um totem vai salvar o mob.\n"
            "    fn living_use_totem(&self, _: &mut dyn HitHost, event: &mut LivingUseTotemEvent<'_>) -> Flow {\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_drown"):
        imports |= {"LivingDrownEvent", "LoopContext", "Flow"}
        body = "\n".join(
            f"        if event.kind == {s.module}::KIND\n"
            f"            && let Some(d) = {s.module}::drown(event.entity, f64::from(event.damage_amount))\n"
            "        {\n            if d <= 0.0 {\n                return Flow::Cancel;\n            }\n"
            "            event.damage_amount = d as f32;\n        }" for s in has("on_drown"))
        methods.append(
            "    /// on_drown: o mob vai tomar dano por afogamento.\n"
            "    fn living_drown(&self, _: &dyn LoopContext, event: &mut LivingDrownEvent<'_>) -> Flow {\n"
            f"{body}\n        Flow::Continue\n    }}")


# Itens da 1.1.0 que dividem o hook com gatilhos das funções: gatilho -> linhas do script.
def _item_extra_110(items: list, player_extra: dict) -> None:
    has = lambda ev: [s for s in items if ev in s.events]  # noqa: E731
    for s in has("on_toss"):
        player_extra.setdefault("toss", []).append(
            "        if let Some(p) = host.player(event.player) {\n"
            "            let id = event\n                .item\n"
            "                .with_stack(&*host, |v| v.item().id(&*host).map(str::to_string))\n"
            "                .flatten()\n                .unwrap_or_default();\n"
            f"            if id == {s.module}::KIND && {s.module}::on_toss(host, p.entity()) == Some(false) {{\n"
            "                return Flow::Cancel;\n            }\n        }")
    for s in has("on_pickup"):
        player_extra.setdefault("pickup_item", []).append(
            f"        if sm_rt::stack_id(&*host, event.original) == {s.module}::KIND\n"
            "            && let Some(p) = host.player(event.player)\n        {\n"
            f"            {s.module}::on_pickup(host, p.entity(), f64::from(event.original.count()));\n        }}")
    for s in has("on_craft"):
        player_extra.setdefault("craft", []).append(
            f"        if sm_rt::stack_id(&*host, event.stack) == {s.module}::KIND\n"
            "            && let Some(p) = host.player(event.player)\n        {\n"
            f"            {s.module}::on_craft(host, p.entity(), f64::from(event.stack.count()));\n        }}")
    for s in has("on_select"):
        player_extra.setdefault("hotbar", []).append(
            "        if let Some(p) = host.player(event.player)\n"
            f"            && sm_rt::held_item(&*host, Some(p.entity())) == {s.module}::KIND\n        {{\n"
            f"            {s.module}::on_select(host, p.entity(), f64::from(event.new_slot + 1));\n        }}")


def _item_events_110(items: list, methods: list, imports: set) -> None:
    """Eventos de item da 1.1.0 com hook próprio: on_use_start, on_using, on_release, on_smelt,
    on_broken e on_critical."""
    has = lambda ev: [s for s in items if ev in s.events]  # noqa: E731
    jogador = ("        let HostSide::Server(host) = host else { return Flow::Continue };\n"
               "        let Some(e) = event.entity.and_then(|id| host.entity(id as u32)) else { return Flow::Continue };\n"
               "        if host.living(e).and_then(|l| l.player(&*host)).is_none() {\n"
               "            return Flow::Continue;\n        }\n"
               "        let id = sm_rt::stack_id(&*host, event.stack);\n")
    if has("on_use_start"):
        imports |= {"HostSide", "Flow", "LivingEntityUseItemStartEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND && {s.module}::on_use_start(host, e) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has("on_use_start"))
        methods.append(
            "    /// on_use_start: o jogador começou a usar o item.\n"
            "    fn living_entity_use_item_start(&self, host: HostSide<'_>, event: &mut LivingEntityUseItemStartEvent<'_>) -> Flow {\n"
            + jogador + f"{body}\n        Flow::Continue\n    }}")
    if has("on_using"):
        imports |= {"HostSide", "Flow", "LivingEntityUseItemTickEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND {{\n"
            f"            {s.module}::on_using(host, e, f64::from(event.duration));\n        }}" for s in has("on_using"))
        methods.append(
            "    /// on_using: a cada tick de uso (só observa: cancelar aqui terminaria o uso, como comer).\n"
            "    fn living_entity_use_item_tick(&self, host: HostSide<'_>, event: &mut LivingEntityUseItemTickEvent<'_>) -> Flow {\n"
            + jogador + f"{body}\n        Flow::Continue\n    }}")
    if has("on_release"):
        imports |= {"HostSide", "Flow", "LivingEntityUseItemStopEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND && {s.module}::on_release(host, e, f64::from(event.duration)) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has("on_release"))
        methods.append(
            "    /// on_release: o jogador soltou o uso antes do fim (o arco atira aqui).\n"
            "    fn living_entity_use_item_stop(&self, host: HostSide<'_>, event: &mut LivingEntityUseItemStopEvent<'_>) -> Flow {\n"
            + jogador + f"{body}\n        Flow::Continue\n    }}")
    if has("on_smelt"):
        imports |= {"HostSide", "ItemSmeltedEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND {{\n"
            f"            {s.module}::on_smelt(host, e, quantos);\n        }}" for s in has("on_smelt"))
        methods.append(
            "    /// on_smelt: o jogador tirou o item pronto da fornalha.\n"
            "    fn item_smelted(&self, host: HostSide<'_>, event: &mut ItemSmeltedEvent<'_>) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        let e = event.player.entity();\n"
            "        let id = event.stack.item().id(&*host).unwrap_or(\"\").to_string();\n"
            "        let quantos = f64::from(event.amount_removed);\n"
            f"{body}\n    }}")
    if has("on_broken"):
        imports |= {"HostSide", "PlayerDestroyItemEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND {{\n            {s.module}::on_broken(host, e);\n        }}"
            for s in has("on_broken"))
        methods.append(
            "    /// on_broken: o item quebrou de tanto uso.\n"
            "    fn player_destroy_item(&self, host: HostSide<'_>, event: &mut PlayerDestroyItemEvent<'_>) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        let Some(e) = host.entity(event.player_entity_id as u32) else { return };\n"
            "        let id = sm_rt::stack_id(&*host, event.original);\n"
            f"{body}\n    }}")
    if has("on_critical"):
        imports |= {"HostSide", "CriticalHitEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND\n"
            f"            && let Some(m) = {s.module}::on_critical(host, e, event.target_kind, f64::from(event.damage_multiplier))\n"
            "        {\n            event.damage_multiplier = m.max(0.0) as f32;\n        }" for s in has("on_critical"))
        methods.append(
            "    /// on_critical: golpe crítico com o item na mão (só no servidor).\n"
            "    fn critical_hit(&self, host: HostSide<'_>, event: &mut CriticalHitEvent<'_>) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        if !event.critical {\n            return;\n        }\n"
            "        let Some(p) = host.players().acting_player() else { return };\n"
            "        let e = p.entity();\n"
            "        let id = sm_rt::held_item(&*host, Some(e));\n"
            f"{body}\n    }}")


COMMAND_HELPERS = """/// Argumentos dos comandos das funções.
#[allow(dead_code)] // só os tipos que os comandos usam
fn arg_txt(c: &CommandInvocation, nome: &str) -> String {
    match c.argument(nome) {
        Some(CommandArgumentValue::String(s)) => s.clone(),
        _ => String::new(),
    }
}

#[allow(dead_code)] // só os tipos que os comandos usam
fn arg_num(c: &CommandInvocation, nome: &str) -> f64 {
    match c.argument(nome) {
        Some(CommandArgumentValue::Integer(v)) => f64::from(*v),
        Some(CommandArgumentValue::Long(v)) => *v as f64,
        Some(CommandArgumentValue::Number(v)) => *v,
        _ => 0.0,
    }
}

#[allow(dead_code)] // só os tipos que os comandos usam
fn arg_bool(c: &CommandInvocation, nome: &str) -> bool {
    matches!(c.argument(nome), Some(CommandArgumentValue::Boolean(true)))
}

/// Quem rodou o comando (None no console e em blocos de comando).
fn quem(s: &CommandSource) -> Option<mod_api::EntityRef> {
    match s {
        CommandSource::Player { player, .. } => Some(player.entity()),
        _ => None,
    }
}"""


def _defaults(fn) -> str:
    from ..script.api import RUST_DEFAULT
    return "".join(f", {RUST_DEFAULT[t]}" for t in fn.arg_types)


# Gatilho de função -> (hook do Starling, evento, condição antes de rodar). Todos trazem `event.player`.
# A condição usa `{ret}` no lugar do valor de saída (o hook pode devolver Flow).
PLAYER_HOOKS = {
    "sleep": ("can_player_sleep", "CanPlayerSleepEvent",
              "        if event.problem.is_some() {{\n            return{ret};\n        }}\n"),
    "wake": ("player_bed_leave", "PlayerBedLeaveEvent", ""),
    "join": ("player_logged_in", "PlayerLoggedInEvent", ""),
    "leave": ("player_logged_out", "PlayerLoggedOutEvent", ""),
    "respawn": ("player_respawned", "PlayerRespawnedEvent", ""),
    "dimension": ("player_changed_dimension", "PlayerChangedDimensionEvent", ""),
    "craft": ("item_crafted", "ItemCraftedEvent", ""),
    "level_up": ("player_level_change", "PlayerLevelChangeEvent",
                 "        if event.to <= event.from {{\n            return{ret};\n        }}\n"),
    "advancement": ("player_advancement_done", "PlayerAdvancementDoneEvent", ""),
    "toss": ("item_toss", "ItemTossEvent", ""),
    "chat": ("server_chat", "ServerChatEvent", ""),
    "enchant": ("player_enchant_item", "PlayerEnchantItemEvent", ''),
    "brew": ("player_brewed_potion", "PlayerBrewedPotionEvent", ''),
    "smith": ("player_item_smithed", "PlayerItemSmithedEvent", ''),
    "anvil": ("anvil_craft_post", "AnvilCraftPostEvent", ''),
    "shear": ("player_shear_entity", "PlayerShearEntityEvent", ''),
    "gamemode": ("player_game_mode_changed", "PlayerGameModeChangedEvent", ''),
    "teleport": ("player_teleported", "PlayerTeleportedEvent", ''),
    "sprint": ("player_sprint", "PlayerSprintEvent", '        if !event.sprinting {{\n            return{ret};\n        }}\n'),
    "fly": ("player_toggle_flight", "PlayerToggleFlightEvent", '        if !event.flying {{\n            return{ret};\n        }}\n'),
    "elytra_boost": ("player_elytra_boost", "PlayerElytraBoostEvent", ''),
    "riptide": ("player_riptide", "PlayerRiptideEvent", ''),
    "egg": ("player_egg_throw", "PlayerEggThrowEvent", ''),
    "bucket_mob": ("player_bucket_entity", "PlayerBucketEntityEvent", ''),
    "open_container": ("player_container_open", "PlayerContainerOpenEvent", ''),
    "pickup_xp": ("pickup_xp", "PickupXpEvent", ''),
    "set_spawn": ("player_set_spawn", "PlayerSetSpawnEvent", ''),
    "swap_hands": ("player_swap_hands", "PlayerSwapHandsEvent", ''),
    "name_entity": ("player_name_entity", "PlayerNameEntityEvent", ''),
    "recipe_unlock": ("player_recipe_discovered", "PlayerRecipeDiscoveredEvent", ''),
    "mend": ("player_item_mend", "PlayerItemMendEvent", ''),
    "bed_enter": ("player_bed_enter", "PlayerBedEnterEvent", ''),
    "deep_sleep": ("player_deep_sleep", "PlayerDeepSleepEvent", ''),
    "fish": ("player_fish", "PlayerFishEvent", '        if !(event.state == 2) {{\n            return{ret};\n        }}\n'),
    "sign_book": ("player_edit_book", "PlayerEditBookEvent", '        if !(event.signing) {{\n            return{ret};\n        }}\n'),
    "pickup_item": ("item_picked_up_post", "ItemPickedUpPostEvent", ''),
    "pickup_arrow": ("player_pickup_arrow", "PlayerPickupArrowEvent", ''),
    "bucket_empty": ("bucket_empty", "BucketEmptyEvent", ''),
    "ignite_creeper": ("creeper_ignite", "CreeperIgniteEvent", ''),
    "place_hanging": ("hanging_place", "HangingPlaceEvent", ''),
    "sign_edit": ("sign_changed", "SignChangedEvent", ''),
    "trade": ("trade_select", "TradeSelectEvent", ''),
    "shield_disabled": ("player_shield_disable", "PlayerShieldDisableEvent", ''),
    "hotbar": ("player_switch_hotbar_slot_post", "PlayerSwitchHotbarSlotPostEvent", ''),
    "xp_gain": ("player_xp_change", "PlayerXpChangeEvent", '        if !(event.amount > 0) {{\n            return{ret};\n        }}\n'),
    "armor_stand": ("armor_stand_manipulate", "ArmorStandManipulateEvent", ''),
    "unleash": ("player_unleash_entity", "PlayerUnleashEntityEvent", ''),
    "lectern_book": ("player_insert_lectern_book", "PlayerInsertLecternBookEvent", ''),
    "item_frame": ("player_item_frame_change", "PlayerItemFrameChangeEvent", ''),
    "flower_pot": ("player_flower_pot_manipulate", "PlayerFlowerPotManipulateEvent", ''),
    "bow_draw": ("arrow_nock", "ArrowNockEvent", ''),
    # 1.1.0: só hooks cuja documentação vale para quem joga sozinho (os "A guest's ..." ficaram de fora)
    "stop_digging": ("block_damage_abort", "BlockDamageAbortEvent", ''),
    "creative_item": ("creative_slot", "CreativeSlotEvent", ''),
    "grindstone": ("grindstone_take", "GrindstoneTakeEvent", ''),
    "advancement_step": ("player_advancement_progress", "PlayerAdvancementProgressEvent",
                         '        if !matches!(event.progress_type, mod_api::ProgressType::Grant) {{\n            return{ret};\n        }}\n'),
    "swing": ("player_attack_cooldown_reset", "PlayerAttackCooldownResetEvent", ''),
    "beacon": ("player_change_beacon_effect", "PlayerChangeBeaconEffectEvent", ''),
    "item_cooldown": ("player_item_cooldown", "PlayerItemCooldownEvent", ''),
    "lectern_page": ("player_lectern_page_change", "PlayerLecternPageChangeEvent", ''),
    "loom": ("player_loom_pattern_select", "PlayerLoomPatternSelectEvent", ''),
    "map": ("player_map_filled", "PlayerMapFilledEvent", ''),
    "open_sign": ("player_open_sign", "PlayerOpenSignEvent", ''),
    "pick_block": ("player_pick_item", "PlayerPickItemEvent", ''),
    "recipe_book": ("player_recipe_book_click", "PlayerRecipeBookClickEvent", ''),
    "spectate": ("player_start_spectating_entity", "PlayerStartSpectatingEntityEvent", ''),
    "stonecutter": ("player_stonecutter_recipe_select", "PlayerStonecutterRecipeSelectEvent", ''),
    "lectern_take": ("player_take_lectern_book", "PlayerTakeLecternBookEvent", ''),
    "end_gateway": ("player_teleport_end_gateway", "PlayerTeleportEndGatewayEvent", ''),
    "age_lock": ("player_toggle_entity_age_lock", "PlayerToggleEntityAgeLockEvent", ''),
    "level_down": ("player_xp_level_change", "PlayerXpLevelChangeEvent",
                   '        if event.levels >= 0 {{\n            return{ret};\n        }}\n'),
    "siege": ("village_siege", "VillageSiegeEvent", ''),
    # 1.3.0
    "kill": ("living_death_post", "LivingDeathPostEvent", ''),
    "armor_hurt": ("armor_hurt", "ArmorHurtEvent", ''),
    "feed": ("entity_enter_love_mode", "EntityEnterLoveModeEvent", ''),
    "breed": ("baby_entity_spawn", "BabyEntitySpawnEvent", ''),
    "food_change": ("food_level_changed", "FoodLevelChangedEvent",
                    '        if event.to == event.from {{\n            return{ret};\n        }}\n'),
    "close_container": ("player_container_close", "PlayerContainerCloseEvent", ''),
    "tnt": ("tnt_primed", "TntPrimedEvent", ''),
    "lightning": ("lightning_strike", "LightningStrikeEvent", ''),
    "break_hanging": ("hanging_break", "HangingBreakEvent", ''),
    "world_loaded": ("player_client_loaded_world", "PlayerClientLoadedWorldEvent", ''),
}
# Como achar o jogador quando `event.player` não é um u128 (padrão: `host.player(event.player)`).
PLAYER_LOOKUP = {
    "kill": "event.credited_player.and_then(|id| host.player(id))",
    "feed": "event.player.and_then(|id| host.player(id))",
    "armor_hurt": "event.player.and_then(|id| host.player(id))",
    "breed": "event.player.and_then(|id| host.player(id))",
    "tnt": "event.player.and_then(|id| host.player(id))",
    "lightning": "event.player.and_then(|id| host.player(id))",
    "break_hanging": "event.player.and_then(|id| host.player(id))",
    "close_container": "Some(event.player)",
}
# Hooks que devolvem Flow (o gatilho só observa: Flow::Continue) e os eventos sem `<'_>`.
PLAYER_HOOKS_FLOW = {"armor_hurt", "baby_entity_spawn", "food_level_changed", "tnt_primed", "lightning_strike", "hanging_break", "creative_slot", "grindstone_take", "player_item_cooldown", "player_pick_item", "player_teleport_end_gateway", "player_xp_level_change", "village_siege", "item_toss", "server_chat", "player_bed_enter", "player_fish", "player_edit_book", "bucket_empty", "hanging_place", "sign_changed", "player_xp_change", "armor_stand_manipulate", "arrow_nock", "player_shear_entity", "player_game_mode_changed", "player_toggle_flight", "pickup_xp", "player_set_spawn", "player_swap_hands", "player_recipe_discovered"}
PLAYER_EVENTS_NO_LIFETIME = {"ItemTossEvent", "PlayerSwitchHotbarSlotPostEvent", "TntPrimedEvent"}


def _items_and_funcs(parts: "NativeParts", methods: list, imports: set, register_commands: list,
                     server_tick: list, player_extra: dict | None = None) -> None:
    """Hooks dos scripts de item e dos gatilhos das funções (comando, item, timer)."""
    items, funcs = parts.items, parts.funcs
    has = lambda ev: [s for s in items if ev in s.events]  # noqa: E731
    use_funcs = [(f, s) for f, s in funcs if f.items]
    # --- clique direito com item: on_use dos itens + gatilho use_item das funções
    if has("on_use") or use_funcs:
        imports |= {"HostSide", "Flow", "RightClickItemEvent", "InteractionResult"}
        body = []
        for s in has("on_use"):
            body.append(f"        if id == {s.module}::KIND && {s.module}::on_use(host, e) == Some(true) {{\n"
                        "            consumiu = true;\n        }")
        for f, s in use_funcs:
            cond = " || ".join(f"id == {json.dumps(i)}" for i in f.items)
            body.append(f"        if {cond} {{\n            {s.module}::run(host, Some(e){_defaults(f)});\n"
                        "            consumiu = true;\n        }")
        methods.append(
            "    /// Clique direito com item na mão (no servidor).\n"
            "    fn right_click_item(&self, host: HostSide<'_>, event: &mut RightClickItemEvent<'_>) -> Flow {\n"
            "        let HostSide::Server(host) = host else { return Flow::Continue };\n"
            "        let id = sm_rt::stack_id(&*host, event.click.stack);\n"
            "        let Some(e) = host.entity(event.click.player_entity_id as u32) else { return Flow::Continue };\n"
            "        let mut consumiu = false;\n" + "\n".join(body) + "\n"
            "        if consumiu {\n            *event.cancellation_result = InteractionResult::Success;\n"
            "            return Flow::Cancel;\n        }\n        Flow::Continue\n    }")
    blocks = parts.blocks
    has_block = lambda ev: [s for s in blocks if ev in s.events]  # noqa: E731
    if has("on_use_block") or has_block("on_use") or parts.seats:
        imports |= {"HostSide", "Flow", "RightClickBlockEvent", "InteractionResult"}
        consome = ("            *event.cancellation_result = InteractionResult::Success;\n"
                   "            return Flow::Cancel;\n        }")
        # O bloco clicado responde primeiro (uma bancada reage ao clique com qualquer item na mão).
        body = [f"        if bloco == {s.module}::KIND && {s.module}::on_use(host, e, centro) == Some(true) {{\n" + consome
                for s in has_block("on_use")]
        body += [f"        if id == {s.module}::KIND && {s.module}::on_use_block(host, e, centro, &bloco) == Some(true) {{\n"
                 + consome for s in has("on_use_block")]
        if parts.seats:
            # Depois dos scripts: um on_use que devolve true fica com o clique; senão a pessoa senta.
            body.append("        if sm_bloco::sit_on_block(host, e, p, &bloco) {\n" + consome)
        methods.append(
            "    /// Clique direito num bloco (no servidor): scripts de bloco e on_use_block dos itens.\n"
            "    fn right_click_block(&self, host: HostSide<'_>, event: &mut RightClickBlockEvent<'_>) -> Flow {\n"
            "        let HostSide::Server(host) = host else { return Flow::Continue };\n"
            + ("        let id = event.click.stack.map(|s| sm_rt::stack_id(&*host, s)).unwrap_or_default();\n"
               if has("on_use_block") else "") +
            "        let Some(e) = host.entity(event.click.player_entity_id as u32) else { return Flow::Continue };\n"
            "        let p = event.click.pos;\n"
            + ("        let centro = [p[0] as f64 + 0.5, p[1] as f64 + 0.5, p[2] as f64 + 0.5];\n"
               "        let bloco = sm_rt::block_at(&*host, Some(e), sm_rt::Pt::V(centro));\n"
               if has("on_use_block") or has_block("on_use") else
               "        let bloco = sm_bloco::block_id(&*host, e, p);\n")
            + "\n".join(body) + "\n        Flow::Continue\n    }")
    if has("on_hit"):
        imports |= {"Flow", "AttackEntityEvent"}
        body = "\n".join(
            f"        if id == {s.module}::KIND && {s.module}::on_hit(host, e, alvo) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has("on_hit"))
        methods.append(
            "    /// O jogador bate numa entidade (no servidor).\n"
            "    fn attack_entity(&self, host: &mut dyn ServerHost, event: &mut AttackEntityEvent<'_>) -> Flow {\n"
            "        let Some(p) = host.players().acting_player() else { return Flow::Continue };\n"
            "        let e = p.entity();\n"
            "        let id = sm_rt::held_item(&*host, Some(e));\n"
            "        let alvo = host.entity(event.entity as u32);\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_break") or has_block("on_break"):
        imports |= {"Flow", "BreakBlockEvent"}
        body = "\n".join(
            [f"        if bloco == {s.module}::KIND && {s.module}::on_break(host, e, centro) == Some(false) {{\n"
             "            return Flow::Cancel;\n        }" for s in has_block("on_break")]
            + [f"        if id == {s.module}::KIND && {s.module}::on_break(host, e, centro, &bloco) == Some(false) {{\n"
               "            return Flow::Cancel;\n        }" for s in has("on_break")])
        methods.append(
            "    /// O jogador quebra um bloco (no servidor).\n"
            "    fn break_block(&self, host: &mut dyn ServerHost, event: &mut BreakBlockEvent<'_>) -> Flow {\n"
            "        let Some(p) = host.players().acting_player() else { return Flow::Continue };\n"
            "        let e = p.entity();\n"
            + ("        let id = sm_rt::held_item(&*host, Some(e));\n" if has("on_break") else "")
            + 
            "        let q = event.pos;\n"
            "        let centro = [q[0] as f64 + 0.5, q[1] as f64 + 0.5, q[2] as f64 + 0.5];\n"
            "        let bloco = host\n            .block_state_string(event.state)\n"
            "            .map(|b| b.split('[').next().unwrap_or(\"\").to_string())\n            .unwrap_or_default();\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has_block("on_place"):
        imports |= {"Flow", "EntityPlaceEvent"}
        body = "\n".join(
            f"        if bloco == {s.module}::KIND && {s.module}::on_place(host, e, centro) == Some(false) {{\n"
            "            return Flow::Cancel;\n        }" for s in has_block("on_place"))
        methods.append(
            "    /// Um jogador coloca um bloco (no servidor): on_place dos scripts de bloco.\n"
            "    fn entity_place(&self, host: &mut dyn ServerHost, event: &mut EntityPlaceEvent) -> Flow {\n"
            "        let Some(e) = event.placer else { return Flow::Continue };\n"
            "        if host.living(e).and_then(|l| l.player(&*host)).is_none() {\n            return Flow::Continue;\n        }\n"
            "        let q = event.pos;\n"
            "        let centro = [q.x as f64 + 0.5, q.y as f64 + 0.5, q.z as f64 + 0.5];\n"
            "        let bloco = host\n            .block_state_string(event.state)\n"
            "            .map(|b| b.split('[').next().unwrap_or(\"\").to_string())\n            .unwrap_or_default();\n"
            f"{body}\n        Flow::Continue\n    }}")
    if has("on_hold"):
        imports |= {"HostSide", "PlayerTickPostEvent"}
        body = "\n".join(f"        if id == {s.module}::KIND {{\n            {s.module}::on_hold(host, e);\n        }}"
                         for s in has("on_hold"))
        methods.append(
            "    /// on_hold: a cada tick do jogador com o item na mão principal.\n"
            "    fn player_tick_post(&self, host: HostSide<'_>, event: &mut PlayerTickPostEvent) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        let e = event.player.entity();\n"
            "        let id = sm_rt::held_item(&*host, Some(e));\n"
            f"{body}\n    }}")
    if has("on_consume"):
        imports |= {"HostSide", "LivingEntityUseItemFinishEvent"}
        body = "\n".join(f"        if id == {s.module}::KIND {{\n            {s.module}::on_consume(host, e);\n        }}"
                         for s in has("on_consume"))
        methods.append(
            "    /// on_consume: terminou de comer/beber o item.\n"
            "    fn living_entity_use_item_finish(&self, host: HostSide<'_>, event: &mut LivingEntityUseItemFinishEvent<'_>) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        let Some(e) = event.entity.and_then(|id| host.entity(id as u32)) else { return };\n"
            "        let id = sm_rt::stack_id(&*host, event.stack);\n"
            f"{body}\n    }}")
    # --- relógio (cooldowns de itens e funções) e timers das funções
    for f, s in funcs:
        for every, chance in f.timers:
            run = f"{s.module}::run(host, Some(p.entity()){_defaults(f)});"
            inner = (f"                {run}" if chance >= 1 else
                     f"                if sm_rt::rand01() < {chance!r} {{\n                    {run}\n                }}")
            server_tick.append(
                f"        if t % {every} == 0 {{\n"
                "            let jogadores = host.players().server_players();\n"
                f"            for p in jogadores {{\n{inner}\n            }}\n        }}")
    # --- eventos do jogador (core.func.PLAYER_TRIGGERS): hook e condição extra de cada um
    # player_extra: linhas de outros recursos no mesmo hook (ex.: as fotos esquecem o que mandaram).
    player_extra = player_extra or {}
    for trig, (hook, event, cond) in PLAYER_HOOKS.items():
        chosen = [(f, s) for f, s in funcs if trig in f.player_triggers]
        extra = player_extra.get(trig, [])
        if not chosen and not extra:
            continue
        flow = hook in PLAYER_HOOKS_FLOW
        ret = " Flow::Continue" if flow else ""
        imports |= {"ServerHost", event} | ({"Flow"} if flow else set())
        body = "".join(line + "\n" for line in extra)
        if chosen:
            calls = "\n".join(f"        {s.module}::run(host, Some(e){_defaults(f)});" for f, s in chosen)
            body += (cond.format(ret=ret) + f"        let Some(p) = {PLAYER_LOOKUP.get(trig, 'host.player(event.player)')} else {{ return{ret} }};\n"
                     "        let e = p.entity();\n" + calls + "\n")
        if flow:
            body += "        Flow::Continue\n"
        quem = " e ".join(filter(None, [f"gatilho {trig} das funções" if chosen else "",
                                        "linhas extras (scripts de item, fotos)" if extra else ""]))
        lifetime = "" if event in PLAYER_EVENTS_NO_LIFETIME else "<'_>"
        methods.append(
            f"    /// {quem[0].upper() + quem[1:]}.\n"
            f"    fn {hook}(&self, {'host' if chosen or any('host' in line for line in extra) else '_'}: "
            f"&mut dyn ServerHost, event: &mut {event}{lifetime})"
            f"{' -> Flow' if flow else ''} {{\n"
            + body + "    }")
    # --- comandos
    for f, s in funcs:
        for c in f.commands:
            args = []
            for (name, typ), ltyp in zip(c.args, f.arg_types):
                getter = {"word": "arg_txt", "string": "arg_txt", "text": "arg_txt", "integer": "arg_num",
                          "number": "arg_num", "boolean": "arg_bool"}[typ]
                args.append(f"{getter}(c, {json.dumps(name)})")
            if not c.args:
                args = [d.strip() for d in _defaults(f).split(",")[1:]] if f.arg_types else []
            call_args = "".join(f", {a}" for a in args)
            register_commands.append(
                f"        event.commands.push(Command::op({json.dumps(c.usage)}, {c.permission}).executes(|h, s, {'c' if c.args else '_'}| {{\n"
                f"            {s.module}::run(h, quem(s){call_args});\n            Ok(1)\n        }}));")


def _forms(parts: "NativeParts", register_commands: list) -> None:
    """O comando interno que os botões de cada menu rodam (behavior/forms/)."""
    from ..forms import usage, values_rust
    for i, s in parts.form_scripts:
        f = parts.forms[i]
        register_commands.append(
            f"        // menu {f.name}: só quem está com ele aberto pode responder\n"
            f"        event.commands.push(Command::op({json.dumps(usage(f, parts.mod_id))}, 0).executes(|h, s, c| {{\n"
            f"            let Some((e, botao)) = sm_form::resposta(quem(s), {i}, arg_num(c, \"button\")) else {{ return Ok(0) }};\n"
            f"            let v = {values_rust(f)};\n"
            f"            {s.module}::on_submit(h, e, botao, &v);\n            Ok(1)\n        }}));")


def _form_screens(parts: "NativeParts") -> str:
    """Os toques nas telas próprias dos menus ([screen]), respondidos no tick."""
    casos = "".join(
        f"                Some({i}) => {{\n                    if let Some((e, botao)) = sm_form::resposta(e, {i}, f64::from(botao)) {{\n"
        f"                        {s.module}::on_submit(host, e, botao, &sm_form::Valores {{ nums: vec![], txts: vec![], flags: vec![] }});\n"
        "                    }\n                }\n" for i, s in parts.form_scripts if parts.forms[i].screen)
    return ("        for (uuid, botao) in sm_form_tela::toques() {\n"
            "            let Some(e) = host.player(uuid).map(|p| p.entity()) else { continue };\n            let e = Some(e);\n"
            "            match sm_form::aberto(e) {\n" + casos + "                _ => continue,\n            }\n"
            "            // a tela fecha, a não ser que o script tenha aberto outra\n"
            "            if sm_form::aberto(e).is_none() {\n                sm_form_tela::fechar(host, uuid);\n            }\n        }")


def _projectile_impact(methods: list, imports: set) -> None:
    """Os projéteis do mod no fim do projectile_impact: só depois de os scripts poderem recusar o golpe."""
    fim = "        Flow::Continue\n    }"
    if not any("fn projectile_impact(" in m for m in methods):
        imports |= {"ServerHost", "ProjectileImpactEvent", "Flow"}
        methods.append("    /// Impacto dos projéteis de behavior/projectiles/.\n"
                       "    fn projectile_impact(&self, _: &mut dyn ServerHost, event: &mut ProjectileImpactEvent<'_>) -> Flow {\n"
                       + fim)
    for i, m in enumerate(methods):
        if "fn projectile_impact(" in m:
            if not m.endswith(fim):
                raise AssertionError("o projectile_impact não termina como _projectile_impact() espera")
            methods[i] = (m.replace("projectile_impact(&self, _:", "projectile_impact(&self, host:")
                          .removesuffix(fim) + "        sm_projetil::impact(host, event)\n    }")


def _effects(parts: "NativeParts", methods: list, imports: set, register_extra: list, server_tick: list,
             helpers: list) -> None:
    """Scripts de efeito (on_added/on_tick/on_removed) e a partícula dos efeitos."""
    swaps = [e for e in parts.effects if e.particle or e.particle_color is not None]
    if swaps or parts.uses_effect_color:
        imports |= {"Host", "EffectParticleModificationEvent", "ParticleOptions", "EffectKey"}
        rows = []
        for e in swaps:
            if e.particle:
                opt = f"ParticleOptions::simple(registrar.particle_key({json.dumps(e.particle)}))"
            else:
                c = e.particle_color
                rgb = ", ".join(f"{((c >> sh) & 255) / 255:.4f}_f32" for sh in (16, 8, 0))
                opt = f"ParticleOptions::dust(registrar.particle_key(\"minecraft:dust\"), [{rgb}], 1.0)"
            rows.append(f"            (registrar.effect_key({json.dumps(e.id)}), {opt}),")
        if swaps:
            register_extra.append(
                "        *PARTICULA_EFEITO.write().unwrap_or_else(|p| p.into_inner()) = vec![\n"
                + "\n".join(rows) + "\n        ];")
            helpers.append(
                "/// [effect] particle / particle_color: a partícula de cada efeito, pedida no `register`.\n"
                "static PARTICULA_EFEITO: std::sync::RwLock<Vec<(EffectKey, ParticleOptions)>> =\n"
                "    std::sync::RwLock::new(Vec::new());")
        body = []
        if parts.uses_effect_color:
            body.append(
                "        if let Some(cor) = sm_rt::effect_color_of(event.entity.id(), id)\n"
                "            && let Some(dust) = sm_rt::particle_key(\"minecraft:dust\")\n        {\n"
                "            let rgb = [((cor >> 16) & 255) as f32 / 255.0, ((cor >> 8) & 255) as f32 / 255.0, (cor & 255) as f32 / 255.0];\n"
                "            *event.particle = Some(ParticleOptions::dust(dust, rgb, 1.0));\n            return;\n        }")
        if swaps:
            body.append(
                "        let lista = PARTICULA_EFEITO.read().unwrap_or_else(|p| p.into_inner());\n"
                "        if let Some((_, p)) = lista.iter().find(|(k, _)| *k == id) {\n"
                "            *event.particle = Some(p.clone());\n        }")
        methods.append(
            "    /// Partículas dos efeitos: [effect] particle/particle_color e :effect_color() dos scripts.\n"
            "    fn effect_particle_modification(&self, _: &dyn Host, event: &mut EffectParticleModificationEvent<'_>) {\n"
            "        let id = event.effect.id;\n" + "\n".join(body) + "\n    }")
    if not parts.effect_scripts:
        return
    imports |= {"MobEffectAddedEvent"}
    added = []
    for i, (e, s) in enumerate(parts.effect_scripts):
        call = (f"\n            if primeiro {{\n                {s.module}::on_added(host, alvo, nivel);\n            }}"
                if "on_added" in s.events else "")
        added.append(f"        if sm_rt::effect_key({json.dumps(e.id)}) == Some(novo) {{\n"
                     f"            sm_rt::track_effect({i}, alvo.id(), f64::from(event.new_effect.amplifier) + 1.0);{call}\n        }}")
        tick = (f"                    (Some(e), Some(a)) => {s.module}::on_tick(host, e, f64::from(a.amplifier) + 1.0),\n"
                if "on_tick" in s.events else "                    (Some(_), Some(_)) => {}\n")
        removed = (f"                        if let Some(e) = e {{\n                            {s.module}::on_removed(host, e);\n"
                   "                        }\n" if "on_removed" in s.events else "")
        server_tick.append(
            f"        if let Some(key) = sm_rt::effect_key({json.dumps(e.id)}) {{\n"
            f"            for id in sm_rt::tracked_effect({i}) {{\n"
            "                let e = host.entity(id);\n"
            "                let ativo = e.and_then(|e| host.living(e)).and_then(|l| l.effect(&*host, key));\n"
            "                match (e, ativo) {\n" + tick +
            f"                    ({'e' if removed else '_'}, None) => {{\n"
            f"                        sm_rt::untrack_effect({i}, id);\n" + removed +
            f"                        {s.module}::leave(id);\n                    }}\n"
            "                    (None, Some(_)) => {}\n                }\n            }\n        }")
    methods.append(
        "    /// Efeitos com script: on_added e o começo do acompanhamento (on_tick/on_removed no server_tick).\n"
        f"    fn mob_effect_added(&self, {'host' if any('on_added' in s.events for _, s in parts.effect_scripts) else '_'}: "
        "&mut dyn ServerHost, event: &mut MobEffectAddedEvent<'_>) {\n"
        "        let novo = event.new_effect.id;\n"
        + ("        let nivel = f64::from(event.new_effect.amplifier) + 1.0;\n"
           "        let primeiro = event.old_effect.is_none();\n"
           if any("on_added" in s.events for _, s in parts.effect_scripts) else "") +
        "        let alvo = event.entity.entity();\n" + "\n".join(added) + "\n    }")


# A experiência que um bloco dá ao ser quebrado (xp do bloco); o Toque Suave a zera depois, como no jogo.
BLOCK_XP = """mod sm_xp {
    use mod_api::{BlockPart, ExpDropEvent, LevelHost};
    use std::hash::{BuildHasher, Hasher};

    pub struct Xp(pub i32, pub i32);

    #[mod_api::sunrise_part]
    impl BlockPart for Xp {
        fn exp_drop(&self, _: &dyn LevelHost, _: &mut ExpDropEvent<'_>) -> Option<i32> {
            let sorte = std::collections::hash_map::RandomState::new().build_hasher().finish();
            Some(self.0 + (sorte % (self.1 - self.0 + 1) as u64) as i32)
        }
    }
}"""


# Os sons próprios de um bloco (sounds = { step = ... }): trocam só os nomes; volume e tom são os do bloco de like.
BLOCK_SOUNDS = """mod sm_som {
    use mod_api::{BlockPart, LevelSide, SoundEventKey, SoundTypeEvent};

    /// quebrar, pisar, pôr, bater (o sniffer cavando) e cair em cima
    pub struct Sons([Option<SoundEventKey>; 5]);

    impl Sons {
        pub fn new(nomes: [Option<&str>; 5]) -> Self {
            Self(nomes.map(|n| n.and_then(SoundEventKey::parse)))
        }
    }

    #[mod_api::sunrise_part]
    impl BlockPart for Sons {
        fn sound_type(&self, _: LevelSide, event: &mut SoundTypeEvent<'_>) {
            let s = &mut *event.sound;
            for (lugar, som) in [&mut s.break_sound, &mut s.step, &mut s.place, &mut s.hit, &mut s.fall].into_iter().zip(&self.0) {
                if let Some(som) = som {
                    *lugar = som.clone();
                }
            }
        }
    }
}"""


# O bloco posto com reverting=true volta a ser outro, num tick aleatório (revert do bloco).
BLOCK_REVERT = """mod sm_volta {
    use mod_api::{BlockPart, BlockUpdateFlags, Flow, LevelWriteHost, RandomTickEvent};
    use std::hash::{BuildHasher, Hasher};

    /// (bloco a que volta, 1 chance em quantas)
    pub struct Volta(pub &'static str, pub u64);

    #[mod_api::sunrise_part]
    impl BlockPart for Volta {
        fn random_tick(&self, level: &mut dyn LevelWriteHost, event: &mut RandomTickEvent) -> Flow {
            let sorte = std::collections::hash_map::RandomState::new().build_hasher().finish();
            if sorte % self.1 == 0
                && let Some(antes) = level.block_state_id(self.0)
            {
                let p = event.pos;
                level.set_block([p.x, p.y, p.z], antes, BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS);
            }
            Flow::Cancel // o bloco do template não age por conta própria
        }
    }
}"""


# [[damage_bonus]]: no golpe o jogo não deixa ler tags, então a lista de alvos de cada arma é montada no tick do
# servidor (e refeita de tempos em tempos, porque /reload pode trocar as tags).
DAMAGE_BONUS = """mod sm_dano {
    use mod_api::{EntityTypeKey, Identifier, ItemKey, ServerHost, TagMembers};
    use std::sync::Mutex;

    /// (arma, mob ou #tag, quanto)
    const BONUS: &[(&str, &str, f32)] = &[/*BONUS*/];

    // devtools: processo (refeito no primeiro tick de cada mundo)
    static PRONTOS: Mutex<(u32, Vec<(ItemKey, Vec<String>, f32)>)> = Mutex::new((0, Vec::new()));

    fn alvos(h: &dyn ServerHost, alvo: &str) -> Vec<String> {
        let Some(tag) = alvo.strip_prefix('#') else { return vec![alvo.to_string()] };
        let Some(chave) = Identifier::parse(tag).ok().and_then(|id| h.tags().key(&id)) else { return Vec::new() };
        match h.tags().entity_types(chave.typed::<EntityTypeKey>()) {
            TagMembers::Members(todos) => todos.into_iter().filter_map(|k| k.id(h).map(|n| n.to_string())).collect(),
            _ => Vec::new(),
        }
    }

    pub fn tick(h: &dyn ServerHost) {
        let mut g = PRONTOS.lock().unwrap_or_else(|p| p.into_inner());
        if g.0 % 200 == 0 {
            g.1 = BONUS
                .iter()
                .filter_map(|(arma, alvo, quanto)| Some((h.item_key(&Identifier::parse(arma).ok()?)?, alvos(h, alvo), *quanto)))
                .collect();
        }
        g.0 = g.0.wrapping_add(1);
    }

    pub fn a_mais(arma: ItemKey, tipo: &str) -> f32 {
        let g = PRONTOS.lock().unwrap_or_else(|p| p.into_inner());
        g.1.iter().filter(|(a, alvos, _)| *a == arma && alvos.iter().any(|t| t == tipo)).map(|b| b.2).sum()
    }

    pub fn reset() {
        *PRONTOS.lock().unwrap_or_else(|p| p.into_inner()) = (0, Vec::new());
    }
}"""


def _mob_rules(parts: "NativeParts", methods: list, imports: set) -> list[str]:
    """[entity] size, persistent e convert viram hooks; devolve as linhas do immune (living_incoming_damage)."""
    rules = parts.mob_rules
    sized = [r for r in rules if r.size]
    if sized:
        imports |= {"Host", "EntitySizeEvent"}
        arms = "\n".join(f"            Some({json.dumps(r.kind)}) => [{r.size[0]!r}_f32, {r.size[1]!r}_f32, {r.size[2]!r}_f32],"
                         for r in sized)
        methods.append(
            "    /// [entity].size: largura, altura e altura dos olhos.\n"
            "    fn entity_size(&self, host: &dyn Host, event: &mut EntitySizeEvent<'_>) {\n"
            "        let tipo = event.entity.kind(host).and_then(|k| k.id(host));\n"
            "        *event.size = match tipo.as_deref() {\n"
            f"{arms}\n            _ => return,\n        }};\n    }}")
    keep = [r.kind for r in rules if r.persistent]
    if keep:
        imports |= {"Host", "MobDespawnEvent", "Despawn"}
        cond = " || ".join(f"event.kind == {json.dumps(k)}" for k in keep)
        methods.append(
            "    /// [entity].persistent: não some sozinho por distância.\n"
            "    fn mob_despawn(&self, _: &dyn Host, event: &mut MobDespawnEvent<'_>) {\n"
            f"        if {cond} {{\n            *event.result = Despawn::Deny;\n        }}\n    }}")
    stay = [r.kind for r in rules if r.no_convert]
    if stay:
        imports |= {"ServerHost", "LivingConversionPreEvent", "Flow"}
        cond = " || ".join(f"event.kind == {json.dumps(k)}" for k in stay)
        methods.append(
            "    /// [entity].convert = false: não vira outro mob (zumbi na água, aldeão no raio...).\n"
            "    fn living_conversion_pre(&self, _: &mut dyn ServerHost, event: &mut LivingConversionPreEvent<'_>) -> Flow {\n"
            f"        if {cond} {{\n            return Flow::Cancel;\n        }}\n        Flow::Continue\n    }}")
    lines = []
    for r in rules:
        if r.immune:
            danos = " | ".join(json.dumps(d) for d in sorted(set(r.immune)))
            lines.append(f"        if event.kind == {json.dumps(r.kind)} && matches!(event.source.damage_type, {danos}) {{\n"
                         "            return Flow::Cancel;\n        }")
    return lines


ANIM_MODULE = """/// :play_animation() e :stop_animation(): os gatilhos ([triggers] dos controls) vão a todos os
/// jogadores pela sincronização da RustGeckoLib. :render_stat() lê os contadores dela.
mod sm_anim {
    use crate::geckolib::{Target, sync};
    use mod_api::ServerHost;

    #[allow(dead_code)]
    pub fn play(h: &mut dyn ServerHost, e: crate::sm_rt::Ent, nome: &str) {
        if let Some(e) = e {
            let _ = sync::trigger(h, Target::Entity(e.id()), None, nome);
        }
    }

    #[allow(dead_code)]
    pub fn stop(h: &mut dyn ServerHost, e: crate::sm_rt::Ent, nome: &str) {
        if let Some(e) = e {
            let alvo = Target::Entity(e.id());
            let _ = if nome.is_empty() { sync::stop(h, alvo, None) } else { sync::stop_animation(h, alvo, nome) };
        }
    }

    /// Os números do último segundo. O desenho é do cliente: num servidor dedicado, tudo é 0.
    #[allow(dead_code)]
    pub fn stat(nome: &str) -> f64 {
        let s = crate::geckolib::stats::snapshot();
        match nome {
            "models" => s.models as f64,
            "faces" => s.quads as f64,
            "animations" => s.animation_updates as f64,
            "skipped" => s.lod_skipped_updates as f64,
            "hidden" => s.lod_culled as f64,
            _ => s.animation_ms,
        }
    }
}"""


def lib_rs(parts: NativeParts) -> str:
    imports = {"Hooks"}
    mods: list[str] = []
    methods: list[str] = []
    scripts: list[ScriptResult] = parts.scripts
    join_hooks: list[str] = []
    helpers: list[str] = []  # funções soltas depois do impl
    gui_post: list[str] = []  # linhas do render_gui_post (telas, foto na tela)
    logout: list[str] = []  # linhas do client_player_logging_out
    register_extra: list[str] = []  # linhas a mais no `register`
    client_tick: list[str] = []  # linhas do `client_tick_post`
    register_commands: list[str] = []  # linhas do `register_commands`
    for kind, goals, targets in parts.strip_ai:
        lines = [f"        if event.kind == {json.dumps(kind)}",
                 "            && let Some(mob) = host.mob(event.subject)", "        {"]
        if goals:
            lines += ["            for g in mob.goals(&*host).unwrap_or_default() {",
                      "                let _ = mob.remove_goal(host, &*g.id);", "            }"]
        if targets:
            lines += ["            for g in mob.target_goals(&*host).unwrap_or_default() {",
                      "                let _ = mob.remove_target_goal(host, &*g.id);", "            }"]
        lines.append("        }")
        join_hooks.append("\n".join(lines))

    for v in parts.vanilla:
        if not v.attributes:
            continue
        sets = "\n".join(f"            let _ = l.set_attribute_base(host, {json.dumps(k)}, {val!r});"
                         for k, val in sorted(v.attributes.items()))
        # Mob que acabou de nascer começa com a vida cheia do novo máximo.
        if "minecraft:max_health" not in v.attributes:
            heal = ""
        elif v.existing:
            heal = ("\n            if !event.loaded_from_disk\n                && let Some(max) = l.max_health(&*host)\n"
                    "            {\n                let _ = l.set_health(host, max);\n            }")
        else:
            heal = ("\n            if let Some(max) = l.max_health(&*host) {\n"
                    "                let _ = l.set_health(host, max);\n            }")
        cond = "" if v.existing else "\n            && !event.loaded_from_disk"
        join_hooks.append(
            f"        // {v.path}: atributos de {v.target}"
            + (" (também os que já existiam)" if v.existing else " (só os que nascem agora)") + "\n"
            f"        if event.kind == {json.dumps(v.target)}{cond}\n"
            "            && let Some(l) = host.living(event.subject)\n        {\n"
            f"{sets}{heal}\n        }}"
        )
    drop_mobs = [v for v in parts.vanilla if v.add_drops]
    if drop_mobs:
        imports |= {"Registrar", "RegistrationContext", "LivingDropsEvent", "ServerHost", "Flow", "ItemDrop",
                    "ItemKey", "ItemStack"}
        mods.append("use std::hash::{BuildHasher, RandomState};\nuse std::sync::OnceLock;\n"
                    "use std::sync::atomic::{AtomicU64, Ordering};")
        ids = sorted({d.item for v in drop_mobs for d in v.add_drops})
        idx = {i: n for n, i in enumerate(ids)}
        arms = []
        for v in drop_mobs:
            rows = "\n".join(
                f"            soltar(host, event, {idx[d.item]}, {d.min_count}, {d.max_count}, {d.chance!r});"
                for d in v.add_drops)
            arms.append(f"        if event.kind == {json.dumps(v.target)} {{\n{rows}\n        }}")
        methods.append(
            "    /// [drops] mode = \"add\" dos mobs vanilla: soma itens aos drops normais.\n"
            "    fn living_drops(&self, host: &mut dyn ServerHost, event: &mut LivingDropsEvent<'_>) -> Flow {\n"
            + "\n".join(arms) + "\n        Flow::Continue\n    }"
        )
        helpers.append(
            "/// Itens dos drops \"add\", pedidos no `register`.\n"
            "static ITENS: OnceLock<Vec<ItemKey>> = OnceLock::new();\n"
            f"const ITEM_IDS: [&str; {len(ids)}] = [{', '.join(json.dumps(i) for i in ids)}];\n"
            "static SORTEIO: AtomicU64 = AtomicU64::new(0); // devtools: processo\n\n"
            "/// De 0 a 1. O começo é sorteado: senão, os drops sairiam iguais toda vez que o jogo abre.\n"
            "fn sorteio() -> f64 {\n"
            "    let mut x = SORTEIO.load(Ordering::Relaxed);\n"
            "    if x == 0 {\n        x = RandomState::new().hash_one(0_u8) | 1;\n    }\n"
            "    x ^= x << 13;\n    x ^= x >> 7;\n    x ^= x << 17;\n"
            "    SORTEIO.store(x, Ordering::Relaxed);\n"
            "    (x >> 11) as f64 / (1u64 << 53) as f64\n}\n\n"
            "fn soltar(host: &mut dyn ServerHost, event: &mut LivingDropsEvent<'_>, item: usize, min: u32, max: u32, chance: f64) {\n"
            "    if sorteio() >= chance {\n        return;\n    }\n"
            "    let Some(key) = ITENS.get().and_then(|v| v.get(item)) else { return };\n"
            "    let count = min + (sorteio() * (max - min + 1) as f64) as u32;\n"
            "    if count == 0 {\n        return;\n    }\n"
            "    let Some(pos) = host.entity(event.entity).and_then(|e| e.position(&*host)) else { return };\n"
            "    let mut stack = ItemStack::of(*key);\n"
            "    if stack.set_count(count).is_err() {\n        return;\n    }\n"
            "    let v = [(sorteio() - 0.5) * 0.2, 0.2, (sorteio() - 0.5) * 0.2];\n"
            "    event.drops.push(ItemDrop::new(stack, pos, v, 10));\n}"
        )
        register_extra.append(
            "        let _ = ITENS.set(ITEM_IDS.iter().map(|id| registrar.item_key(id)).collect());")

    if parts.gecko or parts.gecko_armor:
        mods.append("#[allow(dead_code, unused_imports)] // a biblioteca inteira vem junto; o mod usa só uma parte\nmod geckolib;")
        imports |= {"RegisterEntityRenderersEvent", "RegistrationContext", "ClientSetupContext", "ClientSetupEvent",
                    "ClientReloadHost", "ClientResourcesReloadedEvent", "ClientHost", "ClientTickPostEvent"}
        regs = []
        for m in parts.gecko:
            if m.translucent:
                skins = [m.texture, m.glow, *(t for v in m.variants for t in (*v.textures, *v.glows))]
                regs += [f"        geckolib::texture::set_render_type({json.dumps(t)}, geckolib::RenderType::Translucent);"
                         for t in dict.fromkeys(skins) if t]
            regs.append(
                f"        geckolib::register_entity(\n"
                f"            event,\n            {json.dumps(m.entity_id)},\n"
                f"            GeoEntityRenderer::new({json.dumps(m.model)}, {json.dumps(m.texture)})\n"
                f"                .animations({json.dumps(m.animation)})\n"
                f"                .controller({_controller(m)}){_renderer_extras(m)},\n        );"
            )
        for model, sprite, items in parts.gecko_armor:
            regs.append(f"        geckolib::armor::register_armor(geckolib::armor::GeoArmorRenderer::new({json.dumps(model)}, "
                        f"{json.dumps(sprite)}).items(&[{', '.join(json.dumps(i) for i in items)}]));")
        methods.append(
            f"    fn register_entity_renderers(&self, _: &RegistrationContext, {'event' if parts.gecko else '_'}: &mut RegisterEntityRenderersEvent<'_>) {{\n"
            + "\n".join(regs) + "\n    }"
        )
        methods.append(
            "    fn client_setup(&self, context: &mut dyn ClientSetupContext, _: &mut ClientSetupEvent) {\n"
            "        geckolib::reload(&*context);\n    }"
        )
        methods.append(
            "    fn client_resources_reloaded(&self, context: &dyn ClientReloadHost, _: &mut ClientResourcesReloadedEvent) {\n"
            "        geckolib::reload(context);\n    }"
        )
        client_tick.insert(0, "        geckolib::client_tick(host);")
        if parts.gecko_armor:
            imports.add("RegisterEntityLayersEvent")
            register_extra.append(f"        geckolib::armor::register(registrar, {json.dumps(parts.mod_id)});")
            methods.append("    /// A camada das armaduras com modelo 3D, sobre os jogadores.\n"
                           "    fn register_entity_layers(&self, _: &RegistrationContext, event: &mut RegisterEntityLayersEvent<'_>) {\n"
                           "        geckolib::armor::register_layers(event);\n    }")
        if any(m.billboard for m in parts.gecko):
            imports.add("RenderFramePreEvent")
            methods.append(
                "    /// De onde a câmera olha, para os mobs que ficam sempre de frente.\n"
                "    fn render_frame_pre(&self, host: &mut dyn ClientHost, _: &mut RenderFramePreEvent) {\n"
                "        geckolib::frame(&*host);\n    }")
    if any(m.held_items for m in parts.gecko):
        mods.append("mod sm_mao;")
        client_tick.append("        sm_mao::client_tick(host);")
    if parts.variants:
        mods.append("mod sm_variante;")
        register_extra.append("        sm_variante::register(registrar);")
        client_tick.append("        sm_variante::client_tick(host);")
    if parts.server_states:
        mods.append("mod sm_estado;")
        register_extra.append("        sm_estado::register(registrar);")
        client_tick.append("        sm_estado::client_tick(host);")

    efeitos = list(parts.spectator_shaders)
    # O Starling compila antes, fora do quadro, os efeitos desta lista. As forças entram com
    # entidades que não existem, só para a tela não travar na primeira vez que cada uma liga.
    for nome, niveis in sorted(parts.shader_levels.items()):
        base = f"{parts.mod_id}:{nome}"
        efeitos += [(f"{base}_level_{i}", base if i == niveis else f"{base}/{i}") for i in range(1, niveis + 1)]
    if efeitos:
        imports |= {"RegistrationContext", "RegisterEntitySpectatorShadersEvent", "EntitySpectatorShader"}
        linhas = "\n".join(f"            ({json.dumps(e)}, {json.dumps(s)})," for e, s in efeitos)
        methods.append(
            "    /// O filtro de quem assiste pelos olhos do mob, e as forças compiladas antes.\n"
            "    fn register_entity_spectator_shaders(&self, _: &RegistrationContext, "
            "event: &mut RegisterEntitySpectatorShadersEvent<'_>) {\n"
            f"        for (entity, shader) in [\n{linhas}\n        ] {{\n"
            "            event.register(EntitySpectatorShader { entity: entity.into(), shader: shader.into() });\n"
            "        }\n    }")
    if parts.uses_pack:
        mods.append("mod sm_pack;")
        imports |= {"RegistrationContext", "RegisterRenderPipelinesEvent"}
        methods.append(
            "    /// Início do jogo (só no cliente): copia o shaderpack para `shaderpacks/`.\n"
            "    fn register_render_pipelines(&self, context: &RegistrationContext, "
            "_: &mut RegisterRenderPipelinesEvent<'_>) {\n"
            "        if let Some(jogo) = context.instance_dir().and_then(|d| d.to_path_buf()) {\n"
            "            sm_pack::instalar(&jogo);\n        }\n    }")

    if parts.invulnerable:
        imports |= {"HitHost", "LivingDamagePreEvent"}
        cond = " || ".join(f"event.kind == {json.dumps(k)}" for k in parts.invulnerable)
        methods.append(
            "    /// `invulnerable = true`: o dano chega a zero.\n"
            "    fn living_damage_pre(&self, _: &mut dyn HitHost, event: &mut LivingDamagePreEvent<'_>) {\n"
            f"        if {cond} {{\n            let _ = event.container.set_new_damage(0.0);\n        }}\n    }}"
        )

    immune_lines = _mob_rules(parts, methods, imports)
    immune_done = False
    all_scripts = scripts + parts.items + parts.blocks + [s for _, s in parts.funcs] + [s for _, s in parts.effect_scripts] + [s for _, s in parts.form_scripts] + [s for _, s in parts.projectile_scripts]
    if all_scripts:
        mods.append("mod sm_rt;")
        mods += [f"mod {s.module};" for s in all_scripts]
        imports |= {"ServerHost", "ServerStoppedEvent"}
        particles = sorted(set().union(*(s.keys.particles for s in all_scripts)))
        effects = sorted(set().union(*(s.keys.effects for s in all_scripts)))
        register_extra.insert(0,
            f"        sm_rt::register_keys(registrar, &[{', '.join(rust_str(p) for p in particles)}], "
            f"&[{', '.join(rust_str(e) for e in effects)}]);")
        resets = "\n".join(f"        {s.module}::reset();" for s in all_scripts)
        methods.append(
            "    /// O processo sobrevive à troca de mundo: o estado dos scripts é zerado aqui.\n"
            "    fn server_stopped(&self, _: &mut dyn ServerHost, _: &mut ServerStoppedEvent) {\n"
            f"{resets}\n        sm_rt::reset();\n" + ("        sm_foto::reset();\n" if parts.uses_photo else "")
            + ("        sm_tela::reset();\n" if parts.uses_overlay else "")
            + ("        sm_ui::reset();\n" if parts.uis else "")
            + ("        sm_form::reset();\n" if parts.forms else "")
            + ("        sm_boss::reset();\n" if parts.uses_boss else "")
            + ("        sm_evento::reset();\n" if ganchos.usa_evento(parts, scripts) else "")
            + ("        sm_bloco::reset();\n" if parts.uses_bloco else "")
            + ("        sm_guarda::reset();\n" if "guarda" in parts.modules else "")
            + ("        sm_form_tela::reset();\n" if any(f.screen for f in parts.forms) else "")
            + ("        sm_controle::reset();\n" if "controle" in parts.modules else "")
            + ("        sm_projetil::reset();\n" if parts.projectiles else "") + "    }"
        )
    elif parts.uses_bloco or parts.projectiles:
        imports |= {"ServerHost", "ServerStoppedEvent"}
        methods.append("    /// Servidor parando: esquece os assentos e os projéteis no ar.\n"
                       "    fn server_stopped(&self, _: &mut dyn ServerHost, _: &mut ServerStoppedEvent) {\n"
                       + ("        sm_bloco::reset();\n" if parts.uses_bloco else "")
                       + ("        sm_projetil::reset();\n" if parts.projectiles else "") + "    }")
    if parts.forced_particles:
        imports |= {"RegisterParticleProvidersEvent", "RegistrationContext"}
        mods.append("mod sm_particula;")
        register_extra.append("        sm_particula::register(registrar);")
        if all_scripts:                                     # sm_rt só existe com scripts
            register_extra.append("        sm_rt::set_forced_particles(sm_particula::options);")
        methods.append(
            "    /// Partículas que aparecem mesmo com a opção Partículas em \"Mínimas\".\n"
            "    fn register_particle_providers(&self, _: &RegistrationContext, "
            "event: &mut RegisterParticleProvidersEvent<'_>) {\n"
            "        sm_particula::providers(event);\n    }")
    if parts.projectiles:
        mods.append("mod sm_projetil;")
        register_extra.append("        sm_projetil::register(registrar);")
        join_hooks.append("        sm_projetil::joined(event.kind, event.subject.id(), event.loaded_from_disk);")
    if ganchos.usa_evento(parts, scripts):
        parts.modules.add("evento")
    if parts.armor_bonus:
        parts.modules.add("armadura")
        register_extra.append("        sm_armadura::register(registrar);")
    if "guarda" in parts.modules:
        register_extra.append("        sm_guarda::register(registrar);")
    if "livro" in parts.modules:
        register_extra.append("        sm_livro::register(registrar);")
    if any(f.screen for f in parts.forms):
        register_extra.append("        sm_form_tela::register(registrar);")
    if "controle" in parts.modules:
        imports |= {"ClientHost", "MovementInputUpdateEvent"}
        register_extra.append(f"        sm_controle::register(registrar, {json.dumps(parts.mod_id)});")
        client_tick.append("        sm_controle::tick(host);")
        methods.append(
            "    /// O jogador andou, pulou ou soltou (:move_input).\n"
            "    fn movement_input_update(&self, _: &dyn ClientHost, event: &mut MovementInputUpdateEvent<'_>) {\n"
            "        sm_controle::ler(event.input);\n    }")
    if parts.block_xp:
        mods.append(BLOCK_XP)
        for bloco, (least, most) in sorted(parts.block_xp.items()):
            register_extra.append(f"        let bloco = registrar.block_key({json.dumps(parts.mod_id + ':' + bloco)});\n"
                                  f"        registrar.block_part(bloco, sm_xp::Xp({least}, {most}));")
    if parts.block_sounds:
        mods.append(BLOCK_SOUNDS)
        for bloco, nomes in sorted(parts.block_sounds.items()):
            lista = ", ".join(f"Some({json.dumps(n)})" if n else "None" for n in nomes)
            register_extra.append(f"        let bloco = registrar.block_key({json.dumps(parts.mod_id + ':' + bloco)});\n"
                                  f"        registrar.block_part(bloco, sm_som::Sons::new([{lista}]));")
    if parts.block_reverts:
        mods.append(BLOCK_REVERT)
        for bloco, (volta, chance) in sorted(parts.block_reverts.items()):
            register_extra.append(f"        let bloco = registrar.block_key({json.dumps(parts.mod_id + ':' + bloco)});\n"
                                  f"        registrar.block_part(bloco, sm_volta::Volta({json.dumps(volta)}, {chance}));")
    if parts.uses_photo:
        mods.append("mod sm_foto;")
    mods.extend(f"mod sm_{nome};" for nome in sorted(parts.modules))
    if parts.uses_boss:
        mods.append("mod sm_boss;")
    if parts.uses_bloco:
        mods.append("mod sm_bloco;")
        girando = [f"{parts.mod_id}:{i}" for i, (g, _) in sorted(parts.block_features.items()) if g]
        register_extra.append(f"        sm_bloco::register(registrar, {json.dumps(parts.mod_id)}, &[{', '.join(json.dumps(g) for g in girando)}]);")
        if parts.seats or parts.uses_seat:
            join_hooks.append("        sm_bloco::joined(event.kind, event.subject);")
    com_tecla = [(f, s) for f, s in sorted(parts.funcs, key=lambda p: p[0].name) if f.keys]
    if com_tecla:
        # Mesma ordem de `teclas` no pipeline: por nome de função e, nela, a ordem dos gatilhos.
        imports |= {"EntityRef", "ServerHost"}
        mods.append("mod sm_tecla;")
        register_extra.append("        sm_tecla::register(registrar, despachar_tecla);")
        client_tick.append("        sm_tecla::tick(host);")
        donos = [(f, s) for f, s in com_tecla for _ in f.keys]
        bracos = "\n".join(f"        {i} => {s.module}::run(host, Some(e){_defaults(f)}),"
                           for i, (f, s) in enumerate(donos))
        helpers.append("/// Uma tecla foi apertada no jogo de `e`: roda a função dela.\n"
                       "fn despachar_tecla(host: &mut dyn ServerHost, e: EntityRef, tecla: usize) {\n"
                       f"    match tecla {{\n{bracos}\n        _ => {{}}\n    }}\n}}")
    if parts.block_storage:
        imports.add("ModContainer")
        guardam = ", ".join(f"({json.dumps(f'{parts.mod_id}:{i}')}, {n})" for i, n in sorted(parts.block_storage.items()))
        ids = ", ".join(json.dumps(f"{parts.mod_id}:{i}") for i in sorted(parts.block_storage))
        # O jogo salva os itens, abre a tela de baú e derruba tudo quando o bloco é quebrado.
        register_extra.append(
            f"        // blocos com storage\n        for (id, slots) in [{guardam}] {{\n"
            "            let chave = registrar.block_key(id);\n"
            "            let todos: Vec<usize> = (0..slots).collect();\n"
            "            registrar.block_container(&chave, ModContainer {\n"
            "                slots,\n                faces: std::array::from_fn(|_| todos.clone()),\n"
            "                inputs: todos.clone(),\n                outputs: todos,\n                insert_rules: Vec::new(),\n"
            "                menu: Some(format!(\"minecraft:generic_9x{}\", slots / 9)),\n            });\n        }\n"
            f"        registrar.block_entity_type(\"storage\").blocks(&[{ids}]).build();")
    if parts.uses_toast:
        mods.append("mod sm_aviso;")
        register_extra.append("        sm_aviso::register(registrar);")
        client_tick.append("        sm_aviso::tick(host);")
        logout.append("        sm_aviso::limpar();")
    shots = [s for s in parts.items if "on_screenshot" in s.events]
    if shots:
        # F2 com o item na mão principal: o cliente manda o quadro e o servidor roda o on_screenshot.
        imports |= {"ClientHost", "Flow", "ScreenshotEvent", "ServerHost", "EntityRef"}
        kinds = ", ".join(f"{s.module}::KIND" for s in shots)
        register_extra.append(f"        sm_foto::register(registrar, {json.dumps(parts.mod_id + ':sm_photo')}, despachar_foto);")
        methods.append(
            "    /// F2 com um item que tem on_screenshot: a captura vira foto, não PNG.\n"
            "    fn screenshot(&self, host: &mut dyn ClientHost, event: &mut ScreenshotEvent<'_>) -> Flow {\n"
            f"        sm_foto::screenshot(host, event, &[{kinds}])\n    }}")
        body = "\n".join(f"    if id == {s.module}::KIND {{\n        {s.module}::on_screenshot(host, e);\n    }}"
                         for s in shots)
        helpers.append(
            "/// O quadro do F2 chegou ao servidor: roda o on_screenshot do item da mão principal.\n"
            "fn despachar_foto(host: &mut dyn ServerHost, e: EntityRef) {\n"
            "    let id = sm_rt::held_item(&*host, Some(e));\n"
            f"{body}\n}}")
    if parts.uses_anim:
        register_extra.append(f"        geckolib::sync::register(registrar, {json.dumps(parts.mod_id)});")
        mods.append(ANIM_MODULE)
    server_started: list[str] = []  # linhas do server_started
    layer_pre: list[str] = []  # condições do gui_layer_pre (qualquer uma esconde a camada)
    if parts.uis:
        mods.append("mod sm_ui;")
        mods += [f"mod {m};" for m in parts.ui_scripts.values()]
        if parts.ui_scripts and not all_scripts:
            mods.append("mod sm_rt;")
        register_extra.append("        sm_ui::register(registrar);")
        gui_post.insert(0, "        sm_ui::desenhar(host, event.draw);")
        logout.append("        sm_ui::limpar();")
        if any(u.hide for u in parts.uis):
            layer_pre.append("sm_ui::esconde(event.layer)")
    if parts.uses_overlay:
        mods.append("mod sm_tela;")
        register_extra.append("        sm_tela::register(registrar);")
        imports |= {"ClientHost", "RenderGuiPostEvent", "ClientPlayerLoggingOutEvent"}
        client_tick.append("        sm_tela::tick(host);")
        gui_post.append("        sm_tela::desenhar(event.draw);")
        logout.append("        sm_tela::limpar(host);")
        imports |= {"CameraPositionEvent", "ComputeCameraAnglesEvent", "PlayerTurnEvent"}
        methods.append(
            "    /// `:view_from()`: o jogador olha em volta. `:shake_screen()`: gira só a imagem; a mira não muda.\n"
            "    fn compute_camera_angles(&self, host: &dyn ClientHost, event: &mut ComputeCameraAnglesEvent) {\n"
            "        if let Some([yaw, pitch]) = sm_tela::rumo(host, event.partial) {\n"
            "            event.yaw = yaw;\n            event.pitch = pitch;\n        }\n"
            "        if let Some([yaw, pitch]) = sm_tela::olhar(host) {\n"
            "            event.yaw += yaw;\n            event.pitch = (event.pitch + pitch).clamp(-90.0, 90.0);\n        }\n"
            "        if let Some([yaw, pitch, roll]) = sm_tela::tremor(host, event.partial) {\n"
            "            event.yaw += yaw;\n            event.pitch += pitch;\n            event.roll += roll;\n        }\n    }")
        methods.append(
            "    /// `:view_from()`: o giro do dedo, do mouse ou do controle vira a câmera, não o jogador.\n"
            "    fn player_turn(&self, host: &dyn ClientHost, event: &mut PlayerTurnEvent) {\n"
            "        if sm_tela::girar(host, event.x, event.y) {\n"
            "            event.x = 0.0;\n            event.y = 0.0;\n        }\n    }")
        methods.append(
            "    /// `:view_from()`: a câmera fica no ponto exato pedido pelo script.\n"
            "    fn camera_position(&self, host: &dyn ClientHost, event: &mut CameraPositionEvent<'_>) {\n"
            "        if let Some([x, y, z]) = sm_tela::ponto_da_camera(host, event.partial) {\n"
            "            let _ = event.position.set([Some(x), Some(y), Some(z)]);\n        }\n    }")
        imports.add("PlaySoundEvent")
        methods.append(
            "    /// `:mute_world()`: só os sons deste mod tocam.\n"
            "    fn play_sound(&self, _: &mut dyn ClientHost, event: &mut PlaySoundEvent<'_>) {\n"
            "        if sm_tela::cala(&event.original.identifier) {\n            *event.sound = None;\n        }\n    }")
        if any(sc.hide_hud for sc in parts.overlays):
            imports |= {"Flow", "RenderHandEvent"}
            layer_pre.insert(0, "sm_tela::esconde_hud()")
            methods.append(
                "    /// Telas com `hide_hud = true`: enquanto abertas, a mão em primeira pessoa some.\n"
                "    fn render_hand(&self, _: &dyn ClientHost, _: &mut RenderHandEvent<'_, '_>) -> Flow {\n"
                "        if sm_tela::esconde_hud() { Flow::Cancel } else { Flow::Continue }\n    }")
    if parts.title:
        mods.append("mod sm_titulo;")
        imports |= {"ClientHost", "ScreenRenderBackgroundEvent"}
        client_tick.append("        sm_titulo::tick();")
        methods.append(
            "    /// behavior/title/: o fundo da tela de título, atrás do logo e dos botões.\n"
            "    fn screen_render_background(&self, _: &dyn ClientHost, event: &mut ScreenRenderBackgroundEvent<'_>) {\n"
            "        if event.screen.id == \"title\" {\n            sm_titulo::draw(event.draw);\n        }\n    }")
    if parts.uses_photo_view:
        register_extra.append(f"        sm_foto::register_view(registrar, {json.dumps(parts.mod_id)});")
        client_tick.append("        sm_foto::tick_vista();")
        gui_post.append("        sm_foto::desenhar_vista(event.draw);")
        logout.append("        sm_foto::limpar_vista();")
    if layer_pre:
        imports |= {"ClientHost", "Flow", "GuiLayerPreEvent"}
        usa = any("event" in c for c in layer_pre)
        methods.append(
            "    /// Camadas do HUD do jogo escondidas (overlays com hide_hud, HUDs com hide).\n"
            f"    fn gui_layer_pre(&self, _: &dyn ClientHost, {'event' if usa else '_'}: &mut GuiLayerPreEvent<'_>) -> Flow {{\n"
            f"        if {' || '.join(layer_pre)} {{ Flow::Cancel }} else {{ Flow::Continue }}\n    }}")
    if gui_post:
        imports |= {"ClientHost", "RenderGuiPostEvent"}
        host = "host" if any("host" in line for line in gui_post) else "_"
        methods.append(
            "    /// HUDs, overlays abertos pelos scripts (behavior/overlays/, flash, texto) e fotos na tela.\n"
            f"    fn render_gui_post(&self, {host}: &dyn ClientHost, event: &mut RenderGuiPostEvent<'_>) {{\n"
            + "\n".join(gui_post) + "\n    }")
    if logout:
        imports |= {"ClientHost", "ClientPlayerLoggingOutEvent"}
        host = "host" if any("host" in line for line in logout) else "_"
        methods.append(
            f"    fn client_player_logging_out(&self, {host}: &mut dyn ClientHost, _: &mut ClientPlayerLoggingOutEvent) {{\n"
            + "\n".join(logout) + "\n    }")
    if parts.config:
        mods.append("mod sm_conf;")
        register_extra.append("        sm_conf::register(registrar);")
        imports |= {"Host", "SettingChangedEvent", "ServerHost", "ServerStartedEvent"}
        methods.append(
            "    /// behavior/conf/: o cache das opções acompanha o menu.\n"
            "    fn setting_changed(&self, _: &dyn Host, event: &mut SettingChangedEvent<'_>) {\n"
            "        sm_conf::mudou(event.key, event.value);\n    }")
        server_started.append("        sm_conf::atualizar(&*host);")
    if parts.uses_boss:
        server_started.append(f"        sm_boss::limpar_salvas(host, {json.dumps(parts.mod_id)});")
    if server_started:
        imports |= {"ServerHost", "ServerStartedEvent"}
        methods.append(
            "    /// Servidor iniciando: opções do menu e limpeza das barras de chefe salvas.\n"
            "    fn server_started(&self, host: &mut dyn ServerHost, _: &mut ServerStartedEvent) {\n"
            + "\n".join(server_started) + "\n    }")
    server_tick: list[str] = []  # linhas do server_tick (timers, efeitos)
    player_extra: dict[str, list[str]] = {}
    if parts.uses_overlay and all_scripts:
        server_tick.append("        sm_tela::tick_server(host);")
    if parts.uses_ui:
        player_extra.setdefault("join", []).append(
            "        if let Some(p) = host.player(event.player) {\n            sm_ui::join(host, p);\n        }")
    if parts.uses_photo:
        server_tick.append("        sm_foto::tick(host);")
        for trig in ("leave", "respawn", "dimension"):
            player_extra.setdefault(trig, []).append("        sm_foto::esquecer(event.player);")
    if "guarda" in parts.modules:
        player_extra.setdefault("open_container", []).append("        sm_guarda::abriu(host, event.player, event.menu_type, event.menu);")
        player_extra.setdefault("close_container", []).append(
            "        if let Some(u) = event.player.entity().uuid(host) {\n            sm_guarda::fechou(u);\n        }")
    if parts.uses_boss:
        server_tick.append("        sm_boss::tick(host);")
    if parts.seats or parts.uses_seat:
        server_tick.append("        sm_bloco::tick(host);")
    if parts.projectiles:
        server_tick.append("        sm_projetil::tick(host);")
    if parts.gecko_armor:
        server_tick.append("        geckolib::armor::server_tick(host);")
    if parts.damage_bonus:
        bonus = ", ".join(f"({json.dumps(i)}, {json.dumps(t)}, {q!r})" for i, t, q in parts.damage_bonus)
        mods.append(DAMAGE_BONUS.replace("/*BONUS*/", bonus))
        server_tick.append("        sm_dano::tick(&*host);")
    if parts.hitboxes:
        mods.append("mod sm_parte;")
        register_extra.append("        sm_parte::register(registrar);")
        server_tick.append("        sm_parte::varrer(host);")
    if parts.armor_bonus:
        server_tick.append("        sm_armadura::tick(host);")
    _item_extra_110(parts.items, player_extra)
    _item_events_110(parts.items, methods, imports)
    _items_and_funcs(parts, methods, imports, register_commands, server_tick, player_extra)
    _effects(parts, methods, imports, register_extra, server_tick, helpers)
    if parts.forms:
        mods.append("mod sm_form;")
        _forms(parts, register_commands)
        if any(f.screen for f in parts.forms):
            mods.append("mod sm_form_tela;")
            server_tick.append(_form_screens(parts))
    server_tick.extend(ganchos.linhas_do_tick(parts, scripts))
    if ganchos.usados(parts):
        imports |= {"EntityRef", "ServerHost"}
        helpers.append(ganchos.despachante(parts, _defaults))
    if parts.items or parts.blocks or parts.funcs or parts.effect_scripts or parts.form_scripts or parts.projectiles or parts.armor_bonus or parts.uses_photo or parts.uses_boss or (parts.uses_overlay and all_scripts) or parts.gecko_armor or parts.hitboxes or parts.damage_bonus or "        sm_bloco::tick(host);" in server_tick:
        imports |= {"ServerTickEvent", "ServerHost"}
        uses = any("host" in line for line in server_tick)
        head = "        let t = sm_rt::now() as u64;\n" if any("t %" in line for line in server_tick) else ""
        methods.append(
            "    /// Relógio dos scripts (cooldowns), timers das funções e efeitos ativos.\n"
            f"    fn server_tick(&self, {'host' if uses else '_'}: &mut dyn ServerHost, _: &mut ServerTickEvent<'_>) {{\n"
            + ("        sm_rt::tick_server();\n" if all_scripts else "") + head + "\n".join(server_tick) + "\n    }")

    com_tick = tipos_com_tick(parts, scripts)
    if com_tick:
        mods.append("mod sm_tick;")
        join_hooks.append("        sm_tick::entrou(event.subject.id(), event.kind, event.dimension);")
        tick = [f"            if kind == {json.dumps(kind)} {{\n                sm_parte::tick(host, e, kind);\n            }}"
                for kind in sorted(parts.hitboxes)]
        tick += [f"            if kind == {s.module}::KIND {{\n"
                 f"                sm_rt::know(id, {i});\n"
                 f"                {s.module}::tick(host, e);\n            }}" for i, s in enumerate(scripts)]
        tick += [f"            if kind == {json.dumps(kind)} {{\n"
                 f"                sm_estado::tick(host, e, &[{', '.join(json.dumps(n) for n in nomes)}]);\n            }}"
                 for kind, nomes in sorted(parts.server_states.items())]
        imports |= {"HostSide", "LevelTickPostEvent"}
        methods.append(
            "    /// No servidor, uma vez por mundo e por tick: as partes do corpo, a IA dos scripts e as situações de\n"
            "    /// animação dos mobs do mod. Nunca por entity_tick_post, que pesa em todos os mobs do jogo (sm_tick.rs).\n"
            "    fn level_tick_post(&self, host: HostSide<'_>, event: &mut LevelTickPostEvent) {\n"
            "        let HostSide::Server(host) = host else { return };\n"
            "        for (id, kind) in sm_tick::da_vez(&*host, event.level) {\n"
            "            let Some(e) = sm_tick::anda(&*host, id, event.level) else { continue };\n"
            + "\n".join(tick) + "\n        }\n    }"
        )
    if scripts:
        imports |= {"HostSide", "EntityJoinLevelEvent", "EntityLeaveLevelEvent", "Flow", "ServerHost"}
        join = []
        for i, s in enumerate(scripts):
            spawn = ""
            if "on_spawn" in s.events and "on_load" in s.events:
                spawn = (f"\n            if event.loaded_from_disk {{\n                {s.module}::load(host, event.subject);\n"
                         f"            }} else {{\n                {s.module}::spawn(host, event.subject);\n            }}")
            elif "on_spawn" in s.events:
                spawn = f"\n            if !event.loaded_from_disk {{\n                {s.module}::spawn(host, event.subject);\n            }}"
            elif "on_load" in s.events:
                spawn = f"\n            if event.loaded_from_disk {{\n                {s.module}::load(host, event.subject);\n            }}"
            join.append(f"        if event.kind == {s.module}::KIND {{\n            sm_rt::know(event.subject.id(), {i});{spawn}\n        }}")
        join_hooks.extend(join)
        leave = [f"        if event.kind == {s.module}::KIND {{\n            {s.module}::leave(event.entity);\n        }}" for s in scripts]
        methods.append(
            "    fn entity_leave_level(&self, host: HostSide<'_>, event: &mut EntityLeaveLevelEvent<'_>) {\n"
            "        if !matches!(host, HostSide::Server(_)) {\n            return;\n        }\n"
            + "\n".join(leave) + "\n        sm_rt::forget(event.entity);\n    }"
        )
        hurt = [s for s in scripts if "on_hurt" in s.events]
        attack = [(i, s) for i, s in enumerate(scripts) if "on_attack" in s.events]
        if hurt or attack:
            imports |= {"HitHost", "LivingIncomingDamageEvent"}
            body = immune_lines + ["        let fonte = sm_rt::Fonte::new(event.source.damage_type, event.source.causing);",
                    "        let mut dano = event.container.new_damage() as f64;",
                    "        let mut mudou = false;"]
            for s in hurt:
                body.append(
                    f"        if event.kind == {s.module}::KIND {{\n"
                    f"            if let Some(d) = {s.module}::hurt(event.entity as u32, dano, &fonte) {{\n"
                    "                dano = d;\n                mudou = true;\n            }\n        }"
                )
            if attack:
                arms = "\n".join(
                    f"                Some({i}) => {s.module}::attack(a, event.entity as u32, dano, event.kind),"
                    for i, s in attack
                )
                body.append(
                    "        if let Some(a) = fonte.attacker {\n"
                    "            let novo = match sm_rt::kind_of(a) {\n"
                    f"{arms}\n                _ => None,\n            }};\n"
                    "            if let Some(d) = novo {\n                dano = d;\n                mudou = true;\n            }\n        }"
                )
            body.append("        if mudou {\n            if dano <= 0.0 {\n                return Flow::Cancel;\n            }\n"
                        "            let _ = event.container.set_new_damage(dano as f32);\n        }\n        Flow::Continue")
            immune_done = True
            methods.append(
                "    /// on_hurt e on_attack dos scripts: trocam o dano antes de ele ser aplicado.\n"
                "    fn living_incoming_damage(&self, _: &mut dyn HitHost, event: &mut LivingIncomingDamageEvent<'_>) -> Flow {\n"
                + "\n".join(body) + "\n    }"
            )
        death = [s for s in scripts if "on_death" in s.events]
        kill = [(i, s) for i, s in enumerate(scripts) if "on_kill" in s.events]
        if death or kill:
            imports |= {"LivingDeathEvent"}
            arms = "\n".join(
                f"        if event.kind == {s.module}::KIND {{\n"
                f"            if let Some(e) = host.entity(event.entity) {{\n"
                f"                {s.module}::death(host, e, &fonte);\n            }}\n        }}"
                for s in death
            )
            if kill:
                karms = "\n".join(f"                Some({i}) => {s.module}::kill(host, a, event.entity, event.kind),"
                                  for i, s in kill)
                arms += ("\n        if let Some(id) = fonte.attacker\n            && let Some(a) = host.entity(id)\n        {\n"
                         "            match sm_rt::kind_of(id) {\n"
                         f"{karms}\n                _ => {{}}\n            }}\n        }}")
            methods.append(
                "    /// on_death do mob que morreu; on_kill do mob que matou.\n"
                "    fn living_death(&self, host: &mut dyn ServerHost, event: &mut LivingDeathEvent<'_>) -> Flow {\n"
                "        let fonte = sm_rt::Fonte::new(event.source.damage_type, event.source.causing);\n"
                f"{arms}\n        Flow::Continue\n    }}"
            )
        _more_events(scripts, methods, imports, bool(parts.hitboxes))
        _mob_events_110(scripts, methods, imports)

    if immune_lines and not immune_done:
        imports |= {"HitHost", "LivingIncomingDamageEvent", "Flow"}
        methods.append(
            "    /// [entity].immune: esses danos não chegam ao mob.\n"
            "    fn living_incoming_damage(&self, _: &mut dyn HitHost, event: &mut LivingIncomingDamageEvent<'_>) -> Flow {\n"
            + "\n".join(immune_lines) + "\n        Flow::Continue\n    }")
    if client_tick:
        imports |= {"ClientHost", "ClientTickPostEvent"}
        uses_host = any("host" in line for line in client_tick)
        methods.append(
            f"    fn client_tick_post(&self, {'host' if uses_host else '_'}: &mut dyn ClientHost, _: &mut ClientTickPostEvent) {{\n"
            + "\n".join(client_tick) + "\n    }")
    if register_commands:
        imports |= {"RegisterCommandsEvent", "Command", "CommandSource", "CommandInvocation", "CommandArgumentValue"}
        methods.append(
            "    /// Comandos das funções de behavior/func/.\n"
            "    fn register_commands(&self, _: &mut dyn ServerHost, event: &mut RegisterCommandsEvent<'_>) {\n"
            + "\n".join(register_commands) + "\n    }")
        helpers.append(COMMAND_HELPERS)

    if register_extra:
        imports |= {"Registrar", "RegistrationContext"}
        methods.insert(0,
            "    fn register(&self, registrar: &mut dyn Registrar, _: &RegistrationContext) {\n"
            + "\n".join(register_extra) + "\n    }")

    if join_hooks:
        imports |= {"EntityJoinLevelEvent", "Flow", "ServerHost"}
        methods.append(
            "    /// Entrada no mundo (também ao carregar um chunk): [ai] tira os goals vanilla;\n"
            "    /// os scripts começam a cuidar do mob.\n"
            f"    fn entity_join_level(&self, {'host' if any('host' in j for j in join_hooks) else '_'}: "
            "&mut dyn ServerHost, event: &mut EntityJoinLevelEvent<'_>) -> Flow {\n"
            + "\n".join(join_hooks) + "\n        Flow::Continue\n    }"
        )
    if parts.professions:
        from ..behaviors.professions import register_rust
        imports |= {"RegistrationContext", "RegisterVillagerProfessionsEvent"}
        methods.append(
            "    /// As profissões de behavior/professions/.\n"
            "    fn register_villager_professions(&self, _: &RegistrationContext, event: &mut RegisterVillagerProfessionsEvent<'_>) {\n"
            + register_rust(parts.professions, parts.mod_id) + "\n    }")
    if parts.loot_extras:
        from ..behaviors.loot import register_rust as saques
        imports |= {"DataLoadContext", "LootTableLoadEvent"}
        methods.append(
            "    /// O que add_to de behavior/loot/ acrescenta aos saques do jogo.\n"
            "    fn loot_table_load(&self, _: &dyn DataLoadContext, event: &mut LootTableLoadEvent<'_>) {\n"
            + saques(parts.loot_extras) + "\n    }")
    # Por último: estes juntam as linhas deles aos métodos que os outros recursos já escreveram.
    for hook, linhas in ganchos.linhas_dos_hooks(parts, scripts).items():
        ganchos.inserir(methods, imports, hook, linhas)
    if any("attacking" in nomes for nomes in parts.server_states.values()):
        ganchos.inserir(methods, imports, "living_damage_post", [
            "        if event.source.direct == event.source.causing {\n"
            "            sm_estado::golpeou(event.source.causing as u32);\n        }"])
    if parts.projectiles:
        _projectile_impact(methods, imports)
    if com_tick:
        ganchos.inserir(methods, imports, "entity_leave_level", [
            "        if matches!(host, HostSide::Server(_)) {\n"
            "            sm_tick::saiu(event.entity, event.dimension);\n        }"])
        ganchos.inserir(methods, imports, "server_stopped", ["        sm_tick::reset();"])
    if parts.hitboxes:
        ganchos.inserir(methods, imports, "server_stopped", ["        sm_parte::reset();"])
    if parts.damage_bonus:
        ganchos.inserir(methods, imports, "living_incoming_damage", [
            "        // Dano a mais de cada arma ([[damage_bonus]]).\n"
            "        if let Some(arma) = event.weapon.map(|w| w.item()) {\n"
            "            let a_mais = sm_dano::a_mais(arma, event.kind);\n            if a_mais > 0.0 {\n"
            "                let novo = event.container.new_damage() + a_mais;\n"
            "                let _ = event.container.set_new_damage(novo);\n            }\n        }"])
        ganchos.inserir(methods, imports, "server_stopped", ["        sm_dano::reset();"])
    gecko_names = {"AnimationController", "AnimationState", "GeoEntityRenderer"}
    if any(m.easing for m in parts.gecko):
        gecko_names.add("Easing")
    if any(m.triggers for m in parts.gecko):
        gecko_names.add("RawAnimation")
    gecko_use = (f"use crate::geckolib::{{{', '.join(sorted(gecko_names))}}};\n" if parts.gecko else "")
    return (
        "//! Gerado pelo compilador StarlingNative. Edite o addon de origem, não este arquivo.\n\n"
        + "\n".join(mods) + ("\n\n" if mods else "")
        + f"use mod_api::{{{', '.join(sorted(imports))}}};\n"
        + gecko_use
        + "\n#[derive(Default)]\nstruct Mod;\n\n#[mod_api::sunrise_mod]\nimpl Hooks for Mod {\n"
        + "\n\n".join(methods) + "\n}\n"
        + ("\n" + "\n\n".join(helpers) + "\n" if helpers else "")
    )
