# Blocos: todas as propriedades

Arquivo: `behavior/blocks/<id>.toml`.

Só `template` é obrigatória. As outras, quando faltam, vêm do bloco do template.

## O arquivo comentado

```toml title="behavior/blocks/bloco_de_rubi.toml"
id = "bloco_de_rubi"             # id do bloco: vira meumod:bloco_de_rubi
name = "Bloco de Rubi"           # nome que aparece no jogo
template = "minecraft:iron_block" # bloco do Minecraft que serve de base
texture = "assets/textures/block/bloco_de_rubi.png"  # a mesma imagem nos seis lados
item = true                      # cria também o item, para ter no inventário

# Quebrar
hardness = 4.0                   # quanto demora para quebrar (pedra 1.5, obsidiana 50, -1 = inquebrável)
explosion_resistance = 6.0       # quanto aguenta explosões (pedra 6, obsidiana 1200)
requires_tool = true             # só solta o item se for quebrado com a ferramenta certa
destroy_overlay = true           # mostra as rachaduras enquanto é quebrado
push_reaction = "PUSH_PULL"      # o que um pistão faz com ele
drops = "self"                   # o que solta: ele mesmo

# Aparência e luz
light = 3                        # luz que o bloco emite, de 0 a 15 (tocha 14)
occludes = true                  # tapa a visão: o jogo não desenha as faces encostadas nele
render_shape = "MODEL"           # como é desenhado
map_color = 28                   # cor no mapa (28 = vermelho)
offset = "NONE"                  # não desloca o desenho (a grama alta usa "XYZ")
max_horizontal_offset = 0.25     # deslocamento máximo para os lados
max_vertical_offset = 0.2        # deslocamento máximo para baixo
dynamic_light = false            # luz que depende do lugar: só com código Rust (deixe false)

# Comportamento
friction = 0.6                   # atrito: normal 0.6; gelo 0.98 (quanto maior, mais escorrega)
sounds = "minecraft:amethyst_block"  # usa os sons de pisar, quebrar e colocar deste bloco
instrument = "BELL"              # som do bloco musical colocado em cima dele
spawn_rule = "never"             # nenhum mob nasce em cima
replaceable = false              # true: some quando você coloca outro bloco no lugar, como a grama
ignited_by_lava = false          # true: a lava perto pode pôr fogo
vegetation = false               # true: vive como planta: só em terra, cai sem apoio
random_ticks = false             # recebe ticks aleatórios, os que fazem plantas crescerem
```

Um móvel, com modelo 3D, que gira, tem forma própria e dá para sentar:

```toml title="behavior/blocks/cadeira.toml"
name = "Cadeira"
template = "minecraft:oak_planks"
model = "assets/models/block/cadeira.json"  # modelo 3D (use no lugar de texture)
rotation = "horizontal"          # vira para o lado de quem coloca
shape = [                        # o contorno, em caixas [x1, y1, z1, x2, y2, z2] de 1/16 de bloco
    [2, 0, 2, 14, 10, 14],
    [2, 10, 2, 14, 20, 4],
]
collision = [[2, 0, 2, 14, 10, 14]]  # onde as pessoas esbarram; [] = dá para atravessar
seat = 0.4                       # altura do assento, em blocos: tocar no bloco senta
```

Um armário, que guarda itens:

```toml title="behavior/blocks/armario.toml"
name = "Armário"
template = "minecraft:crafting_table"  # um bloco que abre uma tela ao tocar
storage = 27                     # quantos espaços: a tela de baú, com 9 por linha
```

Um minério, que sorteia o que solta:

```toml title="behavior/blocks/minerio_de_rubi.toml"
name = "Minério de Rubi"
template = "minecraft:iron_ore"
texture = "assets/textures/block/minerio_de_rubi.png"
drop_rolls = 1                   # quantos sorteios por quebra

[[drops]]                        # uma opção do sorteio
item = "minecraft:coal"          # o que solta
weight = 10                      # peso: 10 chances em 11
count = [1, 4]                   # quantidade: entre 1 e 4 (ou um número fixo)

[[drops]]
item = "minecraft:diamond"
weight = 1                       # 1 chance em 11
```

Uma terra que se cura sozinha:

```toml title="behavior/blocks/terra_queimada.toml"
name = "Terra queimada"
template = "minecraft:dirt"
revert = { to = "minecraft:dirt", chance = 3 }  # volta a ser terra
```

