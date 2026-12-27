//! Runtime do StarlingNative Script: as funções que o código gerado a partir dos scripts Lua chama.
//! Copiado pelo compilador StarlingNative para dentro de cada mod; não edite no mod gerado.
//!
//! Regras (aprendidas nos ports que funcionam no celular, como o Don't Cry e o Nightmare):
//! - a IA roda no tick da entidade com `ServerHost` (goals de mod não movem nem enxergam);
//! - golpe é `alvo.hurt(host, "minecraft:mob_attack", ...)`, não `do_hurt_target`;
//! - olhar é `set_head_yaw` + `set_rotation` + `set_body_yaw`, não `GoalContext::look_at`;
//! - todo estado global é limpo no `server_stopped` (o processo sobrevive à troca de mundo).
#![allow(dead_code, clippy::all)]

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Mutex, OnceLock};

use mod_api::{
    ActiveEffect, EffectKey, EntityRef, Hand, Host, ParticleKey, ParticleOptions, Registrar, ServerHost,
};

pub type Ent = Option<EntityRef>;
pub type V3 = [f64; 3];

/// Um ponto: uma entidade (a posição dela) ou uma posição.
#[derive(Clone, Copy)]
pub enum Pt {
    E(Ent),
    V(V3),
}

pub fn pt(h: &dyn Host, p: Pt) -> Option<V3> {
    match p {
        Pt::E(e) => e.and_then(|e| e.position(h)),
        Pt::V(v) => finite(v),
    }
}

/// Um vetor com NaN ou infinito (divisão por zero no script) não chega ao jogo.
pub fn finite(v: V3) -> Option<V3> {
    v.iter().all(|x| x.is_finite()).then_some(v)
}

/// A fonte de um dano: `fonte.damage_type` e `fonte.attacker` no script.
pub struct Fonte {
    pub damage_type: String,
    pub attacker: Option<u32>,
}

impl Fonte {
    pub fn new(damage_type: &str, causing: i32) -> Self {
        Self { damage_type: damage_type.to_string(), attacker: (causing > 0).then_some(causing as u32) }
    }
}

// ------------------------------------------------------------------ chaves (partículas, efeitos)

pub struct Keys {
    pub particles: Vec<(&'static str, ParticleKey)>,
    pub effects: Vec<(&'static str, EffectKey)>,
}

pub static KEYS: OnceLock<Keys> = OnceLock::new();

/// As partículas de `always_visible` (src/sm_particula.rs) têm opções próprias.
static FORCADAS: OnceLock<fn(&str) -> Option<ParticleOptions>> = OnceLock::new();

pub fn set_forced_particles(f: fn(&str) -> Option<ParticleOptions>) {
    let _ = FORCADAS.set(f);
}

fn particle_options(id: &str, key: ParticleKey) -> ParticleOptions {
    FORCADAS.get().and_then(|f| f(id)).unwrap_or_else(|| ParticleOptions::simple(key))
}

/// Pede as chaves no `register` (o compilador junta os ids literais do script).
pub fn register_keys(r: &mut dyn Registrar, particles: &[&'static str], effects: &[&'static str]) {
    let keys = Keys {
        particles: particles.iter().map(|id| (*id, r.particle_key(id))).collect(),
        effects: effects.iter().map(|id| (*id, r.effect_key(id))).collect(),
    };
    let _ = KEYS.set(keys);
}

pub fn particle_key(id: &str) -> Option<ParticleKey> {
    KEYS.get()?.particles.iter().find(|(k, _)| *k == id).map(|(_, v)| *v)
}

pub fn effect_key(id: &str) -> Option<EffectKey> {
    KEYS.get()?.effects.iter().find(|(k, _)| *k == id).map(|(_, v)| *v)
}

// ------------------------------------------------------------------ estado

/// Que script cuida de cada entidade viva (id -> índice do mob), para achar o atacante no
/// `living_incoming_damage`, que não tem `ServerHost`.
pub static KNOWN: Mutex<Option<HashMap<u32, usize>>> = Mutex::new(None);

pub fn know(id: u32, kind: usize) {
    let mut g = KNOWN.lock().unwrap_or_else(|p| p.into_inner());
    g.get_or_insert_with(HashMap::new).insert(id, kind);
}

pub fn forget(id: u32) {
    let mut g = KNOWN.lock().unwrap_or_else(|p| p.into_inner());
    if let Some(m) = g.as_mut() {
        m.remove(&id);
    }
}

/// Cópia de quem cuida de cada entidade (id, índice do mob).
pub fn known() -> Vec<(u32, usize)> {
    let g = KNOWN.lock().unwrap_or_else(|p| p.into_inner());
    g.as_ref().map(|m| m.iter().map(|(id, k)| (*id, *k)).collect()).unwrap_or_default()
}

pub fn kind_of(id: u32) -> Option<usize> {
    let g = KNOWN.lock().unwrap_or_else(|p| p.into_inner());
    g.as_ref().and_then(|m| m.get(&id).copied())
}

pub fn reset() {
    *KNOWN.lock().unwrap_or_else(|p| p.into_inner()) = None;
    TICK.store(0, Ordering::Relaxed);
    EFFECT_COLORS.lock().unwrap_or_else(|p| p.into_inner()).clear();
    WITH_EFFECT.lock().unwrap_or_else(|p| p.into_inner()).clear();
}

/// Tabela de estado por entidade. O script recebe o estado *fora* da tabela (`take`/`put`):
/// assim um golpe dado dentro do `on_tick` que dispara o `on_attack` do mesmo mob não trava.
pub struct Table<S: Default> {
    map: Mutex<Option<HashMap<u32, S>>>,
}

impl<S: Default> Table<S> {
    pub const fn new() -> Self {
        Self { map: Mutex::new(None) }
    }
    pub fn take(&self, id: u32) -> S {
        let mut g = self.map.lock().unwrap_or_else(|p| p.into_inner());
        g.as_mut().and_then(|m| m.remove(&id)).unwrap_or_default()
    }
    pub fn put(&self, id: u32, s: S) {
        let mut g = self.map.lock().unwrap_or_else(|p| p.into_inner());
        g.get_or_insert_with(HashMap::new).insert(id, s);
    }
    pub fn remove(&self, id: u32) {
        let mut g = self.map.lock().unwrap_or_else(|p| p.into_inner());
        if let Some(m) = g.as_mut() {
            m.remove(&id);
        }
    }
    pub fn reset(&self) {
        *self.map.lock().unwrap_or_else(|p| p.into_inner()) = None;
    }
}

/// `mob:cooldown(nome, ticks)`: verdadeiro quando passou o tempo, e já recomeça a contagem.
pub fn cooldown(slot: &mut f64, age: f64, ticks: f64) -> bool {
    if age >= *slot {
        *slot = age + ticks.max(0.0);
        true
    } else {
        false
    }
}

// ------------------------------------------------------------------ números e textos

// devtools: processo (gerador de números aleatórios; não guarda nada do mundo)
static RNG: AtomicU64 = AtomicU64::new(0);

/// O relógio, embaralhado: sem isso, todo sorteio sairia igual cada vez que o jogo abre.
fn semente() -> u64 {
    let agora = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0, |d| d.as_nanos() as u64);
    let mut z = agora.wrapping_add(0x9E37_79B9_7F4A_7C15);
    z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
    (z ^ (z >> 31)).max(1)
}

pub fn rand01() -> f64 {
    let mut x = RNG.load(Ordering::Relaxed);
    if x == 0 {
        x = semente();
    }
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    RNG.store(x, Ordering::Relaxed);
    (x >> 11) as f64 / (1u64 << 53) as f64
}

/// `math.random(m, n)`: inteiro entre m e n (inclusive).
pub fn rand_int(m: f64, n: f64) -> f64 {
    let (lo, hi) = (m.floor(), n.floor());
    if hi < lo {
        return lo;
    }
    (lo + (rand01() * (hi - lo + 1.0)).floor()).min(hi)
}

pub fn fmt_num(n: f64) -> String {
    if n.is_finite() && n == n.trunc() && n.abs() < 1e15 {
        format!("{}", n as i64)
    } else {
        format!("{n}")
    }
}

// ------------------------------------------------------------------ texto (posições em caracteres, como no #)

/// Posição Lua (1 = primeiro, -1 = último) para índice de 0, preso entre 0 e n.
fn s_idx(i: f64, n: usize, fim: bool) -> usize {
    let n = n as i64;
    let i = i.floor() as i64;
    let i = if i < 0 { n + i + 1 } else { i };
    // O começo pode passar do fim: aí não sobra nada.
    (if fim { i.clamp(0, n) } else { i.clamp(1, n + 1) }) as usize
}

/// texto:sub(i, j)
pub fn s_sub(s: &str, i: f64, j: f64) -> String {
    let n = s.chars().count();
    let a = s_idx(i, n, false);
    let b = s_idx(j, n, true);
    if a > b {
        return String::new();
    }
    s.chars().skip(a - 1).take(b - a + 1).collect()
}

/// texto:rep(n, sep)
pub fn s_rep(s: &str, n: f64, sep: &str) -> String {
    let n = if n.is_finite() && n >= 1.0 { n.floor().min(100_000.0) as usize } else { 0 };
    vec![s; n].join(sep)
}

/// texto:position(parte, de): posição em caracteres, 0 se não achar.
pub fn s_position(s: &str, parte: &str, de: f64) -> f64 {
    let n = s.chars().count();
    let a = s_idx(de, n, false);
    let resto: String = s.chars().skip(a - 1).collect();
    match resto.find(parte) {
        Some(b) => (a + resto[..b].chars().count()) as f64,
        None => 0.0,
    }
}

/// Número do texto como o tonumber do Lua (decimal, expoente ou 0x hexadecimal).
pub fn s_number(s: &str) -> Option<f64> {
    let t = s.trim();
    let (neg, corpo) = match t.strip_prefix('-') {
        Some(r) => (true, r),
        None => (false, t.strip_prefix('+').unwrap_or(t)),
    };
    let v = if let Some(hex) = corpo.strip_prefix("0x").or_else(|| corpo.strip_prefix("0X")) {
        i64::from_str_radix(hex, 16).ok()? as f64
    } else {
        if corpo.is_empty() || !corpo.chars().all(|c| c.is_ascii_digit() || matches!(c, '.' | 'e' | 'E' | '+' | '-')) {
            return None;
        }
        corpo.parse::<f64>().ok()?
    };
    Some(if neg { -v } else { v })
}

/// Inteiro para %d / %x do string.format (parte inteira).
pub fn s_int(n: f64) -> i64 {
    if n.is_finite() { n.trunc() as i64 } else { 0 }
}

pub fn fmt_vec(v: V3) -> String {
    format!("vec({}, {}, {})", fmt_num(v[0]), fmt_num(v[1]), fmt_num(v[2]))
}

pub fn lua_mod(a: f64, b: f64) -> f64 {
    a - (a / b).floor() * b
}

pub fn v_add(a: V3, b: V3) -> V3 {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}

pub fn v_sub(a: V3, b: V3) -> V3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}

pub fn v_mul(a: V3, k: f64) -> V3 {
    [a[0] * k, a[1] * k, a[2] * k]
}

pub fn v_len(a: V3) -> f64 {
    (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt()
}

pub fn v_norm(a: V3) -> V3 {
    let l = v_len(a);
    if l < 1e-9 { [0.0; 3] } else { v_mul(a, 1.0 / l) }
}

pub fn same(a: Ent, b: Ent) -> bool {
    match (a, b) {
        (Some(a), Some(b)) => a.id() == b.id(),
        (None, None) => true,
        _ => false,
    }
}

pub fn log(mod_id: &str, text: &str) {
    eprintln!("[{mod_id}] {text}");
}

// ------------------------------------------------------------------ leitura

pub fn pos(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.position(h)).unwrap_or([0.0; 3])
}

pub fn eye_pos(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.eye_position(h)).unwrap_or([0.0; 3])
}

pub fn velocity(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.delta_movement(h)).unwrap_or([0.0; 3])
}

/// Distância; infinita se a entidade sumiu.
pub fn distance(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    match (e.and_then(|e| e.position(h)), pt(h, p)) {
        (Some(a), Some(b)) => v_len(v_sub(a, b)),
        _ => f64::INFINITY,
    }
}

