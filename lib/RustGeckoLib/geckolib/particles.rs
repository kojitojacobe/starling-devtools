//! Partículas de animação (0.3.5).
//!
//! Duas partes, que funcionam juntas ou separadas:
//!
//! 1. **Efeitos de keyframe**: o Blockbench grava `particle_effects` na animação (efeito +
//!    localizador). Registre o efeito com [`register_effect`] e a biblioteca solta as partículas
//!    sozinha, no localizador do osso, já animado, no tick certo. Antes da 0.3.5 esses
//!    keyframes só chegavam ao `on_keyframe` do controlador.
//! 2. **Partículas animadas**: um tipo de partícula próprio com tamanho, cor, giro e quadro do
//!    sprite mudando ao longo da vida ([`ParticleAnimation`], [`register_animated`]), sem
//!    escrever um `ParticleProvider` à mão.
//!
//! ```ignore
//! // Hooks::register (os dois lados)
//! let faisca = geckolib::particles::register_animated(registrar, "mymod:faisca",
//!     ParticleAnimation::new()
//!         .lifetime(10, 16)
//!         .size(0.12, 0.0)                       // encolhe até sumir
//!         .colors(&[(0.0, [1.0, 0.9, 0.4, 1.0]), (1.0, [1.0, 0.2, 0.0, 0.0])])
//!         .gravity(0.4)
//!         .spin(-12.0, 12.0));
//! geckolib::particles::register_effect("faisca",
//!     ParticleEffect::new(faisca.options(())).count(6).spread([0.05; 3]).velocity_spread([0.08; 3]));
//!
//! // Hooks::register_particle_providers (cliente)
//! geckolib::particles::register_providers(event);
//! ```
//! A textura vem de `assets/mymod/particles/faisca.json` (a lista de sprites, como no vanilla).
//!
//! Lado: tudo que solta partícula roda no cliente. As posições de localizador consideram a
//! pose animada, o giro do corpo e a escala da entidade; não consideram o tombo da morte nem a
//! pose de dormir (aí a partícula sai do osso como se a entidade estivesse de pé).

use super::animation::Easing;
use super::animator::Pose;
use super::geo::{GeoModel, rotate_about_pivot};
use mod_api::{
    ClientHost, CustomParticle, ParticleFacing, ParticleLevelView, ParticleMapCodec, ParticleOptions, ParticleProvider,
    ParticleSpawn, ParticleSpriteSet, ParticleStreamCodec, ParticleTickView, ParticleType, Registrar,
};
use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::sync::{Arc, Mutex, RwLock};

// ------------------------------------------------------------------ efeitos de keyframe

/// O que soltar quando um keyframe de partícula com esse nome dispara.
#[derive(Clone, Debug)]
pub struct ParticleEffect {
    pub options: ParticleOptions,
    /// Quantas partículas por disparo (no máximo 256).
    pub count: u32,
    /// Espalhamento da posição em blocos: ± o valor em cada eixo.
    pub spread: [f64; 3],
    /// Velocidade inicial (blocos por tick).
    pub velocity: [f64; 3],
    /// Variação aleatória da velocidade, ± em cada eixo.
    pub velocity_spread: [f64; 3],
}

impl ParticleEffect {
    /// `options`: `ParticleOptions::simple(chave)` para uma partícula do vanilla ou de sprite,
    /// ou `tipo.options(())` para uma [`register_animated`].
    pub fn new(options: ParticleOptions) -> Self {
        Self { options, count: 1, spread: [0.0; 3], velocity: [0.0; 3], velocity_spread: [0.0; 3] }
    }
    pub fn count(mut self, n: u32) -> Self {
        self.count = n.min(256);
        self
    }
    pub fn spread(mut self, blocks: [f64; 3]) -> Self {
        self.spread = blocks;
        self
    }
    pub fn velocity(mut self, v: [f64; 3]) -> Self {
        self.velocity = v;
        self
    }
    pub fn velocity_spread(mut self, v: [f64; 3]) -> Self {
        self.velocity_spread = v;
        self
    }
}

