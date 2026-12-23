# Lua 5.4 Unbreakable

O Lua 5.4 Unbreakable é o Lua do StarlingNative com **tipos obrigatórios** e
**classes**, no estilo do TypeScript. Liga no `starconfig.toml` do starmod:

```toml
lua = "5.4-unbreakable"
```

Com ele ligado, todos os scripts do starmod precisam de tipos. Sem ele (`lua = "5.4"`,
o padrão), nada muda, e escrever `: tipo` ou `class` dá erro dizendo para ligar o
Unbreakable.

## Tipos

| Tipo | O que guarda |
| --- | --- |
| `number` | número |
| `string` | texto |
| `boolean` | `true` ou `false` |
| `entity` | uma entidade, ou `nil` |
| `vec` | posição ou direção: `vec(x, y, z)` |
| `list` | lista de entidades só para leitura (o que `:nearby()` devolve) |
| `{number}`, `{string}`, `{vec}`... | uma [lista](../03-scripts/02-linguagem.md) sua, com o tipo dos itens entre chaves; vale também `{Mago}` (objetos) e `{{number}}` (lista de listas) |
| `damage_source` | a fonte de dano dos eventos `on_hurt` e `on_death` |
| o nome de uma classe | um objeto daquela classe (`util.Mago`, se ela veio de um `require`) |

Só `entity` aceita `nil`.

## Onde o tipo é obrigatório

```lua
local LIMITE: number = 100                        -- constantes no topo

vars = { raiva: number = 0, alvo: entity = nil }  -- vars do mob

local function metade(x: number): number          -- parâmetros e retorno
  return x / 2
end

function on_hurt(mob: entity, dano: number, fonte: damage_source): number
  local novo: number = metade(dano)               -- variáveis locais
  return novo
end
```

- `local`, constantes do topo, `vars`, parâmetros e campos de classe sempre levam tipo.
- Os tipos dos parâmetros de um evento precisam ser os que o jogo passa. A
  [referência de eventos](../04-referencia/eventos.md) mostra quais são: `entidade`
  vira `entity`, `número` vira `number`, `texto` vira `string`, `fonte` vira
  `damage_source`.
- Uma função que devolve valor declara o tipo depois do `)`: `function f(): number`.
  Sem `: tipo`, a função não devolve nada, e `return valor` dá erro.
- As variáveis do `for` (`for i = 1, 10` e `for i, e in ipairs(lista)`) não levam tipo.
- Nas funções sem nome dos métodos de lista os tipos são opcionais: `t:map(function(x) return x * 2 end)`
  e `t:map(function(x: number): number return x * 2 end)` valem.
- O `values` do `on_submit` de um [menu](../02-conteudo/menus.md) tem o tipo `form_values`.
- Toda função e todo método são conferidos, mesmo os que nenhum evento chama.

## Classes

```lua
class Mago
  mana: number = 100          -- campos: nome: tipo = valor inicial
  nome: string = ""
  alvo: entity = nil

  function init(self, nome: string)        -- opcional: roda em Mago.new(...)
    self.nome = nome
  end

  function gastar(self, custo: number): boolean
    if self.mana < custo then
      return false
    end
    self.mana = self.mana - custo
    return true
  end
end

function run(jogador: entity)
  local m: Mago = Mago.new(jogador:name())
  if m:gastar(30) then
    jogador:tell(m.nome .. " ainda tem " .. tostring(m.mana) .. " de mana")
  end
end
```

- Crie objetos com `Classe.new(...)`. Sem `init`, `new()` não recebe argumentos e os
  campos começam com o valor inicial escrito na classe. Com `init`, `new` recebe os
  mesmos argumentos que o `init` (sem o `self`).
- Os métodos recebem `self` como 1º parâmetro, sem tipo. Chame com `obj:metodo(...)`.
  Leia e mude os campos com `obj.campo`.
- Um objeto é uma referência, como uma tabela do Lua: depois de `local b: Mago = a`,
  `a` e `b` são o mesmo objeto. `a == b` compara se é o mesmo objeto.
- Os campos guardam `number`, `string`, `boolean`, `entity`, `vec` ou uma lista. Entidades ficam
  guardadas pelo id, como em `vars`, e voltam `nil` quando a entidade some.
- Um objeto pode ficar em `vars` para durar entre os ticks:
  `vars = { mago: Mago = Mago.new() }`. Isso só vale para classes sem `init` com
  argumentos. O objeto não é salvo no mundo: para guardar no save, use os
  [dados salvos](03-dados-salvos.md).
- Para usar uma classe em vários scripts, ponha-a num módulo de `behavior/scripts/lib/` e
  use `require`: `local m: util.Mago = util.Mago.new("Ana")`.

## O que continua igual

Todo o resto da [linguagem](../03-scripts/02-linguagem.md) continua valendo: métodos de entidade,
funções de texto, `math`, `call()`, `config()`, `cooldown`, listas, `require` e sem recursão.

Com o Unbreakable ligado, um script também pode ter um [contrato](06-contratos.md): um arquivo
`.target` com o que as funções dele precisam cumprir para o mod compilar.
