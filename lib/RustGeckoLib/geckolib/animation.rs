//! Animações `.animation.json` (o `BakedAnimationsAdapter` do GeckoLib) e as curvas de
//! `EasingType`. Tempos em ticks (segundos × 20), como no GeckoLib.
//!
//! Valores guardados como estão no arquivo (graus, pixels, escala); a troca de sinal das
//! rotações X e Y para o espaço GeckoLib acontece ao amostrar ([`Axis::sign`]).

use super::json::{self, Json};
use super::molang::{self, Expr, Scope};
use std::collections::HashMap;
use std::sync::Arc;

/// Valor de keyframe: número fixo ou expressão Molang.
#[derive(Clone, Debug)]
pub enum Val {
    Const(f64),
    Expr(Arc<Expr>),
}

impl Val {
    pub fn get(&self, scope: &mut Scope) -> f64 {
        match self {
            Val::Const(v) => *v,
            Val::Expr(e) => e.eval(scope),
        }
    }

    fn from_json(j: &Json) -> Result<Val, String> {
        match j {
            Json::Num(n) => Ok(Val::Const(*n)),
            Json::Str(s) => {
                let e = molang::parse(s).map_err(|e| format!("Molang '{s}': {e}"))?;
                Ok(match e {
                    Expr::Num(n) => Val::Const(n),
                    other => Val::Expr(Arc::new(other)),
                })
            }
            Json::Bool(b) => Ok(Val::Const(f64::from(u8::from(*b)))),
            _ => Ok(Val::Const(0.0)),
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Axis {
    X,
    Y,
    Z,
}

impl Axis {
    /// Rotação Bedrock → espaço GeckoLib: X e Y trocam de sinal.
    pub fn sign(self) -> f64 {
        if self == Axis::Z { 1.0 } else { -1.0 }
    }
}

// ------------------------------------------------------------------ easing

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Curve {
    Linear,
    Step,
    Sine,
    Quad,
    Cubic,
    Quart,
    Quint,
    Expo,
    Circ,
    Back,
    Elastic,
    Bounce,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Easing {
    In(Curve),
    Out(Curve),
    InOut(Curve),
    CatmullRom,
}

impl Easing {
    pub const LINEAR: Easing = Easing::In(Curve::Linear);

    /// Nomes do `EasingType` do GeckoLib (`linear`, `easeInOutSine`, `catmullrom`...).
    pub fn from_name(name: &str) -> Easing {
        let n = name.to_ascii_lowercase();
        if n == "catmullrom" {
            return Easing::CatmullRom;
        }
        if n == "step" {
            return Easing::In(Curve::Step);
        }
        let (kind, rest): (fn(Curve) -> Easing, &str) = if let Some(r) = n.strip_prefix("easeinout") {
            (Easing::InOut, r)
        } else if let Some(r) = n.strip_prefix("easein") {
            (Easing::In, r)
        } else if let Some(r) = n.strip_prefix("easeout") {
            (Easing::Out, r)
        } else {
            return Easing::LINEAR;
        };
        let curve = match rest {
            "sine" => Curve::Sine,
            "quad" => Curve::Quad,
            "cubic" => Curve::Cubic,
            "quart" => Curve::Quart,
            "quint" => Curve::Quint,
            "expo" => Curve::Expo,
            "circ" => Curve::Circ,
            "back" => Curve::Back,
            "elastic" => Curve::Elastic,
            "bounce" => Curve::Bounce,
            _ => return Easing::LINEAR,
        };
        kind(curve)
    }

    pub(crate) fn transform(self, arg: Option<f64>, t: f64) -> f64 {
        match self {
            Easing::In(c) => curve(c, arg, t),
            Easing::Out(c) => 1.0 - curve(c, arg, 1.0 - t),
            Easing::InOut(c) => {
                if t < 0.5 {
                    curve(c, arg, t * 2.0) / 2.0
                } else {
                    1.0 - curve(c, arg, (1.0 - t) * 2.0) / 2.0
                }
            }
            Easing::CatmullRom => {
                // sem os pontos vizinhos: o `easeInOut(catmullRom)` do GeckoLib
                let f = |n: f64| {
                    0.5 * (2.0 * (n + 1.0) + 2.0 + (2.0 * n - 5.0 * (n + 1.0) + 4.0 * (n + 2.0) - (n + 3.0))
                        + (3.0 * (n + 1.0) - n - 3.0 * (n + 2.0) + (n + 3.0)))
                };
                if t < 0.5 { f(t * 2.0) / 2.0 } else { 1.0 - f((1.0 - t) * 2.0) / 2.0 }
            }
        }
    }
}

fn curve(c: Curve, arg: Option<f64>, t: f64) -> f64 {
    use std::f64::consts::PI;
    match c {
        Curve::Linear => t,
        Curve::Step => {
            let steps = arg.unwrap_or(2.0).max(2.0) as i64;
            if t < 0.0 {
                return 0.0;
            }
            let len = 1.0 / steps as f64;
            let last = (steps - 1) as f64 * len;
            if t > last { last } else { (t / len).floor().min((steps - 1) as f64) * len }
        }
        Curve::Sine => 1.0 - (t * PI / 2.0).cos(),
        Curve::Quad => t * t,
        Curve::Cubic => t * t * t,
        Curve::Quart => t.powi(4),
        Curve::Quint => t.powi(5),
        Curve::Expo => 2f64.powf(10.0 * (t - 1.0)),
        Curve::Circ => 1.0 - (1.0 - t * t).sqrt(),
        Curve::Back => {
            let n = arg.map_or(1.70158, |n| n * 1.70158);
            t * t * ((n + 1.0) * t - n)
        }
        Curve::Elastic => {
            let n = arg.unwrap_or(1.0);
            1.0 - (t * PI / 2.0).cos().powi(3) * (t * n * PI).cos()
        }
        Curve::Bounce => {
            let n = arg.unwrap_or(0.5);
            let one = 7.5625 * t * t;
            let two = 30.25 * n * (t - 0.545_454_56).powi(2) + 1.0 - n;
            let three = 121.0 * n * n * (t - 0.818_181_8).powi(2) + 1.0 - n * n;
            let four = 484.0 * n * n * n * (t - 0.954_545_44).powi(2) + 1.0 - n * n * n;
            one.min(two).min(three.min(four))
        }
    }
}

/// Catmull-Rom entre `p1` e `p2` (`CatmullRomEasing.getPointOnSpline`).
fn spline(d: f64, p0: f64, p1: f64, p2: f64, p3: f64) -> f64 {
    0.5 * (2.0 * p1 + (p2 - p0) * d + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * d * d + (3.0 * p1 - p0 - 3.0 * p2 + p3) * d * d * d)
}

// ------------------------------------------------------------------ keyframes

#[derive(Clone, Debug)]
pub struct Keyframe {
    /// Duração em ticks, do keyframe anterior até este.
    pub length: f64,
    pub start: Val,
    pub end: Val,
    pub easing: Easing,
    pub args: Vec<Val>,
}

/// Um ponto da animação num instante (`AnimationPoint`): de `start` a `end` em `length` ticks.
#[derive(Clone, Copy, Debug)]
pub struct Point<'a> {
    pub keyframe: Option<&'a Keyframe>,
    pub tick: f64,
    pub length: f64,
    pub start: f64,
    pub end: f64,
}

impl Point<'_> {
    /// `EasingType.lerpWithOverride`.
    pub fn value(&self, override_easing: Option<Easing>, scope: &mut Scope, sign: f64) -> f64 {
        if self.tick >= self.length {
            return self.end;
        }
        let easing = override_easing.or(self.keyframe.map(|k| k.easing)).unwrap_or(Easing::LINEAR);
        let t = self.tick / self.length;
        if easing == Easing::CatmullRom
            && let Some(k) = self.keyframe
            && k.args.len() >= 2
        {
            return spline(t, k.args[0].get(scope) * sign, self.start, self.end, k.args[1].get(scope) * sign);
        }
        let arg = self.keyframe.and_then(|k| k.args.first()).map(|a| a.get(scope));
        let f = easing.transform(arg, t);
        self.start + (self.end - self.start) * f
    }
}

#[derive(Clone, Debug, Default)]
pub struct Track {
    pub x: Vec<Keyframe>,
    pub y: Vec<Keyframe>,
    pub z: Vec<Keyframe>,
    /// Fim de cada keyframe (soma das durações, na mesma ordem de soma da busca antiga), por
    /// eixo: a busca do keyframe vira binária. Vazio = busca linear (trilha montada à mão ou
    /// com duração negativa).
    ends: [Vec<f64>; 3],
    /// Eixo que vale sempre o mesmo número (todos os keyframes constantes e iguais, sem
    /// Catmull-Rom): a amostragem pula a busca e o easing.
    consts: [Option<f64>; 3],
}

impl Track {
    /// Monta a trilha e pré-calcula os tempos acumulados e os eixos constantes (0.3.5).
    /// Uma trilha feita com `Track { x, y, z, ..Default::default() }` também funciona, só sem
    /// os atalhos.
    pub fn new(x: Vec<Keyframe>, y: Vec<Keyframe>, z: Vec<Keyframe>) -> Self {
        let ends_of = |f: &[Keyframe]| {
            if f.iter().any(|k| !(k.length >= 0.0)) {
                return Vec::new();
            }
            let mut total = 0.0;
            f.iter()
                .map(|k| {
                    total += k.length;
                    total
                })
                .collect()
        };
        let const_of = |f: &[Keyframe]| {
            let first = match f.first()?.start {
                Val::Const(v) if !v.is_nan() => v,
                _ => return None,
            };
            f.iter()
                .all(|k| {
                    k.easing != Easing::CatmullRom
                        && matches!(k.start, Val::Const(v) if v == first)
                        && matches!(k.end, Val::Const(v) if v == first)
                })
                .then_some(first)
        };
        let ends = [ends_of(&x), ends_of(&y), ends_of(&z)];
        let consts = [const_of(&x), const_of(&y), const_of(&z)];
        Self { x, y, z, ends, consts }
    }

    fn slot(axis: Axis) -> usize {
        match axis {
            Axis::X => 0,
            Axis::Y => 1,
            Axis::Z => 2,
        }
    }

    /// Valor fixo do eixo, se ele nunca muda (antes do sinal do espaço GeckoLib).
    pub fn constant(&self, axis: Axis) -> Option<f64> {
        let i = Self::slot(axis);
        // só vale se os keyframes não foram trocados depois do `new`
        if self.ends[i].len() == self.frames(axis).len() { self.consts[i] } else { None }
    }

    pub fn is_empty(&self) -> bool {
        self.x.is_empty()
    }

    fn last_time(&self) -> f64 {
        [&self.x, &self.y, &self.z].iter().map(|f| f.iter().map(|k| k.length).sum::<f64>()).fold(0.0, f64::max)
    }

    pub fn frames(&self, axis: Axis) -> &[Keyframe] {
        match axis {
            Axis::X => &self.x,
            Axis::Y => &self.y,
            Axis::Z => &self.z,
        }
    }

    /// `getAnimationPointAtTick`: o keyframe em `tick` e os valores dele já avaliados.
    /// `sign` converte rotações para o espaço GeckoLib (1 para posição e escala).
    pub fn point(&self, axis: Axis, tick: f64, scope: &mut Scope, sign: f64) -> Option<Point<'_>> {
        let frames = self.frames(axis);
        let last = frames.last()?;
        let ends = &self.ends[Self::slot(axis)];
        let (k, at) = if ends.len() == frames.len() && !tick.is_nan() {
            // primeiro keyframe com fim > tick: o mesmo que a busca linear acha
            let i = ends.partition_point(|e| *e <= tick);
            match frames.get(i) {
                Some(f) => (f, tick - (ends[i] - f.length)),
                None => (last, tick),
            }
        } else {
            let mut total = 0.0;
            let mut found = (last, tick);
            for f in frames {
                total += f.length;
                if total > tick {
                    found = (f, tick - (total - f.length));
                    break;
                }
            }
            found
        };
        Some(Point { keyframe: Some(k), tick: at, length: k.length, start: k.start.get(scope) * sign, end: k.end.get(scope) * sign })
    }
}

#[derive(Clone, Debug)]
pub struct BoneAnimation {
    pub bone: String,
    pub rotation: Track,
    pub position: Track,
    pub scale: Track,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum LoopType {
    PlayOnce,
    Loop,
    HoldOnLastFrame,
}

impl LoopType {
    fn from_json(j: Option<&Json>) -> LoopType {
        match j {
            Some(Json::Bool(true)) => LoopType::Loop,
            Some(Json::Str(s)) => match s.as_str() {
                "loop" | "true" => LoopType::Loop,
                "hold_on_last_frame" => LoopType::HoldOnLastFrame,
                _ => LoopType::PlayOnce,
            },
            _ => LoopType::PlayOnce,
        }
    }
}

/// Keyframes de evento: som, partícula e instrução (`timeline`), no tick em que disparam.
#[derive(Clone, Debug, PartialEq)]
pub enum EventData {
    Sound { effect: String },
    Particle { effect: String, locator: String, script: String },
    Instruction { text: String },
}

#[derive(Clone, Debug)]
pub struct EventKeyframe {
    pub tick: f64,
    pub data: EventData,
}

#[derive(Clone, Debug)]
pub struct Animation {
    pub name: String,
    /// Ticks; `f64::MAX` quando não tem fim.
    pub length: f64,
    pub loop_type: LoopType,
    pub bones: Vec<BoneAnimation>,
    pub events: Vec<EventKeyframe>,
}

impl Animation {
    /// `Animation.generateWaitAnimation`: nada se mexe durante `ticks`.
    pub fn wait(ticks: f64) -> Animation {
        Animation { name: "internal.wait".into(), length: ticks, loop_type: LoopType::PlayOnce, bones: Vec::new(), events: Vec::new() }
    }
}

/// Um `.animation.json` inteiro.
#[derive(Clone, Debug, Default)]
pub struct AnimationFile {
    pub animations: HashMap<String, Arc<Animation>>,
    /// Animações que não puderam ser lidas, com o motivo.
    pub errors: Vec<String>,
}

impl AnimationFile {
    pub fn get(&self, name: &str) -> Option<&Arc<Animation>> {
        self.animations.get(name)
    }
}

pub fn parse(text: &str) -> Result<AnimationFile, String> {
    let root = json::parse(text)?;
    let list = root.get("animations").ok_or("arquivo sem \"animations\"")?;
    let mut out = AnimationFile::default();
    for (name, a) in list.entries() {
        match bake_animation(name, a) {
            Ok(anim) => {
                out.animations.insert(name.clone(), Arc::new(anim));
            }
            Err(e) => out.errors.push(format!("{name}: {e}")),
        }
    }
    Ok(out)
}

fn bake_animation(name: &str, a: &Json) -> Result<Animation, String> {
    let mut bones = Vec::new();
    if let Some(b) = a.get("bones") {
        for (bone, data) in b.entries() {
            bones.push(BoneAnimation {
                bone: bone.clone(),
                rotation: track(data.get("rotation"))?,
                position: track(data.get("position"))?,
                scale: track(data.get("scale"))?,
            });
        }
    }
    let length = match a.f64_of("animation_length") {
        Some(s) => s * 20.0,
        None => {
            let l = bones.iter().map(|b| b.rotation.last_time().max(b.position.last_time()).max(b.scale.last_time())).fold(0.0, f64::max);
            if l == 0.0 { f64::MAX } else { l }
        }
    };
    Ok(Animation { name: name.into(), length, loop_type: LoopType::from_json(a.get("loop")), bones, events: events(a) })
}

fn time_of(key: &str) -> f64 {
    key.trim().parse().unwrap_or(0.0)
}

fn events(a: &Json) -> Vec<EventKeyframe> {
    let mut out = Vec::new();
    let each = |section: Option<&Json>, f: &mut dyn FnMut(f64, &Json)| {
        if let Some(s) = section {
            for (t, v) in s.entries() {
                let tick = time_of(t) * 20.0;
                match v {
                    Json::Arr(list) => list.iter().filter(|o| o.is_obj()).for_each(|o| f(tick, o)),
                    o if o.is_obj() => f(tick, o),
                    _ => {}
                }
            }
        }
    };
    each(a.get("sound_effects"), &mut |tick, o| {
        if let Some(e) = o.str_of("effect").filter(|e| !e.is_empty()) {
            out.push(EventKeyframe { tick, data: EventData::Sound { effect: e.into() } });
        }
    });
    each(a.get("particle_effects"), &mut |tick, o| {
        let s = |k: &str| o.str_of(k).unwrap_or_default().to_string();
        out.push(EventKeyframe { tick, data: EventData::Particle { effect: s("effect"), locator: s("locator"), script: s("pre_effect_script") } });
    });
    if let Some(t) = a.get("timeline") {
        for (time, v) in t.entries() {
            let text = match v {
                Json::Str(s) => s.clone(),
                Json::Arr(list) => list.iter().filter_map(Json::str).collect::<Vec<_>>().join("\n"),
                _ => continue,
            };
            out.push(EventKeyframe { tick: time_of(time) * 20.0, data: EventData::Instruction { text } });
        }
    }
    out.sort_by(|a, b| a.tick.total_cmp(&b.tick));
    out
}

/// Um keyframe ainda em JSON: instante (s) e o vetor (lista, ou objeto com "vector").
type RawFrame<'a> = (f64, std::borrow::Cow<'a, Json>);

/// `getKeyframes` + `addBedrockKeyframes`.
fn raw_frames(element: Option<&Json>) -> Result<Vec<RawFrame<'_>>, String> {
    use std::borrow::Cow;
    let Some(el) = element else { return Ok(Vec::new()) };
    match el {
        Json::Num(_) | Json::Str(_) => Ok(vec![(0.0, Cow::Owned(Json::Arr(vec![el.clone(), el.clone(), el.clone()])))]),
        Json::Arr(_) => Ok(vec![(0.0, Cow::Borrowed(el))]),
        Json::Obj(entries) if el.get("vector").is_some() => {
            let _ = entries;
            Ok(vec![(0.0, Cow::Borrowed(el))])
        }
        Json::Obj(entries) => {
            let mut list: Vec<RawFrame<'_>> = Vec::new();
            for (k, v) in entries {
                let t = time_of(k);
                if v.is_obj() && v.get("vector").is_none() {
                    let mut added = false;
                    if let Some(pre) = v.get("pre") {
                        added = true;
                        list.push((if t == 0.0 { t } else { t - 0.001 }, Cow::Owned(vector(pre)?)));
                    }
                    if let Some(post) = v.get("post") {
                        let values = vector(post)?;
                        if let Some(mode) = v.get("lerp_mode") {
                            list.push((t, Cow::Owned(Json::Obj(vec![("vector".into(), values), ("easing".into(), mode.clone())]))));
                        } else {
                            list.push((t, Cow::Owned(values)));
                        }
                    } else if !added {
                        return Err(format!("keyframe {k} sem pre/post"));
                    }
                } else {
                    list.push((t, Cow::Borrowed(v)));
                }
            }
            // O GeckoLib usa a ordem do arquivo; ordenar só protege de arquivos fora de ordem.
            list.sort_by(|a, b| a.0.total_cmp(&b.0));
            Ok(list)
        }
        _ => Ok(Vec::new()),
    }
}

