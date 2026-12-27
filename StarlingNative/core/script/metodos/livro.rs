//! Gerado pelo StarlingNative: os livros de behavior/books/ (:open_book).
//! O servidor manda só o número do livro e os capítulos que o jogador tem; o resto é do cliente.
#![allow(dead_code)] // cada mod usa só parte

use std::sync::{Arc, Mutex, PoisonError};
use std::time::{SystemTime, UNIX_EPOCH};

use mod_api::{
    ClientHost, DrawContext, Identifier, MenuScreen, MenuScreenFrame, MenuScreenLayout, MenuScreenOpen, ModMenuOpen, Registrar,
    ServerHost, SoundPlay, Text,
};

use crate::sm_rt::Ent;

const MENU: &str = "/*MOD*/:book";

type Parte = (&'static str, [f32; 4]);

struct Livro {
    nome: &'static str,
    textura: &'static str,
    tamanho: [f32; 2],
    area: [f32; 4],
    cor: u32,
    cor_titulo: u32,
    som: &'static str,
    /// capítulo, próxima e anterior, cada um com o desenho de quando o ponteiro está em cima; ou vazio
    botoes: &'static [Parte],
    capitulos: &'static [Capitulo],
}

struct Capitulo {
    id: &'static str,
    paginas: usize,
    /// (página, sprite, parte do PNG, lugar no livro)
    imagens: &'static [(usize, &'static str, [f32; 4], [f32; 4])],
    /// (página, itens que se alternam, lugar, tamanho)
    itens: &'static [(usize, &'static [&'static str], [f32; 2], f32)],
}

static LIVROS: &[Livro] = &[/*LIVROS*/];

/// O alto e a borda do livro.
const MARGEM: f32 = 15.0;
/// A letra tem 0,945 do tamanho normal, como no livro do Ice and Fire original.
const LETRA: f32 = 0.945;
const LINHA: f32 = 10.0 * LETRA;
const BOTAO: [f32; 2] = [160.0, 32.0];
const PASSO: f32 = 40.0;
const SETA: [f32; 2] = [23.0, 10.0];

#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Lugar {
    /// A posição na lista dos capítulos do jogador; None = índice.
    capitulo: Option<usize>,
    pagina: usize,
}

#[derive(Clone, Copy, Debug, PartialEq)]
enum Toque {
    Capitulo(usize),
    Proxima,
    Anterior,
}

pub(crate) fn register(registrar: &mut dyn Registrar) {
    let fabrica = |_: &dyn ClientHost, open: MenuScreenOpen<'_>| {
        let (&livro, capitulos) = open.extra.split_first()?;
        let l = LIVROS.get(usize::from(livro))?;
        let tem: Vec<usize> = capitulos.iter().map(|&c| usize::from(c)).filter(|&c| c < l.capitulos.len()).collect();
        Some(tela(l, tem))
    };
    if let Err(e) = registrar.register_menu_screen(MENU, Arc::new(fabrica)) {
        eprintln!("[/*MOD*/] tela dos livros recusada: {e}");
    }
}

/// `capitulos`: os id separados por vírgula; vazio mostra todos.
pub fn open_book(h: &mut dyn ServerHost, e: Ent, livro: usize, capitulos: &str) -> bool {
    let (Some(l), Some(uuid)) = (LIVROS.get(livro), e.and_then(|e| e.uuid(h))) else { return false };
    let Some(player) = h.player(uuid) else { return false };
    let Some(menu) = h.menu_keys().into_iter().find(|&k| k.id(&*h).is_some_and(|n| *n == *MENU)) else { return false };
    let quais: Vec<&str> = capitulos.split(',').map(str::trim).filter(|c| !c.is_empty()).collect();
    let mut pedido = ModMenuOpen::new(menu, Text::translate(format!("/*MOD*/.book.{}", l.nome), vec![]));
    pedido.extra = vec![livro as u8];
    pedido.extra.extend(l.capitulos.iter().enumerate().filter(|(_, c)| quais.is_empty() || quais.contains(&c.id)).map(|(i, _)| i as u8));
    matches!(player.open_mod_menu(h, pedido), Ok(Some(_)))
}

fn dentro(a: [f32; 4], p: [f32; 2]) -> bool {
    p[0] >= a[0] && p[0] < a[0] + a[2] && p[1] >= a[1] && p[1] < a[1] + a[3]
}

impl Livro {
    fn linhas_do_indice(&self) -> usize {
        ((self.tamanho[1] - 45.0) / PASSO).max(1.0) as usize
    }

    fn por_pagina(&self) -> usize {
        self.linhas_do_indice() * 2
    }

    /// Linhas de texto em cada lado do livro.
    fn linhas(&self) -> usize {
        ((self.tamanho[1] - 45.0) / 10.0).max(1.0) as usize
    }

    fn botao(&self, i: usize) -> [f32; 4] {
        let x = if i % 2 == 0 { MARGEM } else { self.tamanho[0] / 2.0 + 20.0 };
        [x, 10.0 + PASSO * (i / 2) as f32, BOTAO[0], BOTAO[1]]
    }

