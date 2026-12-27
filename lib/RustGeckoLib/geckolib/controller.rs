//! Controladores de animação: o `AnimationController` e o `RawAnimation` do GeckoLib.
//!
//! Um [`AnimationController`] é a definição (nome, transição, a função que escolhe a
//! animação). Cada entidade tem o seu [`Controller`] em execução, com a mesma máquina de
//! estados do Java: parado, em transição (mistura da pose atual até o primeiro quadro da
//! próxima animação), tocando ou pausado (`hold_on_last_frame`).

use super::animation::{Animation, AnimationFile, Axis, Easing, EventData, LoopType, Track};
use super::geo::GeoModel;
use super::molang::Scope;
use std::collections::{HashMap, HashSet, VecDeque};
use std::sync::Arc;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum PlayState {
    Continue,
    Stop,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum State {
    Running,
    Transitioning,
    Paused,
    Stopped,
}

/// Um passo de um [`RawAnimation`].
#[derive(Clone, Debug, PartialEq)]
pub struct Stage {
    pub name: String,
    /// `None`: o `loop` do próprio arquivo (o `LoopType.DEFAULT`).
    pub loop_type: Option<LoopType>,
    /// Ticks de espera (só para `then_wait`).
    pub wait: f64,
}

/// Sequência de animações para um controlador tocar (`RawAnimation`):
/// `RawAnimation::begin().then_play("attack").then_loop("idle")`.
#[derive(Clone, Debug, Default, PartialEq)]
pub struct RawAnimation {
    pub stages: Vec<Stage>,
}

impl RawAnimation {
    pub fn begin() -> Self {
        Self::default()
    }

    /// Atalho: só `name`, com o `loop` do arquivo.
    pub fn play(name: &str) -> Self {
        Self::begin().then_play(name)
    }

    /// Atalho: só `name`, repetindo.
    pub fn looping(name: &str) -> Self {
        Self::begin().then_loop(name)
    }

    pub fn then(mut self, name: &str, loop_type: Option<LoopType>) -> Self {
        self.stages.push(Stage { name: name.into(), loop_type, wait: 0.0 });
        self
    }

    /// `thenPlay`: o tipo de repetição vem do JSON da animação (`LoopType.DEFAULT`). Uma
    /// animação com `"loop": true` repete para sempre aqui; para tocar uma vez de qualquer jeito,
    /// use [`Self::then_play_once`].
    pub fn then_play(self, name: &str) -> Self {
        self.then(name, None)
    }

    /// `then(name, LoopType.PLAY_ONCE)`: uma vez, mesmo que o JSON peça `loop`.
    pub fn then_play_once(self, name: &str) -> Self {
        self.then(name, Some(LoopType::PlayOnce))
    }

    pub fn then_loop(self, name: &str) -> Self {
        self.then(name, Some(LoopType::Loop))
    }

    pub fn then_play_and_hold(self, name: &str) -> Self {
        self.then(name, Some(LoopType::HoldOnLastFrame))
    }

    pub fn then_wait(mut self, ticks: u32) -> Self {
        self.stages.push(Stage { name: "internal.wait".into(), loop_type: Some(LoopType::PlayOnce), wait: f64::from(ticks) });
        self
    }

    pub fn then_play_x_times(mut self, name: &str, count: u32) -> Self {
        for i in 0..count {
            self = self.then(name, if i + 1 == count { None } else { Some(LoopType::PlayOnce) });
        }
        self
    }

    fn is_single(&self, name: &str, loop_type: Option<LoopType>) -> bool {
        self.stages.len() == 1 && self.stages[0].name == name && self.stages[0].loop_type == loop_type && self.stages[0].wait == 0.0
    }
}

/// O que a função do controlador recebe a cada quadro (`AnimationState`).
pub struct AnimationState<'a> {
    /// Tempo da entidade em ticks (idade + fração do tick).
    pub tick: f64,
    pub partial_tick: f32,
    pub limb_swing: f32,
    pub limb_swing_amount: f32,
    pub head_pitch: f32,
    pub net_head_yaw: f32,
    /// A entidade desenhada (`None` fora de um renderizador de entidade).
    pub entity: Option<&'a mod_api::EntityRenderState>,
    /// Id da entidade (0 fora de entidades e jogadores).
    pub entity_id: u32,
    /// Variáveis Molang desta entidade: leia `query.*`, escreva `variable.*`.
    pub vars: &'a mut Scope,
    controller: &'a mut Controller,
    file: Option<&'a AnimationFile>,
}

