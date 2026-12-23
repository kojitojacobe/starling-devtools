<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Gatilhos de função

Cada `[[trigger]]` de `behavior/func/<nome>.toml` diz quando o `run(jogador, ...)`
da função roda. Uma função pode ter vários gatilhos.

| `type` | Quando a função roda |
| --- | --- |
| `command` | um comando: `command`, `permission` (0 a 4) e `args` opcionais |
| `use_item` | clique direito com o item `item` na mão |
| `timer` | para cada jogador online, a cada `every` ticks (`chance` opcional, 0 a 1) |
| `key` | aperta a tecla `key` (letra, número ou f1 a f12); `name` é o nome em Opções > Controles |
| `call` | só por `call("nome", jogador)` de outros scripts (documenta a intenção) |

## O que acontece com o jogador

O `jogador` é quem passou pelo evento.

| `type` | Quando o jogador |
| --- | --- |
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
| `bucket_empty` | despeja um balde (água, lava, neve fofa, peixe); só para quem entrou num servidor |
| `ignite_creeper` | acende um creeper com isqueiro ou bola de fogo |
| `place_hanging` | pendura uma moldura, quadro ou nó de laço; só para quem entrou num servidor |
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

## O que acontece com o jogador, com dados

Rodam um tick (0,05 s) depois do acontecimento. Onde a tabela diz `id` e `valor`, leia com
`jogador:event_id()` e `jogador:event_value()`; `jogador:event_pos()` é o lugar.

| `type` | Quando o jogador |
| --- | --- |
| `attack` | bate numa entidade (id: o tipo dela) |
| `interact_entity` | clica com o botão direito numa entidade (id: o tipo dela) |
| `critical` | acerta um golpe crítico (id: o tipo do alvo; valor: multiplicador do dano) |
| `sweep` | acerta um golpe em área com a espada (id: o tipo do alvo) |
| `hit_block` | clica com o botão esquerdo num bloco (id: o bloco) |
| `use_block` | clica com o botão direito num bloco, ou toca nele (id: o bloco) |
| `break_block` | termina de quebrar um bloco (id: o bloco) |
| `place_block` | coloca um bloco (id: o bloco) |
| `shoot` | atira com o arco ou a besta (id: a arma; valor: carga em ticks) |
| `bucket_fill` | enche um balde vazio |
| `bonemeal` | usa farinha de osso (id: o bloco) |
| `trample` | estraga uma terra arada ao cair nela (valor: distância da queda) |
| `smelt` | tira o item pronto da fornalha (id: o item; valor: quantidade) |
| `item_used_up` | gasta ou quebra o último item da mão (id: o item) |
| `use_start` | começa a segurar o uso de um item: comer, beber, arco, escudo (id: o item) |
| `use_release` | solta o uso de um item antes do fim (id: o item; valor: ticks que faltavam) |
| `consume` | termina de usar um item: comer, beber (id: o item) |
| `trade_done` | fecha uma troca com um aldeão (id: o item recebido; valor: quantidade) |
| `stop_spectating` | para de ver pelos olhos de um mob no modo espectador |
| `ender_pearl` | é teleportado por uma pérola do End (lugar: o destino) |
| `chorus_teleport` | come uma fruta do coro e vai ser teleportado (lugar: de onde saiu) |
| `use_portal` | atravessa um portal (id: nether_portal, end_portal ou end_gateway) |
| `death_respawn` | renasce depois de morrer |
| `end_return` | volta do End depois dos créditos |
| `bed_missing` | renasce, mas a cama ou a âncora não estava mais lá |
| `inventory_change` | tem alguma mudança no inventário |
| `stat` | ganha pontos numa estatística (id: a estatística; valor: quanto) |
| `see_entity` | tem uma entidade nova no alcance (id: o tipo dela) |
| `lose_entity` | tem uma entidade que saiu do alcance (id: o tipo dela) |
| `anvil_prepare` | põe itens na bigorna e ela calcula o resultado |
| `craft_prepare` | monta uma receita e o resultado aparece |
| `enchant_prepare` | põe um item na mesa de encantamentos e as opções aparecem (valor: custo da 3ª opção) |
| `run_command` | digita um comando qualquer (id: o comando, sem a barra) |
| `ring_bell` | toca um sino |
| `play_note` | toca um bloco musical (valor: a nota, 0 a 24) |
| `ignite_block` | acende fogo num bloco (id: a causa) |
| `cauldron` | muda o nível de um caldeirão (id: o motivo; valor: nível novo) |
| `mount` | monta num veículo ou animal (id: o tipo dele) |
| `dismount` | desce de um veículo ou animal (id: o tipo dele) |
| `projectile_hit` | acerta algo com um projétil (id: o tipo da entidade; "" se foi um bloco) |
| `heal` | recupera vida (valor: quanto) |
| `fall` | cai no chão (valor: distância da queda) |
| `jump` | pula |
| `hurt` | perde vida (id: o tipo do dano; valor: quanto) |
| `deal_damage` | fere alguém (id: o tipo da vítima; valor: quanto de vida tirou) |
| `shield_block` | bloqueia um golpe com o escudo (id: o tipo do dano; valor: dano bloqueado) |
| `totem` | é salvo por um Totem da Imortalidade (id: o item) |
| `death` | morre (id: o tipo do dano) |
| `equip` | troca um item das mãos ou da armadura (id: o item novo) |
| `effect_add` | recebe um efeito (id: o efeito; valor: nível, 1 = I) |
| `effect_end` | tem um efeito que acabou sozinho (id: o efeito; valor: nível) |

