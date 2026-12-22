//! Gatilhos que rodam pela fila: o hook anota o que aconteceu e a função roda no tick do servidor.
//! Muitos hooks chegam no meio de uma conta do jogo, sem acesso ao mundo; aqui eles não precisam dele.
//! Copiado para o mod como `src/sm_evento.rs` só quando ele usa um desses gatilhos, um evento de
//! pisar em bloco ou os métodos `:event_*()`.
#![allow(dead_code, clippy::all)]

use std::collections::HashMap;
use std::sync::Mutex;

use mod_api::{BlockState, EffectKey, EntityRef, Host, ItemKey, LevelDimension, LevelRef, ServerHost};

use crate::sm_rt::{self as rt, Ent, V3};

/// Máximo de anotações esperando o próximo tick (uma explosão enorme não trava o jogo).
const LIMITE: usize = 1024;

/// Em que mundo aconteceu, como o hook contou.
pub(crate) enum Mundo {
    Qualquer,
    Nome(String),
    Fixo(LevelDimension),
    Nivel(LevelRef),
}

/// Para quem a função roda.
pub(crate) enum Quem {
    Jogador(u128),
    /// Só roda se a entidade for um jogador.
    Entidade(u32),
    /// O jogador mais perto do lugar, no mesmo mundo.
    Perto(Mundo, V3),
    /// Cada jogador do mundo (ou do servidor, com `Mundo::Qualquer`).
    Todos(Mundo),
}

/// O `:event_id()`: guardado como chave e virado em texto só quando a função roda.
#[derive(Clone)]
pub(crate) enum Nome {
    Vazio,
    Texto(String),
    Bloco(BlockState),
    Item(ItemKey),
    Efeito(EffectKey),
}

struct Nota {
    gatilho: usize,
    quem: Quem,
    pos: Option<V3>,
    nome: Nome,
    valor: f64,
}

#[derive(Clone)]
struct Dados {
    pos: Option<V3>,
    nome: String,
    valor: f64,
}

