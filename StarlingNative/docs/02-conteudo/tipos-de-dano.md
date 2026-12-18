# Tipos de dano

`behavior/damage_types/<nome>.toml` declara o tipo `<mod>:<nome>`, para
`alvo:hurt(dano, "<mod>:<nome>")` e `[entity].immune`.

```toml
[damage_type]
death_message = "%1$s foi fervido"                          # %1$s = quem morreu
death_message_player = "%1$s foi fervido fugindo de %2$s"   # opcional: %2$s = atacante
exhaustion = 0.8          # fome gasta (padrão 0.1)
scaling = "never"         # never | always | when_caused_by_living_non_player
effects = "burning"       # hurt | thorns | drowning | burning | poking | freezing (som ao levar)
```

As mensagens entram no `lang/en_us.json` gerado; para outro idioma, use a chave
`death.attack.<mod>.<nome>` no seu `assets/lang/`.
