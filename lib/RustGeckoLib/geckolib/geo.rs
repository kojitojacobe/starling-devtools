//! Modelo `.geo.json` (formato do Blockbench "Bedrock / GeckoLib"): leitura e montagem, como o
//! `BakedModelFactory.Builtin` do GeckoLib.
//!
//! Espaço "GeckoLib": o mesmo do Java depois da montagem. O X do Bedrock é espelhado (pivô e
//! origem com X negativo), as rotações X e Y trocam de sinal, a Z não. Pivôs ficam em pixels
//! (1/16 de bloco) e rotações em graus. Os quads já saem em blocos, prontos para o `quad` do
//! Starling: cantos na ordem dele e o retângulo de UV em texels de 16.

use super::json::{self, Json};
use std::collections::HashMap;

/// Face de um cubo (o `Direction` dos quads do GeckoLib).
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Face {
    West,
    East,
    North,
    South,
    Up,
    Down,
}

#[derive(Clone, Debug)]
pub struct GeoQuad {
    pub face: Face,
    /// Em blocos, na ordem do `quad` (topo-esq., baixo-esq., baixo-dir., topo-dir. de frente).
    pub corners: [[f32; 3]; 4],
    /// (u0, v0, u1, v1) em texels de 16 do sprite inteiro.
    pub uv: [f32; 4],
}

#[derive(Clone, Debug)]
pub struct GeoCube {
    /// Pivô da rotação própria do cubo, em pixels (X já espelhado).
    pub pivot: [f32; 3],
    /// Graus, espaço GeckoLib.
    pub rotation: [f32; 3],
    pub quads: Vec<GeoQuad>,
    /// 0.3.5: os cantos dos `quads` já estão girados por `rotation` em volta de `pivot` (feito
    /// uma vez, na leitura): o desenho não gira mais este cubo. `rotation` e `pivot` ficam
    /// guardados só como informação.
    pub prerotated: bool,
}

#[derive(Clone, Debug)]
pub struct GeoBone {
    pub name: String,
    pub parent: Option<usize>,
    pub children: Vec<usize>,
    /// Pixels, X espelhado (`GeoBone.pivotX` etc.).
    pub pivot: [f32; 3],
    /// Rotação de repouso em graus, espaço GeckoLib (a "initial snapshot").
    pub rotation: [f32; 3],
    pub cubes: Vec<GeoCube>,
    /// `neverRender`: o osso existe (para animação e localizadores) mas não é desenhado.
    pub never_render: bool,
    /// `reset` do Blockbench (guardado, sem efeito no desenho, como no GeckoLib).
    pub reset: bool,
    /// Localizadores: nome e posição em pixels no espaço do Bedrock (como no arquivo).
    pub locators: Vec<(String, [f32; 3])>,
}

#[derive(Clone, Debug)]
pub struct GeoModel {
    pub identifier: String,
    pub texture_width: f32,
    pub texture_height: f32,
    /// Pais sempre antes dos filhos.
    pub bones: Vec<GeoBone>,
    pub roots: Vec<usize>,
    by_name: HashMap<String, usize>,
}

impl GeoModel {
    pub fn bone(&self, name: &str) -> Option<usize> {
        self.by_name.get(name).copied()
    }

    pub fn bone_count(&self) -> usize {
        self.bones.len()
    }

    /// Modelo sem cubos, só com ossos soltos com esses nomes: o "esqueleto" que o animador do
    /// jogador usa para ler as animações (os ossos de verdade são os do modelo do vanilla).
    pub fn rig(names: &[&str]) -> Self {
        let bones: Vec<GeoBone> = names
            .iter()
            .map(|n| GeoBone {
                name: (*n).to_string(),
                parent: None,
                children: Vec::new(),
                pivot: [0.0; 3],
                rotation: [0.0; 3],
                cubes: Vec::new(),
                never_render: true,
                reset: false,
                locators: Vec::new(),
            })
            .collect();
        let by_name = bones.iter().enumerate().map(|(i, b)| (b.name.clone(), i)).collect();
        Self { identifier: "geckolib:rig".into(), texture_width: 16.0, texture_height: 16.0, roots: (0..bones.len()).collect(), bones, by_name }
    }
}

