//! Gerado pelo StarlingNative: os projéteis de behavior/projectiles/.
//!
//! O voo é do jogo (cópia da bola de neve). Daqui saem o rastro, a duração, o que acontece no
//! impacto, os eventos dos scripts e o :shoot().
#![allow(dead_code, unused_variables, clippy::all)]

use std::collections::HashMap;
use std::sync::{Mutex, MutexGuard, OnceLock};

use mod_api::{
    ActiveEffect, EffectKey, EntityRef, ExplosionInteraction, Flow, Host, Identifier, ItemStack, ParticleKey,
    ParticleOptions, ProjectileImpactEvent, Registrar, ServerHost, SoundSource,
};

type Ent = Option<EntityRef>;

struct Projetil {
    tipo: &'static str,
    item: &'static str,
    dano: f32,
    velocidade: f64,
    desvio: f64,
    gravidade: bool,
    /// Ticks até sumir sozinho.
    vida: u32,
    atravessa: usize,
    fogo: i32,
    rastro: &'static str,
    estilhaco: &'static str,
    som_tiro: &'static str,
    som_impacto: &'static str,
    /// (efeito, ticks, nível - 1)
    efeitos: &'static [(&'static str, i32, i32)],
    /// (força, põe fogo, quebra blocos)
    explosao: Option<(f32, bool, bool)>,
}

const PROJETEIS: &[Projetil] = &[/*PROJETEIS*/];

/// Um projétil no ar.
struct Vivo {
    id: u32,
    qual: usize,
    idade: u32,
    /// O on_launch já rodou (quem vem do disco foi atirado antes).
    lancado: bool,
    /// Quem ele já atravessou.
    atingidos: Vec<u32>,
}

static VIVOS: Mutex<Vec<Vivo>> = Mutex::new(Vec::new()); // devtools: processo (limpo no server_stopped)
static PARTICULAS: OnceLock<HashMap<&'static str, ParticleKey>> = OnceLock::new();
static EFEITOS: OnceLock<HashMap<&'static str, EffectKey>> = OnceLock::new();

/// Nunca fica travado durante um script: ele pode atirar outro projétil.
fn vivos() -> MutexGuard<'static, Vec<Vivo>> {
    VIVOS.lock().unwrap_or_else(|p| p.into_inner())
}

pub fn register(r: &mut dyn Registrar) {
    let mut particulas = HashMap::from([("minecraft:item", r.particle_key("minecraft:item"))]);
    for id in PROJETEIS.iter().flat_map(|p| [p.rastro, p.estilhaco]).filter(|id| !id.is_empty()) {
        particulas.insert(id, r.particle_key(id));
    }
    let efeitos = PROJETEIS.iter().flat_map(|p| p.efeitos).map(|(id, _, _)| (*id, r.effect_key(id))).collect();
    let _ = PARTICULAS.set(particulas);
    let _ = EFEITOS.set(efeitos);
}

pub fn reset() {
    vivos().clear();
}

/// entity_join_level: um projétil deste mod entrou no mundo (atirado, arremessado ou carregado).
pub fn joined(tipo: &str, id: u32, do_disco: bool) {
    let Some(qual) = PROJETEIS.iter().position(|p| p.tipo == tipo) else { return };
    let mut v = vivos();
    if !v.iter().any(|x| x.id == id) {
        v.push(Vivo { id, qual, idade: 0, lancado: do_disco, atingidos: Vec::new() });
    }
}

fn esquecer(id: u32, qual: usize) {
    vivos().retain(|v| v.id != id);
    match qual {/*ESQUECER*/
        _ => {}
    }
}

fn pilha(h: &dyn Host, item: &str) -> Option<ItemStack> {
    Some(ItemStack::of(h.item_key(&Identifier::parse(item).ok()?)?))
}

fn dono_de(h: &dyn ServerHost, e: EntityRef) -> Ent {
    h.projectile(e).and_then(|p| p.owner(h))
}

/// on_launch, uma vez só: no 1º tick ou, à queima-roupa, no impacto que vem antes dele.
fn lancar(h: &mut dyn ServerHost, qual: usize, e: EntityRef) {
    let primeira = vivos().iter_mut().find(|v| v.id == e.id()).is_some_and(|v| !std::mem::replace(&mut v.lancado, true));
    if primeira {
        let dono = dono_de(&*h, e);
        on_launch(h, qual, e, dono);
    }
}

