//! Métodos que montam formas de blocos e leem o mundo, a lua, invasões e o End.
//! Copiado para o mod como `src/sm_terreno.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::ops::ControlFlow;

use mod_api::{BlockUpdateFlags, Compound, EntityRef, Host, HostBlockStates, JavaString, LevelRef, RaidRef, ServerHost, Tag};

use crate::sm_rt::*;

fn lugar(h: &dyn Host, e: Ent, p: Pt) -> Option<(LevelRef, [i32; 3])> {
    Some((e?.level(h)?, bloco(pt(h, p)?)))
}

fn invasao(h: &dyn Host, e: Ent) -> Option<RaidRef> {
    let e = e?;
    e.level(h)?.raid_at(h, bloco(e.position(h)?))
}

/// Põe o bloco em cada lugar; devolve quantos mudaram.
fn por(h: &mut dyn ServerHost, e: Ent, lugares: Vec<[i32; 3]>, id: &str) -> f64 {
    let (Some(l), Some(estado)) = (e.and_then(|e| e.level(&*h)), h.block_state_id(id)) else { return 0.0 };
    let avisar = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS;
    lugares.into_iter().filter(|b| l.set_block(h, *b, estado, avisar).unwrap_or(false)).count() as f64
}

/// Os blocos em volta do ponto que `dentro` aceita (distância ao centro, raio).
fn forma(h: &mut dyn ServerHost, e: Ent, p: Pt, raio: f64, id: &str, dentro: impl Fn(V3, f64) -> bool) -> f64 {
    let Some(c) = pt(&*h, p).map(bloco) else { return 0.0 };
    let raio = raio.clamp(0.0, 16.0);
    let r = raio.ceil() as i32;
    let mut lugares = Vec::new();
    for y in -r..=r {
        for z in -r..=r {
            for x in -r..=r {
                if dentro([f64::from(x), f64::from(y), f64::from(z)], raio + 0.5) {
                    lugares.push([c[0] + x, c[1] + y, c[2] + z]);
                }
            }
        }
    }
    por(h, e, lugares, id)
}

fn sorteado(c: V3, raio: f64) -> V3 {
    let (r, g) = (rand01().sqrt() * raio.clamp(0.0, 64.0), rand01() * core::f64::consts::TAU);
    [c[0] + g.cos() * r, c[1], c[2] + g.sin() * r]
}

fn solido(h: &dyn Host, e: Ent, b: [i32; 3]) -> bool {
    e.and_then(|e| e.level(h)).is_some_and(|l| {
        let mut tem = false;
        let _ = l.visit_block_collision(h, b, &mut |_| {
            tem = true;
            ControlFlow::Break(())
        });
        tem
    })
}

/// O chão com dois blocos livres em cima mais perto da altura do ponto.
fn chao(h: &dyn Host, e: Ent, p: V3, alcance: i32) -> Option<V3> {
    let b = bloco(p);
    (0..=alcance * 2).map(|n| if n % 2 == 0 { -(n / 2) } else { n / 2 + 1 }).find_map(|dy| {
        let y = b[1] + dy;
        let livre = solido(h, e, [b[0], y - 1, b[2]]) && !solido(h, e, [b[0], y, b[2]]) && !solido(h, e, [b[0], y + 1, b[2]]);
        livre.then(|| [p[0].floor() + 0.5, f64::from(y), p[2].floor() + 0.5])
    })
}

pub fn fill_sphere(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64, bloco_id: &str) -> f64 {
    forma(h, e, ponto, raio, bloco_id, |d, r| d[0] * d[0] + d[1] * d[1] + d[2] * d[2] <= r * r)
}

pub fn hollow_sphere(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64, bloco_id: &str) -> f64 {
    forma(h, e, ponto, raio, bloco_id, |d, r| {
        let q = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
        q <= r * r && q > (r - 1.0) * (r - 1.0)
    })
}

pub fn fill_disk(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64, bloco_id: &str) -> f64 {
    forma(h, e, ponto, raio, bloco_id, |d, r| d[1] == 0.0 && d[0] * d[0] + d[2] * d[2] <= r * r)
}

