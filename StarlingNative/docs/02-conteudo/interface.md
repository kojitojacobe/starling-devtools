# Interface (HUD)

`behavior/interface/<nome>.toml` desenha coisas no HUD do jogador: barras, textos, ícones
de item e imagens, no estilo da interface do Bedrock. O simples se escreve só no TOML; para
um desenho que muda de forma, o TOML aponta para um script Lua.

Exemplo completo: [`exemplos/interface_mana`](../../exemplos/interface_mana/fonte), uma barra
de mana que um cajado gasta e que volta com o tempo.

## O arquivo

```toml
# behavior/interface/mana.toml
[interface]
visible = true                 # aparece ao entrar no mundo (padrão: true)
hide = ["food_level"]          # partes do HUD do jogo escondidas enquanto ela aparece
layer = 0                      # entre as interfaces do mod, a de layer maior fica por cima
script = "scripts/interface/mana.lua"   # opcional: desenho em Lua (veja abaixo)

[data]                         # valores que os scripts do servidor mandam
mana = 100                     # número
title = "Mana"                 # texto

[[controls]]
type = "bar"
anchor = "bottom_middle"
offset = [0, -52]
size = [80, 6]
value = "data.mana"
max = 100
color = "#4F60E6"

[[controls]]
type = "label"
anchor = "bottom_middle"
offset = [0, -62]
text = "{data.title}: {data.mana}/100"
```

Cada jogador tem a sua cópia do `[data]`. O valor inicial é o que está escrito no arquivo,
e os scripts mudam só para um jogador (`jogador:set_ui_value(...)`).

## Controles

Todo controle tem `type`, e quase todos usam `anchor`, `offset` e `size`.

| Tipo | Desenha | Campos próprios |
| --- | --- | --- |
| `label` | texto | `text` (obrigatório), `color`, `shadow` (`true`), `scale` (`1`, até `8`) |
| `bar` | barra que enche da esquerda para a direita | `value` e `size` (obrigatórios), `max` (`1`), `color`, `background` (`"#80000000"`) |
| `item` | o ícone de um item | `item`: `"minecraft:diamond"` ou `"data.<chave>"` (texto com o id); `size` (`[16, 16]`) |
| `image` | um PNG de `assets/textures/gui/` | `texture` (obrigatório), `color` (tinge a imagem); `size` (padrão: o tamanho do PNG) |
| `panel` | um retângulo que agrupa outros controles | `size` (obrigatório), `color` (fundo; sem ele, é invisível) e os filhos em `[[controls.controls]]` |

Campos comuns:

| Campo | Para quê |
| --- | --- |
| `anchor` | Em que ponto da tela (ou do `panel`) o controle se prende. Padrão: `top_left`. |
| `offset` | `[x, y]` em pixels a partir da âncora. `y` negativo sobe. |
| `size` | `[largura, altura]` em pixels da tela. |
| `visible` | `"data.<chave>"` ou `"player.<campo>"`: o controle só aparece quando o valor não é `0` nem texto vazio. |

As cores são `"#RRGGBB"` ou `"#AARRGGBB"`, com transparência: `"#80000000"` é preto pela
metade.

### Âncoras

As mesmas nove do Bedrock. O controle encosta o próprio canto (ou meio) no ponto igual da
tela: com `bottom_right`, o canto de baixo à direita do controle fica no canto de baixo à
direita da tela.

```
top_left      top_middle      top_right
left_middle   center          right_middle
bottom_left   bottom_middle   bottom_right
```

Dentro de um `panel`, as âncoras dos filhos valem para o retângulo do `panel`. Isso deixa
juntas as partes de um mesmo elemento: mude o `offset` do `panel` e tudo anda junto.

> [!TIP]
> Âncoras funcionam em qualquer tamanho de tela, inclusive no celular. Prenda as coisas nos
> cantos e no meio, em vez de usar posições fixas a partir do canto de cima.

### Valores: `data` e `player`

Em `value`, `max`, `visible`, `item` e entre chaves no `text` de um `label`:

- `data.<chave>`: uma chave do `[data]` desta interface.
- `player.<campo>`: o próprio jogador, lido no jogo dele, sem script nenhum:

| Campo | O que é |
| --- | --- |
| `player.health` / `player.max_health` | vida e vida máxima |
| `player.absorption` | corações extras (absorção) |
| `player.food` / `player.saturation` | fome (0 a 20) e saturação |
| `player.xp_level` / `player.xp_progress` | nível de experiência e progresso até o próximo (0 a 1) |
| `player.air` / `player.max_air` | ar embaixo d'água (0 a 300) e o máximo |

Números inteiros aparecem sem casas (`17`); os outros, com uma casa (`17.5`).

Uma interface só com `player.*` funciona sem nenhum script:

