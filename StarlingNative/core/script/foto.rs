//! Fotos do StarlingNative (`jogador:take_photo(...)`). Copiado para o mod como `src/sm_foto.rs`
//! só quando um script tira foto; não edite no mod gerado.
//!
//! Como funciona:
//! - o servidor "fotografa" lançando 128 x 128 raios a partir dos olhos do jogador
//!   (`LevelRef::clip`) e pinta cada pixel com a cor de mapa do bloco atingido
//!   (`BlockStates::map_color`), mais escuro conforme a face e a luz; mobs entram como silhueta;
//! - o trabalho é dividido em alguns ticks (LINHAS_POR_TICK) para não travar o servidor;
//! - a foto é um `minecraft:filled_map` com um `map_id` próprio e os pixels guardados no próprio
//!   item (`minecraft:custom_data`). Nada fica no mundo: a foto vai junto com o item;
//! - o jogo não conhece esse mapa (`send_map` não salva nada), então o mod manda a imagem a cada
//!   jogador que tem a foto por perto: na mão de alguém ou numa moldura (VISTO_A_CADA ticks).
//! - F2 (`on_screenshot` de item): o cliente recorta o centro da captura da tela, reduz para
//!   128 x 128 nas cores de mapa e manda ao servidor (`register`/`screenshot`). Durante o
//!   on_screenshot, take_photo e take_photo_into usam esse quadro em vez dos raios.
#![allow(dead_code, clippy::all)]

use std::collections::{HashMap, HashSet};
use std::sync::{Mutex, RwLock};

use mod_api::{
    BlockFace, ClientHost, DrawContext, GuiBlitRegion, Identifier, PermissionLevel, ToClient, Wire, ClipBlock, ClipFluid, ClipOutcome, CollisionContext, Compound, EntityRef, Flow, Hand,
    Host, HostBlockStates, JavaString, LevelRef, LightLayer, PayloadId, Registrar, ScreenshotEvent, ServerHost, Tag,
    Text, ToServer,
};

use crate::sm_rt::{Ent, V3};

mod flagra;

const LADO: usize = 128;
/// Linhas da imagem por tick: 8 = a foto fica pronta em 16 ticks (0,8 s).
const LINHAS_POR_TICK: usize = 8;
/// Chave dentro de `minecraft:custom_data` onde ficam os 16384 pixels.
const CHAVE: &str = "starlingnative_photo";
/// Geração da foto: 0 original, 1 cópia, 2 cópia de cópia.
const GERACAO: &str = "starlingnative_generation";
/// Os mapas do mundo contam a partir de 0; as fotos ficam bem longe deles.
const BASE_ID: i32 = 1_500_000_000;
/// De quantos em quantos ticks o mod confere quem precisa receber a imagem de uma foto.
const VISTO_A_CADA: u64 = 10;
/// Distância em que fotos na mão de alguém ou em molduras são mandadas ao jogador.
const RAIO_VISTO: f64 = 64.0;
/// Campo de visão vertical e horizontal (a foto é quadrada).
const FOV_GRAUS: f64 = 70.0;

// Ids de `MapColor` (MapColor.java).
const NONE: u8 = 0;
const WOOL: u8 = 3;
const SNOW: u8 = 8;
const STONE: u8 = 11;
const WATER: u8 = 12;
const COLOR_PINK: u8 = 20;
const COLOR_GRAY: u8 = 21;
const COLOR_LIGHT_GRAY: u8 = 22;
const COLOR_LIGHT_BLUE: u8 = 17;
const COLOR_LIGHT_GREEN: u8 = 19;
const COLOR_CYAN: u8 = 23;
const COLOR_BLUE: u8 = 25;
const COLOR_BROWN: u8 = 26;
const COLOR_GREEN: u8 = 27;
const COLOR_BLACK: u8 = 29;
const NETHER: u8 = 35;
const TERRACOTTA_WHITE: u8 = 36;

struct Trabalho {
    jogador: u128,
    olho: V3,
    frente: V3,
    direita: V3,
    cima: V3,
    alcance: f64,
    preto_e_branco: bool,
    exposicao: f64,
    filtro: String,
    modelo: String,
    nome: String,
    linha: usize,
    pixels: Vec<u8>,
    /// Caixas dos seres vivos à vista quando a foto foi tirada (silhuetas), com a cor de cada um.
    mobs: Vec<([[f64; 3]; 2], u8)>,
    /// None: a foto vai pronta para o inventário. Some((mão, item)): vira uma pose guardada no
    /// item daquela mão (um filme), se ele ainda for o mesmo item quando a foto ficar pronta.
    destino: Option<(String, String)>,
    /// Quem aparece, com corpo de verdade: só nas fotos tiradas de outro ponto. O primeiro é o fotografado.
    corpos: Vec<Corpo>,
    /// A imagem dessas fotos antes de revelar: a luz e a distância de cada pixel.
    luzes: Vec<flagra::Cor>,
    fundo: Vec<f32>,
    /// O que sai escrito no canto (a data); vazio = nada.
    carimbo: String,
    /// Some(id do starmod): a foto fica escondida nos dados do jogador (take_photo_from).
    escondida: Option<String>,
}

/// Um corpo feito de caixas, em pixels do modelo: x para a esquerda dele, y para cima, z para a frente.
struct Corpo {
    pos: V3,
    giro: f64,
    /// Blocos por pixel, de lado e de altura.
    escala: [f64; 2],
    partes: Vec<([[f64; 3]; 2], Parte, flagra::Cor)>,
}

#[derive(Clone, Copy, PartialEq)]
enum Parte {
    Liso,
    Cabeca,
    /// Manga curta: abaixo dela, pele.
    Braco,
    Perna,
}

static FILA: Mutex<Vec<Trabalho>> = Mutex::new(Vec::new()); // devtools: reset() no server_stopped
/// Que fotos (map_id) cada jogador já recebeu nesta dimensão.
static ENVIADAS: Mutex<Option<HashMap<u128, HashSet<i32>>>> = Mutex::new(None); // devtools: reset()
/// O quadro do F2 que chegou agora, só enquanto o on_screenshot roda: (jogador, pixels).
static QUADRO: Mutex<Option<(u128, Vec<u8>)>> = Mutex::new(None); // devtools: esvaziado no fim do handler
/// O pacote cliente -> servidor com o quadro (16384 cores de mapa).
static TOKEN: RwLock<Option<ToServer<Vec<u8>>>> = RwLock::new(None); // devtools: registro (uma vez)
/// Parte da captura que vira foto: o maior quadrado no centro, menos esta margem de cada lado
/// (fica dentro de um visor desenhado com layout "fit").
const MARGEM: f64 = 0.10;

pub fn reset() {
    FILA.lock().unwrap_or_else(|p| p.into_inner()).clear();
    *ENVIADAS.lock().unwrap_or_else(|p| p.into_inner()) = None;
    *VISTA_ENVIADA.lock().unwrap_or_else(|p| p.into_inner()) = None;
}

/// O jogador saiu, renasceu ou mudou de dimensão: o cliente esquece os mapas, então manda de novo.
pub fn esquecer(jogador: u128) {
    if let Some(m) = ENVIADAS.lock().unwrap_or_else(|p| p.into_inner()).as_mut() {
        m.remove(&jogador);
    }
    if let Some(m) = VISTA_ENVIADA.lock().unwrap_or_else(|p| p.into_inner()).as_mut() {
        m.remove(&jogador);
    }
}

fn novo_id() -> i32 {
    BASE_ID + (crate::sm_rt::rand01() * 500_000_000.0) as i32
}

// ------------------------------------------------------------------ vetores

fn sub(a: V3, b: V3) -> V3 {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}
fn add(a: V3, b: V3) -> V3 {
    [a[0] + b[0], a[1] + b[1], a[2] + b[2]]
}
fn mul(a: V3, k: f64) -> V3 {
    [a[0] * k, a[1] * k, a[2] * k]
}
fn cross(a: V3, b: V3) -> V3 {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}
fn norm(a: V3) -> V3 {
    let l = (a[0] * a[0] + a[1] * a[1] + a[2] * a[2]).sqrt();
    if l < 1e-9 { [0.0, 0.0, 1.0] } else { mul(a, 1.0 / l) }
}

// ------------------------------------------------------------------ tirar a foto

/// Começa uma foto do que o jogador `e` está vendo. Ela chega ao inventário dele em 16 ticks.
/// `modelo`: item cujo visual a foto usa no inventário ("" = o de mapa); `nome`: nome do item.
/// False se `e` não é um jogador ou se ele já tem uma foto sendo revelada.
pub fn take_photo(h: &mut dyn ServerHost, e: Ent, modelo: &str, preto_e_branco: bool, nome: &str, alcance: f64,
                  exposicao: f64, filtro: &str) -> bool {
    comecar(h, e, modelo, preto_e_branco, nome, alcance, (exposicao, filtro), None)
}

/// Fotografa e guarda a foto como uma pose no item da mão `m` ("main" ou "off"), um filme por
/// exemplo. False se o item já tem `limite` poses, se a mão está vazia ou se já há foto sendo revelada.
pub fn take_photo_into(h: &mut dyn ServerHost, e: Ent, m: &str, preto_e_branco: bool, alcance: f64, limite: f64,
                       exposicao: f64, filtro: &str) -> bool {
    let Some(stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    if poses(&stack).len() as f64 >= limite.max(1.0) {
        return false;
    }
    let item = crate::sm_rt::stack_id(&*h, &stack);
    comecar(h, e, "", preto_e_branco, "", alcance, (exposicao, filtro), Some((m.to_string(), item)))
}

fn comecar(h: &mut dyn ServerHost, e: Ent, modelo: &str, preto_e_branco: bool, nome: &str, alcance: f64,
           (exposicao, filtro): (f64, &str), destino: Option<(String, String)>) -> bool {
    let Some(e) = e else { return false };
    let Some(p) = h.living(e).and_then(|l| l.player(&*h)) else { return false };
    let (Some(olho), Some(frente)) = (e.eye_position(&*h), e.view_vector(&*h)) else { return false };
    let jogador = p.uuid();
    // F2: a foto é o quadro que o cliente mandou, pronta na hora.
    let quadro = QUADRO.lock().unwrap_or_else(|p| p.into_inner()).as_ref().filter(|q| q.0 == jogador).map(|q| q.1.clone());
    if let Some(mut pixels) = quadro {
        ajustar(&*h, &mut pixels, exposicao, filtro);
        if preto_e_branco {
            self::preto_e_branco(&*h, &mut pixels);
        }
        match destino {
            None => {
                dar_foto(h, jogador, &pixels, modelo, nome, 0);
            }
            Some((m, item)) => guardar_pose(h, jogador, &m, &item, &pixels),
        }
        return true;
    }
    let fila = FILA.lock().unwrap_or_else(|p| p.into_inner());
    if fila.iter().any(|t| t.jogador == jogador) {
        return false;
    }
    let frente = norm(frente);
    // Olhando quase reto para cima ou para baixo, o "para cima" da câmera vira o norte.
    let mundo_cima = if frente[1].abs() > 0.99 { [0.0, 0.0, -1.0] } else { [0.0, 1.0, 0.0] };
    let direita = norm(cross(frente, mundo_cima));
    let cima = cross(direita, frente);
    let alcance = alcance.clamp(8.0, 128.0);
    drop(fila);
    let mobs = silhuetas(&*h, e, olho, alcance);
    FILA.lock().unwrap_or_else(|p| p.into_inner()).push(Trabalho {
        jogador,
        olho,
        frente,
        direita,
        cima,
        alcance,
        preto_e_branco,
        exposicao,
        filtro: filtro.to_string(),
        modelo: modelo.to_string(),
        nome: nome.to_string(),
        linha: 0,
        pixels: vec![0; LADO * LADO],
        mobs,
        destino,
        corpos: Vec::new(),
        luzes: Vec::new(),
        fundo: Vec::new(),
        carimbo: String::new(),
        escondida: None,
    });
    true
}

/// Fotografa às escondidas, com a câmera em `de` apontada para `ate`; o jogador `e` pode aparecer. A foto
/// não vai para o inventário: fica guardada nele, salva com o mundo, até drop_hidden_photo ou give_hidden_photo.
/// Uma foto nova toma o lugar da anterior.
pub fn take_photo_from(h: &mut dyn ServerHost, e: Ent, mod_id: &str, de: crate::sm_rt::Pt, ate: crate::sm_rt::Pt,
                       preto_e_branco: bool, exposicao: f64, carimbo: &str) -> bool {
    let (Some(olho), Some(alvo), Some(eu)) = (crate::sm_rt::pt(&*h, de), crate::sm_rt::pt(&*h, ate), e) else { return false };
    let Some(jogador) = h.living(eu).and_then(|l| l.player(&*h)).map(|p| p.uuid()) else { return false };
    if FILA.lock().unwrap_or_else(|p| p.into_inner()).iter().any(|t| t.jogador == jogador) {
        return false;
    }
    let frente = norm(sub(alvo, olho));
    let mundo_cima = if frente[1].abs() > 0.99 { [0.0, 0.0, -1.0] } else { [0.0, 1.0, 0.0] };
    let direita = norm(cross(frente, mundo_cima));
    let mut t = vazio();
    t.jogador = jogador;
    t.olho = olho;
    t.frente = frente;
    t.direita = direita;
    t.cima = cross(direita, frente);
    t.alcance = 64.0;
    t.preto_e_branco = preto_e_branco;
    t.exposicao = exposicao;
    t.luzes = vec![[0.0; 3]; LADO * LADO];
    t.fundo = vec![0.0; LADO * LADO];
    t.carimbo = carimbo.to_string();
    t.escondida = Some(mod_id.to_string());
    t.corpos.extend(pessoa(h, eu));
    t.corpos.extend(outros(&*h, eu, olho, mod_id));
    FILA.lock().unwrap_or_else(|p| p.into_inner()).push(t);
    true
}

fn chave_escondida(mod_id: &str) -> JavaString {
    JavaString::from(format!("starlingnative_photo.{mod_id}").as_str())
}

fn foto_escondida(h: &dyn Host, e: Ent, mod_id: &str) -> Option<Vec<u8>> {
    let p = h.living(e?)?.player(h)?;
    match p.persistent_data(h)?.get(&chave_escondida(mod_id)) {
        Some(Tag::ByteArray(b)) if b.len() == LADO * LADO => Some(b.clone()),
        _ => None,
    }
}

pub fn has_hidden_photo(h: &dyn Host, e: Ent, mod_id: &str) -> bool {
    foto_escondida(h, e, mod_id).is_some()
}

fn esvaziar_escondida(h: &mut dyn ServerHost, e: Ent, mod_id: &str) {
    if let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) {
        let _ = p.set_persistent_data_key(h, &chave_escondida(mod_id), None);
    }
}

