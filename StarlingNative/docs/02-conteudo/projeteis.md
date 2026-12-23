# Projéteis

Cada `behavior/projectiles/<nome>.toml` cria um projétil: bola de fogo, faca de arremesso, tiro de
chefe.

```toml
# behavior/projectiles/fire_ball.toml
name = "Bola de fogo"
texture = "assets/textures/item/fire_ball.png"
damage = 6
speed = 1.4              # blocos por tick
gravity = false          # voa reto
fire_seconds = 3         # põe fogo em quem acerta
trail = "minecraft:flame"

[explosion]
power = 1.5
```

## Atirar

Qualquer entidade atira, em qualquer script com acesso ao mundo:

```lua
jogador:shoot("fire_ball")              -- para onde olha
mob:shoot("fire_ball", alvo)            -- em alguém, ou num vec
mob:shoot("fire_ball", alvo, 15)        -- 15 graus à direita do alvo

for i = -2, 2 do                        -- cinco tiros em leque
  mob:shoot("fire_ball", alvo, i * 15)
end
```

Com `gravity = true` (o padrão), o tiro num alvo sai um pouco para cima, para compensar a queda.
`:shoot()` devolve o projétil, ou `nil` se não deu para atirar.

## A aparência

| Você quer | Escreva |
| --- | --- |
| uma imagem plana, sempre de frente para quem vê | `texture` |
| um modelo 3D | `texture` e `model` (um JSON de `assets/models/item/`) |
| um item que o jogador arremessa ao usar | `item = "knife"`, um item seu |

Com `item`, usar o item já arremessa e gasta um, como a bola de neve, sem script. Nesse caso a força é
sempre a da bola de neve; `speed` e `spread` valem só para o `:shoot()`.

## Script

`behavior/scripts/projectiles/<nome>.lua` é opcional:

```lua
vars = { ticks = 0 }

function on_tick(projectile)
  projectile.vars.ticks = projectile.vars.ticks + 1
end

function on_hit(projectile, target, owner)
  if target == owner then
    return false                        -- atravessa
  end
  target:push(vec(0, 0.8, 0))
end

function on_hit_block(projectile, point, block, owner)
  projectile:set_block(point + vec(0, 1, 0), "minecraft:fire")
end
```

| Evento | Quando | Devolva |
| --- | --- | --- |
| `on_launch(projectile, owner)` | acabou de sair | — |
| `on_tick(projectile)` | a cada tick no ar | — |
| `on_hit(projectile, target, owner)` | vai acertar uma entidade, antes do dano | `false` = atravessa |
| `on_hit_block(projectile, point, block, owner)` | vai acertar um bloco | `false` = atravessa |
| `on_expire(projectile)` | o `lifetime` acabou | — |

- `owner` é quem atirou, ou `nil` se ele não existe mais.
- Um projétil também atira: `projectile:shoot("faisca", alvo)` no `on_expire` faz um tiro que se
  divide. O dono passa adiante.
- Escudo e invulnerabilidade seguram o dano, o fogo e os efeitos. O `on_hit` roda mesmo assim.
- Para mirar sozinho, mude a velocidade no `on_tick` com `:set_velocity()`.

Todas as chaves estão em [Projéteis: todas as propriedades](../propriedades/16-projeteis.md). O exemplo
[`exemplos/magia`](../../exemplos/magia/fonte/) tem um cajado, uma faca e um mago que atira em leque.
