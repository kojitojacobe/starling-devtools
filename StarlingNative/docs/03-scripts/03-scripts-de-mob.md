# Scripts de mob

`behavior/scripts/<mob-id>.lua` dá comportamento ao mob de mesmo id;
`behavior/scripts/vanilla/<nome>.lua`, a um mob vanilla de `behavior/vanilla/<nome>.toml`.
Os dois recebem os mesmos eventos.

## Eventos

A lista de eventos, com parâmetros e retorno, está em
[../04-referencia/eventos.md](../04-referencia/eventos.md).

## Detalhes

O 1º parâmetro é sempre o próprio mob; os outros são opcionais. `on_hurt` e
`on_attack` devolvem o novo dano (`return dano * 2`); sem `return` (ou `return nil`)
o dano fica igual, e `0` cancela. Nesses dois eventos o jogo não dá acesso ao
mundo: valem só contas, `mob.vars`, `mob:cooldown()` e `mob:age()`. Para reagir
ao golpe, guarde em `mob.vars` e faça no `on_tick`. `alvo` em `on_attack` e
`fonte.attacker` em `on_hurt` são só ids: dá para guardar em `mob.vars` e usar
como entidade no `on_tick`. `fonte.damage_type` é o tipo de dano
(`minecraft:arrow`, `minecraft:sting`...). Em `on_death`, `fonte.attacker` já é a
entidade (ou `nil`).

Os eventos sem acesso ao mundo (`on_hurt`, `on_attack`, `on_heal`, `on_fall`,
`on_target`) seguem a mesma regra: só contas, `mob.vars`, `mob:cooldown()` e
`mob:age()`. `on_heal` e `on_fall` devolvem o novo valor (`0` cancela a cura ou o
dano de queda); `on_target` devolve `false` para o mob recusar o alvo novo.
`on_interact` recebe o id do item na mão de quem clicou (`"minecraft:air"` se
vazia) e o jogador que clicou (se o jogo não informar, é o jogador mais perto,
até 8 blocos). `return true` consome o clique (o villager, por exemplo, não
abre a troca). `on_kill` recebe o id da vítima e o tipo dela; `on_load` roda
quando o mob volta ao carregar o mundo ou o chunk (o `on_spawn` não roda aí).

### Eventos novos da 1.1.0

- `on_tame`, `on_mount`, `on_ridden` e `on_projectile` devolvem `false` para impedir:
  a domada falha (como uma tentativa sem sorte), o mob não sobe ou não desce, o
  passageiro não sobe ou não desce do mob, o projétil passa sem dano nem empurrão.
- `on_breed` recebe o parceiro e o filhote (o filhote pode ser `nil`).
- `on_equip` recebe o encaixe (`main`, `off`, `head`, `chest`, `legs`, `feet`, `body`
  ou `saddle`) e o item novo (`"minecraft:air"` se ficou vazio). Roda também quando o
  mob nasce já equipado.
- `on_xp_drop` devolve a nova quantidade de experiência (`0` = nenhuma).
- `on_teleport` recebe de onde e para onde (dois `vec`): pérola, enderman, `/tp`.
- `on_knockback`, `on_totem` e `on_drown` não têm acesso ao mundo (como o `on_hurt`).
  `on_knockback` e `on_drown` devolvem o novo valor (`0` cancela o empurrão ou o
  afogamento deste tick); `on_totem` devolve `false` para o totem não salvar o mob.

Exemplo completo: [exemplos/eventos_novos](../../exemplos/eventos_novos/fonte/behavior/scripts/lobo_guardiao.lua).

Se o `on_tick` do mob golpeia outro mob com script, o `on_attack` dele roda dentro
do mesmo tick; mudanças em `mob.vars` feitas nesse `on_attack` se perdem (o estado
está emprestado ao `on_tick`). Conte golpes no `on_tick`, pelo retorno de `:attack()`.
