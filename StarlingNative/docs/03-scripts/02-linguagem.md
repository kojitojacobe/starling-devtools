# A linguagem

Subconjunto de Lua 5.4: `local`, `if/elseif/else`, `while`, `repeat/until`,
`for i = a, b, passo`, `for i, e in ipairs(lista)`, `break`, `return`, `do...end`,
funções no topo (`function` ou `local function`), operadores `+ - * / // % ^ ..`,
`== ~= < > <= >=`, `and or not` e `#`, comentários `--` e `--[[ ]]`.

Também existem listas (`{1, 2, 3}`) e `require` de outros arquivos; os dois estão
explicados abaixo.

Não existem: variáveis globais (use `local` ou `mob.vars`), tabelas com chaves
(`{ nome = 1 }`) fora da declaração `vars`, metatables, corrotinas, `goto`, funções
anônimas, recursão e atribuição múltipla. Funções auxiliares só são conferidas quando algum
evento as chama.

Cada variável tem um tipo fixo, decidido pelo primeiro valor: número, booleano,
texto, entidade (`nil` quando não há), `vec` ou lista. `if x then` é falso só para `false` e entidade `nil`, como no
Lua. Laços que passam de 100000 voltas num tick são parados com aviso no log.

## `vars`, cooldown e idade

`vars = { ... }` no topo declara as variáveis de cada mob (cada zumbi tem as suas),
com valor inicial literal: número, texto, `true/false`, `nil` (entidade),
`vec(x, y, z)` ou uma lista deles. Leia e escreva com `mob.vars.nome`. Entidades são guardadas pelo id
e voltam como `nil` quando a entidade some. O estado é zerado quando o mob sai do
mundo e quando o servidor para (não é salvo no mundo). Para guardar algo que
sobreviva ao fechar o jogo, use os [dados salvos](../avancado/03-dados-salvos.md).

`mob:cooldown("nome", ticks)` devolve `true` quando passaram `ticks` desde a última
vez e recomeça a contagem; o nome tem de ser texto entre aspas. `mob:age()` conta
os ticks desde que o script começou a cuidar do mob.

## Listas

```lua
local NOMES = {"Ana", "Bia", "Caio"}        -- constante: só leitura
vars = { pontos = {10, 20}, vistos = {} }   -- cada mob tem as suas

function on_tick(mob)
  local t = {1, 2, 3}
  table.insert(t, 4)            -- no fim
  table.insert(t, 1, 0)         -- na posição 1, empurrando os outros
  t[2] = 9                      -- troca o 2º item
  local ultimo = table.remove(t)    -- tira o último e devolve
  table.remove(t, 1)            -- tira o da posição 1
  for i, v in ipairs(t) do
    print(i .. " de " .. #t .. ": " .. v)
  end
  print(table.concat(t, ", "))  -- junta em um texto
  table.sort(t)                 -- do menor ao maior (números ou textos)
end
```

- Uma lista guarda **um tipo só**: números, textos, `true/false`, `vec`, entidades ou
  outras listas (`{{1, 2}, {3, 4}}`). O primeiro item decide; `{}` assume o tipo do que
  entrar nela em qualquer ponto do script.
- As posições começam em 1. `t[#t + 1] = v` acrescenta no fim.
- **Item que falta:** confira com `if t[5] ~= nil then` ou dê um padrão com
  `t[5] or 0`. Usar direto um item que não existe dá o valor vazio do tipo (`0`, `""`,
  `false`) e um aviso no log, porque uma variável de número nunca vira `nil` aqui.
- `local b = a` não copia: `a` e `b` são a mesma lista, como no Lua. Uma função que
  recebe a lista também muda a original. A exceção é a lista constante do topo do
  arquivo: cada leitura é uma cópia, e mudar direto dá erro.
- Entidades são guardadas pelo id, e o item vira `nil` quando a entidade some.
- A lista que `:nearby()`, `:players()` e outros métodos devolvem é só de leitura
  (`lista[1]`, `#lista`, `ipairs`).
- Não existem: função de comparação no `table.sort` (use `:sort_by`), `table.unpack` e `pairs`.

### `map`, `filter`, `reduce` e companhia

São extras do starmod (o Lua padrão não tem). Recebem uma função e não mudam a lista original:

```lua
local precos = {5, 12, 3}
local dobro = precos:map(function(p) return p * 2 end)                 -- {10, 24, 6}
local baratos = precos:filter(function(p) return p < 10 end)           -- {5, 3}
local total = precos:reduce(function(soma, p) return soma + p end, 0)  -- 20
local caro = precos:find(function(p) return p > 10 end) or 0           -- 12
local maiores = precos:sort_by(function(p) return -p end)              -- {12, 5, 3}
```

| Método | Devolve |
| --- | --- |
| `:map(f)` | lista com o que `f` devolve para cada item |
| `:filter(f)` | lista com os itens em que `f` devolve `true` |
| `:reduce(f, inicial)` | um valor só; `f` recebe o total até ali e o item |
| `:find(f)` | o primeiro item que serve, ou `nil` |
| `:some(f)`, `:every(f)` | se algum serve; se todos servem |
| `:sort_by(f)` | lista em ordem pelo que `f` devolve |
| `:contains(v)`, `:position(v)` | se tem o valor; em que posição (0 se não tem) |
| `:sub(a, b)`, `:reverse()`, `:shuffle()`, `:copy()` | um pedaço; ao contrário; embaralhada; cópia |
| `:random()` | um item sorteado, ou `nil` |
| `:sum()`, `:min()`, `:max()` | contas em listas de números |

- A função pode receber também a posição: `function(item, i)`. Dá para passar o nome de uma função
  do script: `precos:map(dobrar)`.
- Dá para encadear: `precos:filter(...):map(...):sum()`.
- A função enxerga as variáveis de fora dela.
- `function(...)` sem nome só vale dentro destes métodos.

## Usar outro arquivo (`require`)

Funções que vários scripts usam ficam num módulo, em `behavior/scripts/lib/`:

```lua
-- behavior/scripts/lib/util.lua
local MAXIMO = 10

function limitar(x)
  return math.min(x, MAXIMO)
end
```

```lua
-- behavior/scripts/items/cajado.lua
local util = require("lib/util")

function on_use(jogador)
  jogador:heal(util.limitar(30))
end
```

- O `require` fica no topo do arquivo, com o caminho entre aspas e sem `.lua`.
  Subpastas valem: `require("lib/magia/fogo")`.
- Tudo o que está no topo do módulo pode ser usado: funções, constantes
  (`util.MAXIMO`) e classes do Unbreakable. O módulo é um arquivo normal: não precisa
  de `return` nem de uma tabela em volta, como no Lua.
- Um módulo pode usar outros módulos, menos em círculo.
- Um módulo não tem `vars` nem eventos. Receba o valor como parâmetro e devolva o novo:
  `mob.vars.raiva = util.somar(mob.vars.raiva, 1)`.
- Quem só está na pasta `lib/` e ninguém pede dá um aviso ao compilar.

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
