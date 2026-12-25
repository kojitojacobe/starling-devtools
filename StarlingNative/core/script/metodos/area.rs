//! Métodos de direção, de grupos em volta da entidade e de movimento.
//! Copiado para o mod como `src/sm_area.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use mod_api::{EntityRef, Host, ServerHost};

use crate::sm_rt::*;

/// A direção da frente (só no plano), girada `graus` para a direita.
fn frente(h: &dyn Host, e: Ent, graus: f64) -> V3 {
    let g = (yaw(h, e) + 90.0 + graus).to_radians();
    [g.cos(), 0.0, g.sin()]
}

fn ao_lado(h: &dyn Host, e: Ent, distancia: f64, graus: f64) -> V3 {
    v_add(pos(h, e), v_mul(frente(h, e, graus), distancia))
}

/// O tamanho no plano, sem a altura.
fn plano(v: V3) -> f64 {
    (v[0] * v[0] + v[2] * v[2]).sqrt()
}

/// Um ponto sorteado no círculo, com a mesma chance em toda a área.
fn sorteado(c: V3, raio: f64) -> V3 {
    let (r, g) = (rand01().sqrt() * raio.clamp(0.0, 128.0), rand01() * core::f64::consts::TAU);
    [c[0] + g.cos() * r, c[1], c[2] + g.sin() * r]
}

/// Graus entre a frente da entidade e o ponto, no plano.
fn angulo(h: &dyn Host, e: Ent, p: Pt) -> Option<f64> {
    e?;
    let d = v_sub(pt(h, p)?, pos(h, e));
    let f = frente(h, e, 0.0);
    let t = plano(d);
    Some(if t < 1.0e-6 { 0.0 } else { ((d[0] * f[0] + d[2] * f[2]) / t).clamp(-1.0, 1.0).acos().to_degrees() })
}

/// O bloco tem colisão?
fn solido(h: &dyn Host, e: Ent, b: [i32; 3]) -> bool {
    e.and_then(|e| e.level(h)).is_some_and(|l| {
        let mut tem = false;
        let _ = l.visit_block_collision(h, b, &mut |_| {
            tem = true;
            core::ops::ControlFlow::Break(())
        });
        tem
    })
}

/// O chão com dois blocos livres em cima mais perto da altura do ponto, até `alcance` para cima e para baixo.
fn chao(h: &dyn Host, e: Ent, p: V3, alcance: i32) -> Option<V3> {
    let b = bloco(p);
    (0..=alcance * 2).map(|n| if n % 2 == 0 { -(n / 2) } else { n / 2 + 1 }).find_map(|dy| {
        let y = b[1] + dy;
        let livre = solido(h, e, [b[0], y - 1, b[2]]) && !solido(h, e, [b[0], y, b[2]]) && !solido(h, e, [b[0], y + 1, b[2]]);
        livre.then(|| [p[0].floor() + 0.5, f64::from(y), p[2].floor() + 0.5])
    })
}

fn para_longe(h: &dyn Host, e: Ent, x: Ent, forca: f64) -> V3 {
    let v = v_mul(v_norm(v_sub(pos(h, x), pos(h, e))), forca.clamp(-10.0, 10.0));
    [v[0], v[1].max(0.1), v[2]]
}

/// Soma velocidade e avisa o jogo do jogador, que calcula o próprio movimento.
fn empurrar(h: &mut dyn ServerHost, e: Ent, v: V3) {
    push(h, e, v.map(|x| x.clamp(-10.0, 10.0)));
    if let Some(e) = e {
        let _ = e.sync_velocity(h);
    }
}

fn virar(h: &mut dyn ServerHost, e: Ent, yaw: f64, pitch: f64) {
    set_rotation(h, e, yaw, pitch);
    if let Some(e) = e {
        let _ = e.set_head_yaw(h, yaw as f32);
        let _ = e.set_body_yaw(h, yaw as f32);
    }
}

pub fn pos_ahead(h: &dyn Host, e: Ent, distancia: f64) -> V3 {
    ao_lado(h, e, distancia, 0.0)
}

pub fn pos_behind(h: &dyn Host, e: Ent, distancia: f64) -> V3 {
    ao_lado(h, e, distancia, 180.0)
}