pub fn health(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| h.living(e)).and_then(|l| l.health(h)).unwrap_or(0.0) as f64
}

pub fn max_health(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| h.living(e)).and_then(|l| l.max_health(h)).unwrap_or(0.0) as f64
}

pub fn is_alive(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_alive(h)).unwrap_or(false)
}

pub fn type_of(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.kind(h))
        .and_then(|k| k.id(h))
        .as_deref()
        .unwrap_or("")
        .to_string()
}

pub fn is_player(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.player(h)).is_some()
}

pub fn on_ground(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.on_ground(h)).unwrap_or(false)
}

pub fn in_water(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_in_water(h)).unwrap_or(false)
}

pub fn in_lava(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_in_lava(h)).unwrap_or(false)
}

pub fn on_fire(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_on_fire(h)).unwrap_or(false)
}

pub fn has_tag(h: &dyn Host, e: Ent, tag: &str) -> bool {
    let want: Vec<u16> = tag.encode_utf16().collect();
    e.and_then(|e| e.tags(h)).is_some_and(|t| t.iter_utf16().any(|x| x == want.as_slice()))
}

pub fn can_see(h: &dyn Host, e: Ent, other: Ent) -> bool {
    match (e.and_then(|e| h.living(e)), other) {
        (Some(l), Some(o)) => l.has_line_of_sight(h, o).unwrap_or(false),
        _ => false,
    }
}

pub fn target(h: &dyn Host, e: Ent) -> Ent {
    e.and_then(|e| h.mob(e)).and_then(|m| m.target(h)).map(|l| l.entity())
}

pub fn time_of_day(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.level(h))
        .and_then(|l| l.day_time(h))
        .map_or(0.0, |t| t.rem_euclid(24000) as f64)
}

pub fn is_day(h: &dyn Host, e: Ent) -> bool {
    time_of_day(h, e) < 12000.0
}

pub fn matches_kind(h: &dyn Host, x: EntityRef, kind: &str) -> bool {
    match kind {
        "*" => h.living(x).is_some(),
        "player" | "minecraft:player" => h.living(x).and_then(|l| l.player(h)).is_some(),
        _ => x.kind(h).and_then(|k| k.id(h)).as_deref() == Some(kind),
    }
}

/// Entidades vivas do tipo `kind` (`"*"` = qualquer ser vivo) a até `radius` blocos, sem a própria.
pub fn nearby(h: &dyn Host, e: Ent, kind: &str, radius: f64) -> Vec<EntityRef> {
    let mut out: Vec<(f64, EntityRef)> = Vec::new();
    let Some(me) = e else { return Vec::new() };
    let (Some(level), Some(p)) = (me.level(h), me.position(h)) else { return Vec::new() };
    let r = radius.clamp(0.0, 128.0);
    let _ = level.visit_entities_in(h, [p[0] - r, p[1] - r, p[2] - r], [p[0] + r, p[1] + r, p[2] + r], &mut |x| {
        if x.id() != me.id() && x.is_alive(h).unwrap_or(false) && matches_kind(h, x, kind) {
            if let Some(q) = x.position(h) {
                let d = v_len(v_sub(p, q));
                if d <= r {
                    out.push((d, x));
                }
            }
        }
        core::ops::ControlFlow::Continue(())
    });
    out.sort_by(|a, b| a.0.total_cmp(&b.0));
    out.into_iter().map(|(_, x)| x).collect()
}

pub fn nearest(h: &dyn Host, e: Ent, kind: &str, radius: f64) -> Ent {
    nearby(h, e, kind, radius).into_iter().next()
}

// ------------------------------------------------------------------ escrita (servidor)

pub fn move_to(h: &mut dyn ServerHost, e: Ent, p: Pt, speed: f64) {
    let (Some(e), Some(at)) = (e, pt(&*h, p)) else { return };
    if let Some(m) = h.mob(e) {
        let _ = m.move_to(h, at, speed.max(0.0));
    }
}

pub fn stop(h: &mut dyn ServerHost, e: Ent) {
    if let Some(m) = e.and_then(|e| h.mob(e)) {
        let _ = m.stop(h);
    }
}

/// Vira cabeça e corpo para o ponto (no tick, como o Nightmare).
pub fn look_at(h: &mut dyn ServerHost, e: Ent, p: Pt) {
    let Some(e) = e else { return };
    let target = match p {
        Pt::E(t) => t.and_then(|t| t.eye_position(&*h)),
        Pt::V(v) => finite(v),
    };
    let (Some(at), Some(mp), Some(my_eye)) = (target, e.position(&*h), e.eye_position(&*h)) else { return };
    let (dx, dy, dz) = (at[0] - mp[0], at[1] - my_eye[1], at[2] - mp[2]);
    let flat = (dx * dx + dz * dz).sqrt();
    if flat < 1.0e-3 {
        return;
    }
    let yaw = (dz.atan2(dx).to_degrees() - 90.0) as f32;
    let pitch = (-dy.atan2(flat).to_degrees()) as f32;
    if let Some(m) = h.mob(e) {
        let _ = m.look_at(h, at);
    }
    let _ = e.set_head_yaw(h, yaw);
    let _ = e.set_rotation(h, yaw, pitch.clamp(-40.0, 40.0));
    let _ = e.set_body_yaw(h, yaw);
}

pub fn set_target(h: &mut dyn ServerHost, e: Ent, t: Ent) {
    let Some(m) = e.and_then(|e| h.mob(e)) else { return };
    let living = t.and_then(|t| h.living(t));
    let _ = m.set_target(h, living);
}

pub fn jump(h: &mut dyn ServerHost, e: Ent) {
    if let Some(m) = e.and_then(|e| h.mob(e)) {
        let _ = m.jump(h);
    }
}

pub fn swing(h: &mut dyn ServerHost, e: Ent) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.swing(h, Hand::Main, false);
    }
}

/// Golpe corpo a corpo: balança o braço e fere com o tipo `minecraft:mob_attack`.
pub fn attack(h: &mut dyn ServerHost, e: Ent, t: Ent, amount: f64) -> bool {
    let (Some(e), Some(t)) = (e, t) else { return false };
    swing(h, Some(e));
    t.hurt(h, "minecraft:mob_attack", amount.max(0.0) as f32, Some(e), Some(e)) == Some(true)
}

pub fn hurt(h: &mut dyn ServerHost, e: Ent, amount: f64, damage_type: &str, by: Ent) -> bool {
    let Some(e) = e else { return false };
    e.hurt(h, damage_type, amount.max(0.0) as f32, by, by) == Some(true)
}

pub fn heal(h: &mut dyn ServerHost, e: Ent, amount: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.heal(h, amount.max(0.0) as f32);
    }
}

pub fn set_health(h: &mut dyn ServerHost, e: Ent, value: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.set_health(h, value.max(0.0) as f32);
    }
}

pub fn add_effect(h: &mut dyn ServerHost, e: Ent, id: &str, ticks: f64, amplifier: f64) {
    let (Some(l), Some(key)) = (e.and_then(|e| h.living(e)), effect_key(id)) else { return };
    let effect = ActiveEffect::new(key, ticks as i32, amplifier.max(0.0) as i32, false, true, true);
    let _ = l.add_effect(h, &effect);
}

pub fn remove_effect(h: &mut dyn ServerHost, e: Ent, id: &str) {
    let (Some(l), Some(key)) = (e.and_then(|e| h.living(e)), effect_key(id)) else { return };
    let _ = l.remove_effect(h, key);
}

pub fn set_fire(h: &mut dyn ServerHost, e: Ent, ticks: f64) {
    if let Some(e) = e {
        let _ = e.set_remaining_fire_ticks(h, ticks.max(0.0) as i32);
    }
}

pub fn set_velocity(h: &mut dyn ServerHost, e: Ent, v: V3) {
    if let (Some(e), Some(v)) = (e, finite(v)) {
        let _ = e.set_delta_movement(h, v);
    }
}

pub fn push(h: &mut dyn ServerHost, e: Ent, v: V3) {
    if let (Some(x), Some(v)) = (e, finite(v)) {
        let now = x.delta_movement(&*h).unwrap_or([0.0; 3]);
        let _ = x.set_delta_movement(h, v_add(now, v));
    }
}

pub fn teleport(h: &mut dyn ServerHost, e: Ent, p: Pt) {
    let (Some(e), Some(at)) = (e, pt(&*h, p)) else { return };
    let _ = e.teleport_to(h, at, None);
}

pub fn play_sound(h: &mut dyn ServerHost, e: Ent, sound: &str, volume: f64, pitch: f64) {
    if let Some(e) = e {
        let _ = e.play_sound(h, sound, volume as f32, pitch as f32);
    }
}

pub fn particles(h: &mut dyn ServerHost, e: Ent, id: &str, count: f64, spread: f64) {
    let Some(e) = e else { return };
    let (Some(key), Some(level), Some(p), Some(eye)) =
        (particle_key(id), e.level(&*h), e.position(&*h), e.eye_position(&*h))
    else {
        return;
    };
    let center = [p[0], (p[1] + eye[1]) * 0.5, p[2]];
    let s = spread.max(0.0);
    let _ = level.send_particles(h, &particle_options(id, key), None, center, [s, s, s], 0.02, count.max(0.0) as i32);
}

pub fn remove(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.discard(h);
    }
}

pub fn kill(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.kill(h);
    }
}

pub fn add_tag(h: &mut dyn ServerHost, e: Ent, tag: &str) {
    if let Some(e) = e {
        let _ = e.add_tag(h, tag);
    }
}

pub fn remove_tag(h: &mut dyn ServerHost, e: Ent, tag: &str) {
    if let Some(e) = e {
        let _ = e.remove_tag(h, tag);
    }
}

pub fn set_glowing(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_glowing(h, on);
    }
}

pub fn set_invisible(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_invisible(h, on);
    }
}

pub fn set_no_gravity(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_no_gravity(h, on);
    }
}

// ------------------------------------------------------------------ mundo, atributos e itens

pub fn bloco(p: V3) -> [i32; 3] {
    [p[0].floor() as i32, p[1].floor() as i32, p[2].floor() as i32]
}

/// O centro de um bloco.
#[allow(dead_code)] // só os hooks que trazem um bloco usam
pub fn centro(b: [i32; 3]) -> V3 {
    [f64::from(b[0]) + 0.5, f64::from(b[1]) + 0.5, f64::from(b[2]) + 0.5]
}

/// O id do bloco de um estado, sem as propriedades.
#[allow(dead_code)] // só os hooks que trazem um bloco usam
pub fn state_id(h: &dyn Host, estado: mod_api::BlockState) -> String {
    estado.block().id(h).unwrap_or("").to_string()
}

/// Id do bloco no ponto, sem as propriedades: "minecraft:stone". "" se não carregado.
pub fn block_at(h: &dyn Host, e: Ent, p: Pt) -> String {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return String::new() };
    level
        .block_state(h, bloco(v))
        .and_then(|s| h.block_state_string(s))
        .map(|s| s.split('[').next().unwrap_or("").to_string())
        .unwrap_or_default()
}

/// Troca o bloco no ponto ("minecraft:air" apaga); aceita propriedades como no /setblock.
pub fn set_block(h: &mut dyn ServerHost, e: Ent, p: Pt, id: &str) -> bool {
    let (Some(level), Some(v), Some(state)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p), h.block_state_id(id)) else {
        return false;
    };
    let flags = mod_api::BlockUpdateFlags::NEIGHBORS | mod_api::BlockUpdateFlags::CLIENTS;
    level.set_block(h, bloco(v), state, flags).unwrap_or(false)
}

pub fn is_raining(h: &dyn Host, e: Ent) -> bool {
    let Some(e) = e else { return false };
    let (Some(level), Some(p)) = (e.level(h), e.position(h)) else { return false };
    level.is_raining_at(h, bloco(p)).unwrap_or(false)
}

pub fn biome(h: &dyn Host, e: Ent) -> String {
    let Some(e) = e else { return String::new() };
    let (Some(level), Some(p)) = (e.level(h), e.position(h)) else { return String::new() };
    level.biome_at(h, bloco(p)).unwrap_or_default()
}

