---
name: starmod-unbreakable
description: "Use ao escrever, converter ou revisar scripts de starmod em Lua 5.4 Unbreakable (tipos obrigatórios e classes, lua = \"5.4-unbreakable\" no starconfig.toml)."
---

# Lua 5.4 Unbreakable

Doc completa: `StarlingNative/docs/avancado/02-lua-unbreakable.md`.
Liga com `lua = "5.4-unbreakable"` no `starconfig.toml`: vale para todos os scripts do starmod.

## Tipos
`number`, `string`, `boolean`, `entity` (aceita `nil`), `vec`, `list`, `damage_source` e nomes de
classe. Obrigatórios em: `local`, constantes do topo, `vars`, parâmetros, campos. Retorno:
`function f(...): number`; sem `: tipo`, a função não devolve nada. Variáveis do `for` não levam tipo.

Parâmetros de evento usam os tipos do jogo: `entidade` → `entity`, `número` → `number`,
`texto` → `string`, `fonte` → `damage_source` (veja `docs/04-referencia/eventos.md`).

```lua
function on_hurt(mob: entity, dano: number, fonte: damage_source): number
  return dano / 2
end
```

## Classes
```lua
class Mago
  mana: number = 100
  alvo: entity = nil

  function init(self, mana: number)      -- opcional; Mago.new(50)
    self.mana = mana
  end

  function gastar(self, custo: number): boolean
    if self.mana < custo then return false end
    self.mana = self.mana - custo
    return true
  end
end
```
- Objeto é referência (como tabela do Lua); `a == b` compara se é o mesmo objeto.
- Campos: `number`, `string`, `boolean`, `entity`, `vec`. Objeto em `vars` só de classe sem
  `init` com argumentos (`vars = { m: Mago = Mago.new() }`); não é salvo no mundo.

## Converter um script "5.4"
Ponha o tipo em cada `local`, parâmetro e `vars`, `: tipo` nas funções que devolvem valor, e
compile: o compilador aponta cada falta com `arquivo:linha:coluna` e o tipo esperado. Toda função
é conferida, mesmo as que nenhum evento chama.

## Contratos (`.target`)

Um `nome.target` ao lado do `nome.lua` faz o compilador testar funções, métodos e eventos: exemplos
`(10, 3) == 7`, regras `always result >= 0`, `when` (entradas testadas), `with` (como o mundo está, escrito
igual ao script lê: `with mob:health() = 5`), `then` (como ficou) e `calls` / `never calls` (o que o script mandou
fazer). Escreva o contrato a partir do que o mod deve fazer, nunca copiando o que o código devolve, e não
enfraqueça o contrato só para compilar. Guia: `StarlingNative/docs/avancado/06-contratos.md`.
