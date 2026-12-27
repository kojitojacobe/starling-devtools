//! Desenho: [`draw_model`] para qualquer lugar com um `BlockEntityDrawContext` (entidade,
//! bloco, tela) e o [`GeoEntityRenderer`] pronto para entidades (o `GeoEntityRenderer` do
//! GeckoLib).
//!
//! Ordem de cada osso (o `RenderUtil.prepMatrixForBone` do GeckoLib): posição, depois pivô,
//! rotação Z, Y, X, escala e volta do pivô; cubos com a rotação própria em volta do pivô deles.

use super::animation::{AnimationFile, EventData};
use super::animator::{Animator, FrameInput, Pose, PoseEditor};
use super::cache;
use super::controller::{AnimationController, KeyframeEvent};
use super::geo::{GeoBone, GeoCube, GeoModel};
use super::body::{Aim, Body, BodyState, Lean, Motion, Trail};
use super::faces::{self, Faces};
use super::molang::Scope;
use mod_api::{BlockEntityDrawContext, Direction, EntityRenderState, EntityRenderer, Pose as EntityPose};
use std::collections::HashMap;
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant};

/// Desenha `model` na `pose` com o sprite `sprite` (`mymod:entity/coisa`) vezes `tint`
/// (0xRRGGBB). Falso se o sprite não existe.
pub fn draw_model(draw: &mut dyn BlockEntityDrawContext, model: &GeoModel, pose: &Pose, sprite: &str, tint: u32) -> bool {
    draw_model_with(draw, model, pose, sprite, tint, &mut DrawHooks::default())
}

/// Aparência de um osso (o `DynamicGeoEntityRenderer`: textura e cor por osso).
#[derive(Clone, Debug, Default)]
pub struct BoneStyle {
    /// Outro sprite para os cubos deste osso (`getTextureOverrideForBone`).
    pub sprite: Option<String>,
    /// Outra cor 0xRRGGBB para os cubos deste osso.
    pub tint: Option<u32>,
    /// Não desenha os cubos deste osso (os filhos continuam).
    pub hidden: bool,
}

pub(crate) type StyleFn<'a> = dyn Fn(usize, &GeoBone) -> Option<BoneStyle> + 'a;
pub(crate) type AtBoneFn<'a> = dyn FnMut(usize, &GeoBone, &mut dyn BlockEntityDrawContext) + 'a;

/// Ganchos opcionais de [`draw_model_with`].
#[derive(Default)]
pub struct DrawHooks<'a> {
    /// Estilo de cada osso (índice e osso); `None` usa o sprite e a cor do modelo.
    pub style: Option<&'a StyleFn<'a>>,
    /// Chamado em cada osso já posicionado, com a pilha no pivô dele (o `BlockAndItemGeoLayer`:
    /// desenhe ali `draw.item(...)` ou `draw.block(...)`).
    pub at_bone: Option<&'a mut AtBoneFn<'a>>,
}

/// [`draw_model`] com estilo por osso e desenho preso a ossos.
pub fn draw_model_with(
    draw: &mut dyn BlockEntityDrawContext,
    model: &GeoModel,
    pose: &Pose,
    sprite: &str,
    tint: u32,
    hooks: &mut DrawHooks<'_>,
) -> bool {
    draw_faces(draw, model, pose, sprite, tint, hooks, None, None)
}

/// [`draw_model`] de uma camada: só as faces em que ela tem algum pixel.
pub(crate) fn draw_layer(draw: &mut dyn BlockEntityDrawContext, model: &Arc<GeoModel>, pose: &Pose, sprite: &str, tint: u32) -> bool {
    draw_region(draw, model, pose, sprite, tint, None)
}

/// [`draw_layer`] com um sprite que é só o pedaço `region` da textura (em UV, 0 a 16).
fn draw_region(
    draw: &mut dyn BlockEntityDrawContext,
    model: &Arc<GeoModel>,
    pose: &Pose,
    sprite: &str,
    tint: u32,
    region: Option<[f32; 4]>,
) -> bool {
    let shown = faces::of(model, sprite, region);
    if region.is_some() && shown.is_none() {
        return true; // o recorte só cobre algumas faces: espera saber quais
    }
    draw_faces(draw, model, pose, sprite, tint, &mut DrawHooks::default(), shown.as_deref(), region)
}

/// [`draw_model_with`] só com as faces que aparecem ([`super::faces`]), quando já se sabe quais são.
#[allow(clippy::too_many_arguments)]
fn draw_faces(
    draw: &mut dyn BlockEntityDrawContext,
    model: &GeoModel,
    pose: &Pose,
    sprite: &str,
    tint: u32,
    hooks: &mut DrawHooks<'_>,
    faces: Option<&Faces>,
    region: Option<[f32; 4]>,
) -> bool {
    let paint = Paint::of(sprite);
    let mut ok = true;
    let mut quads = 0u64;
    for &root in &model.roots {
        ok &= draw_bone(draw, model, pose, root, &paint, tint, hooks, faces, region, &mut quads);
    }
    super::stats::model(quads);
    ok
}

/// Onde os cubos pegam a textura: o atlas (padrão) ou uma textura dinâmica com tipo de render
/// ([`super::texture::set_render_type`]).
enum Paint<'a> {
    Atlas(&'a str),
    Typed(mod_api::RenderTypeRef),
}

impl<'a> Paint<'a> {
    fn of(sprite: &'a str) -> Self {
        super::texture::lookup(sprite).map_or(Paint::Atlas(sprite), Paint::Typed)
    }
}

