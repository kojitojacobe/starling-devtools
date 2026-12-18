//! Armadura animada: o `GeoArmorRenderer` do GeckoLib, como uma camada (`EntityRenderLayer`) do
//! Starling sobre jogadores e mobs humanoides.
//!
//! O modelo é o modelo de armadura do Blockbench (*GeckoLib armor*): os ossos `armorHead`,
//! `armorBody`, `armorRightArm`, `armorLeftArm`, `armorRightLeg`, `armorLeftLeg`,
//! `armorRightBoot` e `armorLeftBoot` seguem as partes do corpo do vanilla (rotação, posição e
//! escala, como o `applyBaseTransformations`); cada peça mostra só os ossos do seu espaço
//! (capacete: cabeça; peitoral: corpo e braços; calça: pernas; botas: botas).
//!
//! Um cliente do Starling só lê o equipamento do próprio jogador, então o servidor anota o que
//! cada jogador veste num attachment sincronizado (`<mod>:armor`) e os clientes desenham a
//! partir dele. Ligação (o mod-biblioteca já faz os itens 1, 2 e 3):
//! 1. `register`: `geckolib::armor::register(registrar, "mymod")`;
//! 2. `server_tick`: `geckolib::armor::server_tick(host)` (jogadores; para mobs, chame
//!    [`sync_entity`] quando o equipamento mudar);
//! 3. `register_entity_layers`: `geckolib::armor::register_layers(event)`;
//! 4. no cliente, no `register_entity_renderers` (roda antes das camadas, então os mobs de
//!    `on_entity` já entram na primeira carga):
//!
//! ```ignore
//! register_armor(GeoArmorRenderer::defaulted("mymod", "armadura_dragao")
//!     .items(&["mymod:elmo_dragao", "mymod:peitoral_dragao", "mymod:calca_dragao", "mymod:botas_dragao"])
//!     .controller(AnimationController::new("brilho", 0, |s| s.loop_anim("animation.armadura.idle"))));
//! ```

use super::animator::{Animator, FrameInput};
use super::cache;
use super::controller::AnimationController;
use super::render::draw_model;
use mod_api::{
    AttachmentDescriptor, AttachmentSyncCodec, CodecContext, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries, BlockEntityDrawContext,
    ClientHost, Compound, EntityRef, EntityRenderLayer, EntityRenderState, EquipmentSlot, FrameModel, Holder, LayerTarget, PlayerModel,
    RegisterEntityLayersEvent, Registrar, ServerHost, StockLayerDraw, Tag,
};
use std::collections::HashMap;
use std::sync::atomic::{AtomicU32, Ordering};
use std::sync::{Arc, Mutex, RwLock};
use std::time::{Duration, Instant};

/// Os espaços de armadura, na ordem do attachment.
const SLOTS: [EquipmentSlot; 4] = [EquipmentSlot::Head, EquipmentSlot::Chest, EquipmentSlot::Legs, EquipmentSlot::Feet];

/// Ossos de cada espaço.
const SLOT_BONES: [&[&str]; 4] = [
    &["armorHead"],
    &["armorBody", "armorRightArm", "armorLeftArm"],
    &["armorRightLeg", "armorLeftLeg"],
    &["armorRightBoot", "armorLeftBoot"],
];

/// Osso da armadura, parte do vanilla que ele segue e o deslocamento do `updatePosition`.
const FOLLOW: [(&str, &str, f32, f32); 8] = [
    ("armorHead", "head", 0.0, 0.0),
    ("armorBody", "body", 0.0, 0.0),
    ("armorRightArm", "right_arm", 5.0, 2.0),
    ("armorLeftArm", "left_arm", -5.0, 2.0),
    ("armorRightLeg", "right_leg", 2.0, 12.0),
    ("armorLeftLeg", "left_leg", -2.0, 12.0),
    ("armorRightBoot", "right_leg", 2.0, 12.0),
    ("armorLeftBoot", "left_leg", -2.0, 12.0),
];

/// Ids dos itens vestidos (cabeça, peito, pernas, pés); vazio sem item.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Worn(pub [String; 4]);

fn encode(w: &Worn) -> Result<Compound, AttachmentError> {
    Ok([("w".into(), Tag::List(w.0.iter().map(|s| Tag::String(s.as_str().into())).collect()))].into())
}

fn decode(c: &Compound) -> Result<Worn, AttachmentError> {
    let mut w = Worn::default();
    if let Some(Tag::List(list)) = c.get(&"w".into()) {
        for (slot, t) in w.0.iter_mut().zip(list) {
            if let Tag::String(s) = t {
                *slot = s.to_string_lossy();
            }
        }
    }
    Ok(w)
}

