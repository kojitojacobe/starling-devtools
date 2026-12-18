# Scripts de efeito

`behavior/scripts/effects/<nome>.lua`, com o mesmo nome de um efeito de
`behavior/effects/<nome>.toml` (veja [../02-conteudo/efeitos-e-pocoes.md](../02-conteudo/efeitos-e-pocoes.md)).
O 1º parâmetro é quem tem o efeito.

| Evento | Quando |
| --- | --- |
| `on_added(alvo, nivel)` | o efeito começou (não roda ao renovar); `nivel` 1 = I |
| `on_tick(alvo, nivel)` | a cada tick enquanto dura |
| `on_removed(alvo)` | acabou, foi tirado (leite, `/effect clear`) ou o alvo morreu |

## Limites

O acompanhamento (`on_tick`/`on_removed`) começa quando o efeito é
aplicado e não sobrevive a descarregar o chunk do alvo, sair do mundo ou reiniciar o
servidor; quem volta com o efeito ainda ativo fica sem `on_tick` até ganhar o efeito de
novo. Não aplique o mesmo efeito dentro do `on_added` dele (o jogo chamaria o
`on_added` de novo, sem fim).
