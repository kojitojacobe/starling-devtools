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

## O que cada gatilho conta

- `jogador:event_id()` e `jogador:event_value()` devolvem o que as colunas dizem; com `—`, vêm `""` e 0.
- `jogador:event_pos()` é onde aconteceu; se o gatilho não tem lugar, é a posição do jogador.
- Hook do Starling é o ponto do jogo que avisa o compilador. Os de "a cada tick" comparam o jogador
  de agora com o de antes. O caminho contrário está em [hooks-do-starling.md](hooks-do-starling.md).
- Acontecem muitas vezes por segundo, então o script precisa ser curto: `block_change`, `fluid_spread`, `inventory_change`, `look_away`, `mob_step`, `vehicle_move`, `wing_flap`.

## O que acontece com o jogador

O `jogador` é quem passou pelo evento.

| `type` | Quando o jogador | `event_id()` | `event_value()` | Hook do Starling |
| --- | --- | --- | --- | --- |
| `sleep` | deita na cama | — | — | `can_player_sleep` |
| `wake` | sai da cama | — | — | `player_bed_leave` |
| `join` | entra no mundo/servidor | — | — | `player_logged_in` |
| `leave` | sai do mundo/servidor | — | — | `player_logged_out` |
| `respawn` | renasce (depois de morrer ou de voltar do End) | — | — | `player_respawned` |
| `dimension` | muda de dimensão (portal, /tp) | — | — | `player_changed_dimension` |
| `craft` | pega o resultado de uma receita na mesa de trabalho ou no inventário | — | — | `item_crafted` |
| `level_up` | sobe de nível de experiência | — | — | `player_level_change` |
| `advancement` | completa um avanço (conquista) | — | — | `player_advancement_done` |
| `toss` | joga um item fora (tecla de soltar ou arrastando para fora do inventário) | — | — | `item_toss` |
| `chat` | manda uma mensagem no chat | — | — | `server_chat` |
| `enchant` | encanta um item na mesa de encantamentos | — | — | `player_enchant_item` |
| `brew` | tira uma poção pronta do suporte de poções | — | — | `player_brewed_potion` |
| `smith` | pega o resultado da mesa de ferraria | — | — | `player_item_smithed` |
| `anvil` | pega o resultado da bigorna (renomear, consertar, encantar) | — | — | `anvil_craft_post` |
| `shear` | tosquia um mob (ovelha, vaca-cogumelo, golem de neve...) | — | — | `player_shear_entity` |
| `gamemode` | vai mudar de modo de jogo (`:gamemode()` ainda mostra o antigo) | — | — | `player_game_mode_changed` |
| `teleport` | é teleportado por `/tp` ou `/teleport` | — | — | `player_teleported` |
| `sprint` | começa a correr | — | — | `player_sprint` |
| `fly` | começa a voar (criativo ou espectador) | — | — | `player_toggle_flight` |
| `elytra_boost` | usa um foguete enquanto plana com élitros | — | — | `player_elytra_boost` |
| `riptide` | se lança com um tridente com Correnteza | — | — | `player_riptide` |
| `egg` | joga um ovo | — | — | `player_egg_throw` |
| `bucket_mob` | pega um mob com o balde (peixe, axolote, girino) | — | — | `player_bucket_entity` |
| `open_container` | abre um menu com itens (baú, fornalha, aldeão, bancada...) | — | — | `player_container_open` |
| `pickup_xp` | toca numa orbe de experiência (antes de recebê-la) | — | — | `pickup_xp` |
| `set_spawn` | vai mudar o ponto de renascimento (cama, âncora, `/spawnpoint`) | — | — | `player_set_spawn` |
| `swap_hands` | troca os itens das duas mãos | — | — | `player_swap_hands` |
| `name_entity` | dá nome a um mob com uma etiqueta | — | — | `player_name_entity` |
| `recipe_unlock` | desbloqueia uma receita no livro de receitas | — | — | `player_recipe_discovered` |
| `mend` | o encantamento Remendo conserta um item com experiência | — | — | `player_item_mend` |
| `bed_enter` | vai deitar numa cama (antes de `sleep`, que confere se dá para dormir) | — | — | `player_bed_enter` |
| `deep_sleep` | dorme 5 segundos seguidos (já conta para pular a noite) | — | — | `player_deep_sleep` |
| `fish` | puxa a vara com um peixe fisgado (pega o que pescou) | — | — | `player_fish` |
| `sign_book` | assina um livro | — | — | `player_edit_book` |
| `pickup_item` | pega um item do chão | — | — | `item_picked_up_post` |
| `pickup_arrow` | pega uma flecha do chão | — | — | `player_pickup_arrow` |
| `bucket_empty` | despeja um balde (água, lava, neve fofa, peixe); só para quem entrou num servidor | — | — | `bucket_empty` |
| `ignite_creeper` | acende um creeper com isqueiro ou bola de fogo | — | — | `creeper_ignite` |
| `place_hanging` | pendura uma moldura, quadro ou nó de laço; só para quem entrou num servidor | — | — | `hanging_place` |
| `sign_edit` | termina de escrever numa placa | — | — | `sign_changed` |
| `trade` | escolhe uma troca no menu do aldeão | — | — | `trade_select` |
| `shield_disabled` | tem o escudo desativado por um golpe de machado | — | — | `player_shield_disable` |
| `hotbar` | troca de espaço na barra de itens | — | — | `player_switch_hotbar_slot_post` |
| `xp_gain` | vai ganhar pontos de experiência | — | — | `player_xp_change` |
| `armor_stand` | põe ou tira um item de um suporte de armadura | — | — | `armor_stand_manipulate` |
| `unleash` | solta o laço de um mob | — | — | `player_unleash_entity` |
| `lectern_book` | põe um livro num atril | — | — | `player_insert_lectern_book` |
| `item_frame` | põe, gira, tira o item de uma moldura ou a quebra | — | — | `player_item_frame_change` |
| `flower_pot` | planta algo num vaso de flor | — | — | `player_flower_pot_manipulate` |
| `bow_draw` | começa a puxar o arco | — | — | `arrow_nock` |
| `stop_digging` | para de quebrar um bloco antes de ele quebrar | — | — | `block_damage_abort` |
| `creative_item` | pega ou põe um item pelo inventário do criativo | — | — | `creative_slot` |
| `grindstone` | pega o resultado do rebolo (tira encantamentos) | — | — | `grindstone_take` |
| `advancement_step` | cumpre um critério de um avanço (um passo, não o avanço inteiro) | — | — | `player_advancement_progress` |
| `swing` | golpeia com a mão (balança a arma), acertando ou não | — | — | `player_attack_cooldown_reset` |
| `beacon` | escolhe os efeitos de um sinalizador | — | — | `player_change_beacon_effect` |
| `item_cooldown` | um item entra em recarga (pérola do End, escudo, item com `:cooldown()`) | — | — | `player_item_cooldown` |
| `lectern_page` | vira a página do livro de um atril | — | — | `player_lectern_page_change` |
| `loom` | escolhe um padrão no tear | — | — | `player_loom_pattern_select` |
| `map` | preenche um mapa vazio | — | — | `player_map_filled` |
| `open_sign` | abre uma placa para escrever | — | — | `player_open_sign` |
| `pick_block` | pega um bloco ou mob com o botão do meio (escolher bloco) | — | — | `player_pick_item` |
| `recipe_book` | clica numa receita do livro de receitas | — | — | `player_recipe_book_click` |
| `spectate` | passa a ver pelos olhos de um mob no modo espectador | — | — | `player_start_spectating_entity` |
| `stonecutter` | escolhe uma receita no cortador de pedra | — | — | `player_stonecutter_recipe_select` |
| `lectern_take` | tira o livro de um atril | — | — | `player_take_lectern_book` |
| `end_gateway` | vai passar por um portal de passagem do End | — | — | `player_teleport_end_gateway` |
| `age_lock` | trava ou destrava o crescimento de um filhote com um dente-de-leão dourado | — | — | `player_toggle_entity_age_lock` |
| `level_down` | perde níveis de experiência (encantar, bigorna, comando) | — | — | `player_xp_level_change` |
| `siege` | um cerco de zumbis começa perto de uma vila onde ele está | — | — | `village_siege` |
| `kill` | mata um mob ou outro jogador (quem leva o crédito pela morte) | — | — | `living_death_post` |
| `armor_hurt` | a armadura que ele veste vai perder durabilidade com um golpe | — | — | `armor_hurt` |
| `feed` | alimenta um animal e ele entra no modo de procriar | — | — | `entity_enter_love_mode` |
| `breed` | faz dois animais terem um filhote (antes de o filhote aparecer) | — | — | `baby_entity_spawn` |
| `food_change` | a barra de fome vai mudar (comer, ficar com fome, `:set_food`) | — | — | `food_level_changed` |
| `close_container` | fecha um menu com itens (baú, fornalha, bancada...) | — | — | `player_container_close` |
| `tnt` | acende uma TNT (isqueiro, bola de fogo ou flecha com fogo) | — | — | `tnt_primed` |
| `lightning` | faz cair um raio com um tridente com Canalização | — | — | `lightning_strike` |
| `break_hanging` | quebra uma moldura ou um quadro | — | — | `hanging_break` |
| `world_loaded` | termina de carregar o mundo depois de entrar, renascer ou mudar de dimensão | — | — | `player_client_loaded_world` |

