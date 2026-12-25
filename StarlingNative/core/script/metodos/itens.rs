//! Métodos de inventário, durabilidade e equipamento.
//! Copiado para o mod como `src/sm_itens.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use mod_api::{Host, ItemStack, ServerHost};

use crate::sm_rt::*;

/// O espaço 1 a 36 do script como o jogo numera.
fn espaco(n: f64) -> Option<u32> {
    (1.0..37.0).contains(&n).then(|| n as u32 - 1)
}

/// As pilhas dos 36 espaços: (número do jogo, pilha).
fn espacos(h: &dyn Host, e: Ent) -> Vec<(u32, ItemStack)> {
    jogador(h, e)
        .and_then(|p| {
            p.with_inventory(h, |v| {
                v.iter().filter(|(n, _)| *n < 36).filter_map(|(n, s)| s.project().map(|s| (n, s))).collect()
            })
        })
        .unwrap_or_default()
}

fn soltar(h: &mut dyn ServerHost, e: Ent, s: ItemStack) -> bool {
    let Some(l) = e.and_then(|e| e.level(&*h)) else { return false };
    let p = pos(&*h, e);
    matches!(l.spawn_item(h, p[0], p[1] + 0.5, p[2], s, 40), Ok(Some(_)))
}

/// Guarda a pilha no inventário; o que não couber (ou quem não é jogador) solta no chão.
fn entregar(h: &mut dyn ServerHost, e: Ent, s: ItemStack) -> bool {
    match jogador(&*h, e) {
        Some(p) => match p.give_stack(h, s) {
            Ok(Some(sobra)) => soltar(h, e, sobra),
            Ok(None) => true,
            Err(_) => false,
        },
        None => soltar(h, e, s),
    }
}

pub fn has_item(h: &dyn Host, e: Ent, item: &str, quantidade: f64) -> bool {
    count_item(h, e, item) >= quantidade.max(1.0)
}

pub fn is_inventory_full(h: &dyn Host, e: Ent) -> bool {
    jogador(h, e).is_some() && espacos(h, e).len() >= 36
}

pub fn find_slot(h: &dyn Host, e: Ent, item: &str) -> f64 {
    espacos(h, e).iter().find(|(_, s)| stack_id(h, s) == item).map_or(0.0, |(n, _)| f64::from(*n) + 1.0)
}

pub fn swap_slots(h: &mut dyn ServerHost, e: Ent, a: f64, b: f64) -> bool {
    let (Some(p), Some(a), Some(b)) = (jogador(&*h, e), espaco(a), espaco(b)) else { return false };
    let todos = espacos(&*h, e);
    let em = |n: u32| todos.iter().find(|(i, _)| *i == n).map(|(_, s)| s.clone());
    let (x, y) = (em(a), em(b));
    p.set_inventory_slot(h, a, y).is_ok() && p.set_inventory_slot(h, b, x).is_ok()
}

pub fn drop_slot(h: &mut dyn ServerHost, e: Ent, espaco_n: f64) -> bool {
    let (Some(p), Some(n)) = (jogador(&*h, e), espaco(espaco_n)) else { return false };
    let Some((_, s)) = espacos(&*h, e).into_iter().find(|(i, _)| *i == n) else { return false };
    if p.set_inventory_slot(h, n, None).is_err() {
        return false;
    }
    soltar(h, e, s)
}

pub fn drop_inventory(h: &mut dyn ServerHost, e: Ent) -> f64 {
    let Some(p) = jogador(&*h, e) else { return 0.0 };
    let mut n = 0;
    for (i, s) in espacos(&*h, e) {
        if p.set_inventory_slot(h, i, None).is_ok() {
            n += i32::from(soltar(h, e, s));
        }
    }
    f64::from(n)
}

pub fn transfer_item(h: &mut dyn ServerHost, e: Ent, para: Ent, item: &str, quantidade: f64) -> bool {
    if jogador(&*h, para).is_none() || same(e, para) || !take_item(h, e, item, quantidade) {
        return false;
    }
    give(h, para, item, quantidade.max(1.0));
    true
}

