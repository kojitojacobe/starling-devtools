//! O que os controladores de jogador sabem do jogador, além do que o vanilla já põe na pose:
//! correr, estar no chão ou no ar, montar, a velocidade (lidos no cliente) e usar um item,
//! bloquear e golpear (que só o servidor sabe de outro jogador e por isso vão num attachment
//! sincronizado, `<mod>:player_state`, como a armadura).
//!
//! Tudo vira variável Molang (`query.is_sprinting`...) e aparece no controlador por
//! [`super::AnimationState::player`]. A lista completa está no README, seção 14.5.
//!
//! Ligação (o mod-biblioteca já faz):
//! 1. `register`: `geckolib::player_state::register(registrar, "mymod")`;
//! 2. `server_tick`: `geckolib::player_state::server_tick(host)`;
//! 3. `player_arm_swing`: `geckolib::player_state::arm_swing(host, event.player, event.hand)`;
//! 4. no cliente, [`super::client_tick`] lê tudo sozinho.
//!
//! Sem os itens 1 a 3 (numa cópia do núcleo), os estados do cliente continuam valendo; os do
//! servidor ficam sempre falsos.

use mod_api::{
    AttachmentDescriptor, AttachmentSyncCodec, CodecContext, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries, ClientHost, Compound,
    Hand, Holder, Registrar, ServerHost, Tag,
};
use std::collections::HashMap;
use std::sync::{Mutex, RwLock};

/// O que o servidor conta de um jogador.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Synced {
    /// A mão do item em uso (arco, comida, escudo...), `None` sem item em uso.
    pub using: Option<Hand>,
    /// O id do item em uso (`minecraft:bow`), vazio sem item em uso.
    pub using_item: String,
    /// Bloqueando com escudo (ou item com `minecraft:blocks_attacks`).
    pub blocking: bool,
    /// Conta os golpes de braço (sobe 1 a cada golpe).
    pub swings: i32,
    /// A mão do último golpe.
    pub swing_hand: Option<Hand>,
}

fn hand_code(h: Option<Hand>) -> i32 {
    match h {
        None => -1,
        Some(Hand::Main) => 0,
        Some(Hand::Off) => 1,
    }
}

fn hand_of(code: i32) -> Option<Hand> {
    match code {
        0 => Some(Hand::Main),
        1 => Some(Hand::Off),
        _ => None,
    }
}

fn int(c: &Compound, k: &str) -> i32 {
    match c.get(&k.into()) {
        Some(Tag::Int(v)) => *v,
        Some(Tag::Byte(v)) => i32::from(*v),
        _ => 0,
    }
}

fn encode(s: &Synced) -> Result<Compound, AttachmentError> {
    Ok([
        ("u".into(), Tag::Int(hand_code(s.using))),
        ("i".into(), Tag::String(s.using_item.as_str().into())),
        ("b".into(), Tag::Int(i32::from(s.blocking))),
        ("s".into(), Tag::Int(s.swings)),
        ("h".into(), Tag::Int(hand_code(s.swing_hand))),
    ]
    .into())
}

fn decode(c: &Compound) -> Result<Synced, AttachmentError> {
    let item = match c.get(&"i".into()) {
        Some(Tag::String(s)) => s.to_string_lossy(),
        _ => String::new(),
    };
    Ok(Synced {
        using: hand_of(if c.get(&"u".into()).is_some() { int(c, "u") } else { -1 }),
        using_item: item,
        blocking: int(c, "b") != 0,
        swings: int(c, "s"),
        swing_hand: hand_of(if c.get(&"h".into()).is_some() { int(c, "h") } else { -1 }),
    })
}

// Base 12.05: os codecs recebem um `CodecContext`, o de sincronização é um tipo à parte
// (`AttachmentSyncCodec`), que sabe se é o primeiro envio (`initial`).
fn sync_encode(v: &Synced, _: &CodecContext, _initial: bool) -> Result<Option<Compound>, AttachmentError> {
    encode(v).map(Some)
}

fn ctx_decode(c: &Compound, _: &CodecContext) -> Result<Synced, AttachmentError> {
    decode(c)
}


const SYNC: AttachmentSyncCodec<Synced> = AttachmentSyncCodec { encode: sync_encode, decode: ctx_decode };

