# Scripts de mob

`behavior/scripts/mobs/<mob-id>.lua` dá comportamento ao mob de mesmo id;
`behavior/scripts/vanilla/<nome>.lua`, a um mob vanilla de `behavior/vanilla/<nome>.toml`.
Os dois recebem os mesmos eventos.

Para vários mobs usarem o mesmo script (três dragões, quatro cores de slime), escreva em cada TOML
`script = "scripts/mobs/dragao.lua"`. Cada mob tem as suas `vars`, e `mob:type()` diz qual deles é.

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

Exemplo completo: [exemplos/eventos_novos](../../exemplos/eventos_novos/fonte/behavior/scripts/mobs/lobo_guardiao.lua).

Se o `on_tick` do mob golpeia outro mob com script, o `on_attack` dele roda dentro
do mesmo tick; mudanças em `mob.vars` feitas nesse `on_attack` se perdem (o estado
está emprestado ao `on_tick`). Conte golpes no `on_tick`, pelo retorno de `:attack()`.

## Mais eventos

São 65. A tabela completa está em [../04-referencia/eventos.md](../04-referencia/eventos.md); os
que mais mudam um mob:

- **Impedir algo** (devolva `false`): `on_travel` (outra dimensão), `on_convert` (virar outro mob),
  `on_split` (slime), `on_loot` (soltar itens), `on_shear`, `on_player_attack`, `on_destroy_block`,
  `on_place_block`, `on_ender_teleport`, `on_griefing` (estragar o mundo) e `on_despawn` (sumir).
- **Defesa:** `on_explosion` (`false` = escapa), `on_explosion_push` (multiplica o empurrão),
  `on_effect_check` (`false` = imune ao efeito), `on_invulnerable` (`true` = imune ao dano) e
  `on_shield` (`true` = bloqueia o golpe).
- **Movimento:** `on_jump_power`, `on_walk_speed` e `on_fly_speed` devolvem o novo valor.
- **Mudou de estado** (rodam uma vez, quando muda): `on_enter_water`, `on_leave_water`,
  `on_enter_lava`, `on_catch_fire`, `on_extinguish`, `on_land`, `on_low_health` (25% da vida),
  `on_full_health`, `on_day_start`, `on_night_start` e `on_rained_on`. A 2.2.0 trouxe mais 35, como
  `on_player_near`, `on_lose_target`, `on_enter_darkness`, `on_go_inside`, `on_midnight` e `on_grow_up`:
  a lista está em [../04-referencia/eventos.md](../04-referencia/eventos.md).
- **Barulho:** `on_noise` conta cada barulho que o sculk e o Warden percebem; `false` deixa o mob silencioso.
- **Outros:** `on_stared` (`false` = o enderman não se irrita), `on_try_change_block` (`false` = a ovelha
  não come a grama), `on_looting` (devolve o nível de Pilhagem) e `on_sound` (devolve o volume; só os
  sons presos ao mob, como a tosquia).
- **Só avisam:** `on_damaged`, `on_damage_dealt`, `on_effect`, `on_seen`, `on_tamed`, `on_named`...

```lua
-- creeper que pula mais alto e não estraga o mundo
function on_jump_power(mob, forca)
  return forca * 1.5
end

function on_griefing(mob, pode)
  return false
end
```

`on_walk_speed`, `on_fly_speed`, `on_breathe` e `on_despawn` rodam a cada tick de cada mob: faça só
contas simples neles.
