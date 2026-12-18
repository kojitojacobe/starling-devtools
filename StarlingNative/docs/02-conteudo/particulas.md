# Partículas

`behavior/particles/<nome>.toml` declara uma partícula com textura própria. Vira o
id `<mod>:<nome>`, usado como as vanilla (`mob:particles("meumod:faisca")`) e no
`particle` de um efeito. Não gera código: é o formato declarativo do Starling
(`sunrise:behaviour`). Só jogadores do Starling a veem.

```toml
[particle]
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
```

Todos os campos menos `textures` são opcionais.
