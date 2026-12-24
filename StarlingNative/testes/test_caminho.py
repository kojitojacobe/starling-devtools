"""`:has_path`: a busca de caminho roda de verdade, em casas desenhadas em texto (precisa do rustc)."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "testes")]

from test_overlays import compilar  # noqa: E402

FONTE = RAIZ / "core/script/metodos/caminho.rs"
# Cada mapa: andares de baixo para cima (y = 0, 1, 2...), linhas = z, colunas = x. Fora dele, gramado vazio.
# '#' parede, '.' ar, 'A' começo, 'B' fim, 'f' cerca, '~' água. A porta de madeira é ar para a busca.
CASAS = {
    "porta livre": (True, ["#####\n#B..#\n#...#\n#.###\n.....\n.A...", "#####\n#...#\n#...#\n#.###\n.....\n.....",
                           "#####\n#####\n#####\n#####\n.....\n....."]),
    "porta tapada em cima e embaixo": (False, ["#####\n#B..#\n##..#\n#.###\n.....\n.A...",
                                               "#####\n#...#\n##..#\n#.###\n.....\n.....",
                                               "#####\n#####\n#####\n#####\n.....\n....."]),
    "um bloco só, na altura dos pés": (False, ["#####\n#B..#\n##..#\n#.###\n.....\n.A...",
                                               "#####\n#...#\n#...#\n#.###\n.....\n.....",
                                               "#####\n#####\n#####\n#####\n.....\n....."]),
    "um bloco só, na altura da cabeça": (False, ["#####\n#B..#\n#...#\n#.###\n.....\n.A...",
                                                 "#####\n#...#\n##..#\n#.###\n.....\n.....",
                                                 "#####\n#####\n#####\n#####\n.....\n....."]),
    "degrau de um bloco": (True, ["..#..\n.A#B.\n..#..", ".....\n.....\n....."]),
    "muro de dois blocos": (False, ["#####\n#A#B#\n#####", "#####\n#.#.#\n#####", "#####\n#.#.#\n#####"]),
    "cerca em volta": (False, ["fffff\nf.B.f\nf...f\nfffff\n..A..", ".....\n.....\n.....\n.....\n....."]),
    "atravessa a água": (True, ["#######\n#A~~~B#\n#######", "#######\n#.....#\n#######"]),
}


def rust() -> str:
    puro = FONTE.read_text(encoding="utf-8").split("// ---- só contas", 1)[1].split("\n", 1)[1]
    casos = []
    for nome, (esperado, andares) in CASAS.items():
        blocos, pontos = [], {}
        for y, andar in enumerate(andares):
            for z, linha in enumerate(andar.split("\n")):
                for x, letra in enumerate(linha):
                    if letra in "AB":
                        pontos[letra] = [x, y, z]
                    tipo = {"#": "Firme", "f": "Barreira", "~": "Agua"}.get(letra)
                    if tipo:
                        blocos.append(f"([{x}, {y}, {z}], Terreno::{tipo})")
        casos.append(f'    caso("{nome}", {str(esperado).lower()}, {pontos["A"]}, {pontos["B"]}, &[{", ".join(blocos)}]);')
    return puro + """
fn caso(nome: &str, esperado: bool, a: [i32; 3], b: [i32; 3], blocos: &[([i32; 3], Terreno)]) {
    let mapa: HashMap<[i32; 3], Terreno> = blocos.iter().copied().collect();
    let r = tem_caminho(a, b, |c| mapa.get(&c).copied().unwrap_or(if c[1] < 0 { Terreno::Firme } else { Terreno::Livre }));
    if r != esperado { println!("{nome}: esperava {esperado}, veio {r}"); }
}
fn main() {
""" + "\n".join(casos) + """
    // Longe demais e sem saída: responde false, sem travar.
    let t = std::time::Instant::now();
    if tem_caminho([0, 0, 0], [5000, 0, 0], |c| if c[1] < 0 { Terreno::Firme } else { Terreno::Livre }) { println!("longe demais"); }
    if t.elapsed().as_millis() > 500 { println!("demorou {:?}", t.elapsed()); }
}
"""


class Caminho(unittest.TestCase):
    @unittest.skipUnless(shutil.which("rustc"), "sem rustc")
    def test_casas(self):
        with tempfile.TemporaryDirectory() as pasta:
            rs = Path(pasta) / "t.rs"
            rs.write_text(rust(), encoding="utf-8")
            c = subprocess.run(["rustc", "--edition=2021", "-o", f"{pasta}/t", str(rs)], capture_output=True, text=True)
            self.assertEqual(c.returncode, 0, c.stderr)
            self.assertEqual(subprocess.run([f"{pasta}/t"], capture_output=True, text=True).stdout, "")

    def test_metodo(self):
        erros, pacote = compilar("if player:has_path(player:pos(), vec(1, 2, 3)) then player:heal(1) end")
        self.assertEqual(erros, [])
        self.assertIn("src/sm_caminho.rs", pacote)
        self.assertNotIn("src/sm_caminho.rs", compilar("player:heal(1)")[1])     # só entra em quem usa


if __name__ == "__main__":
    unittest.main()
