# Overlays: imagens na tela

`behavior/overlays/<nome>.toml` declara uma imagem que os scripts mostram por cima
do jogo (como o jumpscare do Boiled One).

Para algo que fica no HUD o tempo todo (uma barra, um contador), use a
[HUD](hud.md); para botões, um [menu](menus.md).

```toml
image = "assets/textures/gui/susto.png"   # PNG em assets/textures/gui/
layout = "fill"        # fill: tela inteira | fit: maior possível sem distorcer | fixed
anchor = "top_right"   # só fixed: center, top, bottom, left, right, top_left...
size = [64, 64]        # só fixed (padrão: tamanho da imagem)
offset = [-8, 8]       # só fixed
fade_in = 5            # ticks
fade_out = 10
sound = "meumod:susto" # opcional: toca ao abrir
layer = 0              # maior fica por cima
frames = 2             # animação: quadros empilhados na vertical
frame_time = 4         # ticks por quadro
hide_hud = false       # true: enquanto aberta, some a mira, a hotbar, o resto do HUD e a mão
hide_buttons = false   # true: some tudo isso e também os botões de toque do celular
```

`hide_hud = true` serve para visores (câmera, luneta): a tela fica limpa, e uma
foto tirada com F2 (`on_screenshot`) não pega a mira nem a hotbar.

`hide_buttons = true` serve para telas de leitura, como uma carta ou um jornal: é o mesmo que apertar
F1. Quando a tela fecha, a interface volta a ser como estava. Não use em visores: o jogador do celular
precisa dos botões para usar o item.

No script (só funciona em jogadores):

```lua
jogador:show_overlay("susto", 40)            -- 2 segundos
jogador:hide_overlay("susto")
jogador:flash("#FF0000", 10)                -- tela pisca vermelha
jogador:shake_screen(0.6, 20)               -- a câmera treme por 1 segundo
jogador:show_text("Você está sendo observado", 60)
```

O nome do overlay é conferido na compilação. Ele não bloqueia o jogo: só desenha
por cima. Abrir de novo o mesmo overlay recomeça o tempo.

Cada PNG pode ter até 512 px de lado. Para uma página cheia de texto, corte a imagem em pedaços
do mesmo tamanho e liste linha por linha; eles aparecem juntos, como uma imagem só:

```toml
image = [
  ["assets/textures/gui/page_a1.png", "assets/textures/gui/page_a2.png"],
  ["assets/textures/gui/page_b1.png", "assets/textures/gui/page_b2.png"],
]
```

`frames` não funciona com pedaços.

## Tremor

`jogador:shake_screen(força, ticks)` treme só a imagem: a mira não muda. Força 0.3 é leve, 1 é
forte e o máximo é 5. Chamar de novo antes de acabar continua o tremor, então dá para aumentar a
força aos poucos, por exemplo com a distância de um monstro. Quem baixa a opção "Efeitos de
distorção" do jogo vê menos, ou nada.

## Silêncio total

`jogador:mute_world(ticks)` cala o mundo para este jogador: por esse tempo só tocam os sons do seu mod
(e os cliques dos menus). Chuva, passos, mobs e música ficam mudos. Os sons que já estavam tocando
continuam até acabar, então junte os dois:

```lua
jogador:stop_sound()
jogador:mute_world(200)
```

`mute_world(0)` devolve o som antes da hora.

## Vista de outro ponto

`jogador:view_from(ponto, alvo, ticks?, giro?, inclinação?)` leva a vista do jogador para `ponto`,
olhando para `alvo`, por `ticks` (padrão 100); `jogador:view_reset()` traz de volta.
Com a vista aberta, `jogador:view_to(ponto, alvo, ticks?)` faz a câmera deslizar até outro ponto, olhando para `alvo`.
Enquanto isso o jogador fica parado (o jogo não move quem não está com a câmera).
A câmera fica no ponto exato, mesmo num espaço apertado, como embaixo de uma cama.
Para o jogador poder olhar em volta, diga até quantos graus: `view_from(p, alvo, 200, 180, 30)`
deixa girar a volta toda e inclinar 30 graus para cima e para baixo. Sem isso, a câmera é fixa.
Um morcego invisível, sem IA e sem som, serve de olho e some no fim. Serve para
tripés (o port do Exposure) e cenas.

