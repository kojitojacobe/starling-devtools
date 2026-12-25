//! Métodos do corpo, do sono, do jogador, da IA, de carrinhos, orbes, flechas e comerciantes.
//! Copiado para o mod como `src/sm_corpo.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::ops::ControlFlow;

use mod_api::{EntityRef, Host, ItemCost, LivingRef, MerchantOffer, MobRef, ServerHost};

use crate::sm_rt::{bloco, centro, effect_key, jogador, pt, rand01, Ent, Pt, V3};

fn vivo(h: &dyn Host, e: Ent) -> Option<LivingRef> {
    e.and_then(|e| h.living(e))
}

fn mob(h: &dyn Host, e: Ent) -> Option<MobRef> {
    e.and_then(|e| h.mob(e))
}

/// A posição 1, 2, 3... do script como índice do Rust.
fn indice_de(n: f64) -> Option<usize> {
    (n >= 1.0 && n <= 1.0e6).then(|| n as usize - 1)
}

fn efeitos(h: &dyn Host, e: Ent) -> Vec<String> {
    let mut lista = Vec::new();
    if let Some(l) = vivo(h, e) {
        let _ = l.visit_effects(h, &mut |x| {
            lista.push(x.id.id(h).unwrap_or("").to_string());
            ControlFlow::Continue(())
        });
    }
    lista
}

pub fn is_jumping(h: &dyn Host, e: Ent) -> bool {
    vivo(h, e).and_then(|l| l.is_jumping(h)).unwrap_or(false)
}

pub fn can_breathe_underwater(h: &dyn Host, e: Ent) -> bool {
    vivo(h, e).and_then(|l| l.can_breathe_underwater(h)).unwrap_or(false)
}

pub fn can_freeze(h: &dyn Host, e: Ent) -> bool {
    vivo(h, e).and_then(|l| l.can_freeze(h)).unwrap_or(false)
}

pub fn stinger_count(h: &mut dyn ServerHost, e: Ent) -> f64 {
    let Some(l) = vivo(&*h, e) else { return 0.0 };
    l.stinger_count(h).map_or(0.0, f64::from)
}

pub fn set_stinger_count(h: &mut dyn ServerHost, e: Ent, n: f64) -> bool {
    let Some(l) = vivo(&*h, e) else { return false };
    l.set_stinger_count(h, n.clamp(0.0, 100.0) as i32)
}

pub fn random_teleport(h: &mut dyn ServerHost, e: Ent, raio: f64) -> bool {
    let (Some(l), Some(p)) = (vivo(&*h, e), e.and_then(|e| e.position(&*h))) else { return false };
    let r = raio.clamp(1.0, 64.0);
    for _ in 0..16 {
        let at = [p[0] + (rand01() - 0.5) * 2.0 * r, p[1] + (rand01() - 0.5) * r, p[2] + (rand01() - 0.5) * 2.0 * r];
        if l.random_teleport(h, at, None) {
            return true;
        }
    }
    false
}

pub fn sleep_at(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let (Some(l), Some(p)) = (vivo(&*h, e), pt(&*h, ponto)) else { return false };
    l.start_sleeping(h, bloco(p))
}

pub fn sleeping_pos(h: &dyn Host, e: Ent) -> V3 {
    vivo(h, e).and_then(|l| l.sleeping_pos(h)).map_or([0.0; 3], centro)
}

pub fn is_immune_to_effect(h: &dyn Host, e: Ent, efeito: &str) -> bool {
    match (vivo(h, e), effect_key(efeito)) {
        (Some(l), Some(k)) => !l.potion_affected(h, k),
        _ => false,
    }
}

pub fn effect_count(h: &dyn Host, e: Ent) -> f64 {
    efeitos(h, e).len() as f64
}

pub fn effect_at(h: &dyn Host, e: Ent, indice: f64) -> String {
    indice_de(indice).and_then(|i| efeitos(h, e).get(i).cloned()).unwrap_or_default()
}

pub fn is_immune_to_damage(h: &dyn Host, e: Ent, dano: &str) -> bool {
    e.and_then(|e| e.invulnerable_to_damage(h, dano)).unwrap_or(false)
}

pub fn eye_fluid(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.eye_fluid(h)).flatten().unwrap_or("").to_string()
}

pub fn reset_fall_distance(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.is_some_and(|e| e.reset_fall_distance(h).is_ok())
}

