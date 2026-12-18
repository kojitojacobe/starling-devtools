# Controles de animação

Um arquivo opcional `behavior/controls/<mob-id>.toml` escolhe as animações do mob
GeckoLib. Só `mob` e `[when]` com `idle` e `moving` são obrigatórios:

```toml
mob = "bicho"
controller = "locomotion"
transition_ticks = 4          # ticks de mistura ao trocar de animação (0 a 200)
speed = 1.0                   # velocidade das animações (maior que 0, até 10)
easing = "easeInOutSine"      # curva de todos os keyframes (padrão: a do arquivo)
run_threshold = 0.5           # quanto as pernas mexem para contar como "running" (0 a 1)
order = ["dead", "hurt", "running", "moving"]   # prioridade própria (opcional)

[when]                        # estado = animação de [animations] do mob
idle = "idle"
moving = "walk"
running = "run"
in_water = "swim"
dead = { animation = "death", mode = "hold" }   # mode: loop | once | hold

[triggers]                    # tocadas pelos scripts: mob:play_animation("rugido")
rugido = "roar"                                  # padrão: uma vez
furioso = { animation = "angry", mode = "loop" } # repete até mob:stop_animation()

[render]
head_bone = "cabeca"          # osso que olha para onde a cabeça do mob olha
death_rotation = 0            # graus que o modelo tomba ao morrer (padrão 90)
keyframe_sounds = true        # toca os sound_effects das animações (padrão true)
hurt_tint = true              # fica vermelho ao levar dano (padrão true)
```

O nome do arquivo tem de ser o valor de `mob`. Os nomes em `[when]` e `[triggers]`
são chaves de `[animations]` no TOML do mob, que aceita nomes livres além de `idle`
e `walk`:

```toml
[animations]
idle = "animation.bicho.idle"
walk = "animation.bicho.walk"
run = "animation.bicho.run"
roar = "animation.bicho.roar"
```

**Estados** (o renderer do Starling informa cada um):

| Estado | Quando |
| --- | --- |
| `idle` | nenhum outro vale (obrigatório) |
| `moving` | andando (obrigatório) |
| `running` | as pernas mexem mais que `run_threshold` |
| `dead` | morrendo (padrão `hold`: para no último quadro) |
| `hurt` | piscando vermelho depois de levar dano |
| `in_water` | dentro da água |
| `swimming` | na pose de nado |
| `baby` | filhote |
| `crouching` | agachado |
| `sleeping` | dormindo |
| `sitting` | sentado (lobo, gato...) |
| `flying` | planando de élitro |

Ordem padrão: `dead`, `sleeping`, `hurt`, `flying`, `swimming`, `in_water`,
`sitting`, `crouching`, `baby`, `running`, `moving`; o primeiro que valer escolhe a
animação, e `idle` fica para quando nenhum vale. Com `order`, liste todos os estados
usados em `[when]` (menos `idle`) na ordem que quiser.

**Modos**: `loop` repete (padrão), `once` toca uma vez e para, `hold` toca uma vez e
fica no último quadro.

**Easing**: `linear`, `step`, `catmullrom` ou `easeIn`/`easeOut`/`easeInOut` +
`Sine`, `Quad`, `Cubic`, `Quart`, `Quint`, `Expo`, `Circ`, `Back`, `Elastic`,
`Bounce` (ex.: `easeOutBounce`).

**Gatilhos**: ficam num segundo controlador, `acoes`, que só toca o que for
disparado e passa por cima da locomoção nos ossos que a animação mexe (um golpe
mexe o braço enquanto as pernas continuam andando). `trigger_transition` (padrão 2)
é a mistura dele. Um gatilho novo substitui o que estiver tocando. No script:

```lua
mob:play_animation("rugido")   -- todos os jogadores perto veem
mob:stop_animation()           -- para o gatilho (necessário para os de mode = "loop")
```

O nome é conferido na compilação. O pedido vai pela sincronização da RustGeckoLib;
um jogador que chega depois do pedido não vê aquela animação. Ataque não é estado
(o renderer não sabe quando o mob golpeia): use um gatilho no `on_tick`, marcado
pelo `on_attack` em `mob.vars` (veja `exemplos/mob_animado`).

Sem arquivo de controls, o mob usa `idle`, `walk` e, se declarados em
`[animations]`, `death`, `hurt`, `water` e `baby`. Controls requer
`uses_geckolib = true`, um mob existente com visual GeckoLib e só um arquivo por mob.