impl AnimationState<'_> {
    /// `isMoving`: as pernas se mexem mais que o limiar do GeckoLib (0.015).
    pub fn is_moving(&self) -> bool {
        self.limb_swing_amount.abs() > 0.015
    }

    /// Os estados do jogador (correr, pular, usar item, golpear...), num
    /// [`super::PlayerAnimator`]: `if s.player().is_sprinting() { ... }`.
    pub fn player(&self) -> super::player_state::PlayerView<'_> {
        super::player_state::PlayerView::new(self.vars, self.entity_id)
    }

    pub fn set_animation(&mut self, raw: &RawAnimation) {
        self.controller.set_animation(raw, self.file);
    }

    pub fn set_and_continue(&mut self, raw: &RawAnimation) -> PlayState {
        self.set_animation(raw);
        PlayState::Continue
    }

    /// `set_and_continue(&RawAnimation::looping(name))` sem criar nada quando já é a atual.
    pub fn loop_anim(&mut self, name: &str) -> PlayState {
        self.single(name, Some(LoopType::Loop))
    }

    /// `set_and_continue(&RawAnimation::play(name))` sem criar nada quando já é a atual. Repete
    /// como o JSON manda: com `"loop": true` toca para sempre. Para tocar uma vez de qualquer
    /// jeito, use [`Self::play_once_anim`].
    pub fn play_anim(&mut self, name: &str) -> PlayState {
        self.single(name, None)
    }

    /// Toca `name` uma vez e para, mesmo que o JSON peça `loop`.
    pub fn play_once_anim(&mut self, name: &str) -> PlayState {
        self.single(name, Some(LoopType::PlayOnce))
    }

    /// Toca `name` uma vez e para no último quadro.
    pub fn hold_anim(&mut self, name: &str) -> PlayState {
        self.single(name, Some(LoopType::HoldOnLastFrame))
    }

    fn single(&mut self, name: &str, loop_type: Option<LoopType>) -> PlayState {
        let same = self.controller.current_raw.as_ref().is_some_and(|r| r.is_single(name, loop_type));
        if !same || self.controller.needs_reload {
            let raw = RawAnimation::begin().then(name, loop_type);
            self.controller.set_animation(&raw, self.file);
        }
        PlayState::Continue
    }

    pub fn is_current_animation(&self, raw: &RawAnimation) -> bool {
        self.controller.current_raw.as_ref() == Some(raw)
    }

    /// Nome da animação tocando agora (o passo atual da sequência).
    pub fn current_animation(&self) -> Option<&str> {
        self.controller.current.as_ref().map(|c| c.animation.name.as_str())
    }

    /// `resetCurrentAnimation`: a próxima `set_animation` recomeça mesmo se for a mesma.
    pub fn reset_current_animation(&mut self) {
        self.controller.needs_reload = true;
    }

    pub fn controller_state(&self) -> State {
        self.controller.state
    }

    pub fn has_animation_finished(&self) -> bool {
        self.controller.has_animation_finished()
    }

    pub fn controller_name(&self) -> &str {
        &self.controller.def.name
    }
}

