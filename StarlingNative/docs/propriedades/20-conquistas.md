# Conquistas

Cada arquivo `behavior/advancements/<id>.toml` é uma conquista.

```toml title="behavior/advancements/raiz.toml"
title = "Joias"
description = "O começo da coleção"
icon = "minecraft:diamond"
background = "minecraft:block/stone"     # o fundo da aba; só na conquista sem parent
toast = false                            # sem o aviso no canto da tela
announce = false                         # sem o aviso no chat

[when]
joined = true                            # assim que entra no mundo
```

```toml title="behavior/advancements/primeira.toml"
title = "Primeira joia"
description = "Consiga um diamante ou mate um zumbi"
icon = "minecraft:emerald"
parent = "raiz"                          # aparece ligada a esta
frame = "goal"                           # a moldura
hidden = true                            # só aparece depois de completada

[when]                                   # basta um destes
has = ["minecraft:diamond", "#minecraft:planks"]
killed = ["minecraft:zombie"]
```

Sem `[when]`, só um script completa: `player:give_advancement("meu_mod:primeira")`. Serve para o que o jogo não
sabe, como domar um mob seu.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `title`, `description` | texto | erro: são obrigatórias |
| `icon` | um item seu ou id completo | erro: é obrigatória |
| `parent` | outra conquista sua, ou um id completo, como `"minecraft:story/root"` | abre uma aba própria |
| `background` | PNG de `assets/textures/`, sem o `.png`, ou uma textura do jogo | erro na conquista sem `parent` |
| `frame` | `"task"`, `"goal"` ou `"challenge"` | `"task"` |
| `hidden` | `true` ou `false` | `false` |
| `toast` | `true` ou `false` | `true` |
| `announce` | `true` ou `false` | `true` |
| `when` | a tabela `[when]` | só um script completa |

Em `[when]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `has` | lista de itens ou `"#tags"` | não olha o inventário |
| `killed` | lista de mobs | não olha o que você matou |
| `joined` | `true` | não completa ao entrar |

Para traduzir, use `advancements.<mod>.<conquista>.title` e `.description` em `assets/lang/`.
