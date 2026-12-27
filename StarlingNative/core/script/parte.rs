//! Partes do corpo que recebem golpes (`[[hitboxes]]` de um mob). Copiado para o mod como `src/sm_parte.rs`.
//!
//! Cada parte é uma entidade geral invisível que acompanha o mob. Quem a acerta (golpe, flecha, explosão) fere o
//! mob, com o dano multiplicado pelo da parte. O jogo só pergunta o tamanho de uma entidade geral quando ela nasce
//! no jogo de cada um; por isso há um tipo por tamanho, e a parte troca de tipo quando o mob muda de escala.
#![allow(dead_code)]

use std::collections::HashMap;
use std::sync::{Mutex, MutexGuard};

use mod_api::{
    EntityPart, EntityRef, EntitySpawn, GeneralEntityCategory, GeneralEntityHurtEvent, GeneralSavePolicy, Host,
    PushReaction, Registrar, ServerHost, SpawnBody,
};

const MOD: &str = "/*MOD*/";
/// Lado de cada caixa, em blocos. De um para o outro cresce um terço: o erro fica abaixo de 15%.
const TAMANHOS: [f64; 13] = [0.25, 0.33, 0.44, 0.6, 0.8, 1.05, 1.4, 1.85, 2.5, 3.3, 4.4, 5.8, 7.8];
/// Mob -> partes: [lado, altura, frente, tamanho, multiplicador do dano], na escala 1.
const PARTES: &[(&str, &[[f64; 5]])] = &[/*PARTES*/];

struct Viva {
    e: EntityRef,
    tamanho: usize,
    onde: [f64; 3],
}

/// Mob -> as entidades das partes dele, na ordem de PARTES.
static VIVAS: Mutex<Option<HashMap<u32, Vec<Viva>>>> = Mutex::new(None); // devtools: processo (limpo em reset)

fn vivas() -> MutexGuard<'static, Option<HashMap<u32, Vec<Viva>>>> {
    VIVAS.lock().unwrap_or_else(|p| p.into_inner())
}

fn partes(tipo: &str) -> Option<&'static [[f64; 5]]> {
    PARTES.iter().find(|(t, _)| *t == tipo).map(|(_, p)| *p)
}

fn mais_perto(lado: f64) -> usize {
    (0..TAMANHOS.len()).min_by(|a, b| (TAMANHOS[*a] - lado).abs().total_cmp(&(TAMANHOS[*b] - lado).abs())).unwrap_or(0)
}

/// De qual mob é esta parte, e qual delas é.
fn dono_e_indice(id: u32) -> Option<(u32, usize)> {
    vivas().as_ref()?.iter().find_map(|(dono, v)| v.iter().position(|p| p.e.id() == id).map(|i| (*dono, i)))
}

/// O mob dono da parte `id`; None se não é uma parte.
pub fn dono(h: &dyn Host, id: u32) -> Option<EntityRef> {
    h.entity(dono_e_indice(id)?.0)
}

struct Golpe;

#[mod_api::sunrise_part]
impl EntityPart for Golpe {
    fn general_entity_hurt(&self, event: &mut GeneralEntityHurtEvent<'_>) {
        let Some(id) = event.subject.with_view(|v| v.handle().id()) else { return };
        let (tipo, dano) = (event.source.damage_type.to_string(), event.amount);
        let (direto, causa) = (event.source.direct, event.source.causing);
        let h = event.subject.host();
        let Some((dono, i)) = dono_e_indice(id) else { return };
        let Some(dono) = h.entity(dono) else { return };
        let quem = |h: &dyn Host, id: i32| if id > 0 { h.entity(id as u32) } else { None };
        let (direto, causa) = (quem(&*h, direto), quem(&*h, causa));
        // O próprio mob e quem está montado nele não acertam as partes.
        if causa.is_some_and(|c| c.id() == dono.id() || c.vehicle(&*h).is_some_and(|v| v.id() == dono.id())) {
            return;
        }
        let vezes = dono.kind(&*h).and_then(|k| k.id(&*h).map(|t| t.to_string())).and_then(|t| partes(&t)).and_then(|p| p.get(i)).map_or(1.0, |p| p[4]);
        let aceito = dono.hurt(h, &tipo, dano * vezes as f32, direto, causa) == Some(true);
        event.accepted = aceito;
    }
}

