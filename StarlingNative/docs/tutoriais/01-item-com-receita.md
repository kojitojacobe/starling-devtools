# Item com receita

**O que você vai fazer:** uma **Espada de Esmeralda** mais forte que a de diamante, que às vezes põe
fogo no alvo, com receita na bancada e uma receita de fornalha que recupera as esmeraldas.

**O que você vai aprender:** campos de item (dano, durabilidade, raridade), receitas `shaped` e
`smelting` e o evento `on_hit` dos scripts de item.

## 1. O manifesto

Crie uma pasta `espada/` com este `manifest.toml`:

```toml title="manifest.toml"
format_version = 1
id = "espada"
name = "Espada de Esmeralda"
version = "0.1.0"
description = "Uma espada de esmeralda que queima."
author = "Eu"
uses_geckolib = false
```

## 2. O item

```toml title="behavior/items/espada_esmeralda.toml"
id = "espada_esmeralda"
name = "Espada de Esmeralda"
template = "minecraft:netherite_sword"
rarity = "rare"
max_damage = 1800
attack_damage = 9.0
texture = "assets/textures/item/espada_esmeralda.png"
```

- `template` é o item vanilla em que a espada se baseia. Com `minecraft:netherite_sword`, ela
  continua sendo uma espada (golpe, encantamentos de espada) e o compilador mantém a velocidade de
  ataque da espada.
- `attack_damage` é o bônus de dano do item (não o dano final), e `max_damage`, a durabilidade.
- `texture` é um PNG 16x16 seu, em `assets/textures/item/`. Sem ele, o item usa o visual do
  template.

Todos os campos estão em [Itens](../02-conteudo/itens.md).

## 3. As receitas

Na bancada, duas esmeraldas em cima de um graveto, como as espadas vanilla:

```toml title="behavior/recipes/espada_esmeralda.toml"
id = "espada_esmeralda"
type = "shaped"
pattern = [" E ", " E ", " S "]
result = "espada:espada_esmeralda"

[ingredients]
E = "minecraft:emerald"
S = "minecraft:stick"
```

Na fornalha, a espada derrete e devolve uma esmeralda:

```toml title="behavior/recipes/derreter_espada.toml"
id = "derreter_espada"
type = "smelting"
ingredients = "espada:espada_esmeralda"
result = "minecraft:emerald"
experience = 1.0
cooking_time = 200
```

`result` usa o id do mod antes dos dois-pontos (`espada:`). A receita da bancada aparece sozinha no
livro de receitas quando o jogador pega esmeralda e graveto. Mais tipos de receita em
[Receitas](../02-conteudo/receitas.md).

## 4. O fogo

O script de um item fica em `behavior/scripts/items/` com o **mesmo id** do item:

```lua title="behavior/scripts/items/espada_esmeralda.lua"
function on_hit(jogador, alvo)
  if chance(0.25) then                      -- 25% dos golpes
    alvo:set_fire(60)                       -- 60 ticks = 3 segundos
    alvo:particles("minecraft:flame", 12)
    jogador:play_sound("minecraft:item.firecharge.use", 0.6)
  end
  return true                               -- false cancelaria o golpe
end
```

- `on_hit` roda quando o jogador bate em algo segurando a espada.
- `chance(0.25)` é verdadeiro em 25% das vezes.
- `alvo:set_fire(60)` põe fogo por 60 ticks. O jogo roda **20 ticks por segundo**.

## 5. Compilar e testar

```sh
python3 ferramentas/empacotar_starmod.py espada
```

Instale o `.smod` pelo launcher (aba Mods, **Compilar**) e, no jogo, faça a espada na bancada e bata
num mob algumas vezes. Para ver o golpe mais forte, compare com uma espada de diamante.

## Para ir além

- Use `on_use` (clique direito) para um poder especial com recarga: `jogador:cooldown("poder", 200)`
  devolve `true` no máximo uma vez a cada 10 segundos. Os eventos de item estão em
  [Eventos](../04-referencia/eventos.md).
- Faça uma ferramenta: `template = "minecraft:diamond_pickaxe"`. O exemplo
  `exemplos/ferramentas_esmeralda` tem espada, picareta e machado.
