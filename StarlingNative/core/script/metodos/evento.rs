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
    *PARADO.lock().unwrap_or_else(|p| p.into_inner()) = None;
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
    Numero(f64),
}

fn ler(h: &dyn Host, e: Ent, estado: &str) -> Leitura {
    let vida = || rt::health(h, e);
    let y = || rt::pos(h, e)[1];
    let hora = || rt::time_of_day(h, e);
    let lua = || rt::day(h, e).rem_euclid(8.0).floor();
    let luz = || rt::light_level(h, e, rt::Pt::E(e));
    let ceu = || rt::can_see_sky(h, e, rt::Pt::V(rt::eye_pos(h, e)));
    let dentro = || rt::block_at(h, e, rt::Pt::E(e));
    let embaixo = || {
        let p = rt::pos(h, e);
        rt::block_at(h, e, rt::Pt::V([p[0], p[1] - 0.01, p[2]]))
    };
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
        // 2.2.0
        "haste_start" => rt::has_effect(h, e, "minecraft:haste"),
        "jump_boost_start" => rt::has_effect(h, e, "minecraft:jump_boost"),
        "hunger_start" => rt::has_effect(h, e, "minecraft:hunger"),
        "water_breathing_start" => rt::has_effect(h, e, "minecraft:water_breathing"),
        "night_vision_start" => rt::has_effect(h, e, "minecraft:night_vision"),
        "mining_fatigue_start" => rt::has_effect(h, e, "minecraft:mining_fatigue"),
        "enter_river" => rt::biome(h, e).ends_with("river"),
        "enter_mountain" => rt::biome(h, e).ends_with("_peaks"),
        "enter_mushroom" => rt::biome(h, e).ends_with("mushroom_fields"),
        "enter_lush_cave" => rt::biome(h, e).ends_with("lush_caves"),
        "enter_cherry" => rt::biome(h, e).ends_with("cherry_grove"),
        "enter_badlands" => rt::biome(h, e).ends_with("badlands"),
        "step_farmland" => embaixo() == "minecraft:farmland",
        "poison_start" => rt::has_effect(h, e, "minecraft:poison"),
        "wither_start" => rt::has_effect(h, e, "minecraft:wither"),
        "regeneration_start" => rt::has_effect(h, e, "minecraft:regeneration"),
        "slowness_start" => rt::has_effect(h, e, "minecraft:slowness"),
        "blindness_start" => rt::has_effect(h, e, "minecraft:blindness"),
        "darkness_start" => rt::has_effect(h, e, "minecraft:darkness"),
        "nausea_start" => rt::has_effect(h, e, "minecraft:nausea"),
        "levitation_start" => rt::has_effect(h, e, "minecraft:levitation"),
        "strength_start" => rt::has_effect(h, e, "minecraft:strength"),
        "weakness_start" => rt::has_effect(h, e, "minecraft:weakness"),
        "slow_falling_start" => rt::has_effect(h, e, "minecraft:slow_falling"),
        "fire_resistance_start" => rt::has_effect(h, e, "minecraft:fire_resistance"),
        "bad_omen_start" => rt::has_effect(h, e, "minecraft:bad_omen"),
        "village_hero_start" => rt::has_effect(h, e, "minecraft:hero_of_the_village"),
        "enter_ocean" => rt::biome(h, e).ends_with("ocean"),
        "enter_forest" => rt::biome(h, e).ends_with("forest"),
        "enter_jungle" => rt::biome(h, e).ends_with("jungle"),
        "enter_swamp" => rt::biome(h, e).ends_with("swamp"),
        "enter_deep_dark" => rt::biome(h, e).ends_with("deep_dark"),
        "step_grass" => embaixo() == "minecraft:grass_block",
        "step_sand" => embaixo().ends_with(":sand") || embaixo().ends_with(":red_sand"),
        "step_snow" => embaixo().contains("snow"),
        "step_honey" => embaixo() == "minecraft:honey_block",
        "hold_weapon" => arma(&rt::held_item(h, e)),
        "hold_light" => luminoso(&rt::held_item(h, e)),
        "creeper_near" => rt::nearest(h, e, "minecraft:creeper", 8.0).is_some(),
        "villager_near" => rt::nearest(h, e, "minecraft:villager", 12.0).is_some(),
        "idle_start" => parado(h, e) >= 600,
        "idle_stop" => parado(h, e) < 600,
        "submerge" => rt::under_water(h, e),
        "surface" => !rt::under_water(h, e),
        "low_air" => rt::air(h, e) <= 100.0,
        "no_air" => rt::air(h, e) <= 0.0,
        "half_health" => vida() > 0.0 && vida() <= rt::max_health(h, e) * 0.5,
        "one_heart" => vida() > 0.0 && vida() <= 2.0,
        "well_fed" => rt::food(h, e) >= 20.0,
        "starving" => rt::food(h, e) <= 0.0,
        "leave_ground" => !rt::on_ground(h, e),
        "climb_stop" => !rt::is_climbing(h, e),
        "lower_shield" => !rt::is_blocking(h, e),
        "rain_shelter" => !rt::is_raining_here(h, e),
        "walk_start" => andando(h, e),
        "walk_stop" => !andando(h, e),
        "freeze" => rt::frozen_ticks(h, e) >= 140.0,
        "thaw" => rt::frozen_ticks(h, e) <= 0.0,
        "turn_invisible" => rt::is_invisible(h, e),
        "turn_visible" => !rt::is_invisible(h, e),
        "glow_start" => rt::is_glowing(h, e),
        "glow_stop" => !rt::is_glowing(h, e),
        "absorption_start" => rt::absorption(h, e) > 0.0,
        "absorption_end" => rt::absorption(h, e) <= 0.0,
        "enter_darkness" => luz() <= 3.0,
        "leave_darkness" => luz() > 3.0,
        "go_outside" => ceu(),
        "go_inside" => !ceu(),
        "rain_start" => rt::is_raining(h, e),
        "rain_stop" => !rt::is_raining(h, e),
        "thunder_start" => rt::is_thundering(h, e),
        "thunder_stop" => !rt::is_thundering(h, e),
        "noon" => hora() >= 6000.0 && hora() < 12000.0,
        "sunset" => hora() >= 12000.0,
        "midnight" => hora() >= 18000.0,
        "sunrise" => hora() >= 23000.0,
        "full_moon" => !rt::is_day(h, e) && lua() == 0.0,
        "new_moon" => !rt::is_day(h, e) && lua() == 4.0,
        "enter_village" => vila(h, e),
        "leave_village" => !vila(h, e),
        "enter_raid" => invasao(h, e),
        "leave_raid" => !invasao(h, e),
        "enter_nether" => rt::dimension(h, e) == "minecraft:the_nether",
        "leave_nether" => rt::dimension(h, e) != "minecraft:the_nether",
        "enter_end" => rt::dimension(h, e) == "minecraft:the_end",
        "leave_end" => rt::dimension(h, e) != "minecraft:the_end",
        "enter_deep" => y() < 0.0,
        "leave_deep" => y() >= 0.0,
        "high_place" => y() >= 200.0,
        "fall_void" => y() < fundo(h, e),
        "long_fall" => rt::fall_distance(h, e) >= 10.0,
        "hands_empty" => vazio(&rt::held_item(h, e)) && vazio(&rt::offhand_item(h, e)),
        "tool_worn" => rt::held_max_damage(h, e) > 0.0 && rt::held_damage(h, e) >= rt::held_max_damage(h, e) * 0.9,
        "inventory_full" => espacos_livres(h, e) == 0,
        "inventory_space" => espacos_livres(h, e) > 0,
        "armor_full" => pecas(h, e) == 4,
        "armor_none" => pecas(h, e) == 0,
        "player_near" => !rt::nearby(h, e, "player", 16.0).is_empty(),
        "player_far" => rt::nearby(h, e, "player", 16.0).is_empty(),
        "monster_near" => monstro(h, e, 12.0),
        "monster_gone" => !monstro(h, e, 12.0),
        "targeted" => na_mira(h, e),
        "untargeted" => !na_mira(h, e),
        "effects_start" => tem_efeito(h, e),
        "effects_end" => !tem_efeito(h, e),
        "enter_powder_snow" => dentro() == "minecraft:powder_snow",
        "enter_web" => dentro() == "minecraft:cobweb",
        "leave_web" => dentro() != "minecraft:cobweb",
        "enter_portal" => dentro() == "minecraft:nether_portal",
        "leave_portal" => dentro() != "minecraft:nether_portal",
        "step_ice" => embaixo().ends_with("ice"),
        "step_magma" => embaixo() == "minecraft:magma_block",
        "step_soul_sand" => embaixo() == "minecraft:soul_sand",
        "step_slime" => embaixo() == "minecraft:slime_block",
        "look_mob" => rt::looking_at_entity(h, e, 16.0).is_some(),
        "look_away" => rt::looking_at_entity(h, e, 16.0).is_none(),
        "look_up" => rt::pitch(h, e) <= -60.0,
        "look_down" => rt::pitch(h, e) >= 60.0,
        "held_change" => return Leitura::Lugar(rt::held_item(h, e)),
        "offhand_change" => return Leitura::Lugar(rt::offhand_item(h, e)),
        "helmet_change" => return Leitura::Lugar(rt::equipment(h, e, "head")),
        "chestplate_change" => return Leitura::Lugar(rt::equipment(h, e, "chest")),
        "leggings_change" => return Leitura::Lugar(rt::equipment(h, e, "legs")),
        "boots_change" => return Leitura::Lugar(rt::equipment(h, e, "feet")),
        "ground_change" => return Leitura::Lugar(embaixo()),
        "look_block" => return Leitura::Lugar(rt::block_at(h, e, rt::Pt::V(rt::looking_at(h, e, 5.0)))),
        "facing_change" => return Leitura::Lugar(rt::facing(h, e)),
        "pose_change" => return Leitura::Lugar(e.and_then(|x| x.pose(h)).unwrap_or("").to_string()),
        "health_change" => return Leitura::Numero(vida()),
        "armor_change" => return Leitura::Numero(rt::attribute(h, e, "minecraft:armor")),
        "max_health_change" => return Leitura::Numero(rt::max_health(h, e)),
        "air_change" => return Leitura::Numero(rt::air(h, e)),
        "light_change" => return Leitura::Numero(luz()),
        "altitude_change" => return Leitura::Numero(y().floor()),
        "hour_change" => return Leitura::Numero(((hora() / 1000.0).floor() + 6.0) % 24.0),
        "new_day" => return Leitura::Numero(rt::day(h, e)),
        "enter_cold" => temperatura(h, e) < 0.15,
        "enter_hot" => temperatura(h, e) >= 1.5,
        "border_near" => perto_da_borda(h, e),
        "animal_near" => animal(h, e, 12.0),
        "no_saturation" => rt::saturation(h, e) <= 0.0,
        "xp_change" => return Leitura::Numero(rt::xp_total(h, e)),
        "speed_change" => return Leitura::Numero(rt::attribute(h, e, "minecraft:movement_speed")),
        _ => false,
    })
}