pub fn block_ring(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64, bloco_id: &str) -> f64 {
    forma(h, e, ponto, raio, bloco_id, |d, r| {
        let q = d[0] * d[0] + d[2] * d[2];
        d[1] == 0.0 && q <= r * r && q > (r - 1.0) * (r - 1.0)
    })
}

pub fn block_line(h: &mut dyn ServerHost, e: Ent, de: Pt, ate: Pt, bloco_id: &str) -> f64 {
    let (Some(a), Some(b)) = (pt(&*h, de), pt(&*h, ate)) else { return 0.0 };
    let d = v_sub(b, a);
    let n = d.iter().fold(0.0_f64, |m, x| m.max(x.abs())).ceil().clamp(1.0, 128.0) as i32;
    let pontos: Vec<_> = (0..=n).map(|i| bloco(v_add(a, v_mul(d, f64::from(i) / f64::from(n))))).collect();
    por(h, e, pontos, bloco_id)
}

pub fn block_column(h: &mut dyn ServerHost, e: Ent, ponto: Pt, altura: f64, bloco_id: &str) -> f64 {
    let Some(p) = pt(&*h, ponto) else { return 0.0 };
    let b = bloco(p);
    let pontos: Vec<_> = (0..altura.clamp(0.0, 128.0) as i32).map(|y| [b[0], b[1] + y, b[2]]).collect();
    por(h, e, pontos, bloco_id)
}

pub fn hollow_box(h: &mut dyn ServerHost, e: Ent, de: Pt, ate: Pt, bloco_id: &str) -> f64 {
    let (Some(a), Some(b)) = (pt(&*h, de), pt(&*h, ate)) else { return 0.0 };
    let (a, b) = (bloco(a), bloco(b));
    let min = [0, 1, 2].map(|i| a[i].min(b[i]));
    let max = [0, 1, 2].map(|i: usize| a[i].max(b[i]).min(min[i] + 31));
    let mut pontos = Vec::new();
    for y in min[1]..=max[1] {
        for z in min[2]..=max[2] {
            for x in min[0]..=max[0] {
                let q = [x, y, z];
                if (0..3).any(|i| q[i] == min[i] || q[i] == max[i]) {
                    pontos.push(q);
                }
            }
        }
    }
    por(h, e, pontos, bloco_id)
}

pub fn replace_near(h: &mut dyn ServerHost, e: Ent, raio: f64, velho: &str, novo: &str) -> f64 {
    let c = bloco(pos(&*h, e));
    let r = raio.clamp(0.0, 16.0) as i32;
    let mut pontos = Vec::new();
    for y in -r..=r {
        for z in -r..=r {
            for x in -r..=r {
                let q = [c[0] + x, c[1] + y, c[2] + z];
                if x * x + y * y + z * z <= r * r && block_at(&*h, e, Pt::V(centro(q))) == velho {
                    pontos.push(q);
                }
            }
        }
    }
    por(h, e, pontos, novo)
}

pub fn block_friction(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.block_state(h, b).and_then(|s| l.friction(h, b, s, None).ok().flatten()).map_or(0.0, f64::from)
}

pub fn block_hardness(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return -1.0 };
    l.block_state(h, b).and_then(|s| h.block_states().destroy_speed(s)).map_or(-1.0, f64::from)
}

pub fn block_light_emission(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.block_state(h, b).and_then(|s| l.get_light_emission(h, b, s).ok()).map_or(0.0, f64::from)
}

pub fn break_speed(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.block_break_speed(h, b, None).map_or(0.0, f64::from)
}

pub fn is_suffocating(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.block_state(h, b).and_then(|s| l.state_is_suffocating(h, s, b)).unwrap_or(false)
}

pub fn floor_height(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.block_floor_height(h, b).filter(|v| v.is_finite()).unwrap_or(0.0).max(0.0)
}

pub fn in_world(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.in_world_bounds(h, b).unwrap_or(false)
}

pub fn is_ticking(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.entity_ticking(h, b).unwrap_or(false)
}

pub fn can_place(h: &dyn Host, e: Ent, ponto: Pt, bloco_id: &str) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    h.block_state_id(bloco_id).is_some_and(|s| l.can_survive(h, b, s).unwrap_or(false))
}

pub fn fluid_height(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.fluid_height(h, b).map_or(0.0, f64::from)
}

