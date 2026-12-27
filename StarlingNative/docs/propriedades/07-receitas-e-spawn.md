# Receitas e spawn: todas as propriedades

## Receita: `behavior/recipes/<id>.toml`

O `type` decide quais das outras propriedades valem.

```toml title="behavior/recipes/bloco_de_ouro_caro.toml"
id = "bloco_de_ouro_caro"        # id da receita
type = "shaped"                  # na bancada, com desenho
pattern = ["OOO", "ODO", "OOO"]  # o desenho: até 3 linhas de até 3 letras; espaço = vazio
result = "minecraft:gold_block"  # o que sai
count = 2                        # quantos saem
category = "building"            # aba do livro de receitas

[ingredients]                    # o que cada letra do desenho significa
O = "minecraft:gold_ingot"
D = "#minecraft:planks"          # com # é uma tag: qualquer tábua
```

```toml title="behavior/recipes/esmeraldas.toml"
type = "shapeless"               # na bancada, em qualquer posição
ingredients = ["minecraft:emerald_block"]  # de 1 a 9 itens
result = "minecraft:emerald"
count = 9
```

```toml title="behavior/recipes/carvao_de_tronco.toml"
type = "smelting"                # na fornalha
ingredients = "#minecraft:logs"  # um item ou uma tag só
result = "minecraft:charcoal"
experience = 0.7                 # experiência que dá
cooking_time = 200               # tempo, em ticks: 200 = 10 segundos
```

```toml title="behavior/recipes/espada_melhorada.toml"
type = "smithing"                # na mesa de ferraria
template = "minecraft:netherite_upgrade_smithing_template"  # o molde
base = "minecraft:diamond_sword" # o item que melhora
addition = "minecraft:netherite_ingot"  # o material
result = "minecraft:netherite_sword"
```

| Propriedade | Vale em | Valores | Sem ela |
| --- | --- | --- | --- |
| `id` | todas | id | o nome do arquivo |
| `type` | todas | `"shaped"`, `"shapeless"`, `"smelting"` (fornalha), `"blasting"` (alto-forno), `"smoking"` (defumador), `"campfire"` (fogueira), `"smithing"` (ferraria) | erro: é obrigatória |
| `result` | todas | id completo | erro: é obrigatória |
| `count` | todas | inteiro de 1 a 64 | `1` |
| `pattern` | `shaped` | de 1 a 3 linhas, todas da mesma largura | erro: é obrigatória |
| `ingredients` | bancada e fornos | `shaped`: tabela letra = item; `shapeless`: lista de 1 a 9; fornos: um item | erro: é obrigatória |
| `category` | bancada | `"building"`, `"redstone"`, `"equipment"`, `"misc"` | o jogo decide |
| `category` | fornos | `"food"`, `"blocks"`, `"misc"` | o jogo decide |
| `experience` | fornos | número a partir de 0 | `0` |
| `cooking_time` | fornos | inteiro a partir de 1, em ticks | `200` |
| `template`, `base`, `addition` | `smithing` | item ou tag | erro: são obrigatórias |

> [!TIP]
> O defumador e o alto-forno do Minecraft assam em 100 ticks. O padrão aqui é 200 em todos: para imitar o jogo,
> escreva `cooking_time = 100` neles.

## Regra de spawn: `behavior/spawn_rules/<id>.toml`

Faz um mob nascer sozinho em certos biomas, ou tira um que já nasce.

```toml title="behavior/spawn_rules/lobos_no_deserto.toml"
id = "lobos_no_deserto"          # id da regra
operation = "add_spawns"         # acrescenta mobs
biomes = ["minecraft:desert", "#minecraft:is_badlands"]  # onde: biomas ou tags
mob = "minecraft:wolf"           # quem nasce (um mob seu pode ser só "guarda")
weight = 80                      # peso no sorteio: zumbi tem uns 95, enderman uns 10
min_count = 1                    # menor grupo
max_count = 3                    # maior grupo
```

Vários mobs na mesma regra:

```toml title="behavior/spawn_rules/bichos_da_planicie.toml"
operation = "add_spawns"
biomes = "minecraft:plains"

[[spawners]]                     # um para cada mob
mob = "minecraft:cat"
weight = 10
min_count = 1
max_count = 2

[[spawners]]
mob = "minecraft:parrot"
weight = 5
min_count = 1
max_count = 1
```

Limitar quantos cabem juntos:

```toml title="behavior/spawn_rules/custo_dos_endermans.toml"
operation = "add_spawn_costs"
biomes = "minecraft:warped_forest"
entity_types = "minecraft:enderman"  # quais mobs
energy_budget = 0.12             # quanto custo o lugar aguenta
charge = 1.0                     # quanto custa cada mob já presente
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id | o nome do arquivo |
| `operation` | `"add_spawns"`, `"remove_spawns"`, `"add_spawn_costs"` ou `"remove_spawn_costs"` | `"add_spawns"` |
| `biomes` | bioma, tag, lista ou seletor | erro: é obrigatória |
| `mob`, `weight`, `min_count`, `max_count` | em `add_spawns`: id e três inteiros a partir de 1 | erro, se não houver `[[spawners]]` |
| `spawners` | em `add_spawns`: lista com as quatro acima | use as quatro soltas |
| `entity_types` | nas outras operações: mob, tag, lista ou seletor | erro: é obrigatória |
| `energy_budget`, `charge` | em `add_spawn_costs`: números a partir de 0 | erro: são obrigatórias |

Um **seletor** combina valores: `{ type = "neoforge:any" }` é qualquer um;
`{ type = "neoforge:not", value = "#minecraft:is_ocean" }` é tudo menos o oceano; `neoforge:or` e `neoforge:and`
recebem uma lista em `values`.

Mais em [Receitas](../02-conteudo/receitas.md) e [Regras de spawn](../02-conteudo/regras-de-spawn.md).

## Cortador de pedra

```toml title="behavior/recipes/tijolo_cortado.toml"
type = "stonecutting"
ingredients = "minecraft:stone"  # um item ou uma tag (#c:stones)
result = "minecraft:stone_bricks"
count = 2
```
