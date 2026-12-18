//! Animação do jogador com arquivos do GeckoLib/Blockbench: o mesmo `.animation.json`, os mesmos
//! controladores, transições e Molang das entidades, aplicados ao modelo do jogador do vanilla
//! (a skin continua a do jogador) e às mãos em primeira pessoa.
//!
//! O GeckoLib do Java não anima o jogador; aqui a proposta dele é levada ao jogador: a animação
//! mexe em ossos com os nomes das partes do vanilla.
//!
//! Ossos que a animação pode usar:
//!
//! | Osso | O que mexe |
//! |---|---|
//! | `head`, `body`, `right_arm`, `left_arm`, `right_leg`, `left_leg` | as partes do jogador em terceira pessoa (chapéu, jaqueta, mangas e calças vão junto; a armadura também) |
//! | `main_hand`, `off_hand` | a mão (e o item nela) em primeira pessoa |
//! | `hat`, `jacket`, `right_sleeve`, `left_sleeve`, `right_pants`, `left_pants` | só a camada externa da skin, por cima do osso pai (a cabeça, o corpo, o braço ou a perna) |
//!
//! A capa não é um osso: o Starling a desenha fora do modelo que este hook edita.
//!
//! Unidades: as do Blockbench (graus e pixels), como numa animação de entidade. Em primeira
//! pessoa, a posição é em pixels com x para a direita, y para cima e z para trás (para a
//! câmera), e a rotação é pitch, yaw e roll.
//!
//! Ligação: o mod-biblioteca faz sozinho. Numa cópia do núcleo, chame [`living_model_posed`] no
//! hook `living_model_posed` e [`render_hand`] no hook `render_hand` (e [`super::client_tick`]
//! no `client_tick_post`, que também lê o botão de usar para `on_use_with`).
//!
//! 0.3.5:
//! - primeira pessoa gira e escala a mão em volta do punho (antes, em volta da câmera: ver
//!   `hand.rs`); a animação de `main_hand` é feita para a mão direita e é espelhada para quem
//!   joga canhoto (`mirror_left_handed`);
//! - `only_bones`/`skip_bones`, `weight`/`set_weight`, `priority`, `current_animation`;
//! - `on_swing`/`on_swing_with` e `on_use_with`: o próprio cliente dispara animações a cada
//!   golpe ou uso, como o Punchy (só para o jogador local; os outros não veem);
//! - Molang: `query.swing_progress` e `query.is_use_held` (jogador local; o `is_using_item`
//!   continua vindo do servidor).

use super::animation::AnimationFile;
use super::animator::{Animator, FrameInput};
use super::cache;
use super::controller::AnimationController;
use super::geo::GeoModel;
use super::hand;
use mod_api::{ClientHost, EntityRenderState, FrameModelPoseEdit, Hand, ItemStack, MainHand, PartPose, VanillaKeyMappingRef};
use std::collections::HashMap;
use std::sync::atomic::{AtomicBool, AtomicU32, Ordering::Relaxed};
use std::sync::{Arc, Mutex, RwLock};
use std::time::{Duration, Instant};

/// Ossos do esqueleto do jogador, na ordem do modelo virtual.
///
/// Os índices 0 a 7 são os da versão 0.3.0; as camadas da skin vêm depois, para não mudá-los.
pub const PLAYER_BONES: [&str; 14] = [
    "head",
    "body",
    "right_arm",
    "left_arm",
    "right_leg",
    "left_leg",
    "main_hand",
    "off_hand",
    "hat",
    "jacket",
    "right_sleeve",
    "left_sleeve",
    "right_pants",
    "left_pants",
];
const BODY_PARTS: usize = 6;
const MAIN_HAND: usize = 6;
const OFF_HAND: usize = 7;
/// As camadas da skin: índices 8 a 13.
const WEAR: std::ops::Range<usize> = 8..14;

/// Como a animação se junta à pose do vanilla.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Blend {
    /// O osso animado vai para a pose de repouso + a animação, ignorando o que o vanilla fez
    /// (andar, olhar, balançar o braço). Como uma emote.
    Replace,
    /// A animação soma por cima do que o vanilla fez.
    Additive,
}

