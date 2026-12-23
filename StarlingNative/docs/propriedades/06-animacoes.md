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

[render]
head_bone = "cabeca"             # osso que vira para onde o mob olha
death_rotation = 0               # quantos graus tomba ao morrer
keyframe_sounds = true           # toca os sons postos na animação no Blockbench
hurt_tint = true                 # fica vermelho ao levar dano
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
| `mode` | `"loop"` (repete), `"once"` (toca uma vez) ou `"hold"` (para no último quadro) | `[when]`: `"loop"`, e `dead`: `"hold"`; `[triggers]`: `"once"` |

## `[render]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `head_bone` | nome de um osso do modelo | a cabeça não acompanha o olhar |
| `death_rotation` | de 0 a 360 | `90` |
| `keyframe_sounds` | `true` ou `false` | `true` |
| `hurt_tint` | `true` ou `false` | `true` |

Mais em [Controles de animação](../02-conteudo/controles-de-animacao.md).