/// server_tick: idade, rastro e os eventos on_launch, on_tick e on_expire.
pub fn tick(h: &mut dyn ServerHost) {
    let agora: Vec<(u32, usize, u32)> = vivos()
        .iter_mut()
        .map(|v| {
            v.idade += 1;
            (v.id, v.qual, v.idade)
        })
        .collect();
    for (id, qual, idade) in agora {
        let p = &PROJETEIS[qual];
        let Some(e) = h.entity(id).filter(|e| e.is_alive(&*h).unwrap_or(false)) else {
            esquecer(id, qual);
            continue;
        };
        if idade > p.vida {
            on_expire(h, qual, e);
            let _ = e.discard(h);
            esquecer(id, qual);
            continue;
        }
        if idade == 1 {
            if !p.gravidade {
                let _ = e.set_no_gravity(h, true);
            }
            lancar(h, qual, e);
        }
        if let (Some(k), Some(nivel), Some(at)) =
            (PARTICULAS.get().and_then(|m| m.get(p.rastro)), e.level(&*h), e.position(&*h))
        {
            let _ = nivel.send_particles(h, &ParticleOptions::simple(*k), None, [at[0], at[1] + 0.125, at[2]], [0.03; 3], 0.0, 2);
        }
        on_tick(h, qual, e);
    }
}

/// projectile_impact, antes de o jogo aplicar o golpe. `Cancel` faz o projétil atravessar.
pub fn impact(h: &mut dyn ServerHost, event: &ProjectileImpactEvent<'_>) -> Flow {
    let Some(qual) = PROJETEIS.iter().position(|p| p.tipo == event.kind) else { return Flow::Continue };
    let Some(e) = h.entity(event.projectile) else { return Flow::Continue };
    lancar(h, qual, e);
    if !e.is_alive(&*h).unwrap_or(false) {
        esquecer(e.id(), qual); // o on_launch tirou o projétil
        return Flow::Continue;
    }
    let p = &PROJETEIS[qual];
    let dono = if event.owner == 0 { None } else { h.entity(event.owner) };
    let alvo = event.entity.and_then(|id| h.entity(id));
    if let Some(a) = alvo {
        if vivos().iter().any(|v| v.id == e.id() && v.atingidos.contains(&a.id())) {
            return Flow::Cancel;
        }
    }
    let deixa = match alvo {
        Some(a) => on_hit(h, qual, e, a, dono),
        None => {
            let b = event.block.map(|c| f64::from(c) + 0.5);
            on_hit_block(h, qual, e, b, dono)
        }
    };
    if !e.is_alive(&*h).unwrap_or(false) {
        esquecer(e.id(), qual); // o script tirou o projétil
        return Flow::Continue;
    }
    if deixa == Some(false) {
        if let Some(a) = alvo {
            atravessou(e.id(), a.id());
        }
        return Flow::Cancel;
    }
    if let Some(a) = alvo {
        // Escudo, invulnerabilidade ou golpe repetido: sem dano, também não há fogo nem efeitos.
        let acertou = p.dano <= 0.0 || a.hurt(h, "minecraft:thrown", p.dano, Some(e), dono).unwrap_or(false);
        if let Some(l) = h.living(a).filter(|_| acertou) {
            if p.fogo > 0 {
                let _ = a.set_remaining_fire_ticks(h, p.fogo);
            }
            for (id, ticks, nivel) in p.efeitos {
                if let Some(k) = EFEITOS.get().and_then(|m| m.get(id)) {
                    let _ = l.add_effect(h, &ActiveEffect::new(*k, *ticks, *nivel, false, true, true));
                }
            }
        }
    }
    let nivel = e.level(&*h);
    if let Some(n) = nivel {
        if !p.som_impacto.is_empty() {
            let _ = n.play_sound(h, p.som_impacto, event.at, SoundSource::Neutral, 1.0, 1.0, None);
        }
        let opcoes = match PARTICULAS.get().and_then(|m| m.get(p.estilhaco)) {
            Some(k) => Some(ParticleOptions::simple(*k)),
            // Sem hit_particles: as migalhas do item, como na bola de neve.
            None => PARTICULAS.get().and_then(|m| m.get("minecraft:item")).zip(pilha(&*h, p.item))
                .map(|(k, s)| ParticleOptions::item_stack(*k, s)),
        };
        if let Some(o) = opcoes {
            let _ = n.send_particles(h, &o, None, event.at, [0.1; 3], 0.05, 8);
        }
    }
    if let Some(a) = alvo {
        if atravessou(e.id(), a.id()) <= p.atravessa {
            return Flow::Cancel;
        }
    }
    if let (Some(n), Some((forca, fogo, quebra))) = (nivel, p.explosao) {
        let modo = if quebra { ExplosionInteraction::Mob } else { ExplosionInteraction::None };
        let _ = n.explode(h, Some(e), event.at, forca, fogo, modo, Default::default());
    }
    // Tirado aqui, o jogo não aplica o golpe dele por cima deste.
    let _ = e.discard(h);
    esquecer(e.id(), qual);
    Flow::Continue
}

