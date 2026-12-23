# Geração de mundo

Cada arquivo `behavior/worldgen/<id>.toml` faz um minério nascer sozinho no mundo. O bloco
precisa existir em [`behavior/blocks/`](blocos.md) (ou ser um bloco do jogo).

```toml title="behavior/worldgen/ruby.toml"
block = "ruby_ore"                      # o bloco que nasce na pedra
deepslate_block = "deepslate_ruby_ore"  # opcional: o que nasce na ardósia
biomes = "#minecraft:is_overworld"      # onde: todo o mundo normal
height = [-64, 16]                      # altura: do mais baixo ao mais alto
vein_size = 6                           # tamanho de cada veio
per_chunk = 4                           # quantos veios por chunk (16 x 16 blocos)
```

Sem `deepslate_block`, o mesmo bloco nasce na pedra e na ardósia.

> [!IMPORTANT]
> Só vale para partes do mundo **ainda não geradas**. Num mundo que já existe, ande até um lugar
> novo ou crie outro mundo.

## Quanto colocar

Para comparar: o veio de diamante pequeno do jogo tem tamanho 4, e o de carvão, 17. Veios de
tamanho 1 ou 2 quase não aparecem, porque o jogo arredonda o veio para menos de um bloco.
Enquanto testa, use `per_chunk = 40` para achar logo; depois diminua.

## No Nether e no End

Lá não há pedra comum. Diga com `replaces` qual bloco dá lugar ao minério:

```toml title="behavior/worldgen/ruby_nether.toml"
block = "ruby_ore"
replaces = "minecraft:netherrack"   # um bloco, uma tag com # ou uma lista
biomes = "#minecraft:is_nether"
height = [10, 117]
vein_size = 8
per_chunk = 6
```

No End, use `replaces = "minecraft:end_stone"` e `biomes = "#minecraft:is_end"`.

## O que ainda não dá

Árvores, plantas, estruturas e biomas próprios. Para pôr algo do jogo por script, use
`:place_feature` e `:place_structure`.

Todas as propriedades: [Geração de mundo](../propriedades/13-geracao-de-mundo.md). Exemplo completo:
`exemplos/minerio_rubi`.
