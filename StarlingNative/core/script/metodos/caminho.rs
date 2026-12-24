//! `:has_path(de, ate)`: existe caminho a pé entre dois pontos?
//! O jogo só responde se um mob *começou* a andar, não se ele chega. Aqui é a mesma leitura de terreno
//! do jogo (`PathType`), numa busca com fim: longe ou complicado demais responde `false`.
#![allow(dead_code, clippy::all)]

use mod_api::{Host, HostBlockStates, PathType};

use crate::sm_rt::{bloco, pt, Ent, Pt};

pub fn has_path(h: &dyn Host, e: Ent, de: Pt, ate: Pt) -> bool {
    let (Some(l), Some(de), Some(ate)) = (e.and_then(|e| e.level(h)), pt(h, de), pt(h, ate)) else { return false };
    let estados = h.block_states();
    let terreno = |c: [i32; 3]| {
        l.block_state(h, c).and_then(|s| estados.path_type(s)).map_or(Terreno::Barreira, classificar)
    };
    tem_caminho(bloco(de), bloco(ate), terreno)
}

fn classificar(t: PathType) -> Terreno {
    use PathType as T;
    match t {
        T::Blocked | T::Trapdoor | T::Leaves | T::StickyHoney | T::Cocoa | T::PowderSnow => Terreno::Firme,
        T::Fence | T::Lava | T::Fire | T::Damaging | T::DoorIronClosed | T::UnpassableRail => Terreno::Barreira,
        T::Water => Terreno::Agua,
        _ => Terreno::Livre, // ar, tapete, tocha, trilho e portas de madeira, que os mobs podem abrir
    }
}

// ---- só contas: testes/test_caminho.py compila daqui para baixo sem o jogo

use std::cmp::Reverse;
use std::collections::{BinaryHeap, HashMap, HashSet};

/// Quantos lugares a busca visita antes de desistir.
const VISITAS: usize = 1000;
/// De quantos blocos um mob aceita cair no caminho.
const QUEDA: i32 = 3;

#[derive(Clone, Copy, PartialEq, Eq, Debug)]
enum Terreno {
    /// Dá para passar por dentro.
    Livre,
    /// Não passa, mas serve de chão.
    Firme,
    /// Não passa nem se sobe: cerca, lava, fogo, porta de ferro.
    Barreira,
    Agua,
}

/// Do bloco dos pés em `de` até encostar no bloco `ate`.
fn tem_caminho(de: [i32; 3], ate: [i32; 3], ler: impl Fn([i32; 3]) -> Terreno) -> bool {
    let mut lidos: HashMap<[i32; 3], Terreno> = HashMap::new();
    let mut ver = |c: [i32; 3]| *lidos.entry(c).or_insert_with(|| ler(c));
    let passa = |t: Terreno| matches!(t, Terreno::Livre | Terreno::Agua);
    let falta = |c: [i32; 3]| {
        let d = |i: usize| (i64::from(c[i]) - i64::from(ate[i])).abs();
        d(0) + d(1) + d(2)
    };
    let chegou = |c: [i32; 3]| {
        let d = |i: usize| (i64::from(c[i]) - i64::from(ate[i])).abs();
        d(0) + d(2) <= 1 && d(1) <= 1
    };
    let acima = |c: [i32; 3], n: i32| [c[0], c[1].saturating_add(n), c[2]];
    // Em cima de uma laje ou da cama, os pés ficam dentro do bloco que serve de chão.
    let inicio = if passa(ver(de)) { de } else { acima(de, 1) };
    let mut vistos: HashSet<[i32; 3]> = HashSet::from([inicio]);
    let mut fila = BinaryHeap::from([Reverse((falta(inicio), inicio))]);
    for _ in 0..VISITAS {
        let Some(Reverse((_, c))) = fila.pop() else { return false };
        if chegou(c) {
            return true;
        }
        let mut destinos: Vec<[i32; 3]> = Vec::new();
        if ver(c) == Terreno::Agua {
            destinos.extend([acima(c, 1), acima(c, -1)].into_iter().filter(|n| passa(ver(*n))));
        }
        for (dx, dz) in [(1, 0), (-1, 0), (0, 1), (0, -1)] {
            let n = [c[0].saturating_add(dx), c[1], c[2].saturating_add(dz)];
            if !passa(ver(acima(n, 1))) {
                continue; // a cabeça bate
            }
            if passa(ver(n)) {
                // Anda, ou cai até o chão.
                for k in 0..=QUEDA {
                    let m = acima(n, -k);
                    if !passa(ver(m)) {
                        break;
                    }
                    if ver(m) == Terreno::Agua || ver(acima(m, -1)) == Terreno::Firme {
                        destinos.push(m);
                        break;
                    }
                }
            } else if ver(n) == Terreno::Firme && passa(ver(acima(n, 2))) && passa(ver(acima(c, 2))) {
                destinos.push(acima(n, 1)); // sobe um bloco
            }
        }
        for n in destinos {
            if vistos.insert(n) {
                fila.push(Reverse((falta(n), n)));
            }
        }
    }
    false
}