```toml
# behavior/interface/vida.toml
[[controls]]
type = "label"
anchor = "top_left"
offset = [4, 4]
text = "Vida: {player.health}/{player.max_health}"
```

### Esconder partes do HUD do jogo

`hide` esconde partes do HUD do Minecraft enquanto a interface aparece: `crosshair` (mira),
`hotbar`, `effects`, `boss_overlay` (barras de chefe), `player_health` (corações),
`armor_level`, `food_level`, `vehicle_health`, `air_level`, `contextual_info_bar` (barra de
XP), `selected_item_name`, `sleep_overlay`, `overlay_message`, `title`,
`scoreboard_sidebar`, `subtitle_overlay`, `chat` e `tab_list`.

Para trocar os corações por uma barra própria, por exemplo: `hide = ["player_health"]` e
uma `bar` com `value = "player.health"` e `max = "player.max_health"`.

## No script do servidor

Qualquer script (de mob, item, bloco, efeito ou função) muda a interface de um jogador:

```lua
jogador:set_ui_value("mana", "mana", 75)        -- número do [data]
jogador:set_ui_text("mana", "title", "Energia") -- texto do [data]
jogador:hide_ui("mana")
jogador:show_ui("mana")
```

O compilador confere o nome da interface, se a chave existe no `[data]` e se o tipo bate
(número com `set_ui_value`, texto com `set_ui_text`). O servidor guarda o que cada jogador
tem e manda de novo quando ele volta ao mundo. Isso dura enquanto o servidor estiver
ligado: para um valor que sobrevive a fechar o jogo, guarde também num
[dado salvo](../avancado/03-dados-salvos.md) e mande de novo num gatilho `join`, como faz o
exemplo da mana.

## Desenho em Lua (script de interface)

Para o que o TOML não alcança, `script` aponta para um Lua com `on_draw`. Ele **roda no jogo
do jogador**, a cada quadro, depois dos `[[controls]]`:

```lua
-- behavior/scripts/interface/mana.lua
function on_draw(screen, data, player)
  local x = screen:width() - 70
  screen:rect(x, 4, 66, 12, "#202040")
  screen:bar(x + 1, 5, 64, 10, data.mana / 100, "#4F60E6")
  screen:text(data.title .. " " .. math.floor(data.mana), x + 4, 6)
  if player.food < 6 then
    screen:item("minecraft:bread", x - 20, 2)
  end
end
```

| Método | O que faz |
| --- | --- |
| `screen:text(texto, x, y, cor?)` | escreve um texto, com sombra (cor padrão: branco) |
| `screen:rect(x, y, largura, altura, cor)` | um retângulo cheio |
| `screen:bar(x, y, largura, altura, valor, cor, fundo?)` | uma barra cheia de `0` a `1` |
| `screen:item(id, x, y, tamanho?)` | o ícone de um item (tamanho padrão: 16) |
| `screen:image("assets/textures/gui/x.png", x, y, largura, altura)` | uma imagem de `assets/textures/gui/` |
| `screen:width()`, `screen:height()` | o tamanho da tela |
| `screen:text_width(texto)` | a largura de um texto na tela |

`data.<chave>` e `player.<campo>` são os mesmos do TOML, só para leitura. As cores aqui são
`"#RRGGBB"`.

> [!IMPORTANT]
> O script de interface só desenha. Ele não tem o mundo: métodos como `player:give(...)` dão
> erro de compilação, e `screen`, `data` e `player` só servem como `screen:metodo(...)`,
> `data.chave` e `player.campo`. Para mudar o que aparece, mude o `[data]` pelo servidor.

## Barra de chefe, aviso e placar

Três coisas que o próprio jogo desenha, chamadas de qualquer script do servidor:

```lua
-- barra de chefe no alto da tela, acompanhando a vida do mob
mob:show_boss_bar("Rei Zumbi", "red", "notched_10")
mob:hide_boss_bar()

-- aviso no canto da tela, como uma conquista (texto e ícone são opcionais)
jogador:toast("Conquista!", "Você achou o rubi", "minecraft:emerald")

-- placar lateral só deste jogador (até 15 linhas, separadas por "\n")
jogador:set_sidebar("Missão", "Zumbis: 3/10\nOuro: 5")
jogador:clear_sidebar()
```

- **Barra de chefe:** cores `pink`, `blue`, `red`, `green`, `yellow`, `purple` (padrão) e
  `white`; estilos `progress` (padrão), `notched_6`, `notched_10`, `notched_12` e
  `notched_20`. Quem está a até 48 blocos do mob vê a barra. Ela some sozinha quando o mob
  morre ou descarrega; se o mob voltar ao carregar o mundo, chame `show_boss_bar` de novo
  no `on_load`.
- **Placar lateral:** só o jogador vê, e ele fica no lugar do placar do `/scoreboard`.

Todos os métodos estão na [referência](../04-referencia/README.md), na categoria "Interface
(HUD)".