fn vector(j: &Json) -> Result<Json, String> {
    match j {
        Json::Arr(_) => Ok(j.clone()),
        Json::Num(_) | Json::Str(_) => Ok(Json::Arr(vec![j.clone(), j.clone(), j.clone()])),
        Json::Obj(_) => j.get("vector").cloned().ok_or_else(|| "keyframe sem vector".to_string()),
        _ => Err("keyframe inválido".into()),
    }
}

/// `buildKeyframeStack` + `addSplineArgs`.
fn track(element: Option<&Json>) -> Result<Track, String> {
    let frames = raw_frames(element)?;
    if frames.is_empty() {
        return Ok(Track::default());
    }
    let mut axes: [Vec<Keyframe>; 3] = Default::default();
    let mut prev: Option<(f64, [Val; 3])> = None;
    for (t, el) in &frames {
        let vec_json = if el.is_obj() { el.get("vector").cloned().unwrap_or(Json::Arr(Vec::new())) } else { (**el).clone() };
        let comp = |i: usize| vec_json.arr().get(i).map_or(Ok(Val::Const(0.0)), Val::from_json);
        let values = [comp(0)?, comp(1)?, comp(2)?];
        let easing = el.get("easing").and_then(Json::str).map_or(Easing::LINEAR, Easing::from_name);
        let args: Vec<Val> = el.get("easingArgs").map(|a| a.arr().iter().filter_map(Json::num).map(Val::Const).collect()).unwrap_or_default();
        let delta = t - prev.as_ref().map_or(0.0, |p| p.0);
        for (i, axis) in axes.iter_mut().enumerate() {
            let start = prev.as_ref().map_or_else(|| values[i].clone(), |p| p.1[i].clone());
            axis.push(Keyframe { length: delta * 20.0, start, end: values[i].clone(), easing, args: args.clone() });
        }
        prev = Some((*t, values));
    }
    for axis in &mut axes {
        if axis.len() == 1 && axis[0].easing != Easing::LINEAR {
            axis[0].easing = Easing::LINEAR;
            axis[0].args.clear();
        }
        for i in 0..axis.len() {
            if axis[i].easing == Easing::CatmullRom {
                let before = if i < 2 { axis[i].start.clone() } else { axis[i - 2].end.clone() };
                let after = if i + 1 >= axis.len() { axis[i].end.clone() } else { axis[i + 1].end.clone() };
                axis[i].args = vec![before, after];
            }
        }
    }
    let [x, y, z] = axes;
    Ok(Track::new(x, y, z))
}

