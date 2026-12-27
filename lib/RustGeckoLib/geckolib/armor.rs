//! Armadura animada: o `GeoArmorRenderer` do GeckoLib, como uma camada (`EntityRenderLayer`) do
//! Starling sobre jogadores e mobs humanoides.
//!
//! O modelo é o modelo de armadura do Blockbench (*GeckoLib armor*): os ossos `armorHead`,
//! `armorBody`, `armorRightArm`, `armorLeftArm`, `armorRightLeg`, `armorLeftLeg`,
//! `armorRightBoot` e `armorLeftBoot` seguem as partes do corpo do vanilla (rotação, posição e
//! escala, como o `applyBaseTransformations`); cada peça mostra só os ossos do seu espaço
//! (capacete: cabeça; peitoral: corpo e braços; calça: pernas e `armorLeggingTorso`, a cintura; botas: botas).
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

use super::animator::{Animator, FrameInput, Pose};
use super::cache;
use super::controller::AnimationController;
use super::geo::GeoModel;
use super::render::draw_model;
use mod_api::{
    AttachmentDescriptor, AttachmentSyncCodec, CodecContext, AttachmentError, AttachmentHolder, AttachmentKey, AttachmentQueries, BlockEntityDrawContext,
    ClientHost, Compound, Direction, EntityRef, EntityRenderLayer, EntityRenderState, EquipmentSlot, FrameModel, Holder, Identifier, ItemKey, LayerTarget, PartPose, PlayerModel,
    Pose as Stance, RegisterEntityLayersEvent, Registrar, ServerHost, StockLayerDraw, Tag,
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
    &["armorRightLeg", "armorLeftLeg", "armorLeggingTorso"],
    &["armorRightBoot", "armorLeftBoot"],
];

