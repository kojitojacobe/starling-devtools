//! Itens animados: o `GeoItemRenderer` do GeckoLib, sobre o renderizador especial de item do
//! Starling (`minecraft:special`). Os cubos de cada osso são assados uma vez ao carregar os
//! recursos; a cada quadro só as matrizes dos ossos mudam.
//!
//! O Starling assa os itens antes de qualquer hook ler arquivos, então o `.geo.json` do item
//! vem junto com o código (`include_str!`). As animações continuam sendo lidas da pasta
//! `animations/`, como as das entidades.
//!
//! ```ignore
//! fn register_special_model_renderer(&self, _: &RegistrationContext, event: &mut RegisterSpecialModelRendererEvent<'_>) {
//!     geckolib::register_item(event, GeoItemRenderer::new(
//!         "mymod:espada",                                          // o "type" no JSON do item
//!         include_str!("../assets/mymod/geo/item/espada.geo.json"),
//!         "mymod:item/espada",                                     // sprite (textures/item/espada.png)
//!     )
//!     .animations("mymod:animations/item/espada.animation.json")
//!     .controller(AnimationController::new("brilho", 0, |s| s.loop_anim("animation.espada.idle"))));
//! }
//! ```
//!
//! E em `assets/mymod/items/espada.json` (o `base` é um modelo de item comum, que dá as
//! posições na mão, no chão e no inventário):
//!
//! ```json
//! { "model": { "type": "minecraft:special", "base": "mymod:item/espada",
//!              "model": { "type": "mymod:espada" } } }
//! ```

use super::animator::{Animator, FrameInput, Pose};
use super::cache;
use super::controller::AnimationController;
use super::geo::{self, GeoModel};
use mod_api::HostTransaction;
use mod_api::{
    ClientHost, Compound, Component, Identifier, ItemPlace, ServerHost, Tag, RegisterSpecialModelRendererEvent, SpecialModelBakeContext, SpecialModelCollector, SpecialModelContext,
    SpecialModelFactory, SpecialModelGeometry, SpecialModelQuad, SpecialModelRenderer, SpecialModelStack, SpecialModelSubmitOptions,
    SpecialModelTints,
};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

/// Matriz 3×4 por linhas (o formato do `with_pose`).
type Mat = [f32; 12];

const IDENTITY: Mat = [1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0];

fn mul(a: &Mat, b: &Mat) -> Mat {
    let mut o = [0.0; 12];
    for r in 0..3 {
        for c in 0..4 {
            let mut v = a[r * 4] * b[c] + a[r * 4 + 1] * b[4 + c] + a[r * 4 + 2] * b[8 + c];
            if c == 3 {
                v += a[r * 4 + 3];
            }
            o[r * 4 + c] = v;
        }
    }
    o
}

fn translate(t: [f32; 3]) -> Mat {
    [1.0, 0.0, 0.0, t[0], 0.0, 1.0, 0.0, t[1], 0.0, 0.0, 1.0, t[2]]
}

fn scale(s: [f32; 3]) -> Mat {
    [s[0], 0.0, 0.0, 0.0, 0.0, s[1], 0.0, 0.0, 0.0, 0.0, s[2], 0.0]
}

/// Giro anti-horário visto da ponta positiva do eixo, em graus.
fn rotate(axis: usize, deg: f32) -> Mat {
    let (s, c) = deg.to_radians().sin_cos();
    match axis {
        0 => [1.0, 0.0, 0.0, 0.0, 0.0, c, -s, 0.0, 0.0, s, c, 0.0],
        1 => [c, 0.0, s, 0.0, 0.0, 1.0, 0.0, 0.0, -s, 0.0, c, 0.0],
        _ => [c, -s, 0.0, 0.0, s, c, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0],
    }
}

/// Z, Y e X em volta de `pivot` (a ordem do `rotate_zyx` do desenho).
fn rotate_zyx_about(rot: [f32; 3], pivot: [f32; 3]) -> Mat {
    let mut m = translate(pivot);
    for (axis, deg) in [(2, rot[2]), (1, rot[1]), (0, rot[0])] {
        if deg != 0.0 {
            m = mul(&m, &rotate(axis, deg));
        }
    }
    mul(&m, &translate(pivot.map(|v| -v)))
}