/// Lê um `.geo.json` (formato novo `minecraft:geometry` ou o antigo 1.8 `geometry.*`).
pub fn parse(text: &str) -> Result<GeoModel, String> {
    let root = json::parse(text)?;
    let (geo, legacy) = if let Some(list) = root.get("minecraft:geometry") {
        (list.arr().first().ok_or("minecraft:geometry vazio")?.clone(), false)
    } else if let Some((_, g)) = root.entries().iter().find(|(k, _)| k.starts_with("geometry.")) {
        (g.clone(), true)
    } else {
        return Err("arquivo sem minecraft:geometry".into());
    };
    let (identifier, tw, th) = if legacy {
        let id = root.entries().iter().find(|(k, _)| k.starts_with("geometry.")).map(|(k, _)| k.clone());
        (id.unwrap_or_default(), geo.f64_of("texturewidth").unwrap_or(64.0), geo.f64_of("textureheight").unwrap_or(64.0))
    } else {
        let d = geo.get("description").ok_or("geometria sem description")?;
        (
            d.str_of("identifier").unwrap_or_default().to_string(),
            d.f64_of("texture_width").ok_or("description sem texture_width")?,
            d.f64_of("texture_height").ok_or("description sem texture_height")?,
        )
    };
    let raw: Vec<&Json> = geo.get("bones").map(|b| b.arr().iter().collect()).unwrap_or_default();

    // Ordem: pais antes dos filhos (o GeometryTree do GeckoLib monta a árvore pelos nomes).
    let names: Vec<String> = raw.iter().enumerate().map(|(i, b)| b.str_of("name").map_or_else(|| format!("bone{i}"), str::to_string)).collect();
    let index_of: HashMap<&str, usize> = names.iter().enumerate().map(|(i, n)| (n.as_str(), i)).collect();
    let parent_raw: Vec<Option<usize>> = raw
        .iter()
        .enumerate()
        .map(|(i, b)| b.str_of("parent").and_then(|p| index_of.get(p).copied()).filter(|&p| p != i))
        .collect();
    let mut order = Vec::with_capacity(raw.len());
    let mut placed = vec![false; raw.len()];
    while order.len() < raw.len() {
        let before = order.len();
        for i in 0..raw.len() {
            if !placed[i] && parent_raw[i].is_none_or(|p| placed[p]) {
                placed[i] = true;
                order.push(i);
            }
        }
        if order.len() == before {
            // ciclo de pais: o que sobrou vira raiz
            for i in 0..raw.len() {
                if !placed[i] {
                    placed[i] = true;
                    order.push(i);
                }
            }
        }
    }
    let new_index: HashMap<usize, usize> = order.iter().enumerate().map(|(new, &old)| (old, new)).collect();

    let mut bones = Vec::with_capacity(raw.len());
    for &old in &order {
        let b = raw[old];
        let parent = parent_raw[old].map(|p| new_index[&p]);
        bones.push(bake_bone(b, names[old].clone(), parent, tw as f32, th as f32, &bones));
    }
    let mut roots = Vec::new();
    for i in 0..bones.len() {
        match bones[i].parent {
            Some(p) => bones[p].children.push(i),
            None => roots.push(i),
        }
    }
    let by_name = bones.iter().enumerate().map(|(i, b)| (b.name.clone(), i)).collect();
    Ok(GeoModel { identifier, texture_width: tw as f32, texture_height: th as f32, bones, roots, by_name })
}

fn bake_bone(b: &Json, name: String, parent: Option<usize>, tw: f32, th: f32, done: &[GeoBone]) -> GeoBone {
    let pivot = b.vec3_of("pivot").unwrap_or([0.0; 3]);
    let rot = b.vec3_of("rotation").unwrap_or([0.0; 3]);
    // inflate e mirror do osso valem para os cubos que não dizem os seus
    let inflate = b.f64_of("inflate");
    let mirror = b.bool_of("mirror").unwrap_or(false);
    let _ = done;
    let cubes = b.get("cubes").map(|c| c.arr()).unwrap_or(&[]).iter().filter_map(|c| bake_cube(c, inflate, mirror, tw, th)).collect();
    let mut locators = Vec::new();
    if let Some(l) = b.get("locators") {
        for (k, v) in l.entries() {
            let at = if v.is_obj() { v.vec3_of("offset") } else { Some([0, 1, 2].map(|i| v.arr().get(i).and_then(Json::num).unwrap_or(0.0))) };
            if let Some(at) = at {
                locators.push((k.clone(), at.map(|x| x as f32)));
            }
        }
    }
    GeoBone {
        name,
        parent,
        children: Vec::new(),
        pivot: [-pivot[0] as f32, pivot[1] as f32, pivot[2] as f32],
        rotation: [-rot[0] as f32, -rot[1] as f32, rot[2] as f32],
        cubes,
        never_render: b.bool_of("neverRender").or_else(|| b.bool_of("never_render")).unwrap_or(false),
        reset: b.bool_of("reset").unwrap_or(false),
        locators,
    }
}