// ---- leituras que mais de um estado usa

/// Onde cada jogador estava e há quantos ticks não sai do lugar (o jogo não guarda a posição anterior dele).
static PARADO: Mutex<Option<HashMap<u32, (V3, u32)>>> = Mutex::new(None); // devtools: processo (limpo em reset)

fn ver_parados(h: &dyn ServerHost) {
    let mut g = PARADO.lock().unwrap_or_else(|p| p.into_inner());
    let antes = g.take().unwrap_or_default();
    *g = Some(h.players().server_players().into_iter().map(|p| {
        let e = p.entity();
        let aqui = rt::pos(h, Some(e));
        let ticks = match antes.get(&e.id()) {
            Some((la, n)) if (la[0] - aqui[0]).abs() + (la[2] - aqui[2]).abs() < 0.003 => n.saturating_add(1),
            Some(_) => 0,
            None => 10,
        };
        (e.id(), (aqui, ticks))
    }).collect());
}

fn andando(h: &dyn Host, e: Ent) -> bool {
    let g = PARADO.lock().unwrap_or_else(|p| p.into_inner());
    match e.and_then(|e| g.as_ref()?.get(&e.id())) {
        Some((_, ticks)) => *ticks < 10,
        None => rt::is_moving(h, e),
    }
}

/// Há quantos ticks o jogador não sai do lugar.
fn parado(_h: &dyn Host, e: Ent) -> u32 {
    let g = PARADO.lock().unwrap_or_else(|p| p.into_inner());
    e.and_then(|e| g.as_ref()?.get(&e.id())).map_or(0, |(_, ticks)| *ticks)
}