fn apply(m: &Mat, p: [f32; 3]) -> [f32; 3] {
    [0, 1, 2].map(|r| m[r * 4] * p[0] + m[r * 4 + 1] * p[1] + m[r * 4 + 2] * p[2] + m[r * 4 + 3])
}

/// Chave do id de cópia dentro do `minecraft:custom_data` do item.
const STACK_KEY: &str = "rustgeckolib_id";

/// O componente `minecraft:custom_data`, inteiro.
struct CustomData;

impl Component for CustomData {
    type Value = Compound;
    fn id(&self) -> &str {
        "minecraft:custom_data"
    }
    fn decode(&self, value: &Tag) -> Option<Compound> {
        match value {
            Tag::Compound(c) => Some(c.clone()),
            _ => None,
        }
    }
    fn encode(&self, value: Compound) -> Tag {
        Tag::Compound(value)
    }
}

fn stack_id(data: &Compound) -> Option<i64> {
    match data.get(&STACK_KEY.into()) {
        Some(Tag::Long(v)) => Some(*v),
        Some(Tag::Int(v)) => Some(i64::from(*v)),
        _ => None,
    }
}

/// Servidor: dá à pilha em `place` um id próprio (o `GeoItem.getOrAssignId` do GeckoLib), para
/// cada cópia do item animar sozinha num renderizador com [`GeoItemRenderer::per_stack`].
/// Chame no `inventory_tick` dos seus itens: `assign_stack_id(host, &event.place)`. Não faz
/// nada se a pilha já tem id. Devolve o id novo.
pub fn assign_stack_id(host: &mut dyn ServerHost, place: &ItemPlace) -> Option<i64> {
    let has = place.with_stack(host, |s| s.get(&CustomData).as_ref().and_then(stack_id).is_some())?;
    if has {
        return None;
    }
    static NEXT: std::sync::atomic::AtomicI64 = std::sync::atomic::AtomicI64::new(0);
    let seed = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).map_or(0, |d| d.as_nanos() as i64);
    let id = (seed ^ NEXT.fetch_add(0x9E37_79B9_7F4A_7C15_u64 as i64, std::sync::atomic::Ordering::Relaxed)).wrapping_abs().max(1);
    let done = host.transaction(|host, tx| {
        place
            .edit(host, tx, |editor| {
                let mut data = editor.get(&CustomData).unwrap_or_default();
                data.insert(STACK_KEY.into(), Tag::Long(id));
                let _ = editor.set(&CustomData, data);
            })
            .map_err(|_| ())
    });
    done.is_ok().then_some(id)
}

struct ItemInstance {
    animator: Animator,
    last: f64,
    seen: Instant,
}

/// Renderizador de item com modelo e animações GeckoLib. Por padrão todas as cópias do item na
/// tela compartilham a mesma animação (o `SingletonGeoAnimatable` do GeckoLib); com
/// [`Self::per_stack`], cada cópia com id ([`assign_stack_id`]) tem a sua.
pub struct GeoItemRenderer {
    kind: String,
    geo: &'static str,
    texture: String,
    animations: Option<String>,
    controllers: Vec<AnimationController>,
    per_stack: bool,
    animators: Mutex<HashMap<Option<i64>, ItemInstance>>,
}

impl GeoItemRenderer {
    /// `kind`: o `type` do JSON do item (`mymod:espada`); `geo`: o texto do `.geo.json`;
    /// `texture`: o sprite, no atlas de itens ou de blocos (`mymod:item/espada`).
    pub fn new(kind: &str, geo: &'static str, texture: &str) -> Self {
        Self {
            kind: kind.into(),
            geo,
            texture: texture.into(),
            animations: None,
            controllers: Vec::new(),
            per_stack: false,
            animators: Mutex::new(HashMap::new()),
        }
    }

    pub fn animations(mut self, id: &str) -> Self {
        self.animations = Some(id.into());
        self
    }

    pub fn controller(mut self, c: AnimationController) -> Self {
        self.controllers.push(c);
        self
    }