#[allow(clippy::too_many_arguments)]
fn draw_bone(
    d: &mut dyn BlockEntityDrawContext,
    model: &GeoModel,
    pose: &Pose,
    i: usize,
    paint: &Paint<'_>,
    tint: u32,
    hooks: &mut DrawHooks<'_>,
    faces: Option<&Faces>,
    region: Option<[f32; 4]>,
    quads: &mut u64,
) -> bool {
    if faces.is_some_and(|f| !f.branch(i)) {
        return true;
    }
    let bone = &model.bones[i];
    let p = pose.bones.get(i).copied().unwrap_or_else(|| super::animator::BonePose::rest(bone.rotation));
    let mut ok = true;
    d.push();
    if p.pos != [0.0; 3] {
        d.translate([-p.pos[0] / 16.0, p.pos[1] / 16.0, p.pos[2] / 16.0]);
    }
    let pivot = bone.pivot.map(|v| v / 16.0);
    let turned = p.rot != [0.0; 3] || p.scale != [1.0; 3];
    if turned || hooks.at_bone.is_some() {
        d.translate(pivot);
        rotate_zyx(d, p.rot, [0.0; 3]);
        if p.scale != [1.0; 3] {
            d.scale(p.scale);
        }
        if let Some(f) = hooks.at_bone.as_mut() {
            d.push();
            f(i, bone, d);
            d.pop();
        }
        d.translate(pivot.map(|v| -v));
    }
    if !p.hidden && !bone.never_render {
        let style = hooks.style.and_then(|f| f(i, bone)).unwrap_or_default();
        if !style.hidden {
            let own = style.sprite.as_deref().map(Paint::of);
            let paint = own.as_ref().unwrap_or(paint);
            let tint = style.tint.unwrap_or(tint);
            for (c, cube) in bone.cubes.iter().enumerate() {
                let shown = faces.map_or(u32::MAX, |f| f.quads(i, c));
                if shown != 0 {
                    ok &= draw_cube(d, cube, paint, tint, shown, region, quads);
                }
            }
        }
    }
    if !p.hide_children {
        for &child in &bone.children {
            ok &= draw_bone(d, model, pose, child, paint, tint, hooks, faces, region, quads);
        }
    }
    d.pop();
    ok
}

fn rotate_zyx(d: &mut dyn BlockEntityDrawContext, rot: [f32; 3], pivot: [f32; 3]) {
    if rot[2] != 0.0 {
        d.rotate_about([0.0, 0.0, 1.0], rot[2], pivot);
    }
    if rot[1] != 0.0 {
        d.rotate_about([0.0, 1.0, 0.0], rot[1], pivot);
    }
    if rot[0] != 0.0 {
        d.rotate_about([1.0, 0.0, 0.0], rot[0], pivot);
    }
}

/// `shown`: um bit por face, as que devem ser desenhadas (da 33ª em diante, sempre).
fn draw_cube(
    d: &mut dyn BlockEntityDrawContext,
    cube: &GeoCube,
    paint: &Paint<'_>,
    tint: u32,
    shown: u32,
    region: Option<[f32; 4]>,
    quads: &mut u64,
) -> bool {
    // 0.3.5: cubos lidos de um .geo já vêm com os cantos girados (`prerotated`)
    let turned = !cube.prerotated && cube.rotation != [0.0; 3];
    if turned {
        d.push();
        rotate_zyx(d, cube.rotation, cube.pivot.map(|v| v / 16.0));
    }
    let mut ok = true;
    for (i, q) in cube.quads.iter().enumerate() {
        if i < 32 && shown & (1 << i) == 0 {
            continue;
        }
        *quads += 1;
        let uv = region.map_or(q.uv, |r| faces::within(q.uv, r));
        ok &= match paint {
            Paint::Atlas(sprite) => d.quad(sprite, q.corners, uv, tint),
            Paint::Typed(render) => {
                let [u0, v0, u1, v1] = uv.map(|v| v / 16.0);
                d.textured_quad(render.clone(), q.corners, [[u0, v0], [u0, v1], [u1, v1], [u1, v0]], tint)
            }
        };
    }
    if turned {
        d.pop();
    }
    ok
}

// ------------------------------------------------------------------ nível de detalhe

/// Nível de detalhe por distância da câmera (0.3.5): o quanto uma entidade longe deixa de
/// custar. Tudo é opcional; um `Lod::new()` vazio não muda nada.
///
/// ```ignore
/// GeoEntityRenderer::defaulted("mymod", "golem").lod(
///     Lod::new()
///         .animate_every(24.0, 2)            // além de 24 blocos, anima 1 quadro em 2
///         .animate_every(48.0, 4)            // além de 48, 1 em 4
///         .hide_bones(32.0, &["dedos", "detalhes"]) // além de 32, some com esses ossos
///         .layers_until(40.0)                // camadas (brilho etc.) só até 40 blocos
///         .max_distance(96.0),               // além de 96, nem desenha
/// )
/// ```
#[derive(Clone, Debug, Default)]
pub struct Lod {
    max_distance: Option<f32>,
    /// (além de, a cada n quadros), em ordem de distância
    animate_every: Vec<(f32, u32)>,
    hide: Vec<(f32, Vec<String>)>,
    layers_until: Option<f32>,
    smooth: bool,
    by_scale: bool,
}

impl Lod {
    pub fn new() -> Self {
        Self::default()
    }

    /// Não desenha além de `blocks` (nem anima: a pose continua de onde parou).
    pub fn max_distance(mut self, blocks: f32) -> Self {
        self.max_distance = Some(blocks);
        self
    }

