# Regras de spawn

Cada arquivo `behavior/spawn_rules/<id>.toml` altera as entradas de spawn
natural nos biomas indicados. O compilador gera um modifier
`neoforge:add_spawns` em
`data/<addon-id>/neoforge/biome_modifier/<id>.json`, que o Starling aplica ao
carregar o mundo.

```toml
id = "zumbi_no_deserto"
mob = "zumbi_esmeralda" # id local; também aceita um id completo
biomes = ["minecraft:desert", "#minecraft:is_badlands"]
weight = 80
min_count = 1
max_count = 3
```

`id` é opcional e, se omitido, usa o nome do arquivo. `mob` pode ser o id local
de um mob definido em `behavior/mobs/` ou um id completo `namespace:caminho`;
entidades StarlingNative inexistentes são recusadas, enquanto referências externas
são verificadas pelo Starling. `biomes` aceita um id de bioma, uma tag iniciada
por `#`, ou uma lista não vazia desses valores. `weight`, `min_count` e
`max_count` são obrigatórios e inteiros positivos; `min_count` não pode exceder
`max_count`. Para adicionar várias entidades na mesma regra, use
`operation = "add_spawns"` e uma ou mais tabelas `[[spawners]]`, cada qual com
`mob`, `weight`, `min_count` e `max_count`. A forma simples acima continua
aceita como atalho para uma entrada.

`biomes` também aceita seletores TOML inline, por exemplo
`biomes = { type = "neoforge:any" }` ou
`biomes = { type = "neoforge:or", values = ["minecraft:desert", "#minecraft:is_forest"] }`.
As operações `remove_spawns` e `remove_spawn_costs` recebem `entity_types` como
id, tag, lista ou seletor. `add_spawn_costs` recebe `entity_types`,
`energy_budget` e `charge` numéricos não negativos.

Cada arquivo cria um modifier independente. Regras de spawn não criam
entidades: o mob ainda precisa estar declarado e registrado pelo addon ou por
outro mod.