static EFFECTS: RwLock<Option<HashMap<String, ParticleEffect>>> = RwLock::new(None);
/// Pedidos esperando o próximo `client_tick` (onde há um host para soltar).
static QUEUE: Mutex<Vec<(ParticleEffect, [f64; 3])>> = Mutex::new(Vec::new());
const QUEUE_MAX: usize = 512;

/// Liga o nome de efeito usado no Blockbench (`effect` do keyframe de partícula) a um
/// [`ParticleEffect`]. Pode ter namespace (`mymod:faisca`) ou não (`faisca`); um keyframe sem
/// namespace também acha o efeito registrado como `<namespace do modelo>:faisca`.
pub fn register_effect(name: &str, effect: ParticleEffect) {
    let mut g = EFFECTS.write().unwrap_or_else(|p| p.into_inner());
    g.get_or_insert_with(HashMap::new).insert(name.to_string(), effect);
}

fn find(effect: &str, namespace: &str) -> Option<ParticleEffect> {
    let g = EFFECTS.read().unwrap_or_else(|p| p.into_inner());
    let map = g.as_ref()?;
    if let Some(e) = map.get(effect) {
        return Some(e.clone());
    }
    if !effect.contains(':') {
        return map.get(&format!("{namespace}:{effect}")).cloned();
    }
    effect.split_once(':').and_then(|(_, rest)| map.get(rest).cloned())
}

/// Solta o efeito `effect` em `at` (no próximo tick do cliente). Para usar fora das
/// animações. Sem namespace, `faisca` também acha `<qualquer mod>:faisca`. Devolve falso se o
/// efeito não foi registrado.
pub fn emit(effect: &str, at: [f64; 3]) -> bool {
    let found = find(effect, "").or_else(|| {
        if effect.contains(':') {
            return None;
        }
        let g = EFFECTS.read().unwrap_or_else(|p| p.into_inner());
        g.as_ref()?.iter().find(|(k, _)| k.split_once(':').is_some_and(|(_, n)| n == effect)).map(|(_, e)| e.clone())
    });
    match found {
        Some(e) => {
            push(e, at);
            true
        }
        None => false,
    }
}

fn push(effect: ParticleEffect, at: [f64; 3]) {
    let mut q = QUEUE.lock().unwrap_or_else(|p| p.into_inner());
    if q.len() < QUEUE_MAX {
        q.push((effect, at));
    }
}

/// Um keyframe de partícula disparou (os renderizadores chamam).
pub(crate) fn queue_event(effect: &str, namespace: &str, at: [f64; 3]) {
    if let Some(e) = find(effect, namespace) {
        push(e, at);
    }
}

static SEED: AtomicU64 = AtomicU64::new(0x9E37_79B9_7F4A_7C15);

/// Número de -1 a 1 (xorshift; só para espalhar partículas).
fn noise() -> f64 {
    let mut x = SEED.load(Relaxed);
    x ^= x << 13;
    x ^= x >> 7;
    x ^= x << 17;
    SEED.store(x, Relaxed);
    (x >> 11) as f64 / (1u64 << 53) as f64 * 2.0 - 1.0
}

/// Solta as partículas pedidas (chamado por [`super::client_tick`]).
pub(crate) fn spawn_pending(host: &mut dyn ClientHost) {
    let list = std::mem::take(&mut *QUEUE.lock().unwrap_or_else(|p| p.into_inner()));
    if host.local_player().is_none() {
        return; // fora do mundo: descarta (não solta na próxima partida)
    }
    for (e, at) in list {
        for _ in 0..e.count.min(256) {
            let pos = [0usize, 1, 2].map(|i| at[i] + e.spread[i] * noise());
            let vel = [0usize, 1, 2].map(|i| e.velocity[i] + e.velocity_spread[i] * noise());
            if host.add_particle(&e.options, pos, vel) {
                super::stats::particle();
            }
        }
    }
}

// ------------------------------------------------------------------ localizadores