pub fn conducts_redstone(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.is_redstone_conductor(h, b).unwrap_or(false)
}

pub fn direct_power(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.direct_signal_to(h, b).map_or(0.0, f64::from)
}

pub fn lightning_target(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> V3 {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return [0.0; 3] };
    l.lightning_target(h, b).map_or([0.0; 3], centro)
}

pub fn can_spawn(h: &dyn Host, e: Ent, tipo: &str, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.check_spawn_rules(h, tipo, b, mod_api::SpawnReason::Natural, mod_api::LightOverride::Real).unwrap_or(false)
}

pub fn spawn_group(h: &mut dyn ServerHost, e: Ent, tipo: &str, ponto: Pt, quantidade: f64, raio: f64) -> f64 {
    let Some(c) = pt(&*h, ponto) else { return 0.0 };
    let mut n = 0;
    for _ in 0..quantidade.clamp(0.0, 64.0) as i32 {
        let lugar = (0..12).find_map(|_| chao(&*h, e, sorteado(c, raio), 8)).unwrap_or(c);
        n += i32::from(spawn(h, e, tipo, Pt::V(lugar)).is_some());
    }
    f64::from(n)
}

pub fn spawn_natural(h: &mut dyn ServerHost, e: Ent, tipo: &str, ponto: Pt) -> Ent {
    let (Some(l), Some(p)) = (e.and_then(|e| e.level(&*h)), pt(&*h, ponto)) else { return None };
    l.spawn_mob(h, tipo, p, mod_api::SpawnReason::Natural)
}

pub fn entity_count(h: &dyn Host, e: Ent, tipo: &str) -> f64 {
    let mut n = 0u32;
    if let Some(l) = e.and_then(|e| e.level(h)) {
        let _ = l.visit_all_entities(h, &mut |x| {
            n += u32::from(matches_kind(h, x, tipo));
            ControlFlow::Continue(())
        });
    }
    f64::from(n)
}

pub fn loaded_chunks(h: &dyn Host, e: Ent) -> f64 {
    let mut n = 0u32;
    if let Some(l) = e.and_then(|e| e.level(h)) {
        let _ = l.visit_loaded_chunks(h, &mut |_| {
            n += 1;
            ControlFlow::Continue(())
        });
    }
    f64::from(n)
}

pub fn vibration_at(h: &mut dyn ServerHost, e: Ent, ponto: Pt, evento: &str) -> bool {
    let (Some(l), Some(p)) = (e.and_then(|e| e.level(&*h)), pt(&*h, ponto)) else { return false };
    l.game_event(h, evento, p, mod_api::GameEventContext { source_entity: e, affected_state: None })
}

pub fn world_event(h: &mut dyn ServerHost, e: Ent, ponto: Pt, numero: f64, dado: f64) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.level_event(h, numero as i32, b, dado as i32)
}

pub fn moon_phase(h: &dyn Host, e: Ent) -> f64 {
    (day(h, e) as i64).rem_euclid(8) as f64
}

pub fn sky_darkness(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.level(h)).and_then(|l| l.get_sky_darken(h)).map_or(0.0, f64::from)
}

pub fn ticks_until(h: &dyn Host, e: Ent, hora: f64) -> f64 {
    (hora - time_of_day(h, e)).rem_euclid(24000.0)
}

pub fn set_rain_level(h: &mut dyn ServerHost, e: Ent, chuva: f64, trovao: f64) -> bool {
    e.and_then(|e| e.level(&*h)).is_some_and(|l| l.set_weather_levels(h, chuva.clamp(0.0, 1.0) as f32, trovao.clamp(0.0, 1.0) as f32))
}

pub fn set_spawning(h: &mut dyn ServerHost, e: Ent, monstros: bool, animais: bool) -> bool {
    e.and_then(|e| e.level(&*h)).is_some_and(|l| l.set_spawn_flags(h, mod_api::SpawnFlags { monsters: monstros, friendlies: animais }))
}

pub fn set_border_warning(h: &mut dyn ServerHost, e: Ent, blocos: f64, segundos: f64) -> bool {
    e.and_then(|e| e.level(&*h)).is_some_and(|l| l.set_world_border_warning(h, blocos.clamp(0.0, 1.0e6) as i32, (segundos.clamp(0.0, 1.0e6) * 20.0) as i32))
}

