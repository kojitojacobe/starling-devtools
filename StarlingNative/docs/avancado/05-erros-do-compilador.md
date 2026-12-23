# Erros do compilador

O compilador confere tudo antes de gerar o `.smod`. Se algo estiver errado, ele **não gera nada** e
mostra todos os erros de uma vez, assim:

```text
Compilação recusada. Corrija os erros abaixo:
  behavior/scripts/items/rubi.lua:2:10: método desconhecido :heall(); você quis dizer :heal(), :health(), :tell()?
```

Cada linha diz **o arquivo**, **a linha**, **a coluna** (a posição na linha) e o problema. Nos
arquivos TOML, aparece o campo em vez da linha. Corrija de cima para baixo: às vezes um erro causa
outros mais abaixo.

**Avisos** (`Aviso: ...`) não impedem a compilação: apontam algo que pode dar conflito, como trocar
a textura de um mob vanilla.

Para ver os erros em inglês, ponha `error_language = "en"` no `starconfig.toml` do mod (veja
[Configuração do compilador](../01-comecando/06-starconfig.md)). O compilador também grava um
`.log` em `logs/`.

## Os erros mais comuns

Cada caso abaixo mostra um script errado, o trecho principal da mensagem que o compilador dá e a
correção.

### Nome de método errado

```lua title="erro"
function on_tick(mob)
  mob:atack(mob:target(), 3)
end
```

> **Mensagem:** `você quis dizer :attack()`

Erro de digitação. O compilador sugere os nomes parecidos. Todos os métodos estão na
[referência](../04-referencia/README.md).

### Método num evento sem acesso ao mundo

```lua title="erro"
function on_hurt(mob, dano, fonte)
  mob:heal(2)
end
```

> **Mensagem:** `precisa do mundo, e este evento roda sem acesso a ele`

`on_hurt` roda no meio do cálculo do dano e não pode mexer no mundo. Guarde em `mob.vars` e faça no
`on_tick`. Veja [Onde o código roda](01-onde-o-codigo-roda.md).

### `mob.vars` sem declarar

```lua title="erro"
function on_tick(mob)
  mob.vars.raiva = true
end
```

> **Mensagem:** `não foi declarado em 'vars = {...}'`

Declare no topo do script: `vars = { raiva = false }`.

### Trocar o tipo de uma variável

```lua title="erro"
vars = { n = 0 }
function on_tick(mob)
  mob.vars.n = "oi"
end
```

> **Mensagem:** `guarda número, não texto`

Cada variável tem um tipo fixo, decidido pelo primeiro valor. Use outra variável para o texto.

### Variável global

```lua title="erro"
function on_tick(mob)
  contador = 1
end
```

> **Mensagem:** `variáveis globais não existem`

Use `local contador = 1` dentro da função, ou `mob.vars.contador` para lembrar entre ticks.

### Evento que não existe

```lua title="erro"
function on_update(mob)
end
```

> **Mensagem:** `evento desconhecido`

A mensagem lista os eventos que valem naquele tipo de script. Aqui, o certo é `on_tick`.

### Faltou um `end`

```lua title="erro"
function on_tick(mob)
  if mob:is_day() then
    mob:jump()
end
```

> **Mensagem:** `esperado 'end'`

Cada `function`, `if`, `for`, `while` e `do` fecha com um `end`. Aqui falta o do `if`.

### Id de partícula numa variável

```lua title="erro"
function on_tick(mob)
  local p = "minecraft:smoke"
  mob:particles(p)
end
```

> **Mensagem:** `texto escrito direto`

Ids de partícula e de efeito precisam estar escritos no próprio método (`mob:particles("minecraft:smoke")`):
o compilador avisa o jogo de quais ele vai usar.

### Recursão

```lua title="erro"
local function f(x)
  return f(x)
end
function on_tick(mob)
  local y = f(1)
end
```

> **Mensagem:** `recursão`

Uma função não pode chamar a si mesma. Use um laço `for` ou `while`.

### Juntar texto com outro tipo

```lua title="erro"
function on_tick(mob)
  print("dia: " .. mob:is_day())
end
```

> **Mensagem:** `use tostring()`

`..` junta texto e número. Para outros tipos, converta: `"dia: " .. tostring(mob:is_day())`.

### Tabela com chaves fora do `vars`

```lua title="erro"
function on_tick(mob)
  local t = {vida = 10}
end
```

> **Mensagem:** `só guarda itens em ordem`

Uma lista é `{1, 2, 3}`, sem nomes. Para juntar campos com nome, use uma classe do
[Unbreakable](02-lua-unbreakable.md) ou variáveis separadas.

### Lista sem tipo

```lua title="erro"
function on_tick(mob)
  local t = {}
  print(#t)
end
```

> **Mensagem:** `não dá para saber o que esta lista guarda`

O tipo de uma `{}` vem do que entra nela, e aqui nada entra. Ponha um item com
`table.insert(t, valor)`.

### Tipos misturados numa lista

```lua title="erro"
function on_tick(mob)
  local t = {1, "a"}
end
```

> **Mensagem:** `esta lista é lista de número; não dá para pôr texto`

Uma lista guarda um tipo só. Use duas listas ou converta com `tostring()`.

### `goto`

```lua title="erro"
function on_tick(mob)
  goto fim
end
```

> **Mensagem:** `goto não é suportado`

Use `if`, `break` ou `return`.

### Id sem namespace

```lua title="erro"
function on_tick(mob)
  mob:add_effect("Speed")
end
```

> **Mensagem:** `id inválido`

Ids do jogo têm a forma `namespace:nome`, em minúsculas: `"minecraft:speed"`.

### Argumento do tipo errado

```lua title="erro"
function on_tick(mob)
  mob:tell(5)
end
```

> **Mensagem:** `precisa ser texto, não número`

Cada parâmetro tem um tipo; a [referência](../04-referencia/README.md) mostra o de cada um. Aqui:
`mob:tell(tostring(5))`.

### Faltou argumento

```lua title="erro"
function on_tick(mob)
  local v = vec(1, 2)
end
```

> **Mensagem:** `esperado(s) 3 argumento(s), veio 2`

`vec` precisa de x, y e z. Parâmetros com `?` na referência são opcionais; os outros, não.

## Erros nos arquivos TOML

Os TOML também são conferidos: campo desconhecido, tipo errado, item que não existe, PNG que falta.
A mensagem diz o arquivo e o campo:

```text
behavior/mobs/guarda.toml [attributes]: campo desconhecido 'max_health'
```

Aqui o nome certo é `"minecraft:max_health"` (os atributos usam o id completo). A página de cada
tipo de arquivo, em **Conteúdo (TOML)**, lista os campos aceitos.

## Compilou, mas não funciona no jogo

O compilador garante que o mod está **bem escrito**, não que faz o que você queria. Se o mod
compila mas não se comporta como esperado:

- confira se o `.smod` novo foi importado e se você clicou em **Compilar** no launcher;
- use `print(...)` no script: a mensagem vai para o log do jogo;
- ligue `debug = true` no `starconfig.toml` para mais detalhes.