pub fn dimension(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.level(h))
        .and_then(|l| l.dimension().id(h).map(str::to_string))
        .unwrap_or_default()
}

/// Explosão no mob. `quebra`: destrói blocos (respeita a regra mobGriefing).
pub fn explode(h: &mut dyn ServerHost, e: Ent, raio: f64, quebra: bool, fogo: bool) {
    let Some(e) = e else { return };
    let (Some(level), Some(p)) = (e.level(&*h), e.position(&*h)) else { return };
    let modo = if quebra { mod_api::ExplosionInteraction::Mob } else { mod_api::ExplosionInteraction::None };
    let _ = level.explode(h, Some(e), p, raio.clamp(0.0, 16.0) as f32, fogo, modo, Default::default());
}

/// Faz nascer uma entidade (mob vanilla ou de mod) no ponto.
pub fn spawn(h: &mut dyn ServerHost, e: Ent, tipo: &str, p: Pt) -> Ent {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return None };
    let corpo = mod_api::SpawnBody::Living { reason: mod_api::SpawnReason::MobSummoned };
    level.spawn_entity(h, tipo, v, &mod_api::EntitySpawn::new(corpo))
}

pub fn pilha(h: &dyn Host, item: &str, quantidade: f64) -> Option<mod_api::ItemStack> {
    let id = mod_api::Identifier::parse(item).ok()?;
    let key = h.item_key(&id)?;
    let mut stack = mod_api::ItemStack::of(key);
    stack.set_count(quantidade.clamp(1.0, 99.0) as u32).ok()?;
    Some(stack)
}

/// Solta um item no chão, na posição do mob.
pub fn drop_item(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) {
    let Some(e) = e else { return };
    let (Some(level), Some(p), Some(stack)) = (e.level(&*h), e.position(&*h), pilha(&*h, item, quantidade)) else {
        return;
    };
    let _ = level.spawn_item(h, p[0], p[1] + 0.5, p[2], stack, 10);
}

/// Item na mão principal ("minecraft:air" se vazia).
pub fn held_item(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| h.living(e))
        .and_then(|l| l.with_hand_item(h, Hand::Main, |s| s.item()))
        .and_then(|k| k.id(h).map(str::to_string))
        .unwrap_or_else(|| "minecraft:air".to_string())
}

/// Põe um item na mão principal; "" ou "minecraft:air" esvazia.
pub fn set_held_item(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    let stack = if item.is_empty() || item == "minecraft:air" { None } else { pilha(&*h, item, quantidade) };
    if stack.is_none() && !(item.is_empty() || item == "minecraft:air") {
        return;
    }
    let _ = l.set_hand_item(h, Hand::Main, stack);
}

/// Passa o item da mão principal de `de` (com componentes) para a mão principal de `para`.
pub fn move_held_item(h: &mut dyn ServerHost, de: Ent, para: Ent) -> bool {
    let (Some(a), Some(b)) = (de.and_then(|e| h.living(e)), para.and_then(|e| h.living(e))) else { return false };
    if b.with_hand_item(&*h, Hand::Main, |_| ()).is_some() {
        return false;
    }
    let Some(stack) = a.with_hand_item(&*h, Hand::Main, |s| s.project()).flatten() else { return false };
    if !matches!(b.set_hand_item(h, Hand::Main, Some(stack)), Ok(true)) {
        return false;
    }
    let _ = a.set_hand_item(h, Hand::Main, None);
    true
}

/// Como `move_held_item`, para o inventário de um jogador (a mão, se estiver livre).
pub fn give_held_item(h: &mut dyn ServerHost, de: Ent, para: Ent) -> bool {
    if move_held_item(h, de, para) {
        return true;
    }
    let uuid = para.and_then(|e| e.uuid(h));
    let (Some(a), Some(p)) = (de.and_then(|e| h.living(e)), uuid.and_then(|u| h.player(u))) else { return false };
    let Some(stack) = a.with_hand_item(&*h, Hand::Main, |s| s.project()).flatten() else { return false };
    // tira do mob antes: um erro nunca duplica
    if !matches!(a.set_hand_item(h, Hand::Main, None), Ok(true)) {
        return false;
    }
    match p.give_stack(h, stack.clone()) {
        Ok(None) => true,
        Ok(Some(sobra)) => {
            let coube = sobra.count() < stack.count();
            let _ = a.set_hand_item(h, Hand::Main, Some(sobra));
            coube
        }
        Err(_) => {
            let _ = a.set_hand_item(h, Hand::Main, Some(stack));
            false
        }
    }
}

/// Quem clicou: o jogador da ação (Starling) ou, sem ele, o mais perto até 8 blocos.
pub fn quem_clicou(h: &dyn ServerHost, e: EntityRef) -> Ent {
    h.players().acting_player().map(|p| p.entity()).or_else(|| nearest(h, Some(e), "minecraft:player", 8.0))
}

/// Valor final do atributo (com modificadores), ex.: "minecraft:movement_speed".
pub fn attribute(h: &dyn Host, e: Ent, id: &str) -> f64 {
    e.and_then(|e| h.living(e)).and_then(|l| l.attribute_value(h, id)).unwrap_or(0.0)
}

/// Muda o valor base do atributo.
pub fn set_attribute(h: &mut dyn ServerHost, e: Ent, id: &str, valor: f64) -> bool {
    let Some(l) = e.and_then(|e| h.living(e)) else { return false };
    l.set_attribute_base(h, id, valor)
}

pub fn has_effect(h: &dyn Host, e: Ent, id: &str) -> bool {
    let (Some(l), Some(key)) = (e.and_then(|e| h.living(e)), effect_key(id)) else { return false };
    l.effect(h, key).is_some()
}

pub fn is_crouching(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_crouching(h)).unwrap_or(false)
}

/// Nome sobre a cabeça; "" tira o nome.
pub fn set_name(h: &mut dyn ServerHost, e: Ent, nome: &str) {
    let Some(e) = e else { return };
    let texto = if nome.is_empty() { None } else { Some(mod_api::Text::literal(nome)) };
    let _ = e.set_custom_name(h, texto);
    let _ = e.set_custom_name_visible(h, !nome.is_empty());
}

/// Mensagem no chat de um jogador (não faz nada em outros mobs).
pub fn tell(h: &mut dyn ServerHost, e: Ent, msg: &str) {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return };
    let _ = p.tell(h, mod_api::Text::literal(msg));
}

// ------------------------------------------------------------------ jogadores e itens na mão

/// Ticks do servidor desde que o mundo abriu (cooldowns de itens e funções, timers).
pub static TICK: AtomicU64 = AtomicU64::new(0); // devtools: processo

pub fn tick_server() {
    TICK.fetch_add(1, Ordering::Relaxed);
}

pub fn now() -> f64 {
    TICK.load(Ordering::Relaxed) as f64
}

pub fn jogador(h: &dyn Host, e: Ent) -> Option<mod_api::PlayerRef> {
    e.and_then(|e| h.living(e)).and_then(|l| l.player(h))
}

/// Põe o item no inventário do jogador; o que não couber cai no chão.
pub fn give(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) {
    let (Some(p), Some(stack)) = (jogador(&*h, e), pilha(&*h, item, quantidade)) else { return };
    if let Ok(Some(sobra)) = p.give_stack(h, stack)
        && let Some(e) = e
        && let (Some(level), Some(pos)) = (e.level(&*h), e.position(&*h))
    {
        let _ = level.spawn_item(h, pos[0], pos[1] + 0.5, pos[2], sobra, 0);
    }
}

/// Texto acima da barra de itens (só jogadores).
pub fn action_bar(h: &mut dyn ServerHost, e: Ent, msg: &str) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.action_bar(h, mod_api::Text::literal(msg));
    }
}

/// Para onde a entidade olha (vetor de comprimento 1).
pub fn look_dir(h: &dyn Host, e: Ent) -> V3 {
    e.and_then(|e| e.view_vector(h)).unwrap_or([0.0; 3])
}

/// Centro do bloco que a entidade olha, até `dist` blocos; sem bloco, o fim do alcance.
pub fn looking_at(h: &dyn Host, e: Ent, dist: f64) -> V3 {
    let Some(hit) = e.and_then(|e| e.pick(h, dist.clamp(0.0, 128.0), false)) else { return pos(h, e) };
    if hit.miss {
        hit.location
    } else {
        [hit.block[0] as f64 + 0.5, hit.block[1] as f64 + 0.5, hit.block[2] as f64 + 0.5]
    }
}

/// Roda um comando como esta entidade (`@s` e `~ ~ ~` são ela), nível 2, sem mensagens.
pub fn run_command(h: &mut dyn ServerHost, e: Ent, line: &str) -> bool {
    let Some(e) = e else { return false };
    e.run_command(h, line.trim_start_matches('/'), mod_api::PermissionLevel::Gamemasters, true)
}

/// Gasta itens da mão principal (mantém nome e encantamentos do que sobrar).
pub fn consume_held(h: &mut dyn ServerHost, e: Ent, quantidade: f64) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    let Some(stack) = l.with_hand_item(&*h, Hand::Main, |v| v.project()).flatten() else { return };
    let resto = stack.shrink(quantidade.max(1.0) as u32);
    let _ = l.set_hand_item(h, Hand::Main, resto);
}

/// Gasta durabilidade do item da mão principal (quebra no fim, como uma ferramenta).
pub fn damage_held(h: &mut dyn ServerHost, e: Ent, quanto: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.hurt_and_break(h, mod_api::EquipmentSlot::MainHand, quanto.max(1.0) as i32);
    }
}

/// Item na mão secundária ("minecraft:air" se vazia).
pub fn offhand_item(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| h.living(e))
        .and_then(|l| l.with_hand_item(h, Hand::Off, |s| s.item()))
        .and_then(|k| k.id(h).map(str::to_string))
        .unwrap_or_else(|| "minecraft:air".to_string())
}

/// Põe um item na mão secundária ("" ou "minecraft:air" esvazia).
pub fn set_offhand_item(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    let vazio = item.is_empty() || item == "minecraft:air";
    let stack = if vazio { None } else { pilha(&*h, item, quantidade) };
    if stack.is_none() && !vazio {
        return;
    }
    let _ = l.set_hand_item(h, Hand::Off, stack);
}

/// Gasta durabilidade do item da mão secundária (quebra no fim, como uma ferramenta).
pub fn damage_offhand(h: &mut dyn ServerHost, e: Ent, quanto: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.hurt_and_break(h, mod_api::EquipmentSlot::OffHand, quanto.max(1.0) as i32);
    }
}

/// O jogador está esperando o cooldown do item (a barra branca por cima do ícone)?
pub fn item_cooldown(h: &dyn Host, e: Ent, item: &str) -> bool {
    jogador(h, e).and_then(|p| p.has_item_cooldown(h, item)).unwrap_or(false)
}

/// Começa o cooldown do item para o jogador: ele aparece em todos os itens com esse id.
pub fn set_item_cooldown(h: &mut dyn ServerHost, e: Ent, item: &str, ticks: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_item_cooldown(h, item, ticks.clamp(0.0, 72000.0) as i32);
    }
}

// ------------------------------------------------------------------ inventário e dados no item

/// Quantos desse item o jogador tem no inventário (mãos, mochila e armadura).
pub fn count_item(h: &dyn Host, e: Ent, item: &str) -> f64 {
    let Some(p) = jogador(h, e) else { return 0.0 };
    p.with_inventory(h, |v| {
        v.iter()
            .filter(|(_, s)| s.item().id(h) == Some(item))
            .map(|(_, s)| s.count() as f64)
            .sum::<f64>()
    })
    .unwrap_or(0.0)
}

/// Tira `quantidade` desse item do inventário. Se o jogador não tem tudo, não tira nada.
pub fn take_item(h: &mut dyn ServerHost, e: Ent, item: &str, quantidade: f64) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    let mut falta = quantidade.max(1.0) as u32;
    let slots: Vec<(u32, mod_api::ItemStack)> = p
        .with_inventory(&*h, |v| {
            v.iter()
                .filter(|(_, s)| s.item().id(&*h) == Some(item))
                .filter_map(|(n, s)| s.project().map(|s| (n, s)))
                .collect()
        })
        .unwrap_or_default();
    if slots.iter().map(|(_, s)| s.count()).sum::<u32>() < falta {
        return false;
    }
    for (n, stack) in slots {
        if falta == 0 {
            break;
        }
        let tira = stack.count().min(falta);
        falta -= tira;
        let _ = p.set_inventory_slot(h, n, stack.shrink(tira));
    }
    true
}

