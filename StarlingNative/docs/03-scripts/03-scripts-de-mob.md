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

Se o `on_tick` do mob golpeia outro mob com script, o `on_attack` dele roda dentro
do mesmo tick; mudanças em `mob.vars` feitas nesse `on_attack` se perdem (o estado
está emprestado ao `on_tick`). Conte golpes no `on_tick`, pelo retorno de `:attack()`.
