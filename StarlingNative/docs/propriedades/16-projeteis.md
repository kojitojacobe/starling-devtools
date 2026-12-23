# Projéteis: todas as propriedades

Arquivo: `behavior/projectiles/<nome>.toml`. O nome do arquivo é o id: vira `meumod:<nome>`.

```toml title="behavior/projectiles/raio_magico.toml"
name = "Raio mágico"             # nome da entidade
texture = "assets/textures/item/raio_magico.png"  # a imagem dele no ar
damage = 6                       # meio coração cada ponto
speed = 1.8                      # blocos por tick, no :shoot()
spread = 2                       # erro da mira
gravity = false                  # não cai
lifetime = 4                     # segundos até sumir
pierce = 2                       # atravessa dois e para no terceiro
fire_seconds = 3                 # põe fogo em quem acerta
trail = "minecraft:end_rod"      # partícula do rastro
hit_particles = "minecraft:crit" # partículas do impacto
shoot_sound = "minecraft:entity.blaze.shoot"      # som do :shoot()
hit_sound = "minecraft:block.amethyst_block.hit"  # som do impacto
effects = [{ effect = "minecraft:slowness", level = 2, seconds = 3 }]  # em quem acerta

[explosion]                      # explode ao parar
power = 2                        # creeper 3, TNT 4
fire = false                     # espalha fogo
break_blocks = false             # quebra blocos
```

Um item que se arremessa:

```toml title="behavior/items/pedrinha.toml"
name = "Pedrinha"
template = "minecraft:stick"
texture = "assets/textures/item/pedrinha.png"
```

```toml title="behavior/projectiles/pedrinha_voando.toml"
item = "pedrinha"                # usar o item arremessa
damage = 2
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `name` | texto | o nome do arquivo |
| `texture` | PNG em `assets/textures/item/` | erro, se também não houver `item` |
| `model` | JSON em `assets/models/item/`, junto com `texture` | a imagem plana |
| `item` | id de um item seu, no lugar de `texture` | só um script atira o projétil |
| `damage` | de 0 a 1000 | `0`: só empurra, como a bola de neve |
| `speed` | de 0.05 a 10; vale no `:shoot()` | `1.5` |
| `spread` | de 0 a 100; vale no `:shoot()` | `0` |
| `gravity` | `true` ou `false` | `true` |
| `lifetime` | segundos, de 0.05 a 300 | `10` |
| `pierce` | inteiro de 0 a 100: quantas entidades atravessa | `0` |
| `fire_seconds` | de 0 a 300 | `0` |
| `trail` | id de partícula, do jogo ou sua | sem rastro |
| `hit_particles` | id de partícula, do jogo ou sua | migalhas do item |
| `shoot_sound` | id de som | sem som no `:shoot()` |
| `hit_sound` | id de som | sem som |
| `effects` | lista de efeitos | nenhum |
| `explosion` | tabela com `power` | não explode |

**Cada item arremessa um projétil só.** Dois projéteis não podem ter o mesmo `item`.

**Partículas que pedem mais dados** (como `minecraft:dust`, que pede uma cor) não servem em `trail` nem em
`hit_particles`.

## `effects`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `effect` | id do efeito | erro: é obrigatória |
| `level` | inteiro de 1 a 256 | `1` |
| `seconds` | número maior que 0 | `5` |

## `[explosion]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `power` | de 0.1 a 16 | erro: é obrigatória |
| `fire` | `true` ou `false` | `false` |
| `break_blocks` | `true` ou `false`; também segue a regra `mob_griefing` | `false` |

Mais em [Projéteis](../02-conteudo/projeteis.md).
