# Poção com efeito próprio

**O que você vai fazer:** o efeito **Leveza** (anda mais rápido e pula mais alto, com partículas
de nuvem) e a **Poção de Leveza**, que aplica o efeito por 30 segundos e tem receita.

**O que você vai aprender:** efeitos em TOML (`behavior/effects/`), modificadores de atributo,
scripts de efeito (`on_added`, `on_tick`, `on_removed`) e itens de poção (`[potion]`).

## 1. O manifesto

```toml title="manifest.toml"
format_version = 1
id = "pocao"
name = "Poção de Leveza"
version = "0.1.0"
description = "Um efeito novo e a poção que o aplica."
author = "Eu"
uses_geckolib = false
```

## 2. O efeito

```toml title="behavior/effects/leveza.toml"
[effect]
name = "Leveza"
category = "beneficial"
color = "#B8E6FF"
icon = "assets/textures/mob_effect/leveza.png"

[[effect.modifiers]]
attribute = "minecraft:movement_speed"
amount = 0.3
operation = "add_multiplied_total"

[[effect.modifiers]]
attribute = "minecraft:jump_strength"
amount = 0.4
operation = "add_multiplied_total"
```

- O id do efeito é `<mod>:<nome do arquivo>`: aqui, `pocao:leveza`.
- `category` muda a cor do nome no inventário (`beneficial`, `harmful` ou `neutral`); `color` é a
  cor dos redemoinhos e do líquido da poção.
- `icon` é um PNG 18x18 (o tamanho dos ícones vanilla), em `assets/textures/mob_effect/`.
- Cada `[[effect.modifiers]]` muda um atributo enquanto o efeito dura. Com `add_multiplied_total`,
  `0.3` é +30%. O valor é multiplicado pelo nível do efeito.

O efeito já funciona com `/effect give @s pocao:leveza 30`. Todos os campos estão em
[Efeitos e poções](../02-conteudo/efeitos-e-pocoes.md).

## 3. O script do efeito

O script de um efeito fica em `behavior/scripts/effects/` com o **mesmo nome** do efeito. O 1º
parâmetro é quem está com o efeito:

```lua title="behavior/scripts/effects/leveza.lua"
function on_added(alvo, nivel)
  alvo:play_sound("minecraft:entity.breeze.idle_ground", 0.8, 1.4)
  alvo:action_bar("Você se sente leve!")
end

function on_tick(alvo, nivel)
  if alvo:cooldown("nuvem", 10) then              -- a cada meio segundo
    alvo:particles("minecraft:cloud", 3, 0.3)
  end
  alvo:set_frozen_ticks(0)                         -- leveza também não deixa congelar
end

function on_removed(alvo)
  alvo:action_bar("A leveza passou.")
end
```

- `on_added` roda quando o efeito começa (não quando é renovado); `nivel` 1 é o nível I.
- `on_tick` roda a cada tick enquanto o efeito dura.
- `on_removed` roda quando ele acaba, é tirado (leite) ou quem tinha morre.

## 4. A poção e a receita

Um item com `[potion]` usa o frasco vanilla, com o líquido na cor da poção, e aplica os efeitos ao
ser bebido:

```toml title="behavior/items/pocao_leveza.toml"
id = "pocao_leveza"
name = "Poção de Leveza"

[potion]
color = "#B8E6FF"
effects = [{ effect = "pocao:leveza", seconds = 30, level = 1 }]
```

Uma garrafa de água não tem id próprio; por isso a receita usa uma garrafa de vidro vazia, uma pena
e açúcar:

```toml title="behavior/recipes/pocao_leveza.toml"
id = "pocao_leveza"
type = "shapeless"
ingredients = ["minecraft:glass_bottle", "minecraft:feather", "minecraft:sugar"]
result = "pocao:pocao_leveza"
```

## 5. Compilar e testar

```sh
python3 ferramentas/empacotar_starmod.py pocao
```

Instale pelo launcher (aba Mods, **Compilar**). No jogo, faça a poção na bancada e beba: o ícone da
Leveza aparece no canto da tela, você anda mais rápido, pula mais alto e solta nuvenzinhas.

## Para ir além

- Efeitos vanilla também entram na poção: `{ effect = "minecraft:night_vision", seconds = 60 }`.
- `particle_color = "#FF0000"` no `[effect]` troca os redemoinhos por pó colorido.
- O exemplo `exemplos/pocoes` tem um efeito que paralisa e a poção dele.
