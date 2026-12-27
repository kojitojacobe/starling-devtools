# Contratos: `.target`

O compilador acha nomes errados e tipos trocados. Mas `base + armadura` no lugar de
`base - armadura` está certo para ele, e o erro só aparece no jogo. Um **contrato** diz o que
as suas funções e eventos precisam cumprir: o compilador roda cada um e **só gera o mod se o contrato for cumprido**.

O contrato é opcional e precisa do [Lua 5.4 Unbreakable](02-lua-unbreakable.md). Ele fica ao lado do script, com
o mesmo nome:

```text
behavior/scripts/items/
├── amuleto.lua
└── amuleto.target
```

O `.target` não vai para o `.smod`: não pesa nada no jogo.

## O primeiro contrato

```lua title="amuleto.lua"
local function dano_final(base: number, armadura: number): number
  return base - armadura
end
```

```lua title="amuleto.target"
dano_final(base, armadura)
  (10, 3) == 7
  (5, 0) == 5
  when base >= 0 and armadura >= 0
  always result >= 0
end
```

A conta está certa nos dois exemplos, mas o mod não compila:

```text
behavior/scripts/items/amuleto.target:5:3: 'dano_final' não cumpre o contrato: always result >= 0;
com (base = 0, armadura = 2), result = -2
```

Faltou pensar na armadura maior que o dano. A correção é `return math.max(0, base - armadura)`.

## O que vai num contrato

Cada bloco começa com a função e os parâmetros dela, com os mesmos nomes do script, e termina em
`end`. Dentro, uma condição por linha:

| Linha | O que diz |
| --- | --- |
| `(10, 3) == 7` | **Exemplo:** com estas entradas, este resultado. Aceita `==`, `~=`, `<`, `>`, `<=` e `>=` |
| `always result >= 0` | **Regra:** vale para qualquer entrada. `result` é o que a função devolveu |
| `when base >= 0` | Quais entradas as regras testam. Vários `when` se somam |
| `with mana = 100` | Como as coisas estão antes da chamada: campos do objeto, vida do mob, `mob.vars`... |
| `(10) then self.mana == 90` | Como as coisas ficam **depois**, com estas entradas |
| `() calls mob:heal(2)` | O script precisa mandar fazer isto. `never calls` é o contrário |

`when` e `with` valem para as linhas **abaixo** deles, e o `when` só limita as regras, não os exemplos.
Nas condições dá para usar as contas do Lua, `math`, funções de texto e as constantes e funções do script.
Comentários começam com `--`.

O compilador testa cada regra com até 300 entradas: zero, negativos, quebrados, números enormes, textos vazios e
os valores que aparecem no seu código. Isso acha muitos erros, mas não prova que não existe nenhum.
As entradas são sempre as mesmas, então o resultado não muda de uma compilação para outra.

## Métodos de classe

```lua title="amuleto.target"
Reserva.gastar(custo)
  with mana = 100
  (30) == true
  (101) == false
  when custo >= 0 and custo <= 100
  always self.mana == 100 - custo
end
```

Nas condições, `self` é o objeto **depois** da chamada. Cada teste começa com um objeto novo, com os valores iniciais da
classe trocados pelos do `with`; o `init` não roda (para conferir o `init`, escreva um contrato
para ele: `Reserva.init(...)`). Um método que não devolve nada não tem `== resultado`: use `then` ou
`always` com `self.campo`.

## Eventos e entidades

Os eventos (`on_hurt`, `on_tick`, `on_use`...) e as funções que recebem `entity` rodam num **jogo de
mentira**: as entidades respondem o que o contrato disser e anotam o que o script mandou fazer.

```lua title="guarda.target"
on_hurt(mob, dano, fonte)
  (10) == 5
  with fonte.damage_type = "minecraft:fall"
  always result == 0
end

on_tick(mob)
  with jogador = entity("minecraft:player"), jogador:pos() = vec(1, 0, 0)
  () calls mob:attack(jogador, 4)

  with mob:health() = 5              -- com pouca vida, foge em vez de atacar
  () calls mob:move_to
  () never calls mob:attack
end
```

Entre parênteses vão só os números, textos, booleanos e posições. Entidades e a fonte de dano ficam de
fora: por isso o `on_hurt(mob, dano, fonte)` recebe só `(10)`, e o `on_tick(mob)` recebe `()`.

