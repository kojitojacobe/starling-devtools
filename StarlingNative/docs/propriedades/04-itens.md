# Itens: todas as propriedades

Arquivo: `behavior/items/<id>.toml`.

Só `template` é obrigatória, e nem ela numa poção. O que falta vem do item do template.

## O arquivo comentado

```toml title="behavior/items/espada_de_rubi.toml"
id = "espada_de_rubi"            # id do item: vira meumod:espada_de_rubi
name = "Espada de Rubi"          # nome que aparece no jogo
template = "minecraft:diamond_sword"  # item do Minecraft que serve de base
texture = "assets/textures/item/espada_de_rubi.png"  # ícone
max_stack_size = 1               # quantos cabem num espaço do inventário
rarity = "rare"                  # cor do nome
max_damage = 900                 # durabilidade: quantos usos antes de quebrar
attack_damage = 7.0              # dano somado ao golpe da mão
attack_speed = -2.4              # velocidade do golpe somada à base 4 (espada -2.4)

[components."minecraft:enchantable"]  # qualquer componente de item do Minecraft
value = 15
```

Uma comida:

```toml title="behavior/items/rubi_doce.toml"
name = "Rubi Doce"
template = "minecraft:apple"
texture = "assets/textures/item/rubi_doce.png"

[components."minecraft:food"]    # quanto alimenta
nutrition = 4                    # fome recuperada (cada coxinha vale 2)
saturation = 2.4                 # quanto demora para a fome voltar
```

Uma poção:

```toml title="behavior/items/pocao_veloz.toml"
name = "Poção Veloz"

[potion]
color = "#33CCFF"                # cor do líquido e da dica

[[potion.effects]]               # um efeito aplicado ao beber
effect = "minecraft:speed"       # qual efeito (do Minecraft ou do mod)
seconds = 60                     # duração, em segundos
level = 2                        # nível: 2 = Velocidade II
show_particles = false           # esconde as partículas em volta de quem bebeu
```

## As propriedades

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id | o nome do arquivo |
| `name` | texto | o jogo mostra a chave de tradução (`item.meumod.rubi`) |
| `template` | item do Minecraft: `"minecraft:stick"` | erro; com `[potion]`, `"minecraft:potion"` |
| `texture` | PNG em `assets/textures/item/` | sem ícone próprio; uma poção usa o frasco do Minecraft |
| `model` | JSON em `assets/models/item/` | ícone plano da `texture` |
| `max_stack_size` | inteiro de 1 a 99 | o do template |
| `rarity` | `"common"` (branco), `"uncommon"` (amarelo), `"rare"` (azul-claro), `"epic"` (rosa) | a do template |
| `max_damage` | inteiro a partir de 1 | a do template |
| `attack_damage` | número maior que 0, até 2048 | o do template |
| `attack_speed` | número de -1024 a 1024; só junto com `attack_damage` | veja abaixo |
| `components` | tabela de componentes do Minecraft | os do template |
| `potion` | tabela com `color` e `effects` | não é poção |

**Dano e velocidade andam juntos.** Ao escrever `attack_damage`, escreva também `attack_speed`: o par substitui os
atributos do template. Só `minecraft:netherite_sword`, `minecraft:netherite_axe` e `minecraft:netherite_pickaxe`
dispensam a velocidade. O dano que aparece no jogo é 1 a mais, por causa do golpe da mão.

**`model` com `texture`:** o inventário mostra a imagem plana, e a mão e o chão mostram o modelo 3D.

## `[components]`

Cada chave é um componente de item do Minecraft, com aspas. Para tirar um componente do template, ponha `!` na frente e
deixe a tabela vazia:

```toml
[components]
"minecraft:damage_resistant" = { types = "#minecraft:is_fire" }  # acrescenta: não queima
"!minecraft:food" = {}                                            # tira
```

O compilador confere o formato, e o Starling confere o conteúdo ao carregar. `max_damage`, `attack_damage` e `[potion]`
já geram os componentes deles: não os repita aqui.

## `[potion]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `color` | cor | a cor que o jogo calcula pelos efeitos |
| `effects` | lista de efeitos | poção sem efeito |

Em cada `[[potion.effects]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `effect` | id completo de um efeito | erro: é obrigatória |
| `seconds` | maior que 0, até 86400 | `30` |
| `level` | inteiro de 1 a 256 | `1` |
| `show_particles` | `true` ou `false` | `true` |

Mais exemplos em [Itens](../02-conteudo/itens.md) e [Efeitos e poções](../02-conteudo/efeitos-e-pocoes.md).
