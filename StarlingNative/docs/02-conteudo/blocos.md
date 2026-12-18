# Blocos

Cada `behavior/blocks/<id>.toml` define um bloco:

```toml
id = "ruby_block"
name = "Bloco de Rubi"
template = "minecraft:iron_block"
texture = "assets/textures/block/ruby_block.png"
item = true
hardness = 4.0
explosion_resistance = 6.0
light = 3
requires_tool = true
```

`template` é obrigatório e atualmente deve ser bloco vanilla. `id` pode vir do
nome do arquivo. A textura e `name` são opcionais; `item` controla se há um item
correspondente. Propriedades atualmente reconhecidas: `hardness`,
`explosion_resistance`, `light`, `friction`, `map_color`, `requires_tool`,
`random_ticks`, `occludes`, `destroy_overlay`, `replaceable`, `ignited_by_lava`,
`dynamic_light`, `vegetation`, `spawn_rule`, `offset`, limites de offset,
`instrument`, `sounds`, `push_reaction`, `render_shape`, `drops` e `drop_rolls` (veja [Drops](#drops)). Os limites e enums ficam em
`core/behaviors/blocks.py`. `sounds` é um id de bloco vanilla;
`push_reaction` aceita `PUSH_PULL`, `PUSH`, `POPPED`, `IMMOVEABLE` ou
`IGNORE_ENTITY`; `render_shape` aceita `MODEL`, `ENTITYBLOCK_ANIMATED` ou
`INVISIBLE`. O compilador gera a declaração Sunrise e, com textura, blockstate,
modelo e item correspondente.

## Modelo 3D

Em vez de `texture` (um cubo), `model` aponta para um modelo JSON de bloco (ex.: do
Blockbench) em `assets/models/block/`. As texturas do modelo são escritas
`<mod>:block/<caminho>` e ficam em `assets/textures/block/<caminho>.png`.

```toml
template = "minecraft:glass"   # a colisão e a transparência vêm do template
model = "assets/models/block/tripe.json"
occludes = false
```

## Drops

Por padrão, um bloco com `item = true` solta a si mesmo (e não solta nada se
for destruído por uma explosão que o apaga, como no vanilla). Mude com `drops`:

```toml
drops = "none"        # não solta nada (um script pode soltar com :drop_at)
```

Sorteio: uma tabela `[[drops]]` por opção. A cada quebra, uma opção é sorteada
pelo peso (`weight`, padrão 1); `drop_rolls` faz mais de um sorteio.

```toml
drop_rolls = 1                 # quantos sorteios por quebra (1 a 64)

[[drops]]
item = "minecraft:coal"
weight = 10                    # 10 de 11 quebras
count = [1, 4]                 # quantidade sorteada entre 1 e 4 (ou um número fixo)

[[drops]]
item = "minecraft:diamond"
weight = 1                     # 1 de 11
```

O compilador gera `data/<mod>/loot_table/blocks/<id>.json` e confere se itens do
próprio mod existem. Para reagir à quebra (bônus, mob, mensagem), veja
[scripts de bloco](../03-scripts/05-scripts-de-bloco.md).