/// Larga a foto escondida no ponto, como item no chão.
pub fn drop_hidden_photo(h: &mut dyn ServerHost, e: Ent, mod_id: &str, onde: crate::sm_rt::Pt, nome: &str) -> bool {
    let (Some(pixels), Some(v)) = (foto_escondida(&*h, e, mod_id), crate::sm_rt::pt(&*h, onde)) else { return false };
    let Some(level) = e.and_then(|e| e.level(&*h)) else { return false };
    let Some((stack, _)) = montar_foto(&*h, &pixels, "", nome, 0) else { return false };
    let _ = level.spawn_item(h, v[0], v[1], v[2], stack, 10);
    esvaziar_escondida(h, e, mod_id);
    true
}

/// Põe a foto escondida no inventário do jogador.
pub fn give_hidden_photo(h: &mut dyn ServerHost, e: Ent, mod_id: &str, nome: &str) -> bool {
    let Some(pixels) = foto_escondida(&*h, e, mod_id) else { return false };
    let Some(jogador) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)).map(|p| p.uuid()) else { return false };
    if !dar_foto(h, jogador, &pixels, "", nome, 0) {
        return false;
    }
    esvaziar_escondida(h, e, mod_id);
    true
}

const PELE: flagra::Cor = [0.46, 0.25, 0.16];
const CABELO: flagra::Cor = [0.035, 0.020, 0.012];

fn cor_de_mapa(h: &dyn Host, id: u8) -> flagra::Cor {
    flagra::linear(h.block_states().map_color_rgba(id * 4 + 2).unwrap_or([128; 4]))
}

/// A cor de uma peça de armadura, pelo material; None = não é armadura.
fn material(id: &str) -> Option<flagra::Cor> {
    let nome = id.rsplit(':').next().unwrap_or("");
    if !["_helmet", "_chestplate", "_leggings", "_boots"].iter().any(|f| nome.ends_with(f)) {
        return None;
    }
    Some(match nome.split('_').next().unwrap_or("") {
        "leather" => [0.20, 0.08, 0.035],
        "golden" => [0.75, 0.48, 0.06],
        "diamond" => [0.09, 0.55, 0.50],
        "netherite" => [0.045, 0.038, 0.042],
        "copper" => [0.50, 0.20, 0.11],
        "turtle" => [0.08, 0.30, 0.08],
        _ => [0.50, 0.50, 0.50],
    })
}

/// Um corpo de gente: camisa, calça, sapato e pele, nas medidas do modelo do jogo.
fn gente(pos: V3, giro: f64, escala: [f64; 2], pele: flagra::Cor, camisa: flagra::Cor, calca: flagra::Cor) -> Corpo {
    Corpo {
        pos,
        giro,
        escala,
        partes: vec![
            ([[-4.0, 24.0, -4.0], [4.0, 32.0, 4.0]], Parte::Cabeca, pele),
            ([[-4.0, 12.0, -2.0], [4.0, 24.0, 2.0]], Parte::Liso, camisa),
            ([[-8.0, 12.0, -2.0], [-4.0, 24.0, 2.0]], Parte::Braco, camisa),
            ([[4.0, 12.0, -2.0], [8.0, 24.0, 2.0]], Parte::Braco, camisa),
            ([[-4.0, 0.0, -2.0], [0.0, 12.0, 2.0]], Parte::Perna, calca),
            ([[0.0, 0.0, -2.0], [4.0, 12.0, 2.0]], Parte::Perna, calca),
        ],
    }
}

/// O fotografado: roupa padrão (a skin só existe no cliente), com a armadura que veste e o que tem na mão.
fn pessoa(h: &dyn Host, e: EntityRef) -> Option<Corpo> {
    const PIXEL: f64 = 0.9375 / 16.0;
    let baixo = if crate::sm_rt::is_crouching(h, Some(e)) { 0.84 } else { 1.0 };
    let mut c = gente(e.position(h)?, e.body_yaw(h).unwrap_or(0.0) as f64, [PIXEL, PIXEL * baixo], PELE,
                      [0.0, 0.40, 0.40], [0.045, 0.040, 0.26]);
    let veste = |onde: &str| crate::sm_rt::equipment(h, Some(e), onde);
    if let Some(cor) = material(&veste("head")) {
        c.partes.push(([[-4.8, 28.8, -4.8], [4.8, 32.9, 4.8]], Parte::Liso, cor));
        c.partes.push(([[-4.8, 24.5, -4.8], [4.8, 28.8, 1.0]], Parte::Liso, cor));
    }
    if let Some(cor) = material(&veste("chest")) {
        c.partes.push(([[-4.7, 12.0, -2.8], [4.7, 24.4, 2.8]], Parte::Liso, cor));
        c.partes.push(([[-8.8, 18.5, -2.8], [-4.0, 24.8, 2.8]], Parte::Liso, cor));
        c.partes.push(([[4.0, 18.5, -2.8], [8.8, 24.8, 2.8]], Parte::Liso, cor));
    }
    if let Some(cor) = material(&veste("legs")) {
        c.partes.push(([[-4.4, 4.0, -2.4], [4.4, 13.0, 2.4]], Parte::Liso, cor));
    }
    if let Some(cor) = material(&veste("feet")) {
        c.partes.push(([[-4.6, 0.0, -2.6], [4.6, 5.0, 2.6]], Parte::Liso, cor));
    }
    if veste("main") != "minecraft:air" {
        c.partes.push(([[-6.7, 11.0, 0.5], [-5.3, 12.4, 9.5]], Parte::Liso, [0.10, 0.065, 0.040]));
    }
    Some(c)
}

/// Os outros seres vivos por perto: gente, bichos de quatro patas ou uma caixa. Os mobs do próprio mod ficam de fora.
fn outros(h: &dyn Host, eu: EntityRef, olho: V3, mod_id: &str) -> Vec<Corpo> {
    let mut out = Vec::new();
    let Some(level) = eu.level(h) else { return out };
    const R: f64 = 40.0;
    let _ = level.visit_entities_in(h, olho.map(|v| v - R), olho.map(|v| v + R), &mut |x| {
        if out.len() >= 24 {
            return std::ops::ControlFlow::Break(());
        }
        if x.id() == eu.id() || h.living(x).is_none() || x.is_invisible(h).unwrap_or(false) {
            return std::ops::ControlFlow::Continue(());
        }
        let id = x.kind(h).and_then(|k| k.id(h)).map(|n| n.to_string()).unwrap_or_default();
        if id.split(':').next() == Some(mod_id) {
            return std::ops::ControlFlow::Continue(());
        }
        let (Some(caixa), Some(pos)) = (x.bounding_box(h), x.position(h)) else { return std::ops::ControlFlow::Continue(()) };
        let giro = x.body_yaw(h).unwrap_or(0.0) as f64;
        let (alto, largo) = (caixa[1][1] - caixa[0][1], caixa[1][0] - caixa[0][0]);
        let cor = cor_de_mapa(h, cor_do_mob(&id));
        let nome = id.rsplit(':').next().unwrap_or("");
        let escala = [0.0586_f64.min(alto / 32.0), alto / 32.0];
        out.push(match nome {
            "player" => match pessoa(h, x) {
                Some(c) => c,
                None => return std::ops::ControlFlow::Continue(()),
            },
            "villager" | "wandering_trader" | "witch" | "pillager" | "vindicator" | "evoker" => {
                gente(pos, giro, escala, PELE, [0.12, 0.060, 0.035], [0.10, 0.050, 0.030])
            }
            "zombie" | "husk" | "drowned" | "zombie_villager" => {
                gente(pos, giro, escala, [0.08, 0.22, 0.06], [0.0, 0.25, 0.26], [0.04, 0.035, 0.20])
            }
            "skeleton" | "stray" | "wither_skeleton" | "enderman" | "piglin" | "zombified_piglin" | "creaking" => {
                gente(pos, giro, escala, cor, cor, cor)
            }
            "slime" | "magma_cube" | "ghast" | "bat" | "bee" | "phantom" | "armor_stand" => Corpo {
                pos,
                giro,
                escala: [largo / 16.0, alto / 16.0],
                partes: vec![([[-8.0, 0.0, -8.0], [8.0, 16.0, 8.0]], Parte::Liso, cor)],
            },
            // Corpo, cabeça à frente e quatro patas, na proporção da caixa do bicho.
            _ => Corpo {
                pos,
                giro,
                escala: [largo / 16.0, alto / 16.0],
                partes: vec![
                    ([[-5.5, 6.5, -9.0], [5.5, 13.5, 8.0]], Parte::Liso, cor),
                    ([[-3.5, 9.5, 8.0], [3.5, 16.0, 14.0]], Parte::Liso, cor.map(|v| v * 0.85)),
                    ([[-5.0, 0.0, -8.0], [-2.0, 6.5, -5.0]], Parte::Liso, cor.map(|v| v * 0.7)),
                    ([[2.0, 0.0, -8.0], [5.0, 6.5, -5.0]], Parte::Liso, cor.map(|v| v * 0.7)),
                    ([[-5.0, 0.0, 4.0], [-2.0, 6.5, 7.0]], Parte::Liso, cor.map(|v| v * 0.7)),
                    ([[2.0, 0.0, 4.0], [5.0, 6.5, 7.0]], Parte::Liso, cor.map(|v| v * 0.7)),
                ],
            },
        });
        std::ops::ControlFlow::Continue(())
    });
    out
}

