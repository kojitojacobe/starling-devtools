# Efeitos e poções

`behavior/effects/<nome>.toml` declara um efeito próprio, `<mod>:<nome>`, com
ícone e nome no HUD e no inventário:

```toml
[effect]
name = "Paralisia"
category = "harmful"             # beneficial | harmful | neutral
color = "#660000"                # cor do efeito (redemoinhos e poção)
icon = "assets/textures/mob_effect/paralisia.png"   # 18x18, como os vanilla
particle = "meumod:sangue"       # opcional: troca os redemoinhos por outra partícula
# particle_color = "#FF0000"     # ou: redemoinhos em pó colorido

[[effect.modifiers]]             # o que muda enquanto dura (vezes o nível)
attribute = "minecraft:movement_speed"
amount = -1.0                    # -1 com add_multiplied_total = parado
operation = "add_multiplied_total"   # add_value | add_multiplied_base | add_multiplied_total

[[effect.modifiers]]
attribute = "minecraft:jump_strength"
amount = -1.0
```

Funciona com `/effect give @s meumod:paralisia 10`, `:add_effect("meumod:paralisia")`
e poções. Um atributo por modificador. Sem `icon`, aparece a textura de
"faltando". A troca de partícula (`particle`/`particle_color`) só aparece para
jogadores do Starling e vale para os outros jogadores verem: o próprio jogador vê
os seus redemoinhos normais.

**Script de efeito** (`on_added`, `on_tick`, `on_removed`): veja
[../03-scripts/06-scripts-de-efeito.md](../03-scripts/06-scripts-de-efeito.md).

**Poção**: um item com `[potion]` usa o frasco vanilla, com o líquido na cor da
poção (a menos que tenha `texture`), e aplica os efeitos ao ser bebido (o compilador
gera `minecraft:consumable` com `apply_effects`: o Starling só aplica o conteúdo de
poção ao item `minecraft:potion` em si, nunca a um item de mod). O
`on_consume` do script do item (`behavior/scripts/items/<id>.lua`) roda junto.

```toml
id = "pocao_paralisia"
name = "Poção de Paralisia"

[potion]
color = "#660000"
effects = [{ effect = "meumod:paralisia", seconds = 8, level = 1 }]
# show_particles = false esconde os redemoinhos de um efeito
```

`template` é opcional com `[potion]` (padrão `minecraft:potion`). Os efeitos podem
ser vanilla ou próprios.

**Cor das partículas de um efeito vanilla**, pelo script:

```lua
function run(jogador, segundos)
  jogador:effect_color("minecraft:slowness", "#8B0000")   -- antes de aplicar
  jogador:add_effect("minecraft:slowness", segundos * 20, 6)  -- lentidão VII: parado
end
```

O jogo só recalcula as partículas quando os efeitos mudam; por isso a cor é
escolhida antes do `:add_effect`.