pub type StateHandler = dyn Fn(&mut AnimationState<'_>) -> PlayState + Send + Sync;

/// Evento disparado por um keyframe de som, partícula ou instrução.
#[derive(Clone, Debug)]
pub struct KeyframeEvent {
    /// Entidade (0 fora de um renderizador de entidade).
    pub entity: u32,
    /// Posição da entidade no mundo.
    pub position: [f64; 3],
    pub controller: String,
    pub animation: String,
    pub tick: f64,
    pub data: EventData,
}

pub type EventHandler = dyn Fn(&KeyframeEvent) + Send + Sync;

/// Definição de um controlador (`new AnimationController<>(this, "name", ticks, handler)`).
#[derive(Clone)]
pub struct AnimationController {
    pub name: String,
    /// Ticks de mistura ao trocar de animação.
    pub transition: f64,
    handler: Arc<StateHandler>,
    triggers: HashMap<String, RawAnimation>,
    receive_triggered: bool,
    speed: f64,
    override_easing: Option<Easing>,
    on_event: Option<Arc<EventHandler>>,
    /// Só estes ossos (e os filhos deles); vazio = todos.
    bones: Vec<String>,
    fade_out: f64,
}

impl AnimationController {
    pub fn new(name: &str, transition_ticks: u32, handler: impl Fn(&mut AnimationState<'_>) -> PlayState + Send + Sync + 'static) -> Self {
        Self {
            name: name.into(),
            transition: f64::from(transition_ticks),
            handler: Arc::new(handler),
            triggers: HashMap::new(),
            receive_triggered: false,
            speed: 1.0,
            override_easing: None,
            on_event: None,
            bones: Vec::new(),
            fade_out: 0.0,
        }
    }

    /// Controlador que só toca animações disparadas (`trigger`), parado no resto do tempo.
    pub fn triggers_only(name: &str, transition_ticks: u32) -> Self {
        Self::new(name, transition_ticks, |_| PlayState::Stop)
    }

    /// `name` foi registrada com [`Self::triggerable`].
    pub fn has_trigger(&self, name: &str) -> bool {
        self.triggers.contains_key(name)
    }

    /// A disparada `name` fica valendo até ser parada (repete ou segura o último quadro).
    pub fn is_lasting(&self, name: &str) -> bool {
        self.triggers
            .get(name)
            .and_then(|raw| raw.stages.last())
            .is_some_and(|s| matches!(s.loop_type, Some(LoopType::Loop | LoopType::HoldOnLastFrame)))
    }

    /// 0.6.0: este controlador só mexe nestes ossos e nos filhos deles. O resto do corpo continua
    /// com os controladores de antes: soprar com a cabeça enquanto as pernas andam.
    pub fn only_bones(mut self, bones: &[&str]) -> Self {
        self.bones = bones.iter().map(|b| (*b).to_string()).collect();
        self
    }

    /// 0.6.0: ao parar, volta aos poucos (em ticks) para o que os controladores de baixo estão
    /// tocando, em vez de saltar. O padrão é 0, como no GeckoLib.
    pub fn fade_out(mut self, ticks: u32) -> Self {
        self.fade_out = f64::from(ticks);
        self
    }

    /// `triggerableAnim`: `name` pode ser disparada com `trigger`.
    pub fn triggerable(mut self, name: &str, raw: RawAnimation) -> Self {
        self.triggers.insert(name.into(), raw);
        self
    }

    /// `receiveTriggeredAnimations`: a função continua sendo chamada durante uma disparada
    /// e pode interrompê-la devolvendo `Stop`.
    pub fn receive_triggered_animations(mut self) -> Self {
        self.receive_triggered = true;
        self
    }

    /// `setAnimationSpeed`.
    pub fn speed(mut self, speed: f64) -> Self {
        self.speed = speed;
        self
    }

    /// `setOverrideEasingType`: uma curva para todos os keyframes deste controlador.
    pub fn override_easing(mut self, easing: Easing) -> Self {
        self.override_easing = Some(easing);
        self
    }

    /// Recebe os keyframes de som, partícula e instrução (`setSoundKeyframeHandler` etc.).
    /// Roda durante o desenho, sem `host`: guarde o que precisar e use num tick do cliente.
    pub fn on_keyframe(mut self, handler: impl Fn(&KeyframeEvent) + Send + Sync + 'static) -> Self {
        self.on_event = Some(Arc::new(handler));
        self
    }

    pub fn instance(&self) -> Controller {
        Controller::new(Arc::new(self.clone()))
    }
}

#[derive(Clone, Debug)]
struct Queued {
    animation: Arc<Animation>,
    loop_type: LoopType,
}

/// Valores de pose de um osso no começo de uma animação (`BoneSnapshot`).
#[derive(Clone, Copy, Debug)]
pub struct Snapshot {
    pub rot: [f64; 3],
    pub offset: [f64; 3],
    pub scale: [f64; 3],
    pub rot_in_progress: bool,
    pub pos_in_progress: bool,
    pub scale_in_progress: bool,
    pub rot_reset_tick: f64,
    pub pos_reset_tick: f64,
    pub scale_reset_tick: f64,
}

impl Snapshot {
    pub fn rest(rot: [f64; 3]) -> Self {
        Self {
            rot,
            offset: [0.0; 3],
            scale: [1.0; 3],
            rot_in_progress: false,
            pos_in_progress: false,
            scale_in_progress: false,
            rot_reset_tick: 0.0,
            pos_reset_tick: 0.0,
            scale_reset_tick: 0.0,
        }
    }
}

/// Saída de um controlador para um osso num quadro (o que as filas de pontos do Java entregam).
#[derive(Clone, Copy, Debug, Default)]
pub struct BoneOut {
    /// Graus, espaço GeckoLib, sem a rotação de repouso.
    pub rot: Option<[f64; 3]>,
    /// Pixels.
    pub pos: Option<[f64; 3]>,
    pub scale: Option<[f64; 3]>,
}

/// Contexto de um quadro, passado pelo animador.
pub(crate) struct Frame<'a> {
    pub model: &'a GeoModel,
    pub file: Option<&'a AnimationFile>,
    pub snapshots: &'a [Snapshot],
    pub rest: &'a [[f64; 3]],
    pub out: &'a mut [BoneOut],
    pub events: &'a mut Vec<KeyframeEvent>,
    pub entity_id: u32,
    pub position: [f64; 3],
}

/// Um controlador rodando para uma entidade.
pub struct Controller {
    def: Arc<AnimationController>,
    queue: VecDeque<Queued>,
    current: Option<Queued>,
    current_raw: Option<RawAnimation>,
    triggered: Option<RawAnimation>,
    pub(crate) is_just_starting: bool,
    needs_reload: bool,
    should_reset_tick: bool,
    just_stopped: bool,
    just_started_transition: bool,
    state: State,
    tick_offset: f64,
    last_poll_time: f64,
    executed: HashSet<usize>,
    /// Pose salva por osso (índice do modelo) quando a animação atual começou.
    saved: HashMap<usize, Snapshot>,
    missing_logged: bool,
    /// Os ossos de `only_bones` neste modelo, já com os filhos.
    mask: Option<Vec<bool>>,
    /// O que ele entregou por último, para o `fade_out`, e desde quando está parado.
    given: Vec<BoneOut>,
    stopped_at: Option<f64>,
}

impl Controller {
    fn new(def: Arc<AnimationController>) -> Self {
        Self {
            def,
            queue: VecDeque::new(),
            current: None,
            current_raw: None,
            triggered: None,
            is_just_starting: false,
            needs_reload: false,
            should_reset_tick: false,
            just_stopped: true,
            just_started_transition: false,
            state: State::Stopped,
            tick_offset: 0.0,
            last_poll_time: -1.0,
            executed: HashSet::new(),
            saved: HashMap::new(),
            missing_logged: false,
            mask: None,
            given: Vec::new(),
            stopped_at: None,
        }
    }

    pub fn name(&self) -> &str {
        &self.def.name
    }

    pub fn state(&self) -> State {
        self.state
    }

    pub fn current_animation(&self) -> Option<&str> {
        self.current.as_ref().map(|c| c.animation.name.as_str())
    }

    pub fn has_animation_finished(&self) -> bool {
        self.current_raw.is_some() && self.state == State::Stopped
    }

    /// `stop`.
    pub fn stop(&mut self) {
        self.state = State::Stopped;
    }

    /// `forceAnimationReset`.
    pub fn force_animation_reset(&mut self) {
        self.needs_reload = true;
        self.mask = None;
        self.given.clear();
    }

    /// O osso `name`, se este controlador pode mexer nele.
    fn bone(&self, model: &GeoModel, name: &str) -> Option<usize> {
        let i = model.bone(name)?;
        self.mask.as_ref().is_none_or(|m| m.get(i).copied().unwrap_or(false)).then_some(i)
    }

    /// Há uma animação disparada tocando ou esperando para tocar.
    pub fn is_triggered(&self) -> bool {
        self.triggered.is_some()
    }

    /// Para a disparada `name`, se for ela que está tocando.
    pub fn stop_trigger(&mut self, name: &str) -> bool {
        let is_it = self.triggered.is_some() && self.triggered.as_ref() == self.def.triggers.get(name);
        is_it && self.stop_triggered()
    }

    /// Guarda o que foi entregue neste quadro; parado, diz o que misturar e quanto já voltou (0 a 1).
    pub(crate) fn leaving(&mut self, out: &[BoneOut], seek: f64) -> Option<(&[BoneOut], f64)> {
        if self.def.fade_out <= 0.0 {
            return None;
        }
        if self.state != State::Stopped {
            self.stopped_at = None;
            self.given.clear();
            self.given.extend_from_slice(out);
            return None;
        }
        if self.given.is_empty() {
            return None;
        }
        let k = (seek - *self.stopped_at.get_or_insert(seek)) / self.def.fade_out;
        if !(0.0..1.0).contains(&k) {
            self.given.clear();
            return None;
        }
        Some((&self.given, k))
    }

    /// `tryTriggerAnimation`: falso se `name` não foi registrada com `triggerable`.
    pub fn try_trigger(&mut self, name: &str) -> bool {
        let Some(raw) = self.def.triggers.get(name).cloned() else { return false };
        self.triggered = Some(raw);
        if self.state == State::Stopped {
            self.state = State::Transitioning;
            self.should_reset_tick = true;
            self.just_started_transition = true;
        }
        true
    }

    /// `stopTriggeredAnimation`.
    pub fn stop_triggered(&mut self) -> bool {
        let Some(t) = self.triggered.take() else { return false };
        if self.current_raw.as_ref() == Some(&t) {
            self.current = None;
            self.current_raw = None;
        }
        self.needs_reload = true;
        true
    }

    fn set_animation(&mut self, raw: &RawAnimation, file: Option<&AnimationFile>) {
        if raw.stages.is_empty() {
            self.stop();
            return;
        }
        if !self.needs_reload && self.current_raw.as_ref() == Some(raw) {
            return;
        }
        let mut queue = VecDeque::with_capacity(raw.stages.len());
        for stage in &raw.stages {
            let animation = if stage.name == "internal.wait" {
                Some(Arc::new(Animation::wait(stage.wait)))
            } else {
                file.and_then(|f| f.get(&stage.name)).cloned()
            };
            match animation {
                Some(a) => {
                    let loop_type = stage.loop_type.unwrap_or(a.loop_type);
                    queue.push_back(Queued { animation: a, loop_type });
                }
                None => {
                    if !self.missing_logged {
                        self.missing_logged = true;
                        eprintln!("[geckolib] animação não encontrada: {} (controlador {})", stage.name, self.def.name);
                    }
                    self.stop();
                    return;
                }
            }
        }
        self.queue = queue;
        self.current_raw = Some(raw.clone());
        self.should_reset_tick = true;
        self.state = State::Transitioning;
        self.just_started_transition = true;
        self.needs_reload = false;
    }

    fn adjust_tick(&mut self, tick: f64) -> f64 {
        if !self.should_reset_tick {
            return self.def.speed * (tick - self.tick_offset).max(0.0);
        }
        if self.state != State::Stopped {
            self.tick_offset = tick;
        }
        self.should_reset_tick = false;
        0.0
    }

    fn handle_state(&mut self, st: &mut StateInput<'_>, file: Option<&AnimationFile>) -> PlayState {
        let handler = self.def.handler.clone();
        if let Some(trig) = self.triggered.clone() {
            if self.current_raw.as_ref() != Some(&trig) {
                self.current = None;
            }
            self.set_animation(&trig, file);
            if !self.has_animation_finished() && (!self.def.receive_triggered || self.call(&handler, st, file) == PlayState::Continue) {
                return PlayState::Continue;
            }
            self.triggered = None;
            self.needs_reload = true;
        }
        self.call(&handler, st, file)
    }

    fn call(&mut self, handler: &Arc<StateHandler>, st: &mut StateInput<'_>, file: Option<&AnimationFile>) -> PlayState {
        let mut state = AnimationState {
            tick: st.tick,
            partial_tick: st.partial_tick,
            limb_swing: st.limb_swing,
            limb_swing_amount: st.limb_swing_amount,
            head_pitch: st.head_pitch,
            net_head_yaw: st.net_head_yaw,
            entity: st.entity,
            entity_id: st.entity_id,
            vars: &mut *st.vars,
            controller: self,
            file,
        };
        handler(&mut state)
    }

    /// `AnimationController.process`.
    pub(crate) fn process(&mut self, f: &mut Frame<'_>, st: &mut StateInput<'_>, seek: f64) {
        if self.mask.is_none() && !self.def.bones.is_empty() {
            // os pais vêm sempre antes dos filhos
            let mut mask: Vec<bool> = Vec::with_capacity(f.model.bones.len());
            for b in &f.model.bones {
                mask.push(self.def.bones.contains(&b.name) || b.parent.is_some_and(|p| mask[p]));
            }
            self.mask = Some(mask);
        }
        let mut adjusted = self.adjust_tick(seek);
        if self.state == State::Transitioning && adjusted >= self.def.transition {
            self.should_reset_tick = true;
            self.state = State::Running;
            adjusted = self.adjust_tick(seek);
        }
        let play = self.handle_state(st, f.file);
        if play == PlayState::Stop || (self.current.is_none() && self.queue.is_empty()) {
            self.state = State::Stopped;
            self.just_stopped = true;
            return;
        }
        if self.just_started_transition && (self.should_reset_tick || self.just_stopped) {
            self.just_stopped = false;
            adjusted = self.adjust_tick(seek);
            if self.current.is_none() {
                self.state = State::Transitioning;
            }
        } else if self.current.is_none() {
            self.should_reset_tick = true;
            self.state = State::Transitioning;
            self.just_started_transition = true;
            self.needs_reload = false;
            adjusted = self.adjust_tick(seek);
        } else if self.state != State::Transitioning {
            self.state = State::Running;
        }

        if self.state == State::Running {
            self.process_current(f, st.vars, adjusted, seek);
        } else if self.state == State::Transitioning {
            if self.last_poll_time != seek && (adjusted == 0.0 || self.is_just_starting) {
                self.just_started_transition = false;
                self.last_poll_time = seek;
                self.current = self.queue.pop_front();
                self.executed.clear();
                let Some(cur) = &self.current else { return };
                // saveSnapshotsForAnimation: a pose de agora dos ossos que a animação mexe
                let saved = cur.animation.bones.iter().filter_map(|b| self.bone(f.model, &b.bone)).map(|i| (i, f.snapshots[i])).collect();
                self.saved = saved;
            }
            let Some(cur) = self.current.clone() else { return };
            st.vars.set("query.anim_time", 0.0);
            let len = self.def.transition;
            let ease = self.def.override_easing;
            for b in &cur.animation.bones {
                let Some(i) = self.bone(f.model, &b.bone) else { continue };
                let Some(snap) = self.saved.get(&i).copied() else { continue };
                let lerp = |from: f64, to: f64| -> f64 {
                    if adjusted >= len {
                        return to;
                    }
                    let t = adjusted / len;
                    let k = match ease {
                        Some(e) => super::animation::Point { keyframe: None, tick: adjusted, length: len, start: 0.0, end: 1.0 }
                            .value(Some(e), &mut Scope::new(), 1.0)
                            .clamp(f64::MIN, f64::MAX),
                        None => t,
                    };
                    from + (to - from) * k
                };
                let out = &mut f.out[i];
                if !b.rotation.is_empty() {
                    let first = first_values(&b.rotation, st.vars, true);
                    let rest = f.rest[i];
                    out.rot = Some([0, 1, 2].map(|a| lerp(snap.rot[a] - rest[a], first[a])));
                }
                if !b.position.is_empty() {
                    let first = first_values(&b.position, st.vars, false);
                    out.pos = Some([0, 1, 2].map(|a| lerp(snap.offset[a], first[a])));
                }
                if !b.scale.is_empty() {
                    let first = first_values(&b.scale, st.vars, false);
                    out.scale = Some([0, 1, 2].map(|a| lerp(snap.scale[a], first[a])));
                }
            }
        }
    }

    /// Dispara os eventos de `cur` com tick até `at` que ainda não dispararam nesta volta.
    fn fire_events(&mut self, f: &mut Frame<'_>, cur: &Queued, at: f64) {
        for (idx, ev) in cur.animation.events.iter().enumerate() {
            if at >= ev.tick && self.executed.insert(idx) {
                let event = KeyframeEvent {
                    entity: f.entity_id,
                    position: f.position,
                    controller: self.def.name.clone(),
                    animation: cur.animation.name.clone(),
                    tick: at,
                    data: ev.data.clone(),
                };
                if let Some(h) = &self.def.on_event {
                    h(&event);
                }
                f.events.push(event);
            }
        }
    }

    /// `processCurrentAnimation`.
    fn process_current(&mut self, f: &mut Frame<'_>, vars: &mut Scope, mut adjusted: f64, seek: f64) {
        let Some(cur) = self.current.clone() else { return };
        let mut cur = cur;
        if adjusted >= cur.animation.length {
            // Desvio do GeckoLib: ele volta ao começo (ou passa à próxima) antes de olhar os
            // eventos, e um keyframe no último quadro exato (ou pulado por um quadro lento) nunca
            // dispara. Aqui eles disparam antes.
            self.fire_events(f, &cur, cur.animation.length + self.def.transition);
            let again = match cur.loop_type {
                LoopType::Loop => true,
                LoopType::PlayOnce => false,
                LoopType::HoldOnLastFrame => {
                    self.state = State::Paused;
                    true
                }
            };
            if again {
                if self.state != State::Paused {
                    self.should_reset_tick = true;
                    adjusted = self.adjust_tick(seek);
                    self.executed.clear();
                }
            } else {
                self.executed.clear();
                if self.queue.is_empty() {
                    self.state = State::Stopped;
                    return;
                }
                self.state = State::Transitioning;
                self.should_reset_tick = true;
                adjusted = self.adjust_tick(seek);
                self.current = self.queue.pop_front();
                match &self.current {
                    Some(c) => cur = c.clone(),
                    None => return,
                }
            }
        }
        vars.set("query.anim_time", adjusted / 20.0);
        let ease = self.def.override_easing;
        for b in &cur.animation.bones {
            let Some(i) = self.bone(f.model, &b.bone) else { continue };
            let out = &mut f.out[i];
            if !b.rotation.is_empty() {
                out.rot = sample(&b.rotation, adjusted, vars, true, ease);
            }
            if !b.position.is_empty() {
                out.pos = sample(&b.position, adjusted, vars, false, ease);
            }
            if !b.scale.is_empty() {
                out.scale = sample(&b.scale, adjusted, vars, false, ease);
            }
        }
        // Eventos: o GeckoLib compara com o tempo somado à transição.
        self.fire_events(f, &cur, adjusted + self.def.transition);
        if self.def.transition == 0.0 && self.should_reset_tick && self.state == State::Transitioning {
            self.current = self.queue.pop_front();
        }
    }
}

/// Dados do quadro para a função do controlador.
pub(crate) struct StateInput<'a> {
    pub tick: f64,
    pub partial_tick: f32,
    pub limb_swing: f32,
    pub limb_swing_amount: f32,
    pub head_pitch: f32,
    pub net_head_yaw: f32,
    pub entity: Option<&'a mod_api::EntityRenderState>,
    pub entity_id: u32,
    pub vars: &'a mut Scope,
}

