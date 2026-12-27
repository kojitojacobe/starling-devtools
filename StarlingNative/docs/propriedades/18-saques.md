# Saques

Cada arquivo `behavior/loot/<id>.toml` é uma tabela de saque própria: o que um baú do seu mod pode ter dentro.

```toml title="behavior/loot/tesouro.toml"
rolls = [2, 5]                  # quantos itens saem

[[items]]
item = "minecraft:diamond"
count = [1, 3]
weight = 2                      # sai o dobro de vezes de um item com weight = 1

[[items]]
item = "minecraft:iron_sword"
enchant = [20, 30]              # encantado como na mesa, com esses níveis

[[items]]                       # sem item: às vezes não sai nada
weight = 3
```

No script, `player:set_container_loot(ponto, "meu_mod:tesouro")` põe o saque num baú, e o sorteio acontece
quando alguém o abre.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `rolls` | inteiro de 0 a 64 ou `[mínimo, máximo]` | `1` |
| `items` | de 1 a 256 tabelas `[[items]]` | erro: é obrigatória |

Dá para pôr o saque também nos baús do próprio jogo:

```toml title="behavior/loot/manuscritos.toml"
add_to = ["minecraft:chests/simple_dungeon", "minecraft:chests/desert_pyramid"]
chance = 0.35                   # em 35% desses baús
rolls = [1, 3]

[[items]]
item = "minecraft:writable_book"
```

Os itens saem junto com os que o baú já teria. O jogo lê as tabelas quando o mundo abre: só mudam os baús que
ninguém abriu ainda.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `add_to` | lista de ids completos de saques do jogo ou de outro mod | só o seu saque |
| `chance` | número maior que 0, até 1 | `1`: sempre |

Em cada `[[items]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `item` | id de um item seu ou id completo | não sai nada quando esta linha é sorteada |
| `count` | inteiro de 1 a 64 ou `[mínimo, máximo]` | `1` |
| `weight` | inteiro de 1 a 10000 | `1` |
| `enchant` | nível de 1 a 100 ou `[mínimo, máximo]` | sem encantamento |

O id do saque é o nome do arquivo. O que cai de um bloco ou de um mob fica no arquivo dele, em `drops`.