pub fn has_collision(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.no_physics(h)).is_some_and(|sem| !sem)
}

pub fn set_collision(h: &mut dyn ServerHost, e: Ent, ligada: bool) -> bool {
    e.is_some_and(|e| e.set_no_physics(h, !ligada))
}

pub fn invulnerable_ticks(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.invulnerable_time(h)).map_or(0.0, f64::from)
}

pub fn set_invulnerable_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    e.is_some_and(|e| e.set_invulnerable_time(h, ticks.clamp(0.0, 72000.0) as i32))
}

pub fn up_dir(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.up_vector(h)).unwrap_or([0.0, 1.0, 0.0])
}

pub fn turned(h: &dyn Host, e: Ent) -> f64 {
    let (Some(a), Some(b)) = (e.and_then(|e| e.previous_rotation(h)), e.and_then(|e| e.rotation(h))) else { return 0.0 };
    (f64::from(b[0] - a[0]) + 540.0).rem_euclid(360.0) - 180.0
}

pub fn watchers(h: &dyn Host, e: Ent) -> Vec<EntityRef> {
    let mut lista = Vec::new();
    if let Some(e) = e {
        let _ = e.visit_trackers(h, &mut |p| {
            lista.push(p.entity());
            ControlFlow::Continue(())
        });
    }
    lista
}

pub fn all_passengers(h: &dyn Host, e: Ent) -> Vec<EntityRef> {
    let mut lista = Vec::new();
    if let Some(e) = e {
        let _ = e.visit_indirect_passengers(h, &mut |p| {
            lista.push(p);
            ControlFlow::Continue(())
        });
    }
    lista
}

pub fn emit_vibration(h: &mut dyn ServerHost, e: Ent, evento: &str) -> bool {
    e.is_some_and(|e| e.game_event(h, evento))
}

pub fn set_locator_color(h: &mut dyn ServerHost, e: Ent, cor: u32) -> bool {
    vivo(&*h, e).is_some_and(|l| l.set_waypoint_color(h, Some(cor & 0x00FF_FFFF)))
}

pub fn is_host(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).is_some_and(|p| p.is_singleplayer_owner(h))
}

pub fn may_build(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.may_build(h)).unwrap_or(false)
}

pub fn can_use_commands(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.can_use_game_master_blocks(h)).unwrap_or(false)
}

pub fn set_xp_total(h: &mut dyn ServerHost, e: Ent, pontos: f64) -> bool {
    jogador(&*h, e).is_some_and(|p| p.set_total_experience(h, pontos.clamp(0.0, 2.0e9) as i32))
}

pub fn sleep_ticks(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.sleep_timer(h)).map_or(0.0, f64::from)
}

pub fn set_sleep_ignored(h: &mut dyn ServerHost, e: Ent, ligado: bool) -> bool {
    jogador(&*h, e).is_some_and(|p| p.set_sleep_ignored(h, ligado))
}

pub fn is_sleep_ignored(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.sleep_ignored(h)).unwrap_or(false)
}

pub fn clear_last_death(h: &mut dyn ServerHost, e: Ent) -> bool {
    jogador(&*h, e).is_some_and(|p| p.set_last_death_location(h, None))
}

pub fn clear_spawnpoint(h: &mut dyn ServerHost, e: Ent) -> bool {
    jogador(&*h, e).is_some_and(|p| p.set_respawn_config(h, None))
}

pub fn previous_gamemode(h: &dyn Host, e: Ent) -> String {
    use mod_api::GameMode as G;
    match jogador(h, e).and_then(|p| p.previous_game_mode(h)).flatten() {
        Some(G::Survival) => "survival",
        Some(G::Creative) => "creative",
        Some(G::Adventure) => "adventure",
        Some(G::Spectator) => "spectator",
        _ => "",
    }
    .to_string()
}

pub fn nickname(h: &dyn Host, e: Ent) -> String {
    jogador(h, e).and_then(|p| p.nickname(h).ok().flatten().map(str::to_string)).unwrap_or_default()
}

pub fn recipe_count(h: &dyn Host, e: Ent) -> f64 {
    let mut n = 0u32;
    if let Some(p) = jogador(h, e) {
        let _ = p.visit_discovered_recipes(h, &mut |_| {
            n += 1;
            ControlFlow::Continue(())
        });
    }
    f64::from(n)
}

pub fn use_held(h: &mut dyn ServerHost, e: Ent, mao: &str) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.perform_action(h, mod_api::PlayerAction::UseItem { hand: crate::sm_rt::mao(mao) }).is_ok()
}

