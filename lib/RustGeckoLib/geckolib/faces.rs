//! Faces que aparecem de verdade (0.6.0): descobre, pela transparência do PNG, quais faces de um
//! modelo têm algum pixel visível, e o desenho pula as outras. Numa camada de brilho que só
//! acende os olhos, sobram as poucas faces dos olhos, e não o modelo inteiro outra vez.
//!
//! É automático nos renderizadores da biblioteca. Enquanto o PNG não foi lido (o primeiro tick),
//! ou se ele é animado (`.mcmeta`), tudo é desenhado como antes: na dúvida, a face fica.

use super::geo::{GeoModel, GeoQuad};
use mod_api::ClientHost;
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

/// Onde o PNG tem pixel visível.
struct Alpha {
    width: usize,
    height: usize,
    seen: Vec<bool>,
}

enum Image {
    Wanted,
    Ready(Arc<Alpha>),
    /// Não existe, não deu para ler, ou é animado: desenha todas as faces.
    Whole,
}

/// As faces de um modelo que aparecem com um certo sprite.
#[derive(Debug, PartialEq)]
pub(crate) struct Faces {
    /// Por osso: ele ou algum descendente tem face visível.
    branch: Vec<bool>,
    /// Por osso e cubo: um bit por face, na ordem de `GeoCube::quads`.
    quads: Vec<Vec<u32>>,
}

impl Faces {
    pub(crate) fn branch(&self, bone: usize) -> bool {
        self.branch.get(bone).copied().unwrap_or(true)
    }

    pub(crate) fn quads(&self, bone: usize, cube: usize) -> u32 {
        self.quads.get(bone).and_then(|b| b.get(cube)).copied().unwrap_or(u32::MAX)
    }
}

#[derive(Default)]
struct Store {
    images: HashMap<String, Image>,
    /// (endereço do modelo, sprite). O modelo fica guardado para o endereço não ser reaproveitado.
    faces: HashMap<(usize, String), (Arc<GeoModel>, Arc<Faces>)>,
}

static STORE: Mutex<Option<Store>> = Mutex::new(None);

/// As faces visíveis de `model` com `sprite`; `None` = ainda não se sabe, desenhe todas.
/// Com `region`, o sprite é só aquele pedaço da textura, e as faces de fora dele não contam.
pub(crate) fn of(model: &Arc<GeoModel>, sprite: &str, region: Option<[f32; 4]>) -> Option<Arc<Faces>> {
    let mut g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    let store = g.get_or_insert_with(Store::default);
    let alpha = match store.images.get(sprite) {
        Some(Image::Ready(a)) => a.clone(),
        Some(_) => return None,
        None => {
            store.images.insert(sprite.to_string(), Image::Wanted);
            return None;
        }
    };
    let key = (Arc::as_ptr(model) as usize, sprite.to_string());
    let entry = store.faces.entry(key).or_insert_with(|| (model.clone(), Arc::new(measure(model, &alpha, region))));
    Some(entry.1.clone())
}

/// Recarga de recursos: os PNG e os modelos podem ter mudado.
pub(crate) fn reload() {
    *STORE.lock().unwrap_or_else(|p| p.into_inner()) = None;
}

/// A cada tick do cliente: lê os PNG pedidos.
pub(crate) fn tick(host: &dyn ClientHost) {
    let mut g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    let Some(store) = g.as_mut() else { return };
    for (sprite, image) in &mut store.images {
        if matches!(image, Image::Wanted) {
            *image = match super::texture::still_image(host, sprite) {
                Some((w, h, rgba)) => Image::Ready(Arc::new(alpha_of(w, h, &rgba))),
                None => Image::Whole,
            };
        }
    }
}

fn alpha_of(width: u32, height: u32, rgba: &[u8]) -> Alpha {
    Alpha { width: width as usize, height: height as usize, seen: rgba.chunks_exact(4).map(|p| p[3] > 0).collect() }
}

/// A UV de uma face na textura inteira, passada para o sprite que é só o pedaço `region`.
pub(crate) fn within(uv: [f32; 4], region: [f32; 4]) -> [f32; 4] {
    let [x0, y0, x1, y1] = region;
    let (w, h) = ((x1 - x0).max(1.0e-6), (y1 - y0).max(1.0e-6));
    [(uv[0] - x0) / w * 16.0, (uv[1] - y0) / h * 16.0, (uv[2] - x0) / w * 16.0, (uv[3] - y0) / h * 16.0]
}

fn measure(model: &GeoModel, alpha: &Alpha, region: Option<[f32; 4]>) -> Faces {
    let quads: Vec<Vec<u32>> = model
        .bones
        .iter()
        .map(|b| {
            b.cubes
                .iter()
                .map(|c| {
                    // mais de 32 faces num cubo não existe no formato; as de sobra ficam sempre
                    let mut bits = if c.quads.len() > 32 { u32::MAX } else { 0 };
                    for (i, q) in c.quads.iter().enumerate().take(32) {
                        if !flat(q) && shows(q, alpha, region) {
                            bits |= 1 << i;
                        }
                    }
                    bits
                })
                .collect()
        })
        .collect();
    let mut branch: Vec<bool> = quads.iter().map(|b| b.iter().any(|&bits| bits != 0)).collect();
    // os pais vêm sempre antes dos filhos: de trás para a frente, cada um avisa o pai
    for i in (0..model.bones.len()).rev() {
        if branch[i] && let Some(p) = model.bones[i].parent {
            branch[p] = true;
        }
    }
    Faces { branch, quads }
}