struct Instance {
    animator: Animator,
    last_seek: f64,
    seen: Instant,
    /// Peso deste jogador ([`PlayerAnimator::set_weight`]).
    weight: f32,
}

/// Escolhe a animação pelo item na mão principal (`None` = mão vazia). `None` = nenhuma.
pub type ItemPick = dyn Fn(Option<&ItemStack>) -> Option<String> + Send + Sync;

struct ItemRule {
    controller: String,
    pick: Arc<ItemPick>,
    /// Só `on_use_with`: repete a cada tantos ticks com o botão segurado (0 = só ao apertar).
    every: u32,
}

/// Animador de jogadores: um por mod (ou por conjunto de animações). Registre com
/// [`register_player`] e dispare com [`PlayerAnimator::trigger`] (no cliente) ou
/// [`super::sync::trigger`] (no servidor, chega a todos os clientes).
pub struct PlayerAnimator {
    animations: String,
    controllers: Vec<AnimationController>,
    blend: Blend,
    first_person: bool,
    bone_reset_time: f64,
    rig: Arc<GeoModel>,
    instances: Mutex<HashMap<u32, Instance>>,
    /// Ossos que este animador pode mexer (por índice de [`PLAYER_BONES`]).
    mask: [bool; PLAYER_BONES.len()],
    weight: f32,
    priority: i32,
    mirror_left_handed: bool,
    on_swing: Vec<ItemRule>,
    on_use: Vec<ItemRule>,
}

impl PlayerAnimator {
    /// `animations`: `mymod:animations/player/emotes.animation.json`.
    pub fn new(animations: &str) -> Self {
        Self {
            animations: animations.into(),
            controllers: Vec::new(),
            blend: Blend::Replace,
            first_person: true,
            bone_reset_time: 5.0,
            rig: Arc::new(GeoModel::rig(&PLAYER_BONES)),
            instances: Mutex::new(HashMap::new()),
            mask: [true; PLAYER_BONES.len()],
            weight: 1.0,
            priority: 0,
            mirror_left_handed: true,
            on_swing: Vec::new(),
            on_use: Vec::new(),
        }
    }

    /// Só estes ossos (nomes de [`PLAYER_BONES`]) são mexidos; os outros ficam com o vanilla.
    /// Ex.: `.only_bones(&["right_arm", "left_arm", "main_hand"])` anima os braços e deixa as
    /// pernas andarem normalmente.
    pub fn only_bones(mut self, bones: &[&str]) -> Self {
        self.mask = std::array::from_fn(|i| bones.contains(&PLAYER_BONES[i]));
        self
    }

    /// Estes ossos nunca são mexidos (ex.: `&["head"]` deixa a cabeça seguir o olhar).
    pub fn skip_bones(mut self, bones: &[&str]) -> Self {
        for (i, name) in PLAYER_BONES.iter().enumerate() {
            if bones.contains(name) {
                self.mask[i] = false;
            }
        }
        self
    }

    /// Quanto a animação manda (0 a 1; padrão 1): 0,5 mistura meio a meio com o vanilla.
    pub fn weight(mut self, weight: f32) -> Self {
        self.weight = weight.clamp(0.0, 1.0);
        self
    }

    /// Ordem entre animadores: o de prioridade maior é aplicado depois (e vence no
    /// `Blend::Replace`). Padrão 0; empate = ordem de registro.
    pub fn priority(mut self, priority: i32) -> Self {
        self.priority = priority;
        self
    }

    /// Primeira pessoa: espelha a animação da mão para quem joga canhoto (padrão: sim).
    /// `main_hand` é feita para a mão direita, `off_hand` para a esquerda.
    pub fn mirror_left_handed(mut self, on: bool) -> Self {
        self.mirror_left_handed = on;
        self
    }

    /// Dispara `animation` (registrada com `triggerable` em `controller`) a cada golpe do
    /// jogador local: bater, minerar, atacar. Detectado no cliente pelo balanço do braço,
    /// como o Punchy, no desenho da mão: só em primeira pessoa (em terceira pessoa e nos outros
    /// jogadores, use `query.is_swinging`/`s.player()`, que vêm do servidor).
    pub fn on_swing(self, controller: &str, animation: &str) -> Self {
        let animation = animation.to_string();
        self.on_swing_with(controller, move |_| Some(animation.clone()))
    }

