# Dados salvos

O que precisa ficar no save usa métodos próprios. Cada starmod tem os seus dados
(dois mods com a mesma chave não se misturam):

| Onde | Ler | Mudar | Guarda |
| --- | --- | --- | --- |
| no mundo (vale para todos) | `:world_number("chave")` | `:set_world_number`, `:add_world_number` | número inteiro |
| numa entidade (mob ou jogador) | `:entity_number("chave")` | `:set_entity_number`, `:add_entity_number` | número inteiro |
| num bloco | `:block_number(ponto, "chave")` | `:set_block_number`, `:add_block_number`, `:clear_block_data` | número inteiro |
| num jogador | `:player_text("chave")` | `:set_player_text` | texto (sobrevive à morte) |
| no item da mão | `:item_number`, `:item_data` | `:set_item_number`, `:set_item_data` | número ou texto |

```lua
function run(jogador)
  local n = jogador:add_world_number("visitas")      -- soma 1 e devolve o total
  jogador:tell("Visita número " .. tostring(n))
  if jogador:player_text("classe") == "" then
    jogador:set_player_text("classe", "mago")
  end
end
```

Os números do mundo e das entidades ficam no placar do jogo (como `/scoreboard`), nos
objetivos `sn.<id do mod>` (mundo), `sn.<id do mod>.<chave>` (entidades) e
`sn.<id do mod>#blocks` (blocos): por isso são inteiros (`2.6` vira `3`). Os números
de um bloco não somem quando ele quebra: chame `:clear_block_data(ponto)` no `on_break`. O que não existe lê `0` (número) ou `""` (texto).

## Dicas

- `vars` (em [A linguagem](../03-scripts/02-linguagem.md)) é para o que só importa enquanto o mob
  está carregado: é mais rápido e aceita entidades e `vec`. Os dados salvos são para o que
  precisa voltar depois de fechar o jogo.
- Use chaves curtas e fixas, escritas direto no script (`"visitas"`, `"classe"`). Cada chave
  de entidade vira um objetivo no placar do jogo.
- Para listas, guarde um número por posição (`"slot1"`, `"slot2"`...): listas e tabelas
  ainda não existem nos dados salvos ([O que ainda não existe](../03-scripts/08-limitacoes.md)).

Exemplo completo: [exemplos/dados_salvos](../../exemplos/dados_salvos/fonte/manifest.toml)
(visitas, o comando `/classe` e um Bloco Contador).
