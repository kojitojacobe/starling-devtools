---
name: padrao-lua-starmod
description: "Use ao escrever ou revisar scripts Lua de starmod (behavior/scripts/**/*.lua do StarlingNative): padrões de código, desempenho no on_tick, tipos do Unbreakable, nomes e dados salvos."
---

# Padrão de código: scripts Lua de starmod

Referência da linguagem: `StarlingNative/docs/03-scripts/`. Métodos e eventos:
`StarlingNative/docs/04-referencia/` (gerada; é a lista completa).

## Escolha da linguagem
- Mod pequeno (um item, uma função): `lua = "5.4"` serve.
- Mod com mais de um script, classes de estado ou mais de uma pessoa mexendo:
  `lua = "5.4-unbreakable"` no `starconfig.toml` (tipos obrigatórios; skill `starmod-unbreakable`).

## Nomes
- Variáveis e funções em `snake_case`; constantes do topo em `MAIUSCULAS`
  (`local RAIO: number = 8`); classes em `PascalCase` (`class Mago`).
- O nome do arquivo é o id do mob/item/bloco/função: `snake_case`, sem acento.
- Nomes que o jogador vê vão no lang (`assets/lang/en_us.json`, `pt_br.json`), não em `:set_name`
  (que liga a etiqueta visível sobre a cabeça).

## Desempenho
- `on_tick` roda 20 vezes por segundo por mob: o caro (`:nearby`, `:looking_at_entity`, laços)
  fica atrás de `mob:cooldown("nome", ticks)`.
- Raios pequenos em `:nearby`/`:nearest` (8 a 16). Nada de laço sobre centenas de blocos por tick.
- Laço com mais de 100000 voltas num tick é cortado com aviso: é sinal de erro de lógica.

## Estado
- Estado por mob/jogador entre ticks: `vars = { ... }` (zera ao sair do mundo).
- O que precisa ficar no save: `:world_number`, `:entity_number`, `:block_number`,
  `:player_text`, dados do item (`:set_item_number`). Ao quebrar um bloco com dados,
  `:clear_block_data(ponto)` no `on_break`.
- Eventos sem mundo (`on_hurt`, `on_attack`, `on_heal`, `on_fall`, `on_target`) só leem e mudam
  `vars`; a ação vai para o `on_tick`.

## Estilo
- Ids sempre escritos direto entre aspas (`"minecraft:flame"`): partículas e efeitos precisam ser
  conhecidos na compilação.
- Uma função auxiliar por ideia; eventos curtos chamando funções com nome claro.
- Comentário no topo do script dizendo o que o mob/item faz; comentário em linha só para regra
  não óbvia.
- Valores que o jogador pode querer mudar vão para `behavior/conf/config.toml` e são lidos com
  `config("grupo.nome")`, não números soltos no meio do código.

## Conferir
Empacote com `python3 StarlingNative/ferramentas/empacotar_starmod.py <pasta>`: o compilador
recusa erro de tipo, método inexistente e argumento errado com `arquivo:linha:coluna`.
