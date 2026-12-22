# Opções do mod: todas as propriedades

Arquivo: `behavior/conf/config.toml`.

Cria o menu do seu mod em **Opções > Mods**. Os nomes entre colchetes são seus: `[spawn.espera]` é a opção `espera` do
grupo `spawn`, e o script a lê com `config("spawn.espera")`.

```toml title="behavior/conf/config.toml"
[spawn]                          # um grupo do menu
title = "Aparecimento"           # nome do grupo no menu

[spawn.natural]
type = "toggle"                  # liga e desliga
default = true                   # valor antes de o jogador mexer
label = "Aparecer sozinho"       # nome da opção no menu
tooltip = "Desligado, só nasce pelo ovo"  # explicação ao passar o mouse

[spawn.espera]
type = "range"                   # número, numa barra que desliza
min = 0.5                        # menor valor
max = 30                         # maior valor
step = 0.5                       # de quanto em quanto anda
default = 5
label = "Espera (minutos)"

[spawn.modo]
type = "choice"                  # escolha numa lista
options = ["facil", "normal", "dificil"]  # nomes que o script recebe
option_labels = ["Fácil", "Normal", "Difícil"]  # textos do menu, na mesma ordem
default = "normal"

[spawn.cor]
type = "color"                   # cor
default = "#FF2020"
show_when = "spawn.modo == dificil"  # só aparece no menu com essa escolha
```

| Propriedade | Vale em | Valores | Sem ela |
| --- | --- | --- | --- |
| `title` | grupo | texto | o nome do grupo, com maiúscula |
| `type` | toda opção | `"toggle"`, `"range"`, `"choice"` ou `"color"` | erro: é obrigatória |
| `default` | toda opção | `toggle`: `true` ou `false`; `range`: número entre `min` e `max`; `choice`: um de `options`; `color`: cor | erro: é obrigatória |
| `label` | toda opção | texto | o nome da opção, com maiúscula |
| `tooltip` | toda opção | texto | sem explicação |
| `show_when` | toda opção | `"grupo.opcao == nome"`, de um `choice` escrito antes | sempre aparece |
| `min`, `max` | `range` | números, com `min` menor | erro: são obrigatórias |
| `step` | `range` | maior que 0, até `max` menos `min` | `1` |
| `options` | `choice` | 2 nomes ou mais, em minúsculas | erro: é obrigatória |
| `option_labels` | `choice` | um texto para cada opção | os nomes, com maiúscula |

Nomes de grupos e opções: minúsculas, números e `_`, até 30 caracteres. Mais em
[Opções do mod](../02-conteudo/opcoes-do-mod.md).