## Identidade e aparência

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id | o nome do arquivo |
| `name` | texto; vai para o item, então não vale com `item = false` | o jogo mostra a chave de tradução (`block.meumod.rubi`) |
| `template` | bloco do Minecraft: `"minecraft:stone"` | erro: é obrigatória |
| `texture` | PNG em `assets/textures/block/` | sem textura própria: use `texture` ou `model` |
| `model` | JSON em `assets/models/block/`; não combina com `texture` | cubo com a `texture` |
| `blockstate` | JSON em `assets/blockstates/`, no formato do Minecraft (`variants` ou `multipart`); com ele, `model` é o modelo do item | um modelo só |
| `item` | `true` ou `false` | `true` |
| `light` | inteiro de 0 a 15 | a do template |
| `occludes` | `true` ou `false` | a do template |
| `render_shape` | `"MODEL"` (o modelo), `"INVISIBLE"` (nada) ou `"ENTITYBLOCK_ANIMATED"` (desenhado por código) | a do template |
| `map_color` | inteiro de 0 a 61 ([cores do mapa](#cores-do-mapa)) | a do template |
| `offset` | `"NONE"`, `"XZ"` (para os lados) ou `"XYZ"` (também para baixo) | o do template |
| `max_horizontal_offset` | de 0 a 0.25 | 0.25 |
| `max_vertical_offset` | de 0 a 0.2; só conta com `"XYZ"` | 0.2 |
| `dynamic_light` | `true` ou `false` | `false` |

**Quando usar `occludes = false`:** se o seu bloco tem buracos, é fino ou transparente e o template é um cubo cheio.
Sem isso, o jogo acha que ele tapa tudo e não desenha as faces dos vizinhos: aparecem buracos no chão e nas paredes,
como se desse para ver através do mundo. Com `false`, a luz também passa. Com um `shape` menor que o bloco, o jogo
já resolve sozinho.

**`dynamic_light`** pede a um código Rust quanta luz emitir em cada lugar, e o StarlingNative ainda não gera esse
código. Sozinha, ela não muda nada: para um bloco que brilha, use `light`.

## Quebrar e soltar

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `hardness` | número a partir de 0, ou `-1` (inquebrável) | a do template |
| `explosion_resistance` | número a partir de 0 | a do template |
| `requires_tool` | `true` ou `false` | a do template |
| `tool` | `"pickaxe"`, `"axe"`, `"shovel"` ou `"hoe"`: a ferramenta que o quebra depressa | nenhuma, mesmo que o template tenha |
| `tool_level` | `"stone"`, `"iron"` ou `"diamond"`: o material mínimo; precisa de `tool` | qualquer material |
| `xp` | `[mínimo, máximo]`, inteiros de 0 a 1000 | não dá experiência |
| `revert` | `{ to = "minecraft:dirt", chance = 3 }`: volta a ser outro bloco ([detalhes](#voltar-ao-normal-revert)) | fica para sempre |
| `silk_touch` | `true` ou `false`; só com `[[drops]]`: com Toque Suave solta o próprio bloco | `false` |
| `destroy_overlay` | `true` ou `false` | `true` |
| `push_reaction` | veja abaixo | a do template |
| `drops` | `"self"`, `"none"` ou uma lista `[[drops]]` | `"self"`; com `item = false`, `"none"` |
| `drop_rolls` | inteiro de 1 a 64; só com `[[drops]]` | `1` |

Em cada `[[drops]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `item` | id completo | erro: é obrigatória |
| `weight` | inteiro a partir de 1; maior = mais comum | `1` |
| `count` | inteiro de 0 a 64, ou `[mínimo, máximo]` | `1` |
| `count_per` | estado que multiplica `count`: `"layers"`, `"candles"`, `"pickles"`, `"eggs"`, `"flower_amount"` ou `"segment_amount"` | não multiplica |
| `fortune` | `true` ou `false`: Fortuna aumenta a quantidade, como nos minérios | `false` |

### Voltar ao normal: `revert`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `to` | id do bloco a que ele volta | erro: é obrigatória |
| `chance` | inteiro de 1 a 10000: 1 chance em quantas, a cada tick aleatório | `1` |

Só volta o bloco posto com `reverting=true`, pelo script: `mob:set_block(ponto, "meumod:terra_queimada[reverting=true]")`.
O que o jogador coloca fica como está. Cada bloco recebe um tick aleatório por minuto, mais ou menos.
Não combina com `random_ticks`.

Valores de `push_reaction`:

| Valor | O pistão... |
| --- | --- |
| `"PUSH_PULL"` | empurra e puxa, como a pedra |
| `"PUSH"` | só empurra, como a terracota vitrificada |
| `"POPPED"` | quebra o bloco, que solta o item, como uma flor |
| `"IMMOVEABLE"` | não consegue mover, como a obsidiana |
| `"IGNORE_ENTITY"` | uso do próprio jogo, para entidades: não use em blocos |

## Comportamento

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `friction` | número a partir de 0 | a do template |
| `sounds` | bloco do Minecraft de onde vêm os sons, ou uma tabela com `like` (esse bloco) e os sons próprios: `{ like = "minecraft:stone", break = "...", step = "...", place = "...", hit = "...", fall = "..." }` | os do template |
| `instrument` | `"HARP"`, `"BASED_DRUM"`, `"SNARE"`, `"HAT"`, `"BASS"`, `"FLUTE"`, `"BELL"`, `"GUITAR"`, `"CHIME"`, `"XYLOPHONE"`, `"IRON_XYLOPHONE"`, `"COW_BELL"`, `"DIDGERIDOO"`, `"BIT"`, `"BANJO"`, `"PLING"` | o do template |
| `spawn_rule` | `"default"` (a regra comum), `"always"`, `"never"` ou `"ocelot_or_parrot"` (só jaguatirica e papagaio) | a do template |
| `replaceable` | `true` ou `false` | a do template |
| `ignited_by_lava` | `true` ou `false` | a do template |
| `vegetation` | `true` ou `false` | `false`; um template de planta continua planta |
| `random_ticks` | `true` ou `false` | a do template |
| `tags` | lista de tags, sem `#`; valem para o bloco e para o item dele | nenhuma |

`random_ticks` liga ou desliga o tick aleatório do template (uma plantação com `false` para de crescer). Ainda não há
um evento Lua para reagir a ele.

## Forma, giro e assento

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `rotation` | `"none"` ou `"horizontal"` | `"none"` |
| `shape` | lista de caixas `[x1, y1, z1, x2, y2, z2]`, cada número de -16 a 32 | a forma do template |
| `collision` | igual a `shape`; `[]` deixa atravessar | a de `shape`; sem as duas, a do template |
| `seat` | altura de 0 a 2, em blocos | não dá para sentar |
| `storage` | 9, 18, 27, 36, 45 ou 54 espaços; não combina com `seat`, e `template` precisa ser `minecraft:crafting_table`, `minecraft:cartography_table` ou `minecraft:smithing_table` | não guarda itens |

Os detalhes de cada uma estão em [Blocos](../02-conteudo/blocos.md), e o passo a passo, no tutorial
do [móvel que gira e senta](../tutoriais/06-movel-que-gira-e-senta.md).

## Cores do mapa

As mais usadas em `map_color`:

| Número | Cor | Número | Cor | Número | Cor |
| --- | --- | --- | --- | --- | --- |
| 0 | nenhuma | 12 | água | 24 | roxo |
| 1 | grama | 13 | madeira | 25 | azul |
| 2 | areia | 14 | quartzo | 26 | marrom |
| 3 | lã | 15 | laranja | 27 | verde |
| 4 | fogo | 16 | magenta | 28 | vermelho |
| 5 | gelo | 17 | azul-claro | 29 | preto |
| 6 | metal | 18 | amarelo | 30 | ouro |
| 7 | planta | 19 | verde-lima | 31 | diamante |
| 8 | neve | 20 | rosa | 32 | lápis-lazúli |
| 9 | argila | 21 | cinza | 33 | esmeralda |
| 10 | terra | 22 | cinza-claro | 34 | podzol |
| 11 | pedra | 23 | ciano | 35 | Nether |

## Bloco que se liga aos vizinhos

Com `connects_to`, o bloco sabe em quais dos seis lados há um vizinho igual, como o vidro sem bordas.
O `template` precisa ser `minecraft:chorus_plant`, e o `blockstate` desenha cada lado com os estados
`north`, `south`, `east`, `west`, `up` e `down` (`"true"` ou `"false"`):

- `connects_to = "self"` liga só com blocos iguais a ele;
- `connects_to = "meumod:vidros"` liga com os blocos dessa tag.

Use `shape = [[0, 0, 0, 16, 16, 16]]` se ele for um cubo inteiro: sem isso, a forma é a do cano da planta do coro.