    /// Como [`Self::on_swing`], escolhendo a animação pelo item na mão principal
    /// (`None` = não anima esse golpe).
    ///
    /// ```ignore
    /// .on_swing_with("ferramentas", |item| match item.map(|s| s.item()) {
    ///     Some(k) if machados.contains(&k) => Some("animation.player.chop".into()),
    ///     Some(_) => Some("animation.player.swing".into()),
    ///     None => None, // mão vazia: o vanilla
    /// })
    /// ```
    pub fn on_swing_with(mut self, controller: &str, pick: impl Fn(Option<&ItemStack>) -> Option<String> + Send + Sync + 'static) -> Self {
        self.on_swing.push(ItemRule { controller: controller.into(), pick: Arc::new(pick), every: 0 });
        self
    }

    /// Dispara ao apertar o botão de usar (`key.use`) e, com `every_ticks > 0`, de novo a
    /// cada tantos ticks enquanto ele fica apertado. Escolhe pelo item na mão principal.
    pub fn on_use_with(
        mut self,
        controller: &str,
        every_ticks: u32,
        pick: impl Fn(Option<&ItemStack>) -> Option<String> + Send + Sync + 'static,
    ) -> Self {
        self.on_use.push(ItemRule { controller: controller.into(), pick: Arc::new(pick), every: every_ticks });
        self
    }

    /// Peso só deste jogador (0 a 1), por cima do [`Self::weight`]. Ex.: sumir com a emote aos
    /// poucos. Devolve falso se o jogador ainda não foi desenhado.
    pub fn set_weight(&self, entity: u32, weight: f32) -> bool {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.get_mut(&entity).map(|i| i.weight = weight.clamp(0.0, 1.0)).is_some()
    }

