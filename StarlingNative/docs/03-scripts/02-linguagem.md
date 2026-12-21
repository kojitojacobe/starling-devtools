# A linguagem

Subconjunto de Lua 5.4: `local`, `if/elseif/else`, `while`, `repeat/until`,
`for i = a, b, passo`, `for i, e in ipairs(lista)`, `break`, `return`, `do...end`,
funções no topo (`function` ou `local function`), operadores `+ - * / // % ^ ..`,
`== ~= < > <= >=`, `and or not` e `#`, comentários `--` e `--[[ ]]`.

Não existem: variáveis globais (use `local` ou `mob.vars`), tabelas `{...}` fora da
declaração `vars`, metatables, `require`, corrotinas, `goto`, funções anônimas,
recursão e atribuição múltipla. Funções auxiliares só são conferidas quando algum
evento as chama.

Cada variável tem um tipo fixo, decidido pelo primeiro valor: número, booleano,
texto, entidade (`nil` quando não há), `vec` ou lista (o que `:nearby()` devolve;
`lista[1]`, `#lista`). `if x then` é falso só para `false` e entidade `nil`, como no
Lua. Laços que passam de 100000 voltas num tick são parados com aviso no log.

## `vars`, cooldown e idade

`vars = { ... }` no topo declara as variáveis de cada mob (cada zumbi tem as suas),
com valor inicial literal: número, texto, `true/false`, `nil` (entidade) ou
`vec(x, y, z)`. Leia e escreva com `mob.vars.nome`. Entidades são guardadas pelo id
e voltam como `nil` quando a entidade some. O estado é zerado quando o mob sai do
mundo e quando o servidor para (não é salvo no mundo). Para guardar algo que
sobreviva ao fechar o jogo, use os [dados salvos](../avancado/03-dados-salvos.md).

`mob:cooldown("nome", ticks)` devolve `true` quando passaram `ticks` desde a última
vez e recomeça a contagem; o nome tem de ser texto entre aspas. `mob:age()` conta
os ticks desde que o script começou a cuidar do mob.

## Dados salvos

Para guardar algo que sobreviva ao fechar o jogo (no mundo, numa entidade, num bloco
ou no jogador), veja [Dados salvos](../avancado/03-dados-salvos.md).

## Texto

As funções de texto do Lua funcionam nos dois jeitos de escrever:

```lua
local nome = jogador:name()
local grito = nome:upper() .. "!"             -- ou string.upper(nome)
local cor = item:gsub("minecraft:", ""):gsub("_dye", "")
jogador:action_bar(string.format("%s: %d/%d", nome, usadas, total))
if item:ends_with("_stained_glass_pane") then ... end   -- extra do starmod
local n = tonumber("42")                       -- 0 se não for número; confira com :is_number()
```

Do Lua: `len`, `upper`, `lower`, `reverse`, `sub`, `rep`, `gsub` e `format`. Extras do
starmod: `contains`, `starts_with`, `ends_with`, `position`, `trim`, `replace` e
`is_number`. Posições contam caracteres (acentos contam como um só), começam em 1 e
aceitam negativos, como no Lua.

Diferenças do Lua: padrões (`%d+`, `.`, `[a-z]`) não são suportados, então `find`,
`match` e `gmatch` não existem, e o `gsub` troca texto literal (se o texto tiver
caracteres de padrão, o compilador avisa e sugere `:replace`). O `gsub` devolve só o
texto, sem a contagem. O formato do `string.format` precisa estar escrito direto no
script. A lista completa está em [globais.md](../04-referencia/globais.md).
