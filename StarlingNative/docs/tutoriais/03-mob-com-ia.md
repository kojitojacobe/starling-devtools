# Mob com IA

**O que você vai fazer:** um **Sentinela**, um mob que guarda o lugar onde nasceu: caça zumbis por
perto, volta para casa quando se afasta demais e aguenta menos dano de flechas.

**O que você vai aprender:** mobs em TOML, como tirar a IA do template (`[ai]`), o `on_tick` (onde a
IA roda), `vars` (memória de cada mob), `:cooldown()` e o evento `on_hurt`.

## 1. O manifesto

```toml title="manifest.toml"
format_version = 1
id = "sentinela"
name = "Sentinela"
version = "0.1.0"
description = "Um mob que guarda o lugar onde nasceu."
author = "Eu"
uses_geckolib = false
```

`uses_geckolib = false` porque o Sentinela usa o modelo do template. Para um modelo próprio do
Blockbench, veja [Mobs](../02-conteudo/mobs.md) e [Controles de animação](../02-conteudo/controles-de-animacao.md).

## 2. O mob

```toml title="behavior/mobs/sentinela.toml"
[entity]
id = "sentinela"
name = "Sentinela"
base = "minecraft:zombie"
spawn_egg = true

[attributes]
"minecraft:max_health" = 40.0
"minecraft:movement_speed" = 0.28
"minecraft:attack_damage" = 5.0

[ai]
vanilla_goals = false
vanilla_targets = false
```

- `base` é o template: o Sentinela herda o modelo, a textura e os sons do zumbi.
- `[attributes]` troca vida, velocidade e dano (o resto continua o do zumbi).
- `[ai]` tira a IA do zumbi: sem isso, ele continuaria caçando jogadores e brigaria com o script.
- `spawn_egg = true` cria um ovo para fazer o Sentinela nascer.

## 3. A IA

O script de um mob fica em `behavior/scripts/` com o **mesmo id** do mob:

```lua title="behavior/scripts/sentinela.lua"
local RAIO = 12            -- até onde ele procura zumbis
local LONGE = 10           -- distância máxima de casa

vars = {
  casa = vec(0, 0, 0),
  abates = 0,
  flechadas = 0,
}

function on_spawn(mob)
  mob.vars.casa = mob:pos()            -- casa = onde nasceu
end

function on_tick(mob)
  local alvo = mob:nearest("minecraft:zombie", RAIO)
  if alvo ~= nil and mob:distance(mob.vars.casa) < LONGE then
    mob:look_at(alvo)
    mob:move_to(alvo, 1.2)
    if mob:distance(alvo) < 2 and mob:cooldown("golpe", 20) then
      mob:swing()
      if mob:attack(alvo, 5) and not alvo:is_alive() then
        mob.vars.abates = mob.vars.abates + 1
      end
    end
  elseif mob:distance(mob.vars.casa) > 3 then
    mob:move_to(mob.vars.casa, 1.0)    -- volta para casa
  end
end

function on_hurt(mob, dano, fonte)
  if fonte.damage_type == "minecraft:arrow" then
    mob.vars.flechadas = mob.vars.flechadas + 1
    return dano * 0.5                  -- flechas tiram metade
  end
end
```

Como funciona:

- `on_tick` roda **20 vezes por segundo** para cada Sentinela. É onde a IA fica: a cada tick ele
  olha em volta e decide o que fazer.
- `vars` é a memória de cada mob (cada Sentinela tem a sua casa). Leia e escreva com `mob.vars.nome`.
  Ela some quando o mob sai do mundo; para guardar de verdade, veja
  [Dados salvos](../avancado/03-dados-salvos.md).
- `mob:cooldown("golpe", 20)` só é verdadeiro uma vez a cada 20 ticks: sem isso ele bateria 20 vezes
  por segundo.
- `on_hurt` roda **antes** do dano e devolve o dano novo. Ele é um evento **sem acesso ao mundo**:
  ali só valem contas e `vars`, nada de `mob:move_to()`. Veja
  [Onde o código roda](../avancado/01-onde-o-codigo-roda.md).

## 4. Compilar e testar

```sh
python3 ferramentas/empacotar_starmod.py sentinela
```

Instale pelo launcher (aba Mods, **Compilar**). No criativo, use o ovo do Sentinela, faça nascer
alguns zumbis por perto (`/summon minecraft:zombie`) e veja-o defender a área. Ele não ataca você.

## Para ir além

- Mude o alvo para qualquer monstro: `mob:nearest("*", RAIO)` acha qualquer ser vivo; confira o tipo
  com `alvo:type()`.
- Use `on_interact(mob, item, jogador)` para o jogador mudar a casa do Sentinela com um clique.
- Os exemplos `exemplos/zumbi_cacador_abelhas` (caça abelhas) e `exemplos/opcoes` (uma sombra que foge da luz) têm IAs maiores.
