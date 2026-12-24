//! Situações de animação que só o servidor conhece (atacando, pulando, pegando fogo...).
//! O servidor calcula as que o mob usa a cada tick e as manda aos jogadores só quando mudam;
//! o desenho as lê com `tem`. Copiado para o mod como `src/sm_estado.rs`.

use std::collections::HashMap;
use std::sync::{Mutex, OnceLock, RwLock};
use std::time::{Duration, Instant};

use mod_api::{
    AttachmentDescriptor, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries, AttachmentSyncCodec, ClientHost,
    CodecContext, Compound, EntityRef, EquipmentSlot, Hand, Holder, Host, LivingRef, Registrar, ServerHost, Tag,
};

/// O lugar de cada situação na lista é o número do seu bit.
const ESTADOS: [&str; /*QUANTOS*/] = [/*ESTADOS*/];

/// Ticks que um golpe continua valendo como "atacando".
const GOLPE: i32 = 10;

fn bit(nome: &str) -> u32 {
    ESTADOS.iter().position(|e| *e == nome).map_or(0, |i| 1 << i)
}

// ---- ligação entre o servidor e o jogo de cada um

static CHAVE: OnceLock<AttachmentKey<u32>> = OnceLock::new();

fn escrever(bits: &u32, _: &CodecContext, _inicial: bool) -> Result<Option<Compound>, AttachmentError> {
    Ok(Some([("b".into(), Tag::Int(*bits as i32))].into()))
}

fn ler(c: &Compound, _: &CodecContext) -> Result<u32, AttachmentError> {
    Ok(match c.get(&"b".into()) {
        Some(Tag::Int(v)) => *v as u32,
        _ => 0,
    })
}

pub fn register(registrar: &mut dyn Registrar) {
    let sync = AttachmentSyncCodec { encode: escrever, decode: ler };
    match registrar.register_attachment_type(AttachmentDescriptor::new("/*MOD*/:animation_state", u32::default).sync(sync)) {
        Ok(chave) => {
            let _ = CHAVE.set(chave);
        }
        Err(e) => eprintln!("[/*MOD*/] animation_state recusado: {e:?}"),
    }
}

// ---- servidor

/// Quem acertou um golpe há pouco. O jogo esquece o alvo assim que ele morre, e o golpe que mata também conta.
static GOLPES: Mutex<Vec<(u32, Instant)>> = Mutex::new(Vec::new()); // devtools: processo (cada um dura meio segundo)

fn golpes() -> std::sync::MutexGuard<'static, Vec<(u32, Instant)>> {
    let mut g = GOLPES.lock().unwrap_or_else(|p| p.into_inner());
    g.retain(|(_, quando)| quando.elapsed() < Duration::from_millis(50 * GOLPE as u64));
    g
}

/// living_damage_post: `id` acertou alguém corpo a corpo.
#[allow(dead_code)]
pub fn golpeou(id: u32) {
    golpes().push((id, Instant::now()));
}

/// Fora do chão por conta própria: não vale na água, montado nem subindo escada.
fn solto(h: &dyn Host, e: EntityRef, l: LivingRef) -> bool {
    !e.on_ground(h).unwrap_or(true)
        && !e.is_in_water(h).unwrap_or(false)
        && !e.is_passenger(h).unwrap_or(false)
        && !l.is_climbing(h).unwrap_or(false)
}

fn subida(h: &dyn Host, e: EntityRef) -> f64 {
    e.delta_movement(h).map_or(0.0, |v| v[1])
}

fn tem_alvo(h: &dyn Host, e: EntityRef) -> bool {
    h.mob(e).and_then(|m| m.target(h)).is_some()
}

fn vale(h: &dyn Host, e: EntityRef, l: LivingRef, nome: &str) -> bool {
    let sim = |v: Option<bool>| v.unwrap_or(false);
    match nome {
        "attacking" => {
            golpes().iter().any(|(id, _)| *id == e.id())
                || l.last_hurt_mob(h)
                    .zip(e.tick_count(h))
                    .is_some_and(|((_, quando), agora)| (0..GOLPE).contains(&agora.wrapping_sub(quando)))
        }
        "has_target" => tem_alvo(h, e),
        "chasing" => tem_alvo(h, e) && e.delta_movement(h).is_some_and(|v| v[0] * v[0] + v[2] * v[2] > 1.0e-4),
        "on_fire" => sim(e.is_on_fire(h)),
        "in_lava" => sim(e.is_in_lava(h)),
        "under_water" => sim(e.is_under_water(h)),
        "jumping" => solto(h, e, l) && subida(h, e) > 0.05,
        "falling" => solto(h, e, l) && subida(h, e) < -0.1,
        "climbing" => sim(l.is_climbing(h)),
        "riding" => sim(e.is_passenger(h)),
        "ridden" => sim(e.is_vehicle(h)),
        "low_health" => l.health(h).zip(l.max_health(h)).is_some_and(|(v, m)| v > 0.0 && v <= m * 0.25),
        "frozen" => e.ticks_frozen(h).is_some_and(|t| t >= 140),
        "using_item" => l.used_item_hand(h).is_some(),
        "blocking" => sim(l.is_blocking(h)),
        "tamed" => sim(l.is_tamed(h)),
        "holding_item" => l.with_hand_item(h, Hand::Main, |_| ()).is_some(),
        "armored" => [EquipmentSlot::Head, EquipmentSlot::Chest, EquipmentSlot::Legs, EquipmentSlot::Feet]
            .into_iter()
            .any(|s| l.with_equipment(h, s, |_| ()).is_some()),
        _ => false,
    }
}

/// No tick do mob: calcula as situações `usadas` e manda se alguma mudou.
pub fn tick(host: &mut dyn ServerHost, e: EntityRef, usadas: &[&str]) {
    let (Some(chave), Some(l)) = (CHAVE.get(), host.living(e)) else { return };
    let bits = usadas.iter().filter(|n| vale(&*host, e, l, n)).fold(0, |b, n| b | bit(n));
    let dono = || Holder::Entity(e.id());
    if chave.get(host, dono(), |b| *b).is_ok_and(|antes| antes != bits) {
        let _ = chave.set(host, dono(), bits);
    }
}

// ---- jogo de quem vê

static VISTOS: RwLock<Option<HashMap<u32, u32>>> = RwLock::new(None);

/// No tick do cliente: guarda o que chegou do servidor.
pub fn client_tick(host: &dyn ClientHost) {
    let Some(chave) = CHAVE.get() else { return };
    let Ok(todos) = host.query(chave) else { return };
    let mut novos = HashMap::new();
    let mut linhas = todos.iter();
    while let Ok(Some(linha)) = linhas.try_next() {
        let AttachmentHolder::Entity(e) = linha.holder else { continue };
        if let Ok(bits) = host.attachment_read_scope().and_then(|sc| linha.with_value(sc, |b| *b)) {
            novos.insert(e.id(), bits);
        }
    }
    *VISTOS.write().unwrap_or_else(|p| p.into_inner()) = Some(novos);
}

/// A entidade está nessa situação? (usado pelos controladores de animação)
pub fn tem(entidade: u32, nome: &str) -> bool {
    let vistos = VISTOS.read().unwrap_or_else(|p| p.into_inner());
    vistos.as_ref().and_then(|m| m.get(&entidade)).is_some_and(|b| b & bit(nome) != 0)
}
