//! O estado de animação de uma coisa animada (uma entidade, um bloco): o `AnimationProcessor`
//! e o `AnimatableManager` do GeckoLib. Roda os controladores na ordem, aplica o que cada um
//! entrega aos ossos e devolve à pose de repouso, aos poucos, os ossos que nenhuma animação
//! mexeu neste quadro.

use super::animation::AnimationFile;
use super::controller::{AnimationController, BoneOut, Controller, Frame, KeyframeEvent, Snapshot, StateInput};
use super::geo::GeoModel;
use super::molang::{Scope, wrap_degrees};
use std::sync::Arc;

/// Pose de um osso: o que o desenho usa.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct BonePose {
    /// Graus, espaço GeckoLib, já com a rotação de repouso.
    pub rot: [f32; 3],
    /// Pixels (o X é espelhado no desenho, como o `translateMatrixToBone`).
    pub pos: [f32; 3],
    pub scale: [f32; 3],
    /// Não desenha os cubos deste osso.
    pub hidden: bool,
    /// Não desenha os filhos.
    pub hide_children: bool,
    /// Quanto a animação manda neste osso agora: 1 enquanto algum controlador o anima, caindo
    /// a 0 durante a volta à pose de repouso, e 0 parado nela. O animador do jogador usa para
    /// misturar com a pose do vanilla.
    pub weight: f32,
}

impl BonePose {
    pub fn rest(rot: [f32; 3]) -> Self {
        Self { rot, pos: [0.0; 3], scale: [1.0; 3], hidden: false, hide_children: false, weight: 0.0 }
    }
}

/// Pose do modelo inteiro, um [`BonePose`] por osso na ordem de [`GeoModel::bones`].
#[derive(Clone, Debug, Default, PartialEq)]
pub struct Pose {
    pub bones: Vec<BonePose>,
}

impl Pose {
    /// Pose de repouso do `.geo`.
    pub fn rest(model: &GeoModel) -> Self {
        Self { bones: model.bones.iter().map(|b| BonePose::rest(b.rotation)).collect() }
    }
}

impl Pose {
    /// A pose no meio do caminho entre `self` e `to` (0 a 1), girando pelo lado mais curto.
    pub fn mix(&self, to: &Pose, k: f32) -> Pose {
        if self.bones.len() != to.bones.len() || k >= 1.0 {
            return to.clone();
        }
        let line = |a: [f32; 3], b: [f32; 3]| [0, 1, 2].map(|i| a[i] + (b[i] - a[i]) * k);
        let bones = self.bones.iter().zip(&to.bones).map(|(a, b)| BonePose {
            rot: [0, 1, 2].map(|i| a.rot[i] + wrap_degrees(f64::from(b.rot[i] - a.rot[i])) as f32 * k),
            pos: line(a.pos, b.pos),
            scale: line(a.scale, b.scale),
            ..*b
        });
        Pose { bones: bones.collect() }
    }
}

/// Acesso aos ossos por nome, para mexer na pose depois da animação (`setCustomAnimations`).
pub struct PoseEditor<'a> {
    pub model: &'a GeoModel,
    pub pose: &'a mut Pose,
}

impl PoseEditor<'_> {
    pub fn bone(&mut self, name: &str) -> Option<&mut BonePose> {
        let i = self.model.bone(name)?;
        self.pose.bones.get_mut(i)
    }

    /// Rotação de repouso do osso no `.geo` (graus, espaço GeckoLib).
    pub fn rest_rotation(&self, name: &str) -> Option<[f32; 3]> {
        self.model.bone(name).map(|i| self.model.bones[i].rotation)
    }
}

/// Dados do quadro para o animador.
#[derive(Clone, Copy, Debug, Default)]
pub struct FrameInput<'a> {
    /// Ticks desde que a coisa existe, com a fração do quadro (`age` da entidade).
    pub tick: f64,
    pub partial_tick: f32,
    pub limb_swing: f32,
    pub limb_swing_amount: f32,
    pub head_pitch: f32,
    pub net_head_yaw: f32,
    pub entity: Option<&'a mod_api::EntityRenderState>,
    pub entity_id: u32,
    pub position: [f64; 3],
}