    /// Além de `beyond` blocos, roda a animação só 1 quadro a cada `frames` (os outros
    /// reaproveitam a pose). Pode chamar várias vezes, uma por faixa.
    pub fn animate_every(mut self, beyond: f32, frames: u32) -> Self {
        self.animate_every.push((beyond, frames.max(1)));
        self.animate_every.sort_by(|a, b| a.0.total_cmp(&b.0));
        self
    }

    /// Além de `beyond` blocos, não desenha esses ossos (nem os filhos deles).
    pub fn hide_bones(mut self, beyond: f32, bones: &[&str]) -> Self {
        self.hide.push((beyond, bones.iter().map(|b| (*b).to_string()).collect()));
        self
    }

    /// Desenha as camadas extras (brilho, sobreposições) só até `blocks`.
    pub fn layers_until(mut self, blocks: f32) -> Self {
        self.layers_until = Some(blocks);
        self
    }

    /// 0.6.0: nos quadros que o [`Self::animate_every`] pula, anda aos poucos até a pose nova em vez
    /// de ficar parado: de longe, o movimento sai liso (com alguns quadros de atraso).
    pub fn smooth(mut self) -> Self {
        self.smooth = true;
        self
    }

    /// 0.6.0: as distâncias valem para a entidade no tamanho normal e crescem com o
    /// `minecraft:scale` dela: uma 4 vezes maior guarda os detalhes até 4 vezes mais longe.
    pub fn by_scale(mut self) -> Self {
        self.by_scale = true;
        self
    }

    /// A distância que conta para uma entidade com essa escala.
    pub fn distance(&self, blocks: f32, scale: f32) -> f32 {
        if self.by_scale { blocks / scale.max(0.01) } else { blocks }
    }

    /// Fica de fora (não desenha) a essa distância.
    pub fn culls(&self, distance: f32) -> bool {
        self.max_distance.is_some_and(|d| distance > d)
    }

    /// De quantos em quantos quadros anima a essa distância (1 = todo quadro).
    pub fn update_interval(&self, distance: f32) -> u32 {
        self.animate_every.iter().rev().find(|(d, _)| distance > *d).map_or(1, |(_, n)| *n)
    }

    /// Desenha as camadas a essa distância.
    pub fn draws_layers(&self, distance: f32) -> bool {
        self.layers_until.is_none_or(|d| distance <= d)
    }

    /// Esconde na `pose` os ossos que somem a essa distância. Para renderizadores próprios
    /// (`draw_model`), chame antes de desenhar.
    pub fn apply(&self, model: &GeoModel, pose: &mut Pose, distance: f32) {
        for (beyond, bones) in &self.hide {
            if distance > *beyond {
                for name in bones {
                    if let Some(b) = model.bone(name).and_then(|i| pose.bones.get_mut(i)) {
                        b.hidden = true;
                        b.hide_children = true;
                    }
                }
            }
        }
    }
}

// ------------------------------------------------------------------ entidade

/// Camada extra desenhada por cima do modelo (o `GeoRenderLayer`): outro sprite no mesmo
/// modelo e pose, por exemplo olhos que brilham no escuro.
#[derive(Clone, Debug, Default)]
pub struct Layer {
    /// Sprite da camada. Vazio numa camada automática: usa `<textura>_glowmask`.
    pub sprite: String,
    /// Sem luz do mundo (o `AutoGlowingGeoLayer`).
    pub glow: bool,
    pub tint: u32,
    /// O sprite é só este pedaço da textura do modelo, `[u0, v0, u1, v1]` de 0 a 16 (0.6.0): uma
    /// camada pequena, como os olhos, não gasta a memória de uma textura inteira. `None` = inteira.
    pub region: Option<[f32; 4]>,
}

/// A aparência de uma entidade agora ([`GeoEntityRenderer::look_for`]): troca o modelo, a textura e
/// o brilho de uma vez, para mobs com várias poses ou variantes.
#[derive(Clone, Debug, Default)]
pub struct Look {
    /// Outro modelo; `None` usa o do renderizador. As animações são as mesmas, então os ossos que
    /// elas mexem precisam existir nele.
    pub model: Option<String>,
    pub texture: String,
    /// O sprite que brilha, no lugar das camadas do renderizador; `None` não brilha.
    pub glow: Option<String>,
    /// Outras camadas desta aparência, desenhadas nesta ordem depois do brilho (0.6.0). O
    /// [`Lod::layers_until`] tira de longe só as que brilham.
    pub layers: Vec<Layer>,
}

/// Informações do quadro para as funções do renderizador.
pub struct FrameInfo<'a> {
    pub entity: &'a EntityRenderState,
    pub tick: f64,
    pub head_pitch: f32,
    pub net_head_yaw: f32,
}

type PoseFn = dyn Fn(&mut PoseEditor<'_>, &FrameInfo<'_>) + Send + Sync;
type VarsFn = dyn Fn(&EntityRenderState, &mut Scope) + Send + Sync;
type TextureFn = dyn Fn(&EntityRenderState) -> String + Send + Sync;
type LookFn = dyn Fn(&EntityRenderState) -> Option<Look> + Send + Sync;
type BoneStyleFn = dyn Fn(&str, &EntityRenderState) -> Option<BoneStyle> + Send + Sync;
type BoneDrawFn = dyn Fn(&EntityRenderState, &mut dyn BlockEntityDrawContext) + Send + Sync;

