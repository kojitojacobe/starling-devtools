//! Métodos de entidade e ser vivo (corpo, montaria, laço, élitro, atributos, uso de item).
//! Copiado para o mod como `src/sm_entidade.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::ops::ControlFlow;

use mod_api::{EntityRef, Host, LivingRef, ServerHost};

use crate::sm_rt::{bloco, mao, pt, Ent, Pt, V3};

fn vivo(h: &dyn Host, e: Ent) -> Option<LivingRef> {
    e.and_then(|e| h.living(e))
}

fn canto(b: [i32; 3]) -> V3 {
    [b[0] as f64, b[1] as f64, b[2] as f64]
}

// ---- posição e corpo

pub fn block_pos(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.block_position(h)).map(canto).unwrap_or([0.0; 3])
}

pub fn previous_pos(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.previous_position(h)).unwrap_or([0.0; 3])
}

pub fn body_yaw(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.body_yaw(h)).unwrap_or(0.0) as f64
}

pub fn set_body_yaw(h: &mut dyn ServerHost, e: Ent, graus: f64) {
    if let (Some(e), true) = (e, graus.is_finite()) {
        let _ = e.set_body_yaw(h, graus as f32);
    }
}

pub fn head_yaw(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.head_yaw(h)).unwrap_or(0.0) as f64
}

pub fn set_head_yaw(h: &mut dyn ServerHost, e: Ent, graus: f64) {
    if let (Some(e), true) = (e, graus.is_finite()) {
        let _ = e.set_head_yaw(h, graus as f32);
    }
}

/// Manda a velocidade atual para o jogo do próprio jogador (sem isso ele pode não sentir o empurrão).
pub fn sync_velocity(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.sync_velocity(h);
    }
}

pub fn width(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.dimensions(h)).map_or(0.0, |d| d[0])
}

pub fn height(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.dimensions(h)).map_or(0.0, |d| d[1])
}

pub fn eye_height(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.eye_height(h)).unwrap_or(0.0)
}

pub fn pose(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.pose(h)).unwrap_or("").to_string()
}

pub fn is_sitting(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_sitting(h)).unwrap_or(false)
}

pub fn hit_vertical(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.vertical_collision(h)).unwrap_or(false)
}

pub fn block_below(h: &dyn Host, e: Ent) -> String {
    let Some(b) = e.and_then(|e| e.on_block(h)) else { return String::new() };
    crate::sm_rt::block_at(h, e, Pt::V(canto(b)))
}

pub fn block_below_pos(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.on_block(h)).map(canto).unwrap_or([0.0; 3])
}

// ---- estado

pub fn max_air(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.max_air_supply(h)).unwrap_or(0) as f64
}

pub fn damage_cooldown(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.damage_cooldown_time(h)).unwrap_or(0) as f64
}

pub fn set_damage_cooldown(h: &mut dyn ServerHost, e: Ent, ticks: f64) {
    if let Some(e) = e {
        let _ = e.set_damage_cooldown_time(h, ticks.clamp(0.0, 72000.0) as i32);
    }
}

pub fn is_invulnerable(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.permanently_invulnerable(h)).unwrap_or(false)
}

pub fn is_fire_immune(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.fire_immune(h)).unwrap_or(false)
}

pub fn set_fire_immune(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_fire_immunity(h, on);
    }
}

pub fn has_gravity(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.no_gravity(h)).is_some_and(|sem| !sem)
}

pub fn custom_name(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.custom_name(h).ok().flatten()).map(|t| h.text_string(&t)).unwrap_or_default()
}

pub fn is_name_visible(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.custom_name_visible(h)).unwrap_or(false)
}

pub fn category(h: &dyn Host, e: Ent) -> String {
    use mod_api::MobCategory as C;
    match e.and_then(|e| e.classification(h)) {
        Some(C::Monster) => "monster",
        Some(C::Creature) => "creature",
        Some(C::Ambient) => "ambient",
        Some(C::Axolotls) => "axolotls",
        Some(C::UndergroundWaterCreature) => "underground_water_creature",
        Some(C::WaterCreature) => "water_creature",
        Some(C::WaterAmbient) => "water_ambient",
        Some(_) => "misc",
        None => "",
    }
    .to_string()
}

pub fn portal_cooldown(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.portal_cooldown(h)).unwrap_or(0) as f64
}

pub fn set_portal_cooldown(h: &mut dyn ServerHost, e: Ent, ticks: f64) {
    if let Some(e) = e {
        let _ = e.set_portal_cooldown(h, ticks.clamp(0.0, 1.0e6) as i32);
    }
}

// ---- montaria e dimensão

pub fn root_vehicle(h: &dyn Host, e: Ent) -> Ent {
    let eu = e?;
    eu.root_vehicle(h).filter(|v| v.id() != eu.id())
}

pub fn passengers(h: &dyn Host, e: Ent) -> Vec<EntityRef> {
    let mut v = Vec::new();
    if let Some(e) = e {
        let _ = e.visit_passengers(h, &mut |p| {
            v.push(p);
            ControlFlow::Continue(())
        });
    }
    v
}

pub fn driver(h: &dyn Host, e: Ent) -> Ent {
    e.and_then(|e| e.controlling_passenger(h)).map(|l| l.entity())
}

pub fn shares_vehicle(h: &dyn Host, e: Ent, outra: Ent) -> bool {
    match (e, outra) {
        (Some(a), Some(b)) if a.id() != b.id() => a.is_passenger_of_same_vehicle(h, b).unwrap_or(false),
        _ => false,
    }
}