pub fn register(r: &mut dyn Registrar) {
    for (i, lado) in TAMANHOS.iter().enumerate() {
        // Sem desenho, sem colisão; a mira a encontra. Não é salva: o mob a refaz ao carregar.
        let _ = r.declare_general_entity(
            &format!("sm_part_{i}"),
            GeneralEntityCategory::Misc,
            *lado,
            *lado,
            None,
            GeneralSavePolicy::NoSave,
            false,
            true,
            true,
            Some(PushReaction::IgnoreEntity),
            8,
            2,
            0,
            &[],
        );
        r.entity_part(&format!("{MOD}:sm_part_{i}"), Golpe);
    }
}

fn tirar(h: &mut dyn ServerHost, dono: u32) {
    let velhas = vivas().as_mut().and_then(|m| m.remove(&dono)).unwrap_or_default();
    for p in velhas {
        let _ = p.e.discard(h);
    }
}

/// A cada tick do mob, no servidor: cria as partes e as leva junto.
pub fn tick(h: &mut dyn ServerHost, e: EntityRef, tipo: &str) {
    let Some(lista) = partes(tipo) else { return };
    if !e.is_alive(&*h).unwrap_or(false) {
        return tirar(h, e.id());
    }
    let escala = h.living(e).and_then(|l| l.attribute_value(&*h, "minecraft:scale")).unwrap_or(1.0);
    let (Some(p), Some(level)) = (e.position(&*h), e.level(&*h)) else { return };
    let yaw = f64::from(e.body_yaw(&*h).unwrap_or(0.0)).to_radians();
    let (s, c) = yaw.sin_cos();
    let mut minhas = vivas().get_or_insert_with(HashMap::new).remove(&e.id()).unwrap_or_default();
    for (i, [lado, altura, frente, tamanho, _]) in lista.iter().enumerate() {
        let onde = [
            p[0] + (lado * c - frente * s) * escala,
            p[1] + altura * escala,
            p[2] + (lado * s + frente * c) * escala,
        ];
        let t = mais_perto(tamanho * escala);
        let serve = minhas.get(i).is_some_and(|v| v.tamanho == t && v.e.is_alive(&*h).unwrap_or(false) && v.e.level(&*h) == Some(level));
        if serve {
            let v = &mut minhas[i];
            if (0..3).any(|k| (v.onde[k] - onde[k]).abs() > 0.01) && v.e.teleport_to(h, onde, None) {
                v.onde = onde;
            }
            continue;
        }
        if let Some(v) = minhas.get(i) {
            let _ = v.e.discard(h);
        }
        let Some(nova) = level.spawn_entity(h, &format!("{MOD}:sm_part_{t}"), onde, &EntitySpawn::new(SpawnBody::General)) else {
            // Sem esta não dá para manter a ordem: as seguintes ficam para o próximo tick.
            for v in minhas.drain(i.min(minhas.len())..).skip(1) {
                let _ = v.e.discard(h);
            }
            break;
        };
        let v = Viva { e: nova, tamanho: t, onde };
        if i < minhas.len() { minhas[i] = v } else { minhas.push(v) }
    }
    vivas().get_or_insert_with(HashMap::new).insert(e.id(), minhas);
}

/// Uma vez por tick: tira as partes de quem saiu do mundo ou foi descarregado.
pub fn varrer(h: &mut dyn ServerHost) {
    let donos: Vec<u32> = vivas().as_ref().map(|m| m.keys().copied().collect()).unwrap_or_default();
    for id in donos {
        if h.entity(id).is_none_or(|e| !e.is_alive(&*h).unwrap_or(false)) {
            tirar(h, id);
        }
    }
}

pub fn reset() {
    *vivas() = None;
}