/// Ponto `local` (blocos, espaço do modelo) do osso `bone`, levado pela pose animada até o
/// espaço do modelo inteiro: o mesmo caminho que o desenho faz (posição, pivô, rotação Z/Y/X,
/// escala), osso por osso até a raiz.
pub fn bone_point(model: &GeoModel, pose: &Pose, bone: usize, local: [f32; 3]) -> [f32; 3] {
    let mut p = local;
    let mut at = Some(bone);
    while let Some(i) = at {
        let b = &model.bones[i];
        let bp = pose.bones.get(i).copied().unwrap_or_else(|| super::animator::BonePose::rest(b.rotation));
        let pivot = b.pivot.map(|v| v / 16.0);
        if bp.scale != [1.0; 3] {
            p = [0usize, 1, 2].map(|k| pivot[k] + (p[k] - pivot[k]) * bp.scale[k]);
        }
        if bp.rot != [0.0; 3] {
            p = rotate_about_pivot(p, bp.rot, pivot);
        }
        p = [p[0] - bp.pos[0] / 16.0, p[1] + bp.pos[1] / 16.0, p[2] + bp.pos[2] / 16.0];
        at = b.parent;
    }
    p
}

/// Onde fica o localizador `name` (ou, sem localizador com esse nome, o pivô do osso `name`)
/// no espaço do modelo, em blocos. `None` se não achar nenhum dos dois.
pub fn locator_point(model: &GeoModel, pose: &Pose, name: &str) -> Option<[f32; 3]> {
    if name.is_empty() {
        return None;
    }
    for (i, b) in model.bones.iter().enumerate() {
        if let Some((_, at)) = b.locators.iter().find(|(n, _)| n == name) {
            // localizador: pixels do Bedrock, com o X espelhado como o resto do modelo
            return Some(bone_point(model, pose, i, [-at[0] / 16.0, at[1] / 16.0, at[2] / 16.0]));
        }
    }
    let i = model.bone(name)?;
    Some(bone_point(model, pose, i, model.bones[i].pivot.map(|v| v / 16.0)))
}

/// Do espaço do modelo para o mundo: escala, giro em Y (`degrees`, o `rotate_about` do
/// desenho) e a posição.
pub fn to_world(point: [f32; 3], scale: [f32; 3], y_degrees: f32, origin: [f64; 3]) -> [f64; 3] {
    let v = [0usize, 1, 2].map(|i| f64::from(point[i] * scale[i]));
    let (s, c) = f64::from(y_degrees).to_radians().sin_cos();
    [origin[0] + v[0] * c + v[2] * s, origin[1] + v[1], origin[2] - v[0] * s + v[2] * c]
}

// ------------------------------------------------------------------ partículas animadas

/// Como o quadro do sprite muda.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum SpriteMode {
    /// Do primeiro ao último ao longo da vida (o `setSpriteFromAge` do vanilla).
    Age,
    /// Em laço, um quadro a cada `ticks_per_frame`.
    Loop { ticks_per_frame: u32 },
    /// Um quadro sorteado ao nascer.
    Random,
    /// Sempre o mesmo quadro.
    Fixed(usize),
}

/// A vida de uma partícula animada: tudo que muda do nascimento (0) à morte (1).
#[derive(Clone, Debug)]
pub struct ParticleAnimation {
    /// Vida em ticks, sorteada entre os dois.
    pub lifetime: (i32, i32),
    /// Meia largura do quadrado (blocos) no começo e no fim.
    pub size: (f32, f32),
    pub size_easing: Easing,
    /// Cor RGBA (0 a 1) em pontos da vida (0 a 1), em ordem; entre eles, mistura.
    pub colors: Vec<(f32, [f32; 4])>,
    /// Gravidade (o vanilla usa 0 para fumaça, 1 para queda normal).
    pub gravity: f32,
    /// Velocidade que sobra a cada tick (0,98 = quase sem atrito).
    pub friction: f32,
    /// Giro em graus por tick, sorteado entre os dois.
    pub spin: (f32, f32),
    /// Começa num ângulo sorteado.
    pub random_roll: bool,
    pub sprite: SpriteMode,
    /// Bate nos blocos.
    pub physics: bool,
    pub facing: ParticleFacing,
}

