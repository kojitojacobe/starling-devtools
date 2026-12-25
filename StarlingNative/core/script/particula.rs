//! Partículas com `always_visible = true`: aparecem mesmo com a opção Partículas em "Mínimas".
//! Copiado pelo compilador StarlingNative para dentro do mod; não edite no mod gerado.
//!
//! O jogo só ignora essa opção para tipos registrados com `override_limiter`, e um tipo assim é
//! animado pelo próprio mod: o `sunrise:behaviour` do JSON não vale para ele.
#![allow(dead_code, clippy::all)]

use std::sync::OnceLock;

use mod_api::{
    CustomParticle, ParticleLevelView, ParticleMapCodec, ParticleOptions, ParticleProvider, ParticleSpawn,
    ParticleStreamCodec, ParticleTickView, ParticleType, RegisterParticleProvidersEvent, Registrar,
};

#[derive(Clone, Copy, PartialEq)]
enum Quadros {
    Idade,
    Repete(i32),
    Sorteado,
    Primeiro,
}

#[derive(Clone, Copy)]
struct Dados {
    id: &'static str,
    quadros: Quadros,
    vida: Option<i32>,
    gravidade: Option<f32>,
    atrito: Option<f32>,
    tamanho: Option<[f32; 2]>,
    opacidade: Option<[f32; 2]>,
    velocidade: Option<[f64; 3]>,
    variacao: [f64; 3],
}

static LISTA: &[Dados] = &[/*PARTICULAS*/];

static TIPOS: OnceLock<Vec<(&'static str, ParticleType<()>)>> = OnceLock::new();

pub fn register(r: &mut dyn Registrar) {
    let tipos = LISTA
        .iter()
        .map(|d| (d.id, r.register_particle_type(d.id, true, ParticleMapCodec::unit(), ParticleStreamCodec::wire())))
        .collect();
    let _ = TIPOS.set(tipos);
}

/// As opções de uma destas partículas; None se o id não é de uma delas.
pub fn options(id: &str) -> Option<ParticleOptions> {
    TIPOS.get()?.iter().find(|(k, _)| *k == id).map(|(_, t)| t.options(()))
}

pub fn providers(event: &mut RegisterParticleProvidersEvent<'_>) {
    let Some(tipos) = TIPOS.get() else { return };
    for (d, (_, tipo)) in LISTA.iter().zip(tipos) {
        let d = *d;
        event.providers.register_sprite_set(*tipo, move |set| Fabrica { d, total: set.frame_count() });
    }
}

struct Fabrica {
    d: Dados,
    total: usize,
}

struct Viva {
    d: Dados,
    total: usize,
}

fn curva([a, b]: [f32; 2], idade: i32, vida: i32) -> f32 {
    a + (b - a) * (idade as f32 / vida.max(1) as f32).clamp(0.0, 1.0)
}

impl ParticleProvider for Fabrica {
    fn create_particle(&self, spawn: &mut ParticleSpawn<'_, ()>, p: &mut dyn ParticleTickView) -> Option<Box<dyn CustomParticle>> {
        let d = self.d;
        if d.velocidade.is_some() || d.variacao != [0.0; 3] {
            let base = d.velocidade.unwrap_or([0.0; 3]);
            let mut v = [0.0; 3];
            for i in 0..3 {
                v[i] = base[i] + spawn.velocity[i] + (spawn.random.next_double() * 2.0 - 1.0) * d.variacao[i];
            }
            p.set_velocity(v);
        }
        if let Some(g) = d.gravidade {
            p.set_gravity(g);
        }
        if let Some(f) = d.atrito {
            p.set_friction(f);
        }
        if let Some(v) = d.vida {
            p.set_lifetime(v);
        }
        if let Some(t) = d.tamanho {
            p.set_size(t[0]);
        }
        if let Some(o) = d.opacidade {
            let c = p.rgba();
            p.set_rgba([c[0], c[1], c[2], o[0]]);
        }
        if d.quadros != Quadros::Sorteado {
            p.set_sprite_index(0);
        }
        Some(Box::new(Viva { d, total: self.total }))
    }
}

impl CustomParticle for Viva {
    fn tick(&mut self, p: &mut dyn ParticleTickView, _: &dyn ParticleLevelView) {
        p.tick_base();
        if !p.is_alive() {
            return;
        }
        let (idade, vida) = (p.age(), p.lifetime());
        match self.d.quadros {
            Quadros::Idade => {
                p.set_sprite_from_age();
            }
            Quadros::Repete(n) if self.total > 0 => {
                p.set_sprite_index((idade / n.max(1)) as usize % self.total);
            }
            _ => {}
        }
        if let Some(t) = self.d.tamanho {
            p.set_size(curva(t, idade, vida));
        }
        if let Some(o) = self.d.opacidade {
            let c = p.rgba();
            p.set_rgba([c[0], c[1], c[2], curva(o, idade, vida)]);
        }
    }
}