/// Onde o raio toca o corpo: a distância e a cor, já com o tom da face mas sem a luz do lugar.
fn cruza_corpo(origem: V3, dir: V3, p: &Corpo) -> Option<(f64, flagra::Cor)> {
    let (s, c) = p.giro.to_radians().sin_cos();
    let [lado, alto] = p.escala;
    let local = |v: V3| [(v[0] * c + v[2] * s) / lado, v[1] / alto, (v[2] * c - v[0] * s) / lado];
    let (o, d) = (local(sub(origem, p.pos)), local(dir));
    let (t, i) = p
        .partes
        .iter()
        .enumerate()
        .filter_map(|(i, (caixa, _, _))| cruza_caixa(o, d, caixa).map(|t| (t, i)))
        .min_by(|a, b| a.0.total_cmp(&b.0))?;
    let (caixa, parte, base) = &p.partes[i];
    let q = add(o, mul(d, t));
    let na = |i: usize, l: usize| (q[i] - caixa[l][i]).abs() < 1e-6;
    let (frente, x, y) = (na(2, 1), q[0].abs(), q[1]);
    let mut cor = *base;
    match parte {
        Parte::Cabeca => {
            let calvo = base[1] > base[0]; // zumbi: a mesma cabeça, sem cabelo
            if frente && (27.0..29.0).contains(&y) && (1.0..3.0).contains(&x) {
                cor = if x < 2.0 { [0.02, 0.02, 0.10] } else { [0.62, 0.62, 0.62] };
            } else if frente && (25.0..26.0).contains(&y) && x < 2.0 {
                cor = [0.20, 0.07, 0.05];
            } else if !calvo && (na(1, 1) || y >= if frente { 30.0 } else if q[2] > 1.0 { 28.0 } else { 25.0 }) {
                cor = CABELO;
            }
        }
        Parte::Braco if y < 20.0 => cor = p.partes[0].2,
        Parte::Perna if y < 2.0 => cor = [0.075, 0.075, 0.080],
        _ => {}
    }
    let face = if na(1, 1) { 1.0 } else if na(1, 0) { 0.45 } else if na(2, 0) || na(2, 1) { 0.80 } else { 0.62 };
    let tecido = 0.88 + 0.24 * flagra::acaso(q[0].floor() as i32, y.floor() as i32, q[2].floor() as i32, i as i32);
    Some((t, cor.map(|v| v * face * tecido)))
}

/// O que já se leu do mundo nesta parte da foto: os raios vizinhos batem quase sempre nos mesmos blocos.
#[derive(Default)]
struct Lido {
    blocos: HashMap<[i32; 3], (String, flagra::Cor, bool, u8)>,
    luz: HashMap<[i32; 3], (f32, f32)>,
}

impl Lido {
    fn luz(&mut self, h: &dyn Host, level: LevelRef, pos: [i32; 3]) -> (f32, f32) {
        *self.luz.entry(pos).or_insert_with(|| {
            let ler = |l: LightLayer, falta: i32| level.brightness(h, l, pos).map_or(falta, |v| v as i32) as f32 / 15.0;
            (ler(LightLayer::Block, 0), ler(LightLayer::Sky, 15))
        })
    }

    /// A luz de um ponto da face, misturada com a dos lugares vizinhos: sem degraus, e mais escura nos cantos.
    fn luz_suave(&mut self, h: &dyn Host, level: LevelRef, fora: [i32; 3], onde: V3, eixo: usize) -> (f32, f32) {
        let (a, b) = ((eixo + 1) % 3, (eixo + 2) % 3);
        let (pa, pb) = (onde[a] - 0.5, onde[b] - 0.5);
        let (ia, ib) = (pa.floor(), pb.floor());
        let (fa, fb) = ((pa - ia) as f32, (pb - ib) as f32);
        let (mut t, mut c) = (0.0, 0.0);
        for (da, db, k) in [(0, 0, (1.0 - fa) * (1.0 - fb)), (1, 0, fa * (1.0 - fb)), (0, 1, (1.0 - fa) * fb), (1, 1, fa * fb)] {
            let mut pos = fora;
            pos[a] = ia as i32 + da;
            pos[b] = ib as i32 + db;
            let l = self.luz(h, level, pos);
            t += l.0 * k;
            c += l.1 * k;
        }
        let perto = self.luz(h, level, fora);
        (t * 0.75 + perto.0 * 0.25, c * 0.75 + perto.1 * 0.25)
    }
}

fn ceu_real(dim: &str, dir: V3, dia: bool) -> flagra::Cor {
    let alto = dir[1].clamp(0.0, 1.0).powf(0.6) as f32;
    let (baixo, cima) = if dim.ends_with("the_nether") {
        ([0.10, 0.015, 0.010], [0.06, 0.008, 0.006])
    } else if dim.ends_with("the_end") {
        ([0.012, 0.009, 0.016], [0.006, 0.004, 0.009])
    } else if dia {
        ([0.62, 0.74, 0.92], [0.19, 0.36, 0.80])
    } else {
        ([0.006, 0.010, 0.022], [0.0015, 0.0025, 0.007])
    };
    [0, 1, 2].map(|i| baixo[i] + (cima[i] - baixo[i]) * alto)
}

/// Um raio da foto escondida: a cor e a distância do que ele encontra. Vidro e plantas deixam ver através.
fn raio(h: &dyn Host, level: LevelRef, t: &Trabalho, lido: &mut Lido, dir: V3, dia: bool, dim: &str) -> (flagra::Cor, f32) {
    let corpo = t
        .corpos
        .iter()
        .filter_map(|c| cruza_corpo(t.olho, dir, c).map(|(d, cor)| (d, cor, c)))
        .min_by(|a, b| a.0.total_cmp(&b.0));
    let mut vidros: Vec<(f32, f32)> = Vec::new();
    let limpar = |mut cor: flagra::Cor, vidros: &[(f32, f32)]| {
        for (u, v) in vidros.iter().rev() {
            cor = flagra::vidro(cor, *u, *v);
        }
        cor
    };
    let do_corpo = |lido: &mut Lido, d: f64, cor: flagra::Cor, c: &Corpo| {
        let meio = [c.pos[0].floor() as i32, (c.pos[1] + 1.0).floor() as i32, c.pos[2].floor() as i32];
        let (a, b) = lido.luz(h, level, meio);
        let l = flagra::luz(a, b, dia);
        ([cor[0] * l[0], cor[1] * l[1], cor[2] * l[2]], d as f32)
    };
    let fim = add(t.olho, mul(dir, t.alcance));
    let mut origem = t.olho;
    for _ in 0..10 {
        let hit = match level.clip(h, origem, fim, ClipBlock::Outline, ClipFluid::Any, CollisionContext::Empty) {
            Ok(ClipOutcome::Hit(hit)) if !hit.miss => hit,
            _ => break,
        };
        let dist = crate::sm_rt::v_len(sub(hit.location, t.olho));
        if let Some((d, cor, c)) = corpo
            && d < dist
        {
            let (cor, d) = do_corpo(lido, d, cor, c);
            return (limpar(cor, &vidros), d);
        }
        let b = hit.block;
        let (id, cor, tem_cor, brilha) = lido
            .blocos
            .entry(b)
            .or_insert_with(|| {
                let estado = level.block_state(h, b);
                let mapa = estado.and_then(|s| h.block_states().map_color(s)).unwrap_or(NONE);
                let brilha = estado.and_then(|s| h.block_states().light_emission(s)).unwrap_or(0);
                (id_do_bloco(h, level, b), cor_de_mapa(h, mapa), mapa != NONE, brilha)
            })
            .clone();
        let rel = [0, 1, 2].map(|i| (hit.location[i] - b[i] as f64).clamp(0.0, 1.0) as f32);
        let (eixo, sinal, face, u, v) = match hit.face {
            BlockFace::Up => (1, 1, 0u8, rel[0], rel[2]),
            BlockFace::Down => (1, -1, 1, rel[0], rel[2]),
            BlockFace::South => (2, 1, 2, rel[0], 1.0 - rel[1]),
            BlockFace::North => (2, -1, 2, rel[0], 1.0 - rel[1]),
            BlockFace::East => (0, 1, 3, rel[2], 1.0 - rel[1]),
            _ => (0, -1, 3, rel[2], 1.0 - rel[1]),
        };
        // Tochas, lanternas, lava: a própria fonte estoura na foto.
        if brilha >= 10 {
            return (limpar([2.6, 1.55, 0.62], &vidros), dist as f32);
        }
        let planta = ["short_grass", "tall_grass", "fern", "flower", "sapling", "bush", "poppy", "dandelion", "vine", "crop", "wheat"]
            .iter()
            .any(|p| id.contains(p));
        let furo = planta && flagra::acaso((u * 16.0) as i32, (v * 5.0) as i32, b[0], b[2]) < 0.62;
        if !tem_cor || furo || id.contains("glass") {
            // Só a face da frente do vidro conta: por dentro do bloco o raio segue.
            if id.contains("glass") && vidros.len() < 3 {
                vidros.push((u, v));
            }
            let passo = if id.contains("glass") || furo { saida_do_bloco(hit.location, dir, b) } else { 0.05 };
            origem = add(hit.location, mul(dir, passo));
            continue;
        }
        let mut fora = b;
        fora[eixo] += sinal;
        // Uma laje ou uma cama: a face fica dentro do próprio bloco.
        if (rel[eixo] - if sinal > 0 { 1.0 } else { 0.0 }).abs() > 0.01 {
            fora = b;
        }
        let (tocha, ceu) = lido.luz_suave(h, level, fora, hit.location, eixo);
        let ponto = flagra::Ponto { id: &id, cor, u, v, face, bloco: b, tocha, ceu };
        let mut c = flagra::superficie(&ponto, dia);
        // A sombra de quem está de pé ali.
        if face == 0 {
            for q in &t.corpos {
                let (dx, dy, dz) = (hit.location[0] - q.pos[0], q.pos[1] - hit.location[1], hit.location[2] - q.pos[2]);
                let r = ((dx * dx + dz * dz).sqrt() / 0.62) as f32;
                if r < 1.0 && (-0.1..0.8).contains(&dy) {
                    c = c.map(|v| v * (1.0 - 0.55 * (1.0 - r * r)));
                }
            }
        }
        return (limpar(c, &vidros), dist as f32);
    }
    if let Some((d, cor, c)) = corpo {
        let (cor, d) = do_corpo(lido, d, cor, c);
        return (limpar(cor, &vidros), d);
    }
    (limpar(ceu_real(dim, dir, dia), &vidros), t.alcance as f32)
}

/// Quanto falta para o raio sair do bloco `b` (com uma folga, para não bater nele de novo).
fn saida_do_bloco(p: V3, dir: V3, b: [i32; 3]) -> f64 {
    let mut t = f64::MAX;
    for i in 0..3 {
        if dir[i].abs() > 1e-9 {
            let borda = b[i] as f64 + if dir[i] > 0.0 { 1.0 } else { 0.0 };
            t = t.min(((borda - p[i]) / dir[i]).max(0.0));
        }
    }
    t.min(2.0) + 0.002
}

/// Um pedaço da foto escondida: 4 raios por pixel, para as bordas não saírem serrilhadas. true = acabou.
fn flagrar(h: &dyn Host, level: LevelRef, t: &mut Trabalho, dia: bool, dim: &str) -> bool {
    let meio = (LADO as f64 - 1.0) / 2.0;
    let longe = t.corpos.first().map_or(4.0, |c| crate::sm_rt::v_len(sub(c.pos, t.olho)));
    let escala = (flagra::zoom(longe).to_radians() / 2.0).tan() / meio;
    let ate = (t.linha + LINHAS_POR_TICK / 2).min(LADO);
    let mut lido = Lido::default();
    for y in t.linha..ate {
        for x in 0..LADO {
            let (mut soma, mut fundo) = ([0.0f32; 3], f32::MAX);
            for (sx, sy) in [(-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)] {
                let dx = (x as f64 + sx - meio) * escala;
                let dy = (meio - y as f64 - sy) * escala;
                let dir = norm(add(t.frente, add(mul(t.direita, dx), mul(t.cima, dy))));
                let (c, d) = raio(h, level, t, &mut lido, dir, dia, dim);
                for k in 0..3 {
                    soma[k] += c[k].min(3.0) / 4.0;
                }
                fundo = fundo.min(d);
            }
            t.luzes[y * LADO + x] = soma;
            t.fundo[y * LADO + x] = fundo;
        }
    }
    t.linha = ate;
    t.linha >= LADO
}

fn revelar(h: &dyn Host, t: &Trabalho) -> Vec<u8> {
    let paleta: Vec<([f64; 3], u8)> = (4..=255u8)
        .filter_map(|p| h.block_states().map_color_rgba(p).filter(|c| c[3] > 0).map(|c| ([c[0] as f64, c[1] as f64, c[2] as f64], p)))
        .collect();
    let foco = t.corpos.first().map_or(6.0, |c| crate::sm_rt::v_len(sub(c.pos, t.olho)) as f32);
    let semente = crate::sm_rt::now() as i32;
    flagra::revelar(&t.luzes, &t.fundo, foco, &paleta, semente, &t.carimbo, t.preto_e_branco, t.exposicao)
}

