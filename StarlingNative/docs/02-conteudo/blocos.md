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
`instrument`, `sounds`, `push_reaction`, `render_shape`, `drops` e `drop_rolls` (veja [Drops](#drops)),
`rotation`, `shape`, `collision` e `seat` (veja [Rotação](#rotação), [Forma e colisão](#forma-e-colisão) e [Assento](#assento)). Os limites e enums ficam em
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

## Rotação

Com `rotation = "horizontal"`, o bloco vira para o lado em que a pessoa olha ao colocar,
como uma fornalha ou um móvel. Desenhe o modelo olhando para o **norte**: o jogo gira o
modelo para os outros três lados.

```toml
rotation = "horizontal"   # "none" (padrão) ou "horizontal"
```

O bloco ganha a propriedade `facing` (`north`, `south`, `east`, `west`), que scripts leem
com `:block_property(ponto, "facing")` e mudam com `:set_block_property` ou `:rotate_block`.
Em estruturas giradas ou espelhadas, o bloco acompanha o giro.

> [!NOTE]
> O template não pode já ter `facing` (escadas, baús, fornalhas...): o jogo recusa o mod ao
> carregar. Use um template sem lados, como tábuas, pedra ou laje.

## Forma e colisão

Sem estas chaves, o contorno (a caixa que aparece ao mirar) e a colisão vêm do template.
Com elas, o bloco tem a forma que você quiser. As caixas são em **1/16 de bloco**, como no
Blockbench: `[x1, y1, z1, x2, y2, z2]`, de -16 a 32 em cada eixo.

```toml
shape = [
    [2, 0, 2, 14, 10, 14],    # pés e assento
    [2, 10, 2, 14, 20, 4],    # encosto (passa da altura do bloco)
]
collision = [[2, 0, 2, 14, 10, 14]]   # opcional: colisão diferente do contorno
```

- `shape` muda o contorno e, sem `collision`, também a colisão.
- `collision` muda só onde as entidades esbarram. `collision = []` deixa atravessar.
- Com `rotation = "horizontal"`, as caixas giram junto com o bloco (escreva-as com o modelo
  olhando para o norte).
- Um `shape` menor que o bloco já faz o jogo desenhar os vizinhos: não precisa de
  `occludes = false`.

## Assento

`seat` é a altura do assento, em blocos (de 0 a 2). Tocar no bloco senta a pessoa nele;
agachar levanta. Só cabe uma pessoa por bloco.

```toml
seat = 0.4   # cadeira: 0.4; banco baixo: 0.3
```

- Agachado, o toque não senta (dá para colocar blocos encostados no móvel).
- Se o bloco também tem script com `on_use` que devolve `true`, o script fica com o toque.
- Scripts podem sentar alguém com `:sit(ponto)` e saber se está sentado com `:is_seated()`.
- O assento é uma entidade invisível do mod; ela some quando a pessoa levanta ou quando o
  bloco é quebrado.

> [!NOTE]
> `rotation` e `seat` geram código Rust: o starmod vira um mod nativo e precisa do **Compilar**
> do launcher, como um mod com script. `shape` e `collision` sozinhos não geram código.

O exemplo [`exemplos/blocos_avancados`](../../exemplos/blocos_avancados/fonte/) tem uma cadeira
com as três coisas e uma luminária com forma própria.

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