    /// Animação tocando agora no `controller` do jogador `entity`.
    pub fn current_animation(&self, entity: u32, controller: &str) -> Option<String> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.get_mut(&entity)?.animator.controller(controller)?.current_animation().map(str::to_string)
    }

    pub fn controller(mut self, c: AnimationController) -> Self {
        self.controllers.push(c);
        self
    }

    /// [`Blend::Replace`] (padrão) ou [`Blend::Additive`].
    pub fn blend(mut self, blend: Blend) -> Self {
        self.blend = blend;
        self
    }

    /// Anima também as mãos em primeira pessoa (ossos `main_hand` e `off_hand`). Padrão: sim.
    pub fn first_person(mut self, on: bool) -> Self {
        self.first_person = on;
        self
    }

    /// Ticks para voltar à pose do vanilla quando a animação para (5 no GeckoLib).
    pub fn bone_reset_time(mut self, ticks: f64) -> Self {
        self.bone_reset_time = ticks;
        self
    }

    /// Dispara uma animação `triggerable` no jogador `entity` (id da entidade, no cliente).
    pub fn trigger(&self, entity: u32, controller: Option<&str>, animation: &str) -> bool {
        if !self.has_trigger(controller, animation) {
            return false;
        }
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        let inst = g.entry(entity).or_insert_with(|| self.new_instance());
        inst.animator.trigger(controller, animation)
    }

    /// Para a animação disparada no jogador.
    pub fn stop_trigger(&self, entity: u32, controller: Option<&str>) -> bool {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.get_mut(&entity).is_some_and(|i| i.animator.stop_triggered(controller))
    }

    pub fn has_trigger(&self, controller: Option<&str>, animation: &str) -> bool {
        self.controllers.iter().any(|c| controller.is_none_or(|n| n == c.name) && c.has_trigger(animation))
    }

    /// Ids das entidades que este animador desenhou há pouco.
    pub(crate) fn ids(&self) -> Vec<u32> {
        self.instances.lock().unwrap_or_else(|p| p.into_inner()).keys().copied().collect()
    }

    /// Mexe no animador de um jogador (variáveis Molang, controladores).
    pub fn with_animator<R>(&self, entity: u32, f: impl FnOnce(&mut Animator) -> R) -> Option<R> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.get_mut(&entity).map(|i| f(&mut i.animator))
    }

    fn new_instance(&self) -> Instance {
        let mut animator = Animator::new(&self.controllers);
        animator.bone_reset_time = self.bone_reset_time;
        Instance { animator, last_seek: f64::NAN, seen: Instant::now(), weight: 1.0 }
    }

    /// Roda o animador do jogador `id` no tempo `tick` (uma vez por quadro, mesmo se pedido
    /// pelo corpo, pela armadura e pelas mãos) e devolve a pose dos 8 ossos.
    /// Devolve também o peso deste jogador vezes o do animador.
    fn pose_for(&self, id: u32, tick: f64, entity: Option<&EntityRenderState>, file: Option<&AnimationFile>) -> Option<([super::animator::BonePose; PLAYER_BONES.len()], f32)> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        if g.len() > 64 {
            let now = Instant::now();
            g.retain(|_, i| now.duration_since(i.seen) < Duration::from_secs(30));
        }
        let inst = g.entry(id).or_insert_with(|| self.new_instance());
        inst.seen = Instant::now();
        if inst.last_seek != tick {
            inst.last_seek = tick;
            let living = entity.and_then(|e| e.living.as_ref());
            let (limb_swing, limb_swing_amount) = living.map_or((0.0, 0.0), |l| (l.walk_animation_pos, l.walk_animation_speed.min(1.0)));
            let v = &mut inst.animator.vars;
            v.set("query.life_time", tick / 20.0);
            v.set("query.is_moving", f64::from(u8::from(limb_swing_amount.abs() > 0.015)));
            v.set("query.limb_swing", f64::from(limb_swing));
            v.set("query.limb_swing_amount", f64::from(limb_swing_amount));
            v.set("query.ground_speed", f64::from(limb_swing_amount) * 4.0);
            v.set("query.is_first_person", f64::from(u8::from(entity.is_none())));
            if let Some(l) = living {
                v.set("query.head_x_rotation", f64::from(l.x_rot));
                v.set("query.body_y_rotation", f64::from(l.body_rot));
                v.set("query.is_sneaking", f64::from(u8::from(l.pose == mod_api::Pose::Crouching)));
                v.set("query.is_swimming", f64::from(u8::from(l.pose == mod_api::Pose::Swimming)));
            }
            super::player_state::write_vars(v, id, tick, living);
            if id == LOCAL_ID.load(Relaxed) {
                v.set("query.swing_progress", f64::from(f32::from_bits(LOCAL_SWING.load(Relaxed))));
                v.set("query.is_use_held", f64::from(u8::from(USING.load(Relaxed))));
            }
            let input = FrameInput {
                tick,
                partial_tick: entity.map_or(0.0, |e| e.partial),
                limb_swing,
                limb_swing_amount,
                head_pitch: living.map_or(0.0, |l| l.x_rot),
                net_head_yaw: 0.0,
                entity,
                entity_id: id,
                position: entity.map_or([0.0; 3], |e| e.position),
            };
            inst.animator.update(&self.rig, file, input);
            // os eventos de som e partícula valem como nas entidades
            let ns = self.animations.split(':').next().unwrap_or("minecraft");
            for e in inst.animator.take_events() {
                match &e.data {
                    super::animation::EventData::Sound { effect } => {
                        let id = if effect.contains(':') { effect.clone() } else { format!("{ns}:{effect}") };
                        super::render::queue_sound(id, e.position);
                    }
                    // o jogador não tem modelo próprio: sai na posição dele, à altura do peito
                    super::animation::EventData::Particle { effect, .. } if entity.is_some() => {
                        super::particles::queue_event(effect, ns, [e.position[0], e.position[1] + 1.2, e.position[2]]);
                    }
                    _ => {}
                }
            }
        }
        let pose = inst.animator.pose();
        if pose.bones.len() < PLAYER_BONES.len() {
            return None;
        }
        Some((std::array::from_fn(|i| pose.bones[i]), inst.weight * self.weight))
    }

    fn apply_body(&self, entity: &EntityRenderState, model: &mut dyn FrameModelPoseEdit) {
        let file = cache::animations(&self.animations);
        let tick = player_tick(entity.partial);
        let Some((bones, extra)) = self.pose_for(entity.id, tick, Some(entity), file.as_deref()) else { return };
        for i in (0..BODY_PARTS).chain(WEAR) {
            let (name, b) = (PLAYER_BONES[i], bones[i]);
            let w = b.weight * extra;
            if w <= 0.0 || !self.mask[i] {
                continue;
            }
            let Some(part) = model.part(name) else { continue };
            let (index, current) = (part.index, part.pose());
            // Espaço do ModelPart: o do GeckoLib com X e Y trocados de sinal (o vanilla desenha
            // o modelo com scale(-1, -1, 1)). Rotação em radianos, posição em texels.
            let rot = [-b.rot[0], -b.rot[1], b.rot[2]].map(f32::to_radians);
            let pos = [b.pos[0], -b.pos[1], b.pos[2]];
            let target = match self.blend {
                Blend::Replace => {
                    model.reset_pose(index);
                    let Some(bind) = model.part(name).map(|p| p.pose()) else { continue };
                    offset(bind, pos, rot, b.scale)
                }
                Blend::Additive => offset(current, pos, rot, b.scale),
            };
            let l = |a: f32, b: f32| a + (b - a) * w;
            // PartPose é non_exhaustive: parte de uma cópia e troca os campos
            let mut out = current;
            out.x = l(current.x, target.x);
            out.y = l(current.y, target.y);
            out.z = l(current.z, target.z);
            out.x_rot = l(current.x_rot, target.x_rot);
            out.y_rot = l(current.y_rot, target.y_rot);
            out.z_rot = l(current.z_rot, target.z_rot);
            out.x_scale = l(current.x_scale, target.x_scale);
            out.y_scale = l(current.y_scale, target.y_scale);
            out.z_scale = l(current.z_scale, target.z_scale);
            if b.hidden {
                (out.x_scale, out.y_scale, out.z_scale) = (0.0, 0.0, 0.0);
            }
            model.set_pose(index, out);
        }
    }

    /// Primeira pessoa: devolve `true` se a mão deve sumir.
    fn apply_hand(&self, host: &dyn ClientHost, event: &mut mod_api::RenderHandEvent<'_, '_>) -> bool {
        if !self.first_person {
            return false;
        }
        let file = cache::animations(&self.animations);
        let id = event.render.player_entity_id as u32;
        let tick = player_tick(event.render.partial);
        let Some((bones, extra)) = self.pose_for(id, tick, None, file.as_deref()) else { return false };
        let main = event.render.hand == Hand::Main;
        let index = if main { MAIN_HAND } else { OFF_HAND };
        let b = bones[index];
        let w = b.weight * extra;
        if w <= 0.0 || !self.mask[index] {
            return false;
        }
        if b.hidden {
            return true;
        }
        let mut t = [-b.pos[0], b.pos[1], b.pos[2]].map(|v| v / 16.0 * w);
        let mut r = b.rot.map(|v| v * w);
        let s = 1.0 + (b.scale[0] - 1.0) * w;
        // Lado de verdade na tela: a mão principal fica à esquerda para quem joga canhoto.
        let left_handed = host.gui_options().main_hand_left;
        let right_side = main != left_handed;
        // `main_hand` é animada para a direita e `off_hand` para a esquerda: espelha se trocou.
        if self.mirror_left_handed && right_side != main {
            (t, r) = hand::mirror(t, r);
        }
        let render = &mut *event.render;
        // A mão secundária vazia não tem desenho no vanilla: a animação a mostra com o braço.
        if !main && render.stack.is_none() {
            let arm = if right_side { MainHand::Right } else { MainHand::Left };
            draw_arm(&mut *event.draw, arm, t, r, s);
            return false;
        }
        // 0.3.5: gira e escala em volta do punho (o HandRender gira em volta da câmera)
        let base = if render.stack.is_some() { hand::ITEM_PIVOT } else { hand::ARM_PIVOT };
        // a mão desce ao trocar de item (o vanilla soma `equip · -0,6` na altura)
        let pivot = [if right_side { base[0] } else { -base[0] }, base[1] - 0.6 * render.equip, base[2]];
        let (dt, dr, ds) = hand::around_pivot(pivot, t, r, s);
        for k in 0..3 {
            render.translation[k] += dt[k];
            render.rotation[k] += dr[k];
        }
        render.scale *= ds;
        false
    }
}