    fn setas(&self) -> [([f32; 4], Toque); 2] {
        let y = self.tamanho[1] - 30.0;
        [([self.tamanho[0] - 33.0, y, SETA[0], SETA[1]], Toque::Proxima), ([MARGEM, y, SETA[0], SETA[1]], Toque::Anterior)]
    }

    fn tem_proxima(&self, l: Lugar, tem: &[usize]) -> bool {
        match l.capitulo {
            None => (l.pagina + 1) * self.por_pagina() < tem.len(),
            Some(c) => tem.get(c).is_some_and(|&c| l.pagina + 1 < self.capitulos[c].paginas),
        }
    }

    fn toque(&self, l: Lugar, tem: &[usize], p: [f32; 2]) -> Option<Toque> {
        // as setas são pequenas para o dedo: a área do toque é maior que o desenho
        let folga = 6.0;
        let seta = self.setas().into_iter().find(|&(a, _)| dentro([a[0] - folga, a[1] - folga, a[2] + 2.0 * folga, a[3] + 2.0 * folga], p));
        match seta {
            Some((_, Toque::Proxima)) if self.tem_proxima(l, tem) => return Some(Toque::Proxima),
            Some((_, Toque::Anterior)) if l.capitulo.is_some() || l.pagina > 0 => return Some(Toque::Anterior),
            _ => {}
        }
        if l.capitulo.is_some() {
            return None;
        }
        let primeiro = l.pagina * self.por_pagina();
        (0..self.por_pagina()).find(|&i| primeiro + i < tem.len() && dentro(self.botao(i), p)).map(|i| Toque::Capitulo(primeiro + i))
    }

    /// Voltar da primeira página de um capítulo leva ao índice, na página dele.
    fn mudar(&self, l: Lugar, t: Toque) -> Lugar {
        match (t, l.capitulo) {
            (Toque::Capitulo(c), _) => Lugar { capitulo: Some(c), pagina: 0 },
            (Toque::Proxima, _) => Lugar { pagina: l.pagina + 1, ..l },
            (Toque::Anterior, Some(c)) if l.pagina == 0 => Lugar { capitulo: None, pagina: c / self.por_pagina() },
            (Toque::Anterior, _) => Lugar { pagina: l.pagina.saturating_sub(1), ..l },
        }
    }

    /// Quanto o livro encolhe para caber na tela, e o canto dele.
    fn encaixe(&self, tela: [i32; 2]) -> (f32, [f32; 2]) {
        let [w, h] = [tela[0] as f32, tela[1] as f32];
        let s = (w / self.tamanho[0]).min(h / self.tamanho[1]).clamp(0.05, 1.0);
        (s, [((w - self.tamanho[0] * s) / 2.0).floor(), ((h - self.tamanho[1] * s) / 2.0).floor()])
    }
}

fn tela(l: &'static Livro, tem: Vec<usize>) -> MenuScreen {
    let lugar = Arc::new(Mutex::new(Lugar::default()));
    let tem = Arc::new(tem);
    let (lugar2, tem2) = (lugar.clone(), tem.clone());
    let layout = MenuScreenLayout { width: l.tamanho[0], height: l.tamanho[1], own_labels: true, own_background: true, ..Default::default() };
    MenuScreen::new(layout)
        .with_draw(move |host, frame, draw| {
            let onde = *lugar.lock().unwrap_or_else(PoisonError::into_inner);
            desenhar(l, onde, &tem, host, &frame, draw);
        })
        .with_click(move |host, frame, direito| {
            let mut onde = lugar2.lock().unwrap_or_else(PoisonError::into_inner);
            let t = if direito { None } else { l.toque(*onde, &tem2, ponteiro(l, &frame)) }?;
            *onde = l.mudar(*onde, t);
            let _ = host.play_local_sound(&SoundPlay::ui(l.som), 0);
            None
        })
}

/// O ponteiro nas medidas do livro.
fn ponteiro(l: &Livro, frame: &MenuScreenFrame<'_>) -> [f32; 2] {
    let (s, o) = l.encaixe(frame.gui_size);
    [(frame.origin[0] + frame.at[0] - o[0]) / s, (frame.origin[1] + frame.at[1] - o[1]) / s]
}

fn traduzir(host: &dyn ClientHost, chave: &str) -> String {
    host.translate(chave).unwrap_or_else(|| chave.to_string())
}