/// Solta um item no chão, num ponto qualquer (ex.: o centro do bloco quebrado).
pub fn drop_at(h: &mut dyn ServerHost, e: Ent, p: Pt, item: &str, quantidade: f64) {
    let (Some(e), Some(v)) = (e, pt(&*h, p)) else { return };
    let (Some(level), Some(stack)) = (e.level(&*h), pilha(&*h, item, quantidade)) else { return };
    let _ = level.spawn_item(h, v[0], v[1], v[2], stack, 10);
}

pub fn mao(m: &str) -> Hand {
    if m == "off" { Hand::Off } else { Hand::Main }
}

/// Cópia do item da mão ("main" ou "off").
pub fn pilha_na_mao(h: &dyn Host, e: Ent, m: &str) -> Option<mod_api::ItemStack> {
    e.and_then(|e| h.living(e))?.with_hand_item(h, mao(m), |v| v.project()).flatten()
}

/// Onde o StarlingNative guarda os dados dos scripts: `minecraft:custom_data` -> "starlingnative".
const DADOS: &str = "starlingnative";

/// O `minecraft:custom_data` inteiro do item (vazio se não tem).
pub fn custom_data(stack: &mod_api::ItemStack) -> mod_api::Compound {
    let chave = mod_api::JavaString::from("minecraft:custom_data");
    match stack.components().and_then(|c| c.as_nbt().get(&chave)) {
        Some(mod_api::Tag::Compound(c)) => c.clone(),
        _ => mod_api::Compound::new(),
    }
}

/// Troca o `minecraft:custom_data` do item.
pub fn set_custom_data(stack: &mut mod_api::ItemStack, dados: mod_api::Compound) -> bool {
    let patch: mod_api::Compound =
        [(mod_api::JavaString::from("minecraft:custom_data"), mod_api::Tag::Compound(dados))].into_iter().collect();
    stack.apply_components(&patch).is_ok()
}

fn dado(h: &dyn Host, e: Ent, m: &str, chave: &str) -> Option<mod_api::Tag> {
    let stack = pilha_na_mao(h, e, m)?;
    match custom_data(&stack).get(&mod_api::JavaString::from(DADOS))? {
        mod_api::Tag::Compound(c) => c.get(&mod_api::JavaString::from(chave)).cloned(),
        _ => None,
    }
}

/// Texto guardado no item da mão ("" se não tem).
pub fn item_data(h: &dyn Host, e: Ent, m: &str, chave: &str) -> String {
    match dado(h, e, m, chave) {
        Some(mod_api::Tag::String(s)) => s.to_string_lossy(),
        _ => String::new(),
    }
}

/// Número guardado no item da mão (0 se não tem).
pub fn item_number(h: &dyn Host, e: Ent, m: &str, chave: &str) -> f64 {
    match dado(h, e, m, chave) {
        Some(mod_api::Tag::Double(bits)) => f64::from_bits(bits),
        _ => 0.0,
    }
}

fn guardar(h: &mut dyn ServerHost, e: Ent, m: &str, chave: &str, valor: mod_api::Tag) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    let Some(mut stack) = pilha_na_mao(&*h, e, m) else { return };
    let mut tudo = custom_data(&stack);
    let k = mod_api::JavaString::from(DADOS);
    let mut meus = match tudo.get(&k) {
        Some(mod_api::Tag::Compound(c)) => c.clone(),
        _ => mod_api::Compound::new(),
    };
    meus.insert(mod_api::JavaString::from(chave), valor);
    tudo.insert(k, mod_api::Tag::Compound(meus));
    if set_custom_data(&mut stack, tudo) {
        let _ = l.set_hand_item(h, mao(m), Some(stack));
    }
}

/// Guarda um texto no item da mão (fica no item, mesmo trocando de dono).
pub fn set_item_data(h: &mut dyn ServerHost, e: Ent, m: &str, chave: &str, valor: &str) {
    guardar(h, e, m, chave, mod_api::Tag::String(mod_api::JavaString::from(valor)));
}

/// Guarda um número no item da mão.
pub fn set_item_number(h: &mut dyn ServerHost, e: Ent, m: &str, chave: &str, valor: f64) {
    if valor.is_finite() {
        guardar(h, e, m, chave, mod_api::Tag::Double(valor.to_bits()));
    }
}

/// Troca o item da mão por outro mantendo quantidade, dados, nome e o resto dos componentes.
pub fn convert_item(h: &mut dyn ServerHost, e: Ent, m: &str, item: &str) -> bool {
    let Some(l) = e.and_then(|e| h.living(e)) else { return false };
    let Some(velho) = pilha_na_mao(&*h, e, m) else { return false };
    let Some(mut novo) = pilha(&*h, item, velho.count() as f64) else { return false };
    if let Some(c) = velho.components() {
        let _ = novo.apply_components(c.as_nbt());
    }
    l.set_hand_item(h, mao(m), Some(novo)).unwrap_or(false)
}

/// Quantos itens há na mão principal.
pub fn held_count(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| h.living(e))
        .and_then(|l| l.with_hand_item(h, Hand::Main, |v| v.count()))
        .unwrap_or(0) as f64
}

/// Id do item de uma pilha, para os hooks de item.
pub fn stack_id(h: &dyn Host, stack: &mod_api::ItemStack) -> String {
    stack.item().id(h).unwrap_or("").to_string()
}

// ------------------------------------------------------------------ efeitos

/// Nível do efeito na entidade (1 = nível I); 0 se ela não tem.
pub fn effect_level(h: &dyn Host, e: Ent, id: &str) -> f64 {
    let (Some(l), Some(key)) = (e.and_then(|e| h.living(e)), effect_key(id)) else { return 0.0 };
    l.effect(h, key).map_or(0.0, |a| f64::from(a.amplifier) + 1.0)
}

/// Ticks que faltam do efeito; 0 se ela não tem.
pub fn effect_time(h: &dyn Host, e: Ent, id: &str) -> f64 {
    let (Some(l), Some(key)) = (e.and_then(|e| h.living(e)), effect_key(id)) else { return 0.0 };
    l.effect(h, key).map_or(0.0, |a| f64::from(a.duration.max(0)))
}

pub fn clear_effects(h: &mut dyn ServerHost, e: Ent) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.remove_all_effects(h);
    }
}

/// Cor das partículas de um efeito nesta entidade (entidade, efeito) -> 0xRRGGBB.
pub static EFFECT_COLORS: Mutex<Vec<(u32, EffectKey, u32)>> = Mutex::new(Vec::new());

/// Troca a cor das partículas do efeito nesta entidade. Vale na próxima mudança dos efeitos
/// dela (chame antes de `add_effect`), como o jogo só recalcula as partículas nessa hora.
pub fn effect_color(e: Ent, id: &str, cor: u32) {
    let (Some(e), Some(key)) = (e, effect_key(id)) else { return };
    let mut v = EFFECT_COLORS.lock().unwrap_or_else(|p| p.into_inner());
    v.retain(|(i, k, _)| !(*i == e.id() && *k == key));
    if v.len() >= 4096 {
        v.remove(0);
    }
    v.push((e.id(), key, cor));
}

/// A cor escolhida por `effect_color`, para o hook `effect_particle_modification`.
pub fn effect_color_of(entity: u32, key: EffectKey) -> Option<u32> {
    let v = EFFECT_COLORS.lock().unwrap_or_else(|p| p.into_inner());
    v.iter().find(|(i, k, _)| *i == entity && *k == key).map(|(_, _, c)| *c)
}

/// Entidades com cada efeito que tem script (índice do script, id, nível).
pub static WITH_EFFECT: Mutex<Vec<(usize, u32, f64)>> = Mutex::new(Vec::new());

pub fn track_effect(script: usize, entity: u32, nivel: f64) {
    let mut v = WITH_EFFECT.lock().unwrap_or_else(|p| p.into_inner());
    match v.iter_mut().find(|(s, e, _)| *s == script && *e == entity) {
        Some(x) => x.2 = nivel,
        None => v.push((script, entity, nivel)),
    }
}

pub fn untrack_effect(script: usize, entity: u32) {
    WITH_EFFECT.lock().unwrap_or_else(|p| p.into_inner()).retain(|(s, e, _)| (*s, *e) != (script, entity));
}

/// Cópia das entidades com o efeito do script (o laço chama scripts que podem mexer na lista).
pub fn tracked_effect(script: usize) -> Vec<u32> {
    let v = WITH_EFFECT.lock().unwrap_or_else(|p| p.into_inner());
    v.iter().filter(|(s, _, _)| *s == script).map(|(_, e, _)| *e).collect()
}

/// O nível do efeito do script na entidade, para os hooks sem mundo.
pub fn tracked_level(script: usize, entity: u32) -> Option<f64> {
    let v = WITH_EFFECT.lock().unwrap_or_else(|p| p.into_inner());
    v.iter().find(|(s, e, _)| *s == script && *e == entity).map(|(_, _, n)| *n)
}

// ------------------------------------------------------------------ cama, modo de jogo, céu e blocos

pub fn is_sleeping(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.is_sleeping(h)).unwrap_or(false)
}

/// "survival", "creative", "adventure" ou "spectator"; "" se não é jogador.
pub fn gamemode(h: &dyn Host, e: Ent) -> String {
    match jogador(h, e).and_then(|p| p.game_mode(h)) {
        Some(mod_api::GameMode::Survival) => "survival",
        Some(mod_api::GameMode::Creative) => "creative",
        Some(mod_api::GameMode::Adventure) => "adventure",
        Some(mod_api::GameMode::Spectator) => "spectator",
        _ => "",
    }
    .to_string()
}

/// Propriedade do bloco no ponto ("facing" de uma cama: "north"...); "" se não tem.
pub fn block_property(h: &dyn Host, e: Ent, p: Pt, prop: &str) -> String {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return String::new() };
    level.block_property(h, bloco(v), prop).unwrap_or("").to_string()
}

/// O céu aparece daquele ponto (nada sólido em cima).
pub fn can_see_sky(h: &dyn Host, e: Ent, p: Pt) -> bool {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return false };
    level.can_see_sky(h, bloco(v)).unwrap_or(false)
}

/// Partículas num ponto qualquer do mundo da entidade.
pub fn particles_at(h: &mut dyn ServerHost, e: Ent, id: &str, p: Pt, count: f64, spread: V3) {
    let (Some(e), Some(spread)) = (e, finite(spread)) else { return };
    let (Some(key), Some(level), Some(at)) = (particle_key(id), e.level(&*h), pt(&*h, p)) else { return };
    let s = [spread[0].abs(), spread[1].abs(), spread[2].abs()];
    let _ = level.send_particles(h, &particle_options(id, key), None, at, s, 0.0, count.clamp(0.0, 1000.0) as i32);
}

/// Tempestade com raios no mundo da entidade.
pub fn is_thundering(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.level(h)).and_then(|l| l.is_thundering(h)).unwrap_or(false)
}

// ------------------------------------------------------------------ jogador, montaria, luz (12-11)

/// Nome como o jogo mostra: nome dado, nome do jogador ou o do tipo.
pub fn name(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.name(h)).unwrap_or_default()
}

/// Fome do jogador, 0 a 20 (0 se não é jogador).
pub fn food(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.food(h)).map(|f| f.level as f64).unwrap_or(0.0)
}

pub fn set_food(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_food_level(h, n.clamp(0.0, 20.0) as i32);
    }
}

/// Nível de experiência do jogador (0 se não é jogador).
pub fn xp_level(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.experience(h)).map(|x| x.level as f64).unwrap_or(0.0)
}

/// Dá pontos de experiência (negativo tira).
pub fn give_xp(h: &mut dyn ServerHost, e: Ent, pontos: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.give_experience_points(h, pontos.clamp(-1.0e6, 1.0e6) as i32);
    }
}

