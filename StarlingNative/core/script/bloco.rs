//! Recursos de bloco do StarlingNative (gerado pelo compilador): blocos que viram para quem coloca
//! (`rotation = "horizontal"`) e blocos com assento (`seat`).
//!
//! O assento é uma entidade geral invisível (`<mod>:sm_seat`) onde o jogador monta. Ela some
//! quando fica vazia ou quando o bloco embaixo deixa de ser o móvel.

use std::sync::{Mutex, OnceLock};

use mod_api::{
    BlockPart, BlockState, EntityRef, EntitySpawn, GeneralEntityCategory, GeneralSavePolicy, Host, LevelSide,
    MirrorEvent, PlacementSource, PushReaction, Registrar, RotateEvent, ServerHost, SpawnBody,
    StateForPlacementEvent, StructureMirror, StructureRotation, WorldgenHost,
};

/// Blocos com assento: (id completo, altura do assento em blocos).
pub const SEATS: &[(&str, f64)] = &[/*SEATS*/];

/// Lados na ordem do giro horário (como `Direction.get2DDataValue` do vanilla: sul, oeste, norte, leste).
const LADOS: [&str; 4] = ["south", "west", "north", "east"];

static NS: OnceLock<String> = OnceLock::new();
/// Assentos vivos: (id da entidade, posição do bloco; None para um assento que veio do disco).
static ASSENTOS: Mutex<Vec<(u32, Option<[i32; 3]>)>> = Mutex::new(Vec::new());
static RELOGIO: Mutex<u32> = Mutex::new(0);

fn ns() -> &'static str {
    NS.get().map(String::as_str).unwrap_or("")
}

fn tipo_assento() -> String {
    format!("{}:sm_seat", ns())
}

/// Para onde a pessoa olha (yaw em graus do Minecraft: 0 = sul, 90 = oeste).
fn lado(yaw: f32) -> &'static str {
    LADOS[((yaw / 90.0 + 0.5).floor() as i32).rem_euclid(4) as usize]
}

fn girar(lado_atual: &str, passos: usize) -> &'static str {
    let i = LADOS.iter().position(|l| *l == lado_atual).unwrap_or(2);
    LADOS[(i + passos) % 4]
}

/// Parte dos blocos que giram: escolhe o lado ao colocar e acompanha as estruturas.
pub struct Giro;

#[mod_api::sunrise_part]
impl BlockPart for Giro {
    fn state_for_placement(&self, level: LevelSide<'_>, event: &mut StateForPlacementEvent<'_>) -> Option<Option<BlockState>> {
        let PlacementSource::Player { yaw, .. } = &event.context.source else { return None };
        let host = match level {
            LevelSide::Server(h) | LevelSide::Client(h) => h,
        };
        // Como no cfm: o móvel olha para o mesmo lado que a pessoa que coloca.
        host.state_with_property(event.state, "facing", lado(*yaw)).map(Some)
    }

    fn rotate(&self, context: &dyn WorldgenHost, event: &mut RotateEvent<'_>) {
        let passos = match event.rotation {
            StructureRotation::Clockwise90 => 1,
            StructureRotation::Clockwise180 => 2,
            StructureRotation::Counterclockwise90 => 3,
            _ => return,
        };
        let Some(atual) = context.state_property(event.state, "facing") else { return };
        if let Some(novo) = context.state_with_property(event.state, "facing", girar(&atual, passos)) {
            *event.rotated = novo;
        }
    }

    fn mirror(&self, context: &dyn WorldgenHost, event: &mut MirrorEvent<'_>) {
        let Some(atual) = context.state_property(event.state, "facing") else { return };
        let novo = match (event.mirror, atual.as_str()) {
            (StructureMirror::LeftRight, "north") => "south",
            (StructureMirror::LeftRight, "south") => "north",
            (StructureMirror::FrontBack, "east") => "west",
            (StructureMirror::FrontBack, "west") => "east",
            _ => return,
        };
        if let Some(estado) = context.state_with_property(event.state, "facing", novo) {
            *event.mirrored = estado;
        }
    }
}

/// Liga as partes dos blocos que giram e declara a entidade do assento.
pub fn register(r: &mut dyn Registrar, ns: &str, girando: &[&str]) {
    let _ = NS.set(ns.to_string());
    for id in girando {
        let chave = r.block_key(id);
        r.block_part(chave, Giro);
    }
    if !SEATS.is_empty() {
        // Sem desenho próprio (fica invisível), sem colisão, salva com o mundo (sem salvar
        // não leva passageiro) e não sai do lugar com pistão.
        let _ = r.declare_general_entity(
            "sm_seat",
            GeneralEntityCategory::Misc,
            0.01,
            0.01,
            Some([0.0, 0.0, 0.0]),
            GeneralSavePolicy::Save,
            false,
            false,
            true,
            Some(PushReaction::IgnoreEntity),
            10,
            20,
            0,
            &[],
        );
    }
}

