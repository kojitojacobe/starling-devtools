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
type = "key"                        # aperta uma tecla do mod
key = "r"                           # letra, número ou f1 a f12
name = "Chamar a chuva"             # o nome em Opções > Controles

[[trigger]]
type = "join"                       # um evento do jogador (lista em 04-referencia/gatilhos.md)

[[trigger]]
type = "call"                       # documenta que outros scripts chamam
```

São 211 gatilhos: o que o jogador faz, o que muda nele e o que acontece no mundo. A lista
completa está em [../04-referencia/gatilhos.md](../04-referencia/gatilhos.md).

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

## Teclas do mod

Com `type = "key"`, a função roda quando o jogador aperta a tecla durante o jogo (com uma janela
aberta, não). O jogador pode trocar a tecla em Opções > Controles. Quem joga no toque não tem
teclas: dê também um comando ou um item (`use_item`) à mesma função.

## Onde foi, o quê e quanto

Estes gatilhos contam o que aconteceu. Dentro do `run`:

| Método | Devolve | Se o gatilho não conta isso |
| --- | --- | --- |
| `jogador:event_pos()` | o lugar (`vec`) | a posição do jogador |
| `jogador:event_id()` | o id: bloco, item, mob, efeito ou dano | `""` |
| `jogador:event_value()` | o número: dano, quantidade, distância, nível | `0` |

```lua
-- [[trigger]] type = "deal_damage"
function run(jogador)
  jogador:action_bar("Dano: " .. jogador:event_value() .. " em " .. jogador:event_id())
end
```

## Quem é o `jogador`

- **Coisas do jogador** (`attack`, `jump`, `hurt`, `ring_bell`...): quem passou pelo evento.
- **Coisas do mundo** (`explosion`, `crop_grow`, `raid_start`...): quem está mais perto do lugar.
  Fornalha, fogueira, suporte de poções, explosão, invasão e veículos não contam em que
  dimensão estão; com jogadores em dimensões diferentes, pode vir o jogador errado.
- **Coisas do mundo inteiro** (`weather_change`, `night_skip`...): roda para cada jogador.

## Bom saber

- Esses gatilhos rodam **um tick depois** do acontecimento e só observam: não dá para cancelar
  por aqui. Para impedir algo, use um evento de script de mob, item ou bloco que devolva `false`.
- Em cada tick rodam no máximo 1024 acontecimentos; o que passar disso é descartado.
- `inventory_change`, `stat`, `see_entity`, `equip` e `chunk_generate` disparam muito. Deixe o
  `run` deles curto.
