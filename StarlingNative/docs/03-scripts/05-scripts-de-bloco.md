# Scripts de bloco

`behavior/scripts/blocks/<bloco-id>.lua`, com o mesmo id de um bloco de
`behavior/blocks/`. O 1º parâmetro de todo evento é o **jogador**; `ponto` é o
centro do bloco (um `vec`). Todos os métodos valem no jogador
(`jogador:drop_at(ponto, ...)`, `jogador:give(...)`...).

Eventos, parâmetros e retorno: [../04-referencia/eventos.md](../04-referencia/eventos.md).

| Evento | Quando | Devolva |
| --- | --- | --- |
| `on_use(jogador, ponto)` | clique direito no bloco | `true` para consumir o clique (o item da mão não é usado) |
| `on_break(jogador, ponto)` | o jogador quebra o bloco | `false` para impedir a quebra |
| `on_place(jogador, ponto)` | o jogador coloca o bloco | `false` para impedir |

`vars` e `:cooldown()` são **por jogador**, como nos scripts de item.

## Drops

O que o bloco solta vem do TOML (`drops` em [../02-conteudo/blocos.md](../02-conteudo/blocos.md)):
o próprio bloco, nada, ou um sorteio por peso. O script soma o que quiser com
`:drop_at(ponto, item, quantidade?)`:

```lua
-- bloco da sorte: o [[drops]] do TOML já sorteia; 10% de chance de um bônus
function on_break(jogador, ponto)
  if chance(0.1) then
    jogador:drop_at(ponto, "minecraft:emerald", 3)
    jogador:action_bar("Sorte grande!")
  end
  return true
end
```

Para um bloco que só solta o que o script decidir, use `drops = "none"` no TOML.

## Bancada que gasta itens

```lua
-- clique com ferro na mão: troca 3 lingotes por uma bigorna
function on_use(jogador, ponto)
  if jogador:held_item() ~= "minecraft:iron_ingot" then
    return false                     -- deixa o clique seguir normal
  end
  if jogador:take_item("minecraft:iron_ingot", 3) then
    jogador:give("minecraft:anvil")
  else
    jogador:action_bar("Precisa de 3 lingotes")
  end
  return true
end
```

`:take_item` só tira se o jogador tiver tudo; `:count_item` diz quanto ele tem.

Exemplo completo: `exemplos/bloco_sorteio/`.