## O que acontece com o jogador, com dados

Rodam um tick (0,05 s) depois do acontecimento.

| `type` | Quando o jogador | `event_id()` | `event_value()` | Hook do Starling |
| --- | --- | --- | --- | --- |
| `attack` | bate numa entidade | o tipo dela | — | `attack_entity` |
| `interact_entity` | clica com o botão direito numa entidade | o tipo dela | — | `entity_interact_specific` |
| `critical` | acerta um golpe crítico | o tipo do alvo | multiplicador do dano | `critical_hit` |
| `sweep` | acerta um golpe em área com a espada | o tipo do alvo | — | `sweep_attack` |
| `hit_block` | clica com o botão esquerdo num bloco | o bloco | — | `left_click_block` |
| `use_block` | clica com o botão direito num bloco, ou toca nele | o bloco | — | `right_click_block` |
| `break_block` | termina de quebrar um bloco | o bloco | — | `player_destroyed_block` |
| `place_block` | coloca um bloco | o bloco | — | `entity_place` |
| `shoot` | atira com o arco ou a besta | a arma | carga em ticks | `arrow_loose` |
| `bucket_fill` | enche um balde vazio | — | — | `fill_bucket` |
| `bonemeal` | usa farinha de osso | o bloco | — | `bonemeal` |
| `trample` | estraga uma terra arada ao cair nela | o bloco | distância da queda | `farmland_trample` |
| `smelt` | tira o item pronto da fornalha | o item | quantidade | `item_smelted` |
| `item_used_up` | gasta ou quebra o último item da mão | o item | quantos havia | `player_destroy_item` |
| `use_start` | começa a segurar o uso de um item: comer, beber, arco, escudo | o item | a duração em ticks | `living_entity_use_item_start` |
| `use_release` | solta o uso de um item antes do fim | o item | ticks que faltavam | `living_entity_use_item_stop` |
| `consume` | termina de usar um item: comer, beber | o item | — | `living_entity_use_item_finish` |
| `trade_done` | fecha uma troca com um aldeão | o item recebido | quantidade | `trade_with_villager` |
| `stop_spectating` | para de ver pelos olhos de um mob no modo espectador | — | — | `player_stop_spectating_entity` |
| `ender_pearl` | é teleportado por uma pérola do End (lugar: o destino) | — | o dano | `ender_pearl_teleport` |
| `chorus_teleport` | come uma fruta do coro e vai ser teleportado (lugar: de onde saiu) | o item | — | `item_consumption_teleport` |
| `use_portal` | atravessa um portal | nether_portal, end_portal ou end_gateway | — | `entity_travel_to_dimension` |
| `death_respawn` | renasce depois de morrer | — | — | `player_clone` |
| `end_return` | volta do End depois dos créditos | — | — | `player_clone` |
| `bed_missing` | renasce, mas a cama ou a âncora não estava mais lá | — | — | `player_respawn_position` |
| `inventory_change` | tem alguma mudança no inventário | — | — | `player_inventory_changed` |
| `stat` | ganha pontos numa estatística | a estatística | quanto | `player_stat_award` |
| `see_entity` | tem uma entidade nova no alcance | o tipo dela | — | `player_start_tracking` |
| `lose_entity` | tem uma entidade que saiu do alcance | o tipo dela | — | `player_stop_tracking` |
| `anvil_prepare` | põe itens na bigorna e ela calcula o resultado | — | — | `anvil_update` |
| `craft_prepare` | monta uma receita e o resultado aparece | — | — | `prepare_item_craft` |
| `enchant_prepare` | põe um item na mesa de encantamentos e as opções aparecem | — | custo da 3ª opção | `prepare_item_enchant` |
| `run_command` | digita um comando qualquer | o comando, sem a barra | — | `player_command` |
| `ring_bell` | toca um sino | — | — | `bell_ring` |
| `play_note` | toca um bloco musical | — | a nota, 0 a 24 | `note_block_play` |
| `ignite_block` | acende fogo num bloco | a causa | — | `block_ignite` |
| `cauldron` | muda o nível de um caldeirão | o motivo | nível novo | `cauldron_level_changed` |
| `mount` | monta num veículo ou animal | o tipo dele | — | `entity_mount` |
| `dismount` | desce de um veículo ou animal | o tipo dele | — | `entity_mount` |
| `projectile_hit` | acerta algo com um projétil | o tipo da entidade; "" se foi um bloco | — | `projectile_impact` |
| `heal` | recupera vida | — | quanto | `living_heal` |
| `fall` | cai no chão | — | distância da queda | `living_fall` |
| `jump` | pula | — | — | `living_jump` |
| `hurt` | perde vida | o tipo do dano | quanto | `living_damage_post` |
| `deal_damage` | fere alguém | o tipo da vítima | quanto de vida tirou | `living_damage_post` |
| `shield_block` | bloqueia um golpe com o escudo | o tipo do dano | dano bloqueado | `living_shield_block` |
| `totem` | é salvo por um Totem da Imortalidade | o item | — | `living_use_totem` |
| `death` | morre | o tipo do dano | — | `living_death_post` |
| `equip` | troca um item das mãos ou da armadura | o item novo | — | `living_equipment_change` |
| `effect_add` | recebe um efeito | o efeito | nível, 1 = I | `mob_effect_added` |
| `effect_end` | tem um efeito que acabou sozinho | o efeito | nível | `mob_effect_expired` |
| `fall_damage` | se machuca ao cair | o dano | quanto | `living_damage_post` |
| `fire_damage` | se queima no fogo, na fogueira ou no magma | o dano | quanto | `living_damage_post` |
| `lava_damage` | se queima na lava | o dano | quanto | `living_damage_post` |
| `drown_damage` | leva dano por falta de ar | o dano | quanto | `living_damage_post` |
| `hunger_damage` | leva dano de fome | o dano | quanto | `living_damage_post` |
| `freeze_damage` | leva dano de frio | o dano | quanto | `living_damage_post` |
| `suffocate_damage` | sufoca dentro de um bloco ou apertado | o dano | quanto | `living_damage_post` |
| `magic_damage` | leva dano de magia, veneno ou Decomposição | o dano | quanto | `living_damage_post` |
| `explosion_damage` | leva dano de explosão | o dano | quanto | `living_damage_post` |
| `lightning_damage` | leva dano de um raio | o dano | quanto | `living_damage_post` |
| `plant_damage` | se fura num cacto ou arbusto de amoras | o dano | quanto | `living_damage_post` |
| `projectile_damage` | é atingido por um projétil | o dano | quanto | `living_damage_post` |
| `mob_damage` | apanha de um mob | o dano | quanto | `living_damage_post` |
| `pvp_damage` | apanha de outro jogador | o dano | quanto | `living_damage_post` |
| `death_fall` | morre de queda | o dano | — | `living_death_post` |
| `death_burn` | morre queimado | o dano | — | `living_death_post` |
| `death_drown` | morre afogado | o dano | — | `living_death_post` |
| `death_void` | morre no vazio | o dano | — | `living_death_post` |
| `death_mob` | é morto por um mob | o dano | — | `living_death_post` |
| `death_pvp` | é morto por outro jogador | o dano | — | `living_death_post` |
| `death_explosion` | morre numa explosão | o dano | — | `living_death_post` |
| `kill_player` | mata outro jogador | o dano | — | `living_death_post` |
| `kill_boss` | mata um chefe: dragão, Wither, Warden ou guardião ancião | o tipo | — | `living_death_post` |
| `attack_player` | bate em outro jogador | — | — | `attack_entity` |
| `attack_villager` | bate num aldeão | — | — | `attack_entity` |
| `break_ore` | quebra um minério | o bloco | — | `player_destroyed_block` |
| `break_log` | quebra um tronco de árvore | o bloco | — | `player_destroyed_block` |
| `break_leaves` | quebra folhas | o bloco | — | `player_destroyed_block` |
| `break_glass` | quebra um vidro | o bloco | — | `player_destroyed_block` |
| `break_spawner` | quebra um gerador de monstros | o bloco | — | `player_destroyed_block` |
| `break_chest` | quebra um baú | o bloco | — | `player_destroyed_block` |
| `ride_horse` | monta num cavalo, burro ou mula | o tipo | — | `entity_mount` |
| `ride_minecart` | entra num carrinho | o tipo | — | `entity_mount` |
| `ride_boat` | entra num barco ou jangada | o tipo | — | `entity_mount` |
| `touch_item` | encosta num item no chão, mesmo sem poder pegar; repete a cada tick | o item | — | `item_picked_up` |
| `bundle_select` | escolhe um item dentro da trouxa | — | a posição | `player_bundle_item_select` |
| `safe_fall` | cai no modo criativo, sem se machucar | — | blocos | `player_flyable_fall` |
| `phantom_check` | passa pelo sorteio dos phantoms, por estar sem dormir | — | — | `player_spawn_phantoms` |
| `settings_change` | muda idioma, distância de visão ou outra opção do jogo que o servidor vê | — | — | `client_information_updated` |
| `click_action` | toca num texto do chat ou botão com ação própria | a ação | — | `custom_click_action` |
| `permission_change` | vai ganhar ou perder permissão de comandos | — | 0 a 4 | `permissions_changed` |
| `vehicle_move` | anda de barco ou carrinho; repete a cada tick | o tipo | — | `vehicle_moved` |
| `pushed` | é empurrado pelo jogo, por golpe, explosão ou script | — | a força | `player_velocity` |
| `recipe_filter` | abre, fecha ou filtra o livro de receitas | — | 1 = só o que dá para fazer | `player_recipe_book_settings_change` |
| `grindstone_prepare` | põe algo no rebolo e o resultado aparece | — | — | `grindstone_place` |
| `section_change` | passa para outro cubo de 16 blocos, também para cima e para baixo | — | o andar | `entity_entering_section` |
| `vehicle_hit` | bate num barco ou carrinho | o tipo | o dano | `vehicle_damage` |
| `block_loot` | quebra um bloco que vai soltar itens | o bloco | experiência | `block_drops` |
| `horn` | toca o chifre de cabra | — | — | `vanilla_game_event` |
| `drink` | bebe algo | — | — | `vanilla_game_event` |
| `fluid_pickup` | tira um líquido do mundo | — | — | `vanilla_game_event` |
| `fluid_pour` | põe um líquido no mundo | — | — | `vanilla_game_event` |
| `spread_command` | é espalhado pelo comando /spreadplayers | — | — | `spread_players_teleport` |
| `fish_catch` | puxa a linha com algo no anzol | — | o desgaste da vara | `item_fished` |
| `pack_status` | responde ao pacote de texturas do servidor | — | 0 = carregou | `resource_pack_status` |
| `kill_monster` | mata um monstro | o tipo | — | `living_death_post` |
| `kill_animal` | mata um animal | o tipo | — | `living_death_post` |
| `kill_villager` | mata um aldeão | o tipo | — | `living_death_post` |
| `kill_golem` | mata um golem | o tipo | — | `living_death_post` |
| `drink_potion` | bebe uma poção | o item | — | `living_entity_use_item_finish` |
| `drink_milk` | bebe leite | o item | — | `living_entity_use_item_finish` |
| `eat_golden_apple` | come uma maçã dourada | o item | — | `living_entity_use_item_finish` |
| `eat_bad_food` | come algo que faz mal: carne podre, olho de aranha, frango cru | o item | — | `living_entity_use_item_finish` |
| `break_crop` | quebra uma plantação | o bloco | — | `player_destroyed_block` |
| `break_bed` | quebra uma cama | o bloco | — | `player_destroyed_block` |
| `break_sculk` | quebra um bloco de sculk | o bloco | — | `player_destroyed_block` |
| `break_obsidian` | quebra obsidiana | o bloco | — | `player_destroyed_block` |
| `break_stone` | quebra pedra, ardósia, netherrack ou pedra do End | o bloco | — | `player_destroyed_block` |
| `place_torch` | põe uma tocha | o bloco | — | `entity_place` |
| `place_bed` | põe uma cama | o bloco | — | `entity_place` |
| `place_tnt` | põe TNT | o bloco | — | `entity_place` |
| `place_chest` | põe um baú | o bloco | — | `entity_place` |
| `ride_pig` | monta num porco | o tipo da montaria | — | `entity_mount` |
| `ride_strider` | monta num strider | o tipo da montaria | — | `entity_mount` |
| `ride_camel` | monta num camelo | o tipo da montaria | — | `entity_mount` |
| `ride_happy_ghast` | monta num ghast feliz | o tipo da montaria | — | `entity_mount` |
| `chat_message` | escreve uma mensagem no chat | o texto escrito | — | `server_chat` |

