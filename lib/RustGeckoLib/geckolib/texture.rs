//! Tipo de render e texturas animadas (o `getRenderType` e o `AnimatableTexture` do GeckoLib).
//!
//! Por padrão o modelo é desenhado com os sprites do atlas do Starling (`draw.quad`), que já
//! anima um PNG com `.png.mcmeta`. Para escolher o tipo de render (sólido, recorte ou
//! translúcido, como `RenderType.entityTranslucent`), a textura vira uma *textura dinâmica* do
//! Starling: este módulo lê o PNG do pacote de recursos, decodifica e envia ao jogo; se houver
//! `.png.mcmeta`, troca os quadros a cada tick (com `interpolate`, mistura os quadros).
//!
//! ```ignore
//! GeoEntityRenderer::defaulted("mymod", "fantasma").render_type(RenderType::Translucent)
//! // ou, para qualquer sprite (camadas, `bone_style`):
//! geckolib::texture::set_render_type("mymod:entity/fantasma_aura", RenderType::Translucent);
//! ```

use super::json::{self, Json};
use mod_api::prelude::ResourcesHost;
use mod_api::{ClientHost, Identifier, PackType, RenderTypeRef};
use std::collections::{HashMap, HashSet};
use std::io::Read;
use std::sync::Mutex;

/// Como os texels são misturados com o que está atrás (`RenderTypes.entity*` do vanilla).
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub enum RenderType {
    /// `entitySolid`: opaco (dê uma textura sem transparência).
    Solid,
    /// `entityCutout`: texels com alfa abaixo de 0,1 somem (o padrão do GeckoLib).
    Cutout,
    /// `entityTranslucent`: mistura pelo alfa (vidro, fantasmas, gosma).
    Translucent,
}

struct Anim {
    size: [u32; 2],
    frames: Vec<Vec<u8>>,
    /// (quadro, ticks) na ordem do `.mcmeta`.
    seq: Vec<(usize, u32)>,
    total: u32,
    interpolate: bool,
}

enum State {
    Pending,
    Failed,
    Ready { id: Identifier, render: RenderTypeRef, anim: Option<Anim>, shown: (usize, u32) },
}

struct Tex {
    kind: RenderType,
    state: State,
}

#[derive(Default)]
struct Store {
    textures: HashMap<String, Tex>,
    /// Ids de textura dinâmica já criados (uma recarga atualiza em vez de criar de novo).
    created: HashSet<String>,
}

static STORE: Mutex<Option<Store>> = Mutex::new(None);

/// Desenha o sprite `sprite` (`mymod:entity/coisa`) com o tipo de render `kind`, em todo
/// modelo da biblioteca que o usar. A textura fica pronta no tick seguinte do cliente.
pub fn set_render_type(sprite: &str, kind: RenderType) {
    let mut g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    let store = g.get_or_insert_with(Store::default);
    match store.textures.get_mut(sprite) {
        Some(t) if t.kind == kind => {}
        Some(t) => {
            t.kind = kind;
            t.state = State::Pending;
        }
        None => {
            store.textures.insert(sprite.to_string(), Tex { kind, state: State::Pending });
        }
    }
}

/// O atlas do jogo só recebe `textures/entity/` (e `particle/`, `mob_effect/`, `gui/`) dos mods: um
/// sprite de outra pasta é descartado sem aviso e o modelo fica invisível. Avisa no registro.
pub(crate) fn check_folder(sprite: &str) {
    if !in_atlas(sprite) {
        eprintln!("[geckolib] {sprite}: ponha o PNG em assets/<mod>/textures/entity/; fora dali o jogo não o carrega e nada é desenhado");
    }
}

fn in_atlas(sprite: &str) -> bool {
    match sprite.split_once(':') {
        Some((ns, path)) if ns != "minecraft" => ["entity/", "particle/", "mob_effect/", "gui/"].iter().any(|f| path.starts_with(f)),
        _ => true,
    }
}

/// O tipo de render pronto para `sprite`, se ele foi pedido com [`set_render_type`].
pub(crate) fn lookup(sprite: &str) -> Option<RenderTypeRef> {
    let g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    let t = g.as_ref()?.textures.get(sprite)?;
    match &t.state {
        State::Ready { render, .. } => Some(render.clone()),
        _ => None,
    }
}

/// Recarga de recursos: relê os PNG e resolve os tipos de render de novo.
pub(crate) fn reload() {
    let mut g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    if let Some(store) = g.as_mut() {
        for t in store.textures.values_mut() {
            t.state = State::Pending;
        }
    }
}