pub fn raid_wave(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.groups_spawned(h)).map_or(0.0, f64::from)
}

pub fn raid_waves(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.num_groups(h)).map_or(0.0, f64::from)
}

pub fn raid_health(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.living_health(h)).map_or(0.0, f64::from)
}

pub fn is_dragon_dead(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.level(h)).and_then(|l| l.dragon_fight(h)).is_some_and(|d| d.won)
}

pub fn is_slime_chunk(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.chunk_ref(h, [b[0].div_euclid(16), b[2].div_euclid(16)]).and_then(|c| c.is_slime_chunk(h)).unwrap_or(false)
}

pub fn is_chunk_forced(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.chunk_ref(h, [b[0].div_euclid(16), b[2].div_euclid(16)]).and_then(|c| c.forced(h)).unwrap_or(false)
}

pub fn force_chunk(h: &mut dyn ServerHost, e: Ent, ponto: Pt, ligado: bool) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.chunk_ref(&*h, [b[0].div_euclid(16), b[2].div_euclid(16)]).is_some_and(|c| c.set_forced(h, ligado))
}

pub fn forced_chunks(h: &dyn Host, e: Ent) -> f64 {
    let Some(l) = e.and_then(|e| e.level(h)) else { return 0.0 };
    let mut n = 0u32;
    let _ = l.visit_forced_chunks(h, &mut |_| {
        n += 1;
        ControlFlow::Continue(())
    });
    f64::from(n)
}

pub fn enchant_power(h: &dyn Host, e: Ent, ponto: Pt, mesa: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    let Some(mesa) = pt(h, mesa).map(bloco) else { return 0.0 };
    l.block_state(h, b).and_then(|s| l.get_enchant_power_bonus(h, b, s, mesa).ok()).map_or(0.0, f64::from)
}

pub fn redstone_from(h: &dyn Host, e: Ent, ponto: Pt, lado: &str) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    use mod_api::Direction as D;
    let lado = match lado {
        "down" => D::Down,
        "up" => D::Up,
        "north" => D::North,
        "south" => D::South,
        "west" => D::West,
        _ => D::East,
    };
    l.signal(h, b, lado).map_or(0.0, f64::from)
}

pub fn pop_item(h: &mut dyn ServerHost, e: Ent, ponto: Pt, item: &str, quantidade: f64) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let Some(s) = pilha(&*h, item, quantidade) else { return false };
    matches!(l.pop_resource(h, b, s), Ok(Some(_)))
}

pub fn container_viewers(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    h.block_entity(l, b).and_then(|x| x.viewers(h)).map_or(0.0, |v| v.len() as f64)
}

pub fn set_container_loot(h: &mut dyn ServerHost, e: Ent, ponto: Pt, tabela: &str) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let sorte = (rand01() * 1.0e15) as i64 + 1;
    let Some(bau) = h.block_entity(l, b) else { return false };
    // `set_loot_table` só aceita bloco de mod: num baú do jogo ele devolve false e o baú fica vazio.
    // Aí a tabela entra nos dados do bloco, como faz `/data merge block`.
    if bau.set_loot_table(h, tabela, sorte).unwrap_or(false) {
        return true;
    }
    let tabela = if tabela.contains(':') { tabela.to_string() } else { format!("minecraft:{tabela}") };
    let dados: Compound = [
        (JavaString::from("LootTable"), Tag::String(JavaString::from(tabela.as_str()))),
        (JavaString::from("LootTableSeed"), Tag::Long(sorte)),
    ]
    .into_iter()
    .collect();
    bau.merge_data(h, dados).unwrap_or(false)
}

pub fn remove_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.remove_block(h, b, false)
}

pub fn set_day_speed(h: &mut dyn ServerHost, e: Ent, vezes: f64) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.clock(&*h).is_some_and(|c| c.set_rate(h, vezes.clamp(0.01, 1000.0) as f32))
}

pub fn pause_time(h: &mut dyn ServerHost, e: Ent, parado: bool) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.clock(&*h).is_some_and(|c| c.set_paused(h, parado))
}

