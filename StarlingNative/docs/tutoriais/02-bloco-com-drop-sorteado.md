# Bloco com drop sorteado

**O que você vai fazer:** um **Bloco da Sorte** que, ao ser quebrado, sorteia o que solta (quase
sempre carvão, às vezes ferro, raramente diamante), com um bônus de esmeraldas de vez em quando e
um placar de quantos blocos o servidor já quebrou.

**O que você vai aprender:** blocos em TOML, `drops` com sorteio por peso, o evento `on_break` dos
scripts de bloco e um número salvo no mundo.

## 1. O manifesto

```toml title="manifest.toml"
format_version = 1
id = "sorte"
name = "Bloco da Sorte"
version = "0.1.0"
description = "Um bloco que sorteia o que solta."
author = "Eu"
uses_geckolib = false
```

## 2. O bloco e o sorteio

```toml title="behavior/blocks/bloco_sorte.toml"
id = "bloco_sorte"
name = "Bloco da Sorte"
template = "minecraft:stone"
texture = "assets/textures/block/bloco_sorte.png"
item = true
hardness = 1.5
light = 4

drop_rolls = 1

[[drops]]
item = "minecraft:coal"
weight = 10
count = [1, 3]

[[drops]]
item = "minecraft:iron_ingot"
weight = 4

[[drops]]
item = "minecraft:diamond"
weight = 1
```

- `template` empresta a colisão e o som da pedra; `hardness` é quanto demora para quebrar e `light`
  faz o bloco brilhar um pouco (0 a 15).
- `item = true` cria o item do bloco (para colocá-lo no mundo).
- Cada `[[drops]]` é uma opção do sorteio. A chance é o peso dividido pela soma dos pesos: aqui o
  total é 15, então carvão sai em 10 de 15 quebras, ferro em 4 e diamante em 1.
- `count = [1, 3]` sorteia a quantidade entre 1 e 3. `drop_rolls` faz mais de um sorteio por quebra.

Sem `drops`, um bloco com item solta a si mesmo. Com `drops = "none"`, não solta nada. Todos os
campos estão em [Blocos](../02-conteudo/blocos.md).

## 3. O bônus e o placar

O script de um bloco fica em `behavior/scripts/blocks/` com o **mesmo id** do bloco. O 1º parâmetro
é o jogador e `ponto` é o centro do bloco:

```lua title="behavior/scripts/blocks/bloco_sorte.lua"
function on_break(jogador, ponto)
  local total = jogador:add_world_number("quebrados")   -- soma 1 e devolve o novo total
  if chance(0.1) then                                   -- 10% de chance de bônus
    jogador:drop_at(ponto, "minecraft:emerald", 3)
    jogador:particles_at("minecraft:happy_villager", ponto, 15)
    jogador:action_bar("Sorte grande! Bloco número " .. tostring(total))
  else
    jogador:action_bar("Blocos da sorte quebrados no mundo: " .. tostring(total))
  end
  return true                                           -- false impediria a quebra
end
```

- O sorteio do TOML acontece sozinho; o script **soma** o bônus com `:drop_at`.
- `:add_world_number("quebrados")` guarda um número **no mundo**: ele continua lá depois de fechar o
  jogo e vale para todos os jogadores. Veja [Dados salvos](../avancado/03-dados-salvos.md).
- `tostring()` transforma o número em texto para juntar com `..`.

## 4. Compilar e testar

```sh
python3 ferramentas/empacotar_starmod.py sorte
```

Instale pelo launcher (aba Mods, **Compilar**). No criativo, pegue o Bloco da Sorte na aba do mod,
coloque vários e quebre-os no modo sobrevivência.

## Para ir além

- Use `on_use(jogador, ponto)` para o bloco responder ao clique direito; devolva `true` para
  consumir o clique.
- Com `drops = "none"`, só o script decide o que sai.
- O exemplo `exemplos/bloco_sorteio` e a página [Scripts de bloco](../03-scripts/05-scripts-de-bloco.md)
  mostram uma bancada que troca itens.