pub fn pos_left(h: &dyn Host, e: Ent, distancia: f64) -> V3 {
    ao_lado(h, e, distancia, -90.0)
}

pub fn pos_right(h: &dyn Host, e: Ent, distancia: f64) -> V3 {
    ao_lado(h, e, distancia, 90.0)
}

pub fn random_pos(h: &dyn Host, e: Ent, raio: f64) -> V3 {
    sorteado(pos(h, e), raio)
}

pub fn random_ground_pos(h: &dyn Host, e: Ent, raio: f64) -> V3 {
    let c = pos(h, e);
    for _ in 0..24 {
        if let Some(p) = chao(h, e, sorteado(c, raio), 8) {
            return p;
        }
    }
    c
}

pub fn ground_pos(h: &dyn Host, e: Ent, ponto: Pt) -> V3 {
    let Some(p) = pt(h, ponto) else { return [0.0; 3] };
    let mut b = bloco(p);
    for _ in 0..64 {
        if solido(h, e, [b[0], b[1] - 1, b[2]]) {
            return [p[0], f64::from(b[1]), p[2]];
        }
        b[1] -= 1;
    }
    p
}

pub fn height_above_ground(h: &dyn Host, e: Ent) -> f64 {
    let p = pos(h, e);
    let mut b = bloco(p);
    for n in 0..64 {
        if solido(h, e, [b[0], b[1] - 1, b[2]]) {
            return f64::from(n) + (p[1] - p[1].floor());
        }
        b[1] -= 1;
    }
    64.0
}

pub fn angle_to(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    angulo(h, e, ponto).unwrap_or(180.0)
}

pub fn is_facing(h: &dyn Host, e: Ent, ponto: Pt, graus: f64) -> bool {
    angulo(h, e, ponto).is_some_and(|a| a <= graus)
}

pub fn is_behind(h: &dyn Host, e: Ent, alvo: Ent) -> bool {
    angulo(h, alvo, Pt::E(e)).is_some_and(|a| a >= 110.0)
}

pub fn is_looking_at(h: &dyn Host, e: Ent, ponto: Pt, graus: f64) -> bool {
    let olho = eye_pos(h, e);
    let alvo = match ponto {
        Pt::E(x) => eye_pos(h, x),
        Pt::V(v) => v,
    };
    let (a, b) = (v_norm(v_sub(alvo, olho)), look_dir(h, e));
    let cos = (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]).clamp(-1.0, 1.0);
    e.is_some() && cos.acos().to_degrees() <= graus
}

pub fn direction_to(h: &dyn Host, e: Ent, ponto: Pt) -> String {
    let Some(p) = pt(h, ponto) else { return String::new() };
    let d = v_sub(p, pos(h, e));
    let i = (d[0].atan2(-d[2]).to_degrees() / 45.0).round().rem_euclid(8.0) as usize;
    ["north", "north_east", "east", "south_east", "south", "south_west", "west", "north_west"][i.min(7)].to_string()
}

pub fn vec_to(h: &dyn Host, e: Ent, ponto: Pt) -> V3 {
    pt(h, ponto).map_or([0.0; 3], |p| v_norm(v_sub(p, pos(h, e))))
}

pub fn flat_distance(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    pt(h, ponto).map_or(0.0, |p| plano(v_sub(p, pos(h, e))))
}

pub fn speed(h: &dyn Host, e: Ent) -> f64 {
    v_len(velocity(h, e)) * 20.0
}

pub fn moved_distance(h: &dyn Host, e: Ent) -> f64 {
    match e.and_then(|e| e.previous_position(h)) {
        Some(a) => v_len(v_sub(pos(h, e), a)),
        None => 0.0,
    }
}

pub fn in_box(h: &dyn Host, e: Ent, de: Pt, ate: Pt) -> bool {
    let (Some(a), Some(b)) = (pt(h, de), pt(h, ate)) else { return false };
    let p = pos(h, e);
    e.is_some() && (0..3).all(|i| p[i] >= a[i].min(b[i]) && p[i] <= a[i].max(b[i]))
}

