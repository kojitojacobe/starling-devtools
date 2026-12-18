# Funções

Código que não pertence a um mob: `behavior/func/<nome>.toml` diz **quando** roda
e **qual script** roda.

```toml
[func]
script = "scripts/func/chuva.lua"   # dentro de behavior/

[[trigger]]
type = "command"                    # /chuva forte
command = "chuva"                   # pode ter palavras fixas: "boiled spawn"
permission = 2                      # 0 = todos (padrão), 2 = precisa de cheats
args = [{ name = "modo", type = "word" }]

[[trigger]]
type = "use_item"                   # clique direito com o item
item = "minecraft:emerald"

[[trigger]]
type = "timer"                      # para cada jogador online
every = 24000                       # a cada N ticks (20 = 1 s)
chance = 0.1                        # opcional

[[trigger]]
type = "join"                       # um evento do jogador (lista em 04-referencia/gatilhos.md)

[[trigger]]
type = "call"                       # documenta que outros scripts chamam
```

A lista completa de gatilhos (inclusive os eventos do jogador: `join`, `leave`,
`respawn`, `dimension`, `sleep`, `wake`, `craft`, `level_up`, `advancement`, `toss`, `chat`,
`enchant`, `brew`, `smith`, `anvil`, `shear`, `gamemode`, `teleport`, `sprint`, `fly`, `elytra_boost`, `riptide`, `egg`, `bucket_mob`, `open_container`, `pickup_xp`, `set_spawn`, `swap_hands`, `name_entity`, `recipe_unlock`, `mend`,
`bed_enter`, `deep_sleep`, `fish`, `sign_book`, `pickup_item`, `pickup_arrow`, `bucket_empty`, `ignite_creeper`, `place_hanging`, `sign_edit`, `trade`, `shield_disabled`, `hotbar`, `xp_gain`, `armor_stand`, `unleash`, `lectern_book`, `item_frame`, `flower_pot`, `bow_draw` e, desde a 1.1.0, `stop_digging`, `creative_item`, `grindstone`, `advancement_step`, `swing`, `beacon`, `item_cooldown`, `lectern_page`, `loom`, `map`, `open_sign`, `pick_block`, `recipe_book`, `spectate`, `stonecutter`, `lectern_take`, `end_gateway`, `age_lock`, `level_down` e `siege`) está em
[../04-referencia/gatilhos.md](../04-referencia/gatilhos.md).

O script tem `function run(jogador, ...)`. Os parâmetros depois do jogador são os
`args` do comando: `word`, `string` e `text` (o resto da linha) viram texto;
`integer` e `number` viram número; `boolean`, booleano. Nos outros gatilhos eles
chegam vazios (`0`, `""`, `false`). Pelo console, `jogador` é `nil` (os métodos não
fazem nada). Todos os comandos de uma função com `args` precisam ter os mesmos
tipos.

Vários comandos podem começar pela mesma palavra em funções diferentes
(`/boiled spawn` numa, `/boiled reset` noutra): o Starling junta tudo numa árvore
só. Só as mesmas palavras em duas funções são recusadas.

Qualquer script chama uma função com `call("chuva", jogador)` (pode passar os
argumentos depois). `vars` e `:cooldown()` de uma função são **um só para o mundo
todo**.