/// Cor de mapa de cada tipo de ser vivo (silhueta).
fn cor_do_mob(id: &str) -> u8 {
    match id.rsplit(':').next().unwrap_or("") {
        "player" => COLOR_BLUE,
        "zombie" | "drowned" | "husk" | "creeper" | "slime" => COLOR_GREEN,
        "skeleton" | "stray" | "sheep" | "chicken" | "ghast" | "snow_golem" | "polar_bear" => SNOW,
        "pig" | "axolotl" => COLOR_PINK,
        "cow" | "horse" | "donkey" | "mule" | "llama" | "villager" | "wandering_trader" => COLOR_BROWN,
        "enderman" | "wither_skeleton" | "spider" | "cave_spider" | "bat" => COLOR_BLACK,
        "iron_golem" => COLOR_LIGHT_GRAY,
        _ => COLOR_GRAY,
    }
}

fn silhuetas(h: &dyn Host, eu: EntityRef, olho: V3, alcance: f64) -> Vec<([[f64; 3]; 2], u8)> {
    let mut out = Vec::new();
    let Some(level) = eu.level(h) else { return out };
    let r = alcance;
    let _ = level.visit_entities_in(h, [olho[0] - r, olho[1] - r, olho[2] - r], [olho[0] + r, olho[1] + r, olho[2] + r], &mut |x| {
        if out.len() < 64 && x.id() != eu.id() && h.living(x).is_some()
            && let Some(caixa) = x.bounding_box(h)
        {
            let id = x.kind(h).and_then(|k| k.id(h)).map(|n| n.to_string()).unwrap_or_default();
            out.push((caixa, cor_do_mob(&id)));
        }
        std::ops::ControlFlow::Continue(())
    });
    out
}

/// Distância até a caixa ao longo do raio (método das placas); None se não cruza.
fn cruza_caixa(origem: V3, dir: V3, caixa: &[[f64; 3]; 2]) -> Option<f64> {
    let (mut t0, mut t1) = (0.0_f64, f64::MAX);
    for i in 0..3 {
        if dir[i].abs() < 1e-12 {
            if origem[i] < caixa[0][i] || origem[i] > caixa[1][i] {
                return None;
            }
            continue;
        }
        let a = (caixa[0][i] - origem[i]) / dir[i];
        let b = (caixa[1][i] - origem[i]) / dir[i];
        t0 = t0.max(a.min(b));
        t1 = t1.min(a.max(b));
        if t0 > t1 {
            return None;
        }
    }
    Some(t0)
}

/// `MapColor` mais o tom (0 = 180, 1 = 220, 2 = 255, 3 = 135 de 255), como os mapas guardam.
fn empacotar(cor: u8, claridade: i32) -> u8 {
    // claridade 0..3, do mais escuro ao mais claro -> tom do mapa
    const TOM: [u8; 4] = [3, 0, 1, 2];
    cor * 4 + TOM[claridade.clamp(0, 3) as usize]
}

fn ceu(dim: &str, dir: V3, dia: bool) -> u8 {
    if dim.ends_with("the_nether") {
        return empacotar(NETHER, 0);
    }
    if dim.ends_with("the_end") {
        return empacotar(COLOR_BLACK, 1);
    }
    if !dia {
        return empacotar(if dir[1] > 0.3 { COLOR_BLACK } else { COLOR_BLUE }, 0);
    }
    let claridade = if dir[1] > 0.5 { 1 } else if dir[1] > 0.15 { 2 } else { 3 };
    if dir[1] < -0.2 { empacotar(TERRACOTTA_WHITE, 2) } else { empacotar(COLOR_LIGHT_BLUE, claridade) }
}

fn pixel(h: &dyn Host, level: LevelRef, t: &Trabalho, dir: V3, dia: bool, dim: &str) -> u8 {
    let mut origem = t.olho;
    let fim = add(t.olho, mul(dir, t.alcance));
    // Mob mais perto que o bloco atingido vira silhueta.
    let mob = t
        .mobs
        .iter()
        .filter_map(|(caixa, cor)| {
            cruza_caixa(t.olho, dir, caixa).map(|d| (d, empacotar(*cor, 2 - (d / t.alcance * 2.5) as i32)))
        })
        .min_by(|a, b| a.0.total_cmp(&b.0));
    // Blocos sem cor de mapa (vidro, ar...) deixam o raio passar: até 4 vezes.
    for _ in 0..4 {
        let hit = match level.clip(h, origem, fim, ClipBlock::Outline, ClipFluid::Any, CollisionContext::Empty) {
            Ok(ClipOutcome::Hit(hit)) if !hit.miss => hit,
            _ => break,
        };
        let dist = crate::sm_rt::v_len(sub(hit.location, t.olho));
        if let Some((d, cor)) = mob
            && d < dist
        {
            return cor;
        }
        let cor = level
            .block_state(h, hit.block)
            .and_then(|s| h.block_states().map_color(s))
            .unwrap_or(NONE);
        if cor == NONE {
            origem = add(hit.location, mul(dir, 0.05));
            continue;
        }
        let mut claridade = match hit.face {
            BlockFace::Up => 3,
            BlockFace::North | BlockFace::South => 2,
            BlockFace::Down => 0,
            _ => 1,
        };
        if cor == WATER {
            claridade = claridade.min(2);
        }
        // Luz do lado de fora da face atingida: lugares escuros ficam escuros.
        let fora = add(hit.location, mul(dir, -0.1));
        let pos = [fora[0].floor() as i32, fora[1].floor() as i32, fora[2].floor() as i32];
        let ceu = level.brightness(h, LightLayer::Sky, pos).unwrap_or(15) as i32;
        let bloco = level.brightness(h, LightLayer::Block, pos).unwrap_or(0) as i32;
        let luz = bloco.max(if dia { ceu } else { ceu - 11 });
        if luz < 7 {
            claridade -= 1;
        }
        if luz < 3 {
            claridade -= 1;
        }
        // Longe fica um pouco mais apagado.
        if dist > t.alcance * 0.75 {
            claridade -= 1;
        }
        return empacotar(cor, claridade);
    }
    if let Some((_, cor)) = mob {
        return cor;
    }
    ceu(dim, dir, dia)
}

/// Troca cada cor pelo cinza de mesma luminância (filme preto e branco).
fn preto_e_branco(h: &dyn Host, pixels: &mut [u8]) {
    let estados = h.block_states();
    let lum = |packed: u8| -> f64 {
        let c = estados.map_color_rgba(packed).unwrap_or([0; 4]);
        0.299 * c[0] as f64 + 0.587 * c[1] as f64 + 0.114 * c[2] as f64
    };
    let mut cinzas: Vec<(f64, u8)> = Vec::new();
    for cor in [COLOR_BLACK, COLOR_GRAY, STONE, COLOR_LIGHT_GRAY, WOOL, SNOW] {
        for tom in 0..4u8 {
            let p = cor * 4 + tom;
            cinzas.push((lum(p), p));
        }
    }
    let mut cache: HashMap<u8, u8> = HashMap::new();
    for px in pixels.iter_mut() {
        let alvo = *cache.entry(*px).or_insert_with(|| {
            let l = lum(*px);
            cinzas.iter().min_by(|a, b| (a.0 - l).abs().total_cmp(&(b.0 - l).abs())).map(|c| c.1).unwrap_or(*px)
        });
        *px = alvo;
    }
}

// ------------------------------------------------------------------ a cada tick

pub fn tick(h: &mut dyn ServerHost) {
    let mut fila = std::mem::take(&mut *FILA.lock().unwrap_or_else(|p| p.into_inner()));
    let mut prontas = Vec::new();
    fila.retain_mut(|t| {
        let Some(p) = h.player(t.jogador) else { return false };
        let Some(level) = p.entity().level(&*h) else { return false };
        let dia = level.day_time(&*h).map_or(true, |t| t.rem_euclid(24000) < 12500);
        let dim = crate::sm_rt::dimension(&*h, Some(p.entity()));
        if t.escondida.is_some() {
            if !flagrar(&*h, level, t, dia, &dim) {
                return true;
            }
            prontas.push(std::mem::replace(t, vazio()));
            return false;
        }
        let meio = (LADO as f64 - 1.0) / 2.0;
        let escala = (FOV_GRAUS.to_radians() / 2.0).tan() / meio;
        let ate = (t.linha + LINHAS_POR_TICK).min(LADO);
        for y in t.linha..ate {
            for x in 0..LADO {
                let dx = (x as f64 - meio) * escala;
                let dy = (meio - y as f64) * escala;
                let dir = norm(add(t.frente, add(mul(t.direita, dx), mul(t.cima, dy))));
                t.pixels[y * LADO + x] = pixel(&*h, level, t, dir, dia, &dim);
            }
        }
        t.linha = ate;
        if t.linha < LADO {
            return true;
        }
        prontas.push(std::mem::replace(t, vazio()));
        false
    });
    {
        let mut g = FILA.lock().unwrap_or_else(|p| p.into_inner());
        fila.append(&mut g);
        *g = fila;
    }
    for mut t in prontas {
        if let Some(mod_id) = t.escondida.take() {
            let pixels = revelar(&*h, &t);
            if let Some(p) = h.player(t.jogador) {
                let _ = p.set_persistent_data_key(h, &chave_escondida(&mod_id), Some(&Tag::ByteArray(pixels)));
            }
            continue;
        }
        ajustar(&*h, &mut t.pixels, t.exposicao, &t.filtro);
        if t.preto_e_branco {
            preto_e_branco(&*h, &mut t.pixels);
        }
        match t.destino.take() {
            None => entregar(h, t),
            Some((m, item)) => guardar_pose(h, t.jogador, &m, &item, &t.pixels),
        }
    }
    if (crate::sm_rt::now() as u64) % VISTO_A_CADA == 0 {
        mandar_fotos_vistas(h);
    }
}

fn vazio() -> Trabalho {
    Trabalho {
        jogador: 0,
        olho: [0.0; 3],
        frente: [0.0; 3],
        direita: [0.0; 3],
        cima: [0.0; 3],
        alcance: 0.0,
        preto_e_branco: false,
        exposicao: 0.0,
        filtro: String::new(),
        modelo: String::new(),
        nome: String::new(),
        linha: 0,
        pixels: Vec::new(),
        mobs: Vec::new(),
        destino: None,
        corpos: Vec::new(),
        luzes: Vec::new(),
        fundo: Vec::new(),
        carimbo: String::new(),
        escondida: None,
    }
}

fn entregar(h: &mut dyn ServerHost, t: Trabalho) {
    dar_foto(h, t.jogador, &t.pixels, &t.modelo, &t.nome, 0);
}

/// Monta o item da foto: um mapa com os pixels dentro e um map_id novo.
fn montar_foto(h: &dyn Host, pixels: &[u8], modelo: &str, nome: &str, geracao: i32) -> Option<(mod_api::ItemStack, i32)> {
    let key = mod_api::Identifier::parse("minecraft:filled_map").ok().and_then(|id| h.item_key(&id))?;
    let id = novo_id();
    let mut dados = vec![(JavaString::from("minecraft:map_id"), Tag::Int(id))];
    dados.push((
        JavaString::from("minecraft:custom_data"),
        Tag::compound([(CHAVE, Tag::ByteArray(pixels.to_vec())), (GERACAO, Tag::Int(geracao))]),
    ));
    if !modelo.is_empty() {
        dados.push((JavaString::from("minecraft:item_model"), Tag::String(JavaString::from(modelo))));
    }
    if !nome.is_empty() {
        dados.push((JavaString::from("minecraft:custom_name"), Tag::String(JavaString::from(nome))));
    }
    let patch: Compound = dados.into_iter().collect();
    let mut stack = mod_api::ItemStack::of(key);
    stack.apply_components(&patch).ok()?;
    Some((stack, id))
}

/// Põe o item no inventário do jogador (ou no chão, se não couber).
fn entregar_item(h: &mut dyn ServerHost, p: mod_api::PlayerRef, stack: mod_api::ItemStack) {
    if let Ok(Some(sobra)) = p.give_stack(h, stack) {
        let e = p.entity();
        if let (Some(level), Some(pos)) = (e.level(&*h), e.position(&*h)) {
            let _ = level.spawn_item(h, pos[0], pos[1] + 0.5, pos[2], sobra, 0);
        }
    }
}