pub fn is_near_block(h: &dyn Host, e: Ent, bloco_id: &str, raio: f64) -> bool {
    let r = raio.clamp(0.0, 8.0) as i32;
    let c = bloco(pos(h, e));
    (-r..=r).any(|y| (-r..=r).any(|z| (-r..=r).any(|x| block_at(h, e, Pt::V(centro([c[0] + x, c[1] + y, c[2] + z]))) == bloco_id)))
}

pub fn is_underground(h: &dyn Host, e: Ent) -> bool {
    let b = bloco(eye_pos(h, e));
    !can_see_sky(h, e, Pt::V(centro(b))) && (1..32).filter(|y| solido(h, e, [b[0], b[1] + y, b[2]])).count() >= 4
}

pub fn is_enclosed(h: &dyn Host, e: Ent) -> bool {
    let b = bloco(eye_pos(h, e));
    [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0]]
        .iter()
        .all(|d: &[i32; 3]| (1..=8).any(|n| solido(h, e, [b[0] + d[0] * n, b[1] + d[1] * n, b[2] + d[2] * n])))
}

pub fn count_near(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> f64 {
    nearby(h, e, tipo, raio).len() as f64
}

pub fn farthest(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> Ent {
    nearby(h, e, tipo, raio).pop()
}

pub fn random_near(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> Ent {
    let l = nearby(h, e, tipo, raio);
    let n = l.len();
    l.into_iter().nth((rand01() * n as f64) as usize)
}

pub fn weakest_near(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> Ent {
    nearby(h, e, tipo, raio).into_iter().min_by(|a, b| health(h, Some(*a)).total_cmp(&health(h, Some(*b))))
}

pub fn strongest_near(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> Ent {
    nearby(h, e, tipo, raio).into_iter().max_by(|a, b| health(h, Some(*a)).total_cmp(&health(h, Some(*b))))
}

pub fn monsters_near(h: &dyn Host, e: Ent, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, "*", raio).into_iter().filter(|x| x.classification(h) == Some(mod_api::MobCategory::Monster)).collect()
}

pub fn animals_near(h: &dyn Host, e: Ent, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, "*", raio).into_iter().filter(|x| x.classification(h) == Some(mod_api::MobCategory::Creature)).collect()
}

pub fn items_near(h: &dyn Host, e: Ent, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, "minecraft:item", raio)
}

pub fn visible_near(h: &dyn Host, e: Ent, tipo: &str, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, tipo, raio).into_iter().filter(|x| can_see(h, e, Some(*x))).collect()
}

pub fn looked_at_by(h: &dyn Host, e: Ent, raio: f64) -> Ent {
    nearby(h, e, "player", raio).into_iter().find(|p| {
        let (a, b) = (v_norm(v_sub(eye_pos(h, e), eye_pos(h, Some(*p)))), look_dir(h, Some(*p)));
        a[0] * b[0] + a[1] * b[1] + a[2] * b[2] > 0.97 && can_see(h, Some(*p), e)
    })
}

pub fn hurt_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, dano: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    alvos.into_iter().filter(|x| attack(h, e, Some(*x), dano)).count() as f64
}

pub fn heal_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, vida: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    let n = alvos.len();
    for x in alvos {
        heal(h, Some(x), vida);
    }
    n as f64
}

pub fn push_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, forca: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    let n = alvos.len();
    for x in alvos {
        let v = para_longe(&*h, e, Some(x), forca);
        push(h, Some(x), v);
    }
    n as f64
}

pub fn pull_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, forca: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    let n = alvos.len();
    for x in alvos {
        let v = para_longe(&*h, e, Some(x), -forca);
        push(h, Some(x), v);
    }
    n as f64
}

pub fn effect_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, efeito: &str, ticks: f64, nivel: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    let n = alvos.len();
    for x in alvos {
        add_effect(h, Some(x), efeito, ticks, nivel);
    }
    n as f64
}

pub fn ignite_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, ticks: f64) -> f64 {
    let alvos = nearby(&*h, e, tipo, raio);
    let n = alvos.len();
    for x in alvos {
        set_fire(h, Some(x), ticks);
    }
    n as f64
}

