//! Movimento do corpo calculado na hora (0.6.0), por cima das animações: ossos que olham juntos
//! ([`Aim`]), caudas que se atrasam nas curvas ([`Trail`]) e o corpo que se inclina ([`Lean`]).
//! Tudo soma à pose da animação, então nenhuma delas precisa saber disso.
//!
//! ```ignore
//! GeoEntityRenderer::defaulted("mymod", "dragon")
//!     .aim(Aim::new(&["neck1", "neck2", "head"]).limits(60.0, 40.0))
//!     .trail(Trail::new(&["tail1", "tail2", "tail3"]).delay(8.0).max_angle(50.0))
//!     .lean(Lean::new("body").roll(20.0).pitch(25.0).during(&["animation.dragon.fly"]))
//! ```

use super::animator::PoseEditor;
use super::molang::wrap_degrees;

/// Vários ossos (pescoço e cabeça) dividem o giro de olhar para onde a entidade olha.
#[derive(Clone, Debug)]
pub struct Aim {
    bones: Vec<String>,
    max_yaw: f32,
    max_pitch: f32,
}

impl Aim {
    pub fn new(bones: &[&str]) -> Self {
        Self { bones: owned(bones), max_yaw: 75.0, max_pitch: 60.0 }
    }

    /// O máximo que os ossos giram, somados: para os lados e para cima ou para baixo, em graus.
    pub fn limits(mut self, yaw: f32, pitch: f32) -> Self {
        (self.max_yaw, self.max_pitch) = (yaw.abs(), pitch.abs());
        self
    }
}

/// Uma corrente de ossos (cauda, pescoço, capa) que demora a acompanhar o giro do corpo.
#[derive(Clone, Debug)]
pub struct Trail {
    bones: Vec<String>,
    strength: f32,
    delay: f32,
    max_angle: f32,
}

impl Trail {
    pub fn new(bones: &[&str]) -> Self {
        Self { bones: owned(bones), strength: 1.0, delay: 8.0, max_angle: 60.0 }
    }

    /// Quanto do giro do corpo fica para trás (1 = tudo; negativo adianta em vez de atrasar).
    pub fn strength(mut self, strength: f32) -> Self {
        self.strength = strength;
        self
    }

    /// Ticks que leva para alcançar o corpo (em cada `delay`, sobra cerca de um terço).
    pub fn delay(mut self, ticks: f32) -> Self {
        self.delay = ticks.max(0.01);
        self
    }

    /// O máximo que a corrente inteira dobra, em graus.
    pub fn max_angle(mut self, degrees: f32) -> Self {
        self.max_angle = degrees.abs();
        self
    }
}

/// O osso do corpo tomba para dentro da curva e aponta para cima ou para baixo ao subir e descer.
#[derive(Clone, Debug)]
pub struct Lean {
    bone: String,
    roll: f32,
    pitch: f32,
    during: Vec<String>,
}

impl Lean {
    pub fn new(bone: &str) -> Self {
        Self { bone: bone.into(), roll: 20.0, pitch: 20.0, during: Vec::new() }
    }

    /// O máximo que tomba para o lado numa curva, em graus.
    pub fn roll(mut self, degrees: f32) -> Self {
        self.roll = degrees.abs();
        self
    }

    /// O máximo que aponta para cima ou para baixo, em graus.
    pub fn pitch(mut self, degrees: f32) -> Self {
        self.pitch = degrees.abs();
        self
    }

    /// Só enquanto uma destas animações toca (pelo nome no arquivo). Vazio = sempre.
    pub fn during(mut self, animations: &[&str]) -> Self {
        self.during = owned(animations);
        self
    }

    pub(crate) fn active(&self, playing: impl Fn(&str) -> bool) -> bool {
        self.during.is_empty() || self.during.iter().any(|a| playing(a))
    }
}

fn owned(names: &[&str]) -> Vec<String> {
    names.iter().map(|n| (*n).to_string()).collect()
}