pub struct Animator {
    pub controllers: Vec<Controller>,
    /// Variáveis Molang desta coisa (`query.*` são escritas a cada quadro).
    pub vars: Scope,
    /// Ticks para voltar à pose de repouso (`getBoneResetTime`, 5 no GeckoLib).
    pub bone_reset_time: f64,
    model_ptr: usize,
    snapshots: Vec<Snapshot>,
    rest: Vec<[f64; 3]>,
    pose: Pose,
    out: Vec<BoneOut>,
    first_tick: bool,
    events: Vec<KeyframeEvent>,
}

impl Animator {
    pub fn new(controllers: &[AnimationController]) -> Self {
        Self {
            controllers: controllers.iter().map(AnimationController::instance).collect(),
            vars: Scope::new(),
            bone_reset_time: 5.0,
            model_ptr: 0,
            snapshots: Vec::new(),
            rest: Vec::new(),
            pose: Pose::default(),
            out: Vec::new(),
            first_tick: true,
            events: Vec::new(),
        }
    }

    pub fn controller(&mut self, name: &str) -> Option<&mut Controller> {
        self.controllers.iter_mut().find(|c| c.name() == name)
    }

    /// Dispara uma animação registrada com `triggerable`. `controller: None` tenta em todos.
    pub fn trigger(&mut self, controller: Option<&str>, animation: &str) -> bool {
        let mut ok = false;
        for c in &mut self.controllers {
            if controller.is_none_or(|n| n == c.name()) {
                ok |= c.try_trigger(animation);
            }
        }
        ok
    }

    /// Para as animações disparadas. `controller: None` para em todos.
    pub fn stop_triggered(&mut self, controller: Option<&str>) -> bool {
        let mut ok = false;
        for c in &mut self.controllers {
            if controller.is_none_or(|n| n == c.name()) {
                ok |= c.stop_triggered();
            }
        }
        ok
    }

    /// Para a disparada `animation` onde ela estiver tocando; as outras continuam.
    pub fn stop_trigger(&mut self, animation: &str) -> bool {
        let mut ok = false;
        for c in &mut self.controllers {
            ok |= c.stop_trigger(animation);
        }
        ok
    }

    /// Alguma animação disparada está tocando ou esperando para tocar.
    pub fn is_triggered(&self) -> bool {
        self.controllers.iter().any(Controller::is_triggered)
    }

    /// A animação `name` está tocando em algum controlador.
    pub fn is_playing(&self, name: &str) -> bool {
        self.controllers.iter().any(|c| c.state() != super::controller::State::Stopped && c.current_animation() == Some(name))
    }

    pub fn pose(&self) -> &Pose {
        &self.pose
    }

    /// Eventos de keyframe disparados no último [`Self::update`].
    pub fn take_events(&mut self) -> Vec<KeyframeEvent> {
        std::mem::take(&mut self.events)
    }

    fn bind(&mut self, model: &Arc<GeoModel>) {
        let ptr = Arc::as_ptr(model) as usize;
        if ptr == self.model_ptr {
            return;
        }
        // modelo novo (ou recarregado com F3+T): ossos podem ter mudado
        self.model_ptr = ptr;
        self.rest = model.bones.iter().map(|b| b.rotation.map(f64::from)).collect();
        self.snapshots = self.rest.iter().map(|r| Snapshot::rest(*r)).collect();
        self.pose = Pose::rest(model);
        self.out = vec![BoneOut::default(); model.bones.len()];
        for c in &mut self.controllers {
            c.force_animation_reset();
        }
    }

