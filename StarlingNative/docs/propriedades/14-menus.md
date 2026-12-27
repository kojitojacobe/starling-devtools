# Menus: todas as propriedades

## Menu: `behavior/forms/<nome>.toml`

```toml title="behavior/forms/pedido.toml"
title = "Fazer um pedido"               # o título
text = "O que você quer?"               # o texto em cima dos botões
columns = 2                             # botões por linha
exit_text = "Agora não"                 # o texto do botão de sair

[[inputs]]                              # uma linha para escrever
id = "nome"
type = "text"
label = "Seu nome"
initial = "Ana"                         # o que já vem preenchido
max_length = 16                         # quantas letras cabem

[[inputs]]                              # uma caixa de marcar
id = "presente"
type = "toggle"
label = "Embrulhar para presente"
initial = true

[[inputs]]                              # escolher um da lista
id = "sabor"
type = "choice"
label = "Sabor"
options = ["doce", "salgado"]
initial = "salgado"

[[inputs]]                              # um controle deslizante
id = "quantos"
type = "slider"
label = "Quantidade"
min = 1
max = 10
step = 1                                # de quanto em quanto anda
initial = 2

[[buttons]]
id = "pedir"
text = "Pedir"
tooltip = "Entrega na hora"             # aparece ao passar o mouse ou segurar o dedo
width = 120                             # largura do botão
```

```lua title="behavior/scripts/forms/pedido.lua"
function on_submit(player, button, values)
  player:tell(values.nome .. " pediu " .. values.quantos .. " (" .. values.sabor .. ")")
end
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `title` | texto | erro: é obrigatória |
| `text` | texto; aceita quebra de linha | sem texto |
| `columns` | de 1 a 4 | `1` |
| `exit_text` | texto | "Cancelar", no idioma do jogador |
| `inputs` | até 16 `[[inputs]]` | sem campos |
| `buttons` | até 64 `[[buttons]]` | um aviso com OK, que não precisa de script |

## Botão: `[[buttons]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | minúsculas, números e `_`; é o `button` do script | erro: é obrigatória |
| `text` | texto | erro: é obrigatória |
| `tooltip` | texto | sem dica |
| `width` | de 20 a 400 | `200` |

## Campo: `[[inputs]]`

| Vale em | Propriedade | Valores | Sem ela |
| --- | --- | --- | --- |
| todos | `id` | minúsculas, números e `_`; no script, `values.<id>` | erro: é obrigatória |
| todos | `type` | `"text"`, `"toggle"`, `"choice"` ou `"slider"` | erro: é obrigatória |
| todos | `label` | texto ao lado do campo | erro: é obrigatória |
| `text` | `initial` | texto | vazio |
| `text` | `max_length` | de 1 a 256 | `32` |
| `toggle` | `initial` | `true` ou `false` | `false` |
| `choice` | `options` | lista de 2 a 64 textos, sem aspas nem barra invertida | erro: é obrigatória |
| `choice` | `initial` | um dos textos de `options` | o primeiro |
| `slider` | `min`, `max` | números, `min` menor que `max` | erro: são obrigatórias |
| `slider` | `step` | número maior que 0 | `1` |
| `slider` | `initial` | número de `min` a `max` | `min` |

## Tela própria: `[screen]`

Sem `[screen]`, o menu usa a janela do jogo. Com ele, usa um desenho seu, e os botões ficam nos lugares que
você marcar:

```toml title="behavior/forms/estante.toml"
title = "Estante"
text = "Custa 3 papéis"

[[buttons]]
id = "dragoes"
text = "Dragões"

[[buttons]]
id = "sereias"
text = "Sereias"

[screen]
texture = "assets/textures/gui/estante.png"
size = [176, 86]                        # o tamanho na tela
area = [0, 0, 176, 86]                  # que parte do PNG é o fundo
title_at = [8, 4]                       # onde fica o título
text_at = [8, 73]                       # onde fica o text
color = "#404040"                       # a cor do título e do text
button_color = "#FFFFFF"                # a cor do texto dos botões
slots = [[60, 14, 108, 19], [60, 33, 108, 19]]  # os lugares dos botões: [x, y, largura, altura]
button = [0, 166, 108, 19]              # o desenho do botão no PNG
button_hover = [0, 204, 108, 19]        # com o ponteiro em cima
button_empty = [0, 185, 108, 19]        # o lugar sem botão
items = [{ item = "minecraft:paper", at = [35, 47] }]  # itens desenhados na tela
```

```lua title="behavior/scripts/forms/estante.lua"
function on_submit(player, button, values)
  player:tell(button)
end
```

Os botões mostrados entram nos lugares pela ordem. Com mais botões do que lugares, escolha quais mostrar no
terceiro valor de `:show_form()`. O toque fecha a tela; para continuar nela, chame `:show_form()` de novo no
`on_submit`. A tela é só para tocar em botões: não mostra o inventário e não aceita `[[inputs]]`.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `screen` | a tabela `[screen]` | a janela do jogo |
| `texture` | PNG de `assets/textures/gui/` | erro: é obrigatória |
| `size` | `[largura, altura]` | erro: é obrigatória |
| `area` | `[x, y, largura, altura]` no PNG | `[0, 0, largura, altura]` de `size` |
| `title_at`, `text_at` | `[x, y]` | `[8, 6]` e `[8, 18]` |
| `color`, `button_color` | `"#RRGGBB"` | `"#404040"` e `"#FFFFFF"` |
| `slots` | de 1 a 64 lugares `[x, y, largura, altura]` | erro: é obrigatória |
| `button`, `button_hover`, `button_empty` | `[x, y, largura, altura]` no PNG | erro: são obrigatórias |
| `items` | lista de `{ item, at }` | sem itens |

Mais em [Menus com botões](../02-conteudo/menus.md).