fn arma(id: &str) -> bool {
    id.ends_with("_sword") || id.ends_with("_axe") || id.ends_with("_spear")
        || matches!(id, "minecraft:bow" | "minecraft:crossbow" | "minecraft:trident" | "minecraft:mace")
}

fn luminoso(id: &str) -> bool {
    id.ends_with("torch") || id.ends_with("lantern") || matches!(id, "minecraft:glowstone" | "minecraft:lava_bucket")
}

/// O mesmo bloco mudou a propriedade para `valor`? `fins`: como o id termina (vazio = qualquer bloco).
pub(crate) fn virou(l: &dyn mod_api::LevelHost, antes: mod_api::BlockState, agora: mod_api::BlockState, prop: &str,
                    valor: &str, fins: &[&str]) -> bool {
    if antes == agora || antes.block() != agora.block() {
        return false;
    }
    let Some(m) = l.block_states().metadata() else { return false };
    let serve = fins.is_empty() || m.name(agora.block()).is_ok_and(|id| fins.iter().any(|f| id.ends_with(f)));
    serve && m.property(agora, prop) == Ok(Some(valor)) && m.property(antes, prop) != Ok(Some(valor))
}

fn aqui(h: &dyn Host, e: Ent) -> Option<(LevelRef, [i32; 3])> {
    Some((e?.level(h)?, rt::bloco(rt::pos(h, e))))
}