static KEY: RwLock<Option<AttachmentKey<Synced>>> = RwLock::new(None);

fn key() -> Option<AttachmentKey<Synced>> {
    KEY.read().unwrap_or_else(|p| p.into_inner()).clone()
}

/// Registra o attachment `<mod_id>:player_state` (no hook `register`, nos dois lados).
pub fn register(registrar: &mut dyn Registrar, mod_id: &str) {
    let id: &'static str = Box::leak(format!("{mod_id}:player_state").into_boxed_str());
    match registrar.register_attachment_type(AttachmentDescriptor::new(id, Synced::default).sync(SYNC)) {
        Ok(key) => *KEY.write().unwrap_or_else(|p| p.into_inner()) = Some(key),
        Err(e) => eprintln!("[geckolib] attachment {id} recusado: {e:?}"),
    }
}

/// Servidor: o último estado escrito de cada jogador, para só escrever o que muda.
static SERVER: Mutex<Option<HashMap<u128, Synced>>> = Mutex::new(None);

fn update(host: &mut dyn ServerHost, uuid: u128, f: impl FnOnce(&mut Synced)) {
    let Some(key) = key() else { return };
    let mut g = SERVER.lock().unwrap_or_else(|p| p.into_inner());
    let map = g.get_or_insert_with(HashMap::new);
    let old = map.get(&uuid).cloned().unwrap_or_default();
    let mut new = old.clone();
    f(&mut new);
    if new != old && key.set(host, Holder::Player(uuid), new.clone()).is_ok() {
        map.insert(uuid, new);
    }
}

/// Servidor, a cada tick (`server_tick`): anota o item em uso e o bloqueio de cada jogador
/// (escreve só quando mudam).
pub fn server_tick(host: &mut dyn ServerHost) {
    if key().is_none() {
        return;
    }
    let players: Vec<_> = host.players().server_players().into_iter().map(|p| (p.uuid(), p.entity())).collect();
    for (uuid, entity) in &players {
        let Some(living) = host.living(*entity) else { continue };
        let using = living.used_item_hand(&*host);
        let using_item = using
            .and_then(|hand| living.with_hand_item(&*host, hand, |stack| stack.item()))
            .and_then(|item| item.id(&*host).map(str::to_string))
            .unwrap_or_default();
        let blocking = living.is_blocking(&*host).unwrap_or(false);
        update(host, *uuid, |s| {
            s.using = using;
            s.using_item = using_item;
            s.blocking = blocking;
        });
    }
    // esquece quem saiu
    let mut g = SERVER.lock().unwrap_or_else(|p| p.into_inner());
    if let Some(map) = g.as_mut() {
        map.retain(|uuid, _| players.iter().any(|(u, _)| u == uuid));
    }
}

/// Servidor, no hook `player_arm_swing`: conta o golpe. `hand` é o do evento (`mainhand`,
/// `offhand`).
pub fn arm_swing(host: &mut dyn ServerHost, player: u128, hand: &str) {
    let hand = if hand == "offhand" { Hand::Off } else { Hand::Main };
    update(host, player, |s| {
        s.swings = s.swings.wrapping_add(1);
        s.swing_hand = Some(hand);
    });
}

/// O que o cliente sabe de um jogador (por id de entidade), lido a cada tick.
#[derive(Clone, Debug, Default)]
pub struct PlayerInfo {
    /// No chão (`onGround`; a cópia do cliente, não a do servidor).
    pub on_ground: bool,
    pub sprinting: bool,
    /// Montado em algo (cavalo, barco, carrinho...).
    pub riding: bool,
    /// Velocidade em blocos por tick.
    pub velocity: [f64; 3],
    /// O que veio do servidor.
    pub synced: Synced,
    /// Tick do cliente ([`super::client_ticks`]) do último golpe visto; `None` sem golpe visto.
    pub swing_at: Option<u64>,
}

static CLIENT: RwLock<Option<HashMap<u32, PlayerInfo>>> = RwLock::new(None);

/// O que este cliente sabe do jogador `entity` (id da entidade), se ele foi animado há pouco.
pub fn info(entity: u32) -> Option<PlayerInfo> {
    CLIENT.read().unwrap_or_else(|p| p.into_inner()).as_ref().and_then(|m| m.get(&entity).cloned())
}

