//! Blocos animados: o `GeoBlockRenderer` do GeckoLib, sobre o hook `block_entity_submit` do
//! Starling. O bloco precisa de uma block entity (como no Java); o desenho dela fica por conta
//! deste renderizador.
//!
//! ```ignore
//! static MAQUINA: LazyLock<GeoBlockRenderer> = LazyLock::new(|| {
//!     GeoBlockRenderer::defaulted("mymod", "maquina")
//!         .controller(AnimationController::new("giro", 0, |s| s.loop_anim("animation.maquina.giro")))
//! });
//!
//! fn block_entity_submit(&self, host: &dyn ClientHost, event: &mut BlockEntitySubmitEvent<'_>) {
//!     if event.block == "mymod:maquina" {
//!         MAQUINA.submit(host, event);
//!     }
//! }
//! ```

use super::animator::{Animator, FrameInput};
use super::cache;
use super::controller::AnimationController;
use super::render::{BoneStyle, DrawHooks, draw_model, draw_model_with};
use mod_api::{BlockEntityDrawContext, BlockEntitySubmitEvent, BlockMetadata, ClientHost, HostBlockStates};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

type StyleFn = dyn Fn(&str, [i32; 3]) -> Option<BoneStyle> + Send + Sync;
type BoneDrawFn = dyn Fn([i32; 3], &mut dyn BlockEntityDrawContext) + Send + Sync;

struct Instance {
    animator: Animator,
    seen: Instant,
}

/// Renderizador de bloco com modelo e animações GeckoLib. Uma animação por posição de bloco.
pub struct GeoBlockRenderer {
    model: String,
    animations: Option<String>,
    texture: String,
    controllers: Vec<AnimationController>,
    glow: Vec<String>,
    rotate: bool,
    bone_reset_time: f64,
    style_fn: Option<Arc<StyleFn>>,
    at_bones: Vec<(String, Arc<BoneDrawFn>)>,
    static_geometry: bool,
    instances: Mutex<(HashMap<[i32; 3], Instance>, u32)>,
}

impl GeoBlockRenderer {
    /// `model`: `mymod:geo/block/maquina.geo.json`; `texture`: o sprite `mymod:block/maquina`.
    pub fn new(model: &str, texture: &str) -> Self {
        Self {
            model: model.into(),
            animations: None,
            texture: texture.into(),
            controllers: Vec::new(),
            glow: Vec::new(),
            rotate: true,
            bone_reset_time: 5.0,
            style_fn: None,
            at_bones: Vec::new(),
            static_geometry: false,
            instances: Mutex::new((HashMap::new(), 0)),
        }
    }

    /// Caminhos padrão do `DefaultedBlockGeoModel`: `<mod>:geo/block/<nome>.geo.json`,
    /// `<mod>:animations/block/<nome>.animation.json` e o sprite `<mod>:block/<nome>`.
    pub fn defaulted(mod_id: &str, name: &str) -> Self {
        Self::new(&format!("{mod_id}:geo/block/{name}.geo.json"), &format!("{mod_id}:block/{name}"))
            .animations(&format!("{mod_id}:animations/block/{name}.animation.json"))
    }

    pub fn animations(mut self, id: &str) -> Self {
        self.animations = Some(id.into());
        self
    }

    pub fn controller(mut self, c: AnimationController) -> Self {
        self.controllers.push(c);
        self
    }

    /// Camada que brilha no escuro com outro sprite.
    pub fn glow_layer(mut self, sprite: &str) -> Self {
        self.glow.push(sprite.into());
        self
    }

    /// Tipo de render da textura (veja `GeoEntityRenderer::render_type`).
    pub fn render_type(self, kind: super::texture::RenderType) -> Self {
        super::texture::set_render_type(&self.texture, kind);
        self
    }

    /// Gira o modelo pela propriedade `facing` do bloco, como o GeckoLib (padrão: sim).
    pub fn rotate_by_facing(mut self, on: bool) -> Self {
        self.rotate = on;
        self
    }

    pub fn bone_reset_time(mut self, ticks: f64) -> Self {
        self.bone_reset_time = ticks;
        self
    }

    /// Modelo parado (0.3.5): o Starling guarda a geometria desenhada (`draw.keep()`) e não
    /// chama mais o desenho até o bloco, a luz ou os pacotes de recursos mudarem. É o maior
    /// ganho possível para blocos decorativos. Use só sem animações (elas congelariam no
    /// primeiro quadro) e sem `bone_style`/`at_bone` que mudem com o tempo.
    pub fn static_geometry(mut self, on: bool) -> Self {
        self.static_geometry = on;
        self
    }

    /// Textura, cor ou visibilidade por osso (`DynamicGeoBlockRenderer`).
    pub fn bone_style(mut self, f: impl Fn(&str, [i32; 3]) -> Option<BoneStyle> + Send + Sync + 'static) -> Self {
        self.style_fn = Some(Arc::new(f));
        self
    }

    /// Desenha algo preso ao osso `bone` (um item, um bloco), com a pilha no pivô dele.
    pub fn at_bone(mut self, bone: &str, f: impl Fn([i32; 3], &mut dyn BlockEntityDrawContext) + Send + Sync + 'static) -> Self {
        self.at_bones.push((bone.into(), Arc::new(f)));
        self
    }

