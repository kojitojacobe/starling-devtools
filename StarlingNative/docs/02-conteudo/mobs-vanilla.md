# Mobs vanilla

Um arquivo em `behavior/vanilla/<nome>.toml` muda um mob que já existe no jogo. A
mudança vale para todos os mobs daquele tipo; condições (só de noite, só perto de
água...) ficam para o script.

```toml
[vanilla]
target = "minecraft:zombie"
existing = true            # também os que já estão no mundo (padrão); false = só os novos

[attributes]               # mesmos nomes dos mobs novos
"minecraft:max_health" = 40
"minecraft:attack_damage" = 6
"minecraft:movement_speed" = 0.28

[ai]
vanilla_goals = false      # tira a IA vanilla (o script assume)
vanilla_targets = false

[visual]                   # troca a textura do mob vanilla
texture = "assets/textures/entity/zumbi_novo.png"
replaces = "entity/zombie/zombie"

[drops]
mode = "add"               # "add" soma aos drops; "replace" troca todos

[[drops.items]]
item = "meumod:dente"
min_count = 1
max_count = 2
chance = 0.5
```

- Atributos: aplicados quando o mob entra no mundo. Com `existing = true` os mobs
  que já existiam também mudam quando o chunk carrega; com `false`, só os que
  nascem depois. Um mob que acaba de nascer começa com a vida cheia do novo
  máximo.
- `[ai]` vale sempre para todos (o jogo remonta a IA a cada carregamento).
- `[drops] mode = "add"`: código no mod, soma aos drops normais e combina com
  outros mods. `mode = "replace"`: troca a loot table vanilla
  (`data/minecraft/loot_table/entities/<mob>.json`); se outro mod trocar a mesma,
  vale a do último carregado. O compilador avisa.
- `[visual]`: a textura nova substitui a vanilla para todo o jogo; um resource pack
  que troque a mesma passa por cima. O compilador avisa. `replaces` é o caminho
  dentro de `assets/minecraft/textures/`, sem `.png`.
- Script: `behavior/scripts/vanilla/<nome>.lua`, com o mesmo `<nome>` do TOML. É
  igual ao script de um mob novo (todos os eventos e métodos).
- Só um arquivo por mob vanilla; o compilador recusa dois arquivos com o mesmo
  `target`.
