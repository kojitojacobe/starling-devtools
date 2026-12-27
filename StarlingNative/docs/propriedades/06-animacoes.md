# Animações: todas as propriedades

Arquivo: `behavior/controls/<mob>.toml`.

Escolhe quando cada animação de um mob com modelo do Blockbench toca. É opcional, e o nome do arquivo precisa ser o id
do mob.

```toml title="behavior/controls/bicho.toml"
mob = "bicho"                    # id do mob
controller = "locomotion"        # nome interno do controlador; pode deixar este
transition_ticks = 4             # tempo de mistura ao trocar de animação
speed = 1.0                      # velocidade: 2 = o dobro
easing = "easeInOutSine"         # suavidade do movimento entre os quadros-chave
run_threshold = 0.5              # quanto as pernas mexem para contar como correndo
order = ["dead", "hurt", "attacking", "in_water", "running", "moving"]  # quem ganha quando dois valem
trigger_transition = 2           # tempo de mistura das animações dos gatilhos

[when]                           # situação = apelido de [animations] do mob
idle = "idle"                    # parado: obrigatória
moving = "walk"                  # andando: obrigatória
running = "run"
in_water = "swim"
hurt = "walk"
attacking = "attack"             # acabou de acertar um golpe
dead = { animation = "death", mode = "hold" }  # hold: para no último quadro

[triggers]                       # tocadas pelo script: mob:play_animation("rugido")
rugido = "roar"
furioso = { animation = "angry", mode = "loop" }  # loop: repete até mob:stop_animation()
sopro = { animation = "angry", mode = "loop", bones = ["pescoco"] }  # só o pescoço e o que vem nele

[render]
death_rotation = 0               # quantos graus tomba ao morrer
keyframe_sounds = true           # toca os sons postos na animação no Blockbench
hurt_tint = true                 # fica vermelho ao levar dano
part_light = false               # true: cada parte do corpo recebe a luz de onde está

[render.look]                    # pescoço e cabeça viram juntos para onde o mob olha
bones = ["pescoco", "cabeca"]
max_yaw = 75
max_pitch = 60

[[render.trail]]                 # cauda que demora a acompanhar as curvas
bones = ["cauda1", "cauda2"]
delay = 8
max_angle = 60
strength = 1

[render.lean]                    # o corpo tomba nas curvas e aponta para onde sobe ou desce
bone = "corpo"
roll = 20
pitch = 20
during = ["run"]                 # só enquanto uma destas toca

[render.lod]                     # de longe, o mob custa menos
glow_distance = 32
max_distance = 160
animate = [{ distance = 24, every = 2 }, { distance = 48, every = 4 }]
hide = [{ distance = 32, bones = ["garras"] }]
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `mob` | id do mob, igual ao nome do arquivo | erro: é obrigatória |
| `controller` | id; `acoes` é reservado | `"locomotion"` |
| `transition_ticks` | inteiro de 0 a 200 | `5` |
| `trigger_transition` | inteiro de 0 a 200 | `2` |
| `speed` | maior que 0, até 10 | `1` |
| `easing` | `linear`, `step`, `catmullrom`, ou `easeIn`, `easeOut`, `easeInOut` + `Sine`, `Quad`, `Cubic`, `Quart`, `Quint`, `Expo`, `Circ`, `Back`, `Elastic`, `Bounce` | a de cada animação |
| `run_threshold` | entre 0 e 1 | `0.6` |
| `order` | lista com todas as situações de `[when]`, menos `idle` | a ordem da tabela abaixo |
| `when` | tabela; `idle` e `moving` são obrigatórias | erro: é obrigatória |
| `triggers` | tabela de nome = animação | nenhum gatilho |
| `render` | tabela | os padrões abaixo |

## Situações de `[when]`

Na ordem em que o compilador confere, se você não escrever `order`:

| Situação | Quando |
| --- | --- |
| `dead` | morrendo |
| `emerging` | saindo do chão (Warden) |
| `digging` | entrando no chão (Warden) |
| `roaring` | na pose de rugido (Warden) |
| `sniffing` | na pose de farejar (Warden) |
| `sleeping` | dormindo |
| `hurt` | piscando vermelho depois de levar dano |
| `attacking` | acabou de acertar um golpe (meio segundo) |
| `spinning` | no giro do tridente com Correnteza |
| `long_jumping` | no salto longo (cabra, sapo, Breeze) |
| `flying` | planando (élitro) |
| `in_lava` | dentro da lava |
| `swimming` | na pose de nado |
| `under_water` | com a cabeça debaixo da água |
| `in_water` | dentro da água |
| `climbing` | subindo escada ou trepadeira |
| `riding` | montado em algo |
| `sitting` | sentado |
| `jumping` | fora do chão, subindo |
| `falling` | fora do chão, descendo |
| `blocking` | bloqueando com escudo |
| `using_item` | usando um item (arco, comida...) |
| `on_fire` | pegando fogo |
| `frozen` | congelando (neve fofa) |
| `upside_down` | de cabeça para baixo (nome Dinnerbone ou Grumm) |
| `crouching` | agachado |
| `baby` | filhote |
| `chasing` | tem um alvo e está andando |
| `running` | andando rápido (limiar em run_threshold) |
| `moving` | andando (obrigatório) |
| `ridden` | com alguém montado nele |
| `has_target` | tem um alvo |
| `low_health` | com 25% da vida ou menos |
| `holding_item` | com um item na mão principal |
| `armored` | vestindo alguma armadura |
| `tamed` | domesticado |
| `looking_up` | com a cabeça virada para cima (mais de 30 graus) |
| `looking_down` | com a cabeça virada para baixo (mais de 30 graus) |
| `idle` | nenhuma das outras |

## Animação com modo

Em `[when]` e `[triggers]`, escreva só o apelido ou uma tabela:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `animation` | apelido de `[animations]` | erro: é obrigatória na tabela |
| `bones` | só em `[triggers]`: lista de ossos; a animação mexe neles e nos filhos deles, e toca junto com os outros gatilhos | o corpo todo |
| `mode` | `"loop"` (repete), `"once"` (toca uma vez) ou `"hold"` (para no último quadro) | `[when]`: `"loop"`, e `dead`: `"hold"`; `[triggers]`: `"once"` |

## `[render]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `head_bone` | nome de um osso do modelo | a cabeça não acompanha o olhar |
| `death_rotation` | de 0 a 360 | `90` |
| `keyframe_sounds` | `true` ou `false` | `true` |
| `hurt_tint` | `true` ou `false` | `true` |
| `part_light` | `true` ou `false`; para mobs grandes, custa mais para desenhar | `false`: o corpo todo com a luz dos pés |