/// Ar que resta debaixo d'água, em ticks (300 = cheio).
pub fn air(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.air_supply(h)).unwrap_or(0) as f64
}

pub fn set_air(h: &mut dyn ServerHost, e: Ent, ticks: f64) {
    if let Some(e) = e {
        let _ = e.set_air_supply(h, ticks.clamp(-20.0, 1.0e6) as i32);
    }
}

pub fn is_sprinting(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_sprinting(h)).unwrap_or(false)
}

pub fn is_swimming(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_swimming(h)).unwrap_or(false)
}

pub fn is_baby(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.baby(h)).unwrap_or(false)
}

/// Vira filhote ou adulto; false se a espécie não tem filhote.
pub fn set_baby(h: &mut dyn ServerHost, e: Ent, baby: bool) -> bool {
    match e.and_then(|e| h.mob(e)) {
        Some(m) => m.set_baby(h, baby),
        None => false,
    }
}

/// Em que está montado (ou nil).
pub fn vehicle(h: &dyn Host, e: Ent) -> Ent {
    e.and_then(|e| e.vehicle(h))
}

/// Monta na entidade; true se montou.
pub fn ride(h: &mut dyn ServerHost, e: Ent, veiculo: Ent) -> bool {
    match (e, veiculo) {
        (Some(e), Some(v)) if e.id() != v.id() => e.start_riding(h, v, false).is_ok(),
        _ => false,
    }
}

pub fn dismount(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.stop_riding(h);
    }
}

fn luz(h: &dyn Host, e: Ent, p: Pt, camada: mod_api::LightLayer) -> f64 {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return 0.0 };
    level.brightness(h, camada, bloco(v)).unwrap_or(0) as f64
}

/// Luz de tochas e outros blocos no ponto, 0 a 15.
pub fn block_light(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    luz(h, e, p, mod_api::LightLayer::Block)
}

/// Luz do céu no ponto, 0 a 15 (não muda com a hora do dia).
pub fn sky_light(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    luz(h, e, p, mod_api::LightLayer::Sky)
}

/// Mensagem no chat de todos os jogadores do servidor.
pub fn broadcast(h: &mut dyn ServerHost, msg: &str) {
    for p in h.players().server_players() {
        let _ = p.tell(h, mod_api::Text::literal(msg));
    }
}

// ---- 2026-12-13: mais leituras e escritas de entidade

pub fn fall_distance(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.fall_distance(h)).unwrap_or(0.0)
}

pub fn under_water(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_under_water(h)).unwrap_or(false)
}

pub fn frozen_ticks(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.ticks_frozen(h)).unwrap_or(0) as f64
}

pub fn has_passengers(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_vehicle(h)).unwrap_or(false)
}

pub fn extinguish(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.extinguish_fire(h);
    }
}

pub fn set_silent(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_silent(h, on);
    }
}

pub fn set_invulnerable(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_invulnerable(h, on);
    }
}

pub fn set_frozen_ticks(h: &mut dyn ServerHost, e: Ent, ticks: f64) {
    if let Some(e) = e {
        let _ = e.set_ticks_frozen(h, ticks.clamp(0.0, 1.0e6) as i32);
    }
}

pub fn eject_passengers(h: &mut dyn ServerHost, e: Ent) {
    if let Some(e) = e {
        let _ = e.eject_passengers(h);
    }
}

pub fn set_xp_level(h: &mut dyn ServerHost, e: Ent, nivel: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_experience_levels(h, nivel.clamp(0.0, 1.0e6) as i32);
    }
}

// ---- 2026-12-13 (2ª leva): estado da entidade, rotação, absorção e mundo

pub fn is_invisible(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_invisible(h)).unwrap_or(false)
}

pub fn is_glowing(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.glowing(h)).unwrap_or(false)
}

pub fn is_silent(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_silent(h)).unwrap_or(false)
}

pub fn is_riding(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.is_passenger(h)).unwrap_or(false)
}

pub fn ticks_lived(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.tick_count(h)).unwrap_or(0) as f64
}

pub fn fire_ticks(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.fire_ticks(h)).unwrap_or(0) as f64
}

pub fn yaw(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.rotation(h)).map(|r| r[0] as f64).unwrap_or(0.0)
}

pub fn pitch(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.rotation(h)).map(|r| r[1] as f64).unwrap_or(0.0)
}

pub fn hit_wall(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.horizontal_collision(h)).unwrap_or(false)
}

pub fn absorption(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| h.living(e)).and_then(|l| l.absorption(h)).unwrap_or(0.0) as f64
}

pub fn is_blocking(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.is_blocking(h)).unwrap_or(false)
}

pub fn day(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.level(h)).and_then(|l| l.day_time(h)).map(|t| t.div_euclid(24000) as f64).unwrap_or(0.0)
}

pub fn difficulty(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| e.level(h)).and_then(|l| l.difficulty(h)).unwrap_or("").to_string()
}

pub fn selected_slot(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.selected_slot(h)).map(|s| s as f64 + 1.0).unwrap_or(0.0)
}

pub fn set_sprinting(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_sprinting(h, on);
    }
}

pub fn show_name(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_custom_name_visible(h, on);
    }
}

pub fn set_rotation(h: &mut dyn ServerHost, e: Ent, yaw: f64, pitch: f64) {
    if let Some(e) = e {
        if yaw.is_finite() && pitch.is_finite() {
            let _ = e.set_rotation(h, yaw.rem_euclid(360.0) as f32, pitch.clamp(-90.0, 90.0) as f32);
        }
    }
}

pub fn set_persistent(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(e) = e {
        let _ = e.set_persistent(h, on);
    }
}

pub fn set_absorption(h: &mut dyn ServerHost, e: Ent, pontos: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.set_absorption(h, pontos.clamp(0.0, 2048.0) as f32);
    }
}

/// Clima do mundo da entidade: "clear", "rain" ou "thunder" por `segundos`.
pub fn set_weather(h: &mut dyn ServerHost, e: Ent, tempo: &str, segundos: f64) {
    let Some(level) = e.and_then(|e| e.level(&*h)) else { return };
    let ticks = (segundos.clamp(1.0, 1.0e6) * 20.0) as i32;
    let _ = match tempo {
        "rain" => level.set_weather(h, 0, ticks, true, false),
        "thunder" => level.set_weather(h, 0, ticks, true, true),
        _ => level.set_weather(h, ticks, 0, false, false),
    };
}

// ---- 2026-12-17: filtros de tela (assets/shaders/ viram post effects do jogador)

/// Os efeitos ligados que são este filtro: ele mesmo ou uma das forças (`mod:nome/3`).
fn forcas_ligadas(h: &dyn mod_api::Host, p: mod_api::PlayerRef, filtro: &str) -> Vec<mod_api::Identifier> {
    let mut ligados = p.post_effects(h).unwrap_or_default();
    ligados.retain(|id| {
        let id = id.to_string();
        id.strip_prefix(filtro).is_some_and(|resto| resto.is_empty() || resto.starts_with('/'))
    });
    ligados
}

/// Deixa ligado só `novo` entre as forças do filtro (`None` = desliga). Sem mudança, não faz nada.
fn trocar_filtro(h: &mut dyn ServerHost, e: Ent, filtro: &str, novo: Option<String>) {
    let Some(p) = jogador(&*h, e) else { return };
    let novo = novo.and_then(|id| mod_api::Identifier::parse(&id).ok());
    let ligados = forcas_ligadas(&*h, p, filtro);
    let ja = novo.as_ref().is_some_and(|id| ligados.contains(id));
    for id in ligados {
        if Some(&id) != novo.as_ref() {
            let _ = p.remove_post_effect(h, &id);
        }
    }
    if let (Some(id), false) = (novo, ja) {
        let _ = p.add_post_effect(h, &id);
    }
}

pub fn add_post_effect(h: &mut dyn ServerHost, e: Ent, filtro: &str) {
    trocar_filtro(h, e, filtro, Some(filtro.to_string()));
}

pub fn remove_post_effect(h: &mut dyn ServerHost, e: Ent, filtro: &str) {
    trocar_filtro(h, e, filtro, None);
}

pub fn set_post_effect_strength(h: &mut dyn ServerHost, e: Ent, filtro: &str, niveis: i32, forca: f64) {
    // NaN vira 0 na conversão.
    let nivel = (forca.clamp(0.0, 1.0) * f64::from(niveis)).round() as i32;
    let novo = match nivel {
        0 => None,
        n if n == niveis => Some(filtro.to_string()),
        n => Some(format!("{filtro}/{n}")),
    };
    trocar_filtro(h, e, filtro, novo);
}

pub fn post_effect_strength(h: &dyn mod_api::Host, e: Ent, filtro: &str, niveis: i32) -> f64 {
    let Some(p) = jogador(h, e) else { return 0.0 };
    let Some(id) = forcas_ligadas(h, p, filtro).pop() else { return 0.0 };
    match id.to_string().rsplit_once('/') {
        Some((_, n)) => n.parse::<f64>().unwrap_or(0.0) / f64::from(niveis),
        None => 1.0,
    }
}

pub fn has_post_effect(h: &dyn mod_api::Host, e: Ent, filtro: &str) -> bool {
    jogador(h, e).is_some_and(|p| !forcas_ligadas(h, p, filtro).is_empty())
}

pub fn clear_post_effects(h: &mut dyn ServerHost, e: Ent) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.clear_post_effects(h);
    }
}

// ---- 2026-12-18: 47 APIs do upgrade (dados salvos, mundo, jogador, ser vivo)

/// Objetivo do placar do mod (criado na 1ª vez): guarda os números de world_number/entity_number,
/// que salvam com o mundo como os de `/scoreboard`.
fn placar(h: &mut dyn ServerHost, mod_id: &str) -> Option<mod_api::ObjectiveRef> {
    let nome = format!("sn.{mod_id}");
    if let Some(o) = h.objective(&nome) {
        return Some(o);
    }
    h.add_objective(&nome, "dummy", mod_api::Text::literal(mod_id), mod_api::ObjectiveRenderType::Integer).ok()
}

fn numero_inteiro(v: f64) -> i32 {
    if v.is_finite() { v.round().clamp(i32::MIN as f64, i32::MAX as f64) as i32 } else { 0 }
}

fn dono_mundo(chave: &str) -> mod_api::ScoreHolder {
    mod_api::ScoreHolder::Name(format!("#{chave}"))
}

pub fn world_number(h: &mut dyn ServerHost, mod_id: &str, chave: &str) -> f64 {
    placar(h, mod_id).and_then(|o| o.score(&*h, dono_mundo(chave))).unwrap_or(0) as f64
}

pub fn set_world_number(h: &mut dyn ServerHost, mod_id: &str, chave: &str, valor: f64) {
    if let Some(o) = placar(h, mod_id) {
        let _ = o.set_score(h, dono_mundo(chave), numero_inteiro(valor));
    }
}

pub fn add_world_number(h: &mut dyn ServerHost, mod_id: &str, chave: &str, quanto: f64) -> f64 {
    let Some(o) = placar(h, mod_id) else { return 0.0 };
    o.add_score(h, dono_mundo(chave), numero_inteiro(quanto)).unwrap_or(0) as f64
}

/// Os números de entidade usam um objetivo por chave (`sn.<mod>.<chave>`), porque o dono do
/// placar já é a própria entidade.
fn placar_chave(h: &mut dyn ServerHost, mod_id: &str, chave: &str) -> Option<mod_api::ObjectiveRef> {
    placar(h, &format!("{mod_id}.{chave}"))
}

pub fn entity_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, chave: &str) -> f64 {
    let Some(e) = e else { return 0.0 };
    placar_chave(h, mod_id, chave).and_then(|o| o.score(&*h, mod_api::ScoreHolder::Entity(e))).unwrap_or(0) as f64
}

pub fn set_entity_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, chave: &str, valor: f64) {
    let Some(e) = e else { return };
    if let Some(o) = placar_chave(h, mod_id, chave) {
        let _ = o.set_score(h, mod_api::ScoreHolder::Entity(e), numero_inteiro(valor));
    }
}