No `with`, escreva **igual ao script lê**:

| No `with` | O que faz |
| --- | --- |
| `mob:health() = 5` | o que `mob:health()` responde. Vale para qualquer leitura |
| `mob:block_at() = "minecraft:stone"` | a resposta para quaisquer argumentos; com argumentos, só para eles |
| `mob.vars.raiva = 2` | o valor de uma variável do mob |
| `mob:cooldown("golpe") = false` | o tempo de espera ainda não passou |
| `mob:attack() = false` | uma ação que não dá certo |
| `abelha = entity("minecraft:bee")` | põe outra entidade no mundo, que `:nearest()` e `:nearby()` encontram |
| `jogador:vehicle() = mob` | põe o jogador montado no mob: `mob:passengers()` passa a ter ele |
| `fonte.attacker = abelha` | quem causou o dano |
| `alvo = nil` | um parâmetro `entity` sem ninguém |

No `calls`, os argumentos são opcionais: `calls mob:heal` aceita qualquer cura, `calls mob:heal(2)` só a de 2.

### O que o jogo de mentira sabe

- **Valores padrão:** vida 20 de 20, posição `vec(0, 0, 0)`, olhos 1,62 bloco acima, de dia, no chão, enxergando
  todos. As outras perguntas de sim ou não respondem `false`, e as que devolvem uma entidade, `nil`. Os
  dados salvos começam em 0 ou `""`.
- **Ações que mudam as leituras seguintes:** `heal`, `hurt`, `attack`, `kill`, `teleport`, `set_block`,
  etiquetas, ter ou não um efeito, dados salvos e os `set_...` que têm uma leitura com o mesmo nome. As outras só ficam
  anotadas.
- **O resto ele não inventa.** Se o script ler algo que o contrato não disse, o erro pede o valor:
  `o contrato precisa saber quanto vale mob:biome() (linha 32 do script); escreva acima: with mob:biome() = valor`.

Ele confere a **decisão** do script, não o jogo: não há armadura, caminho, física nem outros mods.
Cada condição roda o evento uma vez, num mundo novo. Para testar "o 3º golpe", comece com
`with mob.vars.raiva = 2`.

## Contrato fraco

`(5, 0) == 5` passa tanto com `+` quanto com `-`. Para achar casos assim, o compilador troca um operador
do código por vez (`+` por `-`, `<` por `<=`, `and` por `or`, `min` por `max`...) e confere se
alguma condição percebe. Se nenhuma perceber, ele avisa:

```text
Aviso: amuleto.target:1:1: contrato fraco: 'dano_final' continuaria passando se, na linha 2 do script,
'-' virasse '+'; teste também a entrada (base = 1, armadura = 1)
```

Num evento, o aviso aponta o caso em que falta conferir algo. Nenhum aviso impede a compilação. Para
resolver, pense em qual **deveria** ser o resultado naquela
entrada e escreva o exemplo.

## O que não dá para testar

- **O que só o jogo sabe:** se o mob achou o caminho, se a animação ficou boa, se o Starling faz mesmo o que a
  ação pede.
- **Outras funções do mod:** `call("nome", jogador)` não roda a outra função.
- **Scripts de HUD** (`on_draw`) e parâmetros `list`, de uma classe ou de listas de entidades e de objetos.
  Separe a conta numa `local function`. Listas de números, textos, `vec` e `boolean` valem: `({1, 2, 3}) == 6`.
- **O contrato errado.** Se você escrever `(1, 1) == 0` querendo somar, o compilador vai exigir o erro.
  Escreva o contrato pensando no que o mod deve fazer, não olhando para o código.

## Detalhes

- Um módulo do `require` também pode ter contrato: `behavior/scripts/lib/util.target`, ao lado do `util.lua`.
- `result == {1, 2}` não compara os itens; escreva `#result == 2 and result[1] == 1`.
- Nas condições, `==`, `<=` e `>=` entre números perdoam o arredondamento: `0.1 + 0.2` vale `0.3`.
- Uma função que usa `math.random` ou `chance` pode ter contrato: a condição precisa valer sempre, em todos os
  sorteios testados.
- `config("...")` vale o padrão da opção.
- Uma função pesada demais dá um aviso dizendo quantas entradas ficaram sem teste.

O exemplo [`contratos`](../exemplos/01-galeria.md) traz um amuleto completo, com função, classe e evento.