/// Osso da armadura, parte do vanilla que ele segue e o deslocamento do `updatePosition`.
const FOLLOW: [(&str, &str, f32, f32); 9] = [
    ("armorHead", "head", 0.0, 0.0),
    ("armorBody", "body", 0.0, 0.0),
    ("armorLeggingTorso", "body", 0.0, 0.0),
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

/// O suporte de armadura do jogo. Ele entrega à camada o que veste, então não usa o attachment.
const STAND: &str = "minecraft:armor_stand";

/// O item registrado de cada id usado por uma armadura (a camada não tem `host` para perguntar).
static ITEMS: RwLock<Option<HashMap<String, ItemKey>>> = RwLock::new(None);

/// O que o suporte veste, com os ids das armaduras registradas.
fn worn_by_stand(entity: &EntityRenderState) -> Worn {
    let g = ITEMS.read().unwrap_or_else(|p| p.into_inner());
    let Some(items) = g.as_ref() else { return Worn::default() };
    let worn = [entity.head_equipment(), entity.chest_equipment(), entity.legs_equipment(), entity.feet_equipment()];
    Worn(worn.map(|stack| {
        stack
            .and_then(|s| items.iter().find(|(_, key)| **key == s.item()))
            .map(|(id, _)| id.clone())
            .unwrap_or_default()
    }))
}

/// O que cada entidade veste, como este cliente viu no último tick.
static WORN: RwLock<Option<HashMap<u32, Worn>>> = RwLock::new(None);

/// Cliente: lê o attachment (chamado por [`super::client_tick`]).
pub(crate) fn poll(host: &dyn ClientHost) {
    let Some(key) = key() else { return };
    {
        let armors = ARMORS.read().unwrap_or_else(|p| p.into_inner());
        if armors.is_empty() {
            return;
        }
        let mut g = ITEMS.write().unwrap_or_else(|p| p.into_inner());
        let items = g.get_or_insert_with(HashMap::new);
        for id in armors.iter().flat_map(|a| &a.items) {
            if !items.contains_key(id) {
                if let Some(key) = Identifier::parse(id).ok().and_then(|i| host.item_key(&i)) {
                    items.insert(id.clone(), key);
                }
            }
        }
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

/// O tamanho do corpo do jogador (`AvatarRenderer.scale`). O jogo encolhe o corpo, mas entrega a
/// camada sem isso: sem aplicar aqui, a armadura sai maior que o jogador e fora do lugar.
const AVATAR_SCALE: f32 = 0.9375;

/// Quanto o jogador já deitou para nadar e há quantos ticks plana, contados como o vanilla
/// (`updateSwimAmount`, `getFallFlyingTicks`): a camada só recebe a postura.
#[derive(Clone, Copy, Debug, Default, PartialEq)]
struct Tilt {
    age: f32,
    swim: f32,
    glide: f32,
}

impl Tilt {
    fn advance(&mut self, age: f32, stance: Stance) {
        let ticks = (age - self.age).clamp(0.0, 20.0);
        let step = if matches!(stance, Stance::Swimming) { 0.09 } else { -0.09 };
        self.swim = (self.swim + step * ticks).clamp(0.0, 1.0);
        self.glide = if matches!(stance, Stance::FallFlying) { self.glide + ticks } else { 0.0 };
        self.age = age;
    }
}

/// O que [`body_frame`] usa da entidade.
#[derive(Clone, Copy, Debug)]
struct Stand {
    scale: f32,
    stance: Stance,
    body_rot: f32,
    x_rot: f32,
    death_time: f32,
    in_water: bool,
    bed: Option<Direction>,
    age: f32,
}

impl Stand {
    fn of(entity: &EntityRenderState) -> Self {
        let l = entity.living.as_ref();
        Self {
            scale: l.map_or(1.0, |l| l.scale),
            stance: l.map_or(Stance::Standing, |l| l.pose),
            body_rot: l.map_or(0.0, |l| l.body_rot),
            x_rot: l.map_or(0.0, |l| l.x_rot),
            death_time: l.map_or(0.0, |l| l.death_time),
            in_water: l.is_some_and(|l| l.is_in_water),
            bed: l.and_then(|l| l.bed_orientation),
            age: entity.age,
        }
    }
}

static TILTS: Mutex<Option<HashMap<u32, Tilt>>> = Mutex::new(None);

/// Da origem da camada (nos pés, virada com o corpo, +z à frente) para a do corpo desenhado, com
/// a frente em -z como no GeckoLib. Repete o `setupRotations` do jogador: cama, morte, tridente,
/// planar e nadar. Num mob, só vira e aplica a escala dele.
fn body_frame(draw: &mut dyn BlockEntityDrawContext, l: Stand, player: bool, tilt: Tilt) {
    const X: [f32; 3] = [1.0, 0.0, 0.0];
    const Y: [f32; 3] = [0.0, 1.0, 0.0];
    const Z: [f32; 3] = [0.0, 0.0, 1.0];
    let bed = l.bed.filter(|_| player && matches!(l.stance, Stance::Sleeping));
    if let Some(way) = bed {
        let (angle, step) = match way {
            Direction::South => (90.0, [0.0, 1.0]),
            Direction::West => (0.0, [-1.0, 0.0]),
            Direction::North => (270.0, [0.0, -1.0]),
            _ => (180.0, [1.0, 0.0]),
        };
        let head = 1.62 * l.scale - 0.1;
        draw.rotate_about(Y, l.body_rot, [0.0; 3]); // deitado, o corpo segue a cama
        draw.translate([-step[0] * head, 0.0, -step[1] * head]);
        draw.scale([l.scale; 3]);
        draw.rotate_about(Y, angle, [0.0; 3]);
        draw.rotate_about(Z, 90.0, [0.0; 3]);
        draw.rotate_about(Y, 270.0, [0.0; 3]);
    } else {
        draw.scale([l.scale; 3]);
        draw.rotate_about(Y, 180.0, [0.0; 3]);
    }
    if !player {
        return;
    }
    if l.death_time > 0.0 {
        draw.rotate_about(Z, ((l.death_time - 1.0).max(0.0) / 20.0 * 1.6).sqrt().min(1.0) * 90.0, [0.0; 3]);
    } else if matches!(l.stance, Stance::SpinAttack) {
        draw.rotate_about(X, -90.0 - l.x_rot, [0.0; 3]);
        draw.rotate_about(Y, l.age * -75.0, [0.0; 3]);
    }
    if matches!(l.stance, Stance::FallFlying) {
        draw.rotate_about(X, (tilt.glide * tilt.glide / 100.0).min(1.0) * (-90.0 - l.x_rot), [0.0; 3]);
    } else if tilt.swim > 0.0 {
        let down = if l.in_water { -90.0 - l.x_rot } else { -90.0 };
        draw.rotate_about(X, tilt.swim * down, [0.0; 3]);
        if matches!(l.stance, Stance::Swimming) {
            draw.translate([0.0, -1.0, 0.3]);
        }
    }
    draw.scale([AVATAR_SCALE; 3]);
}

/// Encaixa os ossos na pose do corpo do vanilla (`applyBaseTransformations`).
fn follow_body(model: &GeoModel, pose: &mut Pose, part_of: impl Fn(&str) -> Option<(PartPose, bool)>) {
    for (bone, part, ox, oy) in FOLLOW {
        let (Some(i), Some((v, visible))) = (model.bone(bone), part_of(part)) else { continue };
        let Some(b) = pose.bones.get_mut(i) else { continue };
        b.rot[0] -= v.x_rot.to_degrees();
        b.rot[1] -= v.y_rot.to_degrees();
        b.rot[2] += v.z_rot.to_degrees();
        b.pos[0] += v.x + ox;
        b.pos[1] += oy - v.y;
        b.pos[2] += v.z;
        b.scale = [b.scale[0] * v.x_scale, b.scale[1] * v.y_scale, b.scale[2] * v.z_scale];
        if !visible {
            b.hidden = true;
            b.hide_children = true;
        }
    }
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

    fn draw(&self, slot: usize, entity: &EntityRenderState, wearer: Wearer, tilt: Tilt, body: Option<&dyn FrameModel>, draw: &mut dyn BlockEntityDrawContext) {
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
        if let Some(body) = body {
            follow_body(&model, &mut pose, |name| // Os braços do suporte costumam estar escondidos, mas o jogo mostra as mangas mesmo assim.
                body.part(name).map(|p| (p.pose(), p.visible || wearer == Wearer::Stand)));
        }
        draw.push();
        body_frame(draw, Stand::of(entity), wearer == Wearer::Player, tilt);
        draw_model(draw, &model, &pose, &self.texture, self.tint);
        for sprite in &self.glow {
            draw.unlit(true);
            super::render::draw_layer(draw, &model, &pose, sprite, 0xFFFFFF);
            draw.unlit(false);
        }
        draw.pop();
    }
}

static ARMORS: RwLock<Vec<Arc<GeoArmorRenderer>>> = RwLock::new(Vec::new());

/// Registra uma armadura (no cliente, uma vez) e devolve uma cópia dela, para disparar
/// animações depois.
pub fn register_armor(renderer: GeoArmorRenderer) -> Arc<GeoArmorRenderer> {
    super::texture::check_folder(&renderer.texture);
    let r = Arc::new(renderer);
    let mut list = ARMORS.write().unwrap_or_else(|p| p.into_inner());
    list.retain(|old| old.model != r.model || old.items != r.items);
    list.push(r.clone());
    r
}

/// A camada que desenha todas as armaduras registradas.
struct ArmorLayer {
    wearer: Wearer,
}

/// De quem é o corpo: muda de onde vem o que ele veste e como o corpo é desenhado.
#[derive(Clone, Copy, PartialEq)]
enum Wearer {
    Player,
    Stand,
    Mob,
}

impl EntityRenderLayer for ArmorLayer {
    fn submit(
        &self,
        entity: &EntityRenderState,
        model: Option<&dyn FrameModel>,
        draw: &mut dyn BlockEntityDrawContext,
        _: &mut dyn StockLayerDraw,
    ) -> Result<(), String> {
        let worn = if self.wearer == Wearer::Stand {
            worn_by_stand(entity)
        } else {
            let g = WORN.read().unwrap_or_else(|p| p.into_inner());
            match g.as_ref().and_then(|m| m.get(&entity.id)) {
                Some(w) => w.clone(),
                None => return Ok(()),
            }
        };
        let tilt = if self.wearer == Wearer::Player {
            let mut g = TILTS.lock().unwrap_or_else(|p| p.into_inner());
            let map = g.get_or_insert_with(HashMap::new);
            if map.len() > 512 {
                map.clear();
            }
            let t = map.entry(entity.id).or_insert(Tilt { age: entity.age, ..Tilt::default() });
            if let Some(l) = entity.living.as_ref() {
                t.advance(entity.age, l.pose);
            }
            *t
        } else {
            Tilt::default()
        };
        let armors = ARMORS.read().unwrap_or_else(|p| p.into_inner()).clone();
        for (slot, item) in worn.0.iter().enumerate() {
            if item.is_empty() {
                continue;
            }
            for a in armors.iter().filter(|a| a.items.iter().any(|i| i == item)) {
                a.draw(slot, entity, self.wearer, tilt, model, draw);
            }
        }
        Ok(())
    }
}

/// Adiciona a camada de armadura aos jogadores e aos mobs pedidos com `on_entity` (no hook
/// `register_entity_layers`, a cada carga de recursos).
pub fn register_layers(event: &mut RegisterEntityLayersEvent<'_>) {
    let [on_player, on_stand, on_mob] = [Wearer::Player, Wearer::Stand, Wearer::Mob].map(|wearer| Arc::new(ArmorLayer { wearer }));
    let mut targets = vec![LayerTarget::Player(PlayerModel::Wide), LayerTarget::Player(PlayerModel::Slim)];
    let mut types: Vec<String> = ARMORS.read().unwrap_or_else(|p| p.into_inner()).iter().flat_map(|a| a.entities.clone()).collect();
    types.push(STAND.into());
    types.sort();
    types.dedup();
    targets.extend(types.into_iter().map(LayerTarget::Entity));
    for t in targets {
        let layer = match &t {
            LayerTarget::Player(_) => on_player.clone(),
            LayerTarget::Entity(id) if id == STAND => on_stand.clone(),
            _ => on_mob.clone(),
        };
        if let Err(e) = event.layers.add(t, layer) {
            eprintln!("[geckolib] camada de armadura recusada: {e:?}");
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    type M = [[f32; 4]; 4];
    const ONE: M = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]];

    fn mul(a: M, b: M) -> M {
        std::array::from_fn(|r| std::array::from_fn(|c| (0..4).map(|k| a[r][k] * b[k][c]).sum()))
    }
    fn shift(v: [f32; 3]) -> M {
        let mut m = ONE;
        (0..3).for_each(|i| m[i][3] = v[i]);
        m
    }
    fn size(v: [f32; 3]) -> M {
        let mut m = ONE;
        (0..3).for_each(|i| m[i][i] = v[i]);
        m
    }
    fn turn(axis: [f32; 3], degrees: f32) -> M {
        let (s, c) = degrees.to_radians().sin_cos();
        let i = axis.iter().position(|v| *v == 1.0).unwrap();
        let (a, b) = ((i + 1) % 3, (i + 2) % 3);
        let mut m = ONE;
        m[a][a] = c;
        m[a][b] = -s;
        m[b][a] = s;
        m[b][b] = c;
        m
    }
    fn at(m: M, p: [f32; 3]) -> [f32; 3] {
        std::array::from_fn(|r| m[r][0] * p[0] + m[r][1] * p[1] + m[r][2] * p[2] + m[r][3])
    }

    /// Um desenho de mentira: guarda onde caiu cada canto.
    struct Paper(Vec<M>, Vec<[f32; 3]>);
    impl Paper {
        fn by(&mut self, m: M) {
            let top = self.0.last_mut().unwrap();
            *top = mul(*top, m);
        }
    }
    impl BlockEntityDrawContext for Paper {
        fn push(&mut self) {
            self.0.push(*self.0.last().unwrap());
        }
        fn pop(&mut self) {
            self.0.pop();
        }
        fn translate(&mut self, by: [f32; 3]) {
            self.by(shift(by));
        }
        fn rotate_about(&mut self, axis: [f32; 3], degrees: f32, pivot: [f32; 3]) {
            self.by(shift(pivot));
            self.by(turn(axis, degrees));
            self.by(shift(pivot.map(|v| -v)));
        }
        fn scale(&mut self, by: [f32; 3]) {
            self.by(size(by));
        }
        fn quad(&mut self, _: &str, corners: [[f32; 3]; 4], _: [f32; 4], _: u32) -> bool {
            let m = *self.0.last().unwrap();
            self.1.extend(corners.map(|c| at(m, c)));
            true
        }
    }

    /// O corpo do jogador: parte, pose (posição e giro em radianos), canto e tamanho do cubo.
    const PARTS: [(&str, [f32; 9], [f32; 3], [f32; 3]); 6] = [
        ("head", [0.0, 0.0, 0.0, 0.4, -0.6, 0.0, 1.0, 1.0, 1.0], [-4.0, -8.0, -4.0], [8.0, 8.0, 8.0]),
        ("body", [0.0, 0.0, 0.0, 0.5, 0.2, 0.0, 1.0, 1.0, 1.0], [-4.0, 0.0, -2.0], [8.0, 12.0, 4.0]),
        ("right_arm", [-5.0, 2.0, 0.0, -1.1, 0.3, 0.2, 1.0, 1.0, 1.0], [-3.0, -2.0, -2.0], [4.0, 12.0, 4.0]),
        ("left_arm", [5.0, 2.0, 0.0, 0.7, 0.0, -0.1, 1.0, 1.0, 1.0], [-1.0, -2.0, -2.0], [4.0, 12.0, 4.0]),
        ("right_leg", [-1.9, 12.0, 0.0, 0.8, 0.0, 0.0, 1.0, 1.0, 1.0], [-2.0, 0.0, -2.0], [4.0, 12.0, 4.0]),
        ("left_leg", [1.9, 12.0, 4.0, -0.8, 0.0, 0.0, 1.0, 1.0, 1.0], [-2.0, 0.0, -2.0], [4.0, 12.0, 4.0]),
    ];

    fn part(name: &str) -> Option<(PartPose, bool)> {
        let p = PARTS.iter().find(|p| p.0 == name)?.1;
        Some((PartPose::offset_and_rotation(p[0], p[1], p[2], p[3], p[4], p[5]), true))
    }

    /// Uma armadura do tamanho exato do corpo, na pose de repouso do Blockbench.
    const GEO: &str = r#"{"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":"geometry.a","texture_width":64,"texture_height":64},"bones":[
      {"name":"armorHead","pivot":[0,24,0],"cubes":[{"origin":[-4,24,-4],"size":[8,8,8],"uv":[0,0]}]},
      {"name":"armorBody","pivot":[0,24,0],"cubes":[{"origin":[-4,12,-2],"size":[8,12,4],"uv":[0,0]}]},
      {"name":"armorRightArm","pivot":[-5,22,0],"cubes":[{"origin":[-8,12,-2],"size":[4,12,4],"uv":[0,0]}]},
      {"name":"armorLeftArm","pivot":[5,22,0],"cubes":[{"origin":[4,12,-2],"size":[4,12,4],"uv":[0,0]}]},
      {"name":"armorRightLeg","pivot":[-2,12,0],"cubes":[{"origin":[-4,0,-2],"size":[4,12,4],"uv":[0,0]}]},
      {"name":"armorLeftLeg","pivot":[2,12,0],"cubes":[{"origin":[0,0,-2],"size":[4,12,4],"uv":[0,0]}]}]}]}"#;

    fn player(stance: Stance) -> Stand {
        Stand { scale: 1.5, stance, body_rot: 0.0, x_rot: 20.0, death_time: 0.0, in_water: true, bed: None, age: 0.0 }
    }

    /// Os cantos da armadura caem nos cantos do corpo que o jogo desenha (`base_transform_at`).
    fn fits(stance: Stance, tilt: Tilt, rotations: M) {
        let model = Arc::new(super::super::geo::parse(GEO).unwrap());
        let mut animator = Animator::new(&[]);
        animator.update(&model, None, FrameInput::default());
        let mut pose = animator.pose().clone();
        follow_body(&model, &mut pose, part);
        let mut paper = Paper(vec![ONE], Vec::new());
        body_frame(&mut paper, player(stance), true, tilt);
        assert!(draw_model(&mut paper, &model, &pose, "a:entity/a", 0xFFFFFF));
        assert_eq!(paper.1.len(), 6 * 24);
        let base = [size([1.5; 3]), turn([0.0, 1.0, 0.0], 180.0), rotations, size([-0.9375, -0.9375, 0.9375]), shift([0.0, -1.5, 0.0])]
            .into_iter()
            .fold(ONE, mul);
        for (name, p, from, len) in PARTS {
            let part = [
                shift([p[0] / 16.0, p[1] / 16.0, p[2] / 16.0]),
                turn([0.0, 0.0, 1.0], p[5].to_degrees()),
                turn([0.0, 1.0, 0.0], p[4].to_degrees()),
                turn([1.0, 0.0, 0.0], p[3].to_degrees()),
            ]
            .into_iter()
            .fold(base, mul);
            for corner in 0..8 {
                let want = at(part, std::array::from_fn(|i| (from[i] + if corner >> i & 1 == 1 { len[i] } else { 0.0 }) / 16.0));
                let near = paper.1.iter().map(|c| (0..3).map(|i| (c[i] - want[i]).powi(2)).sum::<f32>().sqrt()).fold(f32::MAX, f32::min);
                assert!(near < 0.002, "{name} {stance:?}: canto {corner} a {near} blocos do corpo");
            }
        }
    }

    #[test]
    fn a_armadura_cobre_o_corpo() {
        fits(Stance::Standing, Tilt::default(), ONE);
        let swim = mul(turn([1.0, 0.0, 0.0], -110.0), shift([0.0, -1.0, 0.3]));
        fits(Stance::Swimming, Tilt { swim: 1.0, ..Tilt::default() }, swim);
        fits(Stance::FallFlying, Tilt { glide: 5.0, ..Tilt::default() }, turn([1.0, 0.0, 0.0], -27.5));
    }

    #[test]
    fn deita_aos_poucos() {
        let mut t = Tilt::default();
        t.advance(5.0, Stance::Swimming);
        assert!((t.swim - 0.45).abs() < 1e-4);
        t.advance(25.0, Stance::Swimming);
        assert_eq!(t.swim, 1.0);
        t.advance(27.0, Stance::FallFlying);
        assert!((t.swim - 0.82).abs() < 1e-4 && t.glide == 2.0);
        t.advance(28.0, Stance::Standing);
        assert_eq!(t.glide, 0.0);
    }
}