fn axis_sign(rotation: bool, axis: Axis) -> f64 {
    if rotation { axis.sign() } else { 1.0 }
}

fn sample(t: &Track, tick: f64, vars: &mut Scope, rotation: bool, ease: Option<Easing>) -> Option<[f64; 3]> {
    let mut v = [0.0; 3];
    for (slot, axis) in v.iter_mut().zip([Axis::X, Axis::Y, Axis::Z]) {
        let sign = axis_sign(rotation, axis);
        // eixo constante: o mesmo número que a busca + easing dariam, sem calcular
        if let Some(c) = t.constant(axis) {
            *slot = c * sign;
            continue;
        }
        let p = t.point(axis, tick, vars, sign)?;
        *slot = p.value(ease, vars, sign);
    }
    Some(v)
}

/// Valor inicial (o `start` do keyframe no tick 0) de cada eixo, já no espaço GeckoLib.
fn first_values(t: &Track, vars: &mut Scope, rotation: bool) -> [f64; 3] {
    let mut v = [0.0; 3];
    for (slot, axis) in v.iter_mut().zip([Axis::X, Axis::Y, Axis::Z]) {
        let sign = axis_sign(rotation, axis);
        *slot = t.point(axis, 0.0, vars, sign).map_or(0.0, |p| p.start);
    }
    v
}