/// A cada tick do cliente: cria as texturas pedidas e avança as animadas.
pub(crate) fn tick(host: &mut dyn ClientHost) {
    let mut g = STORE.lock().unwrap_or_else(|p| p.into_inner());
    let Some(store) = g.as_mut() else { return };
    let now = super::client_ticks();
    let Store { textures, created } = store;
    for (sprite, t) in textures.iter_mut() {
        if matches!(t.state, State::Pending) {
            t.state = match prepare(host, sprite, t.kind, created) {
                Ok(s) => s,
                Err(e) => {
                    eprintln!("[geckolib] textura {sprite}: {e}");
                    State::Failed
                }
            };
        }
        if let State::Ready { id, anim: Some(a), shown, .. } = &mut t.state {
            let (frame, next, mix) = a.at(now);
            let want = (frame, if a.interpolate { mix } else { 0 });
            if want != *shown {
                *shown = want;
                let pixels = if want.1 == 0 { a.frames[frame].clone() } else { blend(&a.frames[frame], &a.frames[next], want.1) };
                let _ = host.update_dynamic_texture(id, a.size[0], a.size[1], &pixels);
            }
        }
    }
}

impl Anim {
    /// Quadro atual, o próximo e quanto (0..256) já andou para ele.
    fn at(&self, tick: u64) -> (usize, usize, u32) {
        let mut t = (tick % u64::from(self.total.max(1))) as u32;
        for (i, &(frame, len)) in self.seq.iter().enumerate() {
            if t < len {
                let next = self.seq[(i + 1) % self.seq.len()].0;
                return (frame, next, t * 256 / len.max(1));
            }
            t -= len;
        }
        (self.seq[0].0, self.seq[0].0, 0)
    }
}

fn blend(a: &[u8], b: &[u8], mix: u32) -> Vec<u8> {
    a.iter().zip(b).map(|(&x, &y)| ((u32::from(x) * (256 - mix) + u32::from(y) * mix) >> 8) as u8).collect()
}

/// `mymod:entity/coisa` → `mymod:textures/entity/coisa.png`.
fn file_of(sprite: &str) -> String {
    let (ns, path) = sprite.split_once(':').unwrap_or(("minecraft", sprite));
    format!("{ns}:textures/{path}.png")
}

fn read<H: ResourcesHost + ?Sized>(host: &H, id: &str) -> Result<Option<Vec<u8>>, String> {
    let ident = Identifier::parse(id).map_err(|e| format!("{e:?}"))?;
    match host.open_resource(PackType::ClientResources, &ident) {
        Ok(Some(mut r)) => {
            let mut bytes = Vec::new();
            r.read_to_end(&mut bytes).map_err(|e| e.to_string())?;
            Ok(Some(bytes))
        }
        Ok(None) => Ok(None),
        Err(e) => Err(format!("{e:?}")),
    }
}

fn prepare(host: &mut dyn ClientHost, sprite: &str, kind: RenderType, created: &mut HashSet<String>) -> Result<State, String> {
    let file = file_of(sprite);
    let png = read(&*host, &file)?.ok_or_else(|| format!("{file} não existe"))?;
    let (w, h, rgba) = decode_png(&png)?;
    let anim = match read(&*host, &format!("{file}.mcmeta"))? {
        Some(meta) => parse_mcmeta(&String::from_utf8_lossy(&meta), w, h, &rgba)?,
        None => None,
    };
    let (size, first) = match &anim {
        Some(a) => (a.size, a.frames[a.seq[0].0].clone()),
        None => ([w, h], rgba),
    };
    // O id tem de ser de um namespace do mod que chama: o do sprite (núcleo copiado) ou o da
    // biblioteca (mod-biblioteca).
    let (ns, path) = sprite.split_once(':').unwrap_or(("minecraft", sprite));
    let mut last = String::new();
    for owner in [ns, "rustgeckolib"] {
        let text = format!("{owner}:geckolib/{ns}/{path}");
        let Ok(id) = Identifier::parse(&text) else { continue };
        let made = if created.contains(&text) {
            host.update_dynamic_texture(&id, size[0], size[1], &first)
        } else {
            host.create_dynamic_texture(&id, size[0], size[1], 1, &first)
        };
        match made {
            Ok(()) => {
                created.insert(text);
                let assets = host.render_assets();
                let render = match kind {
                    RenderType::Solid => assets.entity_solid(&id),
                    RenderType::Cutout => assets.entity_cutout(&id),
                    RenderType::Translucent => assets.entity_translucent(&id),
                }
                .map_err(|e| format!("{e:?}"))?;
                return Ok(State::Ready { id, render, anim, shown: (usize::MAX, 0) });
            }
            Err(e) => last = format!("{e:?}"),
        }
    }
    Err(format!("textura dinâmica recusada: {last}"))
}