struct Instance {
    animator: Animator,
    /// O modelo da pose guardada: se a aparência trocar de modelo, os ossos são outros. `None`
    /// numa entidade que recebeu um gatilho antes de ser desenhada.
    model: Option<Arc<GeoModel>>,
    seen: Instant,
    /// Quadros desenhados (para o `Lod::animate_every`).
    frames: u32,
    /// Já animou ao menos uma vez (tem pose para reaproveitar).
    animated: bool,
    /// A pose de onde o `Lod::smooth` vem andando.
    from: Pose,
    body: BodyState,
}

/// Renderizador de entidade com modelo e animações GeckoLib. Registre com
/// [`register_entity`] (ou `event.renderers.register(tipo, Arc::new(renderer))`).
pub struct GeoEntityRenderer {
    model: String,
    animations: Option<String>,
    texture: String,
    controllers: Vec<AnimationController>,
    layers: Vec<Layer>,
    scale: [f32; 2],
    head_bone: Option<String>,
    death_max_rotation: f32,
    bone_reset_time: f64,
    auto_sounds: bool,
    auto_particles: bool,
    hurt_tint: bool,
    pose_fn: Option<Arc<PoseFn>>,
    vars_fn: Option<Arc<VarsFn>>,
    texture_fn: Option<Arc<TextureFn>>,
    look_fn: Option<Arc<LookFn>>,
    billboard: bool,
    bone_style_fn: Option<Arc<BoneStyleFn>>,
    at_bones: Vec<(String, Arc<BoneDrawFn>)>,
    lod: Lod,
    body: Body,
    part_light: bool,
    instances: Mutex<(HashMap<u32, Instance>, u32)>,
}

impl GeoEntityRenderer {
    /// `model`: `mymod:geo/entity/coisa.geo.json`; `texture`: o sprite, `mymod:entity/coisa`
    /// (o PNG em `assets/mymod/textures/entity/coisa.png`).
    pub fn new(model: &str, texture: &str) -> Self {
        Self {
            model: model.into(),
            animations: None,
            texture: texture.into(),
            controllers: Vec::new(),
            layers: Vec::new(),
            scale: [1.0, 1.0],
            head_bone: None,
            death_max_rotation: 90.0,
            bone_reset_time: 5.0,
            auto_sounds: true,
            auto_particles: true,
            hurt_tint: true,
            pose_fn: None,
            vars_fn: None,
            texture_fn: None,
            look_fn: None,
            billboard: false,
            bone_style_fn: None,
            at_bones: Vec::new(),
            lod: Lod::default(),
            body: Body::default(),
            part_light: false,
            instances: Mutex::new((HashMap::new(), 0)),
        }
    }

    /// Caminhos padrão do `DefaultedEntityGeoModel`: `<mod>:geo/entity/<nome>.geo.json`,
    /// `<mod>:animations/entity/<nome>.animation.json` e o sprite `<mod>:entity/<nome>`.
    pub fn defaulted(mod_id: &str, name: &str) -> Self {
        Self::new(&format!("{mod_id}:geo/entity/{name}.geo.json"), &format!("{mod_id}:entity/{name}"))
            .animations(&format!("{mod_id}:animations/entity/{name}.animation.json"))
    }

    pub fn animations(mut self, id: &str) -> Self {
        self.animations = Some(id.into());
        self
    }

    pub fn controller(mut self, c: AnimationController) -> Self {
        self.controllers.push(c);
        self
    }

    /// Tipo de render da textura principal (`getRenderType`): `Translucent` para fantasmas,
    /// vidro, gosma. Sem isso, o modelo usa o atlas (recorte). Vale para o sprite em qualquer
    /// modelo da biblioteca; para outros sprites, use `texture::set_render_type`.
    pub fn render_type(self, kind: super::texture::RenderType) -> Self {
        super::texture::set_render_type(&self.texture, kind);
        self
    }

    /// Camada com outro sprite, normal.
    pub fn layer(mut self, sprite: &str) -> Self {
        self.layers.push(Layer { sprite: sprite.into(), glow: false, tint: 0xFFFFFF, region: None });
        self
    }

    /// Camada que brilha no escuro (o `AutoGlowingGeoLayer`, que procura `<textura>_glowmask`).
    pub fn glow_layer(mut self, sprite: &str) -> Self {
        self.layers.push(Layer { sprite: sprite.into(), glow: true, tint: 0xFFFFFF, region: None });
        self
    }

    /// Camada que brilha usando `<textura>_glowmask` (o `AutoGlowingGeoLayer` do GeckoLib):
    /// com a textura `mymod:entity/coisa`, procura o sprite `mymod:entity/coisa_glowmask`
    /// (`textures/entity/coisa_glowmask.png`). Sem esse PNG, não desenha nada.
    pub fn auto_glow(mut self) -> Self {
        self.layers.push(Layer { sprite: String::new(), glow: true, tint: 0xFFFFFF, region: None });
        self
    }

    /// Textura, cor ou visibilidade por osso (o `DynamicGeoEntityRenderer`). A função recebe o
    /// nome do osso e a entidade; `None` deixa o osso como o resto do modelo.
    pub fn bone_style(mut self, f: impl Fn(&str, &EntityRenderState) -> Option<BoneStyle> + Send + Sync + 'static) -> Self {
        self.bone_style_fn = Some(Arc::new(f));
        self
    }

    /// Desenha algo preso ao osso `bone` (o `BlockAndItemGeoLayer`): a função roda com a pilha
    /// no pivô do osso, já animado. Use `draw.item(...)` para um item na mão, `draw.block(...)`
    /// para um bloco carregado, ou `draw.quad`/`draw.cube`.
    pub fn at_bone(
        mut self,
        bone: &str,
        f: impl Fn(&EntityRenderState, &mut dyn BlockEntityDrawContext) + Send + Sync + 'static,
    ) -> Self {
        self.at_bones.push((bone.into(), Arc::new(f)));
        self
    }

