# Funções: todas as propriedades

Arquivo: `behavior/func/<nome>.toml`.

Uma função é um script que não pertence a um mob, item ou bloco. O TOML diz **qual script** roda e **quando**.

```toml title="behavior/func/presente.toml"
script = "scripts/func/presente.lua"  # o script, a partir de behavior/

[[trigger]]                      # cada [[trigger]] é um jeito de rodar a função
type = "command"                 # quando alguém digita /presente 3
command = "presente"             # o comando, sem a barra; pode ter espaço: "presente dar"
permission = 0                   # quem pode: 0 = todos, 2 = quem tem cheats
args = [{ name = "quantos", type = "integer" }]  # o que vem depois do comando

[[trigger]]
type = "use_item"                # clique direito com um item na mão
item = "minecraft:stick"         # qual item

[[trigger]]
type = "timer"                   # de tempos em tempos, para cada jogador
every = 1200                     # a cada quantos ticks: 1200 = 1 minuto
chance = 0.1                     # chance de rodar em cada vez

[[trigger]]
type = "key"                     # quando o jogador aperta uma tecla (computador)
key = "r"                        # a tecla de fábrica
name = "Ganhar um presente"      # o nome em Opções > Controles

[[trigger]]
type = "join"                    # quando um jogador entra no mundo
```

```lua title="behavior/scripts/func/presente.lua"
function run(jogador, quantos)
  jogador:give("minecraft:cookie", math.max(1, quantos))
end
```

## No topo do arquivo

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `script` | um `.lua` de `behavior/scripts/` | erro: é obrigatória |

## `[[trigger]]`

É preciso ter pelo menos um.

| Propriedade | Vale em | Valores | Sem ela |
| --- | --- | --- | --- |
| `type` | todos | `"command"`, `"use_item"`, `"timer"`, `"key"`, `"call"` ou um dos mais de 200 [gatilhos](../04-referencia/gatilhos.md) | erro: é obrigatória |
| `command` | `command` | minúsculas, números e `_`, sem barra | erro: é obrigatória |
| `permission` | `command` | de 0 a 4 | `0` |
| `args` | `command` | lista de `{ name = ..., type = ... }` | sem argumentos |
| `item` | `use_item` | id completo | erro: é obrigatória |
| `every` | `timer` | inteiro a partir de 1, em ticks | erro: é obrigatória |
| `chance` | `timer` | de 0 a 1 | `1` |
| `key` | `key` | uma letra, um número ou `f1` a `f12`, em minúsculas | erro: é obrigatória |
| `name` | `key` | texto: o nome da tecla em Opções > Controles | erro: é obrigatória |

`"call"` não tem propriedades: diz que a função só roda por `call("presente", jogador)`, de outro script.

## Argumentos do comando

| Propriedade | Valores |
| --- | --- |
| `name` | o nome mostrado ao digitar o comando: minúsculas, números e `_` |
| `type` | `"word"` (uma palavra), `"string"` (texto entre aspas), `"text"` (o resto da linha; só o último), `"integer"` (inteiro), `"number"` (com casas) ou `"boolean"` (true ou false) |

Eles chegam ao `run` na mesma ordem, depois do jogador. Nos outros gatilhos chegam vazios: `0`, `""` ou `false`.

Mais em [Funções](../03-scripts/07-funcoes.md).