/// `base` mais a posição (texels), a rotação (radianos) e vezes a escala da animação.
fn offset(base: PartPose, pos: [f32; 3], rot: [f32; 3], scale: [f32; 3]) -> PartPose {
    let mut p = base;
    p.x += pos[0];
    p.y += pos[1];
    p.z += pos[2];
    p.x_rot += rot[0];
    p.y_rot += rot[1];
    p.z_rot += rot[2];
    p.x_scale *= scale[0];
    p.y_scale *= scale[1];
    p.z_scale *= scale[2];
    p
}

/// Braço solto na pose do `ItemInHandRenderer.renderPlayerArm` do vanilla (sem golpe), mais
/// o deslocamento da animação.
fn draw_arm(draw: &mut dyn mod_api::HandDrawContext, arm: MainHand, t: [f32; 3], r: [f32; 3], s: f32) {
    let f = if arm == MainHand::Right { 1.0 } else { -1.0 };
    // 0.3.5: gira e escala em volta do braço (antes, em volta da câmera), na ordem do
    // HandRender (X, Y, Z), para a mão vazia e a com item se moverem igual
    let pivot = [f * hand::ARM_PIVOT[0], hand::ARM_PIVOT[1], hand::ARM_PIVOT[2]];
    draw.push();
    draw.translate(t);
    draw.translate(pivot);
    if r[0] != 0.0 {
        draw.rotate_about([1.0, 0.0, 0.0], r[0], [0.0; 3]);
    }
    if r[1] != 0.0 {
        draw.rotate_about([0.0, 1.0, 0.0], r[1], [0.0; 3]);
    }
    if r[2] != 0.0 {
        draw.rotate_about([0.0, 0.0, 1.0], r[2], [0.0; 3]);
    }
    if s != 1.0 {
        draw.scale([s; 3]);
    }
    draw.translate(pivot.map(|v| -v));
    draw.translate([f * 0.64000005, -0.6, -0.71999997]);
    draw.rotate_about([0.0, 1.0, 0.0], f * 45.0, [0.0; 3]);
    draw.translate([f * -1.0, 3.6, 3.5]);
    draw.rotate_about([0.0, 0.0, 1.0], f * 120.0, [0.0; 3]);
    draw.rotate_about([1.0, 0.0, 0.0], 200.0, [0.0; 3]);
    draw.rotate_about([0.0, 1.0, 0.0], f * -135.0, [0.0; 3]);
    draw.translate([f * 5.6, 0.0, 0.0]);
    draw.render_arm(arm);
    draw.pop();
}

