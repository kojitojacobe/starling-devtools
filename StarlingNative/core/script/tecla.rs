//! Gerado pelo StarlingNative: as teclas das funções (gatilho `key`).
//! O jogo do jogador vê a tecla e avisa o servidor, que roda a função.

use std::sync::RwLock;

use mod_api::{
    ClientHost, EntityRef, KeyConflictContext, KeyRegistration, PayloadId, Registrar, ServerHost, ToServer,
};

const MOD_ID: &str = "/*MOD*/";
/// (id, tecla padrão, chave do nome em Opções > Controles)
const TECLAS: &[(&str, &str, &str)] = &[/*TECLAS*/];

static TOKEN: RwLock<Option<ToServer<Vec<u8>>>> = RwLock::new(None); // devtools: registro (uma vez)

pub fn register(registrar: &mut dyn Registrar, despachar: fn(&mut dyn ServerHost, EntityRef, usize)) {
    for (id, tecla, nome) in TECLAS {
        let _ = registrar
            .register_key_mapping(KeyRegistration::new(id, tecla).label(nome).context(KeyConflictContext::InGame));
    }
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_server_typed::<Vec<u8>>(PayloadId(format!("{MOD_ID}:sm_key").into()), move |dados, ctx| {
        // Pacote errado ou sem jogador: ignora em silêncio (nunca derruba a conexão).
        let [i] = dados[..] else { return Ok(()) };
        if usize::from(i) >= TECLAS.len() {
            return Ok(());
        }
        let Ok(p) = ctx.player() else { return Ok(()) };
        let Ok(h) = ctx.server_host() else { return Ok(()) };
        despachar(h, p.entity(), usize::from(i));
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

/// A cada tick do cliente: uma tecla apertada vira um aviso, mesmo se o jogo juntou várias batidas.
pub fn tick(host: &mut dyn ClientHost) {
    for (i, (id, ..)) in TECLAS.iter().enumerate() {
        let Ok(tecla) = host.mod_key_mapping(MOD_ID, id) else { continue };
        let mut apertou = false;
        while matches!(tecla.consume_click(host), Ok(true)) {
            apertou = true;
        }
        if apertou && let Some(t) = TOKEN.read().unwrap_or_else(|p| p.into_inner()).as_ref() {
            let _ = t.send(host, &vec![i as u8]);
        }
    }
}