    /// Nível de detalhe por distância (0.3.5). Ver [`Lod`].
    pub fn lod(mut self, lod: Lod) -> Self {
        self.lod = lod;
        self
    }

    /// 0.6.0: pescoço e cabeça dividem o giro de olhar. Soma à animação; o [`Self::head_bone`] troca
    /// a rotação de um osso só. Use um ou outro.
    pub fn aim(mut self, aim: Aim) -> Self {
        self.body.aim = Some(aim);
        self
    }

    /// 0.6.0: uma cauda (ou outra corrente de ossos) que se atrasa quando o corpo gira. Pode
    /// chamar várias vezes.
    pub fn trail(mut self, trail: Trail) -> Self {
        self.body.trails.push(trail);
        self
    }

    /// 0.6.0: o corpo tomba nas curvas e aponta para onde sobe ou desce.
    pub fn lean(mut self, lean: Lean) -> Self {
        self.body.lean = Some(lean);
        self
    }

    /// 0.6.0: cada face recebe a luz do lugar onde está, e não a do pé da entidade: a asa que sai da
    /// caverna clareia sozinha. Para modelos grandes; custa uma leitura de luz por face.
    pub fn part_light(mut self, on: bool) -> Self {
        self.part_light = on;
        self
    }

    /// `withScale`: largura e altura.
    pub fn scale(mut self, scale: f32) -> Self {
        self.scale = [scale, scale];
        self
    }

    pub fn scale_xy(mut self, width: f32, height: f32) -> Self {
        self.scale = [width, height];
        self
    }

    /// O osso `name` olha para onde a cabeça da entidade olha (o `turnsHead` do
    /// `DefaultedEntityGeoModel`).
    pub fn head_bone(mut self, name: &str) -> Self {
        self.head_bone = Some(name.into());
        self
    }

    /// `getDeathMaxRotation`: quanto a entidade tomba ao morrer (90; 0 para não tombar).
    pub fn death_rotation(mut self, degrees: f32) -> Self {
        self.death_max_rotation = degrees;
        self
    }

    /// `getBoneResetTime`.
    pub fn bone_reset_time(mut self, ticks: f64) -> Self {
        self.bone_reset_time = ticks;
        self
    }

    /// Toca sozinho os keyframes de som (`sound_effects`) na posição da entidade (padrão: sim).
    pub fn auto_sounds(mut self, on: bool) -> Self {
        self.auto_sounds = on;
        self
    }

    /// Solta sozinho os keyframes de partícula (`particle_effects`) cujo efeito foi registrado
    /// com `particles::register_effect`, no localizador do osso (padrão: sim). 0.3.5.
    pub fn auto_particles(mut self, on: bool) -> Self {
        self.auto_particles = on;
        self
    }

    /// Avermelha o modelo quando a entidade leva dano (padrão: sim).
    pub fn hurt_tint(mut self, on: bool) -> Self {
        self.hurt_tint = on;
        self
    }

    /// Mexe na pose depois das animações (`setCustomAnimations`).
    pub fn custom_pose(mut self, f: impl Fn(&mut PoseEditor<'_>, &FrameInfo<'_>) + Send + Sync + 'static) -> Self {
        self.pose_fn = Some(Arc::new(f));
        self
    }

    /// Escreve variáveis Molang antes das animações (`applyMolangQueries`).
    pub fn molang(mut self, f: impl Fn(&EntityRenderState, &mut Scope) + Send + Sync + 'static) -> Self {
        self.vars_fn = Some(Arc::new(f));
        self
    }

    /// Escolhe o sprite por entidade (variantes, `getTextureResource`).
    pub fn texture_for(mut self, f: impl Fn(&EntityRenderState) -> String + Send + Sync + 'static) -> Self {
        self.texture_fn = Some(Arc::new(f));
        self
    }

    /// Escolhe modelo, textura e brilho por entidade ([`Look`]). `None` deixa a aparência normal.
    pub fn look_for(mut self, f: impl Fn(&EntityRenderState) -> Option<Look> + Send + Sync + 'static) -> Self {
        self.look_fn = Some(Arc::new(f));
        self
    }

    /// O modelo fica de pé e sempre de frente para quem olha, para figuras planas (uma folha com
    /// a face para o norte). Chame [`frame`] no `render_frame_pre`: é dele que vem a câmera.
    pub fn billboard(mut self, on: bool) -> Self {
        self.billboard = on;
        self
    }

    /// Dispara uma animação `triggerable` na entidade `entity` (no cliente).
    /// `controller: None` tenta em todos os controladores.
    pub fn trigger(&self, entity: u32, controller: Option<&str>, animation: &str) -> bool {
        if !self.has_trigger(controller, animation) {
            return false;
        }
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        let inst = g.0.entry(entity).or_insert_with(|| self.new_instance(None));
        inst.animator.trigger(controller, animation)
    }

    /// Para a animação disparada da entidade (`stopTriggeredAnimation`).
    pub fn stop_trigger(&self, entity: u32, controller: Option<&str>) -> bool {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.0.get_mut(&entity).is_some_and(|i| i.animator.stop_triggered(controller))
    }

    /// Para a disparada `animation` da entidade, onde ela estiver tocando; as outras continuam.
    pub fn stop_animation(&self, entity: u32, animation: &str) -> bool {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.0.get_mut(&entity).is_some_and(|i| i.animator.stop_trigger(animation))
    }