/// Monta a foto, manda a imagem ao jogador e põe no inventário.
fn dar_foto(h: &mut dyn ServerHost, jogador: u128, pixels: &[u8], modelo: &str, nome: &str, geracao: i32) -> bool {
    let Some(p) = h.player(jogador) else { return false };
    let Some((stack, id)) = montar_foto(&*h, pixels, modelo, nome, geracao) else { return false };
    let _ = p.send_map(h, id, pixels);
    marcar(jogador, id);
    entregar_item(h, p, stack);
    true
}

// ------------------------------------------------------------------ poses guardadas num item (filme)

/// Chave, dentro de `minecraft:custom_data`, da lista de poses (cada uma comprimida).
const POSES: &str = "starlingnative_frames";

/// Compressão simples (quantidade, valor): uma foto de mapa tem longas faixas da mesma cor.
fn comprimir(px: &[u8]) -> Vec<u8> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < px.len() {
        let v = px[i];
        let mut n = 1;
        while i + n < px.len() && px[i + n] == v && n < 255 {
            n += 1;
        }
        out.push(n as u8);
        out.push(v);
        i += n;
    }
    out
}

fn descomprimir(dados: &[u8]) -> Option<Vec<u8>> {
    let mut out = Vec::with_capacity(LADO * LADO);
    for par in dados.chunks_exact(2) {
        out.extend(std::iter::repeat_n(par[1], par[0] as usize));
    }
    (out.len() == LADO * LADO).then_some(out)
}

fn poses(stack: &mod_api::ItemStack) -> Vec<Tag> {
    match crate::sm_rt::custom_data(stack).get(&JavaString::from(POSES)) {
        Some(Tag::List(v)) => v.clone(),
        _ => Vec::new(),
    }
}

fn guardar_pose(h: &mut dyn ServerHost, jogador: u128, m: &str, item: &str, pixels: &[u8]) {
    let Some(p) = h.player(jogador) else { return };
    let e = Some(p.entity());
    let Some(mut stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return };
    if crate::sm_rt::stack_id(&*h, &stack) != item {
        return; // o jogador trocou o filme de mão: a pose se perde, como uma foto velada
    }
    let mut tudo = crate::sm_rt::custom_data(&stack);
    let mut lista = poses(&stack);
    lista.push(Tag::ByteArray(comprimir(pixels)));
    tudo.insert(JavaString::from(POSES), Tag::List(lista));
    if crate::sm_rt::set_custom_data(&mut stack, tudo)
        && let Some(l) = h.living(p.entity())
    {
        let _ = l.set_hand_item(h, crate::sm_rt::mao(m), Some(stack));
    }
}

/// Quantas poses o item da mão guarda.
pub fn photo_count(h: &dyn Host, e: Ent, m: &str) -> f64 {
    crate::sm_rt::pilha_na_mao(h, e, m).map_or(0.0, |s| poses(&s).len() as f64)
}

/// Imprime a pose `indice` (1 = a primeira) do item da mão como uma foto no inventário.
/// A pose continua no item. False se não existe.
pub fn print_photo(h: &mut dyn ServerHost, e: Ent, m: &str, indice: f64, modelo: &str, nome: &str) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let lista = poses(&stack);
    let i = indice.floor() as i64 - 1;
    let Some(Tag::ByteArray(dados)) = (i >= 0).then(|| lista.get(i as usize)).flatten() else { return false };
    let Some(pixels) = descomprimir(dados) else { return false };
    dar_foto(h, p.uuid(), &pixels, modelo, nome, 0)
}

fn marcar(jogador: u128, id: i32) -> bool {
    let mut g = ENVIADAS.lock().unwrap_or_else(|p| p.into_inner());
    g.get_or_insert_with(HashMap::new).entry(jogador).or_default().insert(id)
}

/// A foto guardada no item: (map_id, pixels).
fn foto_do_item(stack: &mod_api::ItemStack) -> Option<(i32, Vec<u8>)> {
    let nbt = stack.components()?.as_nbt();
    let id = match nbt.get(&JavaString::from("minecraft:map_id"))? {
        Tag::Int(v) => *v,
        _ => return None,
    };
    match nbt.get(&JavaString::from("minecraft:custom_data"))?.get(CHAVE)? {
        Tag::ByteArray(px) if px.len() == LADO * LADO => Some((id, px.clone())),
        _ => None,
    }
}

/// Fotos na mão de jogadores e em molduras perto de cada jogador: manda a imagem a quem não tem.
fn mandar_fotos_vistas(h: &mut dyn ServerHost) {
    for p in h.players().server_players() {
        let e = p.entity();
        let (Some(level), Some(pos)) = (e.level(&*h), e.position(&*h)) else { continue };
        let r = RAIO_VISTO;
        let mut vistas: Vec<(i32, Vec<u8>)> = Vec::new();
        {
            let hr: &dyn Host = &*h;
            let _ = level.visit_entities_in(hr, [pos[0] - r, pos[1] - r, pos[2] - r], [pos[0] + r, pos[1] + r, pos[2] + r], &mut |x| {
                if matches!(x.is_hanging(hr), Ok(Some(true))) {
                    if let Some(f) = x.pick_result(hr).as_ref().and_then(foto_do_item) {
                        vistas.push(f);
                    }
                } else if let Some(l) = hr.living(x) {
                    for mao in [Hand::Main, Hand::Off] {
                        if let Some(f) = l.with_hand_item(hr, mao, |v| v.project()).flatten().as_ref().and_then(foto_do_item) {
                            vistas.push(f);
                        }
                    }
                }
                std::ops::ControlFlow::Continue(())
            });
            // O próprio jogador (visit_entities_in já o inclui; isto cobre um jogador fora do mapa de entidades).
            if let Some(l) = hr.living(e) {
                for mao in [Hand::Main, Hand::Off] {
                    if let Some(f) = l.with_hand_item(hr, mao, |v| v.project()).flatten().as_ref().and_then(foto_do_item) {
                        vistas.push(f);
                    }
                }
            }
        }
        for (id, px) in vistas {
            if marcar(p.uuid(), id) {
                let _ = p.send_map(h, id, &px);
            }
        }
    }
}

// ------------------------------------------------------------------ F2 (on_screenshot)

