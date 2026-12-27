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

**Situações** (`[when]`): a primeira que valer, nesta ordem, escolhe a animação.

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
| `idle` | nenhuma das outras (obrigatória) |

As que vêm depois de `moving` só trocam a animação de quem está parado: `has_target`, por exemplo, é
a pose de alerta. Para mudar a prioridade, use `order` com todas as situações de `[when]`, menos
`idle`, na ordem que quiser.

`attacking`, `has_target`, `chasing`, `on_fire`, `in_lava`, `under_water`, `jumping`, `falling`, `climbing`, `riding`, `ridden`, `low_health`, `frozen`, `using_item`, `blocking`, `tamed`, `holding_item`, `armored` são calculadas no servidor, só para os mobs que as usam, e
enviadas quando mudam. `jumping` e `falling` também valem para mobs que voam subindo ou descendo.

**Modos**: `loop` repete (padrão), `once` toca uma vez e para, `hold` toca uma vez e
fica no último quadro.

**Easing**: `linear`, `step`, `catmullrom` ou `easeIn`/`easeOut`/`easeInOut` +
`Sine`, `Quad`, `Cubic`, `Quart`, `Quint`, `Expo`, `Circ`, `Back`, `Elastic`,
`Bounce` (ex.: `easeOutBounce`).

**Gatilhos**: ficam num segundo controlador, `acoes`, que só toca o que for
disparado e passa por cima da locomoção nos ossos que a animação mexe (um golpe
mexe o braço enquanto as pernas continuam andando). `trigger_transition` (padrão 2)
é a mistura dele, na entrada e na saída. Um gatilho novo substitui o que estiver tocando.
Um gatilho com `bones = ["pescoco"]` mexe só nesses ossos e nos filhos deles, e toca junto
com os outros: um dragão sopra enquanto anda ou voa. No script:

```lua
mob:play_animation("rugido")   -- todos os jogadores perto veem
mob:stop_animation()           -- para todos os gatilhos (necessário para os de mode = "loop")
mob:stop_animation("furioso")  -- para só este; os outros continuam
```

O nome é conferido na compilação. O pedido vai pela sincronização da RustGeckoLib;
um jogador que chega depois do pedido não vê as que tocam uma vez, mas vê as de `loop` e
`hold` que ainda não foram paradas. Para o golpe, use a situação
`attacking`; o gatilho serve para o que só o seu script sabe (veja `exemplos/mob_animado`).

Sem arquivo de controls, o mob usa `idle`, `walk` e, se declarados em
`[animations]`, `death`, `hurt`, `water` e `baby`. Controls requer
`uses_geckolib = true`, um mob existente com visual GeckoLib e só um arquivo por mob.

## Corpo grande: olhar, cauda, voo e distância

```toml
[render.look]                                  # o pescoço inteiro olha, e não só a cabeça
bones = ["pescoco", "cabeca"]

[[render.trail]]                               # a cauda se atrasa nas curvas
bones = ["cauda1", "cauda2", "cauda3"]

[render.lean]                                  # tomba nas curvas, só voando
bone = "corpo"
during = ["fly"]

[render.lod]                                   # de longe, custa menos
animate = [{ distance = 24, every = 2 }]
hide = [{ distance = 32, bones = ["garras"] }]
```

Os três primeiros somam à animação: ela não precisa prever o movimento. O brilho (`glow`) já desenha sozinho
só as faces que têm algum pixel no PNG dele, então olhos que brilham custam quase nada.

Para medir antes e depois, um comando pode mostrar `player:render_stat("faces")` (faces desenhadas por segundo) e
`player:render_stat("animation_ms")` (tempo gasto animando). Vale para quem joga sozinho ou abriu o mundo; num
servidor dedicado, o número é 0. Todas as propriedades: [Animações](../propriedades/06-animacoes.md).