/// Tempo dos jogadores: ticks do cliente (contados no `client_tick`) mais a fração do quadro.
fn player_tick(partial: f32) -> f64 {
    super::client_ticks() as f64 + f64::from(partial)
}

static PLAYERS: RwLock<Vec<Arc<PlayerAnimator>>> = RwLock::new(Vec::new());

/// Registra um animador de jogador e devolve uma cópia dele para disparar animações.
/// Chame uma vez (no `client_setup`, por exemplo); chamar de novo com as mesmas animações
/// substitui o anterior.
pub fn register_player(animator: PlayerAnimator) -> Arc<PlayerAnimator> {
    let a = Arc::new(animator);
    let mut list = PLAYERS.write().unwrap_or_else(|p| p.into_inner());
    list.retain(|o| o.animations != a.animations);
    list.push(a.clone());
    // estável: empate fica na ordem de registro
    list.sort_by_key(|o| o.priority);
    a
}

pub(crate) fn players() -> Vec<Arc<PlayerAnimator>> {
    PLAYERS.read().unwrap_or_else(|p| p.into_inner()).clone()
}

/// Hook `living_model_posed`: aplica as animações aos modelos do jogador (corpo e armadura).
pub fn living_model_posed(event: &mut mod_api::LivingModelPosedEvent<'_>) {
    if !event.layer.starts_with("minecraft:player") {
        return;
    }
    for a in players() {
        a.apply_body(event.entity, &mut *event.model);
    }
}