// Base 12.05: os codecs recebem um `CodecContext`, o de sincronização é um tipo à parte
// (`AttachmentSyncCodec`), que sabe se é o primeiro envio (`initial`).
fn sync_encode(v: &Worn, _: &CodecContext, _initial: bool) -> Result<Option<Compound>, AttachmentError> {
    encode(v).map(Some)
}

fn ctx_decode(c: &Compound, _: &CodecContext) -> Result<Worn, AttachmentError> {
    decode(c)
}


const SYNC: AttachmentSyncCodec<Worn> = AttachmentSyncCodec { encode: sync_encode, decode: ctx_decode };

static KEY: RwLock<Option<AttachmentKey<Worn>>> = RwLock::new(None);

/// Registra o attachment `<mod_id>:armor` (no hook `register`, nos dois lados).
pub fn register(registrar: &mut dyn Registrar, mod_id: &str) {
    let id: &'static str = Box::leak(format!("{mod_id}:armor").into_boxed_str());
    match registrar.register_attachment_type(AttachmentDescriptor::new(id, Worn::default).sync(SYNC)) {
        Ok(key) => *KEY.write().unwrap_or_else(|p| p.into_inner()) = Some(key),
        Err(e) => eprintln!("[geckolib] attachment {id} recusado: {e:?}"),
    }
}

fn key() -> Option<AttachmentKey<Worn>> {
    KEY.read().unwrap_or_else(|p| p.into_inner()).clone()
}

fn write(host: &mut dyn ServerHost, holder: Holder, entity: EntityRef) -> Result<(), AttachmentError> {
    let Some(key) = key() else { return Ok(()) };
    let Some(living) = host.living(entity) else { return Ok(()) };
    let worn = Worn(SLOTS.map(|slot| {
        living
            .with_equipment(&*host, slot, |stack| stack.item())
            .and_then(|item| item.id(&*host).map(str::to_string))
            .unwrap_or_default()
    }));
    if key.get(host, holder, Worn::clone)? != worn {
        key.set(host, holder, worn)?;
    }
    Ok(())
}

static SERVER_TICKS: AtomicU32 = AtomicU32::new(0);

/// Servidor, a cada tick (`server_tick`): a cada 10 ticks anota a armadura dos jogadores.
pub fn server_tick(host: &mut dyn ServerHost) {
    if SERVER_TICKS.fetch_add(1, Ordering::Relaxed) % 10 != 0 || key().is_none() {
        return;
    }
    for player in host.players().server_players() {
        let _ = write(host, Holder::Player(player.uuid()), player.entity());
    }
}

/// Servidor: anota a armadura de um mob (chame quando ela mudar, por exemplo ao equipá-lo).
pub fn sync_entity(host: &mut dyn ServerHost, entity: u32) -> Result<(), AttachmentError> {
    let Some(e) = host.entity(entity) else { return Ok(()) };
    write(host, Holder::Entity(entity), e)
}

/// O que cada entidade veste, como este cliente viu no último tick.
static WORN: RwLock<Option<HashMap<u32, Worn>>> = RwLock::new(None);

/// Cliente: lê o attachment (chamado por [`super::client_tick`]).
pub(crate) fn poll(host: &dyn ClientHost) {
    let Some(key) = key() else { return };
    if ARMORS.read().unwrap_or_else(|p| p.into_inner()).is_empty() {
        return;
    }
    let Ok(q) = host.query(&key) else { return };
    let mut map = HashMap::new();
    let mut rows = q.iter();
    while let Ok(Some(row)) = rows.try_next() {
        let Ok(worn) = host.attachment_read_scope().and_then(|sc| row.with_value(sc, Worn::clone)) else { continue };
        let id = match row.holder {
            AttachmentHolder::Entity(e) => e.id(),
            AttachmentHolder::Player(p) => p.entity().id(),
            _ => continue,
        };
        map.insert(id, worn);
    }
    *WORN.write().unwrap_or_else(|p| p.into_inner()) = Some(map);
}

struct Instance {
    animator: Animator,
    seen: Instant,
}

/// Armadura com modelo e animações GeckoLib. Registre com [`register_armor`].
pub struct GeoArmorRenderer {
    model: String,
    animations: Option<String>,
    texture: String,
    controllers: Vec<AnimationController>,
    items: Vec<String>,
    entities: Vec<String>,
    glow: Vec<String>,
    tint: u32,
    bone_reset_time: f64,
    instances: Mutex<(HashMap<(u32, u8), Instance>, u32)>,
}