### `[render.look]`

Vários ossos dividem o giro de olhar, somado à animação. Use isto **ou** `head_bone`.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `bones` | lista de ossos, da base do pescoço à cabeça | erro: é obrigatória |
| `max_yaw` | de 0 a 180: o máximo para os lados, em graus | `75` |
| `max_pitch` | de 0 a 90: o máximo para cima e para baixo | `60` |

### `[[render.trail]]`

Uma cauda (ou outra corrente de ossos) que fica para trás quando o corpo gira. Uma tabela para cada.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `bones` | lista de ossos, da base à ponta | erro: é obrigatória |
| `delay` | de 0.5 a 100: ticks para alcançar o corpo; maior = mais mole | `8` |
| `max_angle` | de 0 a 360: o máximo que a corrente toda dobra | `60` |
| `strength` | de -4 a 4: quanto do giro fica para trás | `1` |

### `[render.lean]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `bone` | o osso do corpo, que leva os outros junto | erro: é obrigatória |
| `roll` | de 0 a 90: o máximo que tomba na curva | `20` |
| `pitch` | de 0 a 90: o máximo que aponta para cima ou para baixo | `20` |
| `during` | lista de apelidos de `[animations]` | sempre |

### `[render.lod]`

As distâncias, em blocos, valem para o mob no tamanho normal e crescem com o `minecraft:scale`: um mob 4 vezes maior
guarda os detalhes até 4 vezes mais longe.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `glow_distance` | de 0 a 1024: até onde o `glow` aparece | sempre |
| `max_distance` | de 1 a 1024: além disso, o mob nem é desenhado | sempre |
| `animate` | lista de `{ distance, every }`: além de `distance`, calcula 1 quadro a cada `every` (2 a 20) e suaviza os outros | todos os quadros |
| `hide` | lista de `{ distance, bones }`: além de `distance`, esses ossos (e os filhos) somem | nenhum |

Mais em [Controles de animação](../02-conteudo/controles-de-animacao.md).