/// O que o renderizador faz com o corpo.
#[derive(Clone, Debug, Default)]
pub(crate) struct Body {
    pub aim: Option<Aim>,
    pub trails: Vec<Trail>,
    pub lean: Option<Lean>,
}

/// O quadro de agora, visto pelo corpo.
#[derive(Clone, Copy, Debug)]
pub(crate) struct Motion {
    pub tick: f64,
    pub body_yaw: f32,
    pub position: [f64; 3],
    pub head_pitch: f32,
    pub net_head_yaw: f32,
    /// O [`Lean`] vale agora.
    pub leaning: bool,
}

/// O que cada entidade lembra entre um quadro e outro.
#[derive(Clone, Debug, Default)]
pub(crate) struct BodyState {
    last: Option<(f64, f32, [f64; 3])>,
    /// Quanto cada corrente está atrasada: para os lados e para cima ou para baixo.
    trails: Vec<[f32; 2]>,
    roll: f32,
    pitch: f32,
}

/// Ticks para a inclinação chegar perto do valor pedido.
const LEAN_TICKS: f32 = 6.0;
/// Giro do corpo, em graus por tick, que dá a inclinação máxima.
const FULL_TURN: f32 = 4.0;

impl Body {
    pub(crate) fn is_empty(&self) -> bool {
        self.aim.is_none() && self.trails.is_empty() && self.lean.is_none()
    }

    pub(crate) fn apply(&self, state: &mut BodyState, m: Motion, pose: &mut PoseEditor<'_>) {
        self.step(state, m);
        if let Some(l) = &self.lean
            && let Some(b) = pose.bone(&l.bone)
        {
            b.rot[0] += state.pitch;
            b.rot[2] += state.roll;
        }
        for (t, lag) in self.trails.iter().zip(&state.trails) {
            add(pose, &t.bones, lag[1], lag[0]);
        }
        if let Some(a) = &self.aim {
            // no espaço do modelo, olhar para a direita e para baixo são giros negativos
            add(pose, &a.bones, -m.head_pitch.clamp(-a.max_pitch, a.max_pitch), -m.net_head_yaw.clamp(-a.max_yaw, a.max_yaw));
        }
    }

    fn step(&self, state: &mut BodyState, m: Motion) {
        state.trails.resize(self.trails.len(), [0.0; 2]);
        let before = state.last.replace((m.tick, m.body_yaw, m.position));
        let Some((tick, yaw, at)) = before else { return };
        let dt = (m.tick - tick) as f32;
        let moved = [0, 1, 2].map(|i| (m.position[i] - at[i]) as f32);
        // ficou sem ser desenhada, ou foi teleportada: recomeça sem tranco
        if !(0.0..=20.0).contains(&dt) || moved.iter().map(|d| d * d).sum::<f32>() > 256.0 {
            *state = BodyState { last: state.last, trails: vec![[0.0; 2]; self.trails.len()], ..BodyState::default() };
            return;
        }
        if dt < 1.0e-4 {
            return;
        }
        let turned = wrap_degrees(f64::from(m.body_yaw - yaw)) as f32;
        let mut tipped = 0.0;
        if let Some(l) = &self.lean {
            let (mut roll, mut pitch) = (0.0, 0.0);
            if m.leaning {
                roll = -(turned / dt / FULL_TURN).clamp(-1.0, 1.0) * l.roll;
                let flat = moved[0].hypot(moved[2]);
                // parado no ar, qualquer subidinha seria um ângulo enorme: só conta com velocidade
                let speed = (flat.hypot(moved[1]) / dt / 0.2).min(1.0);
                pitch = moved[1].atan2(flat).to_degrees().clamp(-l.pitch, l.pitch) * speed;
            }
            let k = 1.0 - (-dt / LEAN_TICKS).exp();
            state.roll += (roll - state.roll) * k;
            let old = state.pitch;
            state.pitch += (pitch - state.pitch) * k;
            tipped = state.pitch - old;
        }
        for (t, lag) in self.trails.iter().zip(&mut state.trails) {
            let fade = (-dt / t.delay).exp();
            // o giro do quadro entra e já perde o que passou: o resultado não depende dos FPS
            let gain = t.strength * t.delay / dt * (1.0 - fade);
            for (v, d) in lag.iter_mut().zip([turned, -tipped]) {
                *v = (*v * fade + d * gain).clamp(-t.max_angle, t.max_angle);
            }
        }
    }
}

