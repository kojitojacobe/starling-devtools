//! Contadores de desempenho (0.3.5): quanto a biblioteca desenhou e animou no último segundo.
//! Servem para medir no próprio aparelho, antes e depois de um ajuste (por exemplo, de um
//! [`super::Lod`]). Custam um incremento atômico por modelo desenhado, não por face.
//!
//! ```ignore
//! let s = geckolib::stats::snapshot();
//! println!("{}", geckolib::stats::summary());
//! ```

use std::sync::Mutex;
use std::sync::atomic::{AtomicU64, Ordering::Relaxed};
use std::time::Instant;

static MODELS: AtomicU64 = AtomicU64::new(0);
static QUADS: AtomicU64 = AtomicU64::new(0);
static UPDATES: AtomicU64 = AtomicU64::new(0);
static SKIPPED: AtomicU64 = AtomicU64::new(0);
static CULLED: AtomicU64 = AtomicU64::new(0);
static PARTICLES: AtomicU64 = AtomicU64::new(0);
static ANIM_NANOS: AtomicU64 = AtomicU64::new(0);

/// Números do último segundo completo.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
pub struct Stats {
    /// Modelos desenhados (entidade, bloco, camada, armadura...).
    pub models: u64,
    /// Faces (quads) enviadas ao Starling.
    pub quads: u64,
    /// Atualizações de animação (uma por entidade/bloco/jogador por quadro).
    pub animation_updates: u64,
    /// Atualizações puladas pelo [`super::Lod`] (pose do quadro anterior reaproveitada).
    pub lod_skipped_updates: u64,
    /// Entidades não desenhadas por estarem além de `Lod::max_distance`.
    pub lod_culled: u64,
    /// Partículas de keyframe criadas.
    pub particles: u64,
    /// Tempo gasto animando entidades, em milissegundos por segundo.
    pub animation_ms: f64,
}

static LAST: Mutex<(Option<Instant>, Stats)> = Mutex::new((None, Stats {
    models: 0,
    quads: 0,
    animation_updates: 0,
    lod_skipped_updates: 0,
    lod_culled: 0,
    particles: 0,
    animation_ms: 0.0,
}));

pub(crate) fn model(quads: u64) {
    MODELS.fetch_add(1, Relaxed);
    QUADS.fetch_add(quads, Relaxed);
}

pub(crate) fn update(nanos: u64) {
    UPDATES.fetch_add(1, Relaxed);
    ANIM_NANOS.fetch_add(nanos, Relaxed);
}

pub(crate) fn skipped() {
    SKIPPED.fetch_add(1, Relaxed);
}

pub(crate) fn culled() {
    CULLED.fetch_add(1, Relaxed);
}

pub(crate) fn particle() {
    PARTICLES.fetch_add(1, Relaxed);
}

/// Fecha o segundo (chamado por [`super::client_tick`]).
pub(crate) fn roll() {
    let mut g = LAST.lock().unwrap_or_else(|p| p.into_inner());
    let now = Instant::now();
    let start = *g.0.get_or_insert(now);
    let secs = now.duration_since(start).as_secs_f64();
    if secs < 1.0 {
        return;
    }
    let per = |a: &AtomicU64| (a.swap(0, Relaxed) as f64 / secs).round() as u64;
    g.1 = Stats {
        models: per(&MODELS),
        quads: per(&QUADS),
        animation_updates: per(&UPDATES),
        lod_skipped_updates: per(&SKIPPED),
        lod_culled: per(&CULLED),
        particles: per(&PARTICLES),
        animation_ms: ANIM_NANOS.swap(0, Relaxed) as f64 / 1.0e6 / secs,
    };
    g.0 = Some(now);
}

/// Números do último segundo completo.
pub fn snapshot() -> Stats {
    LAST.lock().unwrap_or_else(|p| p.into_inner()).1
}

/// Uma linha para log ou HUD.
pub fn summary() -> String {
    let s = snapshot();
    format!(
        "geckolib/s: {} modelos, {} faces, {} animações ({} puladas, {} cortadas), {} partículas, {:.2} ms animando",
        s.models, s.quads, s.animation_updates, s.lod_skipped_updates, s.lod_culled, s.particles, s.animation_ms
    )
}
