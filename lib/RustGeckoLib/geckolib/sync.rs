//! Animações disparadas pelo servidor (os pacotes `EntityAnimTriggerPacket` e
//! `StopTriggeredEntityAnimPacket` do GeckoLib), feitas com um attachment sincronizado do
//! Starling: o servidor anota o pedido na entidade ou no jogador e cada cliente o aplica aos
//! renderizadores registrados ([`super::register_entity`]) e aos animadores de jogador
//! ([`super::register_player`]).
//!
//! Ligação:
//! - no `register` do mod: `geckolib::sync::register(registrar, "mymod")` (o mod-biblioteca já
//!   registra o seu, `rustgeckolib:anim_trigger`; numa cópia do núcleo, cada mod registra o dele);
//! - no servidor: `geckolib::sync::trigger(host, Target::Entity(id), Some("acoes"), "rugido")`;
//! - no cliente: [`super::client_tick`] lê os pedidos novos sozinho.
//!
//! Um pedido feito antes de a entidade aparecer para um cliente não toca nele (como no Java,
//! que só manda o pacote a quem já vê a entidade).

use mod_api::{
    AttachmentCodec, AttachmentDescriptor, AttachmentSyncCodec, CodecContext, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries, ClientHost, Compound,
    Holder, Host, Registrar, Tag,
};
use std::collections::HashMap;
use std::sync::{Mutex, RwLock};

/// Quantos pedidos ficam guardados por entidade (vários no mesmo tick chegam todos).
const KEEP: usize = 8;

/// Um pedido: disparar (`animation` com nome) ou parar (`animation` vazio).
#[derive(Clone, Debug, PartialEq)]
pub struct Command {
    pub seq: i32,
    /// Tempo de jogo (`getGameTime`) do nível da entidade quando o pedido foi feito; 0 se
    /// desconhecido.
    pub time: i64,
    pub controller: String,
    pub animation: String,
}

/// Os últimos pedidos de uma entidade.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Log(pub Vec<Command>);

fn text(tag: Option<&Tag>) -> String {
    match tag {
        Some(Tag::String(s)) => s.to_string_lossy(),
        _ => String::new(),
    }
}

fn encode(log: &Log) -> Result<Compound, AttachmentError> {
    let list = log
        .0
        .iter()
        .map(|c| {
            Tag::Compound(
                [
                    ("s".into(), Tag::Int(c.seq)),
                    ("t".into(), Tag::Long(c.time)),
                    ("c".into(), Tag::String(c.controller.as_str().into())),
                    ("a".into(), Tag::String(c.animation.as_str().into())),
                ]
                .into(),
            )
        })
        .collect();
    Ok([("l".into(), Tag::List(list))].into())
}

fn decode(c: &Compound) -> Result<Log, AttachmentError> {
    let Some(Tag::List(list)) = c.get(&"l".into()) else { return Ok(Log::default()) };
    let mut out = Vec::new();
    for t in list {
        if let Tag::Compound(e) = t {
            let seq = match e.get(&"s".into()) {
                Some(Tag::Int(v)) => *v,
                _ => continue,
            };
            let time = match e.get(&"t".into()) {
                Some(Tag::Long(v)) => *v,
                _ => 0,
            };
            out.push(Command { seq, time, controller: text(e.get(&"c".into())), animation: text(e.get(&"a".into())) });
        }
    }
    Ok(Log(out))
}

// Base 12.05: os codecs recebem um `CodecContext`, o de disco pode omitir a chave (`Option`) e o
// de sincronização é um tipo à parte, que sabe se é o primeiro envio (`initial`).
fn disk_encode(v: &Log, _: &CodecContext) -> Result<Option<Compound>, AttachmentError> {
    encode(v).map(Some)
}

fn sync_encode(v: &Log, _: &CodecContext, _initial: bool) -> Result<Option<Compound>, AttachmentError> {
    encode(v).map(Some)
}

fn ctx_decode(c: &Compound, _: &CodecContext) -> Result<Log, AttachmentError> {
    decode(c)
}

const CODEC: AttachmentCodec<Log> = AttachmentCodec { encode: disk_encode, decode: ctx_decode };
const SYNC: AttachmentSyncCodec<Log> = AttachmentSyncCodec { encode: sync_encode, decode: ctx_decode };

static KEY: RwLock<Option<AttachmentKey<Log>>> = RwLock::new(None);

/// Registra o attachment `<mod_id>:anim_trigger` (no hook `register`, nos dois lados).
pub fn register(registrar: &mut dyn Registrar, mod_id: &str) {
    // o descritor guarda o id para sempre; um registro por mod e por carga do jogo
    let id: &'static str = Box::leak(format!("{mod_id}:anim_trigger").into_boxed_str());
    let descriptor = AttachmentDescriptor::new(id, Log::default).serialize(CODEC).sync(SYNC);
    match registrar.register_attachment_type(descriptor) {
        Ok(key) => *KEY.write().unwrap_or_else(|p| p.into_inner()) = Some(key),
        Err(e) => eprintln!("[geckolib] attachment {id} recusado: {e:?}"),
    }
}

/// Em quem tocar a animação.
#[derive(Clone, Copy, Debug)]
pub enum Target {
    /// Uma entidade, pelo id.
    Entity(u32),
    /// Um jogador, pelo UUID (anima com os [`super::PlayerAnimator`]).
    Player(u128),
}

