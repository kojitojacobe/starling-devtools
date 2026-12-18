//! Primeira pessoa: a conta do giro da mão.
//!
//! O `HandRender` do Starling (`translation`, `rotation`, `scale`) é aplicado como
//! `T(translation) · Rx · Ry · Rz · S` no espaço da CÂMERA, antes da pose do vanilla
//! (`crates/sunrise-client/src/game/native_hooks/shared.rs`, `hand_pose_matrix`). Somar o giro
//! da animação direto ali gira o item em volta do olho: um giro grande joga o item para fora
//! da tela, e um pequeno só o desloca, sem incliná-lo no punho (o erro da 0.3.1).
//!
//! [`around_pivot`] devolve os valores que giram e escalam a mão em volta de um pivô (o
//! punho): `T(pivô) · R · S · T(-pivô)` vira `T(pivô - R·S·pivô) · R · S`.

/// Onde o vanilla segura o item na mão direita, no espaço da câmera, em blocos
/// (`ItemInHandRenderer.applyItemArmTransform`). Na mão esquerda, x troca de sinal.
pub const ITEM_PIVOT: [f32; 3] = [0.56, -0.52, -0.72];
/// Onde o vanilla põe o braço vazio (`renderPlayerArm`). Na mão esquerda, x troca de sinal.
pub const ARM_PIVOT: [f32; 3] = [0.640_000_05, -0.6, -0.719_999_97];

/// `Rx · Ry · Rz · v`, ângulos em graus (a ordem do `hand_pose_matrix`).
pub fn rotate_xyz(v: [f32; 3], degrees: [f32; 3]) -> [f32; 3] {
    let [a, b, c] = degrees.map(f32::to_radians);
    let [mut x, mut y, mut z] = v;
    let (s, k) = c.sin_cos();
    (x, y) = (x * k - y * s, x * s + y * k);
    let (s, k) = b.sin_cos();
    (x, z) = (x * k + z * s, -x * s + z * k);
    let (s, k) = a.sin_cos();
    (y, z) = (y * k - z * s, y * s + z * k);
    [x, y, z]
}

/// Espelha uma pose da mão direita para a esquerda: x, giro (y) e rolagem (z) trocam de sinal.
pub fn mirror(offset: [f32; 3], degrees: [f32; 3]) -> ([f32; 3], [f32; 3]) {
    ([-offset[0], offset[1], offset[2]], [degrees[0], -degrees[1], -degrees[2]])
}

/// O que somar ao `HandRender` para girar `degrees` e escalar `scale` em volta de `pivot`,
/// mais o deslocamento `offset` (blocos): devolve (translação, rotação, escala).
pub fn around_pivot(pivot: [f32; 3], offset: [f32; 3], degrees: [f32; 3], scale: f32) -> ([f32; 3], [f32; 3], f32) {
    let turned = rotate_xyz(pivot.map(|v| v * scale), degrees);
    let t = [0usize, 1, 2].map(|i| offset[i] + pivot[i] - turned[i]);
    (t, degrees, scale)
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A matriz do Starling aplicada a um ponto: `T(t) · Rx · Ry · Rz · S · p`.
    fn starling(t: [f32; 3], r: [f32; 3], s: f32, p: [f32; 3]) -> [f32; 3] {
        let q = rotate_xyz(p.map(|v| v * s), r);
        [0usize, 1, 2].map(|i| q[i] + t[i])
    }

    fn dist(a: [f32; 3], b: [f32; 3]) -> f32 {
        (0..3).map(|i| (a[i] - b[i]).powi(2)).sum::<f32>().sqrt()
    }

    /// Confirma o erro da 0.3.1: somar o giro direto desloca o punho em vez de girar nele.
    #[test]
    fn erro_da_031_confirmado() {
        let r = [30.0, 0.0, 0.0];
        let punho = starling([0.0; 3], r, 1.0, ITEM_PIVOT);
        // o punho, que devia ficar parado, anda quase meio bloco na tela
        assert!(dist(punho, ITEM_PIVOT) > 0.4, "{}", dist(punho, ITEM_PIVOT));
    }

    /// Com a compensação, o punho fica parado (só o deslocamento pedido) e a ponta gira.
    #[test]
    fn gira_em_volta_do_punho() {
        for (r, s, off) in [([30.0, 0.0, 0.0], 1.0, [0.0; 3]), ([-45.0, 20.0, 15.0], 1.3, [0.1, -0.05, 0.02]), ([0.0, 90.0, 0.0], 0.7, [0.0; 3])] {
            let (t, r2, s2) = around_pivot(ITEM_PIVOT, off, r, s);
            let punho = starling(t, r2, s2, ITEM_PIVOT);
            let esperado = [0usize, 1, 2].map(|i| ITEM_PIVOT[i] + off[i]);
            assert!(dist(punho, esperado) < 1e-5, "{r:?}: {}", dist(punho, esperado));
            // a ponta do item (acima do punho) se move: o giro aparece
            let ponta = [ITEM_PIVOT[0], ITEM_PIVOT[1] + 0.5, ITEM_PIVOT[2]];
            if r != [0.0; 3] {
                assert!(dist(starling(t, r2, s2, ponta), [ponta[0] + off[0], ponta[1] + off[1], ponta[2] + off[2]]) > 0.05);
            }
        }
    }

    #[test]
    fn inclinar_positivo_puxa_a_ponta_para_tras() {
        let g = rotate_xyz([0.0, 1.0, 0.0], [30.0, 0.0, 0.0]);
        assert!(g[2] > 0.4);
    }

    #[test]
    fn espelho_volta_ao_original() {
        let (o, r) = mirror([0.1, 0.2, 0.3], [10.0, 20.0, 30.0]);
        assert_eq!(mirror(o, r), ([0.1, 0.2, 0.3], [10.0, 20.0, 30.0]));
    }
}
