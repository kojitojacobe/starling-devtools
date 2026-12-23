# Trocas: todas as propriedades

Arquivo: `behavior/trades/<nome>.toml`. O nome é livre.

```toml title="behavior/trades/fazendeiro.toml"
profession = "farmer"            # de qual aldeão

[[trades]]                       # uma troca; repita para ter mais
level = 2                        # nível do aldeão, de 1 a 5
wants = { item = "minecraft:emerald", count = 5 }  # o que ele pede
also_wants = "minecraft:wheat"   # um segundo item que ele pede
gives = { item = "minecraft:golden_carrot", count = 2 }  # o que ele dá
max_uses = 12                    # vezes até ele precisar repor
xp = 5                           # experiência que o aldeão ganha
price_change = 0.05              # quanto a sua fama muda o preço
```

O comerciante ambulante usa `pool` no lugar de `level`:

```toml title="behavior/trades/ambulante.toml"
profession = "wandering_trader"

[[trades]]
pool = "common"                  # em qual lista a troca entra
wants = "minecraft:emerald"
gives = { item = "minecraft:cookie", count = 6 }
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `profession` | `"armorer"` (armeiro), `"butcher"` (açougueiro), `"cartographer"` (cartógrafo), `"cleric"` (clérigo), `"farmer"` (fazendeiro), `"fisherman"` (pescador), `"fletcher"` (flecheiro), `"leatherworker"` (coureiro), `"librarian"` (bibliotecário), `"mason"` (pedreiro), `"shepherd"` (pastor), `"toolsmith"` (ferramenteiro), `"weaponsmith"` (ferreiro de armas) ou `"wandering_trader"` (comerciante ambulante) | erro: é obrigatória |
| `trades` | uma ou mais `[[trades]]` | erro: é obrigatória |

## `[[trades]]`

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `level` | inteiro de 1 a 5 | `1` |
| `pool` | só no comerciante ambulante: `"buying"` (o que ele compra), `"common"` ou `"uncommon"` (o que ele vende) | `"common"` |
| `wants` | item | erro: é obrigatória |
| `also_wants` | item | a troca pede um item só |
| `gives` | item | erro: é obrigatória |
| `max_uses` | inteiro de 1 a 10000 | `12` |
| `xp` | inteiro de 0 a 1000 | `1` |
| `price_change` | de 0 a 1 | `0.05` |

Um **item** é o id (`"ruby"` do seu mod ou `"minecraft:emerald"`) ou uma tabela:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `item` | id de item | erro: é obrigatória |
| `count` | inteiro de 1 a 64 | `1` |

Mais em [Trocas de aldeão](../02-conteudo/trocas.md).
