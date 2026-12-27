//! O que o jogador aperta para andar, lido no jogo dele e contado ao servidor (`:move_input()`).
//! Copiado para o mod como `src/sm_controle.rs` só quando um script usa.
#![allow(dead_code, clippy::all)]

use std::collections::HashMap;
use std::sync::{Mutex, MutexGuard, RwLock};
use std::time::{Duration, Instant};

use mod_api::{ClientHost, Host, MovementInput, PayloadId, Registrar, ToServer};

use crate::sm_rt::{jogador, Ent, V3};

/// Enquanto algo está apertado, o aviso se repete a cada tantos ticks...
const REPETIR: u32 = 10;
/// ...e o servidor solta tudo sozinho se ele parar de chegar (tela de carregamento, queda da conexão).
const VALE: Duration = Duration::from_millis(1500);

static TOKEN: RwLock<Option<ToServer<Vec<u8>>>> = RwLock::new(None); // devtools: registro (uma vez)
/// No cliente: (o que está apertado agora, o último avisado, ticks desde o aviso).
static AGORA: Mutex<([i8; 3], [i8; 3], u32)> = Mutex::new(([0; 3], [0; 3], 0)); // devtools: cliente
/// No servidor: o último aviso de cada jogador.
static APERTADO: Mutex<Option<HashMap<u128, ([i8; 3], Instant)>>> = Mutex::new(None); // devtools: processo (limpo em reset)

fn trava<T>(m: &Mutex<T>) -> MutexGuard<'_, T> {
    m.lock().unwrap_or_else(|p| p.into_inner())
}

pub(crate) fn register(registrar: &mut dyn Registrar, mod_id: &str) {
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_server_typed::<Vec<u8>>(PayloadId(format!("{mod_id}:sm_move").into()), move |dados, ctx| {
        // Pacote errado ou sem jogador: ignora em silêncio (nunca derruba a conexão).
        let [x, y, z] = dados[..] else { return Ok(()) };
        let Ok(p) = ctx.player() else { return Ok(()) };
        let valor = [(x as i8).clamp(-100, 100), (y as i8).clamp(0, 100), (z as i8).clamp(-100, 100)];
        trava(&APERTADO).get_or_insert_with(HashMap::new).insert(p.uuid(), (valor, Instant::now()));
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

pub(crate) fn reset() {
    *trava(&APERTADO) = None;
}

/// No cliente, quando o jogo lê o teclado, o controle ou o toque.
pub(crate) fn ler(input: &MovementInput) {
    let cem = |v: f32| if v.is_finite() { (v.clamp(-1.0, 1.0) * 100.0) as i8 } else { 0 };
    let [esquerda, frente] = input.move_vector;
    trava(&AGORA).0 = [cem(-esquerda), if input.key_presses.jump { 100 } else { 0 }, cem(frente)];
}

/// A cada tick do cliente: avisa o servidor quando muda e, com algo apertado, de tempos em tempos.
pub(crate) fn tick(host: &mut dyn ClientHost) {
    let enviar = {
        let mut a = trava(&AGORA);
        a.2 += 1;
        (a.0 != a.1 || (a.0 != [0; 3] && a.2 >= REPETIR)).then(|| {
            a.1 = a.0;
            a.2 = 0;
            a.0
        })
    };
    if let Some(v) = enviar
        && let Some(t) = TOKEN.read().unwrap_or_else(|p| p.into_inner()).as_ref()
    {
        let _ = t.send(host, &v.iter().map(|b| *b as u8).collect::<Vec<u8>>());
    }
}

pub fn move_input(h: &dyn Host, e: Ent) -> V3 {
    let Some(p) = jogador(h, e) else { return [0.0; 3] };
    match trava(&APERTADO).as_ref().and_then(|m| m.get(&p.uuid())) {
        Some((v, quando)) if quando.elapsed() < VALE => v.map(|b| f64::from(b) / 100.0),
        _ => [0.0; 3],
    }
}