/// Registra o pacote do quadro. `despachar` roda o on_screenshot do item da mão do jogador.
pub fn register(registrar: &mut dyn Registrar, id: &str, despachar: fn(&mut dyn ServerHost, EntityRef)) {
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_server_typed::<Vec<u8>>(PayloadId(id.into()), move |pixels, ctx| {
        // Pacote errado ou sem jogador: ignora em silêncio (nunca derruba a conexão).
        if pixels.len() != LADO * LADO {
            eprintln!("[starlingnative] foto F2: quadro com {} bytes, esperado {}", pixels.len(), LADO * LADO);
            return Ok(());
        }
        let Ok(p) = ctx.player() else {
            eprintln!("[starlingnative] foto F2: quadro sem jogador");
            return Ok(());
        };
        let Ok(h) = ctx.server_host() else {
            eprintln!("[starlingnative] foto F2: quadro sem servidor");
            return Ok(());
        };
        eprintln!("[starlingnative] foto F2: quadro recebido no servidor");
        *QUADRO.lock().unwrap_or_else(|p| p.into_inner()) = Some((p.uuid(), pixels));
        despachar(h, p.entity());
        *QUADRO.lock().unwrap_or_else(|p| p.into_inner()) = None;
        Ok(())
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

/// Cliente, no F2: com um dos `itens` na mão principal, a captura vira o quadro mandado ao
/// servidor e nenhum PNG é gravado. Sem eles, o print normal segue.
pub fn screenshot(host: &mut dyn ClientHost, event: &mut ScreenshotEvent<'_>, itens: &[&str]) -> Flow {
    let hh: &dyn Host = &*host;
    let Some(p) = host.local_player() else { return Flow::Continue };
    let na_mao = crate::sm_rt::held_item(hh, Some(p.entity()));
    if !itens.contains(&na_mao.as_str()) {
        return Flow::Continue;
    }
    let img = &*event.image;
    let (w, h) = (img.width as usize, img.height as usize);
    if w == 0 || h == 0 || img.rgba.len() != w * h * 4 {
        return Flow::Continue;
    }
    let pixels = reduzir(hh, w, h, &img.rgba);
    let envio = match TOKEN.read().unwrap_or_else(|p| p.into_inner()).as_ref() {
        Some(t) => t.send(host, &pixels).map_err(|e| format!("{e:?}")),
        None => Err("canal não registrado".to_string()),
    };
    if let Err(erro) = envio {
        // Sem esconder: o aviso fica no chat (o visor esconde o HUD, mas o chat volta ao levantar).
        eprintln!("[starlingnative] foto F2: não foi para o servidor: {erro}");
        *event.message = Some(Text::literal(format!("A foto não chegou ao servidor ({erro}). O servidor tem este mod?")));
        return Flow::Cancel;
    }
    eprintln!("[starlingnative] foto F2: quadro {w}x{h} enviado");
    *event.message = Some(Text::translate_with_fallback("starlingnative.photo_taken", "Photo taken", Vec::new()));
    Flow::Cancel
}

/// Recorta o centro da captura e reduz para 128 x 128 cores de mapa (a mais próxima de cada média).
fn reduzir(h: &dyn Host, w: usize, alt: usize, rgba: &[u8]) -> Vec<u8> {
    let estados = h.block_states();
    let mut paleta: Vec<([f64; 3], u8)> = Vec::new();
    for packed in 4..=255u8 {
        if let Some(c) = estados.map_color_rgba(packed)
            && c[3] > 0
        {
            paleta.push(([c[0] as f64, c[1] as f64, c[2] as f64], packed));
        }
    }
    let lado = w.min(alt) as f64 * (1.0 - 2.0 * MARGEM);
    let x0 = (w as f64 - lado) / 2.0;
    let y0 = (alt as f64 - lado) / 2.0;
    let celula = lado / LADO as f64;
    // Até 4 x 4 amostras por pixel da foto: rápido e já suaviza.
    let passos = (celula.floor() as usize).clamp(1, 4);
    let mut cache: HashMap<u32, u8> = HashMap::new();
    let mut out = vec![0u8; LADO * LADO];
    for py in 0..LADO {
        for px in 0..LADO {
            let mut soma = [0.0f64; 3];
            let mut n = 0.0;
            for sy in 0..passos {
                for sx in 0..passos {
                    let x = (x0 + (px as f64 + (sx as f64 + 0.5) / passos as f64) * celula) as usize;
                    let y = (y0 + (py as f64 + (sy as f64 + 0.5) / passos as f64) * celula) as usize;
                    let i = (y.min(alt - 1) * w + x.min(w - 1)) * 4;
                    soma[0] += rgba[i] as f64;
                    soma[1] += rgba[i + 1] as f64;
                    soma[2] += rgba[i + 2] as f64;
                    n += 1.0;
                }
            }
            let c = [soma[0] / n, soma[1] / n, soma[2] / n];
            // Agrupa cores quase iguais (5 bits por canal) para não procurar de novo.
            let chave = ((c[0] as u32 >> 3) << 10) | ((c[1] as u32 >> 3) << 5) | (c[2] as u32 >> 3);
            out[py * LADO + px] = *cache.entry(chave).or_insert_with(|| mais_perto(&paleta, c));
        }
    }
    out
}

/// A cor de mapa mais parecida (distância "redmean", mais fiel ao olho que a RGB pura).
fn mais_perto(paleta: &[([f64; 3], u8)], c: [f64; 3]) -> u8 {
    let dist = |p: &[f64; 3]| {
        let rm = (c[0] + p[0]) / 2.0;
        let (dr, dg, db) = (c[0] - p[0], c[1] - p[1], c[2] - p[2]);
        (2.0 + rm / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rm) / 256.0) * db * db
    };
    paleta.iter().min_by(|a, b| dist(&a.0).total_cmp(&dist(&b.0))).map_or(0, |p| p.1)
}

// ------------------------------------------------------------------ ajustes de cor

/// Aplica `f` (RGB -> RGB) a cada cor da foto e volta para a cor de mapa mais próxima.
/// Só há 256 cores possíveis: cada uma é calculada uma vez.
fn transformar(h: &dyn Host, pixels: &mut [u8], f: impl Fn([f64; 3]) -> [f64; 3]) {
    let estados = h.block_states();
    let mut paleta: Vec<([f64; 3], u8)> = Vec::new();
    let mut rgb = [[0.0f64; 3]; 256];
    for packed in 0..=255u8 {
        if let Some(c) = estados.map_color_rgba(packed) {
            rgb[packed as usize] = [c[0] as f64, c[1] as f64, c[2] as f64];
            if packed >= 4 && c[3] > 0 {
                paleta.push((rgb[packed as usize], packed));
            }
        }
    }
    if paleta.is_empty() {
        return;
    }
    let mut troca: [Option<u8>; 256] = [None; 256];
    for px in pixels.iter_mut() {
        let i = *px as usize;
        *px = *troca[i].get_or_insert_with(|| {
            let c = f(rgb[i]);
            mais_perto(&paleta, [c[0].clamp(0.0, 255.0), c[1].clamp(0.0, 255.0), c[2].clamp(0.0, 255.0)])
        });
    }
}

fn lum(c: [f64; 3]) -> f64 {
    0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
}

/// Cor de cada corante (DyeColor), para os filtros.
fn cor_do_filtro(nome: &str) -> Option<[f64; 3]> {
    let hex: u32 = match nome {
        "white" => 0xF9FFFE,
        "orange" => 0xF9801D,
        "magenta" => 0xC74EBD,
        "light_blue" => 0x3AB3DA,
        "yellow" => 0xFED83D,
        "lime" => 0x80C71F,
        "pink" => 0xF38BAA,
        "gray" => 0x474F52,
        "light_gray" => 0x9D9D97,
        "cyan" => 0x169C9C,
        "purple" => 0x8932B8,
        "blue" => 0x3C44AA,
        "brown" => 0x835432,
        "green" => 0x5E7C16,
        "red" => 0xB02E26,
        "black" => 0x1D1D21,
        _ => return None,
    };
    Some([((hex >> 16) & 255) as f64, ((hex >> 8) & 255) as f64, (hex & 255) as f64])
}

/// Exposição (-2 a 2: curva de gama, clareia as sombras) e filtro colorido.
fn ajustar(h: &dyn Host, pixels: &mut [u8], exposicao: f64, filtro: &str) {
    let e = exposicao.clamp(-2.0, 2.0);
    let tinta = cor_do_filtro(filtro);
    if e.abs() < 1e-6 && tinta.is_none() {
        return;
    }
    let gama = 2f64.powf(-e * 0.5);
    transformar(h, pixels, |c| {
        let mut c = c.map(|v| 255.0 * (v / 255.0).powf(gama));
        if let Some(t) = tinta {
            let t = t.map(|v| 0.35 + 0.65 * v / 255.0);
            // O vidro colorido escurece; compensa metade da perda de luz.
            let k = 1.0 / (lum(t.map(|v| v * 255.0)) / 255.0).max(0.2).sqrt();
            c = [c[0] * t[0] * k, c[1] * t[1] * k, c[2] * t[2] * k];
        }
        c
    });
}

/// Foto envelhecida: sépia, um pouco desbotada.
fn envelhecer(h: &dyn Host, pixels: &mut [u8]) {
    transformar(h, pixels, |c| {
        let l = lum(c);
        let s = [l * 1.0 + 30.0, l * 0.85 + 18.0, l * 0.6 + 5.0];
        let papel = [225.0, 205.0, 165.0];
        [0.8 * s[0] + 0.2 * papel[0], 0.8 * s[1] + 0.2 * papel[1], 0.8 * s[2] + 0.2 * papel[2]]
    });
}

// ------------------------------------------------------------------ cópias e edição

fn geracao_do_item(stack: &mod_api::ItemStack) -> Option<i32> {
    foto_do_item(stack)?;
    match crate::sm_rt::custom_data(stack).get(&JavaString::from(GERACAO)) {
        Some(Tag::Int(g)) => Some(*g),
        _ => Some(0),
    }
}

/// Geração da foto da mão (0 original); -1 se o item não é uma foto.
pub fn photo_generation(h: &dyn Host, e: Ent, m: &str) -> f64 {
    crate::sm_rt::pilha_na_mao(h, e, m).and_then(|s| geracao_do_item(&s)).map_or(-1.0, |g| g as f64)
}

/// Dá ao jogador uma cópia da foto da mão, com a geração + 1.
pub fn copy_photo(h: &mut dyn ServerHost, e: Ent, m: &str, modelo: &str, nome: &str) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let (Some((_, pixels)), Some(g)) = (foto_do_item(&stack), geracao_do_item(&stack)) else { return false };
    dar_foto(h, p.uuid(), &pixels, modelo, nome, g + 1)
}

/// Muda a foto da mão ("aged" ou "black_and_white"). Ganha um map_id novo: os clientes
/// guardam a imagem pelo id, e a antiga continuaria aparecendo.
pub fn edit_photo(h: &mut dyn ServerHost, e: Ent, m: &str, efeito: &str, modelo: &str, nome: &str) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(mut stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let (Some((_, mut pixels)), Some(g)) = (foto_do_item(&stack), geracao_do_item(&stack)) else { return false };
    match efeito {
        "aged" => envelhecer(&*h, &mut pixels),
        "black_and_white" => preto_e_branco(&*h, &mut pixels),
        _ => return false,
    }
    let id = novo_id();
    let mut tudo = crate::sm_rt::custom_data(&stack);
    tudo.insert(JavaString::from(CHAVE), Tag::ByteArray(pixels.clone()));
    tudo.insert(JavaString::from(GERACAO), Tag::Int(g));
    let mut dados = vec![
        (JavaString::from("minecraft:map_id"), Tag::Int(id)),
        (JavaString::from("minecraft:custom_data"), Tag::Compound(tudo)),
    ];
    if !modelo.is_empty() {
        dados.push((JavaString::from("minecraft:item_model"), Tag::String(JavaString::from(modelo))));
    }
    if !nome.is_empty() {
        dados.push((JavaString::from("minecraft:custom_name"), Tag::String(JavaString::from(nome))));
    }
    let patch: Compound = dados.into_iter().collect();
    if stack.apply_components(&patch).is_err() {
        return false;
    }
    let _ = p.send_map(h, id, &pixels);
    marcar(p.uuid(), id);
    let Some(l) = h.living(p.entity()) else { return false };
    l.set_hand_item(h, crate::sm_rt::mao(m), Some(stack)).is_ok()
}

// ------------------------------------------------------------------ itens que guardam fotos

/// Lista de fotos guardadas num item (álbum, pilha): cada uma é o patch de componentes da foto.
const LISTA: &str = "starlingnative_photos";
/// Pilha: o visual e o nome que a foto de cima tinha antes de virar pilha, e o da pilha.
const VISUAL: &str = "starlingnative_look";
const VISUAL_PILHA: &str = "starlingnative_stack_look";
/// Folha cromática: as camadas (pixels crus) já impressas.
const CAMADAS: &str = "starlingnative_layers";
/// Moldura grande: a peça guarda a foto inteira (patch) para devolver ao desmontar.
const INTEIRA: &str = "starlingnative_whole";

fn chave(texto: &str) -> JavaString {
    JavaString::from(texto)
}

fn patch_de(stack: &mod_api::ItemStack) -> Compound {
    stack.components().map(|c| c.as_nbt().clone()).unwrap_or_else(Compound::new)
}

fn foto_do_patch(h: &dyn Host, patch: &Compound) -> Option<mod_api::ItemStack> {
    let key = Identifier::parse("minecraft:filled_map").ok().and_then(|id| h.item_key(&id))?;
    let mut stack = mod_api::ItemStack::of(key);
    stack.apply_components(patch).ok()?;
    Some(stack)
}

fn pixels_do_patch(patch: &Compound) -> Option<(i32, Vec<u8>)> {
    let id = match patch.get(&chave("minecraft:map_id"))? {
        Tag::Int(v) => *v,
        _ => return None,
    };
    match patch.get(&chave("minecraft:custom_data"))?.get(CHAVE)? {
        Tag::ByteArray(px) if px.len() == LADO * LADO => Some((id, px.clone())),
        _ => None,
    }
}

fn lista(stack: &mod_api::ItemStack) -> Vec<Tag> {
    match crate::sm_rt::custom_data(stack).get(&chave(LISTA)) {
        Some(Tag::List(v)) => v.clone(),
        _ => Vec::new(),
    }
}

fn por_lista(stack: &mut mod_api::ItemStack, v: Vec<Tag>) -> bool {
    let mut d = crate::sm_rt::custom_data(stack);
    if v.is_empty() {
        d.remove(&chave(LISTA));
    } else {
        d.insert(chave(LISTA), Tag::List(v));
    }
    crate::sm_rt::set_custom_data(stack, d)
}

fn mao_de(h: &mut dyn ServerHost, e: Ent, m: &str, stack: Option<mod_api::ItemStack>) -> bool {
    let Some(l) = e.and_then(|e| h.living(e)) else { return false };
    l.set_hand_item(h, crate::sm_rt::mao(m), stack).is_ok()
}

/// Uma foto simples (não pilha) na mão `m`.
fn foto_solta(h: &dyn Host, e: Ent, m: &str) -> Option<mod_api::ItemStack> {
    let s = crate::sm_rt::pilha_na_mao(h, e, m)?;
    (foto_do_item(&s).is_some() && lista(&s).is_empty()).then_some(s)
}

/// Guarda a foto da mão `de` na lista do item da mão `m` (um álbum). False se `de` não tem uma
/// foto simples ou se a lista já tem `limite` fotos.
pub fn photo_list_add(h: &mut dyn ServerHost, e: Ent, m: &str, de: &str, limite: f64) -> bool {
    let (Some(mut dest), Some(foto)) = (crate::sm_rt::pilha_na_mao(&*h, e, m), foto_solta(&*h, e, de)) else { return false };
    let mut v = lista(&dest);
    if v.len() as f64 >= limite.max(1.0) {
        return false;
    }
    v.push(Tag::Compound(patch_de(&foto)));
    if !por_lista(&mut dest, v) {
        return false;
    }
    mao_de(h, e, de, None) && mao_de(h, e, m, Some(dest))
}

/// Quantas fotos a lista do item da mão guarda.
pub fn photo_list_count(h: &dyn Host, e: Ent, m: &str) -> f64 {
    crate::sm_rt::pilha_na_mao(h, e, m).map_or(0.0, |s| lista(&s).len() as f64)
}

/// Tira a foto `indice` (1 = a primeira) da lista e dá ao jogador.
pub fn photo_list_take(h: &mut dyn ServerHost, e: Ent, m: &str, indice: f64) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(mut dest) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let mut v = lista(&dest);
    let i = indice.floor() as i64 - 1;
    if i < 0 || i as usize >= v.len() {
        return false;
    }
    let Tag::Compound(patch) = v.remove(i as usize) else { return false };
    let Some(foto) = foto_do_patch(&*h, &patch) else { return false };
    if !por_lista(&mut dest, v) || !mao_de(h, e, m, Some(dest)) {
        return false;
    }
    entregar_item(h, p, foto);
    true
}

fn visual_de(patch: &Compound) -> Compound {
    let mut c = Compound::new();
    for k in ["minecraft:item_model", "minecraft:custom_name"] {
        if let Some(t) = patch.get(&chave(k)) {
            c.insert(chave(k), t.clone());
        }
    }
    c
}

/// Patch que deixa o item com exatamente o visual `v` (o que não está em `v` é removido).
fn aplicar_visual(stack: &mut mod_api::ItemStack, v: &Compound) -> bool {
    let mut patch = Compound::new();
    for k in ["minecraft:item_model", "minecraft:custom_name"] {
        match v.get(&chave(k)) {
            Some(t) => patch.insert(chave(k), t.clone()),
            None => patch.insert(chave(&format!("!{k}")), Tag::Compound(Compound::new())),
        };
    }
    stack.apply_components(&patch).is_ok()
}

fn visual(modelo: &str, nome: &str) -> Compound {
    let mut c = Compound::new();
    if !modelo.is_empty() {
        c.insert(chave("minecraft:item_model"), Tag::String(JavaString::from(modelo)));
    }
    if !nome.is_empty() {
        c.insert(chave("minecraft:custom_name"), Tag::String(JavaString::from(nome)));
    }
    c
}

