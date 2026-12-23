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

Mais em [Menus com botões](../02-conteudo/menus.md).
