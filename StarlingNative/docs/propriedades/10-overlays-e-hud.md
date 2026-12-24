# Overlays e HUD: todas as propriedades

- **Overlay** (`behavior/overlays/`): uma imagem que o script mostra por um tempo, como um susto.
- **HUD** (`behavior/hud/`): barras, textos e ícones que ficam na tela durante o jogo.

## Overlay: `behavior/overlays/<nome>.toml`

```toml title="behavior/overlays/aviso.toml"
image = "assets/textures/gui/aviso.png"  # a imagem
layout = "fixed"                 # tamanho fixo, num canto
anchor = "top_right"             # em que ponto da tela se prende
size = [64, 64]                  # largura e altura
offset = [-8, 8]                 # deslocamento a partir da âncora: x e y
fade_in = 5                      # ticks para aparecer
fade_out = 10                    # ticks para sumir
sound = "minecraft:block.bell.use"  # toca ao abrir
layer = 0                        # com dois abertos, o de número maior fica por cima
frames = 1                       # quadros de animação, empilhados na vertical da imagem
frame_time = 2                   # ticks por quadro
hide_hud = false                 # true: esconde a mira, a barra de itens e a mão
hide_buttons = false             # true: esconde tudo isso e os botões de toque
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `image` | PNG em `assets/textures/gui/` | erro: é obrigatória |
| `layout` | `"fill"` (estica na tela toda), `"fit"` (o maior possível sem distorcer) ou `"fixed"` | `"fill"` |
| `anchor` | só `fixed`: `"center"`, `"top"`, `"bottom"`, `"left"`, `"right"`, `"top_left"`, `"top_right"`, `"bottom_left"`, `"bottom_right"` | `"center"` |
| `size` | só `fixed`: `[largura, altura]` | o tamanho da imagem |
| `offset` | só `fixed`: `[x, y]` | `[0, 0]` |
| `fade_in`, `fade_out` | inteiro a partir de 0, em ticks | `0` |
| `sound` | id de som | sem som |
| `layer` | inteiro | `0` |
| `frames` | inteiro a partir de 1; a altura da imagem precisa dividir certo | `1` |
| `frame_time` | inteiro a partir de 1 | `2` |
| `hide_hud` | `true` ou `false` | `false` |
| `hide_buttons` | `true` ou `false` | `false` |

O script abre com `jogador:show_overlay("aviso", 40)`.

## HUD: `behavior/hud/<nome>.toml`

```toml title="behavior/hud/mana.toml"
visible = true                   # aparece ao entrar no mundo
hide = ["food_level"]            # partes do HUD do jogo que somem enquanto ele aparece
layer = 0                        # a maior fica por cima
script = "scripts/hud/mana.lua"  # opcional: desenho em Lua

[data]                           # valores que os scripts do servidor mudam
mana = 100                       # número
title = "Mana"                   # texto
icon = "minecraft:lapis_lazuli"

[[controls]]                     # cada [[controls]] é uma coisa desenhada
type = "bar"                     # barra
anchor = "bottom_middle"         # em que ponto da tela se prende
offset = [0, -52]                # deslocamento: y negativo sobe
size = [80, 6]                   # largura e altura
value = "data.mana"              # quanto está cheia
max = 100                        # o valor de cheia
color = "#4F60E6"                # cor da parte cheia
background = "#80000000"         # cor do fundo; os 2 primeiros dígitos são a opacidade
visible = "data.mana"            # só aparece quando não é 0 nem vazio

[[controls]]
type = "label"                   # texto
anchor = "bottom_middle"
offset = [0, -62]
text = "{data.title}: {data.mana}"  # valores entre chaves
color = "#FFFFFF"
shadow = true                    # sombra atrás das letras
scale = 1                        # tamanho: 2 = o dobro

[[controls]]
type = "panel"                   # caixa que junta outros controles
anchor = "top_left"
offset = [4, 4]
size = [40, 20]
color = "#80000000"              # fundo da caixa

[[controls.controls]]            # dentro da caixa: a âncora vale para ela
type = "item"                    # ícone de um item
anchor = "left_middle"
item = "data.icon"

[[controls.controls]]
type = "image"                   # imagem
anchor = "right_middle"
texture = "assets/textures/gui/gota.png"
size = [16, 16]
```

```lua title="behavior/scripts/hud/mana.lua"
function on_draw(screen, data, player)
  screen:text(data.title, 4, 30)
end
```

### No topo do arquivo e `[data]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `visible` | `true` ou `false` | `true` |
| `hide` | lista de partes do HUD: `crosshair`, `hotbar`, `effects`, `boss_overlay`, `player_health`, `armor_level`, `food_level`, `vehicle_health`, `air_level`, `contextual_info_bar`, `selected_item_name`, `sleep_overlay`, `overlay_message`, `title`, `scoreboard_sidebar`, `subtitle_overlay`, `chat`, `tab_list` | `[]` |
| `layer` | inteiro | `0` |
| `script` | um `.lua` de `scripts/hud/` | sem desenho em Lua |
| `data` | tabela de chave = número ou texto (para sim e não, use 1 e 0) | sem valores próprios |
| `controls` | lista `[[controls]]` | é preciso ter controles ou `script` |

### Todo `[[controls]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `type` | `"label"`, `"bar"`, `"item"`, `"image"` ou `"panel"` | erro: é obrigatória |
| `anchor` | `top_left`, `top_middle`, `top_right`, `left_middle`, `center`, `right_middle`, `bottom_left`, `bottom_middle`, `bottom_right` | `"top_left"` |
| `offset` | `[x, y]` | `[0, 0]` |
| `size` | `[largura, altura]` | `item`: `[16, 16]`; `image`: o do PNG; obrigatória em `bar` e `panel` |
| `visible` | `"data.<chave>"` ou `"player.<campo>"` | sempre aparece |

### Próprias de cada tipo

| Tipo | Propriedade | Valores | Sem ela |
| --- | --- | --- | --- |
| `label` | `text` | texto, com valores entre chaves | erro: é obrigatória |
| `label` | `color` | cor | branco |
| `label` | `shadow` | `true` ou `false` | `true` |
| `label` | `scale` | maior que 0, até 8 | `1` |
| `bar` | `value` | `"data.<chave>"`, `"player.<campo>"` ou número | erro: é obrigatória |
| `bar` | `max` | número maior que 0, `"data.<chave>"` ou `"player.<campo>"` | `1` |
| `bar` | `color`, `background` | cor | branco e `"#80000000"` |
| `item` | `item` | id completo ou `"data.<chave>"` com o id | erro: é obrigatória |
| `image` | `texture` | PNG em `assets/textures/gui/` | erro: é obrigatória |
| `image` | `color` | cor que tinge a imagem | sem tinta |
| `panel` | `color` | cor do fundo | invisível |
| `panel` | `controls` | lista `[[controls.controls]]` | caixa vazia |

As cores daqui também aceitam opacidade na frente, `"#AARRGGBB"`: `"#80000000"` é preto pela metade.

Os campos de `player` (vida, fome, experiência e ar) estão em [HUD](../02-conteudo/hud.md); mais sobre overlays
em [Overlays](../02-conteudo/overlays.md).
