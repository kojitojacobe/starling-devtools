//! Métodos de mobs, projéteis, aldeões, itens no chão, hologramas e times.
//! Copiado para o mod como `src/sm_mob.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use mod_api::{Compound, DisplayRef, Host, Identifier, ItemEntityRef, MobRef, ProjectileRef, ScoreHolder, ServerHost, Text};

use crate::sm_rt::{bloco, encaixe, finite, pilha, pt, v_mul, v_norm, v_sub, Ent, Pt, V3};

fn mob(h: &dyn Host, e: Ent) -> Option<MobRef> {
    e.and_then(|e| h.mob(e))
}

// ---- comportamento

pub fn is_aggressive(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.is_aggressive(h)).unwrap_or(false)
}

pub fn set_aggressive(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(m) = mob(&*h, e) {
        let _ = m.set_aggressive(h, on);
    }
}

pub fn has_ai(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.no_ai(h)).is_some_and(|sem| !sem)
}

pub fn pause_ai(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    mob(&*h, e).is_some_and(|m| m.set_ai_paused(h, on).is_ok())
}

pub fn is_navigating(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.is_done(h)).is_some_and(|parado| !parado)
}

pub fn set_navigation_speed(h: &mut dyn ServerHost, e: Ent, v: f64) {
    if let (Some(m), true) = (mob(&*h, e), v.is_finite()) {
        let _ = m.set_navigation_speed(h, v.clamp(0.0, 100.0));
    }
}

pub fn set_home(h: &mut dyn ServerHost, e: Ent, p: Pt, raio: f64) -> bool {
    match (mob(&*h, e), pt(&*h, p)) {
        (Some(m), Some(v)) => m.restrict_to(h, bloco(v), raio.clamp(1.0, 1024.0) as i32),
        _ => false,
    }
}

pub fn clear_home(h: &mut dyn ServerHost, e: Ent) {
    if let Some(m) = mob(&*h, e) {
        let _ = m.clear_restriction(h);
    }
}

pub fn has_home(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.has_restriction(h)).unwrap_or(false)
}

pub fn home_pos(h: &dyn Host, e: Ent) -> V3 {
    if !has_home(h, e) {
        return [0.0; 3];
    }
    let b = mob(h, e).and_then(|m| m.restrict_center(h));
    b.map_or([0.0; 3], |b| [f64::from(b[0]) + 0.5, f64::from(b[1]), f64::from(b[2]) + 0.5])
}

pub fn in_home(h: &dyn Host, e: Ent, p: Pt) -> bool {
    match (mob(h, e), pt(h, p)) {
        (Some(m), Some(v)) => m.is_within_restriction(h, bloco(v)).unwrap_or(false),
        _ => false,
    }
}

pub fn can_pick_up_items(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.can_pick_up_loot(h)).unwrap_or(false)
}

pub fn set_can_pick_up_items(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(m) = mob(&*h, e) {
        let _ = m.set_can_pick_up_loot(h, on);
    }
}

pub fn is_left_handed(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.main_arm(h)) == Some(mod_api::MainHand::Left)
}

pub fn set_left_handed(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(m) = mob(&*h, e) {
        let _ = m.set_left_handed(h, on);
    }
}

pub fn set_sitting(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    mob(&*h, e).is_some_and(|m| m.set_in_sitting_pose(h, on))
}

pub fn set_can_open_doors(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    mob(&*h, e).is_some_and(|m| m.set_can_open_doors(h, on))
}

pub fn set_can_float(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    mob(&*h, e).is_some_and(|m| m.set_can_float(h, on))
}

pub fn set_path_cost(h: &mut dyn ServerHost, e: Ent, terreno: &str, custo: f64) -> bool {
    let tipo = mod_api::PathType::from_name(&terreno.to_uppercase());
    custo.is_finite() && mob(&*h, e).is_some_and(|m| m.set_pathfinding_malus(h, tipo, custo as f32))
}

pub fn is_persistent(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.persistence_required(h)).unwrap_or(false)
}

pub fn remove_goal(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    let Some(m) = mob(&*h, e) else { return false };
    let id = id.trim_start_matches("minecraft:");
    m.remove_goal(h, id).unwrap_or(0) + m.remove_target_goal(h, id).unwrap_or(0) > 0
}

pub fn equipment_drop_chance(h: &dyn Host, e: Ent, onde: &str) -> f64 {
    let l = e.and_then(|e| h.living(e));
    l.and_then(|l| l.equipment_drop_chance(h, encaixe(onde))).map_or(0.0, |c| c.to_string().parse().unwrap_or(0.0))
}

pub fn in_melee_range(h: &dyn Host, e: Ent, alvo: Ent) -> bool {
    match (e.and_then(|e| h.living(e)), alvo) {
        (Some(l), Some(a)) => l.in_melee_range(h, a).unwrap_or(false),
        _ => false,
    }
}

