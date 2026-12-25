# Partículas

`behavior/particles/<nome>.toml` declara uma partícula com textura própria. Vira o
id `<mod>:<nome>`, usado como as vanilla (`mob:particles("meumod:faisca")`) e no
`particle` de um efeito. Sem `always_visible`, não gera código: é o formato declarativo do Starling
(`sunrise:behaviour`). Só jogadores do Starling a veem.

```toml
textures = ["assets/textures/particle/faisca_0.png", "assets/textures/particle/faisca_1.png"]
animation = "loop"        # age (1º ao último durante a vida) | loop | random | first
frame_ticks = 3           # só com loop (1 a 200)
lifetime = 40             # ticks (1 a 12000)
gravity = 0.5             # negativo sobe (-100 a 100)
friction = 0.96           # 0 a 1
size = [0.1, 0.0]         # meia largura em blocos: começo e fim da vida (0 a 16)
alpha = [1.0, 0.0]        # opacidade: começo e fim (0 a 1)
velocity = [0.0, 0.1, 0.0]
velocity_jitter = [0.02, 0.0, 0.02]
always_visible = false    # true = aparece mesmo com Partículas em "Mínimas"
```

Todos os campos menos `textures` são opcionais.

| Chave | O que faz |
| --- | --- |
| `textures` | os quadros da animação, PNGs de `assets/textures/particle/` |
| `animation` | como os quadros mudam: ao longo da vida, em loop, sorteado ou só o primeiro |
| `lifetime` | quanto tempo a partícula dura (20 ticks = 1 segundo) |
| `gravity` | quanto ela cai; negativo faz subir, como fumaça |
| `friction` | quanto ela perde de velocidade a cada tick (1 = não perde) |
| `size` e `alpha` | tamanho e opacidade no começo e no fim: a partícula muda aos poucos entre os dois |
| `velocity` e `velocity_jitter` | a velocidade inicial e quanto ela varia de uma partícula para outra |
| `always_visible` | `true` faz a partícula aparecer mesmo com a opção Partículas em "Mínimas" e de longe. Use só nas que contam a história, como o sangue de uma cena: quem escolheu "Mínimas" quer um jogo mais leve |

## Usar a partícula

```lua
-- 12 faíscas espalhadas meio bloco em volta do mob
mob:particles("meumod:faisca", 12, 0.5)
```

Num efeito, `particle = "meumod:faisca"` troca as bolinhas coloridas pela sua partícula (veja
[Efeitos e poções](efeitos-e-pocoes.md)).