pub fn add_entity_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, chave: &str, quanto: f64) -> f64 {
    let Some(e) = e else { return 0.0 };
    let Some(o) = placar_chave(h, mod_id, chave) else { return 0.0 };
    o.add_score(h, mod_api::ScoreHolder::Entity(e), numero_inteiro(quanto)).unwrap_or(0) as f64
}

/// Textos do jogador ficam nos dados persistentes dele, dentro de `PlayerPersisted` (a única
/// parte que sobrevive à morte), em `starlingnative.<mod>.<chave>`.
const PERSISTE: &str = "PlayerPersisted";

fn persistidos(h: &dyn Host, p: mod_api::PlayerRef) -> mod_api::Compound {
    match p.persistent_data(h).and_then(|c| c.get(&mod_api::JavaString::from(PERSISTE))) {
        Some(mod_api::Tag::Compound(c)) => c.clone(),
        _ => mod_api::Compound::new(),
    }
}

pub fn player_text(h: &dyn Host, e: Ent, mod_id: &str, chave: &str) -> String {
    let Some(p) = jogador(h, e) else { return String::new() };
    match persistidos(h, p).get(&mod_api::JavaString::from(format!("starlingnative.{mod_id}.{chave}").as_str())) {
        Some(mod_api::Tag::String(s)) => s.to_string_lossy(),
        _ => String::new(),
    }
}

pub fn set_player_text(h: &mut dyn ServerHost, e: Ent, mod_id: &str, chave: &str, valor: &str) {
    let Some(p) = jogador(&*h, e) else { return };
    let mut tudo = persistidos(&*h, p);
    let k = mod_api::JavaString::from(format!("starlingnative.{mod_id}.{chave}").as_str());
    if valor.is_empty() {
        tudo.remove(&k);
    } else {
        tudo.insert(k, mod_api::Tag::String(mod_api::JavaString::from(valor)));
    }
    let _ = p.set_persistent_data_key(h, &mod_api::JavaString::from(PERSISTE), Some(&mod_api::Tag::Compound(tudo)));
}

// ---- mundo

pub fn game_time(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.level(h)).and_then(|l| l.game_time(h)).unwrap_or(0) as f64
}

/// Muda a hora do dia (0 a 24000) sem voltar o contador de dias.
pub fn set_time(h: &mut dyn ServerHost, e: Ent, hora: f64) {
    let Some(level) = e.and_then(|e| e.level(&*h)) else { return };
    if !hora.is_finite() {
        return;
    }
    let agora = level.day_time(&*h).unwrap_or(0);
    let dia = agora.div_euclid(24000);
    let _ = level.set_clock_time(h, dia * 24000 + (hora as i64).rem_euclid(24000));
}

pub fn strike_lightning(h: &mut dyn ServerHost, e: Ent, p: Pt, so_efeito: bool) {
    let (Some(level), Some(at)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return };
    let _ = level.strike_lightning(h, at, so_efeito);
}

/// Quebra o bloco como um jogador quebraria (som, partículas e drops se `soltar`).
pub fn break_block(h: &mut dyn ServerHost, e: Ent, p: Pt, soltar: bool) -> bool {
    let (Some(level), Some(at)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return false };
    level.destroy_block(h, bloco(at), soltar, None, e, false).is_ok()
}

pub fn sea_level(h: &dyn Host, e: Ent) -> f64 {
    e.and_then(|e| e.level(h)).and_then(|l| l.sea_level(h)).unwrap_or(63) as f64
}

pub fn is_hardcore(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| e.level(h)).and_then(|l| l.is_hardcore(h)).unwrap_or(false)
}

fn regra(h: &dyn Host, e: Ent, nome: &str) -> Option<mod_api::GameRuleValue> {
    e.and_then(|e| e.level(h))?.game_rule(h, nome).ok().flatten()
}

pub fn game_rule_on(h: &dyn Host, e: Ent, nome: &str) -> bool {
    match regra(h, e, nome) {
        Some(mod_api::GameRuleValue::Bool(b)) => b,
        Some(mod_api::GameRuleValue::Int(n)) => n != 0,
        _ => false,
    }
}

pub fn game_rule_number(h: &dyn Host, e: Ent, nome: &str) -> f64 {
    match regra(h, e, nome) {
        Some(mod_api::GameRuleValue::Int(n)) => n as f64,
        Some(mod_api::GameRuleValue::Bool(b)) => b as i32 as f64,
        _ => 0.0,
    }
}

/// Só deixa passar palavras simples (nomes de regra, ids, valores) para dentro de um comando.
fn palavra(s: &str) -> bool {
    !s.is_empty() && s.chars().all(|c| c.is_ascii_alphanumeric() || "_:.-/[]=,#".contains(c))
}

pub fn set_game_rule(h: &mut dyn ServerHost, e: Ent, nome: &str, valor: &str) -> bool {
    palavra(nome) && palavra(valor) && run_command(h, e, &format!("gamerule {nome} {valor}"))
}

/// Enche a caixa entre os dois pontos com o bloco (como /fill; até 32768 blocos).
pub fn fill_blocks(h: &mut dyn ServerHost, e: Ent, a: Pt, b: Pt, bloco_id: &str) -> bool {
    let (Some(a), Some(b)) = (pt(&*h, a), pt(&*h, b)) else { return false };
    if !palavra(bloco_id) {
        return false;
    }
    let (a, b) = (bloco(a), bloco(b));
    run_command(h, e, &format!("fill {} {} {} {} {} {} {bloco_id}", a[0], a[1], a[2], b[0], b[1], b[2]))
}

pub fn drop_xp(h: &mut dyn ServerHost, e: Ent, p: Pt, quantidade: f64) {
    let (Some(level), Some(at)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return };
    let n = quantidade.clamp(0.0, 100000.0) as u32;
    if n > 0 {
        let _ = level.award_experience(h, at[0], at[1], at[2], n);
    }
}

/// Chove neste ponto (false em deserto, neve ou sob teto).
pub fn is_raining_here(h: &dyn Host, e: Ent) -> bool {
    let (Some(level), Some(p)) = (e.and_then(|e| e.level(h)), e.and_then(|e| e.position(h))) else { return false };
    level.is_raining_at(h, bloco(p)).unwrap_or(false)
}

/// A primeira entidade na linha do olhar, até `dist` blocos (parede bloqueia).
pub fn looking_at_entity(h: &dyn Host, e: Ent, dist: f64) -> Ent {
    let me = e?;
    let level = me.level(h)?;
    let olho = me.eye_position(h)?;
    let dir = me.view_vector(h)?;
    let d = dist.clamp(0.0, 128.0);
    let fim = me.pick(h, d, false).map(|hit| hit.location).unwrap_or(v_add(olho, v_mul(dir, d)));
    let hit = level
        .ray_trace_nearest_entity(h, olho, fim, 0.3, Some(me), &mut |x| x.is_alive(h).unwrap_or(false))
        .ok()
        .flatten()?;
    Some(hit.entity)
}

// ---- jogador

/// Escapa um texto para dentro de um componente JSON de comando.
fn json_texto(s: &str) -> String {
    let mut out = String::from("{\"text\":\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            c if (c as u32) < 0x20 => {}
            c => out.push(c),
        }
    }
    out.push_str("\"}");
    out
}

/// Título grande no meio da tela do jogador (com subtítulo opcional); tempos em ticks.
pub fn show_title(h: &mut dyn ServerHost, e: Ent, titulo: &str, subtitulo: &str, ticks: f64) {
    if jogador(&*h, e).is_none() {
        return;
    }
    let fica = ticks.clamp(1.0, 72000.0) as i32;
    run_command(h, e, &format!("title @s times 10 {fica} 20"));
    if !subtitulo.is_empty() {
        run_command(h, e, &format!("title @s subtitle {}", json_texto(subtitulo)));
    }
    run_command(h, e, &format!("title @s title {}", json_texto(titulo)));
}

pub fn set_spawnpoint(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let Some(at) = pt(&*h, p) else { return false };
    if jogador(&*h, e).is_none() {
        return false;
    }
    let b = bloco(at);
    run_command(h, e, &format!("spawnpoint @s {} {} {}", b[0], b[1], b[2]))
}

/// Esvazia o inventário do jogador ("" = tudo; um id = só esse item).
pub fn clear_inventory(h: &mut dyn ServerHost, e: Ent, item: &str) -> bool {
    if jogador(&*h, e).is_none() || !(item.is_empty() || palavra(item)) {
        return false;
    }
    run_command(h, e, &format!("clear @s {item}").trim_end().to_string())
}

pub fn set_gamemode(h: &mut dyn ServerHost, e: Ent, modo: &str) {
    let Some(p) = jogador(&*h, e) else { return };
    let m = match modo {
        "creative" => mod_api::GameMode::Creative,
        "adventure" => mod_api::GameMode::Adventure,
        "spectator" => mod_api::GameMode::Spectator,
        _ => mod_api::GameMode::Survival,
    };
    let _ = p.set_game_mode(h, m);
}

pub fn is_creative(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.is_creative(h)).unwrap_or(false)
}

pub fn is_spectator(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.is_spectator(h)).unwrap_or(false)
}

pub fn saturation(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.food(h)).map(|f| f.saturation as f64).unwrap_or(0.0)
}

pub fn set_saturation(h: &mut dyn ServerHost, e: Ent, v: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_saturation(h, v.clamp(0.0, 20.0) as f32);
    }
}

pub fn add_exhaustion(h: &mut dyn ServerHost, e: Ent, v: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.add_exhaustion(h, v.clamp(0.0, 40.0) as f32);
    }
}

pub fn xp_total(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.experience(h)).map(|x| x.total as f64).unwrap_or(0.0)
}

pub fn is_flying(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).and_then(|p| p.abilities(h)).map(|a| a.flying).unwrap_or(false)
}

/// Deixa (ou não) o jogador voar como no criativo; desligar derruba quem estava voando.
pub fn set_can_fly(h: &mut dyn ServerHost, e: Ent, on: bool) {
    let Some(p) = jogador(&*h, e) else { return };
    let Some(mut a) = p.abilities(&*h) else { return };
    a.may_fly = on;
    if !on {
        a.flying = false;
    }
    let _ = p.set_abilities(h, a);
}

/// Troca o espaço escolhido da barra (1 a 9).
pub fn set_selected_slot(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(p) = jogador(&*h, e) {
        let _ = p.set_selected_slot(h, (n.clamp(1.0, 9.0) as usize) - 1);
    }
}

/// Item num espaço do inventário: 1-9 é a barra, 10-36 o resto ("minecraft:air" se vazio).
pub fn inventory_item(h: &dyn Host, e: Ent, n: f64) -> String {
    let alvo = n as i64 - 1;
    jogador(h, e)
        .and_then(|p| {
            p.with_inventory(h, |v| {
                v.iter().find(|(i, _)| *i as i64 == alvo).and_then(|(_, s)| s.item().id(h).map(str::to_string))
            })
        })
        .flatten()
        .unwrap_or_else(|| "minecraft:air".to_string())
}

pub fn nome_encaixe(slot: mod_api::EquipmentSlot) -> &'static str {
    match slot {
        mod_api::EquipmentSlot::MainHand => "main",
        mod_api::EquipmentSlot::OffHand => "off",
        mod_api::EquipmentSlot::Head => "head",
        mod_api::EquipmentSlot::Chest => "chest",
        mod_api::EquipmentSlot::Legs => "legs",
        mod_api::EquipmentSlot::Feet => "feet",
        mod_api::EquipmentSlot::Body => "body",
        mod_api::EquipmentSlot::Saddle => "saddle",
    }
}

pub fn encaixe(nome: &str) -> mod_api::EquipmentSlot {
    match nome {
        "head" => mod_api::EquipmentSlot::Head,
        "chest" => mod_api::EquipmentSlot::Chest,
        "legs" => mod_api::EquipmentSlot::Legs,
        "feet" => mod_api::EquipmentSlot::Feet,
        "off" => mod_api::EquipmentSlot::OffHand,
        _ => mod_api::EquipmentSlot::MainHand,
    }
}