/// Face sem área (as laterais de um cubo de espessura zero).
fn flat(q: &GeoQuad) -> bool {
    let [a, b, c, d] = q.corners;
    let sub = |p: [f32; 3], q: [f32; 3]| [p[0] - q[0], p[1] - q[1], p[2] - q[2]];
    let (u, v) = (sub(c, a), sub(d, b));
    let n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
    n.iter().map(|x| x * x).sum::<f32>() < 1.0e-14
}

fn shows(q: &GeoQuad, alpha: &Alpha, region: Option<[f32; 4]>) -> bool {
    let [u0, v0, u1, v1] = region.map_or(q.uv, |r| within(q.uv, r));
    if region.is_some() && ![u0, v0, u1, v1].iter().all(|v| (-0.01..=16.01).contains(v)) {
        return false; // a face não cabe no pedaço
    }
    if !q.uv.iter().all(|v| v.is_finite()) {
        return true;
    }
    // pelo menos o texel onde a face começa, mesmo quando o retângulo tem largura zero
    let span = |a: f32, b: f32, size: usize| {
        let (lo, hi) = (a.min(b) / 16.0 * size as f32, a.max(b) / 16.0 * size as f32);
        let from = (lo + 0.001).floor().max(0.0) as usize;
        let to = ((hi - 0.001).ceil().max(0.0) as usize).max(from + 1);
        (from, to)
    };
    let (x0, x1) = span(u0, u1, alpha.width);
    let (y0, y1) = span(v0, v1, alpha.height);
    let (x1, y1) = if region.is_some() { (x1.min(alpha.width), y1.min(alpha.height)) } else { (x1, y1) };
    if x1 > alpha.width || y1 > alpha.height {
        return true; // fora da imagem: não dá para saber
    }
    (y0..y1).any(|y| alpha.seen[y * alpha.width + x0..y * alpha.width + x1].contains(&true))
}

#[cfg(test)]
mod tests {
    use super::*;

    const GEO: &str = r#"{"format_version":"1.12.0","minecraft:geometry":[{"description":{"identifier":"geometry.t",
        "texture_width":16,"texture_height":16},"bones":[
        {"name":"body","pivot":[0,0,0],"cubes":[{"origin":[0,0,0],"size":[2,2,2],"uv":[0,0]}]},
        {"name":"neck","parent":"body","pivot":[0,0,0]},
        {"name":"head","parent":"neck","pivot":[0,0,0],"cubes":[{"origin":[0,4,0],"size":[2,2,2],"uv":[8,8]}]},
        {"name":"wing","parent":"body","pivot":[0,0,0],"cubes":[{"origin":[0,4,0],"size":[2,2,0],"uv":[0,8]}]}]}]}"#;

    fn image(pixels: &[(usize, usize)]) -> Alpha {
        let mut rgba = vec![0u8; 16 * 16 * 4];
        for (x, y) in pixels {
            rgba[(y * 16 + x) * 4 + 3] = 255;
        }
        alpha_of(16, 16, &rgba)
    }

    #[test]
    fn so_a_face_com_pixel_e_os_pais_dela() {
        let m = super::super::geo::parse(GEO).unwrap();
        // um pixel na frente da cabeça (uv 8,8: a frente começa em x 10, y 10)
        let f = measure(&m, &image(&[(10, 10)]), None);
        assert_eq!(f.quads(2, 0).count_ones(), 1);
        assert_eq!(f.quads(0, 0), 0);
        assert_eq!([0, 1, 2, 3].map(|i| f.branch(i)), [true, true, true, false]);
    }

    #[test]
    fn imagem_vazia_nao_desenha_e_cheia_so_tira_face_sem_area() {
        let m = super::super::geo::parse(GEO).unwrap();
        assert!(!measure(&m, &image(&[]), None).branch(0));
        let all: Vec<_> = (0..256).map(|i| (i % 16, i / 16)).collect();
        let f = measure(&m, &image(&all), None);
        assert_eq!(f.quads(0, 0).count_ones(), 6);
        assert_eq!(f.quads(3, 0).count_ones(), 2); // a folha só tem frente e verso
    }

    #[test]
    fn recorte_so_conta_as_faces_que_cabem_nele() {
        let m = super::super::geo::parse(GEO).unwrap();
        // o recorte é a metade de baixo à direita (8..16): só a cabeça mora lá
        let half = || {
            let mut rgba = vec![0u8; 8 * 8 * 4];
            rgba[(2 * 8 + 2) * 4 + 3] = 255; // o mesmo pixel 10,10 da textura inteira
            alpha_of(8, 8, &rgba)
        };
        let f = measure(&m, &half(), Some([8.0, 8.0, 16.0, 16.0]));
        assert_eq!(f.quads(2, 0).count_ones(), 1);
        assert_eq!([0, 1, 2, 3].map(|i| f.branch(i)), [true, true, true, false]);
        assert_eq!(within([10.0, 10.0, 12.0, 12.0], [8.0, 8.0, 16.0, 16.0]), [4.0, 4.0, 8.0, 8.0]);
    }
}