impl Default for ParticleAnimation {
    fn default() -> Self {
        Self {
            lifetime: (20, 20),
            size: (0.1, 0.1),
            size_easing: Easing::LINEAR,
            colors: vec![(0.0, [1.0; 4])],
            gravity: 0.0,
            friction: 0.98,
            spin: (0.0, 0.0),
            random_roll: false,
            sprite: SpriteMode::Age,
            physics: false,
            facing: ParticleFacing::Camera,
        }
    }
}

impl ParticleAnimation {
    pub fn new() -> Self {
        Self::default()
    }
    pub fn lifetime(mut self, min_ticks: i32, max_ticks: i32) -> Self {
        let lo = min_ticks.max(1);
        self.lifetime = (lo, max_ticks.max(lo));
        self
    }
    /// Tamanho no começo e no fim, mudando em linha reta.
    pub fn size(mut self, start: f32, end: f32) -> Self {
        self.size = (start, end);
        self
    }
    /// Curva do tamanho (as mesmas do Blockbench: `Easing::from_name("easeOutQuad")`...).
    pub fn size_easing(mut self, easing: Easing) -> Self {
        self.size_easing = easing;
        self
    }
    /// Cores ao longo da vida: `&[(0.0, branco), (1.0, transparente)]`.
    pub fn colors(mut self, stops: &[(f32, [f32; 4])]) -> Self {
        if !stops.is_empty() {
            self.colors = stops.to_vec();
            self.colors.sort_by(|a, b| a.0.total_cmp(&b.0));
        }
        self
    }
    pub fn gravity(mut self, g: f32) -> Self {
        self.gravity = g;
        self
    }
    pub fn friction(mut self, f: f32) -> Self {
        self.friction = f;
        self
    }
    /// Giro sorteado entre `min` e `max` graus por tick; também sorteia o ângulo inicial.
    pub fn spin(mut self, min: f32, max: f32) -> Self {
        self.spin = (min, max);
        self.random_roll = true;
        self
    }
    pub fn sprite(mut self, mode: SpriteMode) -> Self {
        self.sprite = mode;
        self
    }
    pub fn physics(mut self, on: bool) -> Self {
        self.physics = on;
        self
    }
    pub fn facing(mut self, facing: ParticleFacing) -> Self {
        self.facing = facing;
        self
    }

    /// Tamanho em `t` (0 a 1 da vida).
    pub fn size_at(&self, t: f32) -> f32 {
        let f = self.size_easing.transform(None, f64::from(t.clamp(0.0, 1.0))) as f32;
        self.size.0 + (self.size.1 - self.size.0) * f
    }

    /// Cor em `t` (0 a 1 da vida).
    pub fn color_at(&self, t: f32) -> [f32; 4] {
        let c = &self.colors;
        let Some(first) = c.first() else { return [1.0; 4] };
        if t <= first.0 {
            return first.1;
        }
        for w in c.windows(2) {
            let ((t0, a), (t1, b)) = (w[0], w[1]);
            if t <= t1 {
                let f = if t1 > t0 { (t - t0) / (t1 - t0) } else { 1.0 };
                return [0usize, 1, 2, 3].map(|i| a[i] + (b[i] - a[i]) * f);
            }
        }
        c[c.len() - 1].1
    }
}

static ANIMATED: RwLock<Vec<(ParticleType<()>, Arc<ParticleAnimation>)>> = RwLock::new(Vec::new());

/// Registra um tipo de partícula animada (no `Hooks::register`, nos dois lados). Use o tipo
/// devolvido em `ParticleEffect::new(tipo.options(()))` ou em `host.add_particle(&tipo.options(()), ...)`.
/// A textura: `assets/<namespace>/particles/<nome>.json` com a lista de sprites.
pub fn register_animated(registrar: &mut dyn Registrar, id: &str, animation: ParticleAnimation) -> ParticleType<()> {
    let ty = registrar.register_particle_type(id, false, ParticleMapCodec::unit(), ParticleStreamCodec::wire());
    let mut g = ANIMATED.write().unwrap_or_else(|p| p.into_inner());
    // recarga: o registro novo do mesmo tipo substitui o antigo
    g.retain(|(t, _)| t.key() != ty.key());
    g.push((ty, Arc::new(animation)));
    ty
}