// ---- projéteis

fn projetil(h: &dyn ServerHost, e: Ent) -> Option<ProjectileRef> {
    e.and_then(|e| h.projectile(e))
}

/// Arremessa para onde a entidade olha: bola de neve, ovo, pérola, frasco, carga de vento.
pub fn throw_projectile(h: &mut dyn ServerHost, e: Ent, tipo: &str, forca: f64, desvio: f64) -> Ent {
    let dono = e.and_then(|e| h.living(e))?;
    let id = Identifier::parse(tipo).ok()?;
    let stack = pilha(&*h, tipo, 1.0)?;
    let (forca, desvio) = (forca.clamp(0.0, 20.0) as f32, desvio.clamp(0.0, 100.0) as f32);
    h.spawn_projectile_from_rotation(dono, &id, &stack, 0.0, forca, desvio).map(|p| p.entity())
}

/// Atira uma flecha (ou outro projétil) dos olhos da entidade na direção do ponto.
pub fn shoot_at(h: &mut dyn ServerHost, e: Ent, p: Pt, tipo: &str, forca: f64) -> Ent {
    let eu = e?;
    let nivel = eu.level(&*h)?;
    let olhos = eu.eye_position(&*h)?;
    let destino = pt(&*h, p)?;
    let dir = v_norm(v_sub(destino, olhos));
    if dir == [0.0; 3] {
        return None;
    }
    let inicio = finite([olhos[0] + dir[0] * 0.5, olhos[1] - 0.1 + dir[1] * 0.5, olhos[2] + dir[2] * 0.5])?;
    let novo = nivel.summon(h, tipo, inicio, Compound::new()).ok().flatten()?;
    let Some(tiro) = h.projectile(novo) else {
        // Não é projétil (um mob, por exemplo): não deixa a entidade solta no mundo.
        let _ = novo.discard(h);
        return None;
    };
    let _ = tiro.set_owner(h, Some(eu));
    let _ = novo.set_delta_movement(h, v_mul(dir, forca.clamp(0.0, 20.0)));
    Some(novo)
}

pub fn set_owner(h: &mut dyn ServerHost, e: Ent, dono: Ent) -> bool {
    projetil(&*h, e).is_some_and(|p| p.set_owner(h, dono))
}

pub fn arrow_damage(h: &mut dyn ServerHost, e: Ent) -> f64 {
    projetil(&*h, e).and_then(|p| p.base_damage(&*h)).unwrap_or(0.0)
}

pub fn set_arrow_damage(h: &mut dyn ServerHost, e: Ent, v: f64) -> bool {
    v.is_finite() && projetil(&*h, e).is_some_and(|p| p.set_base_damage(h, v.clamp(0.0, 1.0e4)))
}

pub fn set_arrow_critical(h: &mut dyn ServerHost, e: Ent, on: bool) -> bool {
    projetil(&*h, e).is_some_and(|p| p.set_critical(h, on))
}

pub fn set_pierce_level(h: &mut dyn ServerHost, e: Ent, n: f64) -> bool {
    projetil(&*h, e).is_some_and(|p| p.set_pierce_level(h, n.clamp(0.0, 127.0) as i8).is_ok())
}

pub fn set_arrow_pickup(h: &mut dyn ServerHost, e: Ent, quem: &str) -> bool {
    let quem = match quem {
        "nobody" => mod_api::ArrowPickup::Disallowed,
        "creative" => mod_api::ArrowPickup::CreativeOnly,
        _ => mod_api::ArrowPickup::Allowed,
    };
    projetil(&*h, e).is_some_and(|p| p.set_pickup(h, quem))
}

// ---- aldeões

pub fn profession(h: &mut dyn ServerHost, e: Ent) -> String {
    e.and_then(|e| h.merchant(e)).and_then(|m| m.profession(&*h)).unwrap_or_default()
}

pub fn set_profession(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    e.and_then(|e| h.merchant(e)).is_some_and(|m| m.set_profession(h, id))
}

pub fn villager_level(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.merchant(e)).and_then(|m| m.level(&*h)).unwrap_or(0) as f64
}

pub fn set_villager_level(h: &mut dyn ServerHost, e: Ent, n: f64) -> bool {
    e.and_then(|e| h.merchant(e)).is_some_and(|m| m.set_level(h, n.clamp(1.0, 5.0) as i32))
}

pub fn villager_type(h: &mut dyn ServerHost, e: Ent) -> String {
    e.and_then(|e| h.merchant(e)).and_then(|m| m.villager_type(&*h)).unwrap_or_default()
}