/// Divide o giro entre os ossos que existem.
fn add(pose: &mut PoseEditor<'_>, bones: &[String], x: f32, y: f32) {
    let n = bones.iter().filter(|b| pose.model.bone(b).is_some()).count().max(1) as f32;
    for name in bones {
        if let Some(b) = pose.bone(name) {
            b.rot[0] += x / n;
            b.rot[1] += y / n;
        }
    }
}

#[cfg(test)]
mod tests {
    use super::super::animator::Pose;
    use super::super::geo::GeoModel;
    use super::*;

    fn motion(tick: f64, body_yaw: f32) -> Motion {
        Motion { tick, body_yaw, position: [0.0; 3], head_pitch: 0.0, net_head_yaw: 0.0, leaning: true }
    }

    fn turning(fps_step: f64) -> f32 {
        let body = Body { trails: vec![Trail::new(&["a"]).delay(8.0)], ..Body::default() };
        let mut st = BodyState::default();
        let mut t = 0.0;
        while t <= 40.0 {
            body.step(&mut st, motion(t, (t * 4.0) as f32));
            t += fps_step;
        }
        st.trails[0][0]
    }

    #[test]
    fn a_cauda_atrasa_igual_em_qualquer_fps() {
        let (slow, fast) = (turning(1.0), turning(0.125));
        assert!((slow - fast).abs() < 0.2, "{slow} {fast}");
        assert!((fast - 32.0).abs() < 1.0, "{fast}"); // 4 graus por tick x 8 ticks
    }

    #[test]
    fn a_volta_de_180_graus_nao_da_tranco() {
        let body = Body { trails: vec![Trail::new(&["a"])], ..Body::default() };
        let mut st = BodyState::default();
        body.step(&mut st, motion(0.0, 179.0));
        body.step(&mut st, motion(1.0, -179.0));
        assert!(st.trails[0][0] > 0.0 && st.trails[0][0] < 2.1);
    }

    #[test]
    fn o_olhar_se_divide_e_respeita_o_limite() {
        let model = GeoModel::rig(&["n1", "n2"]);
        let mut pose = Pose::rest(&model);
        let body = Body { aim: Some(Aim::new(&["n1", "n2", "falta"]).limits(60.0, 40.0)), ..Body::default() };
        let m = Motion { net_head_yaw: 90.0, head_pitch: -20.0, ..motion(0.0, 0.0) };
        body.apply(&mut BodyState::default(), m, &mut PoseEditor { model: &model, pose: &mut pose });
        assert_eq!(pose.bones[0].rot, [10.0, -30.0, 0.0]);
        assert_eq!(pose.bones[1].rot, pose.bones[0].rot);
    }

    #[test]
    fn inclina_para_dentro_da_curva_e_para_cima_ao_subir() {
        let body = Body { lean: Some(Lean::new("a").roll(20.0).pitch(30.0)), ..Body::default() };
        let mut st = BodyState::default();
        for i in 0..60 {
            let t = f64::from(i);
            body.step(&mut st, Motion { position: [t * 0.5, t * 0.5, 0.0], ..motion(t, i as f32 * 8.0) });
        }
        assert!((st.roll + 20.0).abs() < 0.1 && (st.pitch - 30.0).abs() < 0.1, "{st:?}");
        body.step(&mut st, Motion { position: [900.0, 0.0, 0.0], ..motion(60.0, 0.0) });
        assert_eq!((st.roll, st.pitch), (0.0, 0.0));
    }
}