/// Empilha: a foto da mão `de` vai para baixo da foto da mão `m`. A pilha mostra a foto de cima
/// (na mão e na moldura) e usa `modelo`/`nome` no inventário. False se passar de `limite` fotos.
pub fn stack_photo(h: &mut dyn ServerHost, e: Ent, m: &str, de: &str, limite: f64, modelo: &str, nome: &str) -> bool {
    let Some(mut topo) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    if foto_do_item(&topo).is_none() {
        return false;
    }
    let Some(foto) = foto_solta(&*h, e, de) else { return false };
    let mut v = lista(&topo);
    if v.len() as f64 + 1.0 >= limite.max(2.0) {
        return false;
    }
    let mut d = crate::sm_rt::custom_data(&topo);
    if v.is_empty() {
        d.insert(chave(VISUAL), Tag::Compound(visual_de(&patch_de(&topo))));
    }
    let pilha = visual(modelo, nome);
    d.insert(chave(VISUAL_PILHA), Tag::Compound(pilha.clone()));
    v.push(Tag::Compound(patch_de(&foto)));
    d.insert(chave(LISTA), Tag::List(v));
    if !crate::sm_rt::set_custom_data(&mut topo, d) || !aplicar_visual(&mut topo, &pilha) {
        return false;
    }
    mao_de(h, e, de, None) && mao_de(h, e, m, Some(topo))
}

/// Tira a foto de cima da pilha da mão e dá ao jogador; a próxima fica por cima.
pub fn unstack_photo(h: &mut dyn ServerHost, e: Ent, m: &str) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(mut topo) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let mut v = lista(&topo);
    if v.is_empty() {
        return false;
    }
    let mut d = crate::sm_rt::custom_data(&topo);
    let antes = match d.remove(&chave(VISUAL)) {
        Some(Tag::Compound(c)) => c,
        _ => Compound::new(),
    };
    let pilha = match d.remove(&chave(VISUAL_PILHA)) {
        Some(Tag::Compound(c)) => c,
        _ => Compound::new(),
    };
    d.remove(&chave(LISTA));
    if !crate::sm_rt::set_custom_data(&mut topo, d) || !aplicar_visual(&mut topo, &antes) {
        return false;
    }
    let Tag::Compound(proximo) = v.remove(0) else { return false };
    let Some(mut novo) = foto_do_patch(&*h, &proximo) else { return false };
    if !v.is_empty() {
        let mut d = crate::sm_rt::custom_data(&novo);
        d.insert(chave(VISUAL), Tag::Compound(visual_de(&proximo)));
        d.insert(chave(VISUAL_PILHA), Tag::Compound(pilha.clone()));
        d.insert(chave(LISTA), Tag::List(v));
        if !crate::sm_rt::set_custom_data(&mut novo, d) || !aplicar_visual(&mut novo, &pilha) {
            return false;
        }
    }
    if !mao_de(h, e, m, Some(novo)) {
        return false;
    }
    entregar_item(h, p, topo);
    true
}

// ------------------------------------------------------------------ folha cromática

/// Imprime a pose `indice` do filme da mão `filme` como mais uma camada na folha da mão `folha`
/// (1ª vermelho, 2ª verde, 3ª azul). Na 3ª, a folha vira a foto colorida (`modelo`, `nome`).
/// Devolve quantas camadas a folha tem agora (0 se não deu).
pub fn add_chromatic_layer(h: &mut dyn ServerHost, e: Ent, folha: &str, filme: &str, indice: f64, modelo: &str,
                           nome: &str) -> f64 {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return 0.0 };
    let (Some(mut f), Some(film)) = (crate::sm_rt::pilha_na_mao(&*h, e, folha), crate::sm_rt::pilha_na_mao(&*h, e, filme))
    else {
        return 0.0;
    };
    let i = indice.floor() as i64 - 1;
    let Some(Tag::ByteArray(dados)) = (i >= 0).then(|| poses(&film).get(i as usize).cloned()).flatten() else { return 0.0 };
    let Some(px) = descomprimir(&dados) else { return 0.0 };
    let mut d = crate::sm_rt::custom_data(&f);
    let mut camadas = match d.get(&chave(CAMADAS)) {
        Some(Tag::List(v)) => v.clone(),
        _ => Vec::new(),
    };
    camadas.push(Tag::ByteArray(px));
    if camadas.len() < 3 {
        let n = camadas.len();
        d.insert(chave(CAMADAS), Tag::List(camadas));
        return if crate::sm_rt::set_custom_data(&mut f, d) && mao_de(h, e, folha, Some(f)) { n as f64 } else { 0.0 };
    }
    let canais: Vec<Vec<u8>> = camadas
        .iter()
        .filter_map(|t| match t {
            Tag::ByteArray(v) => Some(v.clone()),
            _ => None,
        })
        .collect();
    let pixels = combinar(&*h, &canais);
    let Some((foto, id)) = montar_foto(&*h, &pixels, modelo, nome, 0) else { return 0.0 };
    if !mao_de(h, e, folha, Some(foto)) {
        return 0.0;
    }
    let _ = p.send_map(h, id, &pixels);
    marcar(p.uuid(), id);
    3.0
}

/// Três camadas em tons de cinza (vermelho, verde, azul) viram uma foto colorida.
fn combinar(h: &dyn Host, canais: &[Vec<u8>]) -> Vec<u8> {
    let estados = h.block_states();
    let mut rgb = [[0.0f64; 3]; 256];
    let mut paleta: Vec<([f64; 3], u8)> = Vec::new();
    for packed in 0..=255u8 {
        if let Some(c) = estados.map_color_rgba(packed) {
            rgb[packed as usize] = [c[0] as f64, c[1] as f64, c[2] as f64];
            if packed >= 4 && c[3] > 0 {
                paleta.push((rgb[packed as usize], packed));
            }
        }
    }
    let mut cache: HashMap<[u8; 3], u8> = HashMap::new();
    (0..LADO * LADO)
        .map(|i| {
            let k = [canais[0][i], canais[1][i], canais[2][i]];
            *cache.entry(k).or_insert_with(|| {
                mais_perto(&paleta, [lum(rgb[k[0] as usize]), lum(rgb[k[1] as usize]), lum(rgb[k[2] as usize])])
            })
        })
        .collect()
}

// ------------------------------------------------------------------ molduras (1x1 a 3x3)

fn normal(face: BlockFace) -> [i32; 3] {
    match face {
        BlockFace::Up => [0, 1, 0],
        BlockFace::Down => [0, -1, 0],
        BlockFace::North => [0, 0, -1],
        BlockFace::South => [0, 0, 1],
        BlockFace::West => [-1, 0, 0],
        _ => [1, 0, 0],
    }
}

fn facing(face: BlockFace) -> i8 {
    match face {
        BlockFace::Down => 0,
        BlockFace::Up => 1,
        BlockFace::North => 2,
        BlockFace::South => 3,
        BlockFace::West => 4,
        _ => 5,
    }
}

fn soma(a: [i32; 3], b: [i32; 3], k: i32) -> [i32; 3] {
    [a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k]
}

fn cruz(a: [i32; 3], b: [i32; 3]) -> [i32; 3] {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

fn id_do_bloco(h: &dyn Host, level: LevelRef, pos: [i32; 3]) -> String {
    level
        .block_state(h, pos)
        .and_then(|s| h.block_state_string(s))
        .map(|s| s.split('[').next().unwrap_or("").to_string())
        .unwrap_or_default()
}

fn vazio_ou_ar(id: &str) -> bool {
    matches!(id, "minecraft:air" | "minecraft:cave_air" | "minecraft:void_air")
}

fn tem_moldura(h: &dyn Host, level: LevelRef, pos: [i32; 3]) -> bool {
    let min = [pos[0] as f64 + 0.05, pos[1] as f64 + 0.05, pos[2] as f64 + 0.05];
    let max = [pos[0] as f64 + 0.95, pos[1] as f64 + 0.95, pos[2] as f64 + 0.95];
    let mut achou = false;
    let _ = level.visit_entities_in(h, min, max, &mut |x| {
        if matches!(x.is_hanging(h), Ok(Some(true))) {
            achou = true;
            return std::ops::ControlFlow::Break(());
        }
        std::ops::ControlFlow::Continue(())
    });
    achou
}

fn texto_tags(h: &dyn Host, x: EntityRef) -> Vec<String> {
    x.tags(h).map(|t| t.iter_utf16().map(String::from_utf16_lossy).collect()).unwrap_or_default()
}

/// Pendura a foto da mão `m` numa moldura de até `tamanho` x `tamanho` blocos (o maior que
/// couber) onde o jogador olha: parede, chão ou teto. A moldura é feita de molduras vanilla
/// fixas (invisíveis com `invisivel`), cada uma com um pedaço da foto. `item_moldura` volta ao
/// jogador quando ele desmonta (`remove_photo_frames`). False se não coube ou não há foto.
pub fn place_photo_frames(h: &mut dyn ServerHost, e: Ent, m: &str, tamanho: f64, invisivel: bool, item_moldura: &str) -> bool {
    let Some(ent) = e else { return false };
    let Some(foto) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let Some((_, pixels)) = foto_do_item(&foto) else { return false };
    let (Some(level), Some(olho), Some(dir)) = (ent.level(&*h), ent.eye_position(&*h), ent.view_vector(&*h)) else { return false };
    let fim = add(olho, mul(norm(dir), 5.0));
    let hit = match level.clip(&*h, olho, fim, ClipBlock::Outline, ClipFluid::None, CollisionContext::Empty) {
        Ok(ClipOutcome::Hit(hit)) if !hit.miss => hit,
        _ => return false,
    };
    let n = normal(hit.face);
    let frente = soma(hit.block, n, 1);
    // Para onde o jogador olha no chão (para o "em cima" da foto no chão e no teto).
    let d = if dir[0].abs() > dir[2].abs() { [dir[0].signum() as i32, 0, 0] } else { [0, 0, dir[2].signum() as i32] };
    let (cima, rot): ([i32; 3], i8) = match hit.face {
        BlockFace::Up => (d, [[0, 0, -1], [1, 0, 0], [0, 0, 1], [-1, 0, 0]].iter().position(|v| *v == d).unwrap_or(0) as i8),
        BlockFace::Down => {
            let c = [-d[0], 0, -d[2]];
            (c, [[0, 0, 1], [1, 0, 0], [0, 0, -1], [-1, 0, 0]].iter().position(|v| *v == c).unwrap_or(0) as i8)
        }
        _ => ([0, 1, 0], 0),
    };
    let direita = cruz(cima, n);
    // O maior tamanho que cabe: cada bloco da frente livre, com apoio atrás e sem outra moldura.
    let mut escolhido = 0;
    'tamanhos: for lado in (1..=(tamanho.clamp(1.0, 3.0) as i32)).rev() {
        let off = -((lado - 1) / 2);
        for i in 0..lado {
            for j in 0..lado {
                let pos = soma(soma(frente, direita, i + off), cima, j + off);
                let apoio = soma(pos, n, -1);
                let atras = id_do_bloco(&*h, level, apoio);
                if !vazio_ou_ar(&id_do_bloco(&*h, level, pos))
                    || vazio_ou_ar(&atras)
                    || atras == "minecraft:water"
                    || atras == "minecraft:lava"
                    || tem_moldura(&*h, level, pos)
                {
                    continue 'tamanhos;
                }
            }
        }
        escolhido = lado;
        break;
    }
    if escolhido == 0 {
        return false;
    }
    let lado = escolhido;
    let off = -((lado - 1) / 2);
    let grupo = format!("sn_g{:x}", novo_id());
    let inteira = patch_de(&foto);
    if !mao_de(h, e, m, None) {
        return false;
    }
    for i in 0..lado {
        for j in 0..lado {
            let pos = soma(soma(frente, direita, i + off), cima, j + off);
            // Pedaço (i, j) da foto, ampliado para 128 x 128; a linha de cima da foto é j = lado - 1.
            let linha = (lado - 1 - j) as usize;
            let (l, c) = (lado as usize, i as usize);
            let pedaco: Vec<u8> = (0..LADO * LADO)
                .map(|k| {
                    let (x, y) = (k % LADO, k / LADO);
                    pixels[((linha * LADO + y) / l) * LADO + (c * LADO + x) / l]
                })
                .collect();
            let Some((mut peca, _)) = montar_foto(&*h, &pedaco, "", "", 0) else { continue };
            if i == 0 && j == 0 {
                let mut d = crate::sm_rt::custom_data(&peca);
                d.insert(chave(INTEIRA), Tag::Compound(inteira.clone()));
                crate::sm_rt::set_custom_data(&mut peca, d);
            }
            pendurar(h, ent, level, pos, hit.face, rot, invisivel, &grupo, item_moldura, peca);
        }
    }
    true
}