pub fn set_villager_type(h: &mut dyn ServerHost, e: Ent, id: &str) -> bool {
    e.and_then(|e| h.merchant(e)).is_some_and(|m| m.set_villager_type(h, id))
}

// ---- item no chão

fn no_chao(h: &dyn Host, e: Ent) -> Option<ItemEntityRef> {
    e.and_then(|e| h.item_entity(e))
}

pub fn ground_item(h: &dyn Host, e: Ent) -> String {
    no_chao(h, e).and_then(|i| i.with_stack(h, |s| s.item().id(h).map(str::to_string))).flatten().unwrap_or_default()
}

pub fn ground_item_count(h: &dyn Host, e: Ent) -> f64 {
    no_chao(h, e).and_then(|i| i.with_stack(h, |s| s.count())).unwrap_or(0) as f64
}

/// Espera em ticks até poder pegar; -1 = ninguém pega.
pub fn set_pickup_delay(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(i) = no_chao(&*h, e) else { return false };
    if ticks < 0.0 { i.set_never_pickup(h) } else { i.set_pickup_delay(h, ticks.min(32766.0) as i32) }
}

// ---- hologramas (text_display, block_display, item_display)

fn criar(h: &mut dyn ServerHost, e: Ent, p: Pt, tipo: &str) -> Option<DisplayRef> {
    let nivel = e.and_then(|e| e.level(&*h))?;
    let v = pt(&*h, p).and_then(finite)?;
    let novo = nivel.summon(h, tipo, v, Compound::new()).ok().flatten()?;
    h.display(novo)
}

pub fn spawn_text(h: &mut dyn ServerHost, e: Ent, p: Pt, texto: &str) -> Ent {
    let d = criar(h, e, p, "minecraft:text_display")?;
    let _ = d.set_text(h, Text::literal(texto));
    let _ = d.set_billboard(h, mod_api::Billboard::Center);
    Some(d.entity())
}

pub fn spawn_block_display(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) -> Ent {
    let estado = h.block_state_id(id)?;
    let d = criar(h, e, p, "minecraft:block_display")?;
    let _ = d.set_block_state(h, estado);
    Some(d.entity())
}

pub fn spawn_item_display(h: &mut dyn ServerHost, e: Ent, p: Pt, item: &str) -> Ent {
    let stack = pilha(&*h, item, 1.0)?;
    let d = criar(h, e, p, "minecraft:item_display")?;
    let _ = d.set_item(h, Some(stack));
    Some(d.entity())
}

pub fn set_display_text(h: &mut dyn ServerHost, e: Ent, texto: &str) -> bool {
    e.and_then(|e| h.display(e)).is_some_and(|d| d.set_text(h, Text::literal(texto)).unwrap_or(false))
}

pub fn set_display_scale(h: &mut dyn ServerHost, e: Ent, v: V3) -> bool {
    let Some(d) = e.and_then(|e| h.display(e)) else { return false };
    let (Some(mut t), Some(v)) = (d.transformation(&*h), finite(v)) else { return false };
    t.scale = v.map(|x| x.clamp(-64.0, 64.0) as f32);
    d.set_transformation(h, t)
}

pub fn set_display_billboard(h: &mut dyn ServerHost, e: Ent, modo: &str) -> bool {
    use mod_api::Billboard as B;
    let modo = match modo {
        "fixed" => B::Fixed,
        "vertical" => B::Vertical,
        "horizontal" => B::Horizontal,
        _ => B::Center,
    };
    e.and_then(|e| h.display(e)).is_some_and(|d| d.set_billboard(h, modo))
}

// ---- times (os mesmos do comando /team)

pub fn team(h: &mut dyn ServerHost, e: Ent) -> String {
    let t = e.and_then(|e| h.holder_team(ScoreHolder::Entity(e)));
    t.and_then(|t| t.name(&*h).map(str::to_string)).unwrap_or_default()
}

/// Entra no time; se ele não existe, é criado.
pub fn join_team(h: &mut dyn ServerHost, e: Ent, nome: &str) -> bool {
    let Some(e) = e else { return false };
    if nome.is_empty() {
        return false;
    }
    let time = match h.team(nome) {
        Some(t) => t,
        None => match h.add_team(nome) {
            Ok(t) => t,
            Err(_) => return false,
        },
    };
    time.join(h, ScoreHolder::Entity(e)).is_ok()
}

pub fn leave_team(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(e) = e else { return false };
    h.holder_team(ScoreHolder::Entity(e)).is_some_and(|t| t.leave(h, ScoreHolder::Entity(e)))
}

pub fn set_team_color(h: &mut dyn ServerHost, nome: &str, cor: &str) -> bool {
    let cor = mod_api::TeamColor::from_name(cor);
    h.team(nome).is_some_and(|t| t.set_color(h, cor))
}