/// Cliente: lê o estado dos jogadores animados (chamado por [`super::client_tick`]).
pub(crate) fn poll(host: &dyn ClientHost) {
    let mut ids: Vec<u32> = super::player::players().iter().flat_map(|p| p.ids()).collect();
    if ids.is_empty() {
        return;
    }
    ids.sort_unstable();
    ids.dedup();
    let mut synced: HashMap<u32, Synced> = HashMap::new();
    if let Some(key) = key() {
        if let Ok(q) = host.query(&key) {
            let mut rows = q.iter();
            while let Ok(Some(row)) = rows.try_next() {
                let AttachmentHolder::Player(p) = row.holder else { continue };
                let Ok(s) = host.attachment_read_scope().and_then(|sc| row.with_value(sc, Synced::clone)) else { continue };
                synced.insert(p.entity().id(), s);
            }
        }
    }
    let now = super::client_ticks();
    let mut g = CLIENT.write().unwrap_or_else(|p| p.into_inner());
    let old = g.take().unwrap_or_default();
    let mut map = HashMap::with_capacity(ids.len());
    for id in ids {
        let Some(e) = host.entity(id) else { continue };
        let before = old.get(&id);
        let s = synced.remove(&id).unwrap_or_default();
        // um golpe novo é um `swings` diferente do que já foi visto; na primeira leitura, é velho
        let swing_at = match before {
            Some(b) if b.synced.swings != s.swings => Some(now),
            Some(b) => b.swing_at,
            None => None,
        };
        map.insert(
            id,
            PlayerInfo {
                on_ground: e.on_ground(host).unwrap_or(true),
                sprinting: e.is_sprinting(host).unwrap_or(false),
                riding: e.is_passenger(host).unwrap_or(false),
                velocity: e.delta_movement(host).unwrap_or([0.0; 3]),
                synced: s,
                swing_at,
            },
        );
    }
    *g = Some(map);
}

/// Duração do golpe de braço do vanilla, em ticks (`getCurrentSwingDuration` sem efeitos).
pub const SWING_TICKS: f64 = 6.0;

/// Escreve as variáveis Molang do jogador `id` (chamado antes dos controladores).
pub(crate) fn write_vars(vars: &mut super::Scope, id: u32, tick: f64, living: Option<&mod_api::LivingRenderState>) {
    let b = |v: bool| f64::from(u8::from(v));
    let info = info(id).unwrap_or_default();
    let [vx, vy, vz] = info.velocity;
    vars.set("query.is_on_ground", b(info.on_ground));
    vars.set("query.is_in_air", b(!info.on_ground && !info.riding));
    vars.set("query.is_jumping", b(!info.on_ground && !info.riding && vy > 0.0));
    vars.set("query.is_falling", b(!info.on_ground && !info.riding && vy < 0.0));
    vars.set("query.is_sprinting", b(info.sprinting));
    vars.set("query.is_riding", b(info.riding));
    vars.set("query.vertical_speed", vy * 20.0);
    vars.set("query.horizontal_speed", (vx * vx + vz * vz).sqrt() * 20.0);
    let s = &info.synced;
    vars.set("query.is_using_item", b(s.using.is_some()));
    vars.set("query.using_hand", f64::from(hand_code(s.using)));
    vars.set("query.is_blocking", b(s.blocking));
    let since = info.swing_at.map_or(f64::MAX, |at| (tick - at as f64).max(0.0));
    vars.set("query.swing_time", since.min(1.0e6));
    vars.set("query.is_swinging", b(since < SWING_TICKS));
    vars.set("query.swing_hand", f64::from(hand_code(s.swing_hand)));
    if let Some(l) = living {
        use mod_api::Pose;
        vars.set("query.is_in_water", b(l.is_in_water));
        vars.set("query.is_crawling", b(l.pose == Pose::Swimming && !l.is_in_water));
        vars.set("query.is_gliding", b(l.pose == Pose::FallFlying));
        vars.set("query.is_sleeping", b(l.pose == Pose::Sleeping));
        vars.set("query.is_spin_attacking", b(l.pose == Pose::SpinAttack));
        vars.set("query.is_dead", b(l.death_time > 0.0));
        vars.set("query.death_time", f64::from(l.death_time));
        vars.set("query.is_hurt", b(l.has_red_overlay && l.death_time <= 0.0));
    }
}