fn altura(bloco: &str) -> Option<f64> {
    SEATS.iter().find(|(id, _)| *id == bloco).map(|(_, a)| *a)
}

/// Id do bloco em `p`, sem as propriedades ("" se não está carregado).
pub fn block_id(h: &dyn Host, e: EntityRef, p: [i32; 3]) -> String {
    e.level(h)
        .and_then(|level| level.block_state(h, p))
        .and_then(|s| h.block_state_string(s))
        .map(|s| s.split('[').next().unwrap_or("").to_string())
        .unwrap_or_default()
}

/// Senta `e` no móvel do bloco `p` (`bloco` é o id dele). false se o bloco não tem assento,
/// se já tem alguém sentado, se a pessoa está agachada ou já montada em algo.
pub fn sit_on_block(h: &mut dyn ServerHost, e: EntityRef, p: [i32; 3], bloco: &str) -> bool {
    let Some(a) = altura(bloco) else { return false };
    if e.vehicle(&*h).is_some() || e.is_crouching(&*h).unwrap_or(false) {
        return false;
    }
    if ASSENTOS.lock().is_ok_and(|v| v.iter().any(|(_, q)| *q == Some(p))) {
        return false;
    }
    let Some(level) = e.level(&*h) else { return false };
    let lado_bloco = level.block_property(&*h, p, "facing").map(str::to_string);
    let centro = [p[0] as f64 + 0.5, p[1] as f64 + a, p[2] as f64 + 0.5];
    let Some(assento) = level.spawn_entity(h, &tipo_assento(), centro, &EntitySpawn::new(SpawnBody::General)) else {
        return false;
    };
    // O assento olha para a frente do móvel (o contrário do lado para onde o modelo aponta).
    if let Some(l) = lado_bloco {
        let yaw = match l.as_str() { "south" => 0.0, "west" => 90.0, "north" => 180.0, _ => 270.0 };
        let _ = assento.set_rotation(h, yaw + 180.0, 0.0);
    }
    if e.start_riding(h, assento, false).is_err() {
        let _ = assento.discard(h);
        return false;
    }
    if let Ok(mut v) = ASSENTOS.lock() {
        v.push((assento.id(), Some(p)));
    }
    true
}

/// Está sentado num assento deste mod.
#[allow(dead_code)]
pub fn is_seated(h: &dyn Host, e: EntityRef) -> bool {
    e.vehicle(h).is_some_and(|v| ASSENTOS.lock().is_ok_and(|a| a.iter().any(|(id, _)| *id == v.id())))
}

/// Um assento entrou no mundo: os que vêm do disco são vigiados para sumirem se ficarem vazios.
pub fn joined(kind: &str, e: EntityRef) {
    if kind == tipo_assento() && let Ok(mut v) = ASSENTOS.lock() && !v.iter().any(|(id, _)| *id == e.id()) {
        v.push((e.id(), None));
    }
}

/// A cada meio segundo: tira os assentos vazios e os que perderam o móvel embaixo.
pub fn tick(h: &mut dyn ServerHost) {
    if let Ok(mut t) = RELOGIO.lock() {
        *t += 1;
        if *t % 10 != 0 {
            return;
        }
    }
    let lista: Vec<(u32, Option<[i32; 3]>)> = ASSENTOS.lock().map(|v| v.clone()).unwrap_or_default();
    let mut ficam = Vec::new();
    for (id, p) in lista {
        let Some(e) = h.entity(id) else { continue };
        let vazio = !e.is_vehicle(&*h).unwrap_or(false);
        let sem_movel = p.is_some_and(|p| altura(&block_id(&*h, e, p)).is_none());
        if vazio || sem_movel {
            let _ = e.discard(h);
        } else {
            ficam.push((id, p));
        }
    }
    if let Ok(mut v) = ASSENTOS.lock() {
        *v = ficam;
    }
}

/// Servidor parando: esquece os assentos (os que ficaram no mundo voltam pelo `joined`).
pub fn reset() {
    if let Ok(mut v) = ASSENTOS.lock() {
        v.clear();
    }
}

// ---- Pontes para os scripts (:sit e :is_seated recebem a entidade como Option) ----

/// `:sit(ponto)`: senta no bloco com assento do ponto.
#[allow(dead_code)]
pub fn sit_at(h: &mut dyn ServerHost, e: Option<EntityRef>, p: crate::sm_rt::Pt) -> bool {
    let (Some(e), Some(v)) = (e, crate::sm_rt::pt(&*h, p)) else { return false };
    let q = [v[0].floor() as i32, v[1].floor() as i32, v[2].floor() as i32];
    let bloco = block_id(&*h, e, q);
    sit_on_block(h, e, q, &bloco)
}

/// `:is_seated()`.
#[allow(dead_code)]
pub fn is_seated_ent(h: &dyn Host, e: Option<EntityRef>) -> bool {
    e.is_some_and(|e| is_seated(h, e))
}
