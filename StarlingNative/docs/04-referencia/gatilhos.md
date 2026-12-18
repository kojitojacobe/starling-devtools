<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Gatilhos de função

Cada `[[trigger]]` de `behavior/func/<nome>.toml` diz quando o `run(jogador, ...)`
da função roda. Uma função pode ter vários gatilhos.

| `type` | Quando a função roda |
| --- | --- |
| `command` | um comando: `command`, `permission` (0 a 4) e `args` opcionais |
| `use_item` | clique direito com o item `item` na mão |
| `timer` | para cada jogador online, a cada `every` ticks (`chance` opcional, 0 a 1) |
| `sleep` | deita na cama |
| `wake` | sai da cama |
| `join` | entra no mundo/servidor |
| `leave` | sai do mundo/servidor |
| `respawn` | renasce (depois de morrer ou de voltar do End) |
| `dimension` | muda de dimensão (portal, /tp) |
| `craft` | pega o resultado de uma receita na mesa de trabalho ou no inventário |
| `level_up` | sobe de nível de experiência |
| `advancement` | completa um avanço (conquista) |
| `toss` | joga um item fora (tecla de soltar ou arrastando para fora do inventário) |
| `chat` | manda uma mensagem no chat |
| `enchant` | encanta um item na mesa de encantamentos |
| `brew` | tira uma poção pronta do suporte de poções |
| `smith` | pega o resultado da mesa de ferraria |
| `anvil` | pega o resultado da bigorna (renomear, consertar, encantar) |
| `shear` | tosquia um mob (ovelha, vaca-cogumelo, golem de neve...) |
| `gamemode` | vai mudar de modo de jogo (`:gamemode()` ainda mostra o antigo) |
| `teleport` | é teleportado por `/tp` ou `/teleport` |
| `sprint` | começa a correr |
| `fly` | começa a voar (criativo ou espectador) |
| `elytra_boost` | usa um foguete enquanto plana com élitros |
| `riptide` | se lança com um tridente com Correnteza |
| `egg` | joga um ovo |
| `bucket_mob` | pega um mob com o balde (peixe, axolote, girino) |
| `open_container` | abre um menu com itens (baú, fornalha, aldeão, bancada...) |
| `pickup_xp` | toca numa orbe de experiência (antes de recebê-la) |
| `set_spawn` | vai mudar o ponto de renascimento (cama, âncora, `/spawnpoint`) |
| `swap_hands` | troca os itens das duas mãos |
| `name_entity` | dá nome a um mob com uma etiqueta |
| `recipe_unlock` | desbloqueia uma receita no livro de receitas |
| `mend` | o encantamento Remendo conserta um item com experiência |
| `bed_enter` | vai deitar numa cama (antes de `sleep`, que confere se dá para dormir) |
| `deep_sleep` | dorme 5 segundos seguidos (já conta para pular a noite) |
| `fish` | puxa a vara com um peixe fisgado (pega o que pescou) |
| `sign_book` | assina um livro |
| `pickup_item` | pega um item do chão |
| `pickup_arrow` | pega uma flecha do chão |
| `bucket_empty` | despeja um balde (água, lava, neve fofa, peixe) |
| `ignite_creeper` | acende um creeper com isqueiro ou bola de fogo |
| `place_hanging` | pendura uma moldura, quadro ou nó de laço |
| `sign_edit` | termina de escrever numa placa |
| `trade` | escolhe uma troca no menu do aldeão |
| `shield_disabled` | tem o escudo desativado por um golpe de machado |
| `hotbar` | troca de espaço na barra de itens |
| `xp_gain` | vai ganhar pontos de experiência |
| `armor_stand` | põe ou tira um item de um suporte de armadura |
| `unleash` | solta o laço de um mob |
| `lectern_book` | põe um livro num atril |
| `item_frame` | põe, gira, tira o item de uma moldura ou a quebra |
| `flower_pot` | planta algo num vaso de flor |
| `bow_draw` | começa a puxar o arco |
| `call` | só por `call("nome", jogador)` de outros scripts (documenta a intenção) |

Eventos do jogador (`sleep`, `wake`, `join`, `leave`, `respawn`, `dimension`, `craft`, `level_up`, `advancement`, `toss`, `chat`, `enchant`, `brew`, `smith`, `anvil`, `shear`, `gamemode`, `teleport`, `sprint`, `fly`, `elytra_boost`, `riptide`, `egg`, `bucket_mob`, `open_container`, `pickup_xp`, `set_spawn`, `swap_hands`, `name_entity`, `recipe_unlock`, `mend`, `bed_enter`, `deep_sleep`, `fish`, `sign_book`, `pickup_item`, `pickup_arrow`, `bucket_empty`, `ignite_creeper`, `place_hanging`, `sign_edit`, `trade`, `shield_disabled`, `hotbar`, `xp_gain`, `armor_stand`, `unleash`, `lectern_book`, `item_frame`, `flower_pot`, `bow_draw`): o `jogador` é quem
passou pelo evento.

## Argumentos de comando

| `type` do argumento | No Lua |
| --- | --- |
| `word` | texto |
| `string` | texto |
| `text` | texto |
| `integer` | número |
| `number` | número |
| `boolean` | booleano |

`text` pega o resto da linha e precisa ser o último argumento.
