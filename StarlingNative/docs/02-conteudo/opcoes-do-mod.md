# Opções do mod

`behavior/conf/config.toml` cria opções que o jogador muda em **Opções > Mods >
(seu mod)**. O Starling guarda os valores; os scripts leem com `config("grupo.nome")`.

Cada `[grupo]` vira um grupo do menu, e cada `[grupo.nome]` é uma opção:

```toml
[spawn]
title = "Aparecimento"                  # nome do grupo no menu (opcional)

[spawn.natural]
type = "toggle"                         # liga/desliga
default = true
label = "Aparecer sozinho"              # texto no menu (opcional)
tooltip = "Desligado, só nasce pelo ovo"  # dica ao passar o mouse (opcional)

[spawn.espera]
type = "range"                          # um número com controle deslizante
min = 0.5
max = 30
step = 0.5                              # opcional (padrão 1)
default = 5
label = "Espera (minutos)"

[spawn.modo]
type = "choice"                         # uma lista de opções
options = ["facil", "normal", "dificil"]          # nomes que o script recebe
option_labels = ["Fácil", "Normal", "Difícil"]    # textos do menu (opcional, mesma ordem)
default = "normal"

[visual.cor_olhos]
type = "color"
default = "#FF2020"
show_when = "spawn.modo == dificil"     # só aparece no menu com essa opção escolhida
```

| `type` | `config()` devolve | Campos |
| --- | --- | --- |
| `toggle` | booleano | `default` (true/false) |
| `range` | número | `min`, `max`, `default`, `step` (opcional) |
| `choice` | texto (o nome da opção) | `options`, `default`, `option_labels` (opcional) |
| `color` | texto `"#RRGGBB"` | `default` |

Todas aceitam `label`, `tooltip` e `show_when`. Sem `label`, o menu mostra o nome com
a primeira letra maiúscula (`espera_minutos` vira "Espera minutos").

```lua
function on_tick(mob)
  if not config("spawn.natural") then return end
  local espera = config("spawn.espera") * 1200          -- minutos -> ticks
  if config("spawn.modo") == "dificil" then
    mob:flash(config("visual.cor_olhos"), 10)            -- uma cor de config vale onde se pede cor
  end
end
```

- `config()` funciona em **qualquer evento**, até nos que rodam sem o mundo
  (`on_hurt`, `on_target`...): o valor vem de um cache atualizado quando o mundo abre
  e sempre que uma opção muda.
- O compilador recusa: opção que não existe, `default` fora de `min`/`max` ou fora de
  `options`, e comparar um `choice` com um nome que não está em `options`
  (`config("spawn.modo") == "dificl"`).
- `show_when` só aceita um `choice` declarado **antes** no arquivo.
- Os textos (`title`, `label`, `tooltip`, `option_labels`) vão para o `en_us.json`
  gerado, com as chaves `<mod>.config.<grupo>`, `<mod>.config.<grupo>.<nome>`,
  `….tooltip` e `….option.<opção>`. Para traduzir, ponha essas chaves no seu
  `assets/lang/pt_br.json`; se o seu `en_us.json` já tiver uma delas, ela vale no lugar
  do texto do TOML.
- Num servidor dedicado valem as opções do servidor (os scripts rodam lá).
- Por enquanto os scripts só leem as opções; mudar uma opção por script ainda não existe.