    /// `AnimationProcessor.tickAnimation`: calcula a pose deste quadro.
    pub fn update(&mut self, model: &Arc<GeoModel>, file: Option<&AnimationFile>, input: FrameInput<'_>) -> &Pose {
        self.bind(model);
        let seek = input.tick;
        self.vars.set("query.anim_time", 0.0);
        self.vars.clear_temps();
        let n = model.bones.len();
        let mut changed = vec![[false; 3]; n];
        for i in 0..self.controllers.len() {
            self.out.iter_mut().for_each(|o| *o = BoneOut::default());
            let mut st = StateInput {
                tick: input.tick,
                partial_tick: input.partial_tick,
                limb_swing: input.limb_swing,
                limb_swing_amount: input.limb_swing_amount,
                head_pitch: input.head_pitch,
                net_head_yaw: input.net_head_yaw,
                entity: input.entity,
                entity_id: input.entity_id,
                vars: &mut self.vars,
            };
            let mut frame = Frame {
                model,
                file,
                snapshots: &self.snapshots,
                rest: &self.rest,
                out: &mut self.out,
                events: &mut self.events,
                entity_id: input.entity_id,
                position: input.position,
            };
            let c = &mut self.controllers[i];
            c.is_just_starting = self.first_tick;
            c.process(&mut frame, &mut st, seek);
            for b in 0..n {
                let o = self.out[b];
                let (pose, snap, rest) = (&mut self.pose.bones[b], &mut self.snapshots[b], self.rest[b]);
                if let Some(r) = o.rot {
                    let v = [0, 1, 2].map(|a| r[a] + rest[a]);
                    pose.rot = v.map(|x| x as f32);
                    snap.rot = v;
                    snap.rot_in_progress = true;
                    changed[b][0] = true;
                }
                if let Some(p) = o.pos {
                    pose.pos = p.map(|x| x as f32);
                    snap.offset = p;
                    snap.pos_in_progress = true;
                    changed[b][1] = true;
                }
                if let Some(s) = o.scale {
                    pose.scale = s.map(|x| x as f32);
                    snap.scale = s;
                    snap.scale_in_progress = true;
                    changed[b][2] = true;
                }
            }
            // `fade_out`: ele parou agora há pouco, e estes ossos já estão com o que os de baixo
            // tocam (os que ninguém toca voltam ao repouso mais adiante, como sempre)
            if let Some((given, k)) = self.controllers[i].leaving(&self.out, seek) {
                for (b, o) in given.iter().enumerate() {
                    let (pose, snap, rest) = (&mut self.pose.bones[b], &mut self.snapshots[b], self.rest[b]);
                    if let Some(r) = o.rot && changed[b][0] {
                        snap.rot = [0, 1, 2].map(|a| r[a] + rest[a] + wrap_degrees(snap.rot[a] - r[a] - rest[a]) * k);
                        pose.rot = snap.rot.map(|x| x as f32);
                    }
                    if let Some(p) = o.pos && changed[b][1] {
                        snap.offset = [0, 1, 2].map(|a| p[a] + (snap.offset[a] - p[a]) * k);
                        pose.pos = snap.offset.map(|x| x as f32);
                    }
                    if let Some(s) = o.scale && changed[b][2] {
                        snap.scale = [0, 1, 2].map(|a| s[a] + (snap.scale[a] - s[a]) * k);
                        pose.scale = snap.scale.map(|x| x as f32);
                    }
                }
            }
        }
        for b in 0..n {
            if changed[b].iter().any(|&c| c) {
                self.pose.bones[b].weight = 1.0;
            }
        }
        // Volta à pose de repouso dos ossos que ninguém animou neste quadro.
        let reset = self.bone_reset_time;
        let pct_of = |since: f64| if reset == 0.0 { 1.0 } else { ((seek - since) / reset).min(1.0) };
        for b in 0..n {
            let rest = self.rest[b];
            let (pose, snap) = (&mut self.pose.bones[b], &mut self.snapshots[b]);
            if !changed[b][0] {
                if snap.rot_in_progress {
                    snap.rot_in_progress = false;
                    snap.rot_reset_tick = seek;
                }
                let mut pct = pct_of(snap.rot_reset_tick);
                let mut last = snap.rot;
                if pct == 0.0 {
                    for a in 0..3 {
                        if last[a] != rest[a] && completed_turn(last[a]) {
                            last[a] = rest[a];
                            pct = 1.0;
                        }
                    }
                }
                let v = [0, 1, 2].map(|a| last[a] + (rest[a] - last[a]) * pct);
                pose.rot = v.map(|x| x as f32);
                if pct >= 1.0 {
                    snap.rot = v;
                }
            }
            if !changed[b][1] {
                if snap.pos_in_progress {
                    snap.pos_in_progress = false;
                    snap.pos_reset_tick = seek;
                }
                let pct = pct_of(snap.pos_reset_tick);
                let v = snap.offset.map(|x| x * (1.0 - pct));
                pose.pos = v.map(|x| x as f32);
                if pct >= 1.0 {
                    snap.offset = v;
                }
            }
            if !changed[b].iter().any(|&c| c) {
                let since = snap.rot_reset_tick.max(snap.pos_reset_tick).max(snap.scale_reset_tick);
                // nunca sobe sozinho: um osso nunca animado fica em 0
                pose.weight = pose.weight.min((1.0 - pct_of(since)).clamp(0.0, 1.0) as f32);
            }
            if !changed[b][2] {
                if snap.scale_in_progress {
                    snap.scale_in_progress = false;
                    snap.scale_reset_tick = seek;
                }
                let pct = pct_of(snap.scale_reset_tick);
                let v = snap.scale.map(|x| x + (1.0 - x) * pct);
                pose.scale = v.map(|x| x as f32);
                if pct >= 1.0 {
                    snap.scale = v;
                }
            }
        }
        self.first_tick = false;
        &self.pose
    }

