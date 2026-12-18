<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Funções globais, `vec` e métodos do próprio mob

## Funções globais

- `print(...)`: escreve no log do jogo
- `tostring(x)`: texto de qualquer valor
- `tonumber(texto)`: número do texto (aceita 0x10 e espaços em volta); 0 se não for número (no Lua daria nil): confira antes com texto:is_number()
- `vec(x, y, z)`: uma posição/direção
- `chance(p)`: verdadeiro com probabilidade p (0 a 1)
- `call("funcao", entidade, ...)`: roda o run de uma função de behavior/func/ (só em eventos com acesso ao mundo)
- `ipairs(lista)`: só em `for i, e in ipairs(lista) do`
- `config("grupo.nome")`: valor de uma opção de behavior/conf/config.toml (toggle = booleano, range = número, choice = nome da opção, color = "#RRGGBB")
- `math.random() / math.random(n) / math.random(m, n)`: aleatório como no Lua
- `math.floor/ceil/abs/sqrt/sin/cos/tan/exp/log(x)`
- `math.min/max(a, b, ...)`
- `math.atan(y [, x])`
- `math.pi, math.huge`

## Métodos do próprio mob

Valem só no 1º parâmetro do evento e funcionam em qualquer evento, até nos sem
acesso ao mundo.

- `mob:cooldown(nome, ticks)`: verdadeiro quando o tempo passou; já recomeça a contagem
- `mob:age()`: ticks desde que o script começou a cuidar do mob

## `vec`

`vec(x, y, z)`, campos `.x .y .z` (dá para atribuir), `+`/`-` entre vecs, `*`/`/`
por número.

- `v:length()`
- `v:normalize()`

## Texto

Dois jeitos de escrever: `nome:upper()` ou `string.upper(nome)`. Posições contam
caracteres (como `#texto`), começam em 1 e aceitam negativos (-1 é o último).
Também valem `..` (juntar), `#` (tamanho), `==` e `<` (ordem alfabética).

### Do Lua

| Função | Devolve | O que faz |
| --- | --- | --- |
| `t:len()` | número | quantos caracteres (o mesmo que #texto) |
| `t:upper()` | texto | tudo em maiúsculas |
| `t:lower()` | texto | tudo em minúsculas |
| `t:reverse()` | texto | o texto de trás para frente |
| `t:sub(i, j?)` | texto | pedaço do caractere i ao j (negativo conta do fim: -1 é o último) |
| `t:rep(n, sep?)` | texto | o texto repetido n vezes, com sep entre as cópias |
| `t:gsub(de, para)` | texto | troca todas as ocorrências de `de` por `para` (texto literal, sem padrões do Lua; devolve só o texto, não a contagem) |
| `t:format()` | texto | string.format("%d de %s", n, nome): %s %d %i %f %.2f %x %X %%, com largura (%5d, %-8s, %05.1f); o formato precisa ser texto fixo |

`string.find`, `match` e `gmatch` não existem: padrões do Lua não são suportados.
Para testar ou achar um pedaço, use os extras abaixo.

### Extras do starmod (não existem no Lua padrão)

| Função | Devolve | O que faz |
| --- | --- | --- |
| `t:replace(de, para)` | texto | troca todas as ocorrências de `de` por `para` (sempre literal) |
| `t:contains(parte)` | booleano | o texto contém `parte`? |
| `t:starts_with(inicio)` | booleano | começa com `inicio`? |
| `t:ends_with(fim)` | booleano | termina com `fim`? |
| `t:position(parte, de?)` | número | posição de `parte` a partir do caractere `de`; 0 se não achar |
| `t:trim()` | texto | sem espaços no começo e no fim |
| `t:is_number()` | booleano | o texto é um número? (para usar antes de tonumber) |

## `config()`

| `type` da opção | `config()` devolve |
| --- | --- |
| `toggle` | booleano |
| `range` | número |
| `choice` | texto |
| `color` | texto |
