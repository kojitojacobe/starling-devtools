//! O revelador das fotos tiradas às escondidas (`take_photo_from`). Copiado para o mod como `src/sm_foto/flagra.rs`.
//!
//! Só contas, sem nada do jogo: `superficie` diz a cor de um ponto de um bloco, com textura e luz, e `revelar`
//! transforma a imagem em cores de mapa: exposição, desfoque, vinheta, grão, a data no canto e o pontilhado que
//! disfarça as poucas cores que um mapa tem.
#![allow(clippy::all)]

pub const LADO: usize = 128;
/// Vermelho, verde e azul, de 0 a 1, em luz linear.
pub type Cor = [f32; 3];

/// Um ponto atingido na superfície de um bloco.
pub struct Ponto<'a> {
    pub id: &'a str,
    pub cor: Cor,
    /// O lugar na face, de 0 a 1: `v` cresce para baixo nas paredes.
    pub u: f32,
    pub v: f32,
    /// 0 = em cima, 1 = embaixo, 2 = norte ou sul, 3 = leste ou oeste.
    pub face: u8,
    pub bloco: [i32; 3],
    /// Luz de tochas e do céu, de 0 a 1.
    pub tocha: f32,
    pub ceu: f32,
}

/// O zoom: a pessoa ocupa perto de metade da altura da foto. Devolve o campo de visão, em graus.
pub fn zoom(distancia: f64) -> f64 {
    (2.0 * (1.75 / distancia.max(0.5)).atan().to_degrees()).clamp(26.0, 70.0)
}

pub fn acaso(a: i32, b: i32, c: i32, d: i32) -> f32 {
    let mut h = (a as u32).wrapping_mul(0x9E37_79B1) ^ (b as u32).wrapping_mul(0x85EB_CA77) ^ (c as u32).wrapping_mul(0xC2B2_AE3D)
        ^ (d as u32).wrapping_mul(0x27D4_EB2F);
    h = (h ^ (h >> 15)).wrapping_mul(0x2C1B_3C6D);
    h = (h ^ (h >> 12)).wrapping_mul(0x297A_2D39);
    ((h ^ (h >> 15)) & 0xFFFF) as f32 / 65535.0
}

pub fn linear(c: [u8; 4]) -> Cor {
    let f = |v: u8| (v as f32 / 255.0).powf(2.2);
    [f(c[0]), f(c[1]), f(c[2])]
}

fn vezes(c: Cor, k: f32) -> Cor {
    [c[0] * k, c[1] * k, c[2] * k]
}