## Mudanças de estado do jogador

Comparados a cada tick; rodam uma vez, quando o estado muda.

| `type` | Quando o jogador | `event_id()` | `event_value()` | Hook do Starling |
| --- | --- | --- | --- | --- |
| `sneak` | começa a agachar | — | — | a cada tick |
| `unsneak` | para de agachar | — | — | a cada tick |
| `sprint_stop` | para de correr | — | — | a cada tick |
| `fly_stop` | para de voar (criativo ou espectador) | — | — | a cada tick |
| `swim` | começa a nadar | — | — | a cada tick |
| `swim_stop` | para de nadar | — | — | a cada tick |
| `enter_water` | entra na água | — | — | a cada tick |
| `leave_water` | sai da água | — | — | a cada tick |
| `enter_lava` | entra na lava | — | — | a cada tick |
| `leave_lava` | sai da lava | — | — | a cada tick |
| `glide` | começa a planar com élitros | — | — | a cada tick |
| `glide_stop` | para de planar | — | — | a cada tick |
| `catch_fire` | começa a pegar fogo | — | — | a cada tick |
| `extinguish` | para de pegar fogo | — | — | a cada tick |
| `climb` | começa a subir uma escada ou trepadeira | — | — | a cada tick |
| `land` | encosta no chão depois de estar no ar | — | — | a cada tick |
| `raise_shield` | levanta o escudo | — | — | a cada tick |
| `low_health` | fica com 3 corações ou menos | — | — | a cada tick |
| `full_health` | fica com a vida cheia | — | — | a cada tick |
| `hungry` | fica com 3 coxinhas de fome ou menos | — | — | a cada tick |
| `rained_on` | começa a tomar chuva | — | — | a cada tick |
| `day_start` | vê o dia começar | — | — | a cada tick |
| `night_start` | vê a noite começar | — | — | a cada tick |
| `biome_change` | entra em outro bioma | o bioma | — | a cada tick |
| `chunk_change` | passa para outro chunk | x,z do chunk | — | a cada tick |
| `submerge` | afunda a cabeça na água | — | — | a cada tick |
| `surface` | tira a cabeça da água | — | — | a cada tick |
| `low_air` | fica com pouco ar | — | — | a cada tick |
| `no_air` | fica sem ar e começa a se afogar | — | — | a cada tick |
| `half_health` | fica com metade da vida ou menos | — | — | a cada tick |
| `one_heart` | fica com 1 coração ou menos | — | — | a cada tick |
| `well_fed` | fica com a fome cheia | — | — | a cada tick |
| `starving` | fica com a fome zerada | — | — | a cada tick |
| `leave_ground` | sai do chão, por pulo ou queda | — | — | a cada tick |
| `climb_stop` | para de subir ou descer uma escada ou trepadeira | — | — | a cada tick |
| `lower_shield` | abaixa o escudo | — | — | a cada tick |
| `rain_shelter` | para de tomar chuva | — | — | a cada tick |
| `walk_start` | começa a se mover | — | — | a cada tick |
| `walk_stop` | fica parado por meio segundo | — | — | a cada tick |
| `freeze` | congela de vez na neve fofa e começa a levar dano | — | — | a cada tick |
| `thaw` | descongela por completo | — | — | a cada tick |
| `turn_invisible` | fica invisível | — | — | a cada tick |
| `turn_visible` | deixa de estar invisível | — | — | a cada tick |
| `glow_start` | começa a brilhar com contorno | — | — | a cada tick |
| `glow_stop` | para de brilhar | — | — | a cada tick |
| `absorption_start` | ganha corações amarelos | — | — | a cada tick |
| `absorption_end` | perde os corações amarelos | — | — | a cada tick |
| `enter_darkness` | entra num lugar escuro (luz 3 ou menos) | — | — | a cada tick |
| `leave_darkness` | sai do escuro | — | — | a cada tick |
| `go_outside` | sai para o céu aberto | — | — | a cada tick |
| `go_inside` | fica embaixo de um teto | — | — | a cada tick |
| `rain_start` | vê a chuva começar no mundo, também a natural | — | — | a cada tick |
| `rain_stop` | vê a chuva parar no mundo | — | — | a cada tick |
| `thunder_start` | vê a tempestade começar | — | — | a cada tick |
| `thunder_stop` | vê a tempestade acabar | — | — | a cada tick |
| `noon` | vê o meio-dia chegar | — | — | a cada tick |
| `sunset` | vê o sol começar a se pôr | — | — | a cada tick |
| `midnight` | vê a meia-noite chegar | — | — | a cada tick |
| `sunrise` | vê o sol começar a nascer | — | — | a cada tick |
| `full_moon` | vê anoitecer com lua cheia | — | — | a cada tick |
| `new_moon` | vê anoitecer sem lua | — | — | a cada tick |
| `enter_village` | entra numa vila | — | — | a cada tick |
| `leave_village` | sai de uma vila | — | — | a cada tick |
| `enter_raid` | entra na área de uma invasão | — | — | a cada tick |
| `leave_raid` | sai da área de uma invasão ou ela termina | — | — | a cada tick |
| `enter_nether` | chega ao Nether | — | — | a cada tick |
| `leave_nether` | sai do Nether | — | — | a cada tick |
| `enter_end` | chega ao End | — | — | a cada tick |
| `leave_end` | sai do End | — | — | a cada tick |
| `enter_deep` | desce abaixo da altura 0 | — | — | a cada tick |
| `leave_deep` | sobe acima da altura 0 | — | — | a cada tick |
| `high_place` | passa da altura 200 | — | — | a cada tick |
| `fall_void` | cai no vazio, abaixo do fundo do mundo | — | — | a cada tick |
| `long_fall` | está caindo há 10 blocos ou mais | — | — | a cada tick |
| `hands_empty` | fica com as duas mãos vazias | — | — | a cada tick |
| `tool_worn` | fica com 10% ou menos da durabilidade do item da mão | — | — | a cada tick |
| `inventory_full` | fica sem espaço vazio no inventário | — | — | a cada tick |
| `inventory_space` | volta a ter espaço no inventário cheio | — | — | a cada tick |
| `armor_full` | fica com as 4 peças de armadura | — | — | a cada tick |
| `armor_none` | tira a última peça de armadura | — | — | a cada tick |
| `player_near` | chega a 16 blocos de outro jogador | — | — | a cada tick |
| `player_far` | fica sem outro jogador a 16 blocos | — | — | a cada tick |
| `monster_near` | fica com um monstro a 12 blocos | — | — | a cada tick |
| `monster_gone` | fica sem monstros a 12 blocos | — | — | a cada tick |
| `targeted` | vira o alvo de um mob | — | — | a cada tick |
| `untargeted` | deixa de ser o alvo dos mobs | — | — | a cada tick |
| `effects_start` | ganha o primeiro efeito de poção | — | — | a cada tick |
| `effects_end` | fica sem nenhum efeito de poção | — | — | a cada tick |
| `enter_powder_snow` | entra na neve fofa | — | — | a cada tick |
| `enter_web` | entra numa teia | — | — | a cada tick |
| `leave_web` | sai de uma teia | — | — | a cada tick |
| `enter_portal` | pisa dentro de um portal do Nether | — | — | a cada tick |
| `leave_portal` | sai de dentro de um portal do Nether | — | — | a cada tick |
| `step_ice` | pisa no gelo | — | — | a cada tick |
| `step_magma` | pisa num bloco de magma | — | — | a cada tick |
| `step_soul_sand` | pisa na areia das almas | — | — | a cada tick |
| `step_slime` | pisa num bloco de slime | — | — | a cada tick |
| `look_mob` | passa a olhar para uma entidade a até 16 blocos | — | — | a cada tick |
| `look_away` | para de olhar para a entidade | — | — | a cada tick |
| `look_up` | olha para cima | — | — | a cada tick |
| `look_down` | olha para baixo | — | — | a cada tick |
| `held_change` | passa a segurar outro item | o item | — | a cada tick |
| `offhand_change` | muda o item da outra mão | o item | — | a cada tick |
| `helmet_change` | troca o capacete | o novo; ar se tirou | — | a cada tick |
| `chestplate_change` | troca o peitoral | o novo; ar se tirou | — | a cada tick |
| `leggings_change` | troca a calça | a nova; ar se tirou | — | a cada tick |
| `boots_change` | troca as botas | as novas; ar se tirou | — | a cada tick |
| `ground_change` | pisa em outro tipo de bloco | o bloco | — | a cada tick |
| `look_block` | olha para outro tipo de bloco a até 5 blocos | o bloco | — | a cada tick |
| `facing_change` | vira para outro lado | o lado | — | a cada tick |
| `pose_change` | muda de pose: em pé, agachado, nadando | a pose | — | a cada tick |
| `health_change` | ganha ou perde vida | — | a vida nova | a cada tick |
| `armor_change` | ganha ou perde pontos de armadura | — | os pontos | a cada tick |
| `max_health_change` | muda a vida máxima | — | a nova | a cada tick |
| `air_change` | ganha ou perde ar | — | o ar em ticks | a cada tick |
| `light_change` | passa para um lugar com outra luz | — | 0 a 15 | a cada tick |
| `altitude_change` | sobe ou desce um bloco | — | a altura | a cada tick |
| `hour_change` | vê passar uma hora do jogo | — | a hora, de 0 a 23 | a cada tick |
| `new_day` | vê começar outro dia do mundo | — | o número do dia | a cada tick |
| `enter_cold` | entra num bioma frio, onde neva | — | — | a cada tick |
| `enter_hot` | entra num bioma quente e seco, como o deserto | — | — | a cada tick |
| `border_near` | chega a 10 blocos da borda do mundo | — | — | a cada tick |
| `animal_near` | fica com um animal a 12 blocos | — | — | a cada tick |
| `no_saturation` | gasta a saturação: a partir daí a fome começa a cair | — | — | a cada tick |
| `xp_change` | ganha ou perde experiência | — | o total de pontos | a cada tick |
| `speed_change` | fica mais rápido ou mais lento | — | o atributo de velocidade | a cada tick |
| `poison_start` | é envenenado | — | — | a cada tick |
| `wither_start` | recebe Decomposição | — | — | a cada tick |
| `regeneration_start` | começa a se regenerar | — | — | a cada tick |
| `slowness_start` | fica lento por um efeito | — | — | a cada tick |
| `blindness_start` | fica cego | — | — | a cada tick |
| `darkness_start` | recebe a Escuridão do Warden | — | — | a cada tick |
| `nausea_start` | fica enjoado | — | — | a cada tick |
| `levitation_start` | começa a levitar | — | — | a cada tick |
| `strength_start` | ganha Força | — | — | a cada tick |
| `weakness_start` | fica fraco | — | — | a cada tick |
| `slow_falling_start` | ganha Queda Lenta | — | — | a cada tick |
| `fire_resistance_start` | fica resistente ao fogo | — | — | a cada tick |
| `bad_omen_start` | recebe o Mau Presságio | — | — | a cada tick |
| `village_hero_start` | vira herói da vila | — | — | a cada tick |
| `enter_ocean` | entra num oceano | — | — | a cada tick |
| `enter_forest` | entra numa floresta | — | — | a cada tick |
| `enter_jungle` | entra numa selva | — | — | a cada tick |
| `enter_swamp` | entra num pântano | — | — | a cada tick |
| `enter_deep_dark` | entra na Escuridão Profunda, onde vive o Warden | — | — | a cada tick |
| `step_grass` | pisa na grama | — | — | a cada tick |
| `step_sand` | pisa na areia | — | — | a cada tick |
| `step_snow` | pisa na neve | — | — | a cada tick |
| `step_honey` | pisa num bloco de mel | — | — | a cada tick |
| `hold_weapon` | passa a segurar uma arma | — | — | a cada tick |
| `hold_light` | passa a segurar uma tocha ou lanterna | — | — | a cada tick |
| `creeper_near` | fica com um creeper a 8 blocos | — | — | a cada tick |
| `villager_near` | fica com um aldeão a 12 blocos | — | — | a cada tick |
| `idle_start` | fica 30 segundos sem sair do lugar | — | — | a cada tick |
| `idle_stop` | volta a andar depois de 30 segundos parado | — | — | a cada tick |
| `haste_start` | ganha Pressa | — | — | a cada tick |
| `jump_boost_start` | ganha Supersalto | — | — | a cada tick |
| `hunger_start` | recebe o efeito Fome | — | — | a cada tick |
| `water_breathing_start` | passa a respirar na água | — | — | a cada tick |
| `night_vision_start` | ganha Visão Noturna | — | — | a cada tick |
| `mining_fatigue_start` | recebe Fadiga | — | — | a cada tick |
| `enter_river` | entra num rio | — | — | a cada tick |
| `enter_mountain` | chega ao topo de uma montanha | — | — | a cada tick |
| `enter_mushroom` | entra num campo de cogumelos | — | — | a cada tick |
| `enter_lush_cave` | entra numa caverna exuberante | — | — | a cada tick |
| `enter_cherry` | entra num bosque de cerejeiras | — | — | a cada tick |
| `enter_badlands` | entra nas terras áridas | — | — | a cada tick |
| `step_farmland` | pisa em terra arada | — | — | a cada tick |