/// Liga as partículas animadas ao desenho (no hook `register_particle_providers`, cliente).
/// O mod-biblioteca faz isso sozinho; numa cópia do núcleo, chame você.
pub fn register_providers(event: &mut mod_api::RegisterParticleProvidersEvent<'_>) {
    let list = ANIMATED.read().unwrap_or_else(|p| p.into_inner()).clone();
    for (ty, anim) in list {
        event.providers.register_sprite_set(ty, move |sprites: ParticleSpriteSet| Provider { anim: anim.clone(), frames: sprites.frame_count() });
    }
}

struct Provider {
    anim: Arc<ParticleAnimation>,
    frames: usize,
}

struct Live {
    anim: Arc<ParticleAnimation>,
    /// Radianos por tick.
    spin: f32,
    frames: usize,
    first_frame: usize,
}

impl ParticleProvider<()> for Provider {
    fn create_particle(&self, spawn: &mut ParticleSpawn<'_, ()>, p: &mut dyn ParticleTickView) -> Option<Box<dyn CustomParticle>> {
        let a = &self.anim;
        let (lo, hi) = a.lifetime;
        let life = lo + if hi > lo { spawn.random.next_int_bound(hi - lo + 1) } else { 0 };
        p.set_lifetime(life);
        p.set_velocity(spawn.velocity);
        p.set_gravity(a.gravity);
        p.set_friction(a.friction);
        p.set_has_physics(a.physics);
        p.set_size(a.size_at(0.0));
        p.set_rgba(a.color_at(0.0));
        p.set_facing(a.facing);
        let spin = (a.spin.0 + (a.spin.1 - a.spin.0) * spawn.random.next_float()).to_radians();
        if a.random_roll {
            p.set_roll(spawn.random.next_float() * std::f32::consts::TAU);
        }
        let first_frame = match a.sprite {
            SpriteMode::Random if self.frames > 0 => spawn.random.next_int_bound(self.frames as i32).max(0) as usize,
            SpriteMode::Fixed(i) => i,
            _ => 0,
        };
        if self.frames > 0 && !matches!(a.sprite, SpriteMode::Age) {
            p.set_sprite_index(first_frame.min(self.frames - 1));
        } else if matches!(a.sprite, SpriteMode::Age) {
            p.set_sprite_from_age();
        }
        Some(Box::new(Live { anim: a.clone(), spin, frames: self.frames, first_frame }))
    }
}

impl CustomParticle for Live {
    fn tick(&mut self, p: &mut dyn ParticleTickView, _level: &dyn ParticleLevelView) {
        p.tick_base();
        if !p.is_alive() {
            return;
        }
        let a = &self.anim;
        let t = p.age() as f32 / p.lifetime().max(1) as f32;
        p.set_size(a.size_at(t));
        p.set_rgba(a.color_at(t));
        if self.spin != 0.0 {
            let r = p.roll();
            p.set_roll(r + self.spin);
        }
        match a.sprite {
            SpriteMode::Age => {
                p.set_sprite_from_age();
            }
            SpriteMode::Loop { ticks_per_frame } if self.frames > 0 => {
                let step = p.age().max(0) as usize / ticks_per_frame.max(1) as usize;
                p.set_sprite_index((self.first_frame + step) % self.frames);
            }
            _ => {}
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn cor_e_tamanho_ao_longo_da_vida() {
        let a = ParticleAnimation::new().size(0.2, 0.0).colors(&[(0.0, [1.0, 1.0, 1.0, 1.0]), (0.5, [1.0, 0.0, 0.0, 1.0]), (1.0, [0.0, 0.0, 0.0, 0.0])]);
        assert_eq!(a.size_at(0.0), 0.2);
        assert!((a.size_at(0.5) - 0.1).abs() < 1e-6);
        assert_eq!(a.size_at(1.0), 0.0);
        assert_eq!(a.color_at(0.25), [1.0, 0.5, 0.5, 1.0]);
        assert_eq!(a.color_at(2.0), [0.0; 4]);
    }

    #[test]
    fn ruido_entre_menos_um_e_um() {
        for _ in 0..10_000 {
            let n = noise();
            assert!((-1.0..=1.0).contains(&n));
        }
    }
}