pub fn tick_rate(h: &dyn Host, e: Ent) -> f64 {
    let Some(l) = e.and_then(|e| e.level(h)) else { return 0.0 };
    l.tick_rate(h).ok().flatten().map_or(0.0, f64::from)
}

pub fn world_type(h: &dyn Host, e: Ent) -> String {
    let Some(l) = e.and_then(|e| e.level(h)) else { return String::new() };
    l.generator_type(h).map_or(String::new(), |x| x.to_string())
}

pub fn world_height(h: &dyn Host, e: Ent) -> f64 {
    let Some(l) = e.and_then(|e| e.level(h)) else { return 0.0 };
    l.logical_height(h).map_or(0.0, f64::from)
}

pub fn save_world(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.request_save(h)
}

pub fn entity_on_line(h: &dyn Host, e: Ent, de: Pt, ate: Pt, folga: f64) -> Ent {
    let (Some(l), Some(a), Some(b)) = (e.and_then(|e| e.level(h)), pt(h, de), pt(h, ate)) else { return None };
    let v = l.ray_trace_entities(h, a, b, folga.clamp(0.0, 5.0), e)?;
    v.into_iter().min_by(|x, y| x.distance.total_cmp(&y.distance)).map(|x| x.entity)
}

pub fn xp_near(h: &mut dyn ServerHost, e: Ent, raio: f64) -> f64 {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return 0.0 };
    let (c, r) = (pos(&*h, e), raio.clamp(0.0, 64.0));
    let mut orbes = Vec::new();
    let _ = l.visit_experience_orbs(&*h, c.map(|x| x - r), c.map(|x| x + r), &mut |o| {
        orbes.push(o);
        ControlFlow::Continue(())
    });
    orbes.into_iter().filter_map(|o| o.value(&*h).ok()).map(f64::from).sum()
}

pub fn mob_limit(h: &dyn Host, e: Ent, categoria: &str) -> f64 {
    let Some(l) = e.and_then(|e| e.level(h)) else { return 0.0 };
    let Some(mut limites) = l.spawn_limits(h) else { return 0.0 };
    f64::from(*match categoria {
        "animals" => &mut limites.creature,
        "water" => &mut limites.water_creature,
        "bats" => &mut limites.ambient,
        _ => &mut limites.monster,
    })
}

pub fn set_mob_limit(h: &mut dyn ServerHost, e: Ent, categoria: &str, quantidade: f64) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    let Some(mut limites) = l.spawn_limits(&*h) else { return false };
    *match categoria {
        "animals" => &mut limites.creature,
        "water" => &mut limites.water_creature,
        "bats" => &mut limites.ambient,
        _ => &mut limites.monster,
    } = quantidade.clamp(0.0, 1000.0) as u32;
    l.set_spawn_limits(h, limites)
}

pub fn monsters_can_spawn(h: &dyn Host, e: Ent) -> bool {
    let Some(l) = e.and_then(|e| e.level(h)) else { return false };
    l.spawn_flags(h).is_some_and(|f| f.monsters)
}

pub fn raid_omen(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.omen_level(h)).map_or(0.0, f64::from)
}

pub fn set_raid_omen(h: &mut dyn ServerHost, e: Ent, nivel: f64) -> bool {
    invasao(&*h, e).is_some_and(|r| r.set_omen_level(h, nivel.clamp(0.0, 5.0) as i32))
}

pub fn raid_progress(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.bar_progress(h)).map_or(0.0, f64::from)
}

pub fn raid_total_health(h: &dyn Host, e: Ent) -> f64 {
    invasao(h, e).and_then(|r| r.total_health(h)).map_or(0.0, f64::from)
}

pub fn raid_status(h: &dyn Host, e: Ent) -> String {
    invasao(h, e).and_then(|r| r.status(h)).map_or(String::new(), |x| format!("{x:?}").to_lowercase())
}

pub fn raiders(h: &dyn Host, e: Ent) -> Vec<EntityRef> {
    let mut lista = Vec::new();
    if let Some(r) = invasao(h, e) {
        let _ = r.visit_raiders(h, &mut |x| {
            lista.push(x);
            ControlFlow::Continue(())
        });
    }
    lista
}

pub fn respawn_dragon(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.dragon_fight_try_respawn(h)
}

pub fn reset_crystals(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.dragon_fight_reset_spike_crystals(h)
}

