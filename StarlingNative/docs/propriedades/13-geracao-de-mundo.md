# Geração de mundo: todas as propriedades

## Minério: `behavior/worldgen/<id>.toml`

```toml title="behavior/worldgen/carvao_fundo.toml"
id = "carvao_fundo"                     # id do minério
block = "minecraft:coal_ore"            # o bloco que nasce na pedra (um seu pode ser só "ruby_ore")
deepslate_block = "minecraft:deepslate_coal_ore"  # o que nasce na ardósia
biomes = "#minecraft:is_overworld"      # onde: biomas ou tags
height = [-64, 0]                       # altura: [mais baixo, mais alto]
vein_size = 12                          # tamanho de cada veio
per_chunk = 5                           # veios por chunk
```

```toml title="behavior/worldgen/ouro_do_nether.toml"
block = "minecraft:gold_block"
replaces = "minecraft:netherrack"       # o que dá lugar ao minério, no lugar da pedra
biomes = "#minecraft:is_nether"
height = [10, 117]
vein_size = 5
per_chunk = 2
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | id | o nome do arquivo |
| `block` | id de um bloco seu ou id completo | erro: é obrigatória |
| `deepslate_block` | id de um bloco seu ou id completo; não combina com `replaces` | o mesmo de `block` |
| `replaces` | bloco, tag com `#` ou lista deles | pedra e ardósia |
| `biomes` | bioma, tag, lista ou [seletor](07-receitas-e-spawn.md) | erro: é obrigatória |
| `height` | `[mais baixo, mais alto]`, inteiros de -2032 a 2031 | erro: é obrigatória |
| `vein_size` | inteiro de 1 a 64 | erro: é obrigatória |
| `per_chunk` | inteiro de 1 a 256 | erro: é obrigatória |
| `distribution` | `"even"` (por igual em `height`) ou `"middle"` (mais no meio, menos nas pontas) | `"even"` |
| `air_exposure` | de 0 a 1: a chance de um bloco do veio encostado no ar aparecer | `1` |

Mais em [Geração de mundo](../02-conteudo/geracao-de-mundo.md).