    /// Pose atual com acesso por nome, para ajustes depois de [`Self::update`].
    pub fn edit<'a>(&'a mut self, model: &'a GeoModel) -> PoseEditor<'a> {
        PoseEditor { model, pose: &mut self.pose }
    }
}

/// `isSuspectedCompletedRotation`: a rotação parou numa volta inteira (em graus aqui).
fn completed_turn(deg: f64) -> bool {
    let turns = (deg / 360.0).abs() as f32;
    let partial = 1.0 - (turns - turns.trunc());
    partial == 1.0 || partial < 0.026 * turns
}

#[cfg(test)]
mod tests {
    use super::super::controller::RawAnimation;
    use super::*;

    const GEO: &str = r#"{"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":"geometry.t",
        "texture_width":16,"texture_height":16},"bones":[{"name":"body","pivot":[0,0,0]},
        {"name":"neck","parent":"body","pivot":[0,0,0]},{"name":"head","parent":"neck","pivot":[0,0,0]}]}]}"#;
    const ANIM: &str = r#"{"format_version":"1.8.0","animations":{
        "walk":{"loop":true,"animation_length":1,"bones":{"body":{"rotation":[0,0,10]},"head":{"rotation":[0,0,10]}}},
        "breath":{"loop":true,"animation_length":1,"bones":{"body":{"rotation":[0,0,50]},"head":{"rotation":[0,0,50]}}}}}"#;

    fn run(a: &mut Animator, m: &Arc<GeoModel>, f: &AnimationFile, ticks: std::ops::Range<u32>) -> [f32; 2] {
        for t in ticks {
            a.update(m, Some(f), FrameInput { tick: f64::from(t), ..FrameInput::default() });
        }
        [a.pose().bones[0].rot[2], a.pose().bones[2].rot[2]]
    }

    #[test]
    fn gatilho_so_na_cabeca_e_saida_suave() {
        let m = Arc::new(super::super::geo::parse(GEO).unwrap());
        let f = super::super::animation::parse(ANIM).unwrap();
        let mut a = Animator::new(&[
            AnimationController::new("base", 0, |s| s.loop_anim("walk")),
            AnimationController::triggers_only("breath", 4)
                .only_bones(&["neck"])
                .fade_out(4)
                .triggerable("breath", RawAnimation::looping("breath")),
        ]);
        assert_eq!(run(&mut a, &m, &f, 0..10), [10.0, 10.0]);
        assert!(a.trigger(None, "breath"));
        assert_eq!(run(&mut a, &m, &f, 10..30), [10.0, 50.0]);
        assert!(a.is_playing("breath") && !a.stop_trigger("walk") && a.stop_trigger("breath"));
        let half = run(&mut a, &m, &f, 30..33);
        assert_eq!(half[0], 10.0);
        assert!((half[1] - 30.0).abs() < 0.01, "{half:?}");
        assert_eq!(run(&mut a, &m, &f, 33..40), [10.0, 10.0]);
        assert!(!a.is_playing("breath"));
    }

    #[test]
    fn a_mistura_gira_pelo_lado_curto() {
        let pose = |r: f32| Pose { bones: vec![BonePose::rest([r, 0.0, 0.0])] };
        assert_eq!(pose(170.0).mix(&pose(-170.0), 0.5).bones[0].rot[0], 180.0);
        assert_eq!(pose(0.0).mix(&pose(10.0), 1.0), pose(10.0));
    }
}