/// Anota mais um alvo; devolve quantos já foram.
fn atravessou(id: u32, alvo: u32) -> usize {
    let mut g = vivos();
    let Some(v) = g.iter_mut().find(|v| v.id == id) else { return usize::MAX };
    v.atingidos.push(alvo);
    v.atingidos.len()
}

// ---- Eventos de behavior/scripts/projectiles/

fn on_launch(h: &mut dyn ServerHost, qual: usize, e: EntityRef, dono: Ent) {
    match qual {/*ON_LAUNCH*/
        _ => {}
    }
}

fn on_tick(h: &mut dyn ServerHost, qual: usize, e: EntityRef) {
    match qual {/*ON_TICK*/
        _ => {}
    }
}

fn on_expire(h: &mut dyn ServerHost, qual: usize, e: EntityRef) {
    match qual {/*ON_EXPIRE*/
        _ => {}
    }
}

fn on_hit(h: &mut dyn ServerHost, qual: usize, e: EntityRef, alvo: EntityRef, dono: Ent) -> Option<bool> {
    match qual {/*ON_HIT*/
        _ => None,
    }
}

fn on_hit_block(h: &mut dyn ServerHost, qual: usize, e: EntityRef, centro: [f64; 3], dono: Ent) -> Option<bool> {
    match qual {/*ON_HIT_BLOCK*/
        _ => None,
    }
}

// ---- Ponte para os scripts

use crate::sm_rt::{Pt, finite, pt, rand01};

/// Onde mirar: o meio do corpo e, se o projétil cai, um pouco acima, para compensar a queda.
fn mira(h: &dyn Host, p: &Projetil, de: [f64; 3], alvo: Pt) -> Option<[f64; 3]> {
    let meio = match &alvo {
        Pt::E(Some(a)) => a.dimensions(h).map_or(0.0, |d| d[1] * 0.5),
        _ => 0.0,
    };
    let a = pt(h, alvo)?;
    let mut d = [a[0] - de[0], a[1] + meio - de[1], a[2] - de[2]];
    if p.gravidade {
        let ticks = ((d[0] * d[0] + d[2] * d[2]).sqrt() / p.velocidade).min(60.0);
        d[1] += 0.015 * ticks * ticks;
    }
    Some(d)
}

/// :shoot(projétil, alvo?, ângulo?): sai dos olhos de `e`. Sem alvo, para onde ele olha.
pub fn shoot(h: &mut dyn ServerHost, e: Ent, qual: usize, alvo: impl Into<Option<Pt>>, angulo: f64) -> Ent {
    let (e, p) = (e?, PROJETEIS.get(qual)?);
    let nivel = e.level(&*h)?;
    let olhos = e.eye_position(&*h)?;
    let d = match alvo.into() {
        Some(a) => mira(&*h, p, olhos, a)?,
        None => e.view_vector(&*h)?,
    };
    let tamanho = (d[0] * d[0] + d[1] * d[1] + d[2] * d[2]).sqrt();
    if !tamanho.is_finite() || tamanho < 1.0e-6 {
        return None;
    }
    // Ângulo positivo: para a direita de quem atira.
    let (s, c) = if angulo.is_finite() { angulo.to_radians().sin_cos() } else { (0.0, 1.0) };
    let mut d = [(d[0] * c - d[2] * s) / tamanho, d[1] / tamanho, (d[0] * s + d[2] * c) / tamanho];
    let inicio = finite([olhos[0] + d[0] * 0.5, olhos[1] - 0.1 + d[1] * 0.5, olhos[2] + d[2] * 0.5])?;
    for v in &mut d {
        *v = (*v + (rand01() - rand01()) * 0.017_227_5 * p.desvio) * p.velocidade;
    }
    let mut novo = mod_api::EntitySpawn::new(mod_api::SpawnBody::Thrown { item: pilha(&*h, p.item)? });
    novo.velocity = d;
    // Um projétil que atira outro passa adiante o dono dele.
    novo.owner = if h.living(e).is_some() { Some(e) } else { dono_de(&*h, e) };
    let tiro = nivel.spawn_entity(h, p.tipo, inicio, &novo)?;
    if !p.gravidade {
        let _ = tiro.set_no_gravity(h, true);
    }
    if !p.som_tiro.is_empty() {
        let _ = nivel.play_sound(h, p.som_tiro, inicio, SoundSource::Neutral, 1.0, 1.0, None);
    }
    Some(tiro)
}