#[cfg(test)]
mod tests {
    use super::*;

    const FILE: &str = r#"{
        "format_version": "1.8.0",
        "animations": {
            "walk": {
                "loop": true,
                "animation_length": 1.0,
                "bones": {
                    "leg": {"rotation": {"0.0": [0, 0, 0], "0.5": [40, 0, 0], "1.0": [0, 0, 0]}},
                    "head": {"rotation": ["math.sin(query.anim_time * 360) * 10", 0, 0]},
                    "body": {"position": {"0.0": {"post": [0, 0, 0]}, "0.5": {"pre": [0, 1, 0], "post": [0, 2, 0], "lerp_mode": "catmullrom"}}}
                },
                "sound_effects": {"0.25": {"effect": "mymod:step"}}
            },
            "idle": {"loop": "hold_on_last_frame", "bones": {"head": {"scale": 2}}}
        }
    }"#;

    #[test]
    fn reads() {
        let f = parse(FILE).unwrap();
        assert!(f.errors.is_empty(), "{:?}", f.errors);
        let walk = f.get("walk").unwrap();
        assert_eq!(walk.length, 20.0);
        assert_eq!(walk.loop_type, LoopType::Loop);
        assert_eq!(walk.events.len(), 1);
        assert_eq!(walk.events[0].tick, 5.0);
        let leg = &walk.bones[0].rotation;
        let mut s = Scope::new();
        // meio caminho de 0 a 40 graus em 5 ticks de 10 (X troca de sinal)
        let p = leg.point(Axis::X, 5.0, &mut s, Axis::X.sign()).unwrap();
        assert!((p.value(None, &mut s, -1.0) + 20.0).abs() < 1e-9);
        let body = &walk.bones[2].position;
        assert_eq!(body.y.len(), 3);
        let idle = f.get("idle").unwrap();
        assert_eq!(idle.loop_type, LoopType::HoldOnLastFrame);
        assert_eq!(idle.length, f64::MAX);
    }

    #[test]
    fn easing() {
        assert_eq!(Easing::from_name("easeInOutSine"), Easing::InOut(Curve::Sine));
        let e = Easing::Out(Curve::Quad);
        assert!((e.transform(None, 0.5) - 0.75).abs() < 1e-9);
    }

    /// 0.3.5: a busca binária dá exatamente o mesmo valor (bit a bit) que a busca linear da
    /// 0.3.1; o atalho de eixo constante, o mesmo valor.
    #[test]
    fn busca_rapida_igual_a_linear() {
        let anim = r#"{"animations": {"a": {"animation_length": 2.0, "bones": {"b": {
            "rotation": {"0.0": [0, 5, 7], "0.25": [10, 5, 7], "0.5": {"vector": [-20, 5, 7], "easing": "easeInOutSine"},
                         "1.0": {"vector": [40, 5, 7], "easing": "catmullrom"}, "1.5": [3, 5, 7], "2.0": [0, 5, 7]},
            "position": {"0.0": [0, 2, 3], "1.0": [0, 2, 3]},
            "scale": [1, "math.sin(query.anim_time * 90)", 1]}}}}}"#;
        let f = parse(anim).unwrap();
        let b = &f.get("a").unwrap().bones[0];
        // a mesma trilha sem os atalhos (montada à mão): busca linear da 0.3.1
        let lenta = |t: &Track| Track { x: t.x.clone(), y: t.y.clone(), z: t.z.clone(), ..Default::default() };
        let mut scope = Scope::new();
        for (t, rot) in [(&b.rotation, true), (&b.position, false), (&b.scale, false)] {
            let l = lenta(t);
            for i in 0..4000 {
                let tick = f64::from(i) * 0.0137 - 1.0;
                scope.set("query.anim_time", tick / 20.0);
                for axis in [Axis::X, Axis::Y, Axis::Z] {
                    let sign = if rot { axis.sign() } else { 1.0 };
                    let a = t.point(axis, tick, &mut scope, sign).unwrap();
                    let c = l.point(axis, tick, &mut scope, sign).unwrap();
                    assert_eq!(a.tick.to_bits(), c.tick.to_bits(), "tick {tick}");
                    let (va, vc) = (a.value(None, &mut scope, sign), c.value(None, &mut scope, sign));
                    assert_eq!(va.to_bits(), vc.to_bits(), "valor {tick} {axis:?}");
                    if let Some(k) = t.constant(axis) {
                        // o atalho é igual em valor (um zero pode sair -0 onde a busca dá +0).
                        // Antes do 1º keyframe (tempo negativo) a busca antiga divide por uma
                        // duração 0 e dá NaN; o atalho dá o valor certo.
                        assert!(k * sign == vc || (vc.is_nan() && tick < 0.0), "constante {tick} {axis:?}");
                    }
                }
            }
        }
        // a rotação tem um keyframe Catmull-Rom (vale nos 3 eixos): nenhum eixo é atalho, nem
        // o y, que fica em 5. A posição é constante nos 3 eixos.
        assert!(b.rotation.constant(Axis::X).is_none());
        assert!(b.rotation.constant(Axis::Y).is_none());
        assert_eq!(b.position.constant(Axis::X), Some(0.0));
        assert_eq!(b.position.constant(Axis::Z), Some(3.0));
        assert!(b.scale.constant(Axis::Y).is_none());
    }

}