pub fn tell_near(h: &mut dyn ServerHost, e: Ent, mensagem: &str, raio: f64) -> f64 {
    tell(h, e, mensagem);
    let alvos = nearby(&*h, e, "player", raio);
    let n = alvos.len();
    for x in alvos {
        tell(h, Some(x), mensagem);
    }
    n as f64 + f64::from(u8::from(is_player(&*h, e)))
}

pub fn remove_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64) -> f64 {
    let alvos: Vec<_> = nearby(&*h, e, tipo, raio).into_iter().filter(|x| !is_player(&*h, Some(*x))).collect();
    let n = alvos.len();
    for x in alvos {
        remove(h, Some(x));
    }
    n as f64
}

pub fn alert_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, alvo: Ent, raio: f64) -> f64 {
    let alvos: Vec<_> = nearby(&*h, e, tipo, raio).into_iter().filter(|x| !same(Some(*x), alvo)).collect();
    let n = alvos.len();
    for x in alvos {
        set_target(h, Some(x), alvo);
    }
    n as f64
}

pub fn dash(h: &mut dyn ServerHost, e: Ent, forca: f64) {
    let g = frente(&*h, e, 0.0);
    empurrar(h, e, [g[0] * forca, 0.1, g[2] * forca]);
}

pub fn step_back(h: &mut dyn ServerHost, e: Ent, forca: f64) {
    let g = frente(&*h, e, 180.0);
    empurrar(h, e, [g[0] * forca, 0.25, g[2] * forca]);
}

pub fn launch_up(h: &mut dyn ServerHost, e: Ent, forca: f64) {
    empurrar(h, e, [0.0, forca, 0.0]);
}

pub fn leap_to(h: &mut dyn ServerHost, e: Ent, ponto: Pt, altura: f64) {
    let Some(p) = pt(&*h, ponto) else { return };
    let d = v_sub(p, pos(&*h, e));
    let k = (plano(d) * 0.12).min(1.6) / plano(d).max(0.01);
    empurrar(h, e, [d[0] * k, altura.clamp(0.0, 3.0), d[2] * k]);
}

pub fn pull_to(h: &mut dyn ServerHost, e: Ent, ponto: Pt, forca: f64) {
    let Some(p) = pt(&*h, ponto) else { return };
    let v = v_mul(v_norm(v_sub(p, pos(&*h, e))), forca);
    empurrar(h, e, v);
}

pub fn push_from(h: &mut dyn ServerHost, e: Ent, ponto: Pt, forca: f64) {
    let Some(p) = pt(&*h, ponto) else { return };
    let v = v_mul(v_norm(v_sub(pos(&*h, e), p)), forca);
    empurrar(h, e, [v[0], v[1].max(0.1), v[2]]);
}

pub fn swap_with(h: &mut dyn ServerHost, e: Ent, alvo: Ent) -> bool {
    if e.is_none() || alvo.is_none() || dimension(&*h, e) != dimension(&*h, alvo) {
        return false;
    }
    let (a, b) = (pos(&*h, e), pos(&*h, alvo));
    teleport(h, e, Pt::V(b));
    teleport(h, alvo, Pt::V(a));
    true
}

pub fn teleport_near(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64) -> bool {
    let Some(c) = pt(&*h, ponto) else { return false };
    for _ in 0..24 {
        if let Some(p) = chao(&*h, e, sorteado(c, raio), 8) {
            teleport(h, e, Pt::V(p));
            return e.is_some();
        }
    }
    false
}

pub fn teleport_behind(h: &mut dyn ServerHost, e: Ent, alvo: Ent, distancia: f64) -> bool {
    if alvo.is_none() {
        return false;
    }
    let Some(p) = chao(&*h, e, ao_lado(&*h, alvo, distancia, 180.0), 3) else { return false };
    teleport(h, e, Pt::V(p));
    look_at(h, e, Pt::E(alvo));
    e.is_some()
}

pub fn flee_from(h: &mut dyn ServerHost, e: Ent, ponto: Pt, distancia: f64, velocidade: f64) -> bool {
    let (Some(p), c) = (pt(&*h, ponto), pos(&*h, e)) else { return false };
    let d = v_sub(c, p);
    let base = d[2].atan2(d[0]);
    for giro in [0.0_f64, 0.5, -0.5, 1.0, -1.0] {
        let q = [c[0] + (base + giro).cos() * distancia, c[1], c[2] + (base + giro).sin() * distancia];
        if let Some(q) = chao(&*h, e, q, 8) {
            move_to(h, e, Pt::V(q), velocidade);
            return true;
        }
    }
    false
}