    /// Dispara uma animação `triggerable` no bloco em `pos` (no cliente).
    pub fn trigger(&self, pos: [i32; 3], controller: Option<&str>, animation: &str) -> bool {
        let known = self.controllers.iter().any(|c| controller.is_none_or(|n| n == c.name) && c.has_trigger(animation));
        if !known {
            return false;
        }
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        let inst = g.0.entry(pos).or_insert_with(|| self.new_instance());
        inst.animator.trigger(controller, animation)
    }

    /// Mexe no animador do bloco em `pos` (variáveis Molang, controladores).
    pub fn with_animator<R>(&self, pos: [i32; 3], f: impl FnOnce(&mut Animator) -> R) -> Option<R> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.0.get_mut(&pos).map(|i| f(&mut i.animator))
    }

    fn new_instance(&self) -> Instance {
        let mut animator = Animator::new(&self.controllers);
        animator.bone_reset_time = self.bone_reset_time;
        Instance { animator, seen: Instant::now() }
    }

    /// Desenha o bloco (chame no `block_entity_submit` quando `event.block` for o seu).
    pub fn submit(&self, host: &dyn ClientHost, event: &mut BlockEntitySubmitEvent<'_>) {
        let Some(model) = cache::model(&self.model) else { return };
        let file = self.animations.as_deref().and_then(cache::animations);
        let draw = &mut *event.draw;
        let pos = event.pos;
        let tick = draw.animation_time();
        // lido antes do lock (nada do host com o lock do renderizador preso)
        let yaw = if self.rotate { facing_yaw(host, event.state) } else { Some(0.0) };
        let pose = {
            let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
            let (map, count) = &mut *g;
            *count = count.wrapping_add(1);
            if *count % 1024 == 0 {
                let now = Instant::now();
                map.retain(|_, i| now.duration_since(i.seen) < Duration::from_secs(30));
            }
            let inst = map.entry(pos).or_insert_with(|| self.new_instance());
            inst.seen = Instant::now();
            inst.animator.vars.set("query.life_time", tick / 20.0);
            let started = Instant::now();
            let input = FrameInput { tick, partial_tick: draw.partial(), position: pos.map(|v| f64::from(v) + 0.5), ..Default::default() };
            inst.animator.update(&model, file.as_deref(), input);
            super::stats::update(started.elapsed().as_nanos() as u64);
            let events = inst.animator.take_events();
            let pose = inst.animator.pose().clone();
            let ns = self.model.split(':').next().unwrap_or("minecraft");
            for e in &events {
                match &e.data {
                    super::animation::EventData::Sound { effect } => {
                        let id = if effect.contains(':') { effect.clone() } else { format!("{ns}:{effect}") };
                        super::render::queue_sound(id, pos.map(|v| f64::from(v) + 0.5));
                    }
                    super::animation::EventData::Particle { effect, locator, .. } => {
                        // localizador girado como o modelo (facing horizontal); sem ele, o centro
                        let base = [f64::from(pos[0]) + 0.5, f64::from(pos[1]), f64::from(pos[2]) + 0.5];
                        let at = match (super::particles::locator_point(&model, &pose, locator), yaw) {
                            (Some(p), Some(y)) => super::particles::to_world(p, [1.0; 3], y, base),
                            _ => [base[0], base[1] + 0.5, base[2]],
                        };
                        super::particles::queue_event(effect, ns, at);
                    }
                    _ => {}
                }
            }
            pose
        };
        draw.push();
        draw.translate([0.5, 0.0, 0.5]);
        if self.rotate {
            let states = host.block_states();
            let facing = states.property(event.state, "facing").ok().flatten();
            match facing {
                Some("south") => draw.rotate_about([0.0, 1.0, 0.0], 180.0, [0.0; 3]),
                Some("west") => draw.rotate_about([0.0, 1.0, 0.0], 90.0, [0.0; 3]),
                Some("east") => draw.rotate_about([0.0, 1.0, 0.0], 270.0, [0.0; 3]),
                Some("up") => draw.rotate_about([1.0, 0.0, 0.0], 90.0, [0.0; 3]),
                Some("down") => draw.rotate_about([1.0, 0.0, 0.0], -90.0, [0.0; 3]),
                _ => {}
            }
        }
        let style = |_: usize, b: &super::geo::GeoBone| self.style_fn.as_ref().and_then(|f| f(&b.name, pos));
        let mut at_bone = |_: usize, b: &super::geo::GeoBone, d: &mut dyn BlockEntityDrawContext| {
            for (name, f) in &self.at_bones {
                if *name == b.name {
                    f(pos, d);
                }
            }
        };
        let mut hooks = DrawHooks {
            style: self.style_fn.as_ref().map(|_| &style as &super::render::StyleFn<'_>),
            at_bone: if self.at_bones.is_empty() { None } else { Some(&mut at_bone as &mut super::render::AtBoneFn<'_>) },
        };
        draw_model_with(draw, &model, &pose, &self.texture, 0xFFFFFF, &mut hooks);
        for sprite in &self.glow {
            draw.unlit(true);
            super::render::draw_layer(draw, &model, &pose, sprite, 0xFFFFFF);
            draw.unlit(false);
        }
        draw.pop();
        if self.static_geometry {
            draw.keep();
        }
    }
}

/// Giro em Y que o `rotate_by_facing` aplica (`None` para `up`/`down`, que giram em X).
fn facing_yaw(host: &dyn ClientHost, state: mod_api::BlockState) -> Option<f32> {
    match host.block_states().property(state, "facing").ok().flatten() {
        Some("south") => Some(180.0),
        Some("west") => Some(90.0),
        Some("east") => Some(270.0),
        Some("up" | "down") => None,
        _ => Some(0.0),
    }
}