impl GeoArmorRenderer {
    /// `model`: `mymod:geo/armor/dragao.geo.json`; `texture`: o sprite, `mymod:entity/armor/dragao`.
    pub fn new(model: &str, texture: &str) -> Self {
        Self {
            model: model.into(),
            animations: None,
            texture: texture.into(),
            controllers: Vec::new(),
            items: Vec::new(),
            entities: Vec::new(),
            glow: Vec::new(),
            tint: 0xFFFFFF,
            bone_reset_time: 5.0,
            instances: Mutex::new((HashMap::new(), 0)),
        }
    }

    /// `<mod>:geo/armor/<nome>.geo.json`, `<mod>:animations/armor/<nome>.animation.json` e o
    /// sprite `<mod>:entity/armor/<nome>` (`textures/entity/armor/<nome>.png`).
    pub fn defaulted(mod_id: &str, name: &str) -> Self {
        Self::new(&format!("{mod_id}:geo/armor/{name}.geo.json"), &format!("{mod_id}:entity/armor/{name}"))
            .animations(&format!("{mod_id}:animations/armor/{name}.animation.json"))
    }

    pub fn animations(mut self, id: &str) -> Self {
        self.animations = Some(id.into());
        self
    }

    pub fn controller(mut self, c: AnimationController) -> Self {
        self.controllers.push(c);
        self
    }

    /// Os itens (`mymod:elmo`) desenhados com esta armadura, em qualquer espaço.
    pub fn items(mut self, ids: &[&str]) -> Self {
        self.items.extend(ids.iter().map(|s| s.to_string()));
        self
    }

    /// Também desenha em mobs deste tipo (`minecraft:zombie`), além dos jogadores. O mob precisa
    /// ter as partes `head`, `body`, `right_arm`... (os humanoides do vanilla têm).
    pub fn on_entity(mut self, entity_type: &str) -> Self {
        self.entities.push(entity_type.into());
        self
    }

    /// Cor 0xRRGGBB (o `getRenderColor`; armaduras tingíveis).
    pub fn tint(mut self, rgb: u32) -> Self {
        self.tint = rgb;
        self
    }

    pub fn glow_layer(mut self, sprite: &str) -> Self {
        self.glow.push(sprite.into());
        self
    }

    pub fn render_type(self, kind: super::texture::RenderType) -> Self {
        super::texture::set_render_type(&self.texture, kind);
        self
    }

    pub fn bone_reset_time(mut self, ticks: f64) -> Self {
        self.bone_reset_time = ticks;
        self
    }

    /// Dispara uma animação `triggerable` na peça que `entity` veste no espaço `slot`
    /// (0 cabeça, 1 peito, 2 pernas, 3 pés), se ela já foi desenhada.
    pub fn trigger(&self, entity: u32, slot: u8, controller: Option<&str>, animation: &str) -> bool {
        self.with_animator(entity, slot, |a| a.trigger(controller, animation)).unwrap_or(false)
    }