## Mudanças de estado do jogador

Comparados a cada tick; rodam uma vez, quando o estado muda.

| `type` | Quando o jogador |
| --- | --- |
| `sneak` | começa a agachar |
| `unsneak` | para de agachar |
| `sprint_stop` | para de correr |
| `fly_stop` | para de voar (criativo ou espectador) |
| `swim` | começa a nadar |
| `swim_stop` | para de nadar |
| `enter_water` | entra na água |
| `leave_water` | sai da água |
| `enter_lava` | entra na lava |
| `leave_lava` | sai da lava |
| `glide` | começa a planar com élitros |
| `glide_stop` | para de planar |
| `catch_fire` | começa a pegar fogo |
| `extinguish` | para de pegar fogo |
| `climb` | começa a subir uma escada ou trepadeira |
| `land` | encosta no chão depois de estar no ar |
| `raise_shield` | levanta o escudo |
| `low_health` | fica com 3 corações ou menos |
| `full_health` | fica com a vida cheia |
| `hungry` | fica com 3 coxinhas de fome ou menos |
| `rained_on` | começa a tomar chuva |
| `day_start` | vê o dia começar |
| `night_start` | vê a noite começar |
| `biome_change` | entra em outro bioma (id: o bioma) |
| `chunk_change` | passa para outro chunk (id: x,z do chunk) |

## Coisas do mundo

O `jogador` é o que está **mais perto** do lugar (`jogador:event_pos()`), a qualquer distância.
Sem ninguém conectado naquela dimensão, a função não roda.

| `type` | Quando |
| --- | --- |
| `block_burn` | o fogo consome um bloco |
| `leaves_decay` | uma folha cai sozinha |
| `block_fade` | um bloco derrete ou um coral morre (id: o bloco de antes) |
| `block_form` | o frio forma gelo ou neve (id: o bloco novo) |
| `tree_grow` | uma muda ou um cogumelo vira árvore (id: a árvore) |
| `crop_grow` | uma plantação cresce (id: o bloco) |
| `sponge` | uma esponja puxa água |
| `piston` | um pistão empurra ou puxa (valor: quantos blocos) |
| `hopper_pickup` | um funil pega um item do chão (id: o item; valor: quantidade) |
| `portal_light` | um portal do Nether é aceso |
| `anvil_damage` | uma bigorna se desgasta (id: o bloco novo; ar se ela quebrou) |
| `beacon_on` | um sinalizador liga |
| `beacon_off` | um sinalizador desliga |
| `campfire_start` | algo é posto para assar na fogueira (id: o item) |
| `block_cook` | a fogueira termina de assar (id: o resultado) |
| `furnace_start` | uma fornalha começa a assar um item (id: o item) |
| `furnace_smelt` | uma fornalha termina um item (id: o resultado) |
| `brewing_start` | um suporte de poções começa a preparar (id: o ingrediente) |
| `compost` | algo é posto na composteira (id: o item) |
| `crafter_craft` | um fabricador automático fabrica (id: a receita) |
| `dispense_armor` | um ejetor veste alguém (id: o item) |
| `dispenser_shear` | um ejetor tosquia um mob (id: o tipo do mob) |
| `creeper_charged` | um raio carrega um creeper |
| `crystal_destroyed` | um cristal da luta do dragão é destruído |
| `mob_break_door` | um mob quebra uma porta (id: o tipo do mob) |
| `mob_change_block` | um mob muda um bloco: enderman, ovelha, devastador (id: o tipo do mob) |
| `exp_bottle` | um frasco de experiência quebra (valor: experiência) |
| `explosion` | uma explosão vai acontecer (valor: raio) |
| `firework` | um foguete estoura (valor: quantas explosões) |
| `item_despawn` | um item no chão some por tempo (id: o item) |
| `potion_splash` | uma poção arremessada quebra (id: o item) |
| `raid_wave` | uma onda de invasão aparece (valor: número da onda) |
| `raid_start` | uma invasão começa |
| `raid_victory` | os jogadores vencem uma invasão |
| `raid_loss` | os jogadores perdem uma invasão |
| `sculk_bloom` | um catalisador de sculk espalha sculk |
| `target_hit` | um projétil acerta um bloco alvo (valor: força do sinal, 0 a 15) |
| `vault_state` | um cofre das câmaras muda de estado (id: o estado) |
| `vehicle_create` | um barco ou carrinho é colocado (id: o tipo) |
| `vehicle_destroy` | um barco ou carrinho é destruído (id: o tipo) |
| `wind_burst` | uma carga de vento estoura |
| `mob_convert` | um mob vira outro (id: o tipo novo) |
| `chunk_generate` | um pedaço novo do mundo é gerado (lugar: o meio dele) |

## Coisas do mundo inteiro

A função roda uma vez para **cada jogador**.

| `type` | Quando |
| --- | --- |
| `dragon_respawn` | o ritual para reviver o dragão começa |
| `weather_change` | o tempo é mudado por comando ou mod (id: clear, rain ou thunder); o tempo natural não conta |
| `time_skip` | a hora é mudada por comando ou mod (id: a causa; valor: a hora nova) |
| `night_skip` | os jogadores dormem e a noite é pulada |
| `difficulty_change` | a dificuldade muda (id: a nova) |
| `game_rule_change` | uma regra do jogo muda (id: a regra; valor: o novo; 1 = ligada) |
| `spawn_change` | o ponto de nascimento do mundo muda |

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