pub fn random_item(h: &dyn Host, e: Ent) -> String {
    let l = espacos(h, e);
    l.get((rand01() * l.len() as f64) as usize).map_or("minecraft:air".to_string(), |(_, s)| stack_id(h, s))
}

pub fn sort_inventory(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(p) = jogador(&*h, e) else { return false };
    let mut l: Vec<ItemStack> = espacos(&*h, e).into_iter().filter(|(n, _)| *n >= 9).map(|(_, s)| s).collect();
    l.sort_by_key(|s| (stack_id(&*h, s), std::cmp::Reverse(s.count())));
    let mut ordem = l.into_iter();
    (9..36).all(|n| p.set_inventory_slot(h, n, ordem.next()).is_ok())
}

pub fn repair_inventory(h: &mut dyn ServerHost, e: Ent) -> f64 {
    let Some(p) = jogador(&*h, e) else { return 0.0 };
    let mut n = 0;
    for (i, mut s) in espacos(&*h, e).into_iter().filter(|(_, s)| s.is_damaged()) {
        s.set_damage(0);
        n += i32::from(p.set_inventory_slot(h, i, Some(s)).is_ok());
    }
    f64::from(n)
}

pub fn held_durability(h: &dyn Host, e: Ent) -> f64 {
    let max = held_max_damage(h, e);
    if max <= 0.0 { 1.0 } else { (1.0 - held_damage(h, e) / max).clamp(0.0, 1.0) }
}

pub fn max_stack(h: &dyn Host, e: Ent, item: &str) -> f64 {
    let _ = e;
    pilha(h, item, 1.0).and_then(|s| h.max_stack_size(s.item())).map_or(0.0, f64::from)
}

pub fn held_max_stack(h: &dyn Host, e: Ent) -> f64 {
    pilha(h, &held_item(h, e), 1.0).and_then(|s| h.max_stack_size(s.item())).map_or(0.0, f64::from)
}

pub fn item_exists(h: &dyn Host, e: Ent, item: &str) -> bool {
    let _ = e;
    pilha(h, item, 1.0).is_some()
}

pub fn is_holding(h: &dyn Host, e: Ent, item: &str) -> bool {
    held_item(h, e) == item || offhand_item(h, e) == item
}

pub fn is_wearing(h: &dyn Host, e: Ent, item: &str) -> bool {
    ["head", "chest", "legs", "feet"].iter().any(|x| equipment(h, e, x) == item)
}

pub fn worn_count(h: &dyn Host, e: Ent) -> f64 {
    ["head", "chest", "legs", "feet"].iter().filter(|x| !matches!(equipment(h, e, x).as_str(), "minecraft:air" | "")).count() as f64
}

pub fn armor_points(h: &dyn Host, e: Ent) -> f64 {
    attribute(h, e, "minecraft:armor")
}

pub fn unequip(h: &mut dyn ServerHost, e: Ent, encaixe_n: &str) -> bool {
    let id = equipment(&*h, e, encaixe_n);
    if matches!(id.as_str(), "minecraft:air" | "") {
        return false;
    }
    let Some(l) = e.and_then(|x| h.living(x)) else { return false };
    let Some(s) = l.with_equipment(&*h, encaixe(encaixe_n), |s| s.project()).flatten() else { return false };
    set_equipment(h, e, encaixe_n, "minecraft:air", 1.0);
    entregar(h, e, s)
}

pub fn throw_item_at(h: &mut dyn ServerHost, e: Ent, ponto: Pt, item: &str, forca: f64) -> Ent {
    let (Some(l), Some(p), Some(s)) = (e.and_then(|e| e.level(&*h)), pt(&*h, ponto), pilha(&*h, item, 1.0)) else { return None };
    let o = eye_pos(&*h, e);
    let v = v_mul(v_norm(v_sub(p, o)), forca.clamp(0.0, 4.0));
    l.spawn_item_with_motion(h, o[0], o[1] - 0.3, o[2], s, [v[0], v[1] + 0.15, v[2]], 40).ok().flatten()
}