pub fn respawn(h: &mut dyn ServerHost, e: Ent) -> bool {
    jogador(&*h, e).is_some_and(|p| p.respawn(h).is_ok())
}

pub fn can_float(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.can_float(h)).unwrap_or(false)
}

pub fn can_open_doors(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.can_open_doors(h)).unwrap_or(false)
}

pub fn navigation_speed(h: &dyn Host, e: Ent) -> f64 {
    mob(h, e).and_then(|m| m.navigation_speed(h)).unwrap_or(0.0)
}

pub fn home_radius(h: &dyn Host, e: Ent) -> f64 {
    mob(h, e).and_then(|m| m.restrict_radius(h)).map_or(0.0, |r| f64::from(r.max(0)))
}

pub fn is_ai_paused(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.ai_paused(h)).unwrap_or(false)
}

pub fn idle_ticks(h: &dyn Host, e: Ent) -> f64 {
    mob(h, e).and_then(|m| m.no_action_time(h)).map_or(0.0, f64::from)
}

pub fn goal_count(h: &dyn Host, e: Ent) -> f64 {
    mob(h, e).and_then(|m| m.goals(h)).map_or(0.0, |g| g.len() as f64)
}

pub fn is_goal_running(h: &dyn Host, e: Ent, nome: &str) -> bool {
    mob(h, e).and_then(|m| m.goals(h)).is_some_and(|g| g.iter().any(|x| x.running && x.id == nome.trim_start_matches("minecraft:")))
}

pub fn bite(h: &mut dyn ServerHost, e: Ent, alvo: Ent) -> bool {
    let (Some(m), Some(a)) = (mob(&*h, e), alvo) else { return false };
    m.do_hurt_target(h, a).unwrap_or(false)
}

pub fn fly_to(h: &mut dyn ServerHost, e: Ent, ponto: Pt, velocidade: f64) -> bool {
    let (Some(m), Some(p)) = (mob(&*h, e), pt(&*h, ponto)) else { return false };
    m.set_wanted_position(h, p, velocidade.clamp(0.0, 10.0)).unwrap_or(false)
}

pub fn in_raid(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.raid(h)).is_some()
}

pub fn is_on_rails(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.minecart(e)).and_then(|m| m.is_on_rails(&*h)).unwrap_or(false)
}

pub fn minecart_fuel(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.minecart(e)).and_then(|m| m.fuel(&*h)).map_or(0.0, f64::from)
}

pub fn set_minecart_fuel(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|m| m.set_fuel(h, ticks.clamp(0.0, 32000.0) as i32))
}

pub fn prime_minecart(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|m| m.prime_fuse(h))
}

pub fn set_minecart_block(h: &mut dyn ServerHost, e: Ent, bloco_id: &str) -> bool {
    let Some(estado) = h.block_state_id(bloco_id) else { return false };
    e.and_then(|e| h.minecart(e)).is_some_and(|m| m.set_custom_display_block(h, Some(estado)))
}

pub fn orb_value(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.experience_orb(e).ok().flatten()).and_then(|o| o.value(&*h).ok()).map_or(0.0, f64::from)
}

pub fn hooked_entity(h: &mut dyn ServerHost, e: Ent) -> Ent {
    e.and_then(|e| h.fishing_hook(e)).and_then(|f| f.hooked_in(&*h))
}

pub fn is_critical_arrow(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.projectile(e)).and_then(|p| p.critical(&*h)).unwrap_or(false)
}

pub fn pierce_level(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.projectile(e)).and_then(|p| p.pierce_level(&*h).ok()).map_or(0.0, f64::from)
}

pub fn trading_with(h: &mut dyn ServerHost, e: Ent) -> Ent {
    e.and_then(|e| h.merchant(e)).and_then(|m| m.trading_player(&*h)).map(|p| p.entity())
}

pub fn trade_count(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.merchant(e)).and_then(|m| m.offers(&*h)).map_or(0.0, |o| o.len() as f64)
}

pub fn remove_trade(h: &mut dyn ServerHost, e: Ent, indice: f64) -> bool {
    let (Some(m), Some(i)) = (e.and_then(|e| h.merchant(e)), indice_de(indice)) else { return false };
    m.remove_offer(h, i as u32)
}