/// UV de uma face: canto (u, v), tamanho e rotação em passos de 90°.
struct FaceUv {
    uv: [f32; 2],
    size: [f32; 2],
    rotation: u8,
}

fn bake_cube(c: &Json, bone_inflate: Option<f64>, bone_mirror: bool, tw: f32, th: f32) -> Option<GeoCube> {
    let size = c.vec3_of("size")?;
    let origin = c.vec3_of("origin").unwrap_or([0.0; 3]);
    let pivot = c.vec3_of("pivot").unwrap_or([0.0; 3]);
    let rot = c.vec3_of("rotation").unwrap_or([0.0; 3]);
    let mirror = c.bool_of("mirror").unwrap_or(bone_mirror);
    let inflate = (c.f64_of("inflate").or(bone_inflate).unwrap_or(0.0) / 16.0) as f32;

    let o = [(-(origin[0] + size[0]) / 16.0) as f32, (origin[1] / 16.0) as f32, (origin[2] / 16.0) as f32];
    let s = size.map(|v| (v / 16.0) as f32);
    let (x0, y0, z0) = (o[0] - inflate, o[1] - inflate, o[2] - inflate);
    let (x1, y1, z1) = (o[0] + s[0] + inflate, o[1] + s[1] + inflate, o[2] + s[2] + inflate);
    // Nomes do VertexSet do GeckoLib.
    let blb = [x0, y0, z0];
    let brb = [x0, y0, z1];
    let tlb = [x0, y1, z0];
    let trb = [x0, y1, z1];
    let tlf = [x1, y1, z0];
    let trf = [x1, y1, z1];
    let blf = [x1, y0, z0];
    let brf = [x1, y0, z1];
    let west = [trb, tlb, blb, brb];
    let east = [tlf, trf, brf, blf];
    let north = [tlb, tlf, blf, blb];
    let south = [trf, trb, brb, brf];
    let up = [trb, trf, tlf, tlb];
    let down = [blb, blf, brf, brb];

    let uv_json = c.get("uv");
    let box_uv = !uv_json.is_some_and(Json::is_obj);
    let mut quads = Vec::with_capacity(6);
    for face in [Face::West, Face::East, Face::North, Face::South, Face::Up, Face::Down] {
        let verts = match face {
            Face::West => if mirror { east } else { west },
            Face::East => if mirror { west } else { east },
            Face::North => north,
            Face::South => south,
            Face::Up => if mirror && !box_uv { down } else { up },
            Face::Down => if mirror && !box_uv { up } else { down },
        };
        let fuv = if box_uv {
            let base = uv_json.map(|u| u.arr()).unwrap_or(&[]);
            let u = base.first().and_then(Json::num).unwrap_or(0.0) as f32;
            let v = base.get(1).and_then(Json::num).unwrap_or(0.0) as f32;
            let [sx, sy, sz] = size.map(|x| x.floor() as f32);
            let (at, sz2) = match face {
                Face::West => ([u + sz + sx, v + sz], [sz, sy]),
                Face::East => ([u, v + sz], [sz, sy]),
                Face::North => ([u + sz, v + sz], [sx, sy]),
                Face::South => ([u + sz + sx + sz, v + sz], [sx, sy]),
                Face::Up => ([u + sz, v], [sx, sz]),
                Face::Down => ([u + sz + sx, v + sz], [sx, -sz]),
            };
            FaceUv { uv: at, size: sz2, rotation: 0 }
        } else {
            let key = match face {
                Face::West => "west",
                Face::East => "east",
                Face::North => "north",
                Face::South => "south",
                Face::Up => "up",
                Face::Down => "down",
            };
            let Some(f) = uv_json.and_then(|u| u.get(key)) else { continue };
            let pair = |k: &str| {
                let a = f.get(k).map(|x| x.arr()).unwrap_or(&[]);
                [a.first().and_then(Json::num).unwrap_or(0.0) as f32, a.get(1).and_then(Json::num).unwrap_or(0.0) as f32]
            };
            let r = f.f64_of("uv_rotation").unwrap_or(0.0) as i64;
            FaceUv { uv: pair("uv"), size: pair("uv_size"), rotation: (r.rem_euclid(360) / 90) as u8 }
        };
        if let Some(q) = build_quad(face, verts, &fuv, tw, th, mirror) {
            quads.push(q);
        }
    }
    let pivot = [-pivot[0] as f32, pivot[1] as f32, pivot[2] as f32];
    let rotation = [-rot[0] as f32, -rot[1] as f32, rot[2] as f32];
    let prerotated = rotation != [0.0; 3];
    if prerotated {
        let p = pivot.map(|v| v / 16.0);
        for q in &mut quads {
            for c in &mut q.corners {
                *c = rotate_about_pivot(*c, rotation, p);
            }
        }
    }
    Some(GeoCube { pivot, rotation, quads, prerotated })
}

