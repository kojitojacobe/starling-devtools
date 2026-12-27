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

/// Um pedido: disparar (`animation` com nome), parar tudo (`animation` vazio) ou parar só uma
/// (`animation` = [`STOP`] e o nome dela).
#[derive(Clone, Debug, PartialEq)]
pub struct Command {
    pub seq: i32,
    /// Tempo de jogo (`getGameTime`) do nível da entidade quando o pedido foi feito; 0 se
    /// desconhecido.
    pub time: i64,
    pub controller: String,
    pub animation: String,
}

/// No começo de `Command::animation`: parar esta animação, e não tocar.
const STOP: char = '!';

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
    prune(&mut log.0, controller.unwrap_or_default(), animation, time);
    log.0.push(Command { seq, time, controller: controller.unwrap_or_default().to_string(), animation: animation.to_string() });
    if log.0.len() > KEEP {
        let extra = log.0.len() - KEEP;
        log.0.drain(..extra);
    }
    key.set(host, target.holder(), log)
}

/// Tira os pedidos que o novo torna inúteis e que todos os clientes já receberam: sobra lugar para
/// os que ainda valem (um voo em repetição não some depois de oito mordidas).
fn prune(log: &mut Vec<Command>, controller: &str, animation: &str, now: i64) {
    let name = animation.trim_start_matches(STOP);
    log.retain(|c| {
        let old = c.time > 0 && now - c.time > FRESH_TICKS;
        let same = c.controller == controller && (name.is_empty() || c.animation.trim_start_matches(STOP) == name);
        !(old && same)
    });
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

/// Servidor: para só `animation` em `target`; as outras disparadas continuam (0.6.0).
pub fn stop_animation(host: &mut dyn Host, target: Target, animation: &str) -> Result<(), AttachmentError> {
    push(host, target, None, &format!("{STOP}{animation}"))
}

/// Os pedidos que continuam valendo para quem chega agora (0.6.0): em cada controlador, o último, se
/// ele repete ou segura o fim. `owners`: os controladores de uma animação, e se nele ela perdura.
fn in_effect(log: &[Command], owners: impl Fn(&str) -> Vec<(String, bool)>) -> Vec<usize> {
    let mut playing: HashMap<String, usize> = HashMap::new();
    for (i, c) in log.iter().enumerate() {
        if c.animation.is_empty() {
            playing.retain(|name, _| !c.controller.is_empty() && *name != c.controller);
        } else if let Some(name) = c.animation.strip_prefix(STOP) {
            playing.retain(|_, at| log[*at].animation != name);
        } else {
            for (name, lasts) in owners(&c.animation) {
                if !c.controller.is_empty() && c.controller != name {
                    continue;
                }
                if lasts {
                    playing.insert(name, i);
                } else {
                    playing.remove(&name);
                }
            }
        }
    }
    playing.into_values().collect()
}

/// Último pedido aplicado por entidade, neste cliente.
static SEEN: Mutex<Option<HashMap<u32, i32>>> = Mutex::new(None);

fn apply(entity: u32, c: &Command) {
    let controller = if c.controller.is_empty() { None } else { Some(c.controller.as_str()) };
    let renderers = super::render::ENTITY_RENDERERS.read().unwrap_or_else(|p| p.into_inner()).clone();
    for (_, r) in &renderers {
        if c.animation.is_empty() {
            r.stop_trigger(entity, controller);
        } else if let Some(name) = c.animation.strip_prefix(STOP) {
            r.stop_animation(entity, name);
        } else {
            r.trigger(entity, controller, &c.animation);
        }
    }
    for p in super::player::players() {
        if c.animation.is_empty() {
            p.stop_trigger(entity, controller);
        } else if let Some(name) = c.animation.strip_prefix(STOP) {
            p.with_animator(entity, |a| a.stop_trigger(name));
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
            // aparecer (a entidade pode ser desenhada um quadro antes de o attachment chegar): só
            // valem os que repetem ou seguram o fim e ninguém parou.
            None => {
                let entity = host.entity(id);
                let now = entity.and_then(|e| e.level(host)).and_then(|l| l.game_time(host)).filter(|_| drawn(id));
                let kind = entity.and_then(|e| e.kind(host)).and_then(|k| k.id(host).map(|i| i.to_string()));
                let renderers = super::render::ENTITY_RENDERERS.read().unwrap_or_else(|p| p.into_inner()).clone();
                let on = in_effect(&log.0, |name| {
                    renderers.iter().filter(|(t, _)| Some(t) == kind.as_ref()).flat_map(|(_, r)| r.owners(name)).collect()
                });
                for (i, c) in log.0.iter().enumerate() {
                    if on.contains(&i) || now.is_some_and(|now| c.time > 0 && now - c.time <= FRESH_TICKS) {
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
    seen.retain(|id, _| {
        let here = alive.contains(id);
        if !here {
            for (_, r) in super::render::ENTITY_RENDERERS.read().unwrap_or_else(|p| p.into_inner()).iter() {
                r.forget(*id);
            }
        }
        here
    });
}

#[cfg(test)]
mod tests {
    use super::*;

    fn log(names: &[&str]) -> Vec<Command> {
        let one = |(i, a): (usize, &&str)| Command { seq: i as i32, time: 100, controller: String::new(), animation: (*a).into() };
        names.iter().enumerate().map(one).collect()
    }

    /// fly e hover repetem no mesmo controlador; roar toca uma vez nele; breath repete em outro.
    fn owners(name: &str) -> Vec<(String, bool)> {
        match name {
            "fly" | "hover" => vec![("a".into(), true)],
            "roar" => vec![("a".into(), false)],
            _ => vec![("b".into(), true)],
        }
    }

    #[test]
    fn quem_chega_depois_ve_so_o_que_continua() {
        let on = |names: &[&str]| {
            let mut v = in_effect(&log(names), owners);
            v.sort_unstable();
            v
        };
        assert_eq!(on(&["fly", "breath", "hover"]), [1, 2]);
        assert_eq!(on(&["fly", "breath", "!breath"]), [0]);
        assert_eq!(on(&["fly", "breath", ""]), [0usize; 0]);
        assert_eq!(on(&["fly", "roar"]), [0usize; 0]);
    }

    #[test]
    fn a_lista_guarda_o_que_vale() {
        let mut l = log(&["fly", "bite", "breath", "bite"]);
        prune(&mut l, "", "bite", 105);
        assert_eq!(l.len(), 4); // recentes: podem não ter chegado a todos
        prune(&mut l, "", "bite", 200);
        assert_eq!(l.iter().map(|c| c.animation.as_str()).collect::<Vec<_>>(), ["fly", "breath"]);
        prune(&mut l, "", "!breath", 200);
        assert_eq!(l.len(), 1);
        prune(&mut l, "", "", 200);
        assert!(l.is_empty());
    }
}