fn desenhar(l: &'static Livro, onde: Lugar, tem: &[usize], host: &dyn ClientHost, frame: &MenuScreenFrame<'_>, draw: &mut dyn DrawContext) {
    let (s, o) = l.encaixe(frame.gui_size);
    let rect = |a: [f32; 4]| [o[0] + a[0] * s, o[1] + a[1] * s, a[2] * s, a[3] * s];
    draw.sprite(l.textura, l.area, rect([0.0, 0.0, l.tamanho[0], l.tamanho[1]]), None);
    let sobre = l.toque(onde, tem, ponteiro(l, frame));
    let base = format!("/*MOD*/.book.{}", l.nome);

    match onde.capitulo.and_then(|c| tem.get(c)).map(|&c| &l.capitulos[c]) {
        Some(c) => {
            for (_, sprite, parte, lugar) in c.imagens.iter().filter(|i| i.0 == onde.pagina) {
                draw.sprite(sprite, *parte, rect(*lugar), None);
            }
            let segundo = SystemTime::now().duration_since(UNIX_EPOCH).map_or(0, |d| d.as_secs() as usize);
            for (_, ids, [x, y], tamanho) in c.itens.iter().filter(|i| i.0 == onde.pagina) {
                if let Some(item) = Identifier::parse(ids[segundo % ids.len()]).ok().and_then(|i| host.item_key(&i)) {
                    draw.item(item, [o[0] + x * s, o[1] + y * s], tamanho * s);
                }
            }
            let lado = l.tamanho[0] / 2.0 - 30.0;
            let titulo = traduzir(host, &format!("{base}.{}", c.id));
            let t = (lado / draw.text_width(&titulo).max(1.0)).min(2.0);
            draw.text_scaled(&titulo, [o[0] + 20.0 * s, o[1] + 4.0 * s], t * s, l.cor_titulo, false);
            for (n, linha) in traduzir(host, &format!("{base}.{}.{}", c.id, onde.pagina)).lines().enumerate() {
                let linha = linha.trim_end();
                if linha.is_empty() {
                    continue;
                }
                let (x, y) = if n < l.linhas() {
                    (MARGEM, 24.0 + LINHA * n as f32)
                } else {
                    (l.tamanho[0] / 2.0 + 13.0, 14.5 + LINHA * (n - l.linhas()) as f32)
                };
                // uma tradução comprida encolhe para não passar da página
                let t = (lado / draw.text_width(linha).max(1.0)).min(LETRA);
                draw.text_scaled(linha, [o[0] + x * s, o[1] + y * s], t * s, l.cor, false);
            }
        }
        None => {
            let primeiro = onde.pagina * l.por_pagina();
            for (i, &c) in tem.iter().skip(primeiro).take(l.por_pagina()).enumerate() {
                let a = l.botao(i);
                let em_cima = sobre == Some(Toque::Capitulo(primeiro + i));
                parte(l, usize::from(em_cima), rect(a), em_cima, draw);
                let nome = traduzir(host, &format!("{base}.{}", l.capitulos[c].id));
                let largura = draw.text_width(&nome);
                let t = ((a[2] - 16.0) / largura.max(1.0)).min(1.0);
                let at = [o[0] + (a[0] + (a[2] - largura * t) / 2.0) * s, o[1] + (a[1] + (a[3] - 8.0 * t) / 2.0) * s];
                draw.text_scaled(&nome, at, t * s, 0xFFFF_FFFF, true);
            }
        }
    }
    for (i, (a, t)) in l.setas().into_iter().enumerate() {
        let vale = if t == Toque::Proxima { l.tem_proxima(onde, tem) } else { onde.capitulo.is_some() || onde.pagina > 0 };
        if vale {
            parte(l, 2 + 2 * i + usize::from(sobre == Some(t)), rect(a), sobre == Some(t), draw);
        }
    }
}

/// O desenho de um botão; sem [buttons], um retângulo.
fn parte(l: &Livro, qual: usize, r: [f32; 4], em_cima: bool, draw: &mut dyn DrawContext) {
    match l.botoes.get(qual) {
        Some((sprite, area)) => {
            draw.sprite(sprite, *area, r, None);
        }
        None => draw.fill(r, if em_cima { 0xFF8A_7A5A } else { 0xFF5A_4E3A }),
    }
}

#[cfg(test)]
mod testes {
    use super::*;

    #[test]
    fn paginas_e_toques() {
        let l = Livro { nome: "t", textura: "", tamanho: [390.0, 245.0], area: [0.0; 4], cor: 0, cor_titulo: 0, som: "", botoes: &[], capitulos: &[] };
        assert_eq!((l.por_pagina(), l.linhas()), (10, 20));
        let tem: Vec<usize> = (0..12).collect();
        let i = Lugar::default();
        assert_eq!(l.toque(i, &tem, [20.0, 15.0]), Some(Toque::Capitulo(0)));
        assert_eq!(l.toque(i, &tem, [230.0, 55.0]), Some(Toque::Capitulo(3)));
        assert_eq!(l.toque(i, &tem, [360.0, 218.0]), Some(Toque::Proxima));
        assert_eq!(l.toque(i, &tem, [20.0, 218.0]), None);
        let dois = l.mudar(i, Toque::Proxima);
        let c = l.mudar(dois, l.toque(dois, &tem, [230.0, 15.0]).unwrap());
        assert_eq!(c, Lugar { capitulo: Some(11), pagina: 0 });
        assert_eq!(l.mudar(c, Toque::Anterior), dois);
        let (s, o) = l.encaixe([320, 180]);
        assert!(s < 0.74 && o[0] >= 0.0 && o[1] >= 0.0);
    }
}
