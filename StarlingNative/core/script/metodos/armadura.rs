//! Conjuntos de armadura do mod: o bônus de quem veste todas as peças e os métodos :armor_set() e
//! :armor_pieces(). Copiado para o mod como `src/sm_armadura.rs` quando um item tem
//! [armor.set_bonus] ou um script usa um dos métodos.
#![allow(dead_code, clippy::all)]

use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};
use std::sync::{Mutex, OnceLock};

use mod_api::{ActiveEffect, EffectKey, EntityRef, EquipmentSlot, Host, LivingRef, Registrar, ServerHost};

type Ent = Option<EntityRef>;

struct Conjunto {
    material: &'static str,
    /// (lugar, itens do mod que servem nele)
    pecas: &'static [(EquipmentSlot, &'static [&'static str])],
    /// (efeito, nível - 1)
    bonus: &'static [(&'static str, i32)],
}

const CONJUNTOS: &[Conjunto] = &[/*CONJUNTOS*/];

/// O bônus é renovado a cada segundo e dura 15: a visão noturna pisca com menos de 10.
const DURA: i32 = 300;
const RENOVA: u64 = 20;

fn vestidas(h: &dyn Host, l: LivingRef, c: &Conjunto) -> usize {
    c.pecas
        .iter()
        .filter(|(lugar, itens)| {
            l.with_equipment(h, *lugar, |s| s.item()).and_then(|i| i.id(h).map(|id| itens.contains(&id))).unwrap_or(false)
        })
        .count()
}

fn completo(h: &dyn Host, l: LivingRef) -> Option<usize> {
    CONJUNTOS.iter().position(|c| c.pecas.len() > 1 && vestidas(h, l, c) == c.pecas.len())
}

pub fn armor_set(h: &dyn Host, e: Ent) -> String {
    e.and_then(|e| h.living(e))
        .and_then(|l| completo(h, l))
        .map_or_else(String::new, |i| CONJUNTOS[i].material.to_string())
}

pub fn armor_pieces(h: &dyn Host, e: Ent, material: &str) -> f64 {
    let Some(l) = e.and_then(|e| h.living(e)) else { return 0.0 };
    CONJUNTOS.iter().find(|c| c.material == material).map_or(0.0, |c| vestidas(h, l, c) as f64)
}

// ---- bônus

static EFEITOS: OnceLock<HashMap<&'static str, EffectKey>> = OnceLock::new();
/// Jogador -> conjunto que estava dando bônus, para tirar os efeitos quando ele tira uma peça.
static BONUS: Mutex<Option<HashMap<u128, usize>>> = Mutex::new(None); // devtools: processo (quem saiu é esquecido no tick)

pub(crate) fn register(registrar: &mut dyn Registrar) {
    let ids = CONJUNTOS.iter().flat_map(|c| c.bonus).map(|(id, _)| (*id, registrar.effect_key(id))).collect();
    let _ = EFEITOS.set(ids);
}

pub(crate) fn tick(host: &mut dyn ServerHost) {
    static TICKS: AtomicU64 = AtomicU64::new(0); // devtools: processo (só conta os ticks)
    let agora = TICKS.fetch_add(1, Ordering::Relaxed);
    let Some(efeitos) = EFEITOS.get() else { return };
    let jogadores = host.players().server_players();
    let mut g = BONUS.lock().unwrap_or_else(|p| p.into_inner());
    let antes = g.get_or_insert_with(HashMap::new);
    antes.retain(|id, _| jogadores.iter().any(|p| p.uuid() == *id));
    for p in jogadores {
        let Some(l) = host.living(p.entity()) else { continue };
        let novo = completo(&*host, l).filter(|i| !CONJUNTOS[*i].bonus.is_empty());
        let velho = antes.get(&p.uuid()).copied();
        if let Some(i) = velho.filter(|_| velho != novo) {
            for (id, nivel) in CONJUNTOS[i].bonus {
                // Uma poção mais longa ou mais forte não veio do conjunto: fica.
                if l.effect(&*host, efeitos[id]).is_some_and(|x| x.amplifier == *nivel && (0..=DURA).contains(&x.duration)) {
                    let _ = l.remove_effect(host, efeitos[id]);
                }
            }
            antes.remove(&p.uuid());
        }
        let Some(i) = novo else { continue };
        if velho != novo || agora % RENOVA == 0 {
            for (id, nivel) in CONJUNTOS[i].bonus {
                // ambiente, sem partículas, com ícone: como o efeito de um sinalizador discreto
                let _ = l.add_effect(host, &ActiveEffect::new(efeitos[id], DURA, *nivel, true, false, true));
            }
            antes.insert(p.uuid(), i);
        }
    }
}
