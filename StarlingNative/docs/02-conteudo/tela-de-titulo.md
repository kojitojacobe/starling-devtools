# Fundo da tela de título

`behavior/title/<nome>.toml` troca o panorama da tela principal do jogo por imagens do seu mod. O
logo, os botões e a versão continuam por cima, e as outras telas (mundos, servidores, opções) não
mudam. Só pode haver um arquivo por mod.

```toml
[[layer]]                                     # imagens paradas, de trás para a frente
image = "assets/textures/gui/title/table.png"

[[layer]]
image = "assets/textures/gui/title/book.png"
margin = [50, 0]                              # espaço livre dos lados e em cima/embaixo

[pictures]                                    # desenhos sorteados, que aparecem e somem
images = [
    "assets/textures/gui/title/drawing_1.png",
    "assets/textures/gui/title/drawing_2.png",
]
count = [1, 2]
places = [[0.12, 0.2], [0.57, 0.2]]
size = 0.45
every = 40

[flip]                                        # animação a cada troca de desenhos
images = ["assets/textures/gui/title/page_1.png", "assets/textures/gui/title/page_2.png"]
frame_time = 2
margin = [50, 0]
```

| Campo | Padrão | O que faz |
|---|---|---|
| `layer.image` | obrigatório | PNG em `assets/textures/gui/`, esticado na área |
| `layer.margin`, `flip.margin` | `[0, 0]` | pixels de interface livres: `[dos lados, em cima e embaixo]` |
| `pictures.images` | obrigatório | os desenhos do sorteio; são quadrados na tela |
| `pictures.count` | `[1, 1]` | quantos aparecem de cada vez, `[mínimo, máximo]` |
| `pictures.places` | obrigatório | canto de cima à esquerda de cada lugar, em fração da tela |
| `pictures.spread` | `[0, 0]` | quanto o canto pode variar, em fração da tela |
| `pictures.size` | `0.4` | lado do desenho, em fração do menor lado da tela |
| `pictures.every` | `40` | ticks até trocar (20 = 1 segundo) |
| `pictures.fade` | `10` | ticks para aparecer e para sumir |
| `flip.images` | obrigatório | os quadros da animação, em ordem |
| `flip.frame_time` | `2` | ticks por quadro |

- **Memória:** as imagens ficam carregadas o tempo todo, junto com as dos mobs. Quadros que passam
  depressa podem ter metade do tamanho.
- **Dois mods com fundo:** os dois desenham, e aparece o do mod carregado por último.

## Textos

- `text = "Meu Mod 1.0.0"` e `text_color = "#FFFF55"`, antes do primeiro `[[layer]]`, escrevem uma linha no canto
  de baixo, em cima da versão do jogo.
- `assets/texts/splashes.txt` acrescenta frases amarelas, uma por linha, ao sorteio do jogo.