/// Os pixels RGBA do PNG de `sprite`; `None` se ele não existe, não dá para ler ou é animado.
pub(crate) fn still_image(host: &dyn ClientHost, sprite: &str) -> Option<(u32, u32, Vec<u8>)> {
    let file = file_of(sprite);
    let (w, h, rgba) = decode_png(&read(host, &file).ok()??).ok()?;
    match read(host, &format!("{file}.mcmeta")).ok()? {
        Some(meta) if json::parse(&String::from_utf8_lossy(&meta)).ok()?.get("animation").is_some() => None,
        _ => Some((w, h, rgba)),
    }
}

/// O `animation` de um `.png.mcmeta` (formato do vanilla, o mesmo que o GeckoLib lê).
fn parse_mcmeta(text: &str, w: u32, h: u32, rgba: &[u8]) -> Result<Option<Anim>, String> {
    let root = json::parse(text)?;
    let Some(a) = root.get("animation") else { return Ok(None) };
    let side = w.min(h);
    let fw = a.f64_of("width").map_or(side, |v| v as u32).max(1);
    let fh = a.f64_of("height").map_or(side, |v| v as u32).max(1);
    let (cols, rows) = (w / fw, h / fh);
    let count = (cols * rows) as usize;
    if count == 0 {
        return Err("quadro maior que a imagem".into());
    }
    let mut frames = Vec::with_capacity(count);
    for i in 0..count as u32 {
        let (fx, fy) = ((i % cols) * fw, (i / cols) * fh);
        let mut f = Vec::with_capacity((fw * fh * 4) as usize);
        for y in fy..fy + fh {
            let start = ((y * w + fx) * 4) as usize;
            f.extend_from_slice(&rgba[start..start + (fw * 4) as usize]);
        }
        frames.push(f);
    }
    let frametime = a.f64_of("frametime").map_or(1, |v| v as u32).max(1);
    let mut seq = Vec::new();
    for f in a.get("frames").map(Json::arr).unwrap_or(&[]) {
        let (index, time) = match f {
            Json::Num(n) => (*n as usize, frametime),
            _ => (f.f64_of("index").unwrap_or(0.0) as usize, f.f64_of("time").map_or(frametime, |v| v as u32).max(1)),
        };
        if index < count {
            seq.push((index, time));
        }
    }
    if seq.is_empty() {
        seq = (0..count).map(|i| (i, frametime)).collect();
    }
    let total = seq.iter().map(|s| s.1).sum();
    let interpolate = a.bool_of("interpolate").unwrap_or(false);
    Ok(Some(Anim { size: [fw, fh], frames, seq, total, interpolate }))
}

// ------------------------------------------------------------------ PNG

