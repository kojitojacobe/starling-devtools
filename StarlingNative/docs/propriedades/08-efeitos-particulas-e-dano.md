# Efeitos, partículas e dano: todas as propriedades

Nos três, o id vem do nome do arquivo: `behavior/effects/paralisia.toml` vira `meumod:paralisia`.

## Efeito: `behavior/effects/<nome>.toml`

```toml title="behavior/effects/paralisia.toml"
name = "Paralisia"               # nome que aparece no jogo
category = "harmful"             # ruim: aparece em vermelho na dica da poção
color = "#660000"                # cor da poção e das partículas
icon = "assets/textures/mob_effect/paralisia.png"  # ícone, 18x18
particle = "meumod:faisca"       # troca os redemoinhos por esta partícula

[[modifiers]]                    # um atributo que muda enquanto o efeito dura
attribute = "minecraft:movement_speed"  # qual atributo
amount = -0.5                    # quanto, vezes o nível do efeito
operation = "add_multiplied_total"  # como a conta é feita
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `name` | texto | o jogo mostra a chave de tradução |
| `category` | `"beneficial"`, `"harmful"` ou `"neutral"` | `"neutral"` |
| `color` | cor | erro: é obrigatória |
| `icon` | PNG, de preferência 18x18 | textura de "não encontrada", com um aviso |
| `particle` | id de partícula | os redemoinhos comuns |
| `particle_color` | cor dos redemoinhos; não combina com `particle` | a de `color` |
| `modifiers` | lista `[[modifiers]]`, um por atributo | nada muda |

Em cada `[[modifiers]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `attribute` | id de atributo | erro: é obrigatória |
| `amount` | número, negativo diminui | erro: é obrigatória |
| `operation` | `"add_value"` (soma o número), `"add_multiplied_base"` (soma uma parte do valor de base) ou `"add_multiplied_total"` (multiplica o resultado) | `"add_multiplied_total"` |

Com `add_multiplied_total`, `-0.5` é metade, `-1` é zero e `0.2` é 20% a mais.

## Partícula: `behavior/particles/<nome>.toml`

```toml title="behavior/particles/faisca.toml"
textures = ["assets/textures/particle/faisca_0.png", "assets/textures/particle/faisca_1.png"]  # os quadros
animation = "loop"               # como os quadros passam
frame_ticks = 3                  # ticks por quadro; só com "loop"
lifetime = 40                    # quanto vive, em ticks
gravity = 0.5                    # quanto cai; negativo sobe, como fumaça
friction = 0.96                  # quanto da velocidade sobra a cada tick
size = [0.1, 0.0]                # tamanho no começo e no fim da vida
alpha = [1.0, 0.0]               # opacidade no começo e no fim: some aos poucos
velocity = [0.0, 0.1, 0.0]       # velocidade inicial em x, y e z
velocity_jitter = [0.02, 0.0, 0.02]  # quanto a velocidade varia de uma para outra
always_visible = false           # aparece mesmo com Partículas em "Mínimas"
```

| Propriedade | Valores |
| --- | --- |
| `textures` | obrigatória: um PNG ou uma lista, em `assets/textures/particle/` |
| `animation` | `"age"` (do 1º ao último durante a vida), `"loop"` (repete), `"random"` (sorteia um) ou `"first"` (só o 1º) |
| `frame_ticks` | inteiro de 1 a 200 |
| `lifetime` | inteiro de 1 a 12000 |
| `gravity` | de -100 a 100 |
| `friction` | de 0 a 1 |
| `size` | `[começo, fim]`, de 0 a 16: metade da largura, em blocos |
| `alpha` | `[começo, fim]`, de 0 a 1 |
| `velocity` | `[x, y, z]`, de -16 a 16 |
| `velocity_jitter` | `[x, y, z]`, de 0 a 16 |
| `always_visible` | `true` ou `false`: ignora a opção Partículas do jogador |

Fora `textures`, todas são opcionais; o que faltar usa o padrão do Starling.

## Tipo de dano: `behavior/damage_types/<nome>.toml`

```toml title="behavior/damage_types/fervura.toml"
death_message = "%1$s foi fervido"  # mensagem de morte; %1$s é quem morreu
death_message_player = "%1$s foi fervido fugindo de %2$s"  # com um atacante, o %2$s
exhaustion = 0.1                 # fome que o dano gasta
scaling = "never"                # se a dificuldade muda o dano
effects = "burning"              # som de quem leva o dano
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `death_message` | texto com `%1$s` | erro: é obrigatória |
| `death_message_player` | texto com `%1$s` e, se quiser, `%2$s` | a de `death_message` |
| `exhaustion` | número a partir de 0 | `0.1` |
| `scaling` | `"never"`, `"always"` ou `"when_caused_by_living_non_player"` (só quando vem de um mob) | `"never"` |
| `effects` | `"hurt"`, `"thorns"`, `"drowning"`, `"burning"`, `"poking"` ou `"freezing"` | o som comum |

Use no script com `alvo:hurt(4, "meumod:fervura")`, ou em `immune` de um mob.

Mais em [Efeitos e poções](../02-conteudo/efeitos-e-pocoes.md), [Partículas](../02-conteudo/particulas.md) e
[Tipos de dano](../02-conteudo/tipos-de-dano.md).