    /// Cada cópia do item com id ([`assign_stack_id`]) anima sozinha.
    pub fn per_stack(mut self) -> Self {
        self.per_stack = true;
        self
    }

    /// Tipo de render da textura (veja `GeoEntityRenderer::render_type`).
    pub fn render_type(self, kind: super::texture::RenderType) -> Self {
        super::texture::set_render_type(&self.texture, kind);
        self
    }

    /// Dispara uma animação `triggerable` em todas as cópias do item já desenhadas.
    pub fn trigger(&self, controller: Option<&str>, animation: &str) -> bool {
        let mut g = self.animators.lock().unwrap_or_else(|p| p.into_inner());
        if g.is_empty() {
            g.insert(None, self.instance());
        }
        let mut any = false;
        for i in g.values_mut() {
            any |= i.animator.trigger(controller, animation);
        }
        any
    }

    /// Dispara uma animação só na cópia `stack_id` (o id de [`assign_stack_id`]).
    pub fn trigger_stack(&self, stack_id: i64, controller: Option<&str>, animation: &str) -> bool {
        let mut g = self.animators.lock().unwrap_or_else(|p| p.into_inner());
        g.entry(Some(stack_id)).or_insert_with(|| self.instance()).animator.trigger(controller, animation)
    }

    /// Mexe no animador compartilhado (`None`) ou no de uma cópia.
    pub fn with_animator<R>(&self, stack_id: Option<i64>, f: impl FnOnce(&mut Animator) -> R) -> R {
        let mut g = self.animators.lock().unwrap_or_else(|p| p.into_inner());
        f(&mut g.entry(stack_id).or_insert_with(|| self.instance()).animator)
    }

    fn instance(&self) -> ItemInstance {
        ItemInstance { animator: Animator::new(&self.controllers), last: f64::NAN, seen: Instant::now() }
    }

    fn pose(&self, model: &Arc<GeoModel>, stack: Option<i64>, tick: f64) -> Pose {
        let file = self.animations.as_deref().and_then(cache::animations);
        let mut g = self.animators.lock().unwrap_or_else(|p| p.into_inner());
        if g.len() > 64 {
            let now = Instant::now();
            g.retain(|k, i| k.is_none() || now.duration_since(i.seen) < Duration::from_secs(30));
        }
        let inst = g.entry(stack).or_insert_with(|| self.instance());
        inst.seen = Instant::now();
        let (a, last) = (&mut inst.animator, &mut inst.last);
        if *last != tick {
            *last = tick;
            a.vars.set("query.life_time", tick / 20.0);
            a.update(model, file.as_deref(), FrameInput { tick, ..Default::default() });
            for e in a.take_events() {
                if let super::animation::EventData::Sound { effect } = &e.data {
                    let ns = self.kind.split(':').next().unwrap_or("minecraft");
                    let id = if effect.contains(':') { effect.clone() } else { format!("{ns}:{effect}") };
                    super::render::queue_sound(id, e.position);
                }
            }
        }
        a.pose().clone()
    }
}

/// O que é assado para cada carga de recursos.
struct Baked {
    renderer: Arc<GeoItemRenderer>,
    model: Arc<GeoModel>,
    /// Geometria dos cubos de cada osso (no espaço do modelo), `None` sem cubos.
    bones: Vec<Option<SpecialModelGeometry>>,
}

fn bake(renderer: &Arc<GeoItemRenderer>, texture: &str, bake: &dyn SpecialModelBakeContext) -> Result<Baked, String> {
    let model = Arc::new(geo::parse(renderer.geo).map_err(|e| format!("[geckolib] {}: {e}", renderer.kind))?);
    let mut bones = Vec::with_capacity(model.bones.len());
    for bone in &model.bones {
        let mut quads = Vec::new();
        for cube in &bone.cubes {
            // 0.3.5: o .geo já entrega os cantos girados (`prerotated`); não girar de novo
            let rotation = if cube.prerotated { [0.0; 3] } else { cube.rotation };
            let m = rotate_zyx_about(rotation, cube.pivot.map(|v| v / 16.0));
            for q in &cube.quads {
                let [u0, v0, u1, v1] = q.uv.map(|v| v / 16.0);
                quads.push(SpecialModelQuad::new(
                    q.corners.map(|c| apply(&m, c)),
                    [[u0, v0], [u0, v1], [u1, v1], [u1, v0]],
                    texture,
                ));
            }
        }
        bones.push(if quads.is_empty() { None } else { Some(bake.bake_geometry(&quads)?) });
    }
    Ok(Baked { renderer: renderer.clone(), model, bones })
}

