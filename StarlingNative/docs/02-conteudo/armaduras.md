# Armaduras

Uma peça de armadura é um [item](itens.md) com a tabela `[armor]`:

```toml
# behavior/items/ruby_helmet.toml
name = "Capacete de Rubi"
texture = "assets/textures/item/ruby_helmet.png"   # o ícone
max_damage = 320

[armor]
slot = "head"              # head, chest, legs ou feet
material = "ruby"          # o visual no corpo
defense = 3                # meias armaduras na barra
toughness = 2              # resistência a golpes fortes (diamante: 2)
repair_item = "ruby"       # conserta na bigorna
```

Sem `template`, a base é a peça de ferro do mesmo lugar. A peça já pode ser encantada e receber
enfeites de armadura, como as do jogo.

## O visual no corpo

`material` é o nome das texturas em `assets/textures/armor/`:

| Arquivo | Veste |
| --- | --- |
| `<material>.png` | capacete, peitoral e botas |
| `<material>_legs.png` | calça |

As duas têm 64x32 (ou 128x64, 192x96...), no mesmo desenho das armaduras do Minecraft. Para usar um
visual do jogo, sem textura sua, escreva `material = "minecraft:diamond"`.

Filhotes de mob vestidos com a peça ficam sem o visual: o jogo usa outra textura para eles.

## Bônus de conjunto

As peças com o mesmo `material` formam um conjunto. Em **uma** delas, escreva o bônus:

```toml
[armor.set_bonus]
effects = [
  { effect = "minecraft:speed", level = 1 },
  { effect = "minecraft:fire_resistance" },
]
```

Ele vale para o jogador que veste uma peça de cada lugar que existe no conjunto (se você fez só
capacete e botas, bastam as duas) e some quando ele tira uma. Se ele tinha tomado uma poção do mesmo
efeito, ela sai junto.

Para outro tipo de bônus, use um script:

```lua
if jogador:armor_set() == "ruby" then        -- o conjunto completo, pelo material
  jogador:add_saturation(1)
end
local pecas = jogador:armor_pieces("ruby")   -- quantas peças veste, de 0 a 4
```

O exemplo [`exemplos/armadura_rubi`](../../exemplos/armadura_rubi/fonte/) tem o conjunto inteiro,
com texturas, receitas e trocas.

## Armadura com modelo 3D

Com `uses_geckolib = true` no manifesto, `model` troca a armadura plana por um modelo do Blockbench:

```toml
[armor]
slot = "head"
material = "escama"                              # assets/textures/armor/escama.png e escama_legs.png
model = "assets/geo/armor/escama.geo.json"
equip_sound = "minecraft:item.armor.equip_chain"
```

O mesmo arquivo serve para as quatro peças. Cada uma mostra só os ossos dela, que seguem o corpo do jogador:

| Peça | Ossos |
| --- | --- |
| `head` | `armorHead` |
| `chest` | `armorBody`, `armorRightArm`, `armorLeftArm` |
| `legs` | `armorLeggingTorso` (a cintura), `armorRightLeg`, `armorLeftLeg` |
| `feet` | `armorRightBoot`, `armorLeftBoot` |

Só jogadores mostram a armadura 3D; mobs e suportes de armadura não.
