# Profissões e vilas

## Profissão: `behavior/professions/<id>.toml`

Um aldeão com trabalho próprio. Ele pega a profissão quando acha o bloco de trabalho.

```toml title="behavior/professions/escriba.toml"
name = "Escriba"
workstation = "mesa"                       # um bloco seu, ou uma lista
work_sound = "minecraft:entity.villager.work_librarian"
requested_items = ["minecraft:paper"]      # o que ele junta do chão
```

A roupa é um PNG de 64x64 em `assets/textures/entity/villager/profession/escriba.png`, e a do zumbi fica em
`zombie_villager/profession/`. As trocas usam o nome da profissão:

```toml title="behavior/trades/escriba.toml"
profession = "escriba"

[[trades]]
level = 1
wants = { item = "minecraft:paper", count = 15 }
gives = "minecraft:emerald"
```

O aldeão oferece duas trocas de cada nível, sorteadas. Um nível sem trocas o impede de subir além dele.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `name` | texto | erro: é obrigatória |
| `workstation` | um bloco seu, ou uma lista deles | erro: é obrigatória |
| `work_sound` | id de um som | trabalha em silêncio |
| `requested_items` | lista de ids completos | não junta nada |

## Casa de vila: `behavior/village_houses/<id>.toml`

Põe um molde seu entre as casas que o jogo sorteia nas vilas:

```toml
# behavior/village_houses/casa_do_escriba.toml
structure = "casa_do_escriba"              # behavior/structures/casa_do_escriba.nbt
villages = ["plains", "taiga"]
weight = 5
```

O molde precisa de um bloco de encaixe (jigsaw) na entrada, chamado `minecraft:building_entrance` e com o mesmo
nome no alvo, como nas casas do jogo. Só vilas novas, em terreno que ninguém visitou, têm a casa.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `structure` | nome de um molde de `behavior/structures/`, sem o `.nbt` | erro: é obrigatória |
| `villages` | lista com `"plains"`, `"desert"`, `"savanna"`, `"snowy"` ou `"taiga"` | erro: é obrigatória |
| `weight` | de 1 a 150; as casas do jogo têm de 1 a 7 | `2` |