    /// Esquece a entidade, que saiu do mundo deste cliente.
    pub(crate) fn forget(&self, entity: u32) {
        self.instances.lock().unwrap_or_else(|p| p.into_inner()).0.remove(&entity);
    }

    /// Os controladores que tocam a disparada `animation`, e se nele ela fica valendo até parar.
    pub(crate) fn owners(&self, animation: &str) -> Vec<(String, bool)> {
        self.controllers.iter().filter(|c| c.has_trigger(animation)).map(|c| (c.name.clone(), c.is_lasting(animation))).collect()
    }

    /// Algum controlador (ou o `controller` pedido) tem `animation` como `triggerable`.
    pub fn has_trigger(&self, controller: Option<&str>, animation: &str) -> bool {
        self.controllers.iter().any(|c| controller.is_none_or(|n| n == c.name) && c.has_trigger(animation))
    }

    /// Mexe no animador de uma entidade (controladores, variáveis), se ela já foi desenhada.
    pub fn with_animator<R>(&self, entity: u32, f: impl FnOnce(&mut Animator) -> R) -> Option<R> {
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        g.0.get_mut(&entity).map(|i| f(&mut i.animator))
    }

    fn new_instance(&self, model: Option<&Arc<GeoModel>>) -> Instance {
        let mut animator = Animator::new(&self.controllers);
        animator.bone_reset_time = self.bone_reset_time;
        Instance { animator, model: model.cloned(), seen: Instant::now(), frames: 0, animated: false, from: Pose::default(), body: BodyState::default() }
    }

    fn namespace(&self) -> &str {
        self.model.split(':').next().unwrap_or("minecraft")
    }

    /// Roda as animações da entidade e devolve a pose (com os ajustes de cabeça e `custom_pose`).
    fn animate(&self, entity: &EntityRenderState, model: &Arc<GeoModel>, file: Option<&AnimationFile>, distance: f32) -> (Pose, Vec<KeyframeEvent>) {
        let living = entity.living.as_ref();
        let (head_pitch, net_head_yaw) = match living {
            // o `y_rot` do Starling já é o giro da cabeça em relação ao corpo
            Some(l) => (l.x_rot, l.y_rot),
            None => (entity.pitch, 0.0),
        };
        let (limb_swing, limb_swing_amount) = match living {
            Some(l) if l.death_time <= 0.0 => (l.walk_animation_pos, l.walk_animation_speed.min(1.0)),
            _ => (0.0, 0.0),
        };
        let tick = f64::from(entity.age);
        let mut g = self.instances.lock().unwrap_or_else(|p| p.into_inner());
        let (map, count) = &mut *g;
        // de vez em quando, esquece entidades que não aparecem há 30 s
        *count = count.wrapping_add(1);
        if *count % 512 == 0 {
            let now = Instant::now();
            // (as com animação disparada ficam até sair do mundo: `sync` chama `forget`)
            map.retain(|_, i| now.duration_since(i.seen) < Duration::from_secs(30) || i.animator.is_triggered());
        }
        let inst = map.entry(entity.id).or_insert_with(|| self.new_instance(Some(model)));
        if self.look_fn.is_some() && inst.model.as_ref().is_some_and(|m| !Arc::ptr_eq(m, model)) {
            *inst = self.new_instance(Some(model));
        }
        inst.model.get_or_insert_with(|| model.clone());
        inst.seen = Instant::now();
        inst.frames = inst.frames.wrapping_add(1);
        // Lod: longe, reaproveita a pose de antes na maioria dos quadros
        let every = self.lod.update_interval(distance);
        if every > 1 && inst.animated && inst.frames % every != 0 {
            super::stats::skipped();
            let pose = inst.animator.pose();
            let k = (inst.frames % every + 1) as f32 / every as f32;
            return (if self.lod.smooth { inst.from.mix(pose, k) } else { pose.clone() }, Vec::new());
        }
        let smooth = self.lod.smooth && every > 1 && inst.animated;
        if smooth {
            inst.from = inst.animator.pose().clone();
        }
        inst.animated = true;
        let started = Instant::now();
        let a = &mut inst.animator;
        let v = &mut a.vars;
        v.set("query.life_time", tick / 20.0);
        v.set("query.actor_count", 1.0);
        v.set("query.head_x_rotation", f64::from(head_pitch));
        v.set("query.head_y_rotation", f64::from(net_head_yaw));
        v.set("query.body_y_rotation", f64::from(living.map_or(entity.yaw, |l| l.body_rot)));
        v.set("query.body_x_rotation", f64::from(entity.pitch));
        v.set("query.is_moving", f64::from(u8::from(limb_swing_amount.abs() > 0.015)));
        v.set("query.limb_swing", f64::from(limb_swing));
        v.set("query.limb_swing_amount", f64::from(limb_swing_amount));
        v.set("query.ground_speed", f64::from(limb_swing_amount) * 4.0);
        v.set("query.distance_from_camera", entity.distance_to_camera_sq.sqrt());
        v.set("query.scale", f64::from(living.map_or(1.0, |l| l.scale)));
        if let Some(l) = living {
            v.set("query.is_baby", f64::from(u8::from(l.is_baby)));
            v.set("query.is_in_water", f64::from(u8::from(l.is_in_water)));
            v.set("query.is_alive", f64::from(u8::from(l.death_time <= 0.0)));
            v.set("query.death_ticks", f64::from(l.death_time));
            v.set("query.hurt_time", f64::from(u8::from(l.has_red_overlay)));
            v.set("query.is_sleeping", f64::from(u8::from(l.pose == EntityPose::Sleeping)));
            v.set("query.is_sneaking", f64::from(u8::from(l.pose == EntityPose::Crouching)));
            v.set("query.is_swimming", f64::from(u8::from(l.pose == EntityPose::Swimming)));
        }
        if let Some(f) = &self.vars_fn {
            f(entity, &mut a.vars);
        }
        let input = FrameInput {
            tick,
            partial_tick: entity.partial,
            limb_swing,
            limb_swing_amount,
            head_pitch,
            net_head_yaw,
            entity: Some(entity),
            entity_id: entity.id,
            position: entity.position,
        };
        a.update(model, file, input);
        let events = a.take_events();
        let leaning = self.body.lean.as_ref().is_some_and(|l| l.active(|n| a.is_playing(n)));
        let info = FrameInfo { entity, tick, head_pitch, net_head_yaw };
        let mut ed = a.edit(model);
        if let Some(name) = &self.head_bone
            && let Some(b) = ed.bone(name)
        {
            // olhar para baixo e para a direita são giros negativos aqui (`-headPitch`, `-netHeadYaw`)
            b.rot[0] = -head_pitch;
            b.rot[1] = -net_head_yaw;
        }
        if !self.body.is_empty() {
            let body_yaw = living.map_or(entity.yaw, |l| l.body_rot);
            let now = Motion { tick, body_yaw, position: entity.position, head_pitch, net_head_yaw, leaning };
            self.body.apply(&mut inst.body, now, &mut ed);
        }
        if let Some(f) = &self.pose_fn {
            f(&mut ed, &info);
        }
        super::stats::update(started.elapsed().as_nanos() as u64);
        (if smooth { inst.from.mix(a.pose(), 1.0 / every as f32) } else { a.pose().clone() }, events)
    }

