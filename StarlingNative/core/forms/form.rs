//! Gerado pelo StarlingNative: os menus com botões de behavior/forms/.
//! O menu é a janela de diálogo do jogo; cada botão roda um comando interno do mod.
#![allow(dead_code)] // cada mod usa só parte

use std::collections::HashMap;
use std::sync::{Mutex, MutexGuard, PoisonError};

use mod_api::{EntityRef, ServerHost};

use crate::sm_rt as rt;

struct Menu {
    antes: &'static str,
    depois: &'static str,
    texto: &'static str,
    botoes: &'static [&'static str],
}

static MENUS: &[Menu] = &[/*MENUS*/];

/// O menu que cada jogador (id da entidade) tem aberto: só ele pode responder, e uma vez só.
static ABERTOS: Mutex<Option<HashMap<u32, usize>>> = Mutex::new(None); // devtools: processo

fn abertos() -> MutexGuard<'static, Option<HashMap<u32, usize>>> {
    ABERTOS.lock().unwrap_or_else(PoisonError::into_inner)
}

/// Os campos preenchidos, na ordem de [[inputs]] por tipo.
pub struct Valores {
    pub nums: Vec<f64>,
    pub txts: Vec<String>,
    pub flags: Vec<bool>,
}

/// Texto entre aspas, como o /dialog lê.
fn aspas(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            c if (c as u32) < 0x20 => {}
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

/// Abre o menu para o jogador; `texto` vazio usa o do TOML. Falso se não é um jogador.
pub fn show(h: &mut dyn ServerHost, e: rt::Ent, menu: usize, texto: &str) -> bool {
    let (Some(ent), Some(m)) = (e, MENUS.get(menu)) else { return false };
    let texto = if texto.is_empty() { m.texto } else { texto };
    let corpo = if texto.is_empty() {
        String::from("[]")
    } else {
        format!("[{{\"type\":\"minecraft:plain_message\",\"contents\":{{\"text\":{}}},\"width\":300}}]", aspas(texto))
    };
    // Antes de abrir: a resposta só vale para o menu que o servidor mandou.
    abertos().get_or_insert_with(HashMap::new).insert(ent.id(), menu);
    let abriu = rt::run_command(h, e, &format!("dialog show @s {}{}{}", m.antes, corpo, m.depois));
    if !abriu {
        abertos().get_or_insert_with(HashMap::new).remove(&ent.id());
    }
    abriu
}

/// O botão tocado, se este jogador estava mesmo com este menu aberto.
pub fn resposta(e: rt::Ent, menu: usize, botao: f64) -> Option<(EntityRef, &'static str)> {
    let ent = e?;
    let id = *MENUS.get(menu)?.botoes.get(usize::try_from(botao as i64).ok()?)?;
    let mut lista = abertos();
    let mapa = lista.get_or_insert_with(HashMap::new);
    if mapa.get(&ent.id()) != Some(&menu) {
        return None;
    }
    mapa.remove(&ent.id());
    Some((ent, id))
}

pub fn numero(s: &str, min: f64, max: f64, padrao: f64) -> f64 {
    s.trim().parse::<f64>().ok().filter(|v| v.is_finite()).unwrap_or(padrao).clamp(min, max)
}

pub fn texto(s: &str, limite: usize) -> String {
    s.chars().filter(|c| !c.is_control()).take(limite).collect()
}

pub fn opcao(s: &str, opcoes: &[&str], padrao: &str) -> String {
    if opcoes.contains(&s) { s.to_string() } else { padrao.to_string() }
}

pub fn reset() {
    *abertos() = None;
}
