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
```

`hide_hud = true` serve para visores (câmera, luneta): a tela fica limpa, e uma
foto tirada com F2 (`on_screenshot`) não pega a mira nem a hotbar.

No script (só funciona em jogadores):

```lua
jogador:show_overlay("susto", 40)            -- 2 segundos
jogador:hide_overlay("susto")
jogador:flash("#FF0000", 10)                -- tela pisca vermelha
jogador:show_text("Você está sendo observado", 60)
```

O nome do overlay é conferido na compilação. Ele não bloqueia o jogo: só desenha
por cima. Abrir de novo o mesmo overlay recomeça o tempo.

## Vista de outro ponto

`jogador:view_from(ponto, alvo, ticks?)` leva a vista do jogador para `ponto`,
olhando para `alvo`, por `ticks` (padrão 100); `jogador:view_reset()` traz de volta.
Enquanto isso o jogador fica parado (o jogo não move quem não está com a câmera).
Um morcego invisível, sem IA e sem som, serve de olho e some no fim. Serve para
tripés (o port do Exposure) e cenas.