    /// `applyRotations` do `GeoEntityRenderer`.
    fn apply_rotations(&self, entity: &EntityRenderState, draw: &mut dyn BlockEntityDrawContext) {
        let living = entity.living.as_ref();
        let yaw = match camera() {
            Some(from) if self.billboard => yaw_towards(entity.position, from),
            _ => living.map_or(entity.yaw, |l| l.body_rot),
        };
        let sleeping = living.is_some_and(|l| l.pose == EntityPose::Sleeping);
        if !sleeping {
            draw.rotate_about([0.0, 1.0, 0.0], 180.0 - yaw, [0.0; 3]);
        }
        let Some(l) = living else { return };
        if l.death_time > 0.0 {
            let t = ((l.death_time - 1.0) / 20.0 * 1.6).max(0.0);
            draw.rotate_about([0.0, 0.0, 1.0], t.sqrt().min(1.0) * self.death_max_rotation, [0.0; 3]);
        } else if sleeping {
            let angle = match l.bed_orientation {
                Some(Direction::South) => 90.0,
                Some(Direction::North) => 270.0,
                Some(Direction::East) => 180.0,
                Some(_) => 0.0,
                None => yaw,
            };
            draw.rotate_about([0.0, 1.0, 0.0], angle, [0.0; 3]);
            draw.rotate_about([0.0, 0.0, 1.0], self.death_max_rotation, [0.0; 3]);
            draw.rotate_about([0.0, 1.0, 0.0], 270.0, [0.0; 3]);
        } else if l.is_upside_down {
            draw.translate([0.0, entity.size[1] + 0.1, 0.0]);
            draw.rotate_about([0.0, 0.0, 1.0], 180.0, [0.0; 3]);
        }
    }
}