fn vila(h: &dyn Host, e: Ent) -> bool {
    aqui(h, e).is_some_and(|(l, b)| l.is_village(h, b).unwrap_or(false))
}

fn invasao(h: &dyn Host, e: Ent) -> bool {
    aqui(h, e).and_then(|(l, b)| l.raid_at(h, b)).is_some_and(|r| r.is_active(h))
}

fn fundo(h: &dyn Host, e: Ent) -> f64 {
    aqui(h, e).and_then(|(l, _)| l.height(h)).map_or(f64::MIN, |(min, _)| f64::from(min))
}

fn temperatura(h: &dyn Host, e: Ent) -> f64 {
    let bioma = aqui(h, e).and_then(|(l, b)| Some((l, l.biome_at(h, b)?)));
    bioma.and_then(|(l, b)| l.biome_properties(h, &b)).map_or(0.8, |c| f64::from(c.temperature))
}

fn perto_da_borda(h: &dyn Host, e: Ent) -> bool {
    let p = rt::pos(h, e);
    aqui(h, e).and_then(|(l, _)| l.world_border(h)).is_some_and(|b| {
        (p[0] - b[0]).min(p[2] - b[1]).min(b[2] - p[0]).min(b[3] - p[2]) <= 10.0
    })
}

fn vazio(id: &str) -> bool {
    id.is_empty() || id == "minecraft:air"
}

fn espacos_livres(h: &dyn Host, e: Ent) -> usize {
    rt::jogador(h, e)
        .and_then(|p| p.with_inventory(h, |v| 36 - v.iter().take_while(|(i, _)| *i < 36).count()))
        .unwrap_or(1)
}

fn pecas(h: &dyn Host, e: Ent) -> usize {
    ["head", "chest", "legs", "feet"].iter().filter(|x| !vazio(&rt::equipment(h, e, x))).count()
}

fn da_categoria(h: &dyn Host, e: Ent, raio: f64, c: mod_api::MobCategory) -> bool {
    rt::nearby(h, e, "*", raio).iter().any(|x| x.classification(h) == Some(c))
}

fn monstro(h: &dyn Host, e: Ent, raio: f64) -> bool {
    da_categoria(h, e, raio, mod_api::MobCategory::Monster)
}

fn animal(h: &dyn Host, e: Ent, raio: f64) -> bool {
    da_categoria(h, e, raio, mod_api::MobCategory::Creature)
}

/// Algum mob a 32 blocos tem a entidade como alvo?
fn na_mira(h: &dyn Host, e: Ent) -> bool {
    e.is_some_and(|eu| rt::nearby(h, e, "*", 32.0).iter().any(|x| rt::target(h, Some(*x)).is_some_and(|t| t.id() == eu.id())))
}

fn tem_efeito(h: &dyn Host, e: Ent) -> bool {
    let mut tem = false;
    if let Some(l) = e.and_then(|e| h.living(e)) {
        let _ = l.visit_effects(h, &mut |_| {
            tem = true;
            core::ops::ControlFlow::Break(())
        });
    }
    tem
}

/// Anota os estados que mudaram neste tick. A 1ª leitura de cada jogador só serve de base.
pub(crate) fn estados(h: &dyn ServerHost, lista: &[(usize, &str)]) {
    if lista.iter().any(|(_, estado)| estado.starts_with("walk_") || estado.starts_with("idle_")) {
        ver_parados(h);
    }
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
            let (nome, valor) = match agora {
                Leitura::Lugar(l) => (Nome::Texto(l), 0.0),
                Leitura::Vale(_) => (Nome::Vazio, 0.0),
                Leitura::Numero(n) => (Nome::Vazio, n),
            };
            anotar(*gatilho, Quem::Jogador(p.uuid()), None, nome, valor);
        }
    }
}

// ---- estados do mob (on_enter_water, on_land... dos scripts de mob)

fn ler_mob(h: &dyn Host, e: Ent, estado: &str) -> bool {
    let vida = rt::health(h, e);
    match estado {
        "low_health" => vida > 0.0 && vida <= rt::max_health(h, e) * 0.25,
        "lose_target" => rt::target(h, e).is_none(),
        "grow_up" => !rt::is_baby(h, e),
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