## Coisas do mundo

O `jogador` é o que está **mais perto** do lugar (`jogador:event_pos()`), a qualquer distância.
Sem ninguém conectado naquela dimensão, a função não roda.

| `type` | Quando | `event_id()` | `event_value()` | Hook do Starling |
| --- | --- | --- | --- | --- |
| `block_burn` | o fogo consome um bloco | — | — | `block_burn` |
| `leaves_decay` | uma folha cai sozinha | — | — | `leaves_decay` |
| `block_fade` | um bloco derrete ou um coral morre | o bloco de antes | — | `block_fade` |
| `block_form` | o frio forma gelo ou neve | o bloco novo | — | `block_form` |
| `tree_grow` | uma muda ou um cogumelo vira árvore | a árvore | — | `block_grow_feature` |
| `crop_grow` | uma plantação cresce | o bloco | — | `crop_grow_post` |
| `sponge` | uma esponja puxa água | — | — | `sponge_absorb` |
| `piston` | um pistão empurra ou puxa | — | quantos blocos | `piston_post` |
| `hopper_pickup` | um funil pega um item do chão | o item | quantidade | `hopper_pickup_item` |
| `portal_light` | um portal do Nether é aceso | — | — | `portal_spawn` |
| `anvil_damage` | uma bigorna se desgasta | o bloco novo; ar se ela quebrou | — | `anvil_damaged` |
| `beacon_on` | um sinalizador liga | — | — | `beacon_state_change` |
| `beacon_off` | um sinalizador desliga | — | — | `beacon_state_change` |
| `campfire_start` | algo é posto para assar na fogueira | o item | — | `campfire_start` |
| `block_cook` | a fogueira termina de assar | o resultado | — | `block_cook` |
| `furnace_start` | uma fornalha começa a assar um item | o item | — | `furnace_start_smelt` |
| `furnace_smelt` | uma fornalha termina um item | o resultado | — | `furnace_smelt` |
| `brewing_start` | um suporte de poções começa a preparar | o ingrediente | — | `brewing_start` |
| `compost` | algo é posto na composteira | o item | — | `compost_item` |
| `crafter_craft` | um fabricador automático fabrica | a receita | — | `crafter_craft` |
| `dispense_armor` | um ejetor veste alguém | o item | — | `block_dispense_armor` |
| `dispenser_shear` | um ejetor tosquia um mob | o tipo do mob | — | `block_shear_entity` |
| `creeper_charged` | um raio carrega um creeper | — | — | `creeper_power` |
| `crystal_destroyed` | um cristal da luta do dragão é destruído | — | — | `end_crystal_destroyed` |
| `mob_break_door` | um mob quebra uma porta | o tipo do mob | — | `entity_break_door` |
| `mob_change_block` | um mob muda um bloco: enderman, ovelha, devastador | o tipo do mob | — | `entity_change_block` |
| `exp_bottle` | um frasco de experiência quebra | — | experiência | `exp_bottle` |
| `explosion` | uma explosão vai acontecer | — | raio | `explosion_prime` |
| `firework` | um foguete estoura | — | quantas explosões | `firework_explode` |
| `item_despawn` | um item no chão some por tempo | o item | — | `item_expire` |
| `potion_splash` | uma poção arremessada quebra | o item | — | `potion_splash` |
| `raid_wave` | uma onda de invasão aparece | — | número da onda | `raid_spawn_wave` |
| `raid_start` | uma invasão começa | — | — | `raid_state_change` |
| `raid_victory` | os jogadores vencem uma invasão | — | — | `raid_state_change` |
| `raid_loss` | os jogadores perdem uma invasão | — | — | `raid_state_change` |
| `sculk_bloom` | um catalisador de sculk espalha sculk | — | — | `sculk_bloom` |
| `target_hit` | um projétil acerta um bloco alvo | — | força do sinal, 0 a 15 | `target_hit` |
| `vault_state` | um cofre das câmaras muda de estado | o estado | — | `vault_change_state` |
| `vehicle_create` | um barco ou carrinho é colocado | o tipo | — | `vehicle_create` |
| `vehicle_destroy` | um barco ou carrinho é destruído | o tipo | — | `vehicle_destroy` |
| `wind_burst` | uma carga de vento estoura | — | — | `wind_burst` |
| `mob_convert` | um mob vira outro | o tipo novo | — | `living_conversion_post` |
| `chunk_generate` | um pedaço novo do mundo é gerado (lugar: o meio dele) | — | — | `chunk_load` |
| `tune_note` | afina um bloco musical | — | a nota nova | `note_block_change` |
| `portal_build` | o jogo monta um portal do outro lado da viagem | — | — | `portal_create` |
| `vault_loot` | um cofre das câmaras solta um item | o item | — | `vault_loot` |
| `brewing_fuel` | um suporte de poções gasta pó de blaze | o item | — | `brewing_fuel` |
| `furnace_fuel` | uma fornalha queima mais combustível | o item | — | `furnace_burn` |
| `brewing_done` | um suporte de poções termina de preparar | — | — | `potion_brew_post` |
| `item_drop` | um item aparece caído no mundo | o item | quantidade | `item_spawn` |
| `orb_merge` | dois orbes de experiência se juntam | — | os pontos | `experience_orb_merge` |
| `block_change` | qualquer bloco vira outro, por qualquer motivo | o novo | — | `block_changed` |
| `fire_spread` | o fogo se espalha para outro bloco | — | — | `block_spread` |
| `fluid_spread` | água ou lava escorre para outro bloco | — | — | `block_spread` |
| `fluid_block` | água e lava se encontram e formam um bloco | o bloco | — | `fluid_place_block` |
| `soil_wet` | a terra arada fica mais úmida | — | 0 a 7 | `moisture_change` |
| `soil_dry` | a terra arada seca | — | 0 a 7 | `moisture_change` |
| `piston_extend` | um pistão vai empurrar | — | quantos blocos | `piston_pre` |
| `piston_retract` | um pistão vai recolher | — | quantos blocos | `piston_pre` |
| `dispense_fail` | um ejetor não consegue usar o item | o item | — | `block_failed_dispense` |
| `mob_spawn` | um mob nasce sozinho | o tipo | — | `finalize_spawn` |
| `spawner_spawn` | um gerador cria um mob | o tipo | — | `finalize_spawn` |
| `egg_spawn` | um ovo gerador cria um mob | o tipo | — | `finalize_spawn` |
| `patrol_spawn` | um saqueador de patrulha aparece | o tipo | — | `finalize_spawn` |
| `structure_spawn` | um mob aparece junto com um pedaço novo do mundo | o tipo | — | `finalize_spawn` |
| `pet_death` | um animal domado morre e avisa o dono | o tipo | — | `living_death_message` |
| `mob_shoot` | um mob prepara uma flecha para atirar | o tipo do mob | — | `living_get_projectile` |
| `mob_death` | um mob morre, por qualquer motivo | o tipo | — | `vanilla_game_event` |
| `mob_hurt` | um mob se machuca, por qualquer motivo | o tipo | — | `vanilla_game_event` |
| `mob_eat` | um mob come | o tipo | — | `vanilla_game_event` |
| `mob_step` | um mob dá um passo; acontece muito | o tipo | — | `vanilla_game_event` |
| `mob_shot` | um mob atira um projétil | o tipo | — | `vanilla_game_event` |
| `mob_place` | um mob ou o jogo põe um bloco | o tipo do mob | — | `vanilla_game_event` |
| `wing_flap` | um bicho bate as asas: dragão, abelha, papagaio, phantom | o tipo | — | `vanilla_game_event` |
| `projectile_land` | um projétil para em algum lugar | o tipo dele | — | `vanilla_game_event` |
| `splash` | algo cai na água | o tipo | — | `vanilla_game_event` |
| `lightning_near` | um raio cai no mundo | — | — | `vanilla_game_event` |
| `fuse_lit` | um pavio é aceso: TNT ou creeper | o tipo | — | `vanilla_game_event` |
| `explode` | uma explosão acontece | — | — | `vanilla_game_event` |
| `block_on` | uma alavanca, botão ou placa de pressão liga | o bloco | — | `block_changed` |
| `block_off` | uma alavanca, botão ou placa de pressão desliga | o bloco | — | `block_changed` |
| `tripwire` | algo passa no fio de uma armadilha | o bloco | — | `block_changed` |
| `jukebox_play` | uma jukebox começa a tocar | — | — | `vanilla_game_event` |
| `jukebox_stop` | uma jukebox para de tocar | — | — | `vanilla_game_event` |
| `chest_open` | um baú ou barril é aberto por alguém | — | — | `vanilla_game_event` |
| `chest_close` | um baú ou barril é fechado | — | — | `vanilla_game_event` |
| `wither_spawn` | um Wither termina de nascer | — | — | `server_level_event` |
| `anvil_break` | uma bigorna quebra | — | — | `server_level_event` |
| `anvil_land` | uma bigorna cai no chão | — | — | `server_level_event` |
| `chorus_grow` | a planta do coro cresce | — | — | `server_level_event` |
| `chorus_wither` | a flor do coro para de crescer | — | — | `server_level_event` |
| `end_portal_open` | o portal do End é aberto na fortaleza | — | — | `server_level_event` |
| `dripstone_land` | uma estalactite cai no chão | — | — | `server_level_event` |
| `lava_fizz` | a lava chia: tocou na água ou queimou algo | — | — | `server_level_event` |
| `torch_burnout` | uma tocha de redstone se apaga de tanto piscar | — | — | `server_level_event` |
| `eye_place` | alguém põe um olho do End na moldura do portal | — | — | `server_level_event` |
| `dripstone_drip` | uma estalactite pinga | — | — | `server_level_event` |
| `eye_break` | um olho do End se quebra no ar | — | — | `server_level_event` |
| `gateway_open` | um portal de passagem do End aparece | — | — | `server_level_event` |
| `copper_spark` | um raio solta faíscas no cobre | — | — | `server_level_event` |
| `wax_on` | alguém passa cera num bloco | — | — | `server_level_event` |
| `wax_off` | alguém tira a cera de um bloco | — | — | `server_level_event` |
| `scrape_copper` | alguém raspa a ferrugem do cobre | — | — | `server_level_event` |
| `shriek` | um gritador de sculk grita | — | — | `server_level_event` |
| `brush_finish` | alguém termina de escovar um bloco suspeito | — | — | `server_level_event` |
| `egg_crack` | um ovo de sniffer racha | — | — | `server_level_event` |
| `trial_spawn` | um gerador das câmaras cria um mob | — | — | `server_level_event` |
| `trial_reward` | um gerador das câmaras solta o prêmio | — | — | `server_level_event` |
| `door_open` | uma porta se abre, por qualquer motivo | o bloco | — | `block_changed` |
| `door_close` | uma porta se fecha | o bloco | — | `block_changed` |
| `trapdoor_open` | um alçapão se abre | o bloco | — | `block_changed` |
| `trapdoor_close` | um alçapão se fecha | o bloco | — | `block_changed` |
| `gate_open` | um portão de cerca se abre | o bloco | — | `block_changed` |
| `gate_close` | um portão de cerca se fecha | o bloco | — | `block_changed` |
| `lamp_on` | uma lâmpada de redstone acende | o bloco | — | `block_changed` |
| `lamp_off` | uma lâmpada de redstone apaga | o bloco | — | `block_changed` |
| `bulb_on` | um bulbo de cobre acende | o bloco | — | `block_changed` |
| `bulb_off` | um bulbo de cobre apaga | o bloco | — | `block_changed` |
| `campfire_lit` | uma fogueira apagada é acesa | o bloco | — | `block_changed` |
| `campfire_out` | uma fogueira se apaga | o bloco | — | `block_changed` |
| `candle_lit` | uma vela é acesa | o bloco | — | `block_changed` |
| `candle_out` | uma vela se apaga | o bloco | — | `block_changed` |
| `hive_full` | uma colmeia fica cheia de mel | o bloco | — | `block_changed` |
| `dispenser_on` | um ejetor ou liberador recebe sinal | o bloco | — | `block_changed` |
| `waterlogged` | um bloco se enche de água | o bloco | — | `block_changed` |
| `sculk_click` | um sensor de sculk percebe um barulho | — | — | `vanilla_game_event` |
| `mob_teleport` | um mob se teleporta: enderman, shulker ou raposa | o tipo | — | `vanilla_game_event` |
| `mob_equip` | um mob veste uma armadura ou pega um equipamento | o tipo | — | `vanilla_game_event` |
| `grindstone_use` | alguém usa o rebolo | — | — | `server_level_event` |
| `smithing_use` | alguém usa a mesa de ferraria | — | — | `server_level_event` |
| `anvil_use` | alguém usa uma bigorna | — | — | `server_level_event` |
| `water_evaporate` | a água evapora, como no Nether | — | — | `server_level_event` |
| `cobweb_spawn` | o efeito Tecelagem cria teias | — | — | `server_level_event` |
| `trial_ominous` | um gerador das câmaras fica sinistro | — | — | `server_level_event` |
| `crop_ripe` | trigo, cenoura ou batata fica no ponto de colher | o bloco | — | `block_changed` |
| `composter_full` | uma composteira fica pronta | o bloco | — | `block_changed` |
| `observer_on` | um observador percebe uma mudança | o bloco | — | `block_changed` |
| `rail_on` | um trilho recebe energia | o bloco | — | `block_changed` |
| `rail_off` | um trilho perde a energia | o bloco | — | `block_changed` |
| `detector_rail` | um carrinho passa num trilho detector | o bloco | — | `block_changed` |
| `rod_strike` | um raio acerta um para-raios | o bloco | — | `block_changed` |
| `ore_glow` | um minério de redstone brilha: alguém tocou nele | o bloco | — | `block_changed` |
| `bed_occupied` | alguém deita numa cama, jogador ou aldeão | o bloco | — | `block_changed` |
| `crafter_on` | um fabricador recebe sinal | o bloco | — | `block_changed` |

