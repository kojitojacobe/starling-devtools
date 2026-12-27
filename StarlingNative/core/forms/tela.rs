//! Gerado pelo StarlingNative: os menus de behavior/forms/ com [screen], desenhados com as texturas do starmod.
//! O toque volta ao servidor como o botão do menu e entra na fila; quem confere é o sm_form::resposta.
#![allow(dead_code)] // cada mod usa só parte

use std::sync::{Arc, Mutex, PoisonError};

use mod_api::{
    ClientHost, DrawContext, EntityRef, Flow, Host, Identifier, MenuScreen, MenuScreenFrame, MenuScreenLayout, MenuScreenOpen, ModMenuOpen,
    Registrar, ServerHost, SoundPlay, Text,
};

const MENU: &str = "/*MOD*/:form";

type Parte = [f32; 4];

pub(crate) struct Tela {
    menu: usize,
    textura: &'static str,
    tamanho: [f32; 2],
    area: Parte,
    titulo: &'static str,
    titulo_em: [f32; 2],
    texto_em: [f32; 2],
    cor: u32,
    cor_botao: u32,
    /// Onde ficam os botões mostrados, na ordem; e os desenhos: normal, com o ponteiro em cima e vazio.
    lugares: &'static [Parte],
    desenhos: [Parte; 3],
    textos: &'static [&'static str],
    itens: &'static [(&'static str, [f32; 2])],
}

static TELAS: &[Tela] = &[/*TELAS*/];

/// Os toques que chegaram, até o próximo tick: (jogador, botão).
static TOQUES: Mutex<Vec<(u128, i32)>> = Mutex::new(Vec::new()); // devtools: processo

struct Porteiro;

#[mod_api::sunrise_part]
impl mod_api::MenuPart for Porteiro {
    /// `Cancel` aceita o botão.
    fn menu_button_valid(&self, _: &dyn Host, event: &mut mod_api::MenuButtonValidEvent<'_>) -> Flow {
        if (0..64).contains(&event.id) { Flow::Cancel } else { Flow::Continue }
    }

    fn menu_button(&self, event: &mut mod_api::MenuButtonEvent<'_>) {
        let mut fila = TOQUES.lock().unwrap_or_else(PoisonError::into_inner);
        if fila.len() < 256 {
            fila.push((event.context.player, event.context.id));
        }
    }
}

pub(crate) fn register(registrar: &mut dyn Registrar) {
    let fabrica = |_: &dyn ClientHost, open: MenuScreenOpen<'_>| {
        let (&qual, resto) = open.extra.split_first()?;
        let (mascara, texto) = resto.split_at_checked(8)?;
        let t = TELAS.get(usize::from(qual))?;
        let mascara = u64::from_le_bytes(mascara.try_into().ok()?);
        let botoes: Vec<usize> = (0..t.textos.len()).filter(|i| mascara >> i & 1 == 1).collect();
        Some(montar(t, botoes, String::from_utf8_lossy(texto).into_owned()))
    };
    if let Err(e) = registrar.register_menu_screen(MENU, Arc::new(fabrica)) {
        eprintln!("[/*MOD*/] tela dos menus recusada: {e}");
    }
    registrar.menu_part(MENU, Porteiro);
}

pub(crate) fn tela_de(menu: usize) -> Option<(usize, &'static Tela)> {
    TELAS.iter().enumerate().find(|(_, t)| t.menu == menu)
}

/// Abre a tela; `botoes` são os índices que aparecem.
pub(crate) fn abrir(h: &mut dyn ServerHost, e: EntityRef, qual: usize, texto: &str, botoes: &[usize]) -> bool {
    let Some(player) = e.uuid(h).and_then(|u| h.player(u)) else { return false };
    let Some(menu) = h.menu_keys().into_iter().find(|&k| k.id(&*h).is_some_and(|n| *n == *MENU)) else { return false };
    let mascara = botoes.iter().fold(0u64, |m, &b| m | 1 << b);
    let mut pedido = ModMenuOpen::new(menu, Text::literal(TELAS[qual].titulo));
    pedido.extra = vec![qual as u8];
    pedido.extra.extend(mascara.to_le_bytes());
    pedido.extra.extend(texto.chars().take(1000).collect::<String>().into_bytes());
    matches!(player.open_mod_menu(h, pedido), Ok(Some(_)))
}