pub fn circle_around(h: &mut dyn ServerHost, e: Ent, ponto: Pt, raio: f64, velocidade: f64) {
    let Some(p) = pt(&*h, ponto) else { return };
    let d = v_sub(pos(&*h, e), p);
    let g = d[2].atan2(d[0]) + 0.6;
    let q = [p[0] + g.cos() * raio, p[1], p[2] + g.sin() * raio];
    let q = chao(&*h, e, q, 6).unwrap_or(q);
    move_to(h, e, Pt::V(q), velocidade);
}

pub fn turn(h: &mut dyn ServerHost, e: Ent, graus: f64) {
    let novo = yaw(&*h, e) + graus;
    let p = pitch(&*h, e);
    virar(h, e, novo, p);
}

pub fn face_away(h: &mut dyn ServerHost, e: Ent, ponto: Pt) {
    let Some(p) = pt(&*h, ponto) else { return };
    let d = v_sub(pos(&*h, e), p);
    if plano(d) > 1.0e-3 {
        virar(h, e, d[2].atan2(d[0]).to_degrees() - 90.0, 0.0);
    }
}

pub fn circle_pos(h: &dyn Host, e: Ent, raio: f64, graus: f64) -> V3 {
    ao_lado(h, e, raio, graus)
}

pub fn pos_toward(h: &dyn Host, e: Ent, ponto: Pt, distancia: f64) -> V3 {
    let p = pos(h, e);
    let Some(q) = pt(h, ponto) else { return p };
    v_add(p, v_mul(v_norm(v_sub(q, p)), distancia))
}

pub fn pos_between(h: &dyn Host, e: Ent, ponto: Pt, parte: f64) -> V3 {
    let p = pos(h, e);
    let Some(q) = pt(h, ponto) else { return p };
    v_add(p, v_mul(v_sub(q, p), parte))
}

pub fn height_diff(h: &dyn Host, e: Ent, ponto: Pt) -> f64 {
    pt(h, ponto).map_or(0.0, |q| q[1] - pos(h, e)[1])
}

pub fn is_right_of(h: &dyn Host, e: Ent, ponto: Pt) -> bool {
    let d = frente(h, e, 90.0);
    pt(h, ponto).is_some_and(|q| {
        let v = v_sub(q, pos(h, e));
        v[0] * d[0] + v[2] * d[2] > 0.0
    })
}

pub fn players_near(h: &dyn Host, e: Ent, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, "player", raio)
}

pub fn nearest_player(h: &dyn Host, e: Ent, raio: f64) -> Ent {
    nearest(h, e, "player", raio)
}

pub fn villagers_near(h: &dyn Host, e: Ent, raio: f64) -> Vec<EntityRef> {
    nearby(h, e, "minecraft:villager", raio)
}

pub fn same_dimension(h: &dyn Host, e: Ent, alvo: Ent) -> bool {
    e.is_some() && alvo.is_some() && dimension(h, e) == dimension(h, alvo)
}

pub fn glow_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, ligado: bool) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        set_glowing(h, Some(*x), ligado);
    }
    lista.len() as f64
}

pub fn freeze_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, ticks: f64) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        set_frozen_ticks(h, Some(*x), ticks);
    }
    lista.len() as f64
}

pub fn clear_effects_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        clear_effects(h, Some(*x));
    }
    lista.len() as f64
}

pub fn target_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, alvo: Ent) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        set_target(h, Some(*x), alvo);
    }
    lista.len() as f64
}

pub fn stop_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        stop(h, Some(*x));
    }
    lista.len() as f64
}

pub fn gather_near(h: &mut dyn ServerHost, e: Ent, tipo: &str, raio: f64, velocidade: f64) -> f64 {
    let lista = nearby(&*h, e, tipo, raio);
    for x in &lista {
        move_to(h, Some(*x), Pt::E(e), velocidade);
    }
    lista.len() as f64
}
