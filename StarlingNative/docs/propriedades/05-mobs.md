# Mobs: todas as propriedades

Um mob novo fica em `behavior/mobs/`. Para mudar um que já existe no Minecraft, use `behavior/vanilla/`
([no fim da página](#mob-do-minecraft-behaviorvanillanometoml)).

## Mob novo: `behavior/mobs/<id>.toml`

Só `base` é obrigatória.

```toml title="behavior/mobs/guarda.toml"
id = "guarda"                    # id do mob: vira meumod:guarda
name = "Guarda"                  # nome que aparece no jogo
base = "minecraft:zombie"        # mob que serve de base: corpo, sons e inteligência
allowed_in_peaceful = true       # pode existir na dificuldade Pacífico
invulnerable = false             # true: não leva dano nenhum
persistent = true                # não some quando os jogadores se afastam
convert = false                  # não vira outro mob (zumbi que vira afogado)
immune = ["minecraft:fall"]      # tipos de dano que não o atingem
size = [0.6, 1.95, 1.7]          # largura, altura e altura dos olhos, em blocos
shadow_radius = 0.5              # tamanho da sombra no chão
shadow_strength = 1.0            # quão escura é a sombra
tags = ["minecraft:undead"]      # grupos a que ele pertence
spectator_shader = "minecraft:creeper"  # filtro de quem vê pelos olhos dele no modo espectador

[spawn_egg]                      # ovo de spawn (ou só spawn_egg = true, em cinza)
base_color = "#3B5B2A"           # cor da casca
spot_color = "#8FBF5A"           # cor das manchas

[attributes]                     # os números do mob
"minecraft:max_health" = 40      # vida: 2 = um coração
"minecraft:movement_speed" = 0.25 # velocidade (zumbi 0.23, jogador 0.1)
"minecraft:attack_damage" = 6    # dano do golpe
"minecraft:follow_range" = 32    # a quantos blocos ele percebe um alvo
"minecraft:knockback_resistance" = 0.5  # 0 = voa longe ao apanhar, 1 = nem se mexe
"minecraft:armor" = 4            # armadura
"minecraft:armor_toughness" = 0  # resistência da armadura a golpes fortes
"minecraft:step_height" = 1.0    # altura que sobe sem pular
"minecraft:spawn_reinforcements" = 0  # chance de zumbis chamarem ajuda ao apanhar
"minecraft:scale" = 1.2          # tamanho: 1 = normal, 2 = o dobro

[ai]
vanilla_goals = true             # false: tira andar, atacar, passear... (um script assume)
vanilla_targets = true           # false: para de escolher alvos sozinho

[sounds]                         # sons; "none" deixa mudo
ambient = "minecraft:entity.zombie.ambient"  # de vez em quando
hurt = "minecraft:entity.zombie.hurt"        # ao levar dano
death = "minecraft:entity.zombie.death"      # ao morrer
step = "none"                                # ao andar

[[drops]]                        # o que solta ao morrer
item = "minecraft:emerald"
min_count = 1                    # quantidade mínima
max_count = 3                    # quantidade máxima
chance = 0.5                     # 0.5 = metade das vezes
```

### No topo do arquivo

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id | o nome do arquivo |
| `name` | texto | o jogo mostra a chave de tradução |
| `base` | `"minecraft:zombie"`, `"minecraft:skeleton"`, `"minecraft:drowned"`, `"minecraft:villager"`, `"minecraft:wandering_trader"`, `"minecraft:wolf"`, `"minecraft:cat"` ou `"minecraft:parrot"` | erro: é obrigatória |
| `allowed_in_peaceful` | `true` ou `false` | a da base |
| `invulnerable` | `true` ou `false` | `false` |
| `persistent` | `true` ou `false` | `false` |
| `convert` | `true` ou `false` | `true` |
| `immune` | lista de ids de tipo de dano | `[]` |
| `size` | `[largura, altura]` ou `[largura, altura, olhos]`, maior que 0 e até 64 | o da base; olhos a 85% da altura |
| `seats` | lista de 1 a 8 lugares `[lado, altura, frente]`, em blocos a partir dos pés, até 32 | onde a base leva quem monta nela |
| `hitboxes` | lista `[[hitboxes]]` de 1 a 16 partes do corpo | só a caixa de `size` recebe golpes |
| `shadow_radius`, `shadow_strength` | número a partir de 0 | os da base |
| `tags` | lista de tags, sem `#` e sem repetir | `[]` |
| `script` | `"scripts/mobs/<nome>.lua"`: um script que vários mobs dividem | o script com o id do mob, se houver |
| `spectator_shader` | filtro de `assets/shaders/` ou do Minecraft | nenhum |
| `spawn_egg` | `true`, `false` ou a tabela `[spawn_egg]` | sem ovo |

`size` muda a caixa em que o mob esbarra e é acertado, não o desenho. Para mudar os dois juntos, use
`"minecraft:scale"`.

### `[[hitboxes]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `name` | texto, só para você se achar | sem nome |
| `position` | `[lado, altura, frente]` do meio da base da caixa, em blocos a partir dos pés, até 32 | erro: é obrigatória |
| `size` | o lado da caixa, maior que 0 e até 8 | erro: é obrigatória |
| `damage` | de 0 a 100: por quanto o dano é multiplicado ali | `1` |

### `[spawn_egg]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `base_color` | cor | cinza-escuro |
| `spot_color` | cor | cinza-claro |
| `texture` | PNG em `assets/textures/`, no lugar das duas cores | o ovo pintado com as cores |

### `[attributes]`

Todos são números a partir de 0. O que faltar vem da base. Só existem os dez do exemplo acima.

### `[ai]`, `[sounds]` e `[[drops]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `vanilla_goals`, `vanilla_targets` | `true` ou `false` | `true` |
| `ambient`, `hurt`, `death`, `step` | id de som ou `"none"` | o som da base |
| `item` | id completo | erro: é obrigatória em cada `[[drops]]` |
| `min_count` | inteiro a partir de 0 | `1` |
| `max_count` | inteiro a partir de `min_count` | igual a `min_count` |
| `chance` | de 0 a 1 | sempre solta |

Cada `[[drops]]` é sorteado sozinho: o mob pode soltar todos, alguns ou nenhum.

## Mob com modelo do Blockbench

Com `uses_geckolib = true` no manifesto, o mob ganha `[visual]` e `[animations]`:

```toml
[visual]
texture = "assets/textures/entity/bicho.png"                  # a pintura do modelo
model = "assets/geo/entity/bicho.geo.json"                    # o modelo
animation = "assets/animations/entity/bicho.animation.json"   # as animações
glow = "assets/textures/entity/bicho_olhos.png"               # opcional: partes que brilham no escuro

[animations]                          # apelido = nome da animação dentro do arquivo
idle = "animation.bicho.idle"         # parado: obrigatória
walk = "animation.bicho.walk"         # andando: obrigatória
roar = "animation.bicho.roar"         # outros nomes são livres
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `texture` | PNG em `assets/textures/` | erro: é obrigatória |
| `model` | `.geo.json` em `assets/geo/` | erro: é obrigatória |
| `animation` | `.animation.json` em `assets/animations/` | erro: é obrigatória |
| `glow` | PNG com o mesmo molde, transparente onde não brilha | nada brilha |
| `billboard` | `true`: o modelo fica sempre de frente para quem olha, como uma figura de papel | `false` |
| `translucent` | `true`: a transparência do PNG (partes meio apagadas) mistura com o que está atrás, como vidro ou fantasma. Vale para todas as aparências; as camadas de `layers` ficam como são | `false`: cada ponto aparece ou some |
| `held_item` | o osso que mostra o item da mão principal (veja abaixo) | o item não aparece |
| `offhand_item` | o mesmo, para a mão secundária | o item não aparece |
| `variants` | as outras aparências do mob (veja abaixo) | uma só |
| `layers` | as camadas que as aparências ligam (veja abaixo) | nenhuma |

### O item na mão: `[visual.held_item]`

Mostra o que o mob segura (`:set_equipment("main", ...)`), preso a um osso do modelo e acompanhando
a animação. `[visual.offhand_item]` faz o mesmo com a mão secundária.

```toml
[visual.held_item]
bone = "right_arm"
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `bone` | nome do osso no modelo | erro: é obrigatória |
| `offset` | `[lado, altura, frente]` em pixels do modelo, a partir do pivô do osso; frente é negativo | `[1, -10, -2]` (o fim de um braço comum) |
| `rotation` | `[x, y, z]` em graus | `[-90, 0, 0]` |
| `scale` | maior que 0, até 32 | `1` |
| `display` | `hand`, `ground`, `head`, `fixed` ou `none`: qual desenho do item usar | `hand` |

### Várias aparências: `[visual.variants.<nome>]`

O mesmo mob pode trocar de textura, de brilho e até de modelo durante o jogo. O script escolhe com
`mob:set_variant("walking")` e volta à aparência de `[visual]` com `mob:set_variant("default")`.

```toml
[visual.variants.walking]
texture = ["assets/textures/entity/bicho_anda_1.png", "assets/textures/entity/bicho_anda_2.png"]
glow = ["assets/textures/entity/bicho_anda_1_olhos.png", "assets/textures/entity/bicho_anda_2_olhos.png"]
frame_time = 5

[visual.variants.angry]
texture = "assets/textures/entity/bicho_bravo.png"
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `texture` | um PNG, ou uma lista de até 32 que tocam em sequência | erro: é obrigatória |
| `glow` | um PNG, ou um para cada textura | nada brilha nesta aparência |
| `model` | outro `.geo.json`, com os ossos que as animações usam | o modelo de `[visual]` |
| `frame_time` | ticks que cada textura da lista fica, de 1 a 1200 (20 ticks = 1 segundo) | `4` |
| `layers` | `{ camada = "PNG" }`: as camadas de `[visual.layers]` que esta aparência usa | só a pele |

### Camadas: `[visual.layers.<nome>]`

Uma camada é outro PNG desenhado por cima da pele: olhos que brilham, manchas do macho, olhos fechados. Declare cada
uma e ligue-a nas aparências que a usam. Elas são desenhadas na ordem em que aparecem no arquivo.

```toml
[visual.layers.olhos]
glow = true
region = [0, 0, 16, 8]

[visual.variants.noite]
texture = "assets/textures/entity/bicho_bravo.png"
layers = { olhos = "assets/textures/entity/bicho_anda_1_olhos.png" }
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `glow` | `true`: brilha no escuro | `false` |
| `options` | `{ opcao = "PNG" }`: o que `:set_layer()` pode ligar nesta camada | só as aparências a ligam |
| `region` | `[x, y, largura, altura]`: o PNG é só este pedaço da textura, nas medidas do modelo (`texture_width` e `texture_height`) | o PNG tem o molde inteiro |

Use `region` quando houver muitas texturas: um recorte dos olhos ocupa bem menos memória que uma folha inteira quase
vazia. As faces que saem do pedaço não são desenhadas nessa camada.

Para algo que o mob põe e tira, como sela ou armadura, use `options`: a camada fica fora das aparências, e o script a
liga no próprio mob. Assim não é preciso criar uma aparência para cada combinação.

```toml
[visual.layers.sela]
options = { vermelha = "assets/textures/entity/sela_vermelha.png", azul = "assets/textures/entity/sela_azul.png" }
```

```lua
mob:set_layer("sela", "azul")   -- "" tira
```

A escolha fica salva com o mob, continua valendo quando `:set_variant()` troca a aparência e é lida por
`mob:layer("sela")`. Todos os PNG de uma camada usam a mesma `region`.

Os apelidos `death`, `hurt`, `water` e `baby` são usados sozinhos quando existem. Para escolher quando cada animação toca,
veja [Animações](06-animacoes.md).

## Mob do Minecraft: `behavior/vanilla/<nome>.toml`

```toml title="behavior/vanilla/zumbi_forte.toml"
target = "minecraft:zombie"      # o mob que muda
existing = true                  # muda também os que já estão no mundo

[attributes]                     # os mesmos de um mob novo
"minecraft:max_health" = 40

[ai]                             # as mesmas de um mob novo
vanilla_goals = true
vanilla_targets = true

[visual]                         # troca a imagem dele no jogo todo
texture = "assets/textures/entity/zumbi_novo.png"  # a sua imagem
replaces = "entity/zombie/zombie" # a imagem do Minecraft que sai, sem .png

[drops]
mode = "add"                     # soma ao que ele já solta; "replace" troca tudo

[[drops.items]]                  # iguais aos [[drops]] de um mob novo
item = "minecraft:emerald"
min_count = 1
max_count = 2
chance = 0.1
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `target` | id de um mob do Minecraft | erro: é obrigatória |
| `existing` | `true` ou `false` (só os que nascerem depois) | `true` |
| `texture`, `replaces` | sempre as duas juntas | a imagem não muda |
| `mode` | `"add"` ou `"replace"` | `"add"` |
| `items` | lista `[[drops.items]]` | nenhum drop novo |

`replace` e `[visual]` podem conflitar com outros mods que mexam no mesmo mob; o compilador avisa.

Mais exemplos em [Mobs](../02-conteudo/mobs.md) e [Mobs vanilla](../02-conteudo/mobs-vanilla.md).
