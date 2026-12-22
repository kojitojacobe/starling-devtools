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
| `stop_digging` | para de quebrar um bloco antes de ele quebrar |
| `creative_item` | pega ou põe um item pelo inventário do criativo |
| `grindstone` | pega o resultado do rebolo (tira encantamentos) |
| `advancement_step` | cumpre um critério de um avanço (um passo, não o avanço inteiro) |
| `swing` | golpeia com a mão (balança a arma), acertando ou não |
| `beacon` | escolhe os efeitos de um sinalizador |
| `item_cooldown` | um item entra em recarga (pérola do End, escudo, item com `:cooldown()`) |
| `lectern_page` | vira a página do livro de um atril |
| `loom` | escolhe um padrão no tear |
| `map` | preenche um mapa vazio |
| `open_sign` | abre uma placa para escrever |
| `pick_block` | pega um bloco ou mob com o botão do meio (escolher bloco) |
| `recipe_book` | clica numa receita do livro de receitas |
| `spectate` | passa a ver pelos olhos de um mob no modo espectador |
| `stonecutter` | escolhe uma receita no cortador de pedra |
| `lectern_take` | tira o livro de um atril |
| `end_gateway` | vai passar por um portal de passagem do End |
| `age_lock` | trava ou destrava o crescimento de um filhote com um dente-de-leão dourado |
| `level_down` | perde níveis de experiência (encantar, bigorna, comando) |
| `siege` | um cerco de zumbis começa perto de uma vila onde ele está |
| `kill` | mata um mob ou outro jogador (quem leva o crédito pela morte) |
| `armor_hurt` | a armadura que ele veste vai perder durabilidade com um golpe |
| `feed` | alimenta um animal e ele entra no modo de procriar |
| `breed` | faz dois animais terem um filhote (antes de o filhote aparecer) |
| `food_change` | a barra de fome vai mudar (comer, ficar com fome, `:set_food`) |
| `close_container` | fecha um menu com itens (baú, fornalha, bancada...) |
| `tnt` | acende uma TNT (isqueiro, bola de fogo ou flecha com fogo) |
| `lightning` | faz cair um raio com um tridente com Canalização |
| `break_hanging` | quebra uma moldura ou um quadro |
| `world_loaded` | termina de carregar o mundo depois de entrar, renascer ou mudar de dimensão |
| `call` | só por `call("nome", jogador)` de outros scripts (documenta a intenção) |

Eventos do jogador (`sleep`, `wake`, `join`, `leave`, `respawn`, `dimension`, `craft`, `level_up`, `advancement`, `toss`, `chat`, `enchant`, `brew`, `smith`, `anvil`, `shear`, `gamemode`, `teleport`, `sprint`, `fly`, `elytra_boost`, `riptide`, `egg`, `bucket_mob`, `open_container`, `pickup_xp`, `set_spawn`, `swap_hands`, `name_entity`, `recipe_unlock`, `mend`, `bed_enter`, `deep_sleep`, `fish`, `sign_book`, `pickup_item`, `pickup_arrow`, `bucket_empty`, `ignite_creeper`, `place_hanging`, `sign_edit`, `trade`, `shield_disabled`, `hotbar`, `xp_gain`, `armor_stand`, `unleash`, `lectern_book`, `item_frame`, `flower_pot`, `bow_draw`, `stop_digging`, `creative_item`, `grindstone`, `advancement_step`, `swing`, `beacon`, `item_cooldown`, `lectern_page`, `loom`, `map`, `open_sign`, `pick_block`, `recipe_book`, `spectate`, `stonecutter`, `lectern_take`, `end_gateway`, `age_lock`, `level_down`, `siege`, `kill`, `armor_hurt`, `feed`, `breed`, `food_change`, `close_container`, `tnt`, `lightning`, `break_hanging`, `world_loaded`): o `jogador` é quem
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
