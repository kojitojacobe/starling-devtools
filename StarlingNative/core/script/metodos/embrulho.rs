//! Um mob inteiro dentro de um item (:pack_into e :unpack_held): os dados que o jogo salvaria e os
//! números que os scripts guardaram nele (:entity_number).
//! Copiado para o mod como `src/sm_embrulho.rs` só quando um script usa algum deles.
#![allow(dead_code)]

use core::ops::ControlFlow;
use std::hash::{BuildHasher, Hasher, RandomState};

use mod_api::{Compound, JavaString, ObjectiveRef, ScoreHolder, ServerHost, Tag, Text};

use crate::sm_rt::*;

/// No `minecraft:custom_data` do item: { id, nbt, numbers }.
const CHAVE: &str = "starlingnative_mob";
/// O que é do lugar ou de outras entidades, e não do mob.
const FORA: [&str; 6] = ["UUID", "Pos", "Motion", "Passengers", "leash", "fall_distance"];

/// Os placares dos números de entidade deste mod: (nome, placar).
fn placares(h: &dyn ServerHost, mod_id: &str) -> Vec<(String, ObjectiveRef)> {
    let comeco = format!("sn.{mod_id}.");
    let mut todos = Vec::new();
    let _ = h.visit_objectives(&mut |o| {
        todos.push(o);
        ControlFlow::Continue(())
    });
    todos.into_iter().filter_map(|o| Some((o.name(h)?.to_string(), o))).filter(|(n, _)| n.starts_with(&comeco)).collect()
}

fn texto(c: &Compound, chave: &str) -> Option<String> {
    match c.get(&JavaString::from(chave)) {
        Some(Tag::String(s)) => Some(s.to_string_lossy()),
        _ => None,
    }
}

fn dentro(c: &Compound, chave: &str) -> Option<Compound> {
    match c.get(&JavaString::from(chave)) {
        Some(Tag::Compound(c)) => Some(c.clone()),
        _ => None,
    }
}

/// O mob some e cai no lugar dele um `item` que o leva dentro. O item cai antes: um erro não apaga o mob.
pub fn pack_into(h: &mut dyn ServerHost, e: Ent, mod_id: &str, item: &str, descricao: &str) -> bool {
    let tipo = type_of(&*h, e);
    let Some(mob) = e else { return false };
    let (Some(nivel), Some(p), Some(mut pilha)) = (mob.level(&*h), mob.position(&*h), pilha(&*h, item, 1.0)) else { return false };
    let Some(mut nbt) = mob.nbt(h) else { return false };
    for chave in FORA {
        nbt.remove(&JavaString::from(chave));
    }
    let mut numeros = Compound::new();
    for (nome, placar) in placares(&*h, mod_id) {
        if let Some(n) = placar.score(&*h, ScoreHolder::Entity(mob)).filter(|n| *n != 0) {
            numeros.insert(JavaString::from(nome.as_str()), Tag::Int(n));
        }
    }
    let mut tudo = Compound::new();
    tudo.insert(JavaString::from("id"), Tag::String(JavaString::from(tipo.as_str())));
    tudo.insert(JavaString::from("nbt"), Tag::Compound(nbt));
    tudo.insert(JavaString::from("numbers"), Tag::Compound(numeros));
    let mut dados = custom_data(&pilha);
    dados.insert(JavaString::from(CHAVE), Tag::Compound(tudo));
    if !set_custom_data(&mut pilha, dados) {
        return false;
    }
    if !descricao.is_empty() {
        let linhas: Vec<Text> = descricao.split('\n').take(256).map(Text::literal).collect();
        let _ = pilha.set_lore(&*h, &linhas);
    }
    if !matches!(nivel.spawn_item(h, p[0], p[1] + 0.5, p[2], pilha, 10), Ok(Some(_))) {
        return false;
    }
    mob.discard(h)
}

/// Um UUID novo (versão 4), para o mesmo item poder ser usado mais de uma vez no criativo.
fn uuid_novo() -> u128 {
    let sorte = || u128::from(RandomState::new().build_hasher().finish());
    let n = sorte() << 64 | sorte();
    n & !(0xF << 76) & !(0x3 << 62) | 0x4 << 76 | 0x2 << 62
}

/// O mob guardado no item da mão nasce no ponto; o item continua na mão. nil se o item não leva nenhum.
pub fn unpack_held(h: &mut dyn ServerHost, e: Ent, p: Pt) -> Ent {
    let nivel = e.and_then(|e| e.level(&*h))?;
    let lugar = pt(&*h, p).filter(|v| v.iter().all(|n| n.is_finite()))?;
    let tudo = dentro(&custom_data(&pilha_na_mao(&*h, e, "main")?), CHAVE)?;
    let (tipo, mut nbt) = (texto(&tudo, "id")?, dentro(&tudo, "nbt")?);
    let uuid = uuid_novo();
    let partes = [96, 64, 32, 0].map(|n| (uuid >> n) as u32 as i32);
    nbt.insert(JavaString::from("UUID"), Tag::IntArray(partes.to_vec()));
    // Os números entram antes do mob, com o UUID dele: assim o on_spawn já os lê e não sorteia tudo de novo.
    let s = format!("{uuid:032x}");
    let dono = ScoreHolder::Name(format!("{}-{}-{}-{}-{}", &s[..8], &s[8..12], &s[12..16], &s[16..20], &s[20..]));
    let mut postos = Vec::new();
    for (nome, n) in dentro(&tudo, "numbers").unwrap_or_default() {
        let nome = nome.to_string_lossy();
        let placar = h.objective(&nome).or_else(|| {
            h.add_objective(&nome, "dummy", Text::literal(nome.as_str()), mod_api::ObjectiveRenderType::Integer).ok()
        });
        if let (Some(o), Tag::Int(n)) = (placar, n) {
            let _ = o.set_score(h, dono.clone(), n);
            postos.push(o);
        }
    }
    let novo = nivel.summon(h, &tipo, lugar, nbt).ok().flatten();
    if novo.is_none() {
        for o in postos {
            let _ = o.reset_score(h, dono.clone());
        }
    }
    novo
}