/// O que a entidade veste ou segura nesse encaixe ("minecraft:air" se vazio).
pub fn equipment(h: &dyn Host, e: Ent, slot: &str) -> String {
    e.and_then(|e| h.living(e))
        .and_then(|l| l.with_equipment(h, encaixe(slot), |s| s.item()))
        .and_then(|k| k.id(h).map(str::to_string))
        .unwrap_or_else(|| "minecraft:air".to_string())
}

/// Veste ou põe na mão ("" ou "minecraft:air" esvazia o encaixe). Funciona em mobs e jogadores.
pub fn set_equipment(h: &mut dyn ServerHost, e: Ent, slot: &str, item: &str, quantidade: f64) {
    let Some(l) = e.and_then(|e| h.living(e)) else { return };
    let vazio = item.is_empty() || item == "minecraft:air";
    let stack = if vazio { None } else { pilha(&*h, item, quantidade) };
    if stack.is_none() && !vazio {
        return;
    }
    let _ = l.set_equipment(h, encaixe(slot), stack);
}

// ---- ser vivo e entidade

pub fn arrow_count(h: &mut dyn ServerHost, e: Ent) -> f64 {
    e.and_then(|e| h.living(e)).and_then(|l| l.arrow_count(h)).unwrap_or(0) as f64
}

pub fn set_arrow_count(h: &mut dyn ServerHost, e: Ent, n: f64) {
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.set_arrow_count(h, n.clamp(0.0, 1000.0) as i32);
    }
}

pub fn is_gliding(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.is_gliding(h)).unwrap_or(false)
}

pub fn is_climbing(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.is_climbing(h)).unwrap_or(false)
}

pub fn last_attacker(h: &dyn Host, e: Ent) -> Ent {
    e.and_then(|e| h.living(e)).and_then(|l| l.last_attacker(h))
}

/// Empurrão de golpe para longe do ponto (respeita a resistência a repulsão).
pub fn knockback(h: &mut dyn ServerHost, e: Ent, forca: f64, de: Pt) {
    let (Some(l), Some(eu), Some(origem)) = (e.and_then(|e| h.living(e)), e.and_then(|e| e.position(&*h)), pt(&*h, de))
    else {
        return;
    };
    // `LivingEntity.knockback(força, x, z)` empurra para o lado oposto de (x, z): a direção vai
    // de nós até a origem.
    let dir = [origem[0] - eu[0], origem[2] - eu[2]];
    if dir[0].abs() + dir[1].abs() < 1.0e-6 || !forca.is_finite() {
        return;
    }
    let _ = l.knockback(h, forca.clamp(0.0, 10.0), dir);
}

pub fn is_tamed(h: &dyn Host, e: Ent) -> bool {
    e.and_then(|e| h.living(e)).and_then(|l| l.is_tamed(h)).unwrap_or(false)
}

/// Dono (animal domado, flecha, projétil); nil se não tem.
pub fn owner(h: &dyn Host, e: Ent) -> Ent {
    e.and_then(|e| e.owner(h))
}

/// UUID no formato de sempre ("1234abcd-...").
pub fn uuid(h: &mut dyn ServerHost, e: Ent) -> String {
    let Some(u) = e.and_then(|e| e.uuid(h)) else { return String::new() };
    let s = format!("{u:032x}");
    format!("{}-{}-{}-{}-{}", &s[0..8], &s[8..12], &s[12..16], &s[16..20], &s[20..32])
}

pub fn set_no_ai(h: &mut dyn ServerHost, e: Ent, on: bool) {
    if let Some(m) = e.and_then(|e| h.mob(e)) {
        let _ = m.set_no_ai(h, on);
    }
}

// ---- 2026-12-18 (2ª parte): dados salvos em blocos (placar `sn.<mod>#blocks`, dono "#<chave>@<dim>/x,y,z")

fn lugar_do_bloco(h: &dyn Host, e: Ent, p: Pt) -> Option<String> {
    let level = e.and_then(|e| e.level(h))?;
    let b = bloco(pt(h, p)?);
    let dim = level.dimension().id(h)?.to_string();
    Some(format!("@{dim}/{},{},{}", b[0], b[1], b[2]))
}

fn dono_bloco(h: &dyn Host, e: Ent, p: Pt, chave: &str) -> Option<mod_api::ScoreHolder> {
    Some(mod_api::ScoreHolder::Name(format!("#{chave}{}", lugar_do_bloco(h, e, p)?)))
}

fn placar_blocos(h: &mut dyn ServerHost, mod_id: &str) -> Option<mod_api::ObjectiveRef> {
    placar(h, &format!("{mod_id}#blocks"))
}

pub fn block_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, p: Pt, chave: &str) -> f64 {
    let Some(dono) = dono_bloco(&*h, e, p, chave) else { return 0.0 };
    placar_blocos(h, mod_id).and_then(|o| o.score(&*h, dono)).unwrap_or(0) as f64
}

pub fn set_block_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, p: Pt, chave: &str, valor: f64) {
    let Some(dono) = dono_bloco(&*h, e, p, chave) else { return };
    if let Some(o) = placar_blocos(h, mod_id) {
        let _ = o.set_score(h, dono, numero_inteiro(valor));
    }
}

pub fn add_block_number(h: &mut dyn ServerHost, e: Ent, mod_id: &str, p: Pt, chave: &str, quanto: f64) -> f64 {
    let Some(dono) = dono_bloco(&*h, e, p, chave) else { return 0.0 };
    let Some(o) = placar_blocos(h, mod_id) else { return 0.0 };
    o.add_score(h, dono, numero_inteiro(quanto)).unwrap_or(0) as f64
}

/// Apaga todos os números guardados no bloco (use no on_break: os dados não somem sozinhos).
pub fn clear_block_data(h: &mut dyn ServerHost, e: Ent, mod_id: &str, p: Pt) {
    let Some(lugar) = lugar_do_bloco(&*h, e, p) else { return };
    let Some(o) = placar_blocos(h, mod_id) else { return };
    let mut donos: Vec<String> = Vec::new();
    let _ = o.visit_scores(&*h, &mut |s| {
        if s.holder.starts_with('#') && s.holder.ends_with(lugar.as_str()) {
            donos.push(s.holder.to_string());
        }
        core::ops::ControlFlow::Continue(())
    });
    for d in donos {
        let _ = o.reset_score(h, mod_api::ScoreHolder::Name(d));
    }
}

// ---- 2026-12-18: objetos das classes do Lua 5.4 Unbreakable

/// Um objeto de `class`: referência compartilhada, como uma tabela do Lua (`local b = a` aponta para
/// o mesmo objeto). Cada leitura ou escrita de campo trava só durante o acesso, então um método pode
/// chamar outro do mesmo objeto sem travar.
pub type Obj<T> = std::sync::Arc<Mutex<T>>;

pub fn obj_new<T>(v: T) -> Obj<T> {
    std::sync::Arc::new(Mutex::new(v))
}

pub fn obj_get<T, R>(o: &Obj<T>, f: impl FnOnce(&T) -> R) -> R {
    let g = o.lock().unwrap_or_else(|e| e.into_inner());
    f(&g)
}

pub fn obj_set<T>(o: &Obj<T>, f: impl FnOnce(&mut T)) {
    let mut g = o.lock().unwrap_or_else(|e| e.into_inner());
    f(&mut g)
}

// ------------------------------------------------------------------ listas

/// Uma lista do script: quem recebe a lista recebe a mesma, como no Lua. As posições começam em 1.
pub type Lista<T> = Obj<Vec<T>>;

pub fn lista<T>(v: Vec<T>) -> Lista<T> {
    obj_new(v)
}

pub fn lista_len<T>(l: &Lista<T>) -> f64 {
    obj_get(l, |v| v.len() as f64)
}

/// A posição do Lua (1 é o primeiro) como índice do Vec; None se não é um número inteiro positivo.
fn lista_pos(i: f64) -> Option<usize> {
    (i >= 1.0 && i.fract() == 0.0 && i < 1e9).then(|| i as usize - 1)
}

pub fn lista_opt<T: Clone>(l: &Lista<T>, i: f64) -> Option<T> {
    let i = lista_pos(i)?;
    obj_get(l, |v| v.get(i).cloned())
}

/// `lista[i]` usado como valor: sem o item, o valor padrão do tipo e um aviso no log.
pub fn lista_ler<T: Clone + Default>(l: &Lista<T>, i: f64, mod_id: &str, onde: &str) -> T {
    lista_opt(l, i).unwrap_or_else(|| {
        lista_aviso(mod_id, onde, "a lista não tem este item; veio o valor vazio do tipo");
        T::default()
    })
}

/// Um aviso por linha de script, para não encher o log a cada tick.
fn lista_aviso(mod_id: &str, onde: &str, texto: &str) {
    static VISTOS: Mutex<Vec<String>> = Mutex::new(Vec::new()); // devtools: processo (só evita repetir o aviso)
    if onde.is_empty() {
        return;
    }
    let mut g = VISTOS.lock().unwrap_or_else(|e| e.into_inner());
    if !g.iter().any(|x| x == onde) {
        g.push(onde.to_string());
        log(mod_id, &format!("{onde}: {texto}"));
    }
}

/// `lista[i] = valor`: troca um item, ou acrescenta quando `i` é a primeira posição livre.
pub fn lista_mudar<T>(l: &Lista<T>, i: f64, valor: T, mod_id: &str, onde: &str) {
    let mut fora = true;
    if let Some(i) = lista_pos(i) {
        obj_set(l, |v| {
            if i < v.len() {
                v[i] = valor;
                fora = false;
            } else if i == v.len() {
                v.push(valor);
                fora = false;
            }
        });
    }
    if fora {
        lista_aviso(mod_id, onde, "posição fora da lista; nada mudou");
    }
}

/// `table.insert`: no fim, ou empurrando os itens a partir da posição.
pub fn lista_por<T>(l: &Lista<T>, i: Option<f64>, valor: T, mod_id: &str, onde: &str) {
    let mut fora = false;
    obj_set(l, |v| match i.map(lista_pos) {
        None => v.push(valor),
        Some(Some(i)) if i <= v.len() => v.insert(i, valor),
        _ => fora = true,
    });
    if fora {
        lista_aviso(mod_id, onde, "posição fora da lista; nada mudou");
    }
}

/// `table.remove`: tira o último, ou o da posição, e devolve.
pub fn lista_tirar_opt<T>(l: &Lista<T>, i: Option<f64>) -> Option<T> {
    let mut saiu = None;
    obj_set(l, |v| {
        saiu = match i.map(lista_pos) {
            None => v.pop(),
            Some(Some(i)) if i < v.len() => Some(v.remove(i)),
            _ => None,
        }
    });
    saiu
}

pub fn lista_tirar<T: Default>(saiu: Option<T>, mod_id: &str, onde: &str) -> T {
    saiu.unwrap_or_else(|| {
        lista_aviso(mod_id, onde, "a lista não tem este item; veio o valor vazio do tipo");
        T::default()
    })
}

pub fn lista_ordenar<T>(l: &Lista<T>, ordem: impl FnMut(&T, &T) -> std::cmp::Ordering) {
    obj_set(l, |v| v.sort_by(ordem));
}

pub fn lista_juntar<T>(l: &Lista<T>, sep: &str, texto: impl Fn(&T) -> String) -> String {
    obj_get(l, |v| v.iter().map(texto).collect::<Vec<_>>().join(sep))
}

// Métodos com função (`lista:map(f)`...): `f` recebe o item e a posição. Trabalham numa cópia, porque a
// função pode mexer na própria lista.

fn lista_itens<T: Clone>(l: &Lista<T>) -> impl Iterator<Item = (T, f64)> {
    obj_get(l, |v| v.clone()).into_iter().zip(1_u32..).map(|(x, i)| (x, f64::from(i)))
}

pub fn lista_map<T: Clone, R>(l: &Lista<T>, mut f: impl FnMut(T, f64) -> R) -> Lista<R> {
    lista(lista_itens(l).map(|(x, i)| f(x, i)).collect())
}

pub fn lista_filtrar<T: Clone>(l: &Lista<T>, mut f: impl FnMut(T, f64) -> bool) -> Lista<T> {
    lista(lista_itens(l).filter(|(x, i)| f(x.clone(), *i)).map(|(x, _)| x).collect())
}

