# Tipos de dano

`behavior/damage_types/<nome>.toml` declara o tipo `<mod>:<nome>`, para dar dano com uma
mensagem de morte própria e para mobs imunes a ele.

```toml
death_message = "%1$s foi fervido"                          # %1$s = quem morreu
death_message_player = "%1$s foi fervido fugindo de %2$s"   # opcional: %2$s = atacante
exhaustion = 0.8          # fome gasta (padrão 0.1)
scaling = "never"         # never | always | when_caused_by_living_non_player
effects = "burning"       # hurt | thorns | drowning | burning | poking | freezing (som ao levar)
```

| Chave | O que faz |
| --- | --- |
| `death_message` | a mensagem no chat quando alguém morre com esse dano |
| `death_message_player` | a mensagem quando havia um atacante (opcional) |
| `exhaustion` | quanto de fome o golpe gasta de quem leva |
| `scaling` | se o dano cresce com a dificuldade: `never` (nunca), `always` (sempre) ou só quando vem de um mob |
| `effects` | o som de quem leva o golpe |

## Usar o tipo

```lua
-- num script: dá 4 de dano do tipo "fervura"
alvo:hurt(4, "meumod:fervura")
```

O 3º argumento, opcional, diz quem causou o dano: `alvo:hurt(4, "meumod:fervura", mob)`. Ele aparece na mensagem de
morte e vira alvo de quem revida.

```toml
# num mob: imune a fervura e a fogo
immune = ["meumod:fervura", "minecraft:in_fire"]
```

As mensagens entram no `lang/en_us.json` gerado. Para outro idioma, use a chave
`death.attack.<mod>.<nome>` no seu `assets/lang/`.