pub fn dragon_phase(h: &mut dyn ServerHost, e: Ent) -> String {
    use mod_api::DragonPhase as D;
    match e.and_then(|e| h.dragon(e)).and_then(|d| d.phase(&*h)) {
        Some(D::HoldingPattern) => "circling",
        Some(D::StrafePlayer) => "strafing",
        Some(D::LandingApproach) => "approaching",
        Some(D::Landing) => "landing",
        Some(D::Takeoff) => "takeoff",
        Some(D::SittingFlaming) => "breathing",
        Some(D::SittingScanning) => "scanning",
        Some(D::SittingAttacking) => "roaring",
        Some(D::ChargingPlayer) => "charging",
        Some(D::Dying) => "dying",
        Some(D::Hover) => "hovering",
        _ => "",
    }
    .to_string()
}

pub fn set_dragon_phase(h: &mut dyn ServerHost, e: Ent, fase: &str) -> bool {
    use mod_api::DragonPhase as D;
    let fase = match fase {
        "strafing" => D::StrafePlayer,
        "landing" => D::LandingApproach,
        "takeoff" => D::Takeoff,
        "charging" => D::ChargingPlayer,
        "hovering" => D::Hover,
        _ => D::HoldingPattern,
    };
    e.and_then(|e| h.dragon(e)).is_some_and(|d| d.set_phase(h, fase))
}

pub fn dragon_crystals(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.dragon(e)).and_then(|d| d.alive_crystals(&*h)).map_or(0.0, f64::from)
}

pub fn minecart_max_speed(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.minecart(e)).and_then(|c| c.max_speed(&*h)).unwrap_or(0.0)
}

pub fn minecart_fuse(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.minecart(e)).and_then(|c| c.fuse(&*h)).map_or(-1.0, f64::from)
}

pub fn set_minecart_push(h: &mut dyn ServerHost, e: Ent, direcao: V3) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|c| c.set_push(h, direcao.map(|x| x.clamp(-10.0, 10.0))))
}

pub fn set_minecart_command(h: &mut dyn ServerHost, e: Ent, comando: &str) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|c| c.set_command(h, comando))
}

pub fn is_hopper_enabled(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.minecart(e)).and_then(|c| c.hopper_enabled(&*h)).unwrap_or(false)
}

pub fn set_hopper_enabled(h: &mut dyn ServerHost, e: Ent, ligado: bool) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|c| c.set_hopper_enabled(h, ligado))
}

pub fn can_pass_doors(h: &dyn Host, e: Ent) -> bool {
    mob(h, e).and_then(|m| m.can_pass_doors(h)).unwrap_or(false)
}

pub fn set_can_pass_doors(h: &mut dyn ServerHost, e: Ent, pode: bool) -> bool {
    let Some(m) = mob(&*h, e) else { return false };
    m.set_can_pass_doors(h, pode)
}

pub fn walking_to(h: &dyn Host, e: Ent) -> V3 {
    let aqui = e.and_then(|e| e.position(h)).unwrap_or([0.0; 3]);
    mob(h, e).and_then(|m| m.wanted_position(h)).unwrap_or(aqui)
}

pub fn set_idle_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(m) = mob(&*h, e) else { return false };
    m.set_no_action_time(h, ticks.clamp(0.0, 1.0e6) as i32)
}

pub fn set_brain_target(h: &mut dyn ServerHost, e: Ent, alvo: Ent) -> bool {
    let alvo = alvo.and_then(|x| h.living(x));
    let Some(m) = mob(&*h, e) else { return false };
    m.set_brain_target(h, alvo)
}

pub fn set_jumping(h: &mut dyn ServerHost, e: Ent, ligado: bool) -> bool {
    vivo(&*h, e).is_some_and(|l| l.set_is_jumping(h, ligado))
}

pub fn slime_hop(h: &mut dyn ServerHost, e: Ent, graus: f64, velocidade: f64) -> bool {
    let Some(m) = mob(&*h, e) else { return false };
    m.set_slime_direction(h, graus as f32, false, velocidade.clamp(0.0, 10.0))
}

pub fn can_use_portal(h: &dyn Host, e: Ent) -> bool {
    vivo(h, e).and_then(|l| l.can_use_portal(h)).unwrap_or(false)
}

pub fn bed_direction(h: &dyn Host, e: Ent) -> String {
    vivo(h, e).and_then(|l| l.bed_orientation(h)).map_or(String::new(), |d| format!("{d:?}").to_lowercase())
}