/// `GeoQuad.build` do GeckoLib, depois convertido para o `quad` do Starling (cantos + retângulo).
fn build_quad(face: Face, verts: [[f32; 3]; 4], f: &FaceUv, tw: f32, th: f32, mirror: bool) -> Option<GeoQuad> {
    // Face sem área (cubo plano): não aparece de nenhum lado.
    let e1 = sub(verts[1], verts[0]);
    let e2 = sub(verts[3], verts[0]);
    let n = cross(e1, e2);
    if n[0].abs() + n[1].abs() + n[2].abs() < 1.0e-9 {
        return None;
    }
    let mut u = f.uv[0] / tw;
    let v = f.uv[1] / th;
    let mut uw = (f.uv[0] + f.size[0]) / tw;
    let vh = (f.uv[1] + f.size[1]) / th;
    if !mirror {
        std::mem::swap(&mut u, &mut uw);
    }
    let uvs: [[f32; 2]; 4] = match f.rotation {
        1 => [[uw, v], [uw, vh], [u, vh], [u, v]],
        2 => [[uw, vh], [u, vh], [u, v], [uw, v]],
        3 => [[u, vh], [u, v], [uw, v], [uw, vh]],
        _ => [[u, v], [uw, v], [uw, vh], [u, vh]],
    };
    // O `quad` dá (u0,v0) ao 1º canto, (u0,v1) ao 2º, (u1,v1) ao 3º e (u1,v0) ao 4º: começa no
    // canto cuja aresta seguinte mantém o mesmo u. Girar a ordem não muda o lado da frente.
    let k = if uvs[0][0] == uvs[1][0] { 0 } else { 1 };
    let at = |i: usize| (k + i) % 4;
    let corners = [verts[at(0)], verts[at(1)], verts[at(2)], verts[at(3)]];
    let uv = [uvs[at(0)][0] * 16.0, uvs[at(0)][1] * 16.0, uvs[at(2)][0] * 16.0, uvs[at(2)][1] * 16.0];
    Some(GeoQuad { face, corners, uv })
}

/// O que o desenho fazia a cada quadro com um cubo girado (`rotate_zyx` do `render.rs`: Z,
/// depois Y, depois X na pilha, em volta de `pivot`), aplicado a um ponto: `Rz·Ry·Rx` em volta
/// do pivô, no sentido anti-horário visto da ponta positiva do eixo (o `rotate_about`).
pub(crate) fn rotate_about_pivot(v: [f32; 3], degrees: [f32; 3], pivot: [f32; 3]) -> [f32; 3] {
    let [a, b, c] = degrees.map(f32::to_radians);
    let [mut x, mut y, mut z] = sub(v, pivot);
    if a != 0.0 {
        let (s, k) = a.sin_cos();
        (y, z) = (y * k - z * s, y * s + z * k);
    }
    if b != 0.0 {
        let (s, k) = b.sin_cos();
        (x, z) = (x * k + z * s, -x * s + z * k);
    }
    if c != 0.0 {
        let (s, k) = c.sin_cos();
        (x, y) = (x * k - y * s, x * s + y * k);
    }
    [x + pivot[0], y + pivot[1], z + pivot[2]]
}

fn sub(a: [f32; 3], b: [f32; 3]) -> [f32; 3] {
    [a[0] - b[0], a[1] - b[1], a[2] - b[2]]
}