pub(crate) fn toques() -> Vec<(u128, i32)> {
    std::mem::take(&mut *TOQUES.lock().unwrap_or_else(PoisonError::into_inner))
}

/// Fecha a tela depois da resposta, como os menus do jogo.
pub(crate) fn fechar(h: &mut dyn ServerHost, uuid: u128) {
    if let Some(m) = h.player(uuid).and_then(|p| p.container_menu(&*h)) {
        m.close_container(h);
    }
}

pub(crate) fn reset() {
    toques();
}

fn dentro(a: Parte, p: [f32; 2]) -> bool {
    p[0] >= a[0] && p[0] < a[0] + a[2] && p[1] >= a[1] && p[1] < a[1] + a[3]
}

/// Qual dos lugares com botão está embaixo do ponteiro.
fn lugar_em(lugares: &[Parte], botoes: usize, p: [f32; 2]) -> Option<usize> {
    lugares.iter().take(botoes).position(|&a| dentro(a, p))
}

fn montar(t: &'static Tela, botoes: Vec<usize>, texto: String) -> MenuScreen {
    let quantos = botoes.clone();
    let layout = MenuScreenLayout { width: t.tamanho[0], height: t.tamanho[1], own_labels: true, own_background: true, ..Default::default() };
    MenuScreen::new(layout)
        .with_draw(move |host, frame, draw| desenhar(t, &botoes, &texto, host, &frame, draw))
        .with_click(move |host, frame, direito| {
            let i = if direito { None } else { lugar_em(t.lugares, quantos.len(), frame.at) }?;
            let _ = host.play_local_sound(&SoundPlay::ui("minecraft:ui.button.click"), 0);
            Some(quantos[i] as i32)
        })
}

/// O texto pode ser uma chave de idioma.
fn traduzir(host: &dyn ClientHost, texto: &str) -> String {
    host.translate(texto).unwrap_or_else(|| texto.to_string())
}

fn desenhar(t: &Tela, botoes: &[usize], texto: &str, host: &dyn ClientHost, frame: &MenuScreenFrame<'_>, draw: &mut dyn DrawContext) {
    let [ox, oy] = frame.origin;
    draw.sprite(t.textura, t.area, [ox, oy, t.tamanho[0], t.tamanho[1]], None);
    draw.text(&traduzir(host, t.titulo), [ox + t.titulo_em[0], oy + t.titulo_em[1]], t.cor, false);
    for (n, linha) in traduzir(host, texto).lines().enumerate() {
        let cabe = (t.tamanho[0] - t.texto_em[0] - 6.0).max(1.0);
        let escala = (cabe / draw.text_width(linha).max(1.0)).min(1.0);
        draw.text_scaled(linha, [ox + t.texto_em[0], oy + t.texto_em[1] + 10.0 * n as f32], escala, t.cor, false);
    }
    for (id, [x, y]) in t.itens {
        if let Some(item) = Identifier::parse(id).ok().and_then(|i| host.item_key(&i)) {
            draw.item(item, [ox + x, oy + y], 16.0);
        }
    }
    let sobre = lugar_em(t.lugares, botoes.len(), frame.at);
    for (n, &[x, y, w, h]) in t.lugares.iter().enumerate() {
        let desenho = if n >= botoes.len() { 2 } else { usize::from(sobre == Some(n)) };
        draw.sprite(t.textura, t.desenhos[desenho], [ox + x, oy + y, w, h], None);
        let Some(&b) = botoes.get(n) else { continue };
        let nome = traduzir(host, t.textos[b]);
        let largura = draw.text_width(&nome);
        let escala = ((w - 8.0) / largura.max(1.0)).min(1.0);
        let at = [ox + x + (w - largura * escala) / 2.0, oy + y + (h - 8.0 * escala) / 2.0];
        draw.text_scaled(&nome, at, escala, t.cor_botao, true);
    }
}

#[cfg(test)]
mod testes {
    use super::*;

    #[test]
    fn toque_so_onde_ha_botao() {
        let l = [[60.0, 14.0, 108.0, 19.0], [60.0, 33.0, 108.0, 19.0]];
        assert_eq!(lugar_em(&l, 2, [70.0, 40.0]), Some(1));
        assert_eq!(lugar_em(&l, 1, [70.0, 40.0]), None);
        assert_eq!(lugar_em(&l, 2, [10.0, 20.0]), None);
    }
}