static FILA: Mutex<Vec<Nota>> = Mutex::new(Vec::new()); // devtools: processo (limpo em reset)
static ATUAL: Mutex<Option<Dados>> = Mutex::new(None); // devtools: processo (limpo em reset)
static ANTES: Mutex<Option<HashMap<(u128, usize), Leitura>>> = Mutex::new(None); // devtools: processo (limpo em reset)
static ANTES_MOB: Mutex<Option<HashMap<(u32, &'static str), bool>>> = Mutex::new(None); // devtools: processo (limpo em reset)
static PISANDO: Mutex<Option<HashMap<u128, Corpo>>> = Mutex::new(None); // devtools: processo (limpo em reset)

pub(crate) fn reset() {
    FILA.lock().unwrap_or_else(|p| p.into_inner()).clear();
    *ATUAL.lock().unwrap_or_else(|p| p.into_inner()) = None;
    *ANTES.lock().unwrap_or_else(|p| p.into_inner()) = None;
    *ANTES_MOB.lock().unwrap_or_else(|p| p.into_inner()) = None;
    *PISANDO.lock().unwrap_or_else(|p| p.into_inner()) = None;
}

/// Anota um acontecimento; a função roda no próximo tick do servidor.
pub(crate) fn anotar(gatilho: usize, quem: Quem, pos: Option<V3>, nome: Nome, valor: f64) {
    let mut fila = FILA.lock().unwrap_or_else(|p| p.into_inner());
    if fila.len() < LIMITE {
        fila.push(Nota { gatilho, quem, pos, nome, valor });
    }
}

/// Como `anotar`, mas uma vez por tick para a mesma entidade (hooks que perguntam várias vezes).
pub(crate) fn anotar_uma_vez(gatilho: usize, id: u32, pos: Option<V3>, nome: Nome, valor: f64) {
    let repetida = FILA.lock().unwrap_or_else(|p| p.into_inner()).iter()
        .any(|n| n.gatilho == gatilho && matches!(n.quem, Quem::Entidade(e) if e == id));
    if !repetida {
        anotar(gatilho, Quem::Entidade(id), pos, nome, valor);
    }
}

/// Anota para o jogador mais perto da entidade. O lugar é lido agora: no próximo tick ela pode não existir.
pub(crate) fn anotar_perto_de(h: &dyn ServerHost, gatilho: usize, id: u32, pos: Option<V3>, nome: Nome, valor: f64) {
    let Some(e) = h.entity(id) else { return };
    let aqui = rt::pos(h, Some(e));
    let quem = Quem::Perto(Mundo::Nome(rt::dimension(h, Some(e))), aqui);
    anotar(gatilho, quem, pos.or(Some(aqui)), nome, valor);
}

/// O mundo da entidade é esse? (sem saber o mundo, vale qualquer um)
fn no_mundo(h: &dyn Host, e: EntityRef, m: &Mundo) -> bool {
    match m {
        Mundo::Qualquer => true,
        Mundo::Nome(n) => rt::dimension(h, Some(e)) == *n,
        Mundo::Fixo(d) => rt::dimension(h, Some(e)) == d.key().id(),
        Mundo::Nivel(l) => l.dimension().id(h) == Some(rt::dimension(h, Some(e)).as_str()),
    }
}

fn jogadores(h: &dyn ServerHost, m: &Mundo) -> Vec<EntityRef> {
    h.players().server_players().into_iter().map(|p| p.entity()).filter(|e| no_mundo(h, *e, m)).collect()
}

pub(crate) fn mais_perto(h: &dyn ServerHost, m: &Mundo, p: V3) -> Ent {
    let longe = |e: &EntityRef| {
        let q = rt::pos(h, Some(*e));
        (0..3).map(|i| (q[i] - p[i]).powi(2)).sum::<f64>()
    };
    jogadores(h, m).into_iter().min_by(|a, b| longe(a).total_cmp(&longe(b)))
}

fn quem_roda(h: &dyn ServerHost, quem: &Quem) -> Vec<EntityRef> {
    match quem {
        Quem::Jogador(id) => h.player(*id).map(|p| p.entity()).into_iter().collect(),
        Quem::Entidade(id) => h.entity(*id).filter(|e| rt::is_player(h, Some(*e))).into_iter().collect(),
        Quem::Perto(m, p) => mais_perto(h, m, *p).into_iter().collect(),
        Quem::Todos(m) => jogadores(h, m),
    }
}

/// Roda o que foi anotado até aqui. O que os scripts causarem agora fica para o próximo tick.
pub(crate) fn rodar(h: &mut dyn ServerHost, despachar: fn(&mut dyn ServerHost, usize, EntityRef)) {
    let fila = std::mem::take(&mut *FILA.lock().unwrap_or_else(|p| p.into_inner()));
    for nota in fila {
        let quem = quem_roda(&*h, &nota.quem);
        if quem.is_empty() {
            continue;
        }
        let nome = match &nota.nome {
            Nome::Vazio => String::new(),
            Nome::Texto(t) => t.clone(),
            Nome::Bloco(b) => rt::state_id(&*h, *b),
            Nome::Item(i) => i.id(&*h).unwrap_or("").to_string(),
            Nome::Efeito(e) => e.id(&*h).unwrap_or("").to_string(),
        };
        let dados = Dados { pos: nota.pos, nome, valor: nota.valor };
        for e in quem {
            *ATUAL.lock().unwrap_or_else(|p| p.into_inner()) = Some(dados.clone());
            despachar(&mut *h, nota.gatilho, e);
        }
    }
    *ATUAL.lock().unwrap_or_else(|p| p.into_inner()) = None;
}

// ---- métodos dos scripts

fn atual<T>(ler: impl FnOnce(&Dados) -> T) -> Option<T> {
    ATUAL.lock().unwrap_or_else(|p| p.into_inner()).as_ref().map(ler)
}

pub fn event_pos(h: &dyn Host, e: Ent) -> V3 {
    atual(|d| d.pos).flatten().unwrap_or_else(|| rt::pos(h, e))
}

pub fn event_id(h: &dyn Host, e: Ent) -> String {
    let _ = (h, e);
    atual(|d| d.nome.clone()).unwrap_or_default()
}

pub fn event_value(h: &dyn Host, e: Ent) -> f64 {
    let _ = (h, e);
    atual(|d| d.valor).unwrap_or(0.0)
}

// ---- estados do jogador: comparados a cada tick

#[derive(Clone, PartialEq)]
enum Leitura {
    Vale(bool),
    Lugar(String),
}

fn ler(h: &dyn Host, e: Ent, estado: &str) -> Leitura {
    let vida = || rt::health(h, e);
    Leitura::Vale(match estado {
        "sneak" => rt::is_crouching(h, e),
        "unsneak" => !rt::is_crouching(h, e),
        "sprint_stop" => !rt::is_sprinting(h, e),
        "fly_stop" => !rt::is_flying(h, e),
        "swim" => rt::is_swimming(h, e),
        "swim_stop" => !rt::is_swimming(h, e),
        "enter_water" => rt::in_water(h, e),
        "leave_water" => !rt::in_water(h, e),
        "enter_lava" => rt::in_lava(h, e),
        "leave_lava" => !rt::in_lava(h, e),
        "glide" => rt::is_gliding(h, e),
        "glide_stop" => !rt::is_gliding(h, e),
        "catch_fire" => rt::on_fire(h, e),
        "extinguish" => !rt::on_fire(h, e),
        "climb" => rt::is_climbing(h, e),
        "land" => rt::on_ground(h, e),
        "raise_shield" => rt::is_blocking(h, e),
        "low_health" => vida() > 0.0 && vida() <= 6.0,
        "full_health" => vida() >= rt::max_health(h, e),
        "hungry" => rt::food(h, e) <= 6.0,
        "rained_on" => rt::is_raining_here(h, e),
        "day_start" => rt::is_day(h, e),
        "night_start" => !rt::is_day(h, e),
        "biome_change" => return Leitura::Lugar(rt::biome(h, e)),
        "chunk_change" => {
            let b = rt::bloco(rt::pos(h, e));
            return Leitura::Lugar(format!("{},{}", b[0] >> 4, b[2] >> 4));
        }
        _ => false,
    })
}

/// Anota os estados que mudaram neste tick. A 1ª leitura de cada jogador só serve de base.
pub(crate) fn estados(h: &dyn ServerHost, lista: &[(usize, &str)]) {
    let jogadores = h.players().server_players();
    let mut g = ANTES.lock().unwrap_or_else(|p| p.into_inner());
    let antes = g.get_or_insert_with(HashMap::new);
    antes.retain(|(id, _), _| jogadores.iter().any(|p| p.uuid() == *id));
    for p in jogadores {
        let e = Some(p.entity());
        for (gatilho, estado) in lista {
            let agora = ler(h, e, estado);
            let velha = antes.insert((p.uuid(), *gatilho), agora.clone());
            if velha.is_none_or(|v| v == agora) || agora == Leitura::Vale(false) {
                continue;
            }
            let nome = match agora {
                Leitura::Lugar(l) => Nome::Texto(l),
                Leitura::Vale(_) => Nome::Vazio,
            };
            anotar(*gatilho, Quem::Jogador(p.uuid()), None, nome, 0.0);
        }
    }
}

// ---- estados do mob (on_enter_water, on_land... dos scripts de mob)

fn ler_mob(h: &dyn Host, e: Ent, estado: &str) -> bool {
    let vida = rt::health(h, e);
    match estado {
        "low_health" => vida > 0.0 && vida <= rt::max_health(h, e) * 0.25,
        _ => ler(h, e, estado) == Leitura::Vale(true),
    }
}

/// Os mobs que entraram num estado neste tick: (mob, índice do script, estado). `lista` diz que script quer
/// que estado. A 1ª leitura de cada mob só serve de base.
pub(crate) fn estados_mob(h: &dyn ServerHost, lista: &[(usize, &'static str)]) -> Vec<(EntityRef, usize, &'static str)> {
    let mut g = ANTES_MOB.lock().unwrap_or_else(|p| p.into_inner());
    let antes = g.get_or_insert_with(HashMap::new);
    let mut agora = HashMap::with_capacity(antes.len());
    let mut saida = Vec::new();
    for (id, dono) in rt::known() {
        let Some(e) = h.entity(id) else { continue };
        for (_, estado) in lista.iter().filter(|(d, _)| *d == dono) {
            let vale = ler_mob(h, Some(e), estado);
            if vale && antes.get(&(id, *estado)) == Some(&false) {
                saida.push((e, dono, *estado));
            }
            agora.insert((id, *estado), vale);
        }
    }
    *antes = agora;
    saida
}

// ---- pisar em blocos (on_step, on_leave, on_stand, on_land, on_sneak, on_jump) e atravessar
// (on_enter, on_inside, on_exit) dos scripts de bloco

#[derive(Clone, Copy, PartialEq)]
pub(crate) enum Passo {
    Pisou,
    Saiu,
    Parado,
    Caiu,
    Agachou,
    Pulou,
    Entrou,
    Dentro,
    SaiuDeDentro,
}

#[derive(Clone, PartialEq)]
struct Pe {
    lugar: [i32; 3],
    bloco: String,
}

/// O que se sabia de um jogador no tick anterior.
struct Corpo {
    /// O bloco embaixo dos pés; `None` no ar.
    pe: Option<Pe>,
    /// O bloco onde os pés estão (ar, grama alta, um bloco sem colisão).
    dentro: Pe,
    agachado: bool,
    altura: f64,
}

/// O que os pés de cada jogador fizeram neste tick: (passo, jogador, centro do bloco, id do bloco).
pub(crate) fn passos(h: &dyn ServerHost) -> Vec<(Passo, EntityRef, V3, String)> {
    let jogadores = h.players().server_players();
    let mut g = PISANDO.lock().unwrap_or_else(|p| p.into_inner());
    let corpos = g.get_or_insert_with(HashMap::new);
    corpos.retain(|id, _| jogadores.iter().any(|p| p.uuid() == *id));
    let mut saida = Vec::new();
    for p in jogadores {
        let e = p.entity();
        let pos = rt::pos(h, Some(e));
        let bloco_em = |v: V3| Pe { lugar: rt::bloco(v), bloco: rt::block_at(h, Some(e), rt::Pt::V(v)) };
        let agora = Corpo {
            pe: rt::on_ground(h, Some(e)).then(|| bloco_em([pos[0], pos[1] - 1.0e-5, pos[2]])),
            dentro: bloco_em([pos[0], pos[1] + 1.0e-3, pos[2]]),
            agachado: rt::is_crouching(h, Some(e)),
            altura: pos[1],
        };
        let mut nota = |passo: Passo, x: &Pe| saida.push((passo, e, rt::centro(x.lugar), x.bloco.clone()));
        let antes = corpos.remove(&p.uuid());
        let pe_antes = antes.as_ref().and_then(|a| a.pe.as_ref());
        if pe_antes != agora.pe.as_ref() {
            if let Some(a) = pe_antes {
                if agora.pe.is_none() && antes.as_ref().is_some_and(|c| agora.altura > c.altura + 0.1) {
                    nota(Passo::Pulou, a);
                }
                nota(Passo::Saiu, a);
            }
            if let Some(a) = &agora.pe {
                if pe_antes.is_none() {
                    nota(Passo::Caiu, a);
                }
                nota(Passo::Pisou, a);
            }
        }
        if let Some(a) = &agora.pe {
            if agora.agachado && antes.as_ref().is_some_and(|c| !c.agachado) {
                nota(Passo::Agachou, a);
            }
            nota(Passo::Parado, a);
        }
        let dentro_antes = antes.as_ref().map(|c| &c.dentro);
        if dentro_antes != Some(&agora.dentro) {
            if let Some(a) = dentro_antes {
                nota(Passo::SaiuDeDentro, a);
            }
            nota(Passo::Entrou, &agora.dentro);
        }
        nota(Passo::Dentro, &agora.dentro);
        corpos.insert(p.uuid(), agora);
    }
    saida
}
