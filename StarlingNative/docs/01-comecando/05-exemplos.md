# Exemplos

Exemplos em `exemplos/<nome>/`: a fonte editável em `fonte/` e, ao lado, o
`<nome>.star` e o `<nome>.smod`. Depois de mudar uma fonte, refaça com
`python3 exemplos/empacotar.py [nome]`.

| Pasta | O que mostra |
| --- | --- |
| `exemplos/ferramentas_esmeralda/` | Itens com dano/durabilidade e receitas (só conteúdo, sem código) |
| `exemplos/mob_zumbi/` | Mob com modelo e animações GeckoLib |
| `exemplos/zumbi_vida_infinita/` | `invulnerable = true` |
| `exemplos/zumbi_cacador_abelhas/` | Script Lua + `[ai]`: zumbi que caça abelhas |
| `exemplos/bloco_sorteio/` | Bloco com sorteio de drops (`[[drops]]`) e script de bloco (`on_break`, `on_use`, `:drop_at`, `:count_item`) |
| `exemplos/script_completo/` | Script que usa todos os recursos (regressão do tradutor) |
| `exemplos/vanilla_zumbi_forte/` | Mobs vanilla: atributos, drops add/replace, script; ovo colorido |
| `exemplos/script_eventos/` | Todos os eventos e os métodos de mundo, atributos e itens |
| `exemplos/itens_e_funcoes/` | Script de item, funções (comando, item, timer, call) e uma tela animada |
| `exemplos/mob_animado/` | Controles: estados, modos, easing, gatilhos tocados por script, osso da cabeça, som de keyframe |
| `projetos/boiled/starmod/` (fora da pasta de exemplos) | Port completo do Boiled One: dois mobs, controles, efeito, partícula, tipo de dano, telas, cama, spawn natural e `/boiled` |
| `exemplos/pocoes/` | Partícula própria, efeito Paralisia com ícone e script, poção, `/paralisar` com cor de partícula |
| `exemplos/opcoes/` | Opções do mod (`config.toml`), eventos do jogador (`join`, `respawn`, `dimension`), fome, XP, montaria e luz |
| `exemplos/dados_salvos/` | Dados que ficam no save: visitas no mundo e no jogador, classe do jogador (`/classe`), bloco que conta os cliques (`:add_block_number`, `:clear_block_data`), título na tela |
| `exemplos/lua_unbreakable/` | [Lua 5.4 Unbreakable](../03-scripts/09-lua-unbreakable.md): tipos obrigatórios, classes com `init` e métodos, classe guardada em `vars`, `on_hurt` tipado |

O jeito mais rápido de aprender um recurso é abrir a `fonte/` do exemplo que o usa.