pub fn set_use_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    vivo(&*h, e).is_some_and(|l| l.set_item_use_remaining(h, ticks.clamp(0.0, 1.0e6) as i32))
}

pub fn spin_attack(h: &mut dyn ServerHost, e: Ent, ticks: f64, dano: f64) -> bool {
    vivo(&*h, e).is_some_and(|l| l.set_riptiding(h, ticks.clamp(0.0, 1200.0) as i32, dano.clamp(0.0, 1000.0) as f32, None))
}

pub fn entity_event(h: &mut dyn ServerHost, e: Ent, numero: f64) -> bool {
    (0.0..=255.0).contains(&numero) && e.is_some_and(|e| e.broadcast_event(h, numero as u8))
}

pub fn pickup_delay(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| h.item_entity(e)).and_then(|i| i.pickup_delay(h)).map_or(0.0, f64::from)
}

pub fn ride_player(h: &mut dyn ServerHost, e: Ent, alvo: Ent) -> bool {
    let (Some(e), Some(alvo)) = (e, alvo) else { return false };
    e.ride_player(h, alvo, true).is_ok()
}

pub fn set_frame_rotation(h: &mut dyn ServerHost, e: Ent, posicao: f64) -> bool {
    e.is_some_and(|e| e.set_item_frame_rotation(h, posicao.clamp(0.0, 7.0) as u8))
}

pub fn in_open_water(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.fishing_hook(e)).and_then(|f| f.open_water(&*h)).unwrap_or(false)
}

pub fn deflect(h: &mut dyn ServerHost, e: Ent) -> bool {
    e.and_then(|e| h.projectile(e)).is_some_and(|p| p.deflect(h, mod_api::Deflection::Reverse, None, None, false, [0.0; 3]))
}

pub fn set_merchant_xp(h: &mut dyn ServerHost, e: Ent, pontos: f64) -> bool {
    e.and_then(|e| h.merchant(e)).is_some_and(|x| x.set_xp(h, pontos.clamp(0.0, 1.0e6) as i32))
}

pub fn collect(h: &mut dyn ServerHost, e: Ent, item_caido: Ent) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    let Some(x) = item_caido else { return false };
    if let Some(i) = h.item_entity(x) {
        return p.touch_item(h, i).is_ok_and(|n| n > 0);
    }
    h.experience_orb(x).ok().flatten().is_some_and(|o| p.touch_orb(h, o).unwrap_or(false))
}

pub fn xp_cooldown(h: &dyn Host, e: Ent) -> f64 {
    let Some(p) = jogador(h, e) else { return 0.0 };
    p.exp_cooldown(h).map_or(0.0, f64::from)
}

pub fn set_xp_cooldown(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.set_exp_cooldown(h, ticks.clamp(0.0, 1.0e6) as u32)
}

pub fn set_warden_cooldown(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.set_warden_warning_cooldown(h, ticks.clamp(0.0, 1.0e6) as u32)
}

pub fn mend_with_xp(h: &mut dyn ServerHost, e: Ent, pontos: f64) -> f64 {
    let Some(p) = jogador(&*h, e) else { return pontos };
    p.repair_items_with_xp(h, pontos.clamp(0.0, 1.0e6) as i32).map_or(pontos, f64::from)
}

pub fn counts_for_sleep(h: &dyn Host, e: Ent) -> bool {
    let Some(p) = jogador(h, e) else { return false };
    p.counts_for_sleep(h).unwrap_or(false)
}

pub fn set_sleep_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.set_sleep_timer(h, ticks.clamp(0.0, 1.0e6) as i32)
}

pub fn set_attack_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.set_attack_strength_ticker(h, ticks.clamp(0.0, 1.0e6) as i32)
}

pub fn attack_delay(h: &dyn Host, e: Ent) -> f64 {
    let Some(p) = jogador(h, e) else { return 0.0 };
    p.current_item_attack_strength_delay(h).map_or(0.0, f64::from)
}

pub fn is_fake_player(h: &dyn Host, e: Ent) -> bool {
    let Some(p) = jogador(h, e) else { return false };
    p.is_fake(h).unwrap_or(false)
}

pub fn has_infinite_items(h: &dyn Host, e: Ent) -> bool {
    let Some(p) = jogador(h, e) else { return false };
    p.has_infinite_materials(h).unwrap_or(false)
}