fn cross(a: [f32; 3], b: [f32; 3]) -> [f32; 3] {
    [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
}

#[cfg(test)]
mod tests {
    use super::*;

    const CUBE: &str = r#"{
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": "geometry.t", "texture_width": 64, "texture_height": 64},
            "bones": [
                {"name": "body", "pivot": [0, 0, 0], "cubes": [{"origin": [-4, 0, -2], "size": [8, 12, 4], "uv": [16, 16]}]},
                {"name": "head", "parent": "body", "pivot": [0, 12, 0], "rotation": [10, 20, 30],
                 "cubes": [{"origin": [-4, 12, -4], "size": [8, 8, 8], "uv": {"north": {"uv": [8, 8], "uv_size": [8, 8], "uv_rotation": 90}}}]}
            ]
        }]
    }"#;

    #[test]
    fn bakes() {
        let m = parse(CUBE).unwrap();
        assert_eq!(m.bones.len(), 2);
        assert_eq!(m.bones[1].parent, Some(0));
        assert_eq!(m.bones[0].children, vec![1]);
        assert_eq!(m.bones[1].rotation, [-10.0, -20.0, 30.0]);
        assert_eq!(m.bones[0].cubes[0].quads.len(), 6);
        assert_eq!(m.bones[1].cubes[0].quads.len(), 1);
        // north de caixa: u de 20 a 28, v de 20 a 32 (texels de 64 → 16)
        let n = m.bones[0].cubes[0].quads.iter().find(|q| q.face == Face::North).unwrap();
        let mut us = [n.uv[0], n.uv[2]];
        us.sort_by(f32::total_cmp);
        assert_eq!(us, [5.0, 7.0]);
        // cantos x espelhados: de -0.25 a 0.25
        assert!(n.corners.iter().all(|c| c[2] == -2.0 / 16.0));
    }

    /// 0.3.5: os cantos pré-girados batem com a pilha antiga (girar Z, Y e X em volta do pivô),
    /// conferida aqui com matrizes montadas de outro jeito.
    #[test]
    fn cubo_pre_girado_igual_a_pilha() {
        type M = [[f64; 4]; 4];
        let mul = |a: &M, b: &M| -> M { std::array::from_fn(|i| std::array::from_fn(|j| (0..4).map(|k| a[i][k] * b[k][j]).sum())) };
        let rot = |eixo: usize, g: f64| -> M {
            let (s, c) = g.to_radians().sin_cos();
            let mut m = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0]];
            let (i, j) = match eixo { 0 => (1, 2), 1 => (2, 0), _ => (0, 1) };
            m[i][i] = c;
            m[i][j] = -s;
            m[j][i] = s;
            m[j][j] = c;
            m
        };
        let trans = |t: [f64; 3]| -> M { [[1.0, 0.0, 0.0, t[0]], [0.0, 1.0, 0.0, t[1]], [0.0, 0.0, 1.0, t[2]], [0.0, 0.0, 0.0, 1.0]] };
        let geo = r#"{"minecraft:geometry": [{"description": {"identifier": "g", "texture_width": 32, "texture_height": 32},
            "bones": [{"name": "b", "pivot": [0, 0, 0], "cubes": [
                {"origin": [-2, 1, -3], "size": [4, 5, 6], "uv": [0, 0], "pivot": [1, 3, -1], "rotation": [22.5, -40, 75]},
                {"origin": [0, 0, 0], "size": [2, 2, 2], "uv": [0, 0]}]}]}]}"#;
        let girado = parse(geo).unwrap();
        let sem = parse(&geo.replace(r#", "rotation": [22.5, -40, 75]"#, "")).unwrap();
        let c = &girado.bones[0].cubes[0];
        assert!(c.prerotated && !girado.bones[0].cubes[1].prerotated);
        let p = c.pivot.map(|v| f64::from(v) / 16.0);
        let r = c.rotation.map(f64::from);
        // a pilha antiga: translate(p) · Rz · Ry · Rx · translate(-p)
        let m = mul(&mul(&mul(&mul(&trans(p), &rot(2, r[2])), &rot(1, r[1])), &rot(0, r[0])), &trans(p.map(|v| -v)));
        for (q, q0) in c.quads.iter().zip(&sem.bones[0].cubes[0].quads) {
            for (a, b) in q.corners.iter().zip(&q0.corners) {
                let v = [f64::from(b[0]), f64::from(b[1]), f64::from(b[2]), 1.0];
                let w: [f64; 3] = std::array::from_fn(|i| (0..4).map(|k| m[i][k] * v[k]).sum());
                for i in 0..3 {
                    assert!((f64::from(a[i]) - w[i]).abs() < 1e-5, "{a:?} {w:?}");
                }
            }
        }
    }
}
