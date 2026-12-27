//! O item na mão dos mobs com modelo Bedrock ([visual.held_item] e [visual.offhand_item]).
//! O jogo não informa o item no desenho do mob: o desenho pede, e o tick do cliente lê a mão de
//! quem foi pedido. Copiado para o mod como `src/sm_mao.rs`.

use std::collections::HashMap;
use std::sync::{Mutex, PoisonError, RwLock};

use mod_api::{BlockEntityDrawContext, ClientHost, EntityRenderState, Hand, ItemDisplayContext, ItemStack, LivingRef};

/// Quantos ticks um mob que saiu da tela continua sendo lido.
const ESPERA: u8 = 40;

/// Onde e como o item aparece, a partir do pivô do osso.
pub struct Ajuste {
    pub secundaria: bool,
    pub lugar: [f32; 3],
    pub giro: [f32; 3],
    pub escala: f32,
    pub modo: ItemDisplayContext,
}

static PEDIDOS: Mutex<Option<HashMap<u32, u8>>> = Mutex::new(None); // devtools: processo
static MAOS: RwLock<Option<HashMap<(u32, bool), ItemStack>>> = RwLock::new(None); // devtools: processo

pub fn client_tick(host: &dyn ClientHost) {
    let ids: Vec<u32> = {
        let mut g = PEDIDOS.lock().unwrap_or_else(PoisonError::into_inner);
        let pedidos = g.get_or_insert_with(HashMap::new);
        pedidos.retain(|_, t| {
            *t -= 1;
            *t > 0
        });
        pedidos.keys().copied().collect()
    };
    let mut novas = HashMap::new();
    for id in ids {
        let Some(e) = host.entity(id) else { continue };
        for (hand, secundaria) in [(Hand::Main, false), (Hand::Off, true)] {
            if let Some(Some(s)) = LivingRef::new(e).with_hand_item(host, hand, |s| s.project()) {
                novas.insert((id, secundaria), s);
            }
        }
    }
    *MAOS.write().unwrap_or_else(PoisonError::into_inner) = Some(novas);
}

pub fn desenhar(e: &EntityRenderState, draw: &mut dyn BlockEntityDrawContext, a: &Ajuste) {
    PEDIDOS.lock().unwrap_or_else(PoisonError::into_inner).get_or_insert_with(HashMap::new).insert(e.id, ESPERA);
    let maos = MAOS.read().unwrap_or_else(PoisonError::into_inner);
    let Some(item) = maos.as_ref().and_then(|m| m.get(&(e.id, a.secundaria))) else { return };
    draw.push();
    draw.translate(a.lugar);
    for (eixo, graus) in [[0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]].into_iter().zip([a.giro[2], a.giro[1], a.giro[0]]) {
        if graus != 0.0 {
            draw.rotate_about(eixo, graus, [0.0; 3]);
        }
    }
    draw.scale([a.escala; 3]);
    let _ = draw.item(item, a.modo, None, e.id as i32);
    draw.pop();
}
