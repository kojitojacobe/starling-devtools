# Scripts de efeito

`behavior/scripts/effects/<nome>.lua`, com o mesmo nome de um efeito de
`behavior/effects/<nome>.toml` (veja [../02-conteudo/efeitos-e-pocoes.md](../02-conteudo/efeitos-e-pocoes.md)).
O 1º parâmetro é quem tem o efeito.

| Evento | Quando |
| --- | --- |
| `on_added(alvo, nivel)` | o efeito começou (não roda ao renovar); `nivel` 1 = I |
| `on_tick(alvo, nivel)` | a cada tick enquanto dura |
| `on_removed(alvo)` | acabou, foi tirado (leite, `/effect clear`) ou o alvo morreu |

## O que acontece com quem tem o efeito

São mais 15 eventos. O 2º parâmetro é sempre o nível (1 = I).

| Evento | Quando | Devolva |
| --- | --- | --- |
| `on_hurt(alvo, nivel, dano, tipo)` | vai tomar dano | o novo dano (`0` = nenhum) |
| `on_attack(alvo, nivel, vitima, dano)` | vai ferir alguém | o novo dano (`0` = nenhum) |
| `on_heal(alvo, nivel, quanto)` | vai se curar | a nova cura (`0` = nenhuma) |
| `on_jump_power(alvo, nivel, forca)` | um mob vai pular | a nova força |
| `on_walk_speed(alvo, nivel, velocidade)` | a cada tick de um mob andando | a nova velocidade |
| `on_death(alvo, nivel, tipo)` | vai morrer | `false` = sobrevive com meio coração |
| `on_kill(alvo, nivel, vitima, tipo)` | matou alguém | — |
| `on_hit(alvo, nivel, vitima)` | um jogador bate numa entidade | `false` para impedir |
| `on_break(alvo, nivel, ponto, bloco)` | um jogador quebra um bloco | `false` para impedir |
| `on_projectile(alvo, nivel, tipo)` | um projétil vai acertar | `false` = atravessa |
| `on_lightning(alvo, nivel)` | um raio vai atingir | `false` = poupa |
| `on_mount(alvo, nivel, montaria)` | vai montar em algo | `false` para impedir |
| `on_effect_check(alvo, nivel, efeito)` | outro efeito vai entrar | `false` = imune a ele |
| `on_cleanse(alvo, nivel)` | vai ser tirado antes da hora (leite) | `false` = o efeito fica |
| `on_breathe(alvo, nivel, respira)` | a cada tick, se consegue respirar | `true` ou `false` |

```lua
-- casca: corta o dano pela metade e segura um golpe mortal; depois disso, quebra
function on_hurt(alvo, nivel, dano, tipo)
  return dano * 0.5
end

function on_death(alvo, nivel, tipo)
  alvo:remove_effect("meu_mod:casca")
  return false
end
```

- `on_hurt`, `on_attack`, `on_heal`, `on_jump_power` e `on_walk_speed` rodam sem acesso ao mundo:
  só contas, `vars` e `:cooldown()`.
- `on_jump_power` e `on_walk_speed` só mudam mobs. O pulo e a velocidade de um jogador são
  calculados no jogo dele: use `[[effect.modifiers]]` no TOML do efeito.
- Se `on_death` devolver sempre `false`, o alvo não morre enquanto o efeito durar.

## Limites

O acompanhamento (`on_tick`, `on_removed` e os eventos sem mundo) começa quando o efeito é
aplicado e não sobrevive a descarregar o chunk do alvo, sair do mundo ou reiniciar o
servidor; quem volta com o efeito ainda ativo fica sem `on_tick` até ganhar o efeito de
novo. Não aplique o mesmo efeito dentro do `on_added` dele (o jogo chamaria o
`on_added` de novo, sem fim).