    pub fn with_animator<R>(&self, entity: u32, slot: u8, f: impl FnOnce(&mut Animator) -> R) -> Option<R> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.0.get_mut(&(entity, slot)).map(|i| f(&mut i.animator))
    }

    fn draw(&self, slot: usize, entity: &EntityRenderState, body: Option<&dyn FrameModel>, draw: &mut dyn BlockEntityDrawContext) {
        let Some(model) = cache::model(&self.model) else { return };
        let file = self.animations.as_deref().and_then(cache::animations);
        let mut pose = {
            let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
            let (map, count) = &mut *g;
            *count = count.wrapping_add(1);
            if *count % 512 == 0 {
                let now = Instant::now();
                map.retain(|_, i| now.duration_since(i.seen) < Duration::from_secs(30));
            }
            let inst = map.entry((entity.id, slot as u8)).or_insert_with(|| {
                let mut animator = Animator::new(&self.controllers);
                animator.bone_reset_time = self.bone_reset_time;
                Instance { animator, seen: Instant::now() }
            });
            inst.seen = Instant::now();
            let tick = f64::from(entity.age);
            inst.animator.vars.set("query.life_time", tick / 20.0);
            let living = entity.living.as_ref();
            let input = FrameInput {
                tick,
                partial_tick: entity.partial,
                limb_swing: living.map_or(0.0, |l| l.walk_animation_pos),
                limb_swing_amount: living.map_or(0.0, |l| l.walk_animation_speed.min(1.0)),
                entity: Some(entity),
                entity_id: entity.id,
                position: entity.position,
                ..Default::default()
            };
            inst.animator.update(&model, file.as_deref(), input);
            inst.animator.pose().clone()
        };
        // Só os ossos do espaço; os outros (e os filhos deles) somem.
        for (s, bones) in SLOT_BONES.iter().enumerate() {
            for name in *bones {
                if let Some(b) = model.bone(name).and_then(|i| pose.bones.get_mut(i)) {
                    let hide = s != slot;
                    b.hidden |= hide;
                    b.hide_children |= hide;
                }
            }
        }
        // Segue o corpo do vanilla (`applyBaseTransformations`).
        if let Some(body) = body {
            for (bone, part, ox, oy) in FOLLOW {
                let (Some(i), Some(p)) = (model.bone(bone), body.part(part)) else { continue };
                let Some(b) = pose.bones.get_mut(i) else { continue };
                let v = p.pose();
                b.rot[0] -= v.x_rot.to_degrees();
                b.rot[1] -= v.y_rot.to_degrees();
                b.rot[2] += v.z_rot.to_degrees();
                b.pos[0] += v.x + ox;
                b.pos[1] += oy - v.y;
                b.pos[2] += v.z;
                b.scale = [b.scale[0] * v.x_scale, b.scale[1] * v.y_scale, b.scale[2] * v.z_scale];
                if !p.visible {
                    b.hidden = true;
                    b.hide_children = true;
                }
            }
        }
        draw.push();
        // A camada começa virada para onde o corpo olha (+z à frente); o GeckoLib desenha com
        // a frente em -z.
        draw.rotate_about([0.0, 1.0, 0.0], 180.0, [0.0; 3]);
        let scale = entity.living.as_ref().map_or(1.0, |l| l.scale);
        if scale != 1.0 {
            draw.scale([scale; 3]);
        }
        draw_model(draw, &model, &pose, &self.texture, self.tint);
        for sprite in &self.glow {
            draw.unlit(true);
            draw_model(draw, &model, &pose, sprite, 0xFFFFFF);
            draw.unlit(false);
        }
        draw.pop();
    }
}

static ARMORS: RwLock<Vec<Arc<GeoArmorRenderer>>> = RwLock::new(Vec::new());

/// Registra uma armadura (no cliente, uma vez) e devolve uma cópia dela, para disparar
/// animações depois.
pub fn register_armor(renderer: GeoArmorRenderer) -> Arc<GeoArmorRenderer> {
    let r = Arc::new(renderer);
    let mut list = ARMORS.write().unwrap_or_else(|p| p.into_inner());
    list.retain(|old| old.model != r.model || old.items != r.items);
    list.push(r.clone());
    r
}

/// A camada que desenha todas as armaduras registradas.
struct ArmorLayer;

impl EntityRenderLayer for ArmorLayer {
    fn submit(
        &self,
        entity: &EntityRenderState,
        model: Option<&dyn FrameModel>,
        draw: &mut dyn BlockEntityDrawContext,
        _: &mut dyn StockLayerDraw,
    ) -> Result<(), String> {
        let worn = {
            let g = WORN.read().unwrap_or_else(|p| p.into_inner());
            match g.as_ref().and_then(|m| m.get(&entity.id)) {
                Some(w) => w.clone(),
                None => return Ok(()),
            }
        };
        let armors = ARMORS.read().unwrap_or_else(|p| p.into_inner()).clone();
        for (slot, item) in worn.0.iter().enumerate() {
            if item.is_empty() {
                continue;
            }
            for a in armors.iter().filter(|a| a.items.iter().any(|i| i == item)) {
                a.draw(slot, entity, model, draw);
            }
        }
        Ok(())
    }
}

/// Adiciona a camada de armadura aos jogadores e aos mobs pedidos com `on_entity` (no hook
/// `register_entity_layers`, a cada carga de recursos).
pub fn register_layers(event: &mut RegisterEntityLayersEvent<'_>) {
    let layer = Arc::new(ArmorLayer);
    let mut targets = vec![LayerTarget::Player(PlayerModel::Wide), LayerTarget::Player(PlayerModel::Slim)];
    let mut types: Vec<String> = ARMORS.read().unwrap_or_else(|p| p.into_inner()).iter().flat_map(|a| a.entities.clone()).collect();
    types.sort();
    types.dedup();
    targets.extend(types.into_iter().map(LayerTarget::Entity));
    for t in targets {
        if let Err(e) = event.layers.add(t, layer.clone()) {
            eprintln!("[geckolib] camada de armadura recusada: {e:?}");
        }
    }
}
