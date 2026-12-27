# Itens: todas as propriedades

Arquivo: `behavior/items/<id>.toml`.

Só `template` é obrigatória, e nem ela numa poção ou numa armadura. O que falta vem do item do template.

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
| `template` | item do Minecraft: `"minecraft:stick"` | erro; com `[potion]`, `"minecraft:potion"`; com `[armor]`, a peça de ferro do lugar |
| `texture` | PNG em `assets/textures/item/` | sem ícone próprio; uma poção usa o frasco do Minecraft |
| `model` | JSON em `assets/models/item/` | ícone plano da `texture` |
| `max_stack_size` | inteiro de 1 a 99 | o do template |
| `rarity` | `"common"` (branco), `"uncommon"` (amarelo), `"rare"` (azul-claro), `"epic"` (rosa) | a do template |
| `max_damage` | inteiro a partir de 1 | a do template |
| `attack_damage` | número maior que 0, até 2048 | o do template |
| `attack_speed` | número de -1024 a 1024; só junto com `attack_damage` | veja abaixo |
| `components` | tabela de componentes do Minecraft | os do template |
| `potion` | tabela com `color` e `effects` | não é poção |
| `armor` | tabela com `slot` e `material` | não é armadura |
| `tags` | lista de tags, sem `#`, ex.: `["minecraft:swords"]` | nenhuma: um item seu não herda as do template |
| `damage_bonus` | lista `[[damage_bonus]]` com `target` e `amount` | sem dano a mais |

**Dano e velocidade andam juntos.** Ao escrever `attack_damage`, escreva também `attack_speed`: o par substitui os
atributos do template. Só `minecraft:netherite_sword`, `minecraft:netherite_axe` e `minecraft:netherite_pickaxe`
dispensam a velocidade. O dano que aparece no jogo é 1 a mais, por causa do golpe da mão.

**`model` com `texture`:** o inventário mostra a imagem plana, e a mão e o chão mostram o modelo 3D.

## `[[damage_bonus]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `target` | mob (`"minecraft:zombie"`) ou tag de mobs (`"#minecraft:undead"`) | erro: é obrigatória |
| `amount` | maior que 0, até 2048: soma ao dano do golpe | erro: é obrigatória |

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

## `[armor]`

```toml title="behavior/items/elmo_de_rubi.toml"
name = "Elmo de Rubi"
max_damage = 320                 # durabilidade

[armor]
slot = "head"                    # onde veste
material = "ruby"                # visual no corpo e nome do conjunto
defense = 3                      # pontos de armadura
toughness = 2                    # resistência a golpes fortes
knockback_resistance = 0.1       # 0.1 = 10% menos empurrão
repair_item = "minecraft:emerald"  # conserta na bigorna
```

```toml title="behavior/items/bota_de_rubi.toml"
name = "Bota de Rubi"

[armor]
slot = "feet"
material = "ruby"

[armor.set_bonus]                # em uma peça só do conjunto
effects = [{ effect = "minecraft:speed", level = 1 }]  # enquanto veste todas
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `slot` | `"head"`, `"chest"`, `"legs"` ou `"feet"` | erro: é obrigatória |
| `material` | um nome seu, com `assets/textures/armor/<nome>.png` (e `<nome>_legs.png` para a calça), ou um do jogo: `"minecraft:leather"`, `copper`, `chainmail`, `iron`, `gold`, `diamond`, `netherite`, `turtle_scute` | erro: é obrigatória |
| `defense` | de 0 a 30 | `0` |
| `toughness` | de 0 a 20 | `0` |
| `knockback_resistance` | de 0 a 1 | `0` |
| `repair_item` | item seu, `namespace:id` ou `#tag` | o do template |
| `set_bonus` | tabela com `effects` | o conjunto não dá bônus |
| `model` | `.geo.json` em `assets/geo/`: armadura 3D; precisa de `uses_geckolib = true` | a armadura plana do Minecraft |
| `texture` | PNG do `model` | `assets/textures/armor/<material>.png` (`_legs` na calça) |
| `equip_sound` | id de um som | o da armadura de ferro |

Cada item de `effects` tem `effect` (id do efeito, obrigatório) e `level` (inteiro de 1 a 256; sem ele, `1`).
Mais em [Armaduras](../02-conteudo/armaduras.md).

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

## Padrão de estandarte

`behavior/banner_patterns/<nome>.toml` cria um desenho para o tear:

```toml title="behavior/banner_patterns/dragao.toml"
name = "Dragão"                  # o nome do desenho no tear
texture = "assets/textures/entity/banner/dragao.png"         # 64x64, em tons de cinza: a tinta dá a cor
shield_texture = "assets/textures/entity/shield/dragao.png"  # o mesmo desenho no escudo
```

`texture` é o desenho no estandarte e `shield_texture`, no escudo; os dois são obrigatórios.

O item que se põe no tear é um item comum, com o componente que aponta para o padrão:

```toml title="behavior/items/padrao_de_dragao.toml"
name = "Padrão de Estandarte"
template = "minecraft:paper"
texture = "assets/textures/item/padrao_de_dragao.png"
max_stack_size = 1
components = { "minecraft:provides_banner_patterns" = "#meumod:pattern_item/dragao" }
```