fn pendurar(h: &mut dyn ServerHost, ent: EntityRef, level: LevelRef, pos: [i32; 3], face: BlockFace, rot: i8,
            invisivel: bool, grupo: &str, item_moldura: &str, peca: mod_api::ItemStack) {
    let Some(item) = peca.to_nbt(&*h) else { return };
    let tags = vec![
        Tag::String(JavaString::from("sn_frame")),
        Tag::String(JavaString::from(grupo)),
        Tag::String(JavaString::from(format!("sn_i{item_moldura}").as_str())),
    ];
    let nbt: Compound = [
        (chave("Facing"), Tag::Byte(facing(face))),
        (chave("TileX"), Tag::Int(pos[0])),
        (chave("TileY"), Tag::Int(pos[1])),
        (chave("TileZ"), Tag::Int(pos[2])),
        (chave("Invisible"), Tag::Byte(invisivel as i8)),
        (chave("Fixed"), Tag::Byte(1)),
        (chave("ItemRotation"), Tag::Byte(rot)),
        (chave("Item"), Tag::Compound(item)),
        (chave("Tags"), Tag::List(tags)),
    ]
    .into_iter()
    .collect();
    invocar(h, ent, level, pos, "minecraft:item_frame", nbt);
}

/// Cria uma moldura vanilla (`tipo`) no bloco `pos` e aplica `nbt` (direção, item, tags...).
fn invocar(h: &mut dyn ServerHost, ent: EntityRef, level: LevelRef, pos: [i32; 3], tipo: &str, nbt: Compound) -> bool {
    let (x, y, z) = (pos[0] as f64 + 0.5, pos[1] as f64 + 0.5, pos[2] as f64 + 0.5);
    let linha = format!("summon {tipo} {x} {y} {z} {{Tags:[\"sn_new\"]}}");
    if !ent.run_command(h, &linha, PermissionLevel::Gamemasters, true) {
        return false;
    }
    let mut nova = None;
    {
        let hr: &dyn Host = &*h;
        let _ = level.visit_entities_in(hr, [x - 0.6, y - 0.6, z - 0.6], [x + 0.6, y + 0.6, z + 0.6], &mut |f| {
            if texto_tags(hr, f).iter().any(|t| t == "sn_new") {
                nova = Some(f);
                return std::ops::ControlFlow::Break(());
            }
            std::ops::ControlFlow::Continue(())
        });
    }
    let Some(f) = nova else { return false };
    if !f.merge_nbt(h, nbt) {
        f.discard(h);
        return false;
    }
    true
}

/// A moldura de fotos para onde o jogador olha (até 5 blocos): a peça achada e as tags dela.
fn moldura_olhada(h: &dyn Host, ent: EntityRef) -> Option<(EntityRef, Vec<String>)> {
    let (level, olho, dir) = (ent.level(h)?, ent.eye_position(h)?, ent.view_vector(h)?);
    let dir = norm(dir);
    let mut alvo = None;
    let mut t = 0.0;
    while t <= 5.0 && alvo.is_none() {
        let q = add(olho, mul(dir, t));
        let _ = level.visit_entities_in(h, [q[0] - 0.3, q[1] - 0.3, q[2] - 0.3], [q[0] + 0.3, q[1] + 0.3, q[2] + 0.3], &mut |x| {
            let tags = texto_tags(h, x);
            if tags.iter().any(|t| t == "sn_frame") {
                alvo = Some((x, tags));
                return std::ops::ControlFlow::Break(());
            }
            std::ops::ControlFlow::Continue(())
        });
        t += 0.25;
    }
    alvo
}

/// Todas as peças do mesmo grupo (a moldura inteira) perto da peça achada.
fn pecas_do_grupo(h: &dyn Host, achada: EntityRef, grupo: &str) -> Vec<EntityRef> {
    let (Some(level), Some(c)) = (achada.level(h), achada.position(h)) else { return Vec::new() };
    let mut pecas = Vec::new();
    let _ = level.visit_entities_in(h, [c[0] - 4.0, c[1] - 4.0, c[2] - 4.0], [c[0] + 4.0, c[1] + 4.0, c[2] + 4.0], &mut |x| {
        if texto_tags(h, x).iter().any(|t| t == grupo) {
            pecas.push(x);
        }
        std::ops::ControlFlow::Continue(())
    });
    pecas
}

/// Desmonta a moldura de fotos para onde o jogador olha: devolve a foto e o item da moldura.
pub fn remove_photo_frames(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(ent) = e else { return false };
    let Some(p) = h.living(ent).and_then(|l| l.player(&*h)) else { return false };
    let Some((achada, tags)) = moldura_olhada(&*h, ent) else { return false };
    let Some(grupo) = tags.iter().find(|t| t.starts_with("sn_g")).cloned() else { return false };
    let item_moldura = tags.iter().find_map(|t| t.strip_prefix("sn_i")).unwrap_or("").to_string();
    let pecas = pecas_do_grupo(&*h, achada, &grupo);
    let mut foto = None;
    for x in pecas {
        if foto.is_none()
            && let Some(item) = x.pick_result(&*h)
            && let Some(Tag::Compound(inteira)) = crate::sm_rt::custom_data(&item).get(&chave(INTEIRA))
        {
            foto = foto_do_patch(&*h, inteira);
        }
        x.discard(h);
    }
    if let Some(f) = foto {
        entregar_item(h, p, f);
    }
    if !item_moldura.is_empty() {
        crate::sm_rt::give(h, e, &item_moldura, 1.0);
    }
    true
}

/// A moldura de fotos para onde o jogador olha passa a brilhar no escuro (molduras brilhantes
/// vanilla). False se não há moldura ou se ela já brilha.
pub fn glow_photo_frames(h: &mut dyn ServerHost, e: Ent) -> bool {
    let Some(ent) = e else { return false };
    let Some((achada, tags)) = moldura_olhada(&*h, ent) else { return false };
    if crate::sm_rt::type_of(&*h, Some(achada)) == "minecraft:glow_item_frame" {
        return false;
    }
    let Some(grupo) = tags.iter().find(|t| t.starts_with("sn_g")).cloned() else { return false };
    let Some(level) = achada.level(&*h) else { return false };
    let mut trocou = false;
    for x in pecas_do_grupo(&*h, achada, &grupo) {
        let Some(velha) = x.nbt(h) else { continue };
        let mut nbt = Compound::new();
        for k in ["Facing", "TileX", "TileY", "TileZ", "Invisible", "Fixed", "ItemRotation", "Item", "Tags"] {
            if let Some(v) = velha.get(&chave(k)) {
                nbt.insert(chave(k), v.clone());
            }
        }
        let pos = match (velha.get(&chave("TileX")), velha.get(&chave("TileY")), velha.get(&chave("TileZ"))) {
            (Some(Tag::Int(a)), Some(Tag::Int(b)), Some(Tag::Int(c))) => [*a, *b, *c],
            _ => continue,
        };
        x.discard(h);
        if invocar(h, ent, level, pos, "minecraft:glow_item_frame", nbt) {
            trocou = true;
        }
    }
    trocou
}

// ------------------------------------------------------------------ ver uma foto na tela (álbum)

#[derive(Wire)]
pub struct Vista {
    /// map_id da foto mostrada.
    pub id: i32,
    pub ticks: u32,
    /// Pixels (cores de mapa); vazio quando o cliente já tem esta foto.
    pub pixels: Vec<u8>,
}

static VISTA_TOKEN: RwLock<Option<ToClient<Vista>>> = RwLock::new(None); // devtools: registro (uma vez)
/// Servidor: a última foto mandada a cada jogador para a tela.
static VISTA_ENVIADA: Mutex<Option<HashMap<u128, i32>>> = Mutex::new(None); // devtools: reset()
/// Cliente: (textura, id na textura, id mostrado, ticks restantes).
static VISTA: Mutex<(String, i32, i32, u32)> = Mutex::new((String::new(), 0, 0, 0)); // devtools: limpo no logout

/// Registra o pacote servidor -> cliente da foto na tela; a textura fica em `<ns>:dynamic/photo_view`.
pub fn register_view(registrar: &mut dyn Registrar, ns: &str) {
    VISTA.lock().unwrap_or_else(|p| p.into_inner()).0 = format!("{ns}:dynamic/photo_view");
    let mut payloads = registrar.payload_handlers();
    let mut view = payloads.registrar("1").optional();
    let token = view.play_to_client_typed::<Vista>(PayloadId(format!("{ns}:sm_photo_view").into()), |v, ctx| {
        let mut st = VISTA.lock().unwrap_or_else(|p| p.into_inner());
        if v.pixels.len() == LADO * LADO
            && let Ok(h) = ctx.client_host()
            && let Ok(id) = Identifier::parse(&st.0)
        {
            let estados = h.block_states();
            let mut rgba = Vec::with_capacity(LADO * LADO * 4);
            for px in &v.pixels {
                let c = estados.map_color_rgba(*px).unwrap_or([0, 0, 0, 255]);
                rgba.extend_from_slice(&[c[0], c[1], c[2], 255]);
            }
            let l = LADO as u32;
            if h.update_dynamic_texture(&id, l, l, &rgba).is_err() {
                let _ = h.create_dynamic_texture(&id, l, l, 1, &rgba);
            }
            st.1 = v.id;
        }
        st.2 = v.id;
        st.3 = v.ticks;
        Ok(())
    });
    *VISTA_TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

/// Mostra na tela do jogador, por `ticks`, a foto `indice` (1 = a primeira) da lista do item da mão.
pub fn show_photo_list(h: &mut dyn ServerHost, e: Ent, m: &str, indice: f64, ticks: f64) -> bool {
    let Some(p) = e.and_then(|e| h.living(e)).and_then(|l| l.player(&*h)) else { return false };
    let Some(stack) = crate::sm_rt::pilha_na_mao(&*h, e, m) else { return false };
    let v = lista(&stack);
    let i = indice.floor() as i64 - 1;
    let Some(Tag::Compound(patch)) = (i >= 0).then(|| v.get(i as usize)).flatten() else { return false };
    let Some((id, px)) = pixels_do_patch(patch) else { return false };
    let ja = {
        let mut g = VISTA_ENVIADA.lock().unwrap_or_else(|p| p.into_inner());
        let m = g.get_or_insert_with(HashMap::new);
        m.insert(p.uuid(), id) == Some(id)
    };
    let vista = Vista { id, ticks: ticks.clamp(1.0, 72_000.0) as u32, pixels: if ja { Vec::new() } else { px } };
    let guard = VISTA_TOKEN.read().unwrap_or_else(|p| p.into_inner());
    guard.as_ref().is_some_and(|t| t.send(h, p, &vista).is_ok())
}

/// Cliente, a cada tick: o tempo da foto na tela passa.
pub fn tick_vista() {
    let mut st = VISTA.lock().unwrap_or_else(|p| p.into_inner());
    st.3 = st.3.saturating_sub(1);
}

pub fn limpar_vista() {
    let mut st = VISTA.lock().unwrap_or_else(|p| p.into_inner());
    st.1 = 0;
    st.2 = 0;
    st.3 = 0;
}

/// Desenha a foto no meio da tela, numa folha clara (como a página de um álbum).
pub fn desenhar_vista(draw: &mut dyn DrawContext) {
    let (textura, tem, id, resta) = VISTA.lock().unwrap_or_else(|p| p.into_inner()).clone();
    if resta == 0 || tem != id || id == 0 {
        return;
    }
    let Ok(tex) = Identifier::parse(&textura) else { return };
    let [w, h] = draw.size();
    let lado = (w.min(h) * 0.6).floor();
    let (x, y) = ((w - lado) / 2.0, (h - lado) / 2.0);
    let borda = (lado * 0.05).max(4.0);
    draw.fill([x - borda, y - borda, lado + 2.0 * borda, lado + 2.0 * borda], 0xFF_E8_DE_C8);
    let l = LADO as i32;
    let _ = draw.draw_gui(&mut |c| c.texture(&tex, [x, y, lado, lado], GuiBlitRegion::new([0.0, 0.0], [l, l], [l, l]), 0xFFFF_FFFF));
}
