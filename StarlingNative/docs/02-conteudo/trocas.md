# Trocas de aldeão

Cada `behavior/trades/<nome>.toml` põe trocas novas numa profissão:

```toml
# behavior/trades/armorer.toml
profession = "armorer"

[[trades]]
level = 1                                            # 1 (novato) a 5 (mestre)
wants = { item = "minecraft:emerald", count = 4 }    # o que o aldeão pede
gives = "ruby"                                       # o que ele dá

[[trades]]
level = 2
wants = { item = "minecraft:emerald", count = 20 }
also_wants = { item = "ruby", count = 3 }            # um segundo item, opcional
gives = "ruby_helmet"
max_uses = 3                                         # vezes até o aldeão repor
xp = 10                                              # experiência que o aldeão ganha
```

Um item escrito só com o nome (`"ruby"`) é do seu mod.

**As trocas são sorteadas.** O aldeão escolhe poucas (em geral 2) entre todas as do nível, e as suas
entram no sorteio com as do jogo: nem todo armeiro vai ter a sua. Aldeões que já tinham as trocas do
nível antes de o mod entrar não mudam. Para testar, ponha e quebre a bancada de trabalho perto de um
aldeão com quem você nunca trocou: ele sorteia de novo.

## Comerciante ambulante

Ele não tem níveis. No lugar de `level`, escolha a lista:

```toml
profession = "wandering_trader"

[[trades]]
pool = "uncommon"      # buying (o que ele compra), common ou uncommon (o que ele vende)
wants = { item = "minecraft:emerald", count = 6 }
gives = { item = "ruby", count = 2 }
```

Todas as chaves estão em [Trocas: todas as propriedades](../propriedades/15-trocas.md). O exemplo
[`exemplos/armadura_rubi`](../../exemplos/armadura_rubi/fonte/) tem trocas do armeiro e do
comerciante. Para uma loja que é sempre igual, use um [menu](menus.md).
