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
| `on_click(jogador, ponto)` | clique esquerdo no bloco | `false` para ele não ser quebrado |
| `on_destroyed(jogador, ponto)` | o bloco acabou de ser quebrado | — |
| `on_stop_dig(jogador, ponto)` | parou de quebrar antes do fim | — |
| `on_bonemeal(jogador, ponto)` | usa farinha de osso no bloco | `false` para impedir |
| `on_pick(jogador, ponto)` | botão do meio no bloco | `false` para impedir |
| `on_open(jogador, ponto)` | vai abrir o menu do bloco | `false` para impedir |
| `on_step(jogador, ponto)` | começou a pisar no bloco | — |
| `on_land(jogador, ponto)` | caiu ou pulou em cima dele | — |
| `on_stand(jogador, ponto)` | a cada tick em cima dele | — |
| `on_leave(jogador, ponto)` | saiu de cima (também ao pular) | — |
| `on_sneak(jogador, ponto)` | agachou em cima dele | — |
| `on_jump(jogador, ponto)` | pulou de cima dele | — |
| `on_enter(jogador, ponto)` | os pés entraram no bloco | — |
| `on_inside(jogador, ponto)` | a cada tick com os pés dentro | — |
| `on_exit(jogador, ponto)` | os pés saíram de dentro | — |
| `on_close(jogador, ponto)` | fechou o menu do bloco | — |
| `on_shot(jogador, ponto, tipo)` | um projétil de um jogador acertou | `false` para não acertar |
| `on_explode(jogador, ponto)` | uma explosão vai destruir o bloco | `false` para ele resistir |

Pisar e atravessar só valem para jogadores, não para mobs. `on_enter`, `on_inside` e `on_exit`
precisam de um bloco que dê para atravessar (`collision = []` no TOML). Em `on_explode`, `jogador`
é o que está mais perto; sem ninguém naquela dimensão, o evento não roda.

`vars` e `:cooldown()` são **por jogador**, como nos scripts de item.

## Pisar no bloco

```lua
-- trampolim: cair em cima joga para o alto; agachado, não
function on_land(jogador, ponto)
  if not jogador:is_crouching() then
    jogador:push(vec(0, 1.1, 0))
  end
end
```

Para mobs, use `on_mob_step` (deu um passo) e `on_mob_land` (caiu em cima). O 1º parâmetro continua
sendo um jogador, o mais perto; o mob é o 3º:

```lua
function on_mob_step(jogador, ponto, mob)
  mob:add_effect("minecraft:slowness", 40, 1)
end
```

`on_gone(jogador, ponto)` roda quando o bloco é destruído por qualquer motivo, não só por um jogador.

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

## Mexer no bloco e nos vizinhos

Os métodos de mundo recebem um ponto, então valem para o próprio bloco e para os vizinhos
(`ponto + vec(0, 1, 0)` é o bloco de cima):

| Método | O que faz |
| --- | --- |
| `:block_at(ponto)` | o id do bloco no ponto, ex.: `"minecraft:stone"` |
| `:block_property(ponto, "facing")` | o valor de uma propriedade do bloco |
| `:set_block_property(ponto, "open", "true")` | muda uma propriedade (abre porta, acende vela...) |
| `:rotate_block(ponto)` | gira 90° um bloco com `facing` na horizontal |
| `:is_air(ponto)` | o ponto está vazio |
| `:is_powered(ponto)` e `:redstone_power(ponto)` | se chega redstone, e com que força (0 a 15) |
| `:light_level(ponto)` | a luz no ponto (0 a 15) |
| `:fall_block(ponto)` | faz o bloco cair como areia |
| `:play_sound_at(ponto, som)` | toca um som no ponto |

```lua
-- interruptor: tocar no bloco abre ou fecha a porta logo acima dele
function on_use(jogador, ponto)
  local porta = ponto + vec(0, 1, 0)
  local novo = "true"
  if jogador:block_property(porta, "open") == "true" then
    novo = "false"
  end
  if jogador:set_block_property(porta, "open", novo) then
    jogador:play_sound_at(porta, "minecraft:block.wooden_door.open")
  end
  return true
end
```

## Blocos com assento

Num bloco com `seat` (veja [Assento](../02-conteudo/blocos.md#assento)), o toque senta a
pessoa. Se o bloco também tem `on_use`, o script vem antes: devolva `false` para deixar o
toque seguir para o assento, ou `true` para ficar com ele. O
[tutorial do móvel](../tutoriais/06-movel-que-gira-e-senta.md) usa isso para girar o banco com
um toque agachado.

Exemplos completos: `exemplos/bloco_sorteio/` e `exemplos/blocos_avancados/`.