/// Os estados do jogador dentro de um controlador: `s.player().is_sprinting()`. Só fazem
/// sentido num [`super::PlayerAnimator`]; em outras coisas, tudo é falso.
pub struct PlayerView<'a> {
    vars: &'a super::Scope,
    entity: u32,
}

impl<'a> PlayerView<'a> {
    pub(crate) fn new(vars: &'a super::Scope, entity: u32) -> Self {
        Self { vars, entity }
    }

    fn flag(&self, name: &str) -> bool {
        self.vars.get(name) > 0.0
    }

    /// Id da entidade do jogador.
    pub fn entity_id(&self) -> u32 {
        self.entity
    }
    /// Em primeira pessoa (desenhando as mãos).
    pub fn is_first_person(&self) -> bool {
        self.flag("query.is_first_person")
    }
    pub fn is_moving(&self) -> bool {
        self.flag("query.is_moving")
    }
    pub fn is_on_ground(&self) -> bool {
        self.flag("query.is_on_ground")
    }
    /// Fora do chão e sem montaria (pulando, caindo, voando no criativo).
    pub fn is_in_air(&self) -> bool {
        self.flag("query.is_in_air")
    }
    /// No ar e subindo.
    pub fn is_jumping(&self) -> bool {
        self.flag("query.is_jumping")
    }
    /// No ar e descendo.
    pub fn is_falling(&self) -> bool {
        self.flag("query.is_falling")
    }
    pub fn is_sprinting(&self) -> bool {
        self.flag("query.is_sprinting")
    }
    pub fn is_sneaking(&self) -> bool {
        self.flag("query.is_sneaking")
    }
    /// Pose de nado (dentro d'água).
    pub fn is_swimming(&self) -> bool {
        self.flag("query.is_swimming") && self.flag("query.is_in_water")
    }
    /// Pose de nado fora d'água (rastejando num vão de 1 bloco).
    pub fn is_crawling(&self) -> bool {
        self.flag("query.is_crawling")
    }
    pub fn is_in_water(&self) -> bool {
        self.flag("query.is_in_water")
    }
    /// Voando de élitro.
    pub fn is_gliding(&self) -> bool {
        self.flag("query.is_gliding")
    }
    pub fn is_sleeping(&self) -> bool {
        self.flag("query.is_sleeping")
    }
    /// Girando com o tridente (correnteza).
    pub fn is_spin_attacking(&self) -> bool {
        self.flag("query.is_spin_attacking")
    }
    pub fn is_riding(&self) -> bool {
        self.flag("query.is_riding")
    }
    /// Tomando dano (o vermelho do vanilla, ~10 ticks).
    pub fn is_hurt(&self) -> bool {
        self.flag("query.is_hurt")
    }
    pub fn is_dead(&self) -> bool {
        self.flag("query.is_dead")
    }
    /// Usando um item (comer, beber, puxar o arco, levantar o escudo...). Vem do servidor.
    pub fn is_using_item(&self) -> bool {
        self.flag("query.is_using_item")
    }
    /// A mão do item em uso.
    pub fn using_hand(&self) -> Option<Hand> {
        hand_of(self.vars.get("query.using_hand") as i32)
    }
    /// O id do item em uso (`minecraft:bow`).
    pub fn using_item(&self) -> Option<String> {
        info(self.entity).map(|i| i.synced.using_item).filter(|s| !s.is_empty())
    }
    pub fn is_blocking(&self) -> bool {
        self.flag("query.is_blocking")
    }
    /// No meio de um golpe de braço (os 6 ticks do vanilla). Vem do servidor.
    pub fn is_swinging(&self) -> bool {
        self.flag("query.is_swinging")
    }
    /// Ticks desde o último golpe visto (muito grande sem golpe).
    pub fn swing_time(&self) -> f64 {
        self.vars.get("query.swing_time")
    }
    pub fn swing_hand(&self) -> Option<Hand> {
        hand_of(self.vars.get("query.swing_hand") as i32)
    }
    /// Blocos por segundo, para cima positivo.
    pub fn vertical_speed(&self) -> f64 {
        self.vars.get("query.vertical_speed")
    }
    /// Blocos por segundo no plano.
    pub fn horizontal_speed(&self) -> f64 {
        self.vars.get("query.horizontal_speed")
    }
}
