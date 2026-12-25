//! Barras de chefe dos scripts (`mob:show_boss_bar(...)`), copiado para o mod como `src/sm_boss.rs`.
//!
//! Cada mob com barra ganha uma barra personalizada do jogo (`/bossbar`) com o id
//! `<mod>:sm_boss_<n>`. A cada 5 ticks a barra acompanha a vida do mob e quem está perto
//! (até 48 blocos, no mesmo mundo) passa a vê-la. Ela some quando o mob morre, descarrega ou
//! quando o script chama `:hide_boss_bar()`. O jogo salva essas barras com o mundo: ao iniciar
//! o servidor, as que sobraram de uma sessão anterior são apagadas.
#![allow(dead_code)]

use std::sync::Mutex;

use mod_api::{BossBarColor, BossBarOverlay, BossBarRef, EntityRef, Host, ServerHost, Text};

const DISTANCIA: f64 = 48.0;
const MAXIMO: i32 = 1000;

/// (id da entidade, barra)
static BARRAS: Mutex<Vec<(u32, BossBarRef)>> = Mutex::new(Vec::new()); // devtools: reset() no server_stopped
static PROXIMA: Mutex<u32> = Mutex::new(0); // devtools: reset() no server_stopped

pub fn reset() {
    BARRAS.lock().unwrap_or_else(|p| p.into_inner()).clear();
    *PROXIMA.lock().unwrap_or_else(|p| p.into_inner()) = 0;
}

fn prefixo(ns: &str) -> String {
    format!("{ns}:sm_boss_")
}

/// Servidor iniciando: apaga as barras deste mod que o mundo salvou numa sessão anterior.
pub fn limpar_salvas(h: &mut dyn ServerHost, ns: &str) {
    let p = prefixo(ns);
    for bar in h.boss_bars() {
        if bar.id(&*h).is_some_and(|id| id.starts_with(&p)) {
            let _ = bar.remove(h);
        }
    }
}

fn cor(nome: &str) -> BossBarColor {
    match nome {
        "pink" => BossBarColor::Pink,
        "blue" => BossBarColor::Blue,
        "red" => BossBarColor::Red,
        "green" => BossBarColor::Green,
        "yellow" => BossBarColor::Yellow,
        "white" => BossBarColor::White,
        _ => BossBarColor::Purple,
    }
}

fn estilo(nome: &str) -> BossBarOverlay {
    match nome {
        "notched_6" => BossBarOverlay::Notched6,
        "notched_10" => BossBarOverlay::Notched10,
        "notched_12" => BossBarOverlay::Notched12,
        "notched_20" => BossBarOverlay::Notched20,
        _ => BossBarOverlay::Progress,
    }
}

fn barra_de(e: u32) -> Option<BossBarRef> {
    let v = BARRAS.lock().unwrap_or_else(|p| p.into_inner());
    v.iter().find(|x| x.0 == e).map(|x| x.1)
}

pub fn show(h: &mut dyn ServerHost, e: Option<EntityRef>, ns: &str, nome: &str, c: &str, s: &str) {
    let Some(e) = e else { return };
    if h.living(e).is_none() {
        return;
    }
    let nome: String = nome.chars().take(128).collect();
    let bar = match barra_de(e.id()) {
        Some(bar) => {
            let _ = bar.set_name(h, Text::literal(nome));
            bar
        }
        None => {
            let n = {
                let mut p = PROXIMA.lock().unwrap_or_else(|p| p.into_inner());
                *p += 1;
                *p
            };
            let id = format!("{}{n}", prefixo(ns));
            let Ok(Some(bar)) = h.create_boss_bar(&id, Text::literal(nome)) else { return };
            let _ = bar.set_max(h, MAXIMO);
            BARRAS.lock().unwrap_or_else(|p| p.into_inner()).push((e.id(), bar));
            bar
        }
    };
    let _ = bar.set_color(h, cor(c));
    let _ = bar.set_overlay(h, estilo(s));
    atualizar(h, e, bar);
}

pub fn hide(h: &mut dyn ServerHost, e: Option<EntityRef>) {
    let Some(e) = e else { return };
    let bar = {
        let mut v = BARRAS.lock().unwrap_or_else(|p| p.into_inner());
        let Some(i) = v.iter().position(|x| x.0 == e.id()) else { return };
        v.remove(i).1
    };
    let _ = bar.remove(h);
}

/// A vida do mob na barra e quem está perto vendo.
fn atualizar(h: &mut dyn ServerHost, e: EntityRef, bar: BossBarRef) {
    let (vida, max) = {
        let host: &dyn Host = &*h;
        let l = host.living(e);
        (l.and_then(|l| l.health(host)).unwrap_or(0.0), l.and_then(|l| l.max_health(host)).unwrap_or(1.0))
    };
    let valor = if max > 0.0 { ((vida / max).clamp(0.0, 1.0) * MAXIMO as f32).round() as i32 } else { 0 };
    let _ = bar.set_value(h, valor);
    let (onde, nivel) = (e.position(&*h), e.level(&*h));
    let vendo = bar.players(&*h).unwrap_or_default();
    let jogadores = h.players().server_players();
    for p in jogadores {
        let pe = p.entity();
        let perto = match (onde, pe.position(&*h)) {
            (Some(a), Some(b)) => {
                nivel.is_some() && pe.level(&*h) == nivel
                    && ((a[0] - b[0]).powi(2) + (a[1] - b[1]).powi(2) + (a[2] - b[2]).powi(2)).sqrt() <= DISTANCIA
            }
            _ => false,
        };
        let ja = vendo.contains(&p);
        if perto && !ja {
            let _ = bar.add_player(h, p);
        } else if !perto && ja {
            let _ = bar.remove_player(h, p);
        }
    }
}

/// A cada tick do servidor; o trabalho de verdade é a cada 5 ticks.
pub fn tick(h: &mut dyn ServerHost) {
    static CONTA: Mutex<u32> = Mutex::new(0); // devtools: processo (só conta ticks)
    {
        let mut c = CONTA.lock().unwrap_or_else(|p| p.into_inner());
        *c = c.wrapping_add(1);
        if *c % 5 != 0 {
            return;
        }
    }
    let barras = BARRAS.lock().unwrap_or_else(|p| p.into_inner()).clone();
    for (id, bar) in barras {
        let viva = h.entity(id).filter(|e| e.is_alive(&*h).unwrap_or(false));
        match viva {
            Some(e) => atualizar(h, e, bar),
            None => {
                BARRAS.lock().unwrap_or_else(|p| p.into_inner()).retain(|x| x.0 != id);
                let _ = bar.remove(h);
            }
        }
    }
}

/// Escurece o céu de quem vê a barra de chefe deste mob.
pub fn escurecer(h: &mut dyn ServerHost, e: Option<EntityRef>, ligado: bool) -> bool {
    e.and_then(|e| barra_de(e.id())).is_some_and(|b| b.set_darken_screen(h, ligado))
}

/// Põe neblina para quem vê a barra de chefe deste mob.
pub fn neblina(h: &mut dyn ServerHost, e: Option<EntityRef>, ligado: bool) -> bool {
    e.and_then(|e| barra_de(e.id())).is_some_and(|b| b.set_create_world_fog(h, ligado))
}

/// Toca a música do dragão para quem vê a barra de chefe deste mob.
pub fn musica(h: &mut dyn ServerHost, e: Option<EntityRef>, ligado: bool) -> bool {
    e.and_then(|e| barra_de(e.id())).is_some_and(|b| b.set_play_boss_music(h, ligado))
}
