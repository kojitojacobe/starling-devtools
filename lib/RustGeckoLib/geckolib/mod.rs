// RustGeckoLib — adaptação do GeckoLib para o Starling.
// Copyright (c) 2026 GeckoLib (Gecko, Eliot, AzureDoom, DerToaster, Tslat, Witixin)
// Copyright (c) 2026 Kojito Jacobe (port para o Starling; código escrito com Claude, Anthropic)
//
// Licença MIT: este aviso e o texto da licença (arquivo LICENSE do pacote RustGeckoLib, ou
// https://opensource.org/license/mit) devem ir junto em toda cópia desta pasta.
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.

//! GeckoLib para o Starling: modelos `.geo.json` e animações `.animation.json` do Blockbench
//! (formato Bedrock / GeckoLib), com controladores, transições, easing, Molang e eventos de
//! keyframe. Adaptação do GeckoLib 4.9.6 (NeoForge 1.21.1).
//!
//! Esta pasta é autônoma: dá para copiá-la para `src/geckolib/` de qualquer mod nativo e
//! escrever `mod geckolib;`. Só usa `mod_api` (o `sunrise-mod-api`) e a biblioteca padrão.
//! Copiada, chame [`reload`] no `client_setup` e no `client_resources_reloaded`, e
//! [`client_tick`] no `client_tick_post`; o mod-biblioteca `rustgeckolib` faz isso sozinho.
//!
//! Uso rápido (cliente):
//! ```ignore
//! use geckolib::{AnimationController, GeoEntityRenderer, register_entity};
//!
//! fn register_entity_renderers(&self, _: &RegistrationContext, event: &mut RegisterEntityRenderersEvent<'_>) {
//!     let renderer = GeoEntityRenderer::defaulted("mymod", "coisa")
//!         .head_bone("head")
//!         .controller(AnimationController::new("movimento", 5, |s| {
//!             if s.is_moving() { s.loop_anim("animation.coisa.walk") } else { s.loop_anim("animation.coisa.idle") }
//!         }));
//!     register_entity(event, "mymod:coisa", renderer);
//! }
//! ```

pub mod animation;
pub mod armor;
pub mod animator;
pub mod block;
pub mod body;
pub mod cache;
pub mod controller;
pub(crate) mod faces;
pub mod geo;
pub mod hand;
pub mod item;
pub mod json;
pub mod molang;
pub mod particles;
pub mod player;
pub mod player_state;
pub mod render;
pub mod stats;
pub mod sync;
pub mod texture;

pub use animation::{Animation, AnimationFile, Easing, EventData, LoopType};
pub use animator::{Animator, BonePose, FrameInput, Pose, PoseEditor};
pub use cache::{animations, model, reload};
pub use controller::{AnimationController, AnimationState, Controller, KeyframeEvent, PlayState, RawAnimation, State};
pub use geo::{GeoBone, GeoCube, GeoModel, GeoQuad};
pub use molang::Scope;
pub use block::GeoBlockRenderer;
pub use body::{Aim, Lean, Trail};
pub use armor::{GeoArmorRenderer, register_armor};
pub use item::{GeoItemRenderer, assign_stack_id, register_item};
pub use particles::{ParticleAnimation, ParticleEffect, SpriteMode};
pub use player::{Blend, ItemPick, PlayerAnimator, register_player};
pub use player_state::{PlayerInfo, PlayerView};
pub use render::{BoneStyle, DrawHooks, FrameInfo, GeoEntityRenderer, Layer, Lod, Look, draw_model, draw_model_with, frame, register_entity};
pub use stats::Stats;
pub use sync::Target;
pub use texture::RenderType;

/// Versão desta adaptação.
pub const VERSION: &str = "0.6.2";

static CLIENT_TICKS: std::sync::atomic::AtomicU64 = std::sync::atomic::AtomicU64::new(0);

/// Ticks do cliente contados por [`client_tick`]: o relógio das animações de jogador e de item.
pub fn client_ticks() -> u64 {
    CLIENT_TICKS.load(std::sync::atomic::Ordering::Relaxed)
}

/// A cada tick do cliente: carrega arquivos pedidos que ainda faltam, prepara as texturas com
/// tipo de render e avança as animadas, aplica as animações disparadas pelo servidor, lê a
/// armadura vestida e o estado dos jogadores, lê o botão de usar (`on_use_with`), toca os sons
/// e solta as partículas de keyframe e fecha o segundo dos contadores ([`stats`]).
pub fn client_tick(host: &mut dyn mod_api::ClientHost) {
    CLIENT_TICKS.fetch_add(1, std::sync::atomic::Ordering::Relaxed);
    cache::load_pending(&*host);
    texture::tick(host);
    faces::tick(&*host);
    sync::poll(&*host);
    armor::poll(&*host);
    player_state::poll(&*host);
    render::play_sounds(&*host);
    player::client_tick(host);
    particles::spawn_pending(host);
    stats::roll();
}
