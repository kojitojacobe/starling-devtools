//! O tick dos mobs do mod, sem `entity_tick_post`. Aquele hook é tudo ou nada: quem o ouve faz o
//! jogo parar, desmontar e remontar o mundo em CADA mob, até nos do próprio jogo (medido num
//! celular: 0,8 ms por mob, 115 ms por tick). Aqui o mod guarda quem é dele quando entra no mundo e
//! cuida só desses, uma vez por mundo, no `level_tick_post`. Copiado para o mod como `src/sm_tick.rs`.

use std::collections::BTreeMap;
use std::sync::{Mutex, MutexGuard};

use mod_api::{EntityRef, LevelRef, ServerHost};

/// Tipos que o mod acompanha.
const TIPOS: &[&str] = &[/*TIPOS*/];

/// id -> (tipo, mundo). Em ordem de id: a mesma em que entraram.
static NOSSOS: Mutex<BTreeMap<u32, (&'static str, String)>> = Mutex::new(BTreeMap::new());

fn nossos() -> MutexGuard<'static, BTreeMap<u32, (&'static str, String)>> {
    NOSSOS.lock().unwrap_or_else(|p| p.into_inner())
}

/// Entrou no mundo (nascendo, vindo do disco ou por um portal).
pub fn entrou(id: u32, tipo: &str, mundo: &str) {
    if let Some(t) = TIPOS.iter().find(|t| **t == tipo) {
        nossos().insert(id, (t, mundo.to_string()));
    }
}

/// Saiu do mundo. Num portal a entrada no outro mundo pode vir antes: essa fica.
pub fn saiu(id: u32, mundo: &str) {
    let mut n = nossos();
    if n.get(&id).is_some_and(|(_, m)| m == mundo) {
        n.remove(&id);
    }
}

/// Os nossos que estão vivos no jogo, neste mundo e num chunk que anda. Com /tick freeze, ninguém.
/// A lista é uma cópia: o script pode criar e tirar mobs à vontade.
pub fn da_vez(h: &dyn ServerHost, mundo: LevelRef) -> Vec<(u32, &'static str)> {
    if h.tick_rate_is_frozen() == Some(true) {
        return Vec::new();
    }
    let todos: Vec<(u32, &'static str)> = nossos().iter().map(|(id, (t, _))| (*id, *t)).collect();
    todos.into_iter().filter(|(id, _)| anda(h, *id, mundo).is_some()).collect()
}

/// A entidade, se ainda está neste mundo e num chunk que anda (o script de outro pode tê-la tirado).
pub fn anda(h: &dyn ServerHost, id: u32, mundo: LevelRef) -> Option<EntityRef> {
    let e = h.entity(id)?;
    let p = e.position(h)?;
    let bloco = p.map(|v| v.floor() as i32);
    (e.level(h) == Some(mundo) && mundo.entity_ticking(h, bloco) == Some(true)).then_some(e)
}

pub fn reset() {
    nossos().clear();
}