pub fn lista_reduzir<T: Clone, A>(l: &Lista<T>, inicial: A, mut f: impl FnMut(A, T, f64) -> A) -> A {
    lista_itens(l).fold(inicial, |a, (x, i)| f(a, x, i))
}

pub fn lista_achar<T: Clone>(l: &Lista<T>, mut f: impl FnMut(T, f64) -> bool) -> Option<T> {
    lista_itens(l).find(|(x, i)| f(x.clone(), *i)).map(|(x, _)| x)
}

pub fn lista_algum<T: Clone>(l: &Lista<T>, mut f: impl FnMut(T, f64) -> bool) -> bool {
    lista_itens(l).any(|(x, i)| f(x, i))
}

pub fn lista_todos<T: Clone>(l: &Lista<T>, mut f: impl FnMut(T, f64) -> bool) -> bool {
    lista_itens(l).all(|(x, i)| f(x, i))
}

/// `lista:sort_by(f)`: `f` roda uma vez por item; itens com o mesmo valor ficam na ordem em que estavam.
pub fn lista_por_chave<T: Clone, K>(
    l: &Lista<T>,
    mut f: impl FnMut(T, f64) -> K,
    ordem: impl Fn(&K, &K) -> std::cmp::Ordering,
) -> Lista<T> {
    let mut v: Vec<(K, T)> = lista_itens(l).map(|(x, i)| (f(x.clone(), i), x)).collect();
    v.sort_by(|a, b| ordem(&a.0, &b.0));
    lista(v.into_iter().map(|(_, x)| x).collect())
}

pub fn lista_posicao<T>(l: &Lista<T>, valor: &T, igual: impl Fn(&T, &T) -> bool) -> f64 {
    obj_get(l, |v| v.iter().position(|x| igual(x, valor)).map_or(0.0, |i| (i + 1) as f64))
}

/// `lista:sub(i, j)`: as posições valem como em `texto:sub(i, j)`.
pub fn lista_pedaco<T: Clone>(l: &Lista<T>, i: f64, j: f64) -> Lista<T> {
    lista(obj_get(l, |v| {
        let (a, b) = (s_idx(i, v.len(), false), s_idx(j, v.len(), true));
        if a > b { Vec::new() } else { v[a - 1..b].to_vec() }
    }))
}

pub fn lista_copiar<T: Clone>(l: &Lista<T>) -> Lista<T> {
    lista(obj_get(l, |v| v.clone()))
}

pub fn lista_inverter<T: Clone>(l: &Lista<T>) -> Lista<T> {
    lista(obj_get(l, |v| v.iter().rev().cloned().collect()))
}

pub fn lista_embaralhar<T: Clone>(l: &Lista<T>) -> Lista<T> {
    let mut v = obj_get(l, |v| v.clone());
    for i in (1..v.len()).rev() {
        v.swap(i, rand_int(0.0, i as f64) as usize);
    }
    lista(v)
}

pub fn lista_sortear<T: Clone>(l: &Lista<T>) -> Option<T> {
    lista_opt(l, rand_int(1.0, lista_len(l)))
}

pub fn lista_soma(l: &Lista<f64>) -> f64 {
    obj_get(l, |v| v.iter().fold(0.0, |a, x| a + x))
}

/// `lista:min()` e `lista:max()`.
pub fn lista_extremo(l: &Lista<f64>, qual: fn(f64, f64) -> f64) -> Option<f64> {
    obj_get(l, |v| v.iter().copied().reduce(qual))
}

/// Placar lateral só deste jogador (linhas separadas por "\n", até 15).
pub fn set_sidebar(h: &mut dyn ServerHost, e: Ent, titulo: &str, linhas: &str) {
    let Some(p) = jogador(&*h, e) else { return };
    let linhas = linhas
        .split('\n')
        .take(15)
        .map(|l| mod_api::SidebarLine { text: mod_api::Text::literal(l.chars().take(64).collect::<String>()), value: None })
        .collect();
    let placar = mod_api::Sidebar { title: mod_api::Text::literal(titulo.chars().take(64).collect::<String>()), lines: linhas };
    let _ = p.set_sidebar(h, Some(placar));
}

pub fn clear_sidebar(h: &mut dyn ServerHost, e: Ent) {
    let Some(p) = jogador(&*h, e) else { return };
    let _ = p.set_sidebar(h, None);
}

// ---- 1.3.0: blocos, redstone, item da mão e posição ----

/// Muda uma propriedade do bloco no ponto (ex.: "open" de uma porta para "true"); true se mudou.
pub fn set_block_property(h: &mut dyn ServerHost, e: Ent, p: Pt, prop: &str, valor: &str) -> bool {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return false };
    let q = bloco(v);
    // Troca o valor no texto do estado ("minecraft:oak_door[facing=north,open=false]") e lê de volta.
    let Some(texto) = level.block_state(&*h, q).and_then(|s| h.block_state_string(s)) else { return false };
    let Some((id, resto)) = texto.split_once('[') else { return false };
    let mut achou = false;
    let props: Vec<String> = resto.trim_end_matches(']').split(',').map(|kv| match kv.split_once('=') {
        Some((k, _)) if k == prop => { achou = true; format!("{k}={valor}") }
        _ => kv.to_string(),
    }).collect();
    let Some(novo) = achou.then(|| h.block_state_id(&format!("{id}[{}]", props.join(",")))).flatten() else { return false };
    let flags = mod_api::BlockUpdateFlags::NEIGHBORS | mod_api::BlockUpdateFlags::CLIENTS;
    level.set_block(h, q, novo, flags).unwrap_or(false)
}

const LADOS: [&str; 4] = ["south", "west", "north", "east"];

/// Gira o bloco 90° no sentido horário (só blocos com "facing" na horizontal); true se girou.
pub fn rotate_block(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let atual = block_property(&*h, e, p, "facing");
    let Some(i) = LADOS.iter().position(|l| *l == atual) else { return false };
    set_block_property(h, e, p, "facing", LADOS[(i + 1) % 4])
}

/// Para que lado a entidade olha: "north", "south", "east" ou "west".
pub fn facing(h: &dyn Host, e: Ent) -> String {
    let Some(yaw) = e.and_then(|e| e.rotation(h)).map(|r| r[0]) else { return String::new() };
    LADOS[((yaw / 90.0 + 0.5).floor() as i32).rem_euclid(4) as usize].to_string()
}

/// O bloco no ponto recebe sinal de redstone de algum vizinho.
pub fn is_powered(h: &dyn Host, e: Ent, p: Pt) -> bool {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return false };
    level.has_neighbor_signal(h, bloco(v))
}

/// Força do sinal de redstone mais forte que chega ao ponto (0 a 15).
pub fn redstone_power(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return 0.0 };
    level.best_neighbor_signal(h, bloco(v)).unwrap_or(0) as f64
}

/// O ponto está vazio (ar, ar de caverna ou do vazio).
pub fn is_air(h: &dyn Host, e: Ent, p: Pt) -> bool {
    matches!(block_at(h, e, p).as_str(), "minecraft:air" | "minecraft:cave_air" | "minecraft:void_air")
}

/// Toca um som num ponto do mundo (quem está perto ouve).
pub fn play_sound_at(h: &mut dyn ServerHost, e: Ent, p: Pt, som: &str, volume: f64, pitch: f64) {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return };
    let _ = level.play_sound(h, som, v, mod_api::SoundSource::Blocks, volume as f32, pitch as f32, None);
}

/// Faz o bloco do ponto cair como areia (vira um bloco caindo); true se caiu.
pub fn fall_block(h: &mut dyn ServerHost, e: Ent, p: Pt) -> bool {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(&*h)), pt(&*h, p)) else { return false };
    let q = bloco(v);
    let (Some(estado), Some(ar)) = (level.block_state(&*h, q), h.block_state_id("minecraft:air")) else { return false };
    if block_at(&*h, e, p) == "minecraft:air" {
        return false;
    }
    let flags = mod_api::BlockUpdateFlags::NEIGHBORS | mod_api::BlockUpdateFlags::CLIENTS;
    if !level.set_block(h, q, ar, flags).unwrap_or(false) {
        return false;
    }
    let base = [q[0] as f64 + 0.5, q[1] as f64, q[2] as f64 + 0.5];
    level.spawn_falling_block(h, estado, base, [0.0, 0.0, 0.0], mod_api::Falling::default()).ok().flatten().is_some()
}

/// Luz no ponto (0 a 15): a maior entre a luz de blocos e a do céu, sem contar a hora do dia.
pub fn light_level(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    luz(h, e, p, mod_api::LightLayer::Block).max(luz(h, e, p, mod_api::LightLayer::Sky))
}

/// Quanto o item da mão principal já se gastou (0 = novo).
pub fn held_damage(h: &dyn Host, e: Ent) -> f64 {
    pilha_na_mao(h, e, "main").map(|s| s.damage() as f64).unwrap_or(0.0)
}

/// Durabilidade total do item da mão principal (0 se ele não gasta).
pub fn held_max_damage(h: &dyn Host, e: Ent) -> f64 {
    pilha_na_mao(h, e, "main").and_then(|s| h.max_damage(s.item())).map(|d| d as f64).unwrap_or(0.0)
}

fn texto_simples(t: &mod_api::Text) -> String {
    let mut s = match &t.content {
        mod_api::text::TextContent::Literal(l) => l.clone(),
        _ => String::new(),
    };
    for filho in &t.children {
        s.push_str(&texto_simples(filho));
    }
    s
}

/// Nome dado ao item da mão principal (numa bigorna ou por :set_held_name); "" se não tem.
pub fn held_name(h: &dyn Host, e: Ent) -> String {
    pilha_na_mao(h, e, "main").and_then(|s| s.custom_name(h).ok().flatten()).map(|t| texto_simples(&t)).unwrap_or_default()
}

/// Dá um nome ao item da mão principal ("" tira o nome).
pub fn set_held_name(h: &mut dyn ServerHost, e: Ent, nome: &str) {
    let (Some(l), Some(mut stack)) = (e.and_then(|e| h.living(e)), pilha_na_mao(&*h, e, "main")) else { return };
    let texto = (!nome.is_empty()).then(|| mod_api::Text::literal(nome));
    if stack.set_custom_name(&*h, texto.as_ref()).is_ok() {
        let _ = l.set_hand_item(h, mao("main"), Some(stack));
    }
}

/// Conserta o item da mão principal em `quanto` pontos de durabilidade.
pub fn repair_held(h: &mut dyn ServerHost, e: Ent, quanto: f64) {
    let (Some(l), Some(mut stack)) = (e.and_then(|e| h.living(e)), pilha_na_mao(&*h, e, "main")) else { return };
    let gasto = stack.damage();
    if gasto == 0 {
        return;
    }
    stack.set_damage(gasto.saturating_sub(quanto.max(0.0) as u32));
    let _ = l.set_hand_item(h, mao("main"), Some(stack));
}

/// Distância da entidade até um ponto.
pub fn distance_to(h: &dyn Host, e: Ent, p: Pt) -> f64 {
    let (Some(a), Some(b)) = (e.and_then(|e| e.position(h)), pt(h, p)) else { return 0.0 };
    ((a[0] - b[0]).powi(2) + (a[1] - b[1]).powi(2) + (a[2] - b[2]).powi(2)).sqrt()
}

/// Bioma de um ponto do mundo, ex.: "minecraft:desert".
pub fn biome_at(h: &dyn Host, e: Ent, p: Pt) -> String {
    let (Some(level), Some(v)) = (e.and_then(|e| e.level(h)), pt(h, p)) else { return String::new() };
    level.biome_at(h, bloco(v)).unwrap_or_default()
}

/// Quanto da barra de experiência está cheia (0 a 1).
pub fn xp_progress(h: &dyn Host, e: Ent) -> f64 {
    jogador(h, e).and_then(|p| p.experience(h)).map(|x| x.progress as f64).unwrap_or(0.0)
}

/// Está andando (velocidade na horizontal maior que um passo lento).
pub fn is_moving(h: &dyn Host, e: Ent) -> bool {
    let Some(v) = e.and_then(|e| e.delta_movement(h)) else { return false };
    v[0] * v[0] + v[2] * v[2] > 0.0001
}