impl EntityRenderer for GeoEntityRenderer {
    fn submit(&self, entity: &EntityRenderState, draw: &mut dyn BlockEntityDrawContext) -> Result<(), String> {
        // Ainda não carregou (primeiro quadro antes do client_setup/tick): nada a desenhar.
        let look = self.look_fn.as_ref().and_then(|f| f(entity));
        let model_id = look.as_ref().and_then(|l| l.model.as_deref()).unwrap_or(&self.model);
        let Some(model) = cache::model(model_id) else { return Ok(()) };
        let distance = self.lod.distance(entity.distance_to_camera_sq.sqrt() as f32, entity.living.as_ref().map_or(1.0, |l| l.scale));
        if self.lod.culls(distance) {
            super::stats::culled();
            return Ok(());
        }
        let file = self.animations.as_deref().and_then(cache::animations);
        let (mut pose, events) = self.animate(entity, &model, file.as_deref(), distance);
        let scale = entity.living.as_ref().map_or(1.0, |l| l.scale);
        let [w, h] = [self.scale[0] * scale, self.scale[1] * scale];
        if self.auto_particles {
            let yaw = entity.living.as_ref().map_or(entity.yaw, |l| l.body_rot);
            for e in &events {
                if let EventData::Particle { effect, locator, .. } = &e.data {
                    // no localizador do osso já animado; sem ele, na posição da entidade
                    let at = super::particles::locator_point(&model, &pose, locator)
                        .map_or(e.position, |p| super::particles::to_world(p, [w, h, w], 180.0 - yaw, entity.position));
                    super::particles::queue_event(effect, self.namespace(), at);
                }
            }
        }
        self.lod.apply(&model, &mut pose, distance);
        if self.auto_sounds {
            for e in &events {
                if let EventData::Sound { effect } = &e.data {
                    let id = if effect.contains(':') { effect.clone() } else { format!("{}:{effect}", self.namespace()) };
                    queue_sound(id, e.position);
                }
            }
        }
        let texture = match (&look, &self.texture_fn) {
            (Some(l), _) => l.texture.clone(),
            (None, Some(f)) => f(entity),
            (None, None) => self.texture.clone(),
        };
        let look_layers = look.map(|l| {
            let glow = l.glow.map(|sprite| Layer { sprite, glow: true, tint: 0xFFFFFF, region: None });
            glow.into_iter().chain(l.layers).collect::<Vec<_>>()
        });
        let red = self.hurt_tint && entity.living.as_ref().is_some_and(|l| l.has_red_overlay);
        let tint = if red { 0xFF9999 } else { 0xFFFFFF };

        draw.push();
        self.apply_rotations(entity, draw);
        if [w, h] != [1.0, 1.0] {
            draw.scale([w, h, w]);
        }
        let style = |_: usize, b: &GeoBone| self.bone_style_fn.as_ref().and_then(|f| f(&b.name, entity));
        let mut at_bone = |_: usize, b: &GeoBone, d: &mut dyn BlockEntityDrawContext| {
            for (name, f) in &self.at_bones {
                if *name == b.name {
                    f(entity, d);
                }
            }
        };
        let mut hooks = DrawHooks {
            style: self.bone_style_fn.as_ref().map(|_| &style as &StyleFn<'_>),
            at_bone: if self.at_bones.is_empty() { None } else { Some(&mut at_bone as &mut AtBoneFn<'_>) },
        };
        let light = draw.light();
        if self.part_light {
            draw.level_light();
        }
        // Com textura ou desenho próprio em algum osso, a transparência da pele não diz tudo.
        let plain = hooks.style.is_none() && hooks.at_bone.is_none();
        let shown = if plain { faces::of(&model, &texture, None) } else { None };
        let ok = draw_faces(draw, &model, &pose, &texture, tint, &mut hooks, shown.as_deref(), None);
        let near = self.lod.draws_layers(distance);
        for layer in look_layers.as_ref().unwrap_or(&self.layers) {
            if !near && (layer.glow || look_layers.is_none()) {
                continue;
            }
            let sprite = if layer.sprite.is_empty() { format!("{texture}_glowmask") } else { layer.sprite.clone() };
            if layer.glow {
                draw.unlit(true);
            }
            // um fio maior para não brigar com a pele
            draw.push();
            let center = [0.0, entity.size[1] * 0.5 / h.max(0.001), 0.0];
            draw.translate(center);
            draw.scale([1.002; 3]);
            draw.translate(center.map(|v| -v));
            draw_region(draw, &model, &pose, &sprite, if red { tint } else { layer.tint }, layer.region);
            draw.pop();
            if layer.glow {
                draw.unlit(false);
            }
        }
        if self.part_light {
            draw.set_light(light);
        }
        draw.pop();
        if ok { Ok(()) } else { Err(format!("[geckolib] sprite desconhecido: {texture}")) }
    }
}

// ------------------------------------------------------------------ câmera (billboard)

static CAMERA: Mutex<Option<[f64; 3]>> = Mutex::new(None);

/// Guarda onde está a câmera, para o [`GeoEntityRenderer::billboard`]. Chame no `render_frame_pre`.
/// É a câmera do quadro anterior: numa figura que só gira, a diferença não aparece.
pub fn frame(host: &dyn mod_api::ClientHost) {
    *CAMERA.lock().unwrap_or_else(|p| p.into_inner()) = host.camera().map(|c| c.position);
}

fn camera() -> Option<[f64; 3]> {
    *CAMERA.lock().unwrap_or_else(|p| p.into_inner())
}

/// O yaw de quem está em `from` olhando para `to` (0 = sul, 90 = oeste).
fn yaw_towards(from: [f64; 3], to: [f64; 3]) -> f32 {
    (from[0] - to[0]).atan2(to[2] - from[2]).to_degrees() as f32
}

/// Registra `renderer` para o tipo de entidade `entity_type` e devolve uma cópia dele, para
/// disparar animações depois (`renderer.trigger(...)`).
pub fn register_entity(
    event: &mut mod_api::RegisterEntityRenderersEvent<'_>,
    entity_type: &str,
    renderer: GeoEntityRenderer,
) -> Arc<GeoEntityRenderer> {
    let r = Arc::new(renderer);
    event.renderers.register(entity_type.into(), r.clone());
    let mut list = ENTITY_RENDERERS.write().unwrap_or_else(|p| p.into_inner());
    // um novo registro do mesmo tipo (recarga) substitui o antigo
    list.retain(|(t, _)| t != entity_type);
    list.push((entity_type.to_string(), r.clone()));
    r
}

/// Renderizadores registrados com [`register_entity`], para a sincronização de animações.
pub(crate) static ENTITY_RENDERERS: std::sync::RwLock<Vec<(String, Arc<GeoEntityRenderer>)>> = std::sync::RwLock::new(Vec::new());

// ------------------------------------------------------------------ sons de keyframe

static SOUNDS: Mutex<Vec<(String, [f64; 3])>> = Mutex::new(Vec::new());

pub(crate) fn queue_sound(id: String, at: [f64; 3]) {
    let mut q = SOUNDS.lock().unwrap_or_else(|p| p.into_inner());
    if q.len() < 256 {
        q.push((id, at));
    }
}

/// Toca os sons de keyframe pendentes. O mod-biblioteca chama no `client_tick_post`; numa
/// cópia, chame você (ou use [`super::client_tick`]).
pub fn play_sounds(host: &dyn mod_api::ClientHost) {
    let list = std::mem::take(&mut *SOUNDS.lock().unwrap_or_else(|p| p.into_inner()));
    for (id, at) in list {
        let _ = host.play_local_sound(&mod_api::SoundPlay::at(&id, mod_api::SoundSource::Neutral, at), 0);
    }
}