impl SpecialModelRenderer for Baked {
    /// O id da cópia, num renderizador `per_stack`.
    type Argument = Option<i64>;

    fn extract_argument(&self, _: &dyn ClientHost, stack: &SpecialModelStack<'_>, _: &SpecialModelContext) -> Option<i64> {
        if !self.renderer.per_stack {
            return None;
        }
        stack.get(&CustomData).as_ref().and_then(stack_id)
    }

    fn submit(&self, stack: &Option<i64>, context: &SpecialModelContext, collector: &mut SpecialModelCollector<'_>) -> Result<(), String> {
        let tick = super::client_ticks() as f64 + f64::from(context.partial_tick);
        let pose = self.renderer.pose(&self.model, *stack, tick);
        // O GeckoLib põe o modelo do item no centro do bloco, um fio acima.
        let root = translate([0.5, 0.51, 0.5]);
        let mut abs: Vec<Mat> = vec![IDENTITY; self.model.bones.len()];
        for (i, bone) in self.model.bones.iter().enumerate() {
            let p = pose.bones.get(i).copied().unwrap_or_else(|| super::animator::BonePose::rest(bone.rotation));
            let pivot = bone.pivot.map(|v| v / 16.0);
            let mut local = translate([-p.pos[0] / 16.0, p.pos[1] / 16.0, p.pos[2] / 16.0]);
            local = mul(&local, &translate(pivot));
            for (axis, deg) in [(2, p.rot[2]), (1, p.rot[1]), (0, p.rot[0])] {
                if deg != 0.0 {
                    local = mul(&local, &rotate(axis, deg));
                }
            }
            if p.scale != [1.0; 3] {
                local = mul(&local, &scale(p.scale));
            }
            local = mul(&local, &translate(pivot.map(|v| -v)));
            // os pais vêm antes dos filhos em `bones`
            let parent = bone.parent.map_or(root, |pi| abs[pi]);
            abs[i] = mul(&parent, &local);
        }
        for (i, bone) in self.model.bones.iter().enumerate() {
            let hidden = |j: usize| pose.bones.get(j).is_some_and(|p| p.hidden);
            let mut up = bone.parent;
            let mut cut = false;
            while let Some(pi) = up {
                cut |= pose.bones.get(pi).is_some_and(|p| p.hide_children);
                up = self.model.bones[pi].parent;
            }
            if cut || hidden(i) || bone.never_render {
                continue;
            }
            if let Some(g) = &self.bones[i] {
                collector.with_pose(abs[i], |c| c.submit_model(g, SpecialModelTints::Untinted, SpecialModelSubmitOptions::default()))?;
            }
        }
        Ok(())
    }
}

/// Registra o item animado (chame no `register_special_model_renderer`). O JSON do item pode
/// trocar a textura com `"texture": "mymod:item/outra"`.
pub fn register_item(event: &mut RegisterSpecialModelRendererEvent<'_>, renderer: GeoItemRenderer) -> Arc<GeoItemRenderer> {
    let r = Arc::new(renderer);
    let Ok(kind) = Identifier::parse(&r.kind) else {
        eprintln!("[geckolib] tipo de item inválido: {}", r.kind);
        return r;
    };
    let shared = r.clone();
    event.renderers.register(
        kind,
        SpecialModelFactory::new(
            |fields| {
                let v = fields.decode::<mod_api::serde_json::Value>()?;
                Ok(v.get("texture").and_then(|t| t.as_str()).map(str::to_string))
            },
            move |texture: Option<String>, ctx| {
                let tex = texture.unwrap_or_else(|| shared.texture.clone());
                bake(&shared, &tex, ctx)
            },
        ),
    );
    r
}