pub fn teleport_dimension(h: &mut dyn ServerHost, e: Ent, dimensao: &str, p: V3) -> bool {
    let (Some(e), Some(at)) = (e, crate::sm_rt::finite(p)) else { return false };
    e.teleport_to_level(h, dimensao, at, None)
}

// ---- laço

pub fn leash_to(h: &mut dyn ServerHost, e: Ent, dono: Ent) -> bool {
    match (e, dono) {
        (Some(e), Some(d)) => e.leash_to(h, d),
        _ => false,
    }
}

pub fn leash_to_fence(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    match (e, pt(&*h, p)) {
        (Some(e), Some(v)) => e.leash_to_knot(h, bloco(v)),
        _ => false,
    }
}

pub fn unleash(h: &mut dyn ServerHost, e: Ent, soltar: bool) -> bool {
    e.is_some_and(|e| e.detach_leash(h, soltar))
}

pub fn leash_holder(h: &dyn Host, e: Ent) -> Ent {
    match e.and_then(|e| e.leash_holder(h)) {
        Some(mod_api::LeashHolder::Entity(d)) => Some(d),
        _ => None,
    }
}

pub fn is_leashed(h: &dyn Host, e: Ent) -> bool {
    matches!(
        e.and_then(|e| e.leash_holder(h)),
        Some(mod_api::LeashHolder::Entity(_) | mod_api::LeashHolder::Knot(_))
    )
}

// ---- élitro

pub fn start_gliding(h: &mut dyn ServerHost, e: Ent) -> bool {
    vivo(&*h, e).is_some_and(|l| l.start_gliding(h))
}

pub fn stop_gliding(h: &mut dyn ServerHost, e: Ent) {
    if let Some(l) = vivo(&*h, e) {
        let _ = l.stop_gliding(h);
    }
}

pub fn gliding_ticks(h: &dyn Host, e: Ent) -> f64 {
    vivo(h, e).and_then(|l| l.gliding_ticks(h)).unwrap_or(0) as f64
}

// ---- combate

pub fn last_victim(h: &dyn Host, e: Ent) -> Ent {
    vivo(h, e).and_then(|l| l.last_hurt_mob(h)).map(|(alvo, _)| alvo)
}

pub fn kill_credit(h: &dyn Host, e: Ent) -> Ent {
    vivo(h, e).and_then(|l| l.kill_credit(h))
}

// ---- modificadores de atributo

pub fn attribute_base(h: &dyn Host, e: Ent, atributo: &str) -> f64 {
    vivo(h, e).and_then(|l| l.attribute_base(h, atributo)).unwrap_or(0.0)
}

/// "Força extra" -> "for_a_extra": o jogo só aceita letras minúsculas sem acento, números e _ no nome.
fn id_do_modificador(mod_id: &str, nome: &str) -> Option<mod_api::Identifier> {
    let nome: String = nome
        .to_lowercase()
        .chars()
        .map(|c| if c.is_ascii_lowercase() || c.is_ascii_digit() || "_-./".contains(c) { c } else { '_' })
        .collect();
    mod_api::Identifier::from_parts(mod_id, &nome).ok()
}

pub fn add_modifier(
    h: &mut dyn ServerHost, e: Ent, mod_id: &str, atributo: &str, nome: &str, valor: f64, operacao: &str, salvar: bool,
) -> bool {
    use mod_api::{AttributeModifier, AttributeOperation as Op, ModifierLifetime as Vida};
    let (Some(l), Some(id)) = (vivo(&*h, e), id_do_modificador(mod_id, nome)) else { return false };
    if !valor.is_finite() {
        return false;
    }
    let op = match operacao {
        "multiply_base" => Op::AddMultipliedBase,
        "multiply_total" => Op::AddMultipliedTotal,
        _ => Op::AddValue,
    };
    let vida = if salvar { Vida::Permanent } else { Vida::Transient };
    l.replace_attribute_modifier(h, atributo, AttributeModifier::new(id, valor, op), vida)
}

pub fn remove_modifier(h: &mut dyn ServerHost, e: Ent, mod_id: &str, atributo: &str, nome: &str) -> bool {
    let (Some(l), Some(id)) = (vivo(&*h, e), id_do_modificador(mod_id, nome)) else { return false };
    l.remove_attribute_modifier(h, atributo, &id)
}

pub fn has_modifier(h: &dyn Host, e: Ent, mod_id: &str, atributo: &str, nome: &str) -> bool {
    let (Some(l), Some(id)) = (vivo(h, e), id_do_modificador(mod_id, nome)) else { return false };
    let id = id.to_string();
    let mut tem = false;
    let _ = l.visit_attribute_modifiers(h, atributo, &mut |m| {
        tem = m.id == id;
        if tem { ControlFlow::Break(()) } else { ControlFlow::Continue(()) }
    });
    tem
}

// ---- uso de item (comer, arco, escudo)

pub fn is_using_item(h: &dyn Host, e: Ent) -> bool {
    vivo(h, e).and_then(|l| l.used_item_hand(h)).is_some()
}

pub fn use_ticks_left(h: &dyn Host, e: Ent) -> f64 {
    vivo(h, e).and_then(|l| l.item_use_remaining(h)).unwrap_or(0) as f64
}

pub fn start_using_item(h: &mut dyn ServerHost, e: Ent, m: &str) -> bool {
    vivo(&*h, e).is_some_and(|l| l.start_using_item(h, mao(m)))
}

pub fn stop_using_item(h: &mut dyn ServerHost, e: Ent) {
    if let Some(l) = vivo(&*h, e) {
        let _ = l.release_using_item(h);
    }
}