/// O desenho do bloco, no quadriculado de 16 x 16 do jogo. As texturas de verdade ficam no cliente; estas são parecidas.
fn textura(p: &Ponto<'_>) -> Cor {
    let (x, y) = (((p.u * 16.0) as i32).clamp(0, 15), ((p.v * 16.0) as i32).clamp(0, 15));
    let [bx, by, bz] = p.bloco;
    let chave = bx.wrapping_mul(31) ^ by.wrapping_mul(17) ^ bz.wrapping_mul(13);
    let grao = |forca: f32| 1.0 - forca + 2.0 * forca * acaso(x, y, p.face as i32, chave & 3);
    let id = p.id.rsplit(':').next().unwrap_or("");
    let tem = |s: &str| id.contains(s);
    let lado = p.face >= 2;
    if tem("bookshelf") && lado {
        if y == 0 || y == 7 || y == 8 || y == 15 {
            return vezes(p.cor, 0.75);
        }
        const LIVROS: [Cor; 6] = [[0.30, 0.03, 0.02], [0.03, 0.10, 0.24], [0.05, 0.18, 0.05], [0.33, 0.22, 0.06], [0.16, 0.04, 0.18], [0.36, 0.30, 0.20]];
        let livro = LIVROS[(acaso(x / 2, y / 8, chave, 5) * 5.99) as usize];
        return vezes(livro, if x % 2 == 0 { 1.0 } else { 0.6 } * if y % 8 == 1 && x % 4 == 0 { 0.1 } else { 1.0 });
    }
    if tem("door") {
        let quadro = x == 0 || x == 15 || y % 8 == 0 || x == 7 || x == 8;
        return vezes(p.cor, if quadro { 1.15 } else { 0.72 } * grao(0.06));
    }
    if tem("planks") || tem("slab") || tem("stairs") || tem("fence") || tem("table") || tem("chest") || tem("barrel") || tem("sign") {
        let pedra = tem("stone") || tem("brick") || tem("quartz") || tem("deepslate") || tem("sandstone");
        if !pedra {
            // Tábuas de 4 pixels, com a emenda em lugares diferentes; cada tábua tem um tom.
            let tabua = y / 4;
            let emenda = (tabua * 7 + 3 + (chave & 1) * 8) % 16;
            let tom = 0.86 + 0.28 * acaso(tabua, chave, 1, (x > emenda) as i32);
            let veio = 0.93 + 0.14 * acaso(x / 3, y, chave, 2);
            return vezes(p.cor, tom * veio * if y % 4 == 3 || x == emenda { 0.52 } else { 1.0 });
        }
    }
    if (tem("log") || tem("wood") || tem("stem")) && !tem("stripped") && lado {
        return vezes(p.cor, 0.62 + 0.62 * acaso(x, y / 5, chave & 7, 3));
    }
    if tem("log") && !lado {
        let r = (x - 8).abs().max((y - 8).abs());
        return vezes(p.cor, if r % 2 == 0 { 1.1 } else { 0.78 });
    }
    if tem("cobble") {
        // Pedras arredondadas com junta escura.
        let (cx, cy) = ((x + (y / 5) * 3) / 5, y / 5);
        let junta = (x + (y / 5) * 3) % 5 == 0 || y % 5 == 0;
        return vezes(p.cor, if junta { 0.50 } else { 0.85 + 0.35 * acaso(cx, cy, chave, 4) } * grao(0.06));
    }
    if tem("brick") {
        let fila = y / 4;
        let junta = y % 4 == 3 || (x + (fila % 2) * 4) % 8 == 7;
        return vezes(p.cor, if junta { 1.35 } else { 0.80 + 0.2 * acaso((x + (fila % 2) * 4) / 8, fila, chave, 6) });
    }
    if tem("grass_block") {
        // A lateral é terra, com a franja verde em cima.
        if lado && y > 2 + (acaso(x, 0, 9, 9) * 2.6) as i32 {
            return vezes([0.238, 0.120, 0.055], grao(0.22));
        }
        return vezes(p.cor, grao(0.20));
    }
    if tem("leaves") {
        return vezes(p.cor, if acaso(x, y, chave & 7, 7) < 0.28 { 0.22 } else { grao(0.30) });
    }
    if tem("ore") && acaso(x / 3, y / 3, chave, 8) > 0.78 {
        return if tem("diamond") { [0.12, 0.55, 0.55] } else if tem("gold") { [0.7, 0.5, 0.08] } else if tem("redstone") { [0.5, 0.02, 0.02] } else { vezes(p.cor, 0.35) };
    }
    if tem("wool") || tem("carpet") || tem("bed") {
        return vezes(p.cor, 0.90 + 0.14 * ((x + y) % 2) as f32 * acaso(x / 2, y / 2, chave & 3, 10) + 0.05);
    }
    if tem("concrete") || tem("terracotta") || tem("quartz") {
        return vezes(p.cor, grao(0.04));
    }
    let mancha = 0.90 + 0.20 * acaso(x / 4, y / 3, chave & 7, 11);
    vezes(p.cor, mancha * grao(if tem("gravel") || tem("dirt") { 0.22 } else { 0.10 }))
}

/// A curva de brilho do jogo: `n` de 0 a 1.
pub fn brilho(n: f32) -> f32 {
    let n = n.clamp(0.0, 1.0);
    n / (4.0 - 3.0 * n)
}

/// Quanta luz chega: a das tochas é quente; a do céu, branca de dia e azul de noite.
pub fn luz(tocha: f32, ceu: f32, dia: bool) -> Cor {
    let (t, c) = (brilho(tocha) * 1.15, brilho(ceu) * if dia { 1.0 } else { 0.10 });
    let azul = if dia { [0.96, 0.99, 1.06] } else { [0.55, 0.72, 1.25] };
    let mut l = [0.0; 3];
    for (i, quente) in [1.0, 0.74, 0.47].into_iter().enumerate() {
        l[i] = 0.004 + t * quente + c * azul[i];
    }
    l
}

pub fn superficie(p: &Ponto<'_>, dia: bool) -> Cor {
    let c = textura(p);
    let l = luz(p.tocha, p.ceu, dia);
    let k = [1.0, 0.50, 0.80, 0.62][p.face as usize & 3];
    [c[0] * l[0] * k, c[1] * l[1] * k, c[2] * l[2] * k]
}

/// O vidro na frente: um véu claro, com a moldura e um reflexo na diagonal.
pub fn vidro(c: Cor, u: f32, v: f32) -> Cor {
    if u < 0.07 || u > 0.93 || v < 0.07 || v > 0.93 {
        return [c[0] * 0.4 + 0.045, c[1] * 0.4 + 0.052, c[2] * 0.4 + 0.058];
    }
    let faixa = ((u + v) * 3.0).fract();
    let r = if faixa < 0.22 { 0.020 } else { 0.006 };
    [c[0] * 0.90 + r, c[1] * 0.92 + r, c[2] * 0.94 + r * 1.2]
}