## Coisas do mundo inteiro

A função roda uma vez para **cada jogador**.

| `type` | Quando | `event_id()` | `event_value()` | Hook do Starling |
| --- | --- | --- | --- | --- |
| `dragon_respawn` | o ritual para reviver o dragão começa | — | — | `dragon_respawn_stage` |
| `weather_change` | o tempo é mudado por comando ou mod, sem contar o tempo natural | clear, rain ou thunder | — | `weather_change` |
| `time_skip` | a hora é mudada por comando ou mod | a causa | a hora nova | `time_skip` |
| `night_skip` | os jogadores dormem e a noite é pulada | — | a hora nova, em ticks | `sleep_finished_time` |
| `difficulty_change` | a dificuldade muda | a nova | — | `difficulty_changed` |
| `game_rule_change` | uma regra do jogo muda | a regra | o novo; 1 = ligada | `game_rule_changed` |
| `spawn_change` | o ponto de nascimento do mundo muda | — | — | `spawn_change` |
| `dragon_win` | o dragão é derrotado | — | 1 se não foi a primeira vez | `dragon_fight_won` |
| `tick_rate_change` | a velocidade do jogo é mudada pelo /tick | — | — | `server_tick_rate_changed` |
| `world_saved` | o mundo termina de ser salvo | — | — | `world_saved` |
| `border_change` | a borda do mundo muda de tamanho | — | em quantos ticks | `world_border_bounds_changed` |
| `sleep_count` | muda quantas pessoas estão dormindo | — | quantas | `sleep_status_announce` |
| `border_move` | o centro da borda do mundo muda | — | — | `world_border_center_changed` |
| `border_stop` | a borda do mundo termina de crescer ou encolher | — | — | `world_border_bounds_change_finish` |
| `save_start` | o jogo começa a salvar o mundo | — | — | `world_save_start` |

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