pub fn update_fluid(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.fluid_tick(h, b)
}

pub fn tick_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.block_tick(h, b)
}

pub fn update_neighbors(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let Some(s) = l.block_state(&*h, b) else { return false };
    l.update_neighbors(h, b, s, mod_api::NeighbourUpdate::Neighbours).unwrap_or(false)
}

pub fn age_copper(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let novo = l.block_state(&*h, b).and_then(|s| h.block_states().next_weathering_stage(s));
    let avisar = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS;
    novo.is_some_and(|s| l.set_block(h, b, s, avisar).unwrap_or(false))
}

pub fn clean_copper(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let novo = l.block_state(&*h, b).and_then(|s| h.block_states().previous_weathering_stage(s));
    let avisar = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS;
    novo.is_some_and(|s| l.set_block(h, b, s, avisar).unwrap_or(false))
}

pub fn wax_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let novo = l.block_state(&*h, b).and_then(|s| h.block_states().waxed(s));
    let avisar = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS;
    novo.is_some_and(|s| l.set_block(h, b, s, avisar).unwrap_or(false))
}

pub fn unwax_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let novo = l.block_state(&*h, b).and_then(|s| h.block_states().unwaxed(s));
    let avisar = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS;
    novo.is_some_and(|s| l.set_block(h, b, s, avisar).unwrap_or(false))
}

pub fn is_replaceable(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    l.block_state(h, b).and_then(|s| h.block_states().replaceable(s)).unwrap_or(false)
}

pub fn blast_resistance(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    l.block_state(h, b).and_then(|s| h.block_states().explosion_resistance(s)).map_or(0.0, f64::from)
}

pub fn is_unobstructed(h: &dyn Host, e: Ent, ponto: Pt, tipo: &str) -> bool {
    let Some((l, b)) = lugar(h, e, ponto) else { return false };
    h.block_state_id(tipo).is_some_and(|s| l.is_unobstructed(h, b, s).unwrap_or(false))
}

pub fn fit_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    let Some(s) = l.block_state(&*h, b) else { return false };
    let Ok(novo) = l.update_from_neighbour_shapes(h, b, s) else { return false };
    l.set_block(h, b, novo, BlockUpdateFlags::CLIENTS).unwrap_or(false)
}

pub fn resend_block(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.send_block_updated(h, b)
}

pub fn roll_container_loot(h: &mut dyn ServerHost, e: Ent, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    h.block_entity(l, b).is_some_and(|x| x.unpack_loot_table(h).unwrap_or(false))
}

pub fn chunk_viewers(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    let Some((l, b)) = lugar(h, e, ponto) else { return 0.0 };
    let mut n = 0u32;
    if let Some(c) = l.chunk_ref(h, [b[0].div_euclid(16), b[2].div_euclid(16)]) {
        let _ = c.visit_watchers(h, &mut |_| {
            n += 1;
            ControlFlow::Continue(())
        });
    }
    f64::from(n)
}

pub fn clock_ticks(h: &dyn Host, e: Ent) -> f64 {
    let Some(l) = e.and_then(|e| e.level(h)) else { return 0.0 };
    l.clock_time(h).map_or(0.0, |x| x as f64)
}

/// Milissegundos do relógio de verdade; com game_time dá para medir quantos ticks o jogo faz por segundo.
pub fn real_ms() -> f64 {
    std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0.0, |d| d.as_millis() as f64)
}

pub fn set_clock_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    l.clock(&*h).is_some_and(|c| c.set_total_ticks(h, ticks.clamp(0.0, 1.0e12) as i64))
}

pub fn place_placed_feature(h: &mut dyn ServerHost, e: Ent, id: &str, ponto: Pt) -> bool {
    let Some((l, b)) = lugar(&*h, e, ponto) else { return false };
    l.place_placed_feature(h, id, b).unwrap_or(false)
}

pub fn raid_bonus_wave(h: &dyn Host, e: Ent) -> bool {
    invasao(h, e).and_then(|r| r.has_bonus_wave(h)).unwrap_or(false)
}

pub fn raid_started(h: &dyn Host, e: Ent) -> bool {
    invasao(h, e).is_some_and(|r| r.is_started(h))
}