// ------------------------------------------------------------------ a data no canto

/// Letras de 3 x 5: cada linha são 3 bits, de cima para baixo.
fn letra(c: char) -> Option<[u8; 5]> {
    Some(match c {
        '0' | 'O' => [7, 5, 5, 5, 7],
        '1' => [2, 6, 2, 2, 7],
        '2' => [7, 1, 7, 4, 7],
        '3' => [7, 1, 7, 1, 7],
        '4' => [5, 5, 7, 1, 1],
        '5' | 'S' => [7, 4, 7, 1, 7],
        '6' => [7, 4, 7, 5, 7],
        '7' => [7, 1, 1, 1, 1],
        '8' => [7, 5, 7, 5, 7],
        '9' => [7, 5, 7, 1, 7],
        'A' => [2, 5, 7, 5, 5],
        'C' => [7, 4, 4, 4, 7],
        'D' => [6, 5, 5, 5, 6],
        'E' => [7, 4, 6, 4, 7],
        'H' => [5, 5, 7, 5, 5],
        'I' => [7, 2, 2, 2, 7],
        'M' => [5, 7, 7, 5, 5],
        'N' => [6, 5, 5, 5, 5],
        'P' => [7, 5, 7, 4, 4],
        'R' => [6, 5, 6, 5, 5],
        'T' => [7, 2, 2, 2, 2],
        'Y' => [5, 5, 2, 2, 2],
        ':' => [0, 2, 0, 2, 0],
        '-' => [0, 0, 7, 0, 0],
        '/' => [1, 1, 2, 4, 4],
        '.' => [0, 0, 0, 0, 2],
        '\'' => [2, 2, 0, 0, 0],
        ' ' => [0; 5],
        _ => return None,
    })
}

/// Escreve no canto de baixo, à direita, na luz laranja das câmeras antigas.
fn carimbar(img: &mut [Cor], texto: &str) {
    let letras: Vec<[u8; 5]> = texto.to_uppercase().chars().filter_map(letra).take(22).collect();
    let largura = letras.len() * 4;
    if largura == 0 || largura + 8 > LADO {
        return;
    }
    let (x0, y0) = (LADO - 6 - largura, LADO - 12);
    for (i, linhas) in letras.iter().enumerate() {
        for (y, bits) in linhas.iter().enumerate() {
            for x in 0..3 {
                if bits & (4 >> x) == 0 {
                    continue;
                }
                let (px, py) = (x0 + i * 4 + x, y0 + y);
                for (dx, dy, k) in [(0i32, 0i32, 1.0f32), (1, 0, 0.012), (-1, 0, 0.012), (0, 1, 0.012), (0, -1, 0.012)] {
                    let q = (py as i32 + dy) as usize * LADO + (px as i32 + dx) as usize;
                    let c = &mut img[q];
                    *c = [c[0] * (1.0 - k) + k, c[1] * (1.0 - k) + 0.23 * k, c[2] * (1.0 - k) + 0.02 * k];
                }
            }
        }
    }
}

// ------------------------------------------------------------------ revelar