pub fn has_menu_open(h: &dyn Host, e: Ent) -> bool {
    let Some(p) = jogador(h, e) else { return false };
    p.container_menu(h).is_some()
}

pub fn close_menu(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    p.container_menu(&*h).is_some_and(|m| m.close_container(h))
}

pub fn cursor_item(h: &dyn Host, e: Ent) -> String {
    let Some(p) = jogador(h, e) else { return String::new() };
    let pilha = p.container_menu(h).and_then(|m| m.carried(h)).flatten();
    pilha.map_or("minecraft:air".to_string(), |s| crate::sm_rt::stack_id(h, &s))
}

pub fn standing_on(h: &dyn Host, e: Ent) -> V3 {
    let aqui = e.and_then(|e| e.position(h)).unwrap_or([0.0; 3]);
    jogador(h, e).and_then(|p| p.supporting_block(h).ok().flatten()).map_or(aqui, |b| centro([b.x, b.y, b.z]))
}

pub fn client_name(h: &dyn Host, e: Ent) -> String {
    let Some(p) = jogador(h, e) else { return String::new() };
    p.client_brand(h).unwrap_or("").to_string()
}

pub fn open_container(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    let bloco_aberto = e.and_then(|e| e.level(&*h)).zip(pt(&*h, ponto)).and_then(|(l, q)| h.block_entity(l, bloco(q)));
    bloco_aberto.is_some_and(|b| p.open_menu(h, b).unwrap_or(false))
}

pub fn walking_speed(h: &dyn Host, e: Ent) -> f64 {
    mob(h, e).and_then(|m| m.speed_modifier(h)).unwrap_or(0.0)
}

pub fn hook_owner(h: &mut dyn ServerHost, e: Ent) -> Ent {
    e.and_then(|e| h.fishing_hook(e)).and_then(|f| f.player_owner(&*h))
}

pub fn arrow_pickup(h: &mut dyn ServerHost, e: Ent) -> String {
    use mod_api::ArrowPickup as P;
    match e.and_then(|e| h.projectile(e)).and_then(|p| p.pickup(&*h)) {
        Some(P::Allowed) => "everyone",
        Some(P::CreativeOnly) => "creative",
        Some(P::Disallowed) => "nobody",
        _ => "",
    }
    .to_string()
}

pub fn shake_minecart(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    e.and_then(|e| h.minecart(e)).is_some_and(|c| c.set_hurt_time(h, ticks.clamp(0.0, 200.0) as i32))
}

pub fn play_sound_on(h: &mut dyn ServerHost, e: Ent, som: &str, volume: f64, tom: f64) -> bool {
    e.is_some_and(|e| e.play_bound_sound(h, som, mod_api::SoundSource::Neutral, volume.clamp(0.0, 16.0) as f32, tom.clamp(0.5, 2.0) as f32))
}

pub fn set_locator_icon(h: &mut dyn ServerHost, e: Ent, estilo: &str) -> bool {
    let Ok(id) = mod_api::Identifier::parse(estilo) else { return false };
    vivo(&*h, e).is_some_and(|l| l.set_waypoint_style(h, &id))
}

pub fn attack_ticks(h: &dyn Host, e: Ent) -> f64 {
    let Some(p) = jogador(h, e) else { return 0.0 };
    p.attack_strength_ticker(h).map_or(0.0, f64::from)
}

pub fn reset_stat(h: &mut dyn ServerHost, e: Ent, tipo: &str, id: &str) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    use mod_api::StatType as S;
    let tipo = match tipo {
        "mined" => S::Mined,
        "crafted" => S::Crafted,
        "used" => S::Used,
        "broken" => S::Broken,
        "picked_up" => S::PickedUp,
        "dropped" => S::Dropped,
        "killed" => S::Killed,
        "killed_by" => S::KilledBy,
        _ => S::Custom,
    };
    p.reset_stat(h, tipo, id)
}

pub fn add_trade(h: &mut dyn ServerHost, e: Ent, pede: &str, quantos: f64, vende: &str, quantos_vende: f64) -> bool {
    let (Some(a), Some(b)) = (crate::sm_rt::pilha(&*h, pede, quantos), crate::sm_rt::pilha(&*h, vende, quantos_vende)) else { return false };
    let Some(x) = e.and_then(|e| h.merchant(e)) else { return false };
    let troca = MerchantOffer::new(ItemCost::new(a), None, b, 12, 1, 0.05);
    x.add_offer(h, troca).unwrap_or(false)
}
