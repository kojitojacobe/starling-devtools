# Sons

## Sons próprios

Cada arquivo `.ogg` de `assets/sounds/` vira um evento de som com o caminho dele, trocando `/`
por `.`:

| Arquivo | Evento de som |
| --- | --- |
| `assets/sounds/grito.ogg` | `"<mod>:grito"` |
| `assets/sounds/tbo/grito.ogg` | `"<mod>:tbo.grito"` |

O jogo só toca **Ogg Vorbis**, como o Minecraft. Se o seu som é `.mp3` ou `.wav`, abra no Audacity e exporte
como Ogg Vorbis: trocar só o nome do arquivo não funciona, e o compilador recusa. Sons para tocar num ponto do mundo (passos, blocos,
mobs) devem ser **mono**: em estéreo o jogo não calcula de onde o som vem, e o compilador avisa.

## Tocar um som

```lua
mob:play_sound("meumod:tbo.grito")                    -- na posição da entidade
mob:play_sound("minecraft:entity.zombie.ambient", 2, 0.8)   -- volume 2, tom mais grave
jogador:play_sound_at(ponto, "minecraft:block.note_block.bell", 1, 1.5)   -- num ponto do mundo
```

O volume (padrão 1) também decide de que distância se ouve: 1 alcança cerca de 16 blocos. O tom
vai de 0.5 (grave) a 2 (agudo). Os sons do jogo usam os nomes do Minecraft
(`minecraft:entity.creeper.primed`, `minecraft:block.wood.break`...).

## Sons próprios num bloco

Em `behavior/blocks/<nome>.toml`, `sounds` também aceita uma tabela:

```toml
sounds = { like = "minecraft:iron_chain", break = "moedas_quebra", step = "moedas_pisa" }
```

`like` é o bloco do Minecraft que dá os sons que você não trocar, o volume e o tom. Dá para trocar
`break` (quebrar), `step` (pisar), `place` (pôr), `fall` (cair em cima) e `hit` (o sniffer cavando).
Um nome sem `:` é um som do seu mod. O barulho de bater enquanto se quebra o bloco é sempre o de `like`.

## Subtítulos e variações

Para subtítulos, variações sorteadas ou nomes próprios, ponha um `assets/sounds.json` no
formato vanilla:

```json
{
  "entity.tbo.spawn": {
    "subtitle": "subtitles.meumod.tbo_spawn",
    "sounds": [
      { "name": "meumod:tbo_spawn_1" },
      { "name": "meumod:tbo_spawn_2", "volume": 0.8, "pitch": 1.2 }
    ]
  }
}
```

A cada vez que `"meumod:entity.tbo.spawn"` toca, o jogo sorteia um dos arquivos. O compilador
confere se cada `meumod:arquivo` existe em `assets/sounds/`. O texto do subtítulo vai no
`assets/lang/` com a chave do `subtitle`.