/// Decodifica um PNG (8 bits por canal, ou paleta de 1 a 8 bits; sem entrelaçamento) em RGBA8.
pub fn decode_png(data: &[u8]) -> Result<(u32, u32, Vec<u8>), String> {
    if data.len() < 8 || &data[..8] != b"\x89PNG\r\n\x1a\n" {
        return Err("não é PNG".into());
    }
    let (mut w, mut h, mut depth, mut color) = (0u32, 0u32, 0u8, 0u8);
    let (mut palette, mut trns, mut idat) = (Vec::new(), Vec::new(), Vec::new());
    let mut p = 8;
    while p + 8 <= data.len() {
        let len = u32::from_be_bytes([data[p], data[p + 1], data[p + 2], data[p + 3]]) as usize;
        let kind = &data[p + 4..p + 8];
        let body = data.get(p + 8..p + 8 + len).ok_or("PNG cortado")?;
        match kind {
            b"IHDR" => {
                w = u32::from_be_bytes([body[0], body[1], body[2], body[3]]);
                h = u32::from_be_bytes([body[4], body[5], body[6], body[7]]);
                depth = body[8];
                color = body[9];
                if body[12] != 0 {
                    return Err("PNG entrelaçado não é suportado".into());
                }
            }
            b"PLTE" => palette = body.to_vec(),
            b"tRNS" => trns = body.to_vec(),
            b"IDAT" => idat.extend_from_slice(body),
            b"IEND" => break,
            _ => {}
        }
        p += 12 + len;
    }
    let channels: u32 = match color {
        0 => 1,
        2 => 3,
        3 => 1,
        4 => 2,
        6 => 4,
        _ => return Err(format!("tipo de cor {color}")),
    };
    if depth != 8 && !(color == 3 && matches!(depth, 1 | 2 | 4)) {
        return Err(format!("{depth} bits por canal não é suportado (use 8)"));
    }
    if w == 0 || h == 0 || idat.len() < 2 {
        return Err("PNG vazio".into());
    }
    let raw = inflate(&idat[2..])?;
    let stride = ((w * channels * u32::from(depth)).div_ceil(8)) as usize;
    let bpp = ((channels * u32::from(depth)) / 8).max(1) as usize;
    if raw.len() < (stride + 1) * h as usize {
        return Err("dados do PNG curtos".into());
    }
    let mut img = vec![0u8; stride * h as usize];
    for y in 0..h as usize {
        let filter = raw[y * (stride + 1)];
        let src = &raw[y * (stride + 1) + 1..(y + 1) * (stride + 1)];
        let (done, row) = img.split_at_mut(y * stride);
        let row = &mut row[..stride];
        let up = if y > 0 { &done[(y - 1) * stride..] } else { &[][..] };
        for x in 0..stride {
            let a = if x >= bpp { row[x - bpp] } else { 0 };
            let b = up.get(x).copied().unwrap_or(0);
            let c = if x >= bpp { up.get(x - bpp).copied().unwrap_or(0) } else { 0 };
            let pred = match filter {
                0 => 0,
                1 => a,
                2 => b,
                3 => ((u16::from(a) + u16::from(b)) / 2) as u8,
                4 => paeth(a, b, c),
                f => return Err(format!("filtro {f}")),
            };
            row[x] = src[x].wrapping_add(pred);
        }
    }
    let mut out = Vec::with_capacity((w * h * 4) as usize);
    for y in 0..h as usize {
        let row = &img[y * stride..(y + 1) * stride];
        for x in 0..w as usize {
            match color {
                0 => out.extend_from_slice(&[row[x], row[x], row[x], 255]),
                2 => out.extend_from_slice(&[row[x * 3], row[x * 3 + 1], row[x * 3 + 2], 255]),
                4 => out.extend_from_slice(&[row[x * 2], row[x * 2], row[x * 2], row[x * 2 + 1]]),
                6 => out.extend_from_slice(&row[x * 4..x * 4 + 4]),
                _ => {
                    let d = usize::from(depth);
                    let bit = x * d;
                    let i = usize::from((row[bit / 8] >> (8 - d - bit % 8)) & ((1u16 << d) - 1) as u8);
                    let rgb = palette.get(i * 3..i * 3 + 3).unwrap_or(&[0, 0, 0]);
                    out.extend_from_slice(&[rgb[0], rgb[1], rgb[2], trns.get(i).copied().unwrap_or(255)]);
                }
            }
        }
    }
    Ok((w, h, out))
}

fn paeth(a: u8, b: u8, c: u8) -> u8 {
    let p = i16::from(a) + i16::from(b) - i16::from(c);
    let (pa, pb, pc) = ((p - i16::from(a)).abs(), (p - i16::from(b)).abs(), (p - i16::from(c)).abs());
    if pa <= pb && pa <= pc {
        a
    } else if pb <= pc {
        b
    } else {
        c
    }
}

struct Bits<'a> {
    data: &'a [u8],
    pos: usize,
    buf: u32,
    n: u32,
}

impl Bits<'_> {
    fn need(&mut self, k: u32) -> Result<u32, String> {
        while self.n < k {
            let byte = *self.data.get(self.pos).ok_or("deflate cortado")?;
            self.buf |= u32::from(byte) << self.n;
            self.pos += 1;
            self.n += 8;
        }
        let v = self.buf & ((1u32 << k) - 1);
        self.buf >>= k;
        self.n -= k;
        Ok(v)
    }
}

/// Código de Huffman canônico (como o `puff` do zlib).
struct Huff {
    count: [u16; 16],
    symbol: Vec<u16>,
}

impl Huff {
    fn new(lengths: &[u8]) -> Self {
        let mut count = [0u16; 16];
        for &l in lengths {
            count[usize::from(l)] += 1;
        }
        let mut offs = [0u16; 16];
        for i in 1..15 {
            offs[i + 1] = offs[i] + count[i];
        }
        let mut symbol = vec![0u16; lengths.len()];
        for (s, &l) in lengths.iter().enumerate() {
            if l != 0 {
                symbol[usize::from(offs[usize::from(l)])] = s as u16;
                offs[usize::from(l)] += 1;
            }
        }
        Self { count, symbol }
    }