/// Hook `render_hand`: aplica as animações às mãos em primeira pessoa. Devolve
/// `mod_api::Flow::Cancel` quando a animação esconde a mão.
pub fn render_hand(host: &dyn ClientHost, event: &mut mod_api::RenderHandEvent<'_, '_>) -> mod_api::Flow {
    let list = players();
    if event.render.hand == Hand::Main {
        let id = event.render.player_entity_id as u32;
        LOCAL_ID.store(id, Relaxed);
        let swing = event.render.swing;
        let before = f32::from_bits(SWING_BEFORE.swap(swing.to_bits(), Relaxed));
        LOCAL_SWING.store(swing.to_bits(), Relaxed);
        // golpe novo: o balanço voltou a subir a partir de zero (o jeito do Punchy)
        if swing > 0.0 && (before == 0.0 || swing < before) {
            for a in &list {
                for rule in &a.on_swing {
                    if let Some(anim) = (rule.pick)(event.render.stack) {
                        a.trigger(id, Some(&rule.controller), &anim);
                    }
                }
            }
        }
    }
    let mut hide = false;
    for a in list {
        hide |= a.apply_hand(host, event);
    }
    if hide { mod_api::Flow::Cancel } else { mod_api::Flow::Continue }
}

// ------------------------------------------------------------------ jogador local (0.3.5)

/// Id de entidade do jogador local (visto no último `render_hand`).
static LOCAL_ID: AtomicU32 = AtomicU32::new(u32::MAX);
/// Balanço do braço do jogador local no último quadro (bits de f32).
static LOCAL_SWING: AtomicU32 = AtomicU32::new(0);
static SWING_BEFORE: AtomicU32 = AtomicU32::new(0);
/// Botão de usar apertado (jogador local).
static USING: AtomicBool = AtomicBool::new(false);
/// Ticks com o botão de usar apertado.
static USE_TICKS: AtomicU32 = AtomicU32::new(0);
static USE_KEY: RwLock<Option<VanillaKeyMappingRef>> = RwLock::new(None);

/// A cada tick do cliente (chamado por [`super::client_tick`]): lê o botão de usar e dispara
/// as animações de `on_use_with`.
pub(crate) fn client_tick(host: &mut dyn ClientHost) {
    let list = players();
    if list.is_empty() {
        return;
    }
    // a tecla é resolvida uma vez e guardada (how-to/client/input.md); lida sempre, para a
    // variável `query.is_use_held` valer mesmo sem `on_use_with`
    let key = *USE_KEY.read().unwrap_or_else(|p| p.into_inner());
    let key = match key {
        Some(k) => Some(k),
        None => {
            let k = host.vanilla_key_mapping("key.use").ok();
            *USE_KEY.write().unwrap_or_else(|p| p.into_inner()) = k;
            k
        }
    };
    let held = key.is_some_and(|k| k.is_down(&*host).unwrap_or(false));
    USING.store(held, Relaxed);
    if !held {
        USE_TICKS.store(0, Relaxed);
        return;
    }
    let ticks = USE_TICKS.fetch_add(1, Relaxed);
    if list.iter().all(|a| a.on_use.is_empty()) {
        return;
    }
    let Some(player) = host.local_player() else { return };
    let id = player.entity().id();
    let fire = |rule: &ItemRule| ticks == 0 || (rule.every > 0 && ticks % rule.every == 0);
    if !list.iter().any(|a| a.on_use.iter().any(fire)) {
        return;
    }
    // slot vazio = None (o `with_equipment` nem chama a leitura)
    let stack: Option<ItemStack> = host
        .living(player.entity())
        .and_then(|l| l.with_equipment(&*host, mod_api::EquipmentSlot::MainHand, |st| st.project()))
        .flatten();
    for a in &list {
        for rule in a.on_use.iter().filter(|r| fire(r)) {
            if let Some(anim) = (rule.pick)(stack.as_ref()) {
                a.trigger(id, Some(&rule.controller), &anim);
            }
        }
    }
}
