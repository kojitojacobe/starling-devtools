//! Baús, barris, fornalhas e blocos com `storage`: ler, guardar e tirar itens.
//! Copiado para o mod como `src/sm_bau.rs` só quando um script usa algum deles.
#![allow(dead_code, clippy::all)]

use core::ops::ControlFlow;

use mod_api::{Host, HostTransaction, ItemResource, LevelRef, ServerHost, ITEMS, STORAGE};

use crate::sm_rt::{bloco, pilha, pt, Ent, Pt};

/// O mundo e o bloco do ponto.
fn lugar(h: &dyn Host, e: Ent, p: Pt) -> Option<(LevelRef, [i32; 3])> {
    Some((e?.level(h)?, bloco(pt(h, p)?)))
}

pub fn container_size(h: &mut dyn ServerHost, e: Ent, p: Pt) -> f64 {
    let Some((l, b)) = lugar(&*h, e, p) else { return 0.0 };
    let Some(bau) = l.capability(h, &ITEMS, b, None) else { return 0.0 };
    bau.size(h) as f64
}

/// O item e a quantidade de um espaço (o script conta a partir de 1).
fn espaco(h: &mut dyn ServerHost, e: Ent, p: Pt, n: f64) -> Option<(String, f64)> {
    let (l, b) = lugar(&*h, e, p)?;
    let bau = l.capability(h, &ITEMS, b, None)?;
    if !(n >= 1.0) || n as usize > bau.size(h) as usize {
        return None;
    }
    let i = n as usize - 1;
    let item = bau.resource(h, i)?.item();
    let quantos = bau.amount(h, i) as f64;
    Some((item.id(&*h)?.to_string(), quantos))
}

pub fn container_item(h: &mut dyn ServerHost, e: Ent, p: Pt, n: f64) -> String {
    espaco(h, e, p, n).map_or_else(|| "minecraft:air".to_string(), |(id, _)| id)
}

pub fn container_count(h: &mut dyn ServerHost, e: Ent, p: Pt, n: f64) -> f64 {
    espaco(h, e, p, n).map_or(0.0, |(_, q)| q)
}

/// Os tipos de pilha com aquele id (encantados e com nome são tipos à parte) e quantos há de cada.
fn tipos(h: &mut dyn ServerHost, l: LevelRef, b: [i32; 3], item: &str) -> Vec<(ItemResource, u64)> {
    let mut achados: Vec<(ItemResource, u64)> = Vec::new();
    let Some(chave) = mod_api::Identifier::parse(item).ok().and_then(|id| h.item_key(&id)) else { return achados };
    let Some(bau) = l.capability(h, &STORAGE, b, None) else { return achados };
    let _ = bau.visit_entries(h, &mut |r, n| {
        if r.item() == chave {
            match achados.iter_mut().find(|(outro, _)| outro == r) {
                Some((_, total)) => *total += n,
                None => achados.push((r.clone(), n)),
            }
        }
        ControlFlow::Continue(())
    });
    achados
}

pub fn count_container_item(h: &mut dyn ServerHost, e: Ent, p: Pt, item: &str) -> f64 {
    let Some((l, b)) = lugar(&*h, e, p) else { return 0.0 };
    tipos(h, l, b, item).iter().map(|(_, n)| *n as f64).sum()
}

/// Guarda até `quantos` itens; devolve quantos couberam.
pub fn add_container_item(h: &mut dyn ServerHost, e: Ent, p: Pt, item: &str, quantos: f64) -> f64 {
    let (Some((l, b)), Some(stack)) = (lugar(&*h, e, p), pilha(&*h, item, 1.0)) else { return 0.0 };
    let Some(bau) = l.capability(h, &STORAGE, b, None) else { return 0.0 };
    if !(quantos >= 1.0) {
        return 0.0;
    }
    let (tipo, quantos) = (ItemResource::of(&stack), quantos.min(100_000.0) as u64);
    h.transaction(|h, tx| bau.insert(h, tx, &tipo, quantos)).unwrap_or(0) as f64
}

/// Tira até `quantos` itens; devolve quantos saíram.
pub fn take_container_item(h: &mut dyn ServerHost, e: Ent, p: Pt, item: &str, quantos: f64) -> f64 {
    let Some((l, b)) = lugar(&*h, e, p) else { return 0.0 };
    if !(quantos >= 1.0) {
        return 0.0;
    }
    let achados = tipos(h, l, b, item);
    let Some(bau) = l.capability(h, &STORAGE, b, None) else { return 0.0 };
    let pedido = quantos.min(100_000.0) as u64;
    h.transaction(|h, tx| {
        let mut saiu = 0;
        for (tipo, _) in &achados {
            if saiu < pedido {
                saiu += bau.extract(h, tx, tipo, pedido - saiu)?;
            }
        }
        Ok::<u64, mod_api::StorageError>(saiu)
    })
    .unwrap_or(0) as f64
}