    fn decode(&self, bits: &mut Bits<'_>) -> Result<u16, String> {
        let (mut code, mut first, mut index) = (0i32, 0i32, 0i32);
        for len in 1..16 {
            code |= bits.need(1)? as i32;
            let count = i32::from(self.count[len]);
            if code - first < count {
                return Ok(self.symbol[(index + code - first) as usize]);
            }
            index += count;
            first = (first + count) << 1;
            code <<= 1;
        }
        Err("código de Huffman inválido".into())
    }
}

const LBASE: [u16; 29] = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const LEXT: [u8; 29] = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const DBASE: [u16; 30] = [
    1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577,
];
const DEXT: [u8; 30] = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];

/// Deflate (RFC 1951), sem o cabeçalho zlib.
fn inflate(data: &[u8]) -> Result<Vec<u8>, String> {
    let mut bits = Bits { data, pos: 0, buf: 0, n: 0 };
    let mut out = Vec::new();
    loop {
        let last = bits.need(1)?;
        match bits.need(2)? {
            0 => {
                bits.buf = 0;
                bits.n = 0;
                let p = bits.pos;
                let head = data.get(p..p + 4).ok_or("bloco cortado")?;
                let len = usize::from(u16::from_le_bytes([head[0], head[1]]));
                out.extend_from_slice(data.get(p + 4..p + 4 + len).ok_or("bloco cortado")?);
                bits.pos = p + 4 + len;
            }
            1 => {
                let mut l = [8u8; 288];
                l[144..256].fill(9);
                l[256..280].fill(7);
                codes(&mut bits, &mut out, &Huff::new(&l), &Huff::new(&[5u8; 30]))?;
            }
            2 => {
                let nlen = bits.need(5)? as usize + 257;
                let ndist = bits.need(5)? as usize + 1;
                let ncode = bits.need(4)? as usize + 4;
                const ORDER: [usize; 19] = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
                let mut cl = [0u8; 19];
                for &o in &ORDER[..ncode] {
                    cl[o] = bits.need(3)? as u8;
                }
                let ch = Huff::new(&cl);
                let mut lengths = Vec::with_capacity(nlen + ndist);
                while lengths.len() < nlen + ndist {
                    let s = ch.decode(&mut bits)?;
                    let (value, times) = match s {
                        0..=15 => (s as u8, 1),
                        16 => (*lengths.last().ok_or("repetição sem anterior")?, 3 + bits.need(2)?),
                        17 => (0, 3 + bits.need(3)?),
                        _ => (0, 11 + bits.need(7)?),
                    };
                    for _ in 0..times {
                        lengths.push(value);
                    }
                }
                lengths.truncate(nlen + ndist);
                codes(&mut bits, &mut out, &Huff::new(&lengths[..nlen]), &Huff::new(&lengths[nlen..]))?;
            }
            _ => return Err("bloco deflate inválido".into()),
        }
        if last == 1 {
            return Ok(out);
        }
    }
}

fn codes(bits: &mut Bits<'_>, out: &mut Vec<u8>, lit: &Huff, dist: &Huff) -> Result<(), String> {
    loop {
        let s = usize::from(lit.decode(bits)?);
        if s < 256 {
            out.push(s as u8);
        } else if s == 256 {
            return Ok(());
        } else {
            let i = s - 257;
            let len = usize::from(*LBASE.get(i).ok_or("comprimento inválido")?) + bits.need(u32::from(LEXT[i]))? as usize;
            let d = usize::from(dist.decode(bits)?);
            let back = usize::from(*DBASE.get(d).ok_or("distância inválida")?) + bits.need(u32::from(DEXT[d]))? as usize;
            if back > out.len() {
                return Err("distância antes do começo".into());
            }
            let start = out.len() - back;
            for k in 0..len {
                out.push(out[start + k]);
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn so_o_que_esta_no_atlas_desenha() {
        assert!(in_atlas("mymod:entity/armor/elmo") && in_atlas("minecraft:armor/x"));
        assert!(!in_atlas("mymod:armor/elmo"));
    }

    #[test]
    fn inflates_stored_and_fixed_blocks() {
        // "hello" num bloco guardado e em Huffman fixo (zlib.compress(b"hello")[2:-4])
        assert_eq!(inflate(&[1, 5, 0, 250, 255, b'h', b'e', b'l', b'l', b'o']).unwrap(), b"hello");
        assert_eq!(inflate(&[0xcb, 0x48, 0xcd, 0xc9, 0xc9, 0x07, 0x00]).unwrap(), b"hello");
    }
}