impl Target {
    fn holder(self) -> Holder {
        match self {
            Self::Entity(id) => Holder::Entity(id),
            Self::Player(uuid) => Holder::Player(uuid),
        }
    }
}

fn push(host: &mut dyn Host, target: Target, controller: Option<&str>, animation: &str) -> Result<(), AttachmentError> {
    let key = KEY.read().unwrap_or_else(|p| p.into_inner()).clone().ok_or_else(|| AttachmentError::Undeclared {
        package_id: "geckolib".to_owned(),
        attachment_id: "anim_trigger".to_owned(),
    })?;
    let holder = target.holder();
    let time = game_time(&*host, target).unwrap_or(0);
    let mut log = key.get(host, holder, Log::clone)?;
    let seq = log.0.last().map_or(1, |c| c.seq.wrapping_add(1));
    log.0.push(Command { seq, time, controller: controller.unwrap_or_default().to_string(), animation: animation.to_string() });
    if log.0.len() > KEEP {
        let extra = log.0.len() - KEEP;
        log.0.drain(..extra);
    }
    key.set(host, target.holder(), log)
}

fn game_time(host: &dyn Host, target: Target) -> Option<i64> {
    let entity = match target {
        Target::Entity(id) => host.entity(id)?,
        Target::Player(uuid) => host.player(uuid)?.entity(),
    };
    entity.level(host)?.game_time(host)
}

/// Na primeira leitura de uma entidade já desenhada, só valem os pedidos desta idade (ticks):
/// os mais velhos foram feitos antes de ela aparecer para este cliente.
const FRESH_TICKS: i64 = 10;

/// Servidor: dispara `animation` (registrada com `triggerable`) em `target` para todos os
/// clientes. `controller: None` tenta em todos os controladores.
pub fn trigger(host: &mut dyn Host, target: Target, controller: Option<&str>, animation: &str) -> Result<(), AttachmentError> {
    push(host, target, controller, animation)
}

/// Servidor: para a animação disparada em `target`.
pub fn stop(host: &mut dyn Host, target: Target, controller: Option<&str>) -> Result<(), AttachmentError> {
    push(host, target, controller, "")
}

/// Último pedido aplicado por entidade, neste cliente.
static SEEN: Mutex<Option<HashMap<u32, i32>>> = Mutex::new(None);

fn apply(entity: u32, c: &Command) {
    let controller = if c.controller.is_empty() { None } else { Some(c.controller.as_str()) };
    let renderers = super::render::ENTITY_RENDERERS.read().unwrap_or_else(|p| p.into_inner()).clone();
    for (_, r) in &renderers {
        if c.animation.is_empty() {
            r.stop_trigger(entity, controller);
        } else {
            r.trigger(entity, controller, &c.animation);
        }
    }
    for p in super::player::players() {
        if c.animation.is_empty() {
            p.stop_trigger(entity, controller);
        } else {
            p.trigger(entity, controller, &c.animation);
        }
    }
}

fn drawn(entity: u32) -> bool {
    let renderers = super::render::ENTITY_RENDERERS.read().unwrap_or_else(|p| p.into_inner()).clone();
    renderers.iter().any(|(_, r)| r.with_animator(entity, |_| ()).is_some())
        || super::player::players().iter().any(|p| p.with_animator(entity, |_| ()).is_some())
}

/// Cliente: aplica os pedidos novos (chamado por [`super::client_tick`]).
pub fn poll(host: &dyn ClientHost) {
    let Some(key) = KEY.read().unwrap_or_else(|p| p.into_inner()).clone() else { return };
    let Ok(q) = host.query(&key) else { return };
    let mut found: Vec<(u32, Log)> = Vec::new();
    let mut rows = q.iter();
    while let Ok(Some(row)) = rows.try_next() {
        let Ok(log) = host.attachment_read_scope().and_then(|sc| row.with_value(sc, Log::clone)) else { continue };
        let id = match row.holder {
            AttachmentHolder::Entity(e) => e.id(),
            AttachmentHolder::Player(p) => p.entity().id(),
            _ => continue,
        };
        found.push((id, log));
    }
    let mut seen = SEEN.lock().unwrap_or_else(|p| p.into_inner());
    let seen = seen.get_or_insert_with(HashMap::new);
    let mut alive = Vec::with_capacity(found.len());
    for (id, log) in found {
        alive.push(id);
        let last = log.0.last().map_or(0, |c| c.seq);
        match seen.get(&id).copied() {
            // Primeira linha desta entidade. Se ela já estava sendo desenhada e o pedido é
            // recente, ele foi feito com ela à vista: aplica. Os outros são de antes de ela
            // aparecer (a entidade pode ser desenhada um quadro antes de o attachment chegar):
            // só anota.
            None => {
                if drawn(id) {
                    let now = host.entity(id).and_then(|e| e.level(host)).and_then(|l| l.game_time(host));
                    for c in log.0.iter().filter(|c| now.is_some_and(|now| c.time > 0 && now - c.time <= FRESH_TICKS)) {
                        apply(id, c);
                    }
                }
            }
            Some(before) => {
                for c in log.0.iter().filter(|c| c.seq.wrapping_sub(before) > 0) {
                    apply(id, c);
                }
            }
        }
        seen.insert(id, last);
    }
    seen.retain(|id, _| alive.contains(id));
}