/// `fundo` é a distância de cada pixel, e `foco` a da pessoa. A paleta são as cores de mapa em sRGB (0 a 255).
pub fn revelar(img: &[Cor], fundo: &[f32], foco: f32, paleta: &[([f64; 3], u8)], semente: i32, carimbo: &str,
               preto_e_branco: bool, exposicao: f64) -> Vec<u8> {
    if paleta.is_empty() || img.len() != LADO * LADO || fundo.len() != img.len() {
        return vec![0; LADO * LADO];
    }
    let cinza = |c: &Cor| 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
    // A câmera se ajusta à luz; no escuro ela não consegue tudo, e o que falta vira grão.
    let mut claros: Vec<f32> = img.iter().map(cinza).collect();
    claros.sort_by(f32::total_cmp);
    let (medio, alto) = (claros[LADO * LADO * 55 / 100].max(1e-4), claros[LADO * LADO * 97 / 100].max(1e-4));
    let ganho = (0.12 / medio).min(0.95 / alto).clamp(0.6, 14.0) * 2f32.powf(exposicao.clamp(-2.0, 2.0) as f32 * 0.6);
    let grao = (0.030 + 0.012 * ganho.max(1.0).ln()).min(0.075);

    let mut saida = vec![[0.0f32; 3]; LADO * LADO];
    for y in 0..LADO {
        for x in 0..LADO {
            let i = y * LADO + x;
            // Fora de foco: o que está perto da lente borra mais que o que está atrás.
            let d = fundo[i];
            let borra = if d < foco * 0.55 { 1.0 } else if d > foco * 2.2 { 0.55 } else { 0.10 };
            let (mut soma, mut peso) = ([0.0f32; 3], 0.0f32);
            for dy in -1i32..=1 {
                for dx in -1i32..=1 {
                    let (nx, ny) = (x as i32 + dx, y as i32 + dy);
                    if nx < 0 || ny < 0 || nx >= LADO as i32 || ny >= LADO as i32 {
                        continue;
                    }
                    let p = if dx == 0 && dy == 0 { 1.0 } else { borra * if dx * dy == 0 { 0.6 } else { 0.35 } };
                    let c = img[ny as usize * LADO + nx as usize];
                    for k in 0..3 {
                        soma[k] += c[k] * p;
                    }
                    peso += p;
                }
            }
            let (fx, fy) = ((x as f32 - 63.5) / 64.0, (y as f32 - 63.5) / 64.0);
            let vinheta = 1.0 - 0.52 * ((fx * fx + fy * fy) / 2.0).powf(1.3);
            let mut c = [0.0f32; 3];
            for k in 0..3 {
                let v = soma[k] / peso * ganho * vinheta;
                c[k] = v * (1.0 + v / 6.0) / (1.0 + v);                  // os claros não estouram de repente
            }
            saida[i] = c;
        }
    }
    if preto_e_branco {
        for c in saida.iter_mut() {
            *c = [cinza(c); 3];
        }
    }
    carimbar(&mut saida, carimbo);

    // Para sRGB, com um pouco de contraste, a cor puxada de filme barato e o grão.
    let mut px: Vec<[f32; 3]> = Vec::with_capacity(saida.len());
    for (i, c) in saida.iter().enumerate() {
        let (x, y) = ((i % LADO) as i32, (i / LADO) as i32);
        let g = (acaso(x, y, semente, 1) + acaso(x, y, semente, 2) - 1.0) * grao * 255.0;
        let mut s = c.map(|v| v.max(0.0).powf(1.0 / 2.2).min(1.0));
        s = s.map(|v| v + 0.32 * (v - 0.5) * v * (1.0 - v) * 4.0);
        if !preto_e_branco {
            s = [s[0] * 1.02 + 0.012, s[1] * 0.995 + 0.008, s[2] * 0.93 + 0.022];
        }
        px.push(s.map(|v| (v * 255.0 + g).clamp(0.0, 255.0)));
    }

    // O erro de cada cor passa para os vizinhos (Floyd-Steinberg): de longe, o olho mistura os pontos.
    let mut achadas: Vec<i16> = vec![-1; 1 << 15];
    let mut out = vec![0u8; LADO * LADO];
    for y in 0..LADO {
        for x in 0..LADO {
            let i = y * LADO + x;
            let c = px[i].map(|v| v.clamp(0.0, 255.0));
            let chave = ((c[0] as usize >> 3) << 10) | ((c[1] as usize >> 3) << 5) | (c[2] as usize >> 3);
            if achadas[chave] < 0 {
                let centro = [((c[0] as usize >> 3) * 8 + 4) as f64, ((c[1] as usize >> 3) * 8 + 4) as f64, ((c[2] as usize >> 3) * 8 + 4) as f64];
                achadas[chave] = perto(paleta, centro) as i16;
            }
            let (cor, id) = &paleta[achadas[chave] as usize];
            out[i] = *id;
            for (dx, dy, k) in [(1i32, 0usize, 7.0f32), (-1, 1, 3.0), (0, 1, 5.0), (1, 1, 1.0)] {
                let nx = x as i32 + dx;
                if nx < 0 || nx >= LADO as i32 || y + dy >= LADO {
                    continue;
                }
                let q = &mut px[(y + dy) * LADO + nx as usize];
                for j in 0..3 {
                    q[j] += (c[j] - cor[j] as f32) * k / 16.0 * 0.80;
                }
            }
        }
    }
    out
}

fn perto(paleta: &[([f64; 3], u8)], c: [f64; 3]) -> usize {
    let mut melhor = (f64::MAX, 0);
    for (i, (p, _)) in paleta.iter().enumerate() {
        let rm = (c[0] + p[0]) / 2.0;
        let (dr, dg, db) = (c[0] - p[0], c[1] - p[1], c[2] - p[2]);
        let d = (2.0 + rm / 256.0) * dr * dr + 4.0 * dg * dg + (2.0 + (255.0 - rm) / 256.0) * db * db;
        if d < melhor.0 {
            melhor = (d, i);
        }
    }
    melhor.1
}
