<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Métodos de entidade: ações

Mudam o mundo. Só valem em eventos **com acesso ao mundo**. Numa entidade `nil`
não fazem nada. Ids de partícula e de efeito precisam ser escritos entre aspas no
próprio método (o compilador pede essas chaves ao jogo no carregamento).

| Método | Devolve | O que faz | Exemplo |
| --- | --- | --- | --- |
| `:set_block(ponto, bloco)` | booleano | troca o bloco ("minecraft:air" apaga); true se trocou | `mob:set_block(mob:pos(), "minecraft:stone")` |
| `:explode(raio, quebra_blocos?, fogo?)` | nada | explosão no lugar da entidade (raio até 16) | `mob:explode(1)` |
| `:spawn(tipo, ponto)` | entidade | faz nascer uma entidade no ponto; devolve ela (ou nil) | `mob:spawn("minecraft:zombie", mob:pos())` |
| `:drop_item(item, quantidade?)` | nada | solta um item no chão | `mob:drop_item("minecraft:diamond")` |
| `:set_held_item(item, quantidade?)` | nada | item na mão principal ("" esvazia) | `mob:set_held_item("minecraft:diamond")` |
| `:set_attribute(atributo, valor)` | booleano | muda o valor base do atributo | `mob:set_attribute("minecraft:movement_speed", 1)` |
| `:set_name(nome)` | nada | nome sobre a cabeça ("" tira) | `mob:set_name("Bob")` |
| `:tell(mensagem)` | nada | mensagem no chat (só jogadores) | `jogador:tell("Olá!")` |
| `:broadcast(mensagem)` | nada | mensagem no chat de todos os jogadores do servidor | `mob:broadcast("Olá!")` |
| `:set_food(fome)` | nada | muda a fome do jogador (0 a 20) | `jogador:set_food(1)` |
| `:give_xp(pontos)` | nada | dá pontos de experiência ao jogador (negativo tira) | `jogador:give_xp(1)` |
| `:set_air(ticks)` | nada | muda o ar debaixo d'água | `mob:set_air(1)` |
| `:set_baby(filhote)` | booleano | vira filhote ou adulto; false se a espécie não tem filhote | `mob:set_baby(true)` |
| `:ride(veiculo)` | booleano | monta na entidade; true se montou | `mob:ride(alvo)` |
| `:dismount()` | nada | desce do que está montado | `mob:dismount()` |
| `:particles_at(particula, ponto, quantidade?, espalhar?)` | nada | partículas num ponto (espalhar = vec por eixo) | `mob:particles_at("minecraft:flame", mob:pos())` |
| `:clear_effects()` | nada | tira todos os efeitos | `mob:clear_effects()` |
| `:effect_color(efeito, cor)` | nada | cor das partículas do efeito nesta entidade (chame antes de :add_effect) | `mob:effect_color("minecraft:speed", "#5333C9")` |
| `:move_held_item(alvo)` | booleano | passa o item da mão principal (com todos os dados) para a mão principal de `alvo`; false se a mão de `alvo` está ocupada ou a própria está vazia. Mobs guardam o item sem mostrar (bom para "encaixar" algo num mob) | `mob:move_held_item(alvo)` |
| `:give_held_item(alvo)` | booleano | passa o item da mão principal (com todos os dados) para o jogador `alvo`: na mão livre ou no inventário; false se não coube. O que não couber continua na mão | `mob:give_held_item(alvo)` |
| `:give(item, quantidade?)` | nada | põe no inventário do jogador (o que não couber cai no chão) | `jogador:give("minecraft:diamond")` |
| `:action_bar(texto)` | nada | texto acima da barra de itens (só jogadores) | `jogador:action_bar("Olá!")` |
| `:run_command(comando)` | booleano | roda um comando como esta entidade (@s e ~ são ela); true se deu certo | `mob:run_command("time set day")` |
| `:consume_held(quantidade?)` | nada | gasta itens da mão principal | `mob:consume_held()` |
| `:damage_held(quanto?)` | nada | gasta durabilidade do item da mão principal | `mob:damage_held()` |
| `:set_offhand_item(item, quantidade?)` | nada | item na mão secundária ("" esvazia) | `mob:set_offhand_item("minecraft:diamond")` |
| `:damage_offhand(quanto?)` | nada | gasta durabilidade do item da mão secundária | `mob:damage_offhand()` |
| `:set_item_cooldown(item, ticks)` | nada | começa o cooldown do item para o jogador (a barra por cima do ícone) | `jogador:set_item_cooldown("minecraft:diamond", 1)` |
| `:drop_at(ponto, item, quantidade?)` | nada | solta um item no chão, no ponto | `mob:drop_at(mob:pos(), "minecraft:diamond")` |
| `:take_item(item, quantidade?)` | booleano | tira o item do inventário; se não há o bastante, não tira nada e devolve false | `jogador:take_item("minecraft:diamond")` |
| `:set_item_data(mao, chave, valor)` | nada | guarda um texto no item da mão ("main" ou "off"); vai junto com o item | `mob:set_item_data("main", "visitas", "dono")` |
| `:set_item_number(mao, chave, valor)` | nada | guarda um número no item da mão ("main" ou "off") | `mob:set_item_number("main", "visitas", 1)` |
| `:convert_item(mao, item)` | booleano | troca o item da mão por outro, mantendo quantidade, dados, fotos e nome | `mob:convert_item("main", "minecraft:diamond")` |
| `:take_photo_into(mao, preto_e_branco?, alcance?, limite?, exposicao?, filtro?)` | booleano | fotografa e guarda a foto como pose no item da mão (um filme); false se ele já tem `limite` poses. `exposicao`: -2 a 2, clareia (+) ou escurece (-); `filtro`: cor de corante ("red", "light_blue"...) que tinge a foto, "" sem filtro | `jogador:take_photo_into("main")` |
| `:print_photo(mao, indice, modelo?, nome?)` | booleano | imprime a pose `indice` (1 = a primeira) do item da mão como foto no inventário | `jogador:print_photo("main", 1)` |
| `:take_photo(modelo?, preto_e_branco?, nome?, alcance?, exposicao?, filtro?)` | booleano | fotografa o que o jogador vê; a foto chega ao inventário em 16 ticks (false se já há uma sendo revelada). `exposicao` e `filtro` como em :take_photo_into() | `jogador:take_photo()` |
| `:take_photo_from(ponto, alvo, preto_e_branco?, exposicao?, carimbo?)` | booleano | fotografa o jogador às escondidas, com a câmera em `ponto` apontada para `alvo`; a foto fica guardada nele (salva com o mundo) até :drop_hidden_photo() ou :give_hidden_photo(). `carimbo`: texto curto no canto, como a data das câmeras antigas (até 22 letras, sem acento) | `jogador:take_photo_from(mob:pos(), mob:pos())` |
| `:drop_hidden_photo(ponto, nome?)` | booleano | larga no ponto, como item, a foto guardada por :take_photo_from(); false se não há | `jogador:drop_hidden_photo(mob:pos())` |
| `:give_hidden_photo(nome?)` | booleano | põe no inventário a foto guardada por :take_photo_from(); false se não há | `jogador:give_hidden_photo()` |
| `:photo_list_add(mao, de, limite?)` | booleano | guarda a foto da mão `de` na lista do item da mão `mao` (um álbum); false se `de` não tem uma foto simples ou a lista já tem `limite` fotos | `mob:photo_list_add("main", "main")` |
| `:photo_list_take(mao, indice)` | booleano | tira a foto `indice` (1 = a primeira) da lista do item da mão e dá ao jogador | `jogador:photo_list_take("main", 1)` |
| `:show_photo_list(mao, indice, ticks?)` | booleano | mostra no meio da tela, por `ticks`, a foto `indice` da lista do item da mão (chame no on_hold para manter aberta) | `jogador:show_photo_list("main", 1)` |
| `:stack_photo(mao, de, limite?, modelo?, nome?)` | booleano | põe a foto da mão `de` embaixo da foto da mão `mao` (pilha); a pilha mostra a de cima e usa `modelo`/`nome` no inventário; false se passaria de `limite` fotos | `mob:stack_photo("main", "main")` |
| `:unstack_photo(mao)` | booleano | tira a foto de cima da pilha da mão e dá ao jogador (ela volta ao visual de antes) | `jogador:unstack_photo("main")` |
| `:place_photo_frames(mao, tamanho?, invisivel?, item_moldura?)` | booleano | pendura a foto da mão onde o jogador olha (parede, chão ou teto) numa moldura de até `tamanho` x `tamanho` blocos (o maior que couber), feita de molduras vanilla fixas; `item_moldura` volta ao desmontar | `mob:place_photo_frames("main")` |
| `:glow_photo_frames()` | booleano | a moldura de fotos que o jogador olha passa a brilhar no escuro; false se não há moldura ou ela já brilha | `mob:glow_photo_frames()` |
| `:remove_photo_frames()` | booleano | desmonta a moldura de fotos que o jogador olha: devolve a foto e o item da moldura | `jogador:remove_photo_frames()` |
| `:add_chromatic_layer(folha, filme, indice, modelo?, nome?)` | número | imprime a pose `indice` do filme como mais uma camada na folha (1ª vermelho, 2ª verde, 3ª azul); na 3ª a folha vira a foto colorida. Devolve quantas camadas há (0 se falhou) | `jogador:add_chromatic_layer("main", "main", 1)` |
| `:copy_photo(mao, modelo?, nome?)` | booleano | dá ao jogador uma cópia da foto da mão (geração + 1); false se o item não é foto | `jogador:copy_photo("main")` |
| `:edit_photo(mao, efeito, modelo?, nome?)` | booleano | muda a foto da mão: efeito "aged" (envelhecida, sépia) ou "black_and_white"; modelo e nome trocam o visual e o nome ("" mantém); false se o item não é foto | `jogador:edit_photo("main", "aged")` |
| `:view_from(ponto, alvo, ticks?, giro?, inclinacao?)` | booleano | a vista do jogador vai para `ponto`, olhando para `alvo`, por `ticks`; ele fica parado enquanto isso (bom para tripés e cenas). `giro` e `inclinacao` dizem até quantos graus ele pode olhar para os lados (180 = a volta toda) e para cima e para baixo; 0 = câmera fixa | `jogador:view_from(vec(0, 64, 0), vec(0, 64, 0))` |
| `:view_to(ponto, alvo, ticks?)` | booleano | a vista aberta por :view_from desliza até `ponto` em `ticks`, sem tirar os olhos de `alvo`; o jogador fica onde está. false se não há vista aberta | `jogador:view_to(vec(0, 64, 0), vec(0, 64, 0))` |
| `:view_reset()` | nada | a vista volta ao jogador | `jogador:view_reset()` |
| `:show_overlay(overlay, ticks?)` | nada | mostra um overlay (imagem na tela) de behavior/overlays/ para o jogador | `jogador:show_overlay("susto")` |
| `:show_form(menu, texto?, botoes?)` | booleano | abre um menu de behavior/forms/; texto, se dado, troca o text do menu; botoes, se dado, mostra só esses (os id separados por vírgula) | `jogador:show_form("shop")` |
| `:open_book(livro, capitulos?)` | booleano | abre para o jogador um livro de behavior/books/; capitulos, se dado, mostra só esses (os id separados por vírgula) | `jogador:open_book("bestiary")` |
| `:open_storage(jogador, linhas?, titulo?)` | booleano | abre para o jogador o baú deste mob, com 1 a 6 linhas de 9 espaços; o conteúdo fica salvo no mob. false se outro jogador está com ele aberto | `mob:open_storage(jogador, 2, "Bolsa")` |
| `:storage_count()` | número | quantos itens há no baú deste mob | `mob:storage_count()` |
| `:drop_storage()` | nada | solta no chão tudo o que há no baú deste mob (use no on_death) | `mob:drop_storage()` |
| `:pack_into(item, descricao?)` | booleano | o mob some e cai no lugar dele um `item` que o leva dentro, com tudo o que o jogo salva dele e os números de :set_entity_number(); `descricao` vira o texto do item. false se não deu (jogadores não entram) | `mob:pack_into("minecraft:stick", mob:name())` |
| `:unpack_held(ponto)` | entidade | o mob que :pack_into() guardou no item da mão principal volta no ponto; devolve ele (nil se o item não leva nenhum). O item continua na mão: gaste-o com :consume_held() | `mob:unpack_held(mob:pos())` |
| `:play_animation(gatilho)` | nada | toca um gatilho de [triggers] dos controls (todos os jogadores veem) | `mob:play_animation("ataque")` |
| `:stop_animation(gatilho?)` | nada | para esse gatilho (sem o nome, para todos) | `mob:stop_animation()` |
| `:set_variant(variante)` | nada | troca a aparência do mob por uma de [visual.variants]; "default" volta à normal | `mob:set_variant("walking")` |
| `:set_layer(camada, opcao)` | nada | liga no mob uma camada de [visual.layers] com options; "" desliga. Fica salva e vale em qualquer aparência | `mob:set_layer("saddle", "red")` |
| `:hide_overlay(overlay)` | nada | esconde o overlay | `jogador:hide_overlay("susto")` |
| `:show_boss_bar(nome, cor?, estilo?)` | nada | barra de chefe no alto da tela, acompanhando a vida; quem está a até 48 blocos vê | `mob:show_boss_bar("Bob")` |
| `:set_boss_bar_darkness(ligado)` | booleano | escurece o céu de quem vê a barra de chefe deste mob | `mob:set_boss_bar_darkness(true)` |
| `:set_boss_bar_fog(ligado)` | booleano | põe neblina para quem vê a barra de chefe deste mob | `mob:set_boss_bar_fog(true)` |
| `:set_boss_bar_music(ligado)` | booleano | toca a música do dragão para quem vê a barra de chefe deste mob | `mob:set_boss_bar_music(true)` |
| `:hide_boss_bar()` | nada | tira a barra de chefe deste mob | `mob:hide_boss_bar()` |
| `:toast(titulo, texto?, item?)` | nada | aviso no canto da tela (como uma conquista), com texto e ícone de item opcionais | `jogador:toast("Olá!")` |
| `:set_sidebar(titulo, linhas)` | nada | placar lateral só deste jogador; as linhas vão separadas por "\n" (até 15) | `jogador:set_sidebar("Olá!", "Zumbis: 3/10")` |
| `:clear_sidebar()` | nada | tira o placar lateral deste jogador | `jogador:clear_sidebar()` |
| `:show_hud(hud)` | nada | mostra um HUD de behavior/hud/ para o jogador | `jogador:show_hud("mana")` |
| `:hide_hud(hud)` | nada | esconde um HUD do jogador | `jogador:hide_hud("mana")` |
| `:set_hud_value(hud, chave, valor)` | nada | muda um número do [data] do HUD só para este jogador | `jogador:set_hud_value("mana", "mana", 1)` |
| `:set_hud_text(hud, chave, texto)` | nada | muda um texto do [data] do HUD só para este jogador | `jogador:set_hud_text("mana", "title", "Olá!")` |
| `:flash(cor, ticks?)` | nada | pisca a tela inteira numa cor | `jogador:flash("#5333C9")` |
| `:shake_screen(forca?, ticks?)` | nada | treme a câmera só deste jogador (0.3 = leve, 1 = forte, até 5); a mira não muda. Chamar de novo antes de acabar continua o tremor | `jogador:shake_screen()` |
| `:mute_world(ticks)` | nada | por esse tempo, este jogador só ouve os sons do seu mod; nada mais toca, nem chuva, passos ou música. Os sons que já tocavam param com :stop_sound(). 0 = o som volta | `jogador:mute_world(1)` |
| `:show_text(texto, ticks?)` | nada | texto grande no meio da tela | `jogador:show_text("Olá!")` |
| `:move_to(ponto, velocidade?)` | nada | anda até o ponto (navegação do mob) | `mob:move_to(mob:pos())` |
| `:stop()` | nada | para de andar | `mob:stop()` |
| `:look_at(ponto)` | nada | vira cabeça e corpo | `mob:look_at(mob:pos())` |
| `:set_target(alvo)` | nada | nil limpa o alvo | `mob:set_target(alvo)` |
| `:jump()` | nada | pula (só mobs, não jogadores) | `mob:jump()` |
| `:swing()` | nada | balança o braço | `mob:swing()` |
| `:attack(alvo, dano)` | booleano | golpe corpo a corpo; true se feriu | `mob:attack(alvo, 1)` |
| `:hurt(dano, tipo_de_dano?, autor?)` | booleano | fere esta entidade; o autor leva o crédito e vira alvo de quem revida | `mob:hurt(1)` |
| `:heal(quanto)` | nada | cura essa quantidade de vida | `mob:heal(1)` |
| `:set_health(vida)` | nada | muda a vida (até a vida máxima) | `mob:set_health(1)` |
| `:add_effect(efeito, ticks?, amplificador?)` | nada | amplificador 0 = nível I | `mob:add_effect("minecraft:speed")` |
| `:remove_effect(efeito)` | nada | tira um efeito | `mob:remove_effect("minecraft:speed")` |
| `:set_fire(ticks)` | nada | põe fogo (0 apaga) | `mob:set_fire(1)` |
| `:set_velocity(v)` | nada | troca a velocidade (blocos/tick) | `mob:set_velocity(vec(0, 64, 0))` |
| `:push(v)` | nada | soma à velocidade | `mob:push(vec(0, 64, 0))` |
| `:teleport(ponto)` | nada | teleporta para o ponto | `mob:teleport(mob:pos())` |
| `:play_sound(som, volume?, tom?)` | nada | toca um som no lugar da entidade | `mob:play_sound("minecraft:entity.experience_orb.pickup")` |
| `:particles(particula, quantidade?, espalhar?)` | nada | partículas simples, no meio do corpo | `mob:particles("minecraft:flame")` |
| `:remove()` | nada | some sem morrer (sem drops) | `mob:remove()` |
| `:kill()` | nada | mata na hora | `mob:kill()` |
| `:add_tag(tag)` | nada | acrescenta uma tag de comando (/tag) | `mob:add_tag("guarda")` |
| `:remove_tag(tag)` | nada | tira uma tag de comando | `mob:remove_tag("guarda")` |
| `:set_glowing(ligado)` | nada | contorno brilhante visto através das paredes | `mob:set_glowing(true)` |
| `:set_invisible(ligado)` | nada | fica invisível | `mob:set_invisible(true)` |
| `:set_no_gravity(ligado)` | nada | para de cair (flutua) | `mob:set_no_gravity(true)` |
| `:extinguish()` | nada | apaga o fogo da entidade | `mob:extinguish()` |
| `:set_silent(ligado)` | nada | a entidade não faz mais sons (passos, gritos, dano) | `mob:set_silent(true)` |
| `:set_invulnerable(ligado)` | nada | não toma dano (só /kill e o vazio ainda matam) | `mob:set_invulnerable(true)` |
| `:set_frozen_ticks(ticks)` | nada | muda o congelamento (140 ou mais = tela de gelo e dano do frio) | `mob:set_frozen_ticks(1)` |
| `:eject_passengers()` | nada | derruba todo mundo montado nela | `mob:eject_passengers()` |
| `:set_sprinting(ligado)` | nada | começa ou para de correr | `mob:set_sprinting(true)` |
| `:show_name(ligado)` | nada | o nome (:set_name) aparece sempre sobre a cabeça, não só ao olhar | `mob:show_name(true)` |
| `:set_rotation(yaw, pitch?)` | nada | vira para os graus pedidos (mesmos ângulos de :yaw() e :pitch()) | `mob:set_rotation(1)` |
| `:set_persistent(ligado)` | nada | o mob não some mais quando o jogador vai longe (como um mob com nome) | `mob:set_persistent(true)` |
| `:set_absorption(pontos)` | nada | muda os corações dourados (absorção), em pontos de vida | `mob:set_absorption(1)` |
| `:set_weather(tempo, segundos?)` | nada | muda o clima do mundo da entidade: "clear", "rain" ou "thunder", por tantos segundos | `mob:set_weather("clear")` |
| `:set_xp_level(nivel)` | nada | muda o nível de experiência do jogador | `jogador:set_xp_level(1)` |
| `:add_post_effect(filtro)` | nada | liga um filtro de tela de assets/shaders/ no jogador (ou um minecraft:, ex.: "minecraft:creeper") | `jogador:add_post_effect("meu_filtro")` |
| `:remove_post_effect(filtro)` | nada | desliga um filtro de tela do jogador | `jogador:remove_post_effect("meu_filtro")` |
| `:clear_post_effects()` | nada | desliga todos os filtros de tela do jogador | `jogador:clear_post_effects()` |
| `:set_post_effect_strength(filtro, forca)` | nada | liga o filtro com uma força de 0 (desligado) a 1 (total); o .toml dele precisa de levels, e a força vai para o degrau mais perto | `jogador:set_post_effect_strength("meu_filtro", 1)` |
| `:set_world_number(chave, valor)` | nada | guarda um número inteiro no mundo (arredonda) | `mob:set_world_number("visitas", 1)` |
| `:add_world_number(chave, quanto?)` | número | soma ao número do mundo e devolve o novo valor | `mob:add_world_number("visitas")` |
| `:set_entity_number(chave, valor)` | nada | guarda um número inteiro nesta entidade (arredonda) | `mob:set_entity_number("visitas", 1)` |
| `:add_entity_number(chave, quanto?)` | número | soma ao número da entidade e devolve o novo valor | `mob:add_entity_number("visitas")` |
| `:set_player_text(chave, valor)` | nada | guarda um texto no jogador ("" apaga) | `jogador:set_player_text("visitas", "guerreiro")` |
| `:set_block_number(ponto, chave, valor)` | nada | guarda um número inteiro no bloco do ponto (arredonda) | `mob:set_block_number(mob:pos(), "visitas", 1)` |
| `:add_block_number(ponto, chave, quanto?)` | número | soma ao número do bloco e devolve o novo valor | `mob:add_block_number(mob:pos(), "visitas")` |
| `:clear_block_data(ponto)` | nada | apaga todos os números do bloco (os dados não somem sozinhos quando o bloco quebra: chame no on_break) | `mob:clear_block_data(mob:pos())` |
| `:set_time(hora)` | nada | muda a hora do dia (0 = manhã, 6000 = meio-dia, 13000 = noite, 18000 = meia-noite) | `mob:set_time(1)` |
| `:strike_lightning(ponto, so_efeito?)` | nada | cai um raio no ponto (so_efeito = true: só luz e som, sem fogo nem dano) | `mob:strike_lightning(mob:pos())` |
| `:break_block(ponto, soltar?)` | booleano | quebra o bloco com som e partículas (soltar = false: sem drops); true se quebrou | `mob:break_block(mob:pos())` |
| `:set_game_rule(regra, valor)` | booleano | muda uma regra do jogo, como /gamerule (ex.: "keep_inventory", "true"); true se mudou | `mob:set_game_rule("keep_inventory", "true")` |
| `:fill_blocks(de, ate, bloco)` | booleano | enche a caixa entre os dois pontos com o bloco, como /fill (até 32768 blocos); true se encheu | `mob:fill_blocks(mob:pos(), mob:pos(), "minecraft:stone")` |
| `:drop_xp(ponto, quantidade)` | nada | solta bolinhas de experiência no ponto | `mob:drop_xp(mob:pos(), 1)` |
| `:show_title(titulo, subtitulo?, ticks?)` | nada | título grande na tela do jogador, com subtítulo opcional, como /title | `jogador:show_title("Olá!")` |
| `:set_spawnpoint(ponto)` | booleano | muda onde o jogador renasce; true se mudou | `jogador:set_spawnpoint(mob:pos())` |
| `:clear_inventory(item?)` | booleano | esvazia o inventário do jogador (com um id, tira só esse item), como /clear | `jogador:clear_inventory()` |
| `:set_gamemode(modo)` | nada | muda o modo de jogo: "survival", "creative", "adventure" ou "spectator" | `jogador:set_gamemode("survival")` |
| `:set_saturation(valor)` | nada | muda a saturação | `jogador:set_saturation(1)` |
| `:add_exhaustion(quanto)` | nada | cansa o jogador (a cada 4 pontos gasta 1 de saturação ou de fome) | `jogador:add_exhaustion(1)` |
| `:set_can_fly(ligado)` | nada | deixa o jogador voar como no criativo (false derruba quem voa); volta ao normal ao trocar de modo | `jogador:set_can_fly(true)` |
| `:set_selected_slot(espaco)` | nada | troca o espaço escolhido da barra (1 a 9) | `jogador:set_selected_slot(1)` |
| `:set_equipment(encaixe, item, quantidade?)` | nada | veste ou põe na mão (mobs e jogadores); "" esvazia o encaixe | `mob:set_equipment("head", "minecraft:iron_helmet")` |
| `:set_arrow_count(n)` | nada | muda as flechas presas no corpo | `mob:set_arrow_count(1)` |
| `:knockback(forca, de)` | nada | empurrão de golpe para longe do ponto (0.4 = golpe normal; respeita resistência a repulsão) | `mob:knockback(1, mob:pos())` |
| `:set_no_ai(ligado)` | nada | desliga a IA do mob (fica parado como estátua; :move_to não anda enquanto ligado) | `mob:set_no_ai(true)` |
| `:set_block_property(ponto, propriedade, valor)` | booleano | muda uma propriedade do bloco (ex.: "open" para "true"); true se mudou | `jogador:set_block_property(vec(10, 64, 5), "open", "true")` |
| `:set_sign_text(ponto, texto, cor?, brilha?)` | booleano | escreve nos dois lados da placa que está no ponto; "\n" troca de linha (até 4) e a cor é a de uma tinta, como "red"; true se havia uma placa | `jogador:set_sign_text(vec(10, 64, 5), "Perigo\nnão entre", "red")` |
| `:rotate_block(ponto)` | booleano | gira o bloco 90° no sentido horário (blocos com "facing" na horizontal); true se girou | `mob:rotate_block(mob:pos())` |
| `:play_sound_at(ponto, som, volume?, tom?)` | nada | toca um som num ponto do mundo (quem está perto ouve) | `mob:play_sound_at(vec(10, 64, 5), "minecraft:block.note_block.bell")` |
| `:fall_block(ponto)` | booleano | faz o bloco do ponto cair como areia; true se caiu | `mob:fall_block(mob:pos())` |
| `:set_held_name(nome)` | nada | dá um nome ao item da mão principal ("" tira o nome) | `jogador:set_held_name("Bob")` |
| `:repair_held(quanto)` | nada | conserta o item da mão principal em tantos pontos de durabilidade | `mob:repair_held(1)` |
| `:sit(ponto)` | booleano | senta num bloco com seat (como tocar nele); true se sentou | `jogador:sit(vec(10, 64, 5))` |
| `:set_body_yaw(graus)` | nada | vira o corpo, em graus | `mob:set_body_yaw(1)` |
| `:set_head_yaw(graus)` | nada | vira a cabeça do mob, em graus | `mob:set_head_yaw(1)` |
| `:sync_velocity()` | nada | manda a velocidade atual para o jogo do jogador (use depois de :set_velocity ou :push num jogador) | `mob:sync_velocity()` |
| `:set_damage_cooldown(ticks)` | nada | muda a proteção depois do dano (0 = pode apanhar de novo já) | `mob:set_damage_cooldown(1)` |
| `:set_fire_immune(ligado)` | nada | fogo e lava deixam de machucar (não fica salvo; se perde ao renascer) | `mob:set_fire_immune(true)` |
| `:set_portal_cooldown(ticks)` | nada | impede de usar portais por esse tempo | `mob:set_portal_cooldown(1)` |
| `:teleport_dimension(dimensao, destino)` | booleano | leva para outra dimensão, ex.: "minecraft:the_nether"; true se foi | `mob:teleport_dimension("minecraft:the_nether", vec(0, 64, 0))` |
| `:leash_to(dono)` | booleano | prende com um laço na entidade; true se prendeu | `mob:leash_to(alvo)` |
| `:leash_to_fence(ponto)` | booleano | amarra o laço na cerca do ponto; true se amarrou | `mob:leash_to_fence(mob:pos())` |
| `:unleash(soltar_item?)` | booleano | tira o laço (true = o item do laço cai no chão) | `mob:unleash()` |
| `:start_gliding()` | booleano | começa a planar (sem élitro, para no tick seguinte) | `mob:start_gliding()` |
| `:stop_gliding()` | nada | para de planar | `mob:stop_gliding()` |
| `:add_modifier(atributo, nome, valor, operacao?, salvar?)` | booleano | põe um modificador com nome no atributo (o mesmo nome troca o anterior); salvar = continua depois de fechar o mundo | `mob:add_modifier("minecraft:movement_speed", "bonus", 1)` |
| `:remove_modifier(atributo, nome)` | booleano | tira um modificador posto com :add_modifier | `mob:remove_modifier("minecraft:movement_speed", "bonus")` |
| `:start_using_item(mao?)` | booleano | começa a usar o item da mão ("main" ou "off") | `mob:start_using_item()` |
| `:stop_using_item()` | nada | solta o item em uso (o arco atira) | `mob:stop_using_item()` |
| `:feed(fome, saturacao?)` | nada | alimenta como uma comida: pontos de fome e fator de saturação (só jogadores) | `jogador:feed(1)` |
| `:give_levels(niveis)` | nada | dá níveis de experiência (negativo tira) | `jogador:give_levels(1)` |
| `:set_xp_points(pontos)` | nada | muda os pontos dentro do nível atual (o nível não muda) | `jogador:set_xp_points(1)` |
| `:clear_item_cooldown(item)` | nada | termina a espera do item | `jogador:clear_item_cooldown("minecraft:diamond")` |
| `:strike(alvo)` | booleano | dá um golpe completo do jogador: arma da mão, encantamentos e crítico | `jogador:strike(alvo)` |
| `:mine_block(ponto)` | booleano | quebra o bloco como o jogador quebraria: gasta a ferramenta e solta os itens certos | `jogador:mine_block(mob:pos())` |
| `:show_fake_block(ponto, bloco)` | nada | só este jogador vê outro bloco no ponto; o mundo não muda | `jogador:show_fake_block(mob:pos(), "minecraft:stone")` |
| `:open_ender_chest(titulo?)` | booleano | abre o baú do Ender do jogador, sem precisar do bloco | `jogador:open_ender_chest()` |
| `:set_ender_item(espaco, item, quantidade?)` | booleano | põe um item no espaço (1 a 27) do baú do Ender ("" esvazia) | `jogador:set_ender_item(1, "minecraft:diamond")` |
| `:set_tab_text(cima, baixo?)` | nada | textos em cima e embaixo da lista de jogadores (Tab) | `jogador:set_tab_text("Meu servidor")` |
| `:play_private_sound(som, volume?, tom?)` | nada | toca um som que só este jogador ouve | `jogador:play_private_sound("minecraft:entity.experience_orb.pickup")` |
| `:stop_sound(som?, canal?)` | nada | para um som no jogo do jogador ("" para todos); com um canal, só os dele: "music", "ambient", "weather"... | `jogador:stop_sound()` |
| `:wake_up()` | booleano | acorda quem está dormindo, que se levanta ao lado da cama; true se dormia | `mob:wake_up()` |
| `:set_fly_speed(velocidade)` | nada | muda a velocidade de voo, de 0 a 1 (0.05 é a normal) | `jogador:set_fly_speed(1)` |
| `:add_stat(tipo, id, quanto?)` | booleano | soma numa estatística do jogador | `jogador:add_stat("custom", "minecraft:jump")` |
| `:give_advancement(conquista)` | booleano | completa a conquista; true se ainda não tinha | `jogador:give_advancement("minecraft:story/mine_stone")` |
| `:remove_advancement(conquista)` | booleano | tira a conquista | `jogador:remove_advancement("minecraft:story/mine_stone")` |
| `:give_recipe(receita)` | booleano | libera a receita no livro; true se era nova | `jogador:give_recipe("minecraft:torch")` |
| `:remove_recipe(receita)` | booleano | tira a receita do livro | `jogador:remove_recipe("minecraft:torch")` |
| `:set_nickname(apelido)` | nada | troca o nome que aparece no chat e na lista ("" volta ao normal) | `jogador:set_nickname("Capitão")` |
| `:set_vanished(ligado)` | nada | some da vista e da lista de quem não é operador; fica assim até desligar | `jogador:set_vanished(true)` |
| `:kick(motivo?)` | nada | tira o jogador do servidor, com um motivo | `jogador:kick()` |
| `:set_inventory_item(espaco, item, quantidade?)` | booleano | põe um item no espaço (1 a 36; 1 a 9 é a barra), no lugar do que havia ("" esvazia) | `jogador:set_inventory_item(1, "minecraft:diamond")` |
| `:throw_item(item, quantidade?)` | booleano | joga um item novo para a frente (não sai do inventário) | `jogador:throw_item("minecraft:diamond")` |
| `:enchant_held(encantamento, nivel?)` | booleano | encanta o item da mão, sem conferir se combina (nível 0 tira) | `mob:enchant_held("minecraft:sharpness")` |
| `:set_held_lore(descricao)` | booleano | muda a descrição do item da mão ("" tira; \n separa as linhas) | `mob:set_held_lore("Forjada no Nether")` |
| `:set_held_unbreakable(ligado)` | booleano | o item da mão não gasta mais | `mob:set_held_unbreakable(true)` |
| `:swap_hands()` | nada | troca os itens das duas mãos | `mob:swap_hands()` |
| `:set_world_spawn(ponto)` | booleano | muda o ponto de início do mundo | `mob:set_world_spawn(mob:pos())` |
| `:set_biome(ponto, bioma)` | booleano | troca o bioma do cubo de 4 blocos em volta do ponto | `mob:set_biome(mob:pos(), "minecraft:desert")` |
| `:place_feature(ponto, id)` | booleano | gera algo do mundo no ponto, ex.: "minecraft:oak" (uma árvore) | `mob:place_feature(mob:pos(), "minecraft:oak")` |
| `:place_structure(ponto, id)` | booleano | põe um molde de estrutura (/place template), ex.: "minecraft:igloo/top" | `mob:place_structure(mob:pos(), "minecraft:igloo/top")` |
| `:set_border_size(tamanho, segundos?)` | booleano | muda a largura da borda; com segundos, ela anda aos poucos | `mob:set_border_size(1)` |
| `:set_border_center(ponto)` | booleano | muda o centro da borda do mundo | `mob:set_border_center(mob:pos())` |
| `:set_border_damage(dano, folga?)` | booleano | dano por bloco fora da borda, e quantos blocos de folga antes dele | `mob:set_border_damage(1)` |
| `:bone_meal(ponto)` | booleano | aplica farinha de osso no bloco; true se cresceu | `mob:bone_meal(mob:pos())` |
| `:add_container_item(ponto, item, quantidade?)` | número | guarda itens no baú; devolve quantos couberam | `mob:add_container_item(mob:pos(), "minecraft:diamond")` |
| `:take_container_item(ponto, item, quantidade?)` | número | tira itens do baú; devolve quantos saíram | `mob:take_container_item(mob:pos(), "minecraft:diamond")` |
| `:drop_block_loot(ponto)` | booleano | solta o que o bloco daria com o item da mão, sem quebrar o bloco | `mob:drop_block_loot(mob:pos())` |
| `:place_block(ponto, bloco)` | booleano | põe o bloco completo: porta com as duas metades, cama inteira, cerca ligada | `mob:place_block(mob:pos(), "minecraft:stone")` |
| `:copy_block(de, para)` | booleano | copia o bloco de um ponto para outro (sem o conteúdo de baús) | `mob:copy_block(mob:pos(), mob:pos())` |
| `:random_tick_block(ponto)` | booleano | dá um tick aleatório no bloco (é o que faz a plantação crescer) | `mob:random_tick_block(mob:pos())` |
| `:schedule_tick(ponto, ticks)` | booleano | agenda uma atualização do bloco para daqui a tantos ticks | `mob:schedule_tick(mob:pos(), 1)` |
| `:block_break_effect(ponto)` | booleano | partículas e som de quebrar o bloco, sem quebrar | `mob:block_break_effect(mob:pos())` |
| `:crack_block(ponto, fase)` | booleano | mostra rachaduras no bloco, de 1 a 10 (0 tira) | `mob:crack_block(mob:pos(), 1)` |
| `:replace_blocks(de, ate, velho, novo)` | número | troca um tipo de bloco por outro na área (até 32768 blocos); devolve quantos trocou | `mob:replace_blocks(mob:pos(), mob:pos(), "minecraft:stone", "minecraft:dirt")` |
| `:explode_at(ponto, raio, quebra?, fogo?)` | nada | explosão num ponto; a entidade leva a culpa | `mob:explode_at(mob:pos(), 1)` |
| `:drop_loot_table(ponto, tabela)` | número | sorteia uma loot table e solta os itens no ponto; devolve quantas pilhas caíram | `mob:drop_loot_table(mob:pos(), "minecraft:chests/simple_dungeon")` |
| `:set_aggressive(ligado)` | nada | muda a postura de ataque (o zumbi levanta os braços) | `mob:set_aggressive(true)` |
| `:pause_ai(ligado)` | booleano | pausa a IA do mob (true) ou continua (false), sem mudar o :set_no_ai | `mob:pause_ai(true)` |
| `:set_navigation_speed(velocidade)` | nada | muda a velocidade do caminho atual (1 = normal) | `mob:set_navigation_speed(1)` |
| `:set_home(ponto, raio?)` | booleano | define a casa do mob: ele passeia só nesse raio (fica salvo) | `mob:set_home(mob:pos())` |
| `:clear_home()` | nada | o mob volta a andar por qualquer lugar | `mob:clear_home()` |
| `:set_can_pick_up_items(ligado)` | nada | o mob passa a pegar (ou não) itens do chão | `mob:set_can_pick_up_items(true)` |
| `:set_left_handed(ligado)` | nada | o mob segura as coisas com a mão esquerda | `mob:set_left_handed(true)` |
| `:set_sitting(ligado)` | booleano | senta ou levanta um animal domável (o domado pode mudar sozinho de novo) | `mob:set_sitting(true)` |
| `:set_can_open_doors(ligado)` | booleano | o caminho do mob pode passar abrindo portas | `mob:set_can_open_doors(true)` |
| `:set_can_float(ligado)` | booleano | o caminho do mob pode passar pela água | `mob:set_can_float(true)` |
| `:set_path_cost(terreno, custo)` | booleano | quanto o mob evita o terreno: 0 = passa à vontade, 8 = evita, -1 = nunca passa | `mob:set_path_cost("water", 1)` |
| `:remove_goal(nome)` | booleano | tira um comportamento do mob, ex.: "melee_attack"; use no on_spawn e no on_load | `mob:remove_goal("melee_attack")` |
| `:throw_projectile(tipo, forca?, desvio?)` | entidade | arremessa para onde olha: "minecraft:snowball", "minecraft:egg", "minecraft:ender_pearl"...; devolve o projétil (ou nil) | `mob:throw_projectile("minecraft:snowball")` |
| `:shoot_at(ponto, tipo?, forca?)` | entidade | atira uma flecha (ou outro projétil) na direção do ponto; devolve o projétil (ou nil) | `mob:shoot_at(mob:pos())` |
| `:shoot(projetil, alvo?, angulo?)` | entidade | atira um projétil de behavior/projectiles/ no alvo (sem alvo: para onde olha); o ângulo, em graus, desvia para a direita (negativo: esquerda); devolve o projétil (ou nil) | `mob:shoot("fire_ball", alvo)` |
| `:set_owner(dono)` | booleano | muda quem atirou o projétil (leva o crédito do dano) | `mob:set_owner(alvo)` |
| `:set_arrow_damage(dano)` | booleano | muda o dano base da flecha | `mob:set_arrow_damage(1)` |
| `:set_arrow_critical(ligado)` | booleano | flecha crítica: mais dano e rastro de partículas | `mob:set_arrow_critical(true)` |
| `:set_pierce_level(nivel)` | booleano | quantos alvos a flecha atravessa (0 = nenhum) | `mob:set_pierce_level(1)` |
| `:set_arrow_pickup(quem)` | booleano | quem pode pegar a flecha do chão | `mob:set_arrow_pickup("everyone")` |
| `:set_profession(profissao)` | booleano | muda a profissão do aldeão (as trocas são sorteadas de novo) | `mob:set_profession("minecraft:farmer")` |
| `:set_villager_level(nivel)` | booleano | muda o nível do aldeão, de 1 a 5 (as trocas atuais ficam) | `mob:set_villager_level(1)` |
| `:set_villager_type(bioma)` | booleano | muda a roupa do aldeão, ex.: "minecraft:snow" | `mob:set_villager_type("minecraft:snow")` |
| `:set_pickup_delay(ticks)` | booleano | espera até o item do chão poder ser pego (-1 = ninguém pega) | `mob:set_pickup_delay(1)` |
| `:spawn_text(ponto, texto)` | entidade | cria um texto flutuante no ponto; devolve ele (:remove apaga) | `mob:spawn_text(mob:pos(), "Olá!")` |
| `:spawn_block_display(ponto, bloco)` | entidade | cria um bloco de enfeite, sem colisão, no ponto | `mob:spawn_block_display(mob:pos(), "minecraft:stone")` |
| `:spawn_item_display(ponto, item)` | entidade | cria um item de enfeite parado no ponto | `mob:spawn_item_display(mob:pos(), "minecraft:diamond")` |
| `:set_display_text(texto)` | booleano | muda o texto de um texto flutuante | `mob:set_display_text("Olá!")` |
| `:set_display_scale(tamanho)` | booleano | muda o tamanho do enfeite em cada eixo (vec(1, 1, 1) é o normal) | `mob:set_display_scale(vec(2, 2, 2))` |
| `:set_display_billboard(modo)` | booleano | como o enfeite vira para quem olha: "center" sempre de frente, "fixed" parado | `mob:set_display_billboard("center")` |
| `:join_team(time)` | booleano | entra no time (cria o time se não existe) | `mob:join_team("azuis")` |
| `:leave_team()` | booleano | sai do time | `mob:leave_team()` |
| `:set_team_color(time, cor)` | booleano | muda a cor de um time que já existe | `mob:set_team_color("azuis", "black")` |
| `:cook_held(mao?)` | booleano | assa na hora a pilha inteira da mão; true se assou | `mob:cook_held()` |
| `:cook_inventory()` | número | assa na hora toda a comida crua do inventário; devolve quantos itens | `jogador:cook_inventory()` |
| `:set_exhaustion(quanto)` | nada | muda o cansaço (0 a 40) | `jogador:set_exhaustion(1)` |
| `:add_food(quanto)` | nada | soma pontos de fome, até 20 | `jogador:add_food(1)` |
| `:remove_food(quanto)` | nada | tira pontos de fome, até 0 | `jogador:remove_food(1)` |
| `:add_saturation(quanto)` | nada | soma saturação (nunca passa da fome; negativo tira) | `jogador:add_saturation(1)` |
| `:fill_food()` | nada | enche a fome e a saturação e zera o cansaço | `jogador:fill_food()` |
| `:clear_food()` | nada | zera a fome e a saturação | `jogador:clear_food()` |
| `:eat(item)` | booleano | alimenta como se comesse o item (fome, saturação, efeitos e som), sem gastar nada | `jogador:eat("minecraft:bread")` |
| `:eat_held(mao?)` | booleano | come na hora um item da mão, se tiver fome; true se comeu | `jogador:eat_held()` |
| `:eat_from_inventory(item)` | booleano | come um desses do inventário, se tiver fome; true se comeu | `jogador:eat_from_inventory("minecraft:bread")` |
| `:auto_eat()` | booleano | come a melhor comida do inventário sem desperdiçar; pula as que dão veneno ou fome e as que dá para comer sempre | `jogador:auto_eat()` |
| `:feed_nearby(raio, quanto)` | número | soma fome a todos os jogadores no raio; devolve quantos | `mob:feed_nearby(1, 1)` |
| `:grow_crop(ponto, idades?)` | booleano | faz a plantação crescer; true se cresceu | `mob:grow_crop(mob:pos())` |
| `:harvest_crop(ponto)` | booleano | colhe a plantação madura e replanta; true se colheu | `mob:harvest_crop(mob:pos())` |
| `:eat_cake(ponto)` | booleano | o jogador come uma fatia do bolo, se tiver fome | `jogador:eat_cake(mob:pos())` |
| `:set_honey_level(ponto, nivel)` | booleano | muda o mel da colmeia ou do ninho (0 a 5) | `mob:set_honey_level(mob:pos(), 1)` |
| `:set_lit(ponto, aceso)` | booleano | acende ou apaga a fogueira, a fornalha ou a vela | `mob:set_lit(mob:pos(), true)` |
| `:set_stinger_count(n)` | booleano | muda os ferrões de abelha presos no corpo | `mob:set_stinger_count(1)` |
| `:random_teleport(raio?)` | booleano | teleporta para um lugar livre sorteado no raio, como a fruta do coro; false se não achou | `mob:random_teleport()` |
| `:sleep_at(ponto)` | booleano | deita a entidade na cama que está no ponto | `mob:sleep_at(mob:pos())` |
| `:reset_fall_distance()` | booleano | zera a queda: não leva dano ao tocar o chão | `mob:reset_fall_distance()` |
| `:set_collision(ligada)` | booleano | liga ou desliga a colisão com os blocos; sem colisão a entidade atravessa paredes e o chão | `mob:set_collision(true)` |
| `:set_invulnerable_ticks(ticks)` | booleano | protege a entidade de dano por alguns ticks | `mob:set_invulnerable_ticks(1)` |
| `:emit_vibration(evento)` | booleano | faz um barulho que o sculk e o Warden percebem | `mob:emit_vibration("minecraft:step")` |
| `:set_locator_color(cor)` | booleano | muda a cor da entidade na barra localizadora | `mob:set_locator_color("#5333C9")` |
| `:set_xp_total(pontos)` | booleano | muda o total de pontos de experiência que o jogo conta | `jogador:set_xp_total(1)` |
| `:set_sleep_ignored(ligado)` | booleano | não conta este jogador para pular a noite | `jogador:set_sleep_ignored(true)` |
| `:clear_last_death()` | booleano | esquece o lugar da última morte (a bússola de recuperação para de apontar) | `jogador:clear_last_death()` |
| `:clear_spawnpoint()` | booleano | esquece a cama: o jogador volta a renascer no spawn do mundo | `jogador:clear_spawnpoint()` |
| `:use_held(mao?)` | booleano | usa o item da mão, como o toque de usar no ar | `jogador:use_held()` |
| `:respawn()` | booleano | faz o jogador morto renascer sem tocar no botão | `jogador:respawn()` |
| `:bite(alvo)` | booleano | ataca com a força e os efeitos do próprio mob | `mob:bite(alvo)` |
| `:fly_to(ponto, velocidade?)` | booleano | move direto ao ponto, sem procurar caminho (bom para mobs que voam) | `mob:fly_to(mob:pos())` |
| `:set_minecart_fuel(ticks)` | booleano | muda o combustível do carrinho com fornalha | `mob:set_minecart_fuel(1)` |
| `:prime_minecart()` | booleano | acende o pavio do carrinho com TNT | `mob:prime_minecart()` |
| `:set_minecart_block(bloco)` | booleano | mostra um bloco dentro do carrinho | `mob:set_minecart_block("minecraft:tnt")` |
| `:remove_trade(indice)` | booleano | tira uma troca do aldeão (1 é a primeira) | `mob:remove_trade(1)` |
| `:set_dragon_phase(fase)` | booleano | manda o dragão fazer outra coisa: circling, strafing, landing, takeoff, charging ou hovering | `mob:set_dragon_phase("charging")` |
| `:set_minecart_push(direcao)` | booleano | para onde o carrinho com fornalha empurra | `mob:set_minecart_push(vec(0, 64, 0))` |
| `:set_minecart_command(comando)` | booleano | muda o comando do carrinho com bloco de comando | `mob:set_minecart_command("time set day")` |
| `:set_hopper_enabled(ligado)` | booleano | liga ou desliga o carrinho com funil | `mob:set_hopper_enabled(true)` |
| `:set_can_pass_doors(pode)` | booleano | deixa ou não o mob passar por portas abertas | `mob:set_can_pass_doors(true)` |
| `:set_idle_ticks(ticks)` | booleano | muda há quanto tempo o mob não tem um jogador por perto; 0 adia o sumiço dele | `mob:set_idle_ticks(1)` |
| `:set_brain_target(alvo)` | booleano | dá um alvo aos mobs que pensam por memória, como piglin, Warden e axolote (nil tira) | `mob:set_brain_target(alvo)` |
| `:set_jumping(ligado)` | booleano | segura ou solta o botão de pulo do mob (na água, ele sobe) | `mob:set_jumping(true)` |
| `:slime_hop(graus, velocidade?)` | booleano | vira o slime e o faz pular para esse lado | `mob:slime_hop(90)` |
| `:set_use_ticks(ticks)` | booleano | muda quantos ticks faltam para terminar de usar o item (comer, puxar o arco) | `mob:set_use_ticks(1)` |
| `:spin_attack(ticks?, dano?)` | booleano | faz o giro do tridente, que fere quem encostar | `mob:spin_attack()` |
| `:entity_event(numero)` | booleano | mostra um efeito pronto do jogo pelo número (ex.: 18 = corações nos animais) | `mob:entity_event(18)` |
| `:ride_player(alvo)` | booleano | sobe nos ombros do jogador | `mob:ride_player(alvo)` |
| `:set_frame_rotation(posicao)` | booleano | gira o item da moldura (0 a 7) | `mob:set_frame_rotation(1)` |
| `:deflect()` | booleano | rebate o projétil de volta | `mob:deflect()` |
| `:set_merchant_xp(pontos)` | booleano | muda a experiência de comércio do aldeão | `mob:set_merchant_xp(1)` |
| `:collect(item_caido)` | booleano | pega na hora o item caído ou o orbe, como se encostasse nele | `jogador:collect(alvo)` |
| `:set_xp_cooldown(ticks)` | booleano | muda a espera para pegar o próximo orbe | `jogador:set_xp_cooldown(1)` |
| `:set_warden_cooldown(ticks)` | booleano | por quantos ticks o sculk não avisa o Warden sobre este jogador | `jogador:set_warden_cooldown(1)` |
| `:mend_with_xp(pontos)` | número | gasta a experiência consertando itens com Remendo; devolve o que sobrou | `jogador:mend_with_xp(1)` |
| `:set_sleep_ticks(ticks)` | booleano | muda há quantos ticks o jogador dorme (com 100 a noite pode passar) | `jogador:set_sleep_ticks(1)` |
| `:set_attack_ticks(ticks)` | booleano | muda a carga do golpe; 0 deixa o próximo golpe fraco | `jogador:set_attack_ticks(1)` |
| `:close_menu()` | booleano | fecha o baú ou a bancada que ele abriu | `jogador:close_menu()` |
| `:open_container(ponto)` | booleano | abre para o jogador o baú, a fornalha ou outro bloco com tela, mesmo de longe | `jogador:open_container(mob:pos())` |
| `:shake_minecart(ticks?)` | booleano | balança o carrinho, como quando batem nele | `mob:shake_minecart()` |
| `:play_sound_on(som, volume?, tom?)` | booleano | toca um som que acompanha a entidade enquanto ela anda | `mob:play_sound_on("minecraft:entity.pig.ambient")` |
| `:set_locator_icon(estilo)` | booleano | muda o ícone do jogador na barra de localização dos outros (ex.: minecraft:bowtie) | `jogador:set_locator_icon("minecraft:bowtie")` |
| `:reset_stat(tipo, id)` | booleano | zera uma estatística do jogador | `jogador:reset_stat("custom", "minecraft:jump")` |
| `:add_trade(pede, quantos, vende, quantos_vende?)` | booleano | põe uma troca nova no fim da lista do aldeão ou vendedor ambulante | `mob:add_trade("minecraft:emerald", 5, "minecraft:diamond")` |
| `:hurt_near(tipo, raio, dano)` | número | machuca todas as do tipo no raio; devolve quantas | `mob:hurt_near("minecraft:zombie", 1, 4)` |
| `:heal_near(tipo, raio, vida)` | número | cura todas as do tipo no raio; devolve quantas | `mob:heal_near("minecraft:zombie", 1, 1)` |
| `:push_near(tipo, raio, forca?)` | número | empurra todas as do tipo para longe; devolve quantas | `mob:push_near("minecraft:zombie", 1)` |
| `:pull_near(tipo, raio, forca?)` | número | puxa todas as do tipo para perto; devolve quantas | `mob:pull_near("minecraft:zombie", 1)` |
| `:effect_near(tipo, raio, efeito, ticks, nivel?)` | número | dá um efeito a todas as do tipo no raio (nivel 0 = I); devolve quantas | `mob:effect_near("minecraft:zombie", 1, "minecraft:speed", 1)` |
| `:ignite_near(tipo, raio, ticks?)` | número | põe fogo em todas as do tipo no raio; devolve quantas | `mob:ignite_near("minecraft:zombie", 1)` |
| `:tell_near(mensagem, raio?)` | número | manda a mensagem no chat dos jogadores no raio (e dela, se for jogador); devolve quantos | `mob:tell_near("Olá!")` |
| `:remove_near(tipo, raio)` | número | faz sumir todas as do tipo no raio, menos jogadores; devolve quantas | `mob:remove_near("minecraft:zombie", 1)` |
| `:alert_near(tipo, alvo, raio?)` | número | faz os mobs do tipo no raio atacarem o alvo; devolve quantos | `mob:alert_near("minecraft:zombie", alvo)` |
| `:dash(forca?)` | nada | arranca para onde está virada | `mob:dash()` |
| `:step_back(forca?)` | nada | salta para trás | `mob:step_back()` |
| `:launch_up(forca?)` | nada | joga para o alto | `mob:launch_up()` |
| `:leap_to(ponto, altura?)` | nada | salta na direção do ponto | `mob:leap_to(mob:pos())` |
| `:pull_to(ponto, forca?)` | nada | puxa na direção do ponto | `mob:pull_to(mob:pos())` |
| `:push_from(ponto, forca?)` | nada | empurra para longe do ponto | `mob:push_from(mob:pos())` |
| `:swap_with(alvo)` | booleano | troca de lugar com a outra | `mob:swap_with(alvo)` |
| `:teleport_near(ponto, raio?)` | booleano | teleporta para um chão livre sorteado em volta do ponto; false se não achou | `mob:teleport_near(mob:pos())` |
| `:teleport_behind(alvo, distancia?)` | booleano | teleporta para trás do alvo; false se não há espaço | `mob:teleport_behind(alvo)` |
| `:flee_from(ponto, distancia?, velocidade?)` | booleano | o mob anda para longe do ponto; false se não achou para onde | `mob:flee_from(mob:pos())` |
| `:circle_around(ponto, raio?, velocidade?)` | nada | o mob anda em volta do ponto (chame a cada poucos ticks) | `mob:circle_around(mob:pos())` |
| `:turn(graus)` | nada | gira o corpo e a cabeça (positivo = para a direita) | `mob:turn(90)` |
| `:face_away(ponto)` | nada | vira de costas para o ponto | `mob:face_away(mob:pos())` |
| `:glow_near(tipo, raio, ligado)` | número | liga ou desliga o contorno brilhante de todos do tipo em volta; devolve quantos | `mob:glow_near("minecraft:zombie", 1, true)` |
| `:freeze_near(tipo, raio, ticks)` | número | congela todos do tipo em volta, como na neve fofa; devolve quantos | `mob:freeze_near("minecraft:zombie", 1, 1)` |
| `:clear_effects_near(tipo, raio)` | número | tira os efeitos de poção de todos do tipo em volta; devolve quantos | `mob:clear_effects_near("minecraft:zombie", 1)` |
| `:target_near(tipo, raio, alvo)` | número | manda todos do tipo em volta atacarem o alvo; devolve quantos | `mob:target_near("minecraft:zombie", 1, alvo)` |
| `:stop_near(tipo, raio)` | número | faz todos do tipo em volta pararem de andar; devolve quantos | `mob:stop_near("minecraft:zombie", 1)` |
| `:gather_near(tipo, raio, velocidade?)` | número | chama todos do tipo em volta para perto dela, andando; devolve quantos | `mob:gather_near("minecraft:zombie", 1)` |
| `:fill_sphere(ponto, raio, bloco)` | número | bola cheia de blocos (raio até 16); devolve quantos mudou | `mob:fill_sphere(mob:pos(), 1, "minecraft:stone")` |
| `:hollow_sphere(ponto, raio, bloco)` | número | casca de bola, oca por dentro (raio até 16); devolve quantos mudou | `mob:hollow_sphere(mob:pos(), 1, "minecraft:stone")` |
| `:fill_disk(ponto, raio, bloco)` | número | disco deitado, de um bloco de altura (raio até 16); devolve quantos mudou | `mob:fill_disk(mob:pos(), 1, "minecraft:stone")` |
| `:block_ring(ponto, raio, bloco)` | número | anel deitado de blocos (raio até 16); devolve quantos mudou | `mob:block_ring(mob:pos(), 1, "minecraft:stone")` |
| `:block_line(de, ate, bloco)` | número | linha de blocos entre os dois pontos (até 128); devolve quantos mudou | `mob:block_line(mob:pos(), mob:pos(), "minecraft:stone")` |
| `:block_column(ponto, altura, bloco)` | número | coluna de blocos do ponto para cima (até 128); devolve quantos mudou | `mob:block_column(mob:pos(), 1, "minecraft:stone")` |
| `:hollow_box(de, ate, bloco)` | número | caixa oca: só paredes, chão e teto (até 32 de lado); devolve quantos mudou | `mob:hollow_box(mob:pos(), mob:pos(), "minecraft:stone")` |
| `:replace_near(raio, velho, novo)` | número | troca um tipo de bloco por outro em volta dela (raio até 16); devolve quantos trocou | `mob:replace_near(1, "minecraft:stone", "minecraft:dirt")` |
| `:spawn_group(tipo, ponto, quantidade, raio?)` | número | cria vários mobs no chão em volta do ponto (até 64); devolve quantos nasceram | `mob:spawn_group("minecraft:zombie", mob:pos(), 1)` |
| `:spawn_natural(tipo, ponto)` | entidade | cria o mob como se o jogo o tivesse criado, com armas e variações sorteadas (ou nil) | `mob:spawn_natural("minecraft:zombie", mob:pos())` |
| `:vibration_at(ponto, evento)` | booleano | faz um barulho num ponto, que o sculk e o Warden percebem | `mob:vibration_at(mob:pos(), "minecraft:step")` |
| `:world_event(ponto, numero, dado?)` | booleano | toca um efeito pronto do jogo pelo número (1000 a 1999 são sons, 2000 a 2999 partículas) | `mob:world_event(mob:pos(), 2001)` |
| `:set_rain_level(chuva, trovao?)` | booleano | muda a força da chuva e do trovão que se vê, de 0 a 1 | `mob:set_rain_level(1)` |
| `:set_spawning(monstros, animais)` | booleano | deixa ou não monstros e animais nascerem sozinhos no mundo | `mob:set_spawning(true, true)` |
| `:set_border_warning(blocos, segundos?)` | booleano | a que distância e com quanto tempo a borda do mundo avisa em vermelho | `mob:set_border_warning(1)` |
| `:force_chunk(ponto, ligado)` | booleano | mantém o pedaço de 16x16 carregado sem ninguém por perto (pesa no jogo; desligue depois) | `mob:force_chunk(mob:pos(), true)` |
| `:pop_item(ponto, item, quantidade?)` | booleano | solta o item do bloco, como quando ele é quebrado | `mob:pop_item(mob:pos(), "minecraft:diamond")` |
| `:set_container_loot(ponto, tabela)` | booleano | enche o baú com uma tabela de saque na primeira vez que alguém abrir | `mob:set_container_loot(mob:pos(), "minecraft:chests/simple_dungeon")` |
| `:remove_block(ponto)` | booleano | tira o bloco sem barulho, partículas nem itens | `mob:remove_block(mob:pos())` |
| `:set_day_speed(vezes)` | booleano | a velocidade do dia e da noite: 1 é o normal, 2 é o dobro | `mob:set_day_speed(2)` |
| `:pause_time(parado)` | booleano | para ou solta o relógio do mundo | `mob:pause_time(true)` |
| `:save_world()` | booleano | pede para o jogo salvar o mundo agora | `mob:save_world()` |
| `:set_mob_limit(categoria, quantidade)` | booleano | muda o limite de mobs que nascem sozinhos (monstros: 70 é o normal) | `mob:set_mob_limit("monsters", 1)` |
| `:set_raid_omen(nivel)` | booleano | muda o nível de mau presságio da invasão (mais ondas e invasores melhores) | `mob:set_raid_omen(1)` |
| `:respawn_dragon()` | booleano | começa a volta do dragão; precisa dos 4 cristais em volta do portal do End | `mob:respawn_dragon()` |
| `:reset_crystals()` | booleano | tira a proteção dos cristais das torres do End | `mob:reset_crystals()` |
| `:update_fluid(ponto)` | booleano | faz a água ou a lava do ponto escorrer agora | `mob:update_fluid(mob:pos())` |
| `:tick_block(ponto)` | booleano | roda agora o que o bloco faria no próximo tick marcado | `mob:tick_block(mob:pos())` |
| `:update_neighbors(ponto)` | booleano | avisa os blocos vizinhos que este mudou (redstone, areia, tochas) | `mob:update_neighbors(mob:pos())` |
| `:age_copper(ponto)` | booleano | enferruja o cobre um estágio | `mob:age_copper(mob:pos())` |
| `:clean_copper(ponto)` | booleano | limpa um estágio da ferrugem do cobre | `mob:clean_copper(mob:pos())` |
| `:wax_block(ponto)` | booleano | passa cera no cobre, para ele não enferrujar | `mob:wax_block(mob:pos())` |
| `:unwax_block(ponto)` | booleano | tira a cera do cobre | `mob:unwax_block(mob:pos())` |
| `:fit_block(ponto)` | booleano | ajusta a forma do bloco aos vizinhos: cercas se ligam, escadas fazem o canto | `mob:fit_block(mob:pos())` |
| `:resend_block(ponto)` | booleano | manda de novo o bloco de verdade aos jogadores (desfaz um :show_fake_block) | `mob:resend_block(mob:pos())` |
| `:roll_container_loot(ponto)` | booleano | sorteia agora o saque que o baú só mostraria ao ser aberto | `mob:roll_container_loot(mob:pos())` |
| `:set_clock_ticks(ticks)` | booleano | acerta o relógio do mundo em ticks, contando os dias (24000 = um dia) | `mob:set_clock_ticks(6000)` |
| `:place_placed_feature(id, ponto)` | booleano | gera uma decoração do mundo com as regras dela (ex.: minecraft:oak_checked) | `mob:place_placed_feature("minecraft:oak_checked", mob:pos())` |
| `:swap_slots(a, b)` | booleano | troca dois espaços do inventário (1 a 36) | `jogador:swap_slots(1, 1)` |
| `:drop_slot(espaco)` | booleano | joga no chão o que está no espaço (1 a 36) | `jogador:drop_slot(1)` |
| `:drop_inventory()` | número | joga tudo o que está nos 36 espaços no chão; devolve quantas pilhas | `jogador:drop_inventory()` |
| `:transfer_item(para, item, quantidade?)` | booleano | passa itens para outro jogador; false se não tem o bastante | `jogador:transfer_item(alvo, "minecraft:diamond")` |
| `:sort_inventory()` | booleano | junta e organiza os 27 espaços de cima por item, sem mexer na barra | `jogador:sort_inventory()` |
| `:repair_inventory()` | número | conserta tudo o que está gasto nos 36 espaços; devolve quantos | `jogador:repair_inventory()` |
| `:unequip(encaixe)` | booleano | tira a peça e devolve ao inventário (ou solta no chão) | `mob:unequip("head")` |
| `:throw_item_at(ponto, item, forca?)` | entidade | joga um item no chão voando na direção do ponto; devolve o item caído (ou nil) | `mob:throw_item_at(mob:pos(), "minecraft:diamond")` |
| `:set_display_background(cor, opacidade?)` | booleano | muda o fundo do texto flutuante (opacidade de 0 a 1) | `mob:set_display_background("#5333C9")` |
| `:set_display_alignment(modo)` | booleano | alinha o texto flutuante de várias linhas | `mob:set_display_alignment("center")` |
| `:set_display_light(luz)` | booleano | ilumina o enfeite sozinho, de 0 a 15, mesmo no escuro | `mob:set_display_light(15)` |
| `:set_display_glow_color(cor)` | booleano | a cor do contorno quando o enfeite brilha (:set_glowing) | `mob:set_display_glow_color("#5333C9")` |
| `:set_display_line_width(pixels)` | booleano | a largura em que o texto flutuante quebra a linha (200 é o normal) | `mob:set_display_line_width(1)` |
| `:set_display_opacity(opacidade)` | booleano | a transparência das letras, de 0 a 1 | `mob:set_display_opacity(1)` |
| `:set_display_text_shadow(ligada)` | booleano | sombra atrás das letras | `mob:set_display_text_shadow(true)` |
| `:set_display_see_through(ligado)` | booleano | o texto aparece através das paredes | `mob:set_display_see_through(true)` |
| `:set_display_range(vezes)` | booleano | de que distância o enfeite aparece (1 é o normal) | `mob:set_display_range(2)` |
| `:set_display_ground_shadow(raio, forca?)` | booleano | sombra redonda no chão embaixo do enfeite | `mob:set_display_ground_shadow(1)` |
| `:set_display_smooth(ticks)` | booleano | faz os próximos teleportes do enfeite deslizarem nesse tempo (até 59 ticks) | `mob:set_display_smooth(1)` |
| `:set_display_offset(deslocamento)` | booleano | desloca o desenho sem mudar a posição do enfeite | `mob:set_display_offset(vec(0, 64, 0))` |
| `:set_display_tilt(graus)` | booleano | inclina o desenho: vec(x, y, z) em graus | `mob:set_display_tilt(vec(0, 45, 0))` |
| `:animate_display(tamanho, deslocamento, ticks?)` | booleano | muda o tamanho e o deslocamento aos poucos, sem o script fazer nada a cada tick | `mob:animate_display(vec(2, 2, 2), vec(0, 1, 0))` |
| `:set_display_block(bloco)` | booleano | troca o bloco do enfeite | `mob:set_display_block("minecraft:stone")` |
| `:set_display_item(item)` | booleano | troca o item do enfeite | `mob:set_display_item("minecraft:diamond")` |
| `:particle_line(particula, ate, quantidade?)` | nada | linha de partículas dos olhos dela até o ponto | `mob:particle_line("minecraft:flame", mob:pos())` |
| `:particle_ring(particula, ponto, raio, quantidade?)` | nada | anel deitado de partículas em volta do ponto | `mob:particle_ring("minecraft:flame", mob:pos(), 1)` |
| `:particle_sphere(particula, ponto, raio, quantidade?)` | nada | bola de partículas em volta do ponto | `mob:particle_sphere("minecraft:flame", mob:pos(), 1)` |
| `:particle_spiral(particula, ponto, raio, altura, voltas?, quantidade?)` | nada | espiral de partículas subindo do ponto | `mob:particle_spiral("minecraft:flame", mob:pos(), 1, 1)` |
| `:particle_box(particula, de, ate, passo?)` | nada | as arestas de uma caixa, em partículas | `mob:particle_box("minecraft:flame", mob:pos(), mob:pos())` |
| `:particle_burst(particula, ponto, velocidade?, quantidade?)` | nada | estouro de partículas do ponto para todos os lados | `mob:particle_burst("minecraft:flame", mob:pos())` |
| `:broadcast_sound(som, volume?, tom?)` | nada | toca um som para todos os jogadores, onde quer que estejam | `mob:broadcast_sound("minecraft:entity.experience_orb.pickup")` |
| `:sound_behind(som, distancia?, volume?, tom?)` | nada | toca um som às costas dela (quem está perto também ouve) | `mob:sound_behind("minecraft:entity.experience_orb.pickup")` |
| `:broadcast_title(titulo, subtitulo?, ticks?)` | nada | mostra um título grande para todos os jogadores | `mob:broadcast_title("Olá!")` |
| `:broadcast_action_bar(texto)` | nada | mostra um texto acima da barra de itens de todos os jogadores | `mob:broadcast_action_bar("Olá!")` |
| `:set_team_prefix(time, texto)` | booleano | o texto antes do nome de quem é do time | `mob:set_team_prefix("azuis", "[Azul] ")` |
| `:set_team_suffix(time, texto)` | booleano | o texto depois do nome de quem é do time | `mob:set_team_suffix("azuis", " *")` |
| `:set_friendly_fire(time, ligado)` | booleano | deixa ou não quem é do mesmo time se machucar | `mob:set_friendly_fire("azuis", true)` |
| `:set_team_name_tags(time, quem)` | booleano | quem vê o nome em cima da cabeça do time | `mob:set_team_name_tags("azuis", "always")` |
| `:set_team_collision(time, ligada)` | booleano | deixa ou não quem é do time empurrar os outros | `mob:set_team_collision("azuis", true)` |
| `:set_team_title(time, texto)` | booleano | o nome do time que aparece no placar | `mob:set_team_title("azuis", "Time Azul")` |
| `:set_team_see_invisible(time, ligado)` | booleano | deixa quem é do time ver os colegas invisíveis | `mob:set_team_see_invisible("azuis", true)` |
| `:set_team_death_messages(time, quem)` | booleano | quem vê no chat que alguém do time morreu | `mob:set_team_death_messages("azuis", "always")` |
| `:set_display_size(largura, altura)` | booleano | o tamanho da área que o jogo desenha; aumente se o enfeite grande some no canto da tela | `mob:set_display_size(1, 1)` |
| `:set_display_item_mode(modo)` | booleano | como o item flutuante aparece: ground, gui, head, fixed, first_person ou third_person | `mob:set_display_item_mode("ground")` |

`?` = opcional. Padrões: `:explode` quebra_blocos = false, fogo = false; `:drop_item` quantidade = 1; `:set_held_item` quantidade = 1; `:particles_at` quantidade = 10, espalhar = vec(0.5, 0.5, 0.5); `:give` quantidade = 1; `:consume_held` quantidade = 1; `:damage_held` quanto = 1; `:set_offhand_item` quantidade = 1; `:damage_offhand` quanto = 1; `:drop_at` quantidade = 1; `:take_item` quantidade = 1; `:take_photo_into` preto_e_branco = false, alcance = 96, limite = 16, exposicao = 0, filtro = ""; `:print_photo` modelo = "", nome = ""; `:take_photo` modelo = "", preto_e_branco = false, nome = "", alcance = 96, exposicao = 0, filtro = ""; `:take_photo_from` preto_e_branco = false, exposicao = 0, carimbo = ""; `:drop_hidden_photo` nome = ""; `:give_hidden_photo` nome = ""; `:photo_list_add` limite = 16; `:show_photo_list` ticks = 3; `:stack_photo` limite = 16, modelo = "", nome = ""; `:place_photo_frames` tamanho = 3, invisivel = false, item_moldura = ""; `:add_chromatic_layer` modelo = "", nome = ""; `:copy_photo` modelo = "", nome = ""; `:edit_photo` modelo = "", nome = ""; `:view_from` ticks = 100, giro = 0, inclinacao = 0; `:view_to` ticks = 40; `:show_overlay` ticks = 40; `:show_form` texto = "", botoes = ""; `:open_book` capitulos = ""; `:open_storage` linhas = 3, titulo = ""; `:pack_into` descricao = ""; `:stop_animation` gatilho = ""; `:show_boss_bar` cor = "purple", estilo = "progress"; `:toast` texto = "", item = ""; `:flash` ticks = 10; `:shake_screen` forca = 1, ticks = 10; `:show_text` ticks = 60; `:move_to` velocidade = 1; `:hurt` tipo_de_dano = "minecraft:generic", autor = None; `:add_effect` ticks = 200, amplificador = 0; `:play_sound` volume = 1, tom = 1; `:particles` quantidade = 10, espalhar = 0.5; `:set_rotation` pitch = 0; `:set_weather` segundos = 300; `:add_world_number` quanto = 1; `:add_entity_number` quanto = 1; `:add_block_number` quanto = 1; `:strike_lightning` so_efeito = false; `:break_block` soltar = true; `:show_title` subtitulo = "", ticks = 70; `:clear_inventory` item = ""; `:set_equipment` quantidade = 1; `:set_sign_text` cor = "black", brilha = false; `:play_sound_at` volume = 1, tom = 1; `:unleash` soltar_item = true; `:add_modifier` operacao = "add", salvar = false; `:start_using_item` mao = "main"; `:feed` saturacao = 0.6; `:open_ender_chest` titulo = ""; `:set_ender_item` quantidade = 1; `:set_tab_text` baixo = ""; `:play_private_sound` volume = 1, tom = 1; `:stop_sound` som = "", canal = ""; `:add_stat` quanto = 1; `:kick` motivo = "Desconectado"; `:set_inventory_item` quantidade = 1; `:throw_item` quantidade = 1; `:enchant_held` nivel = 1; `:set_border_size` segundos = 0; `:set_border_damage` folga = 5; `:add_container_item` quantidade = 1; `:take_container_item` quantidade = 1; `:explode_at` quebra = false, fogo = false; `:set_home` raio = 16; `:throw_projectile` forca = 1.5, desvio = 1; `:shoot_at` tipo = "minecraft:arrow", forca = 1.6; `:shoot` alvo = None::<rt::Pt>, angulo = 0; `:cook_held` mao = "main"; `:eat_held` mao = "main"; `:grow_crop` idades = 1; `:random_teleport` raio = 8; `:use_held` mao = "main"; `:fly_to` velocidade = 1; `:slime_hop` velocidade = 1; `:spin_attack` ticks = 20, dano = 8; `:shake_minecart` ticks = 10; `:play_sound_on` volume = 1, tom = 1; `:add_trade` quantos_vende = 1; `:push_near` forca = 1; `:pull_near` forca = 1; `:effect_near` nivel = 0; `:ignite_near` ticks = 100; `:tell_near` raio = 32; `:alert_near` raio = 16; `:dash` forca = 1; `:step_back` forca = 0.6; `:launch_up` forca = 1; `:leap_to` altura = 0.5; `:pull_to` forca = 0.5; `:push_from` forca = 0.5; `:teleport_near` raio = 8; `:teleport_behind` distancia = 2; `:flee_from` distancia = 10, velocidade = 1.2; `:circle_around` raio = 5, velocidade = 1; `:gather_near` velocidade = 1; `:spawn_group` raio = 6; `:world_event` dado = 0; `:set_rain_level` trovao = 0; `:set_border_warning` segundos = 15; `:pop_item` quantidade = 1; `:transfer_item` quantidade = 1; `:throw_item_at` forca = 0.4; `:set_display_background` opacidade = 0.25; `:set_display_ground_shadow` forca = 1; `:animate_display` ticks = 20; `:particle_line` quantidade = 20; `:particle_ring` quantidade = 24; `:particle_sphere` quantidade = 60; `:particle_spiral` voltas = 3, quantidade = 60; `:particle_box` passo = 0.5; `:particle_burst` velocidade = 0.3, quantidade = 30; `:broadcast_sound` volume = 1, tom = 1; `:sound_behind` distancia = 4, volume = 1, tom = 1; `:broadcast_title` subtitulo = "", ticks = 60.

## Valores aceitos

- `:edit_photo`: efeito = "aged", "black_and_white"
- `:show_boss_bar`: cor = "pink", "blue", "red", "green", "yellow", "purple", "white"; estilo = "progress", "notched_6", "notched_10", "notched_12", "notched_20"
- `:set_weather`: tempo = "clear", "rain", "thunder"
- `:set_gamemode`: modo = "survival", "creative", "adventure", "spectator"
- `:set_equipment`: encaixe = "head", "chest", "legs", "feet", "main", "off"
- `:set_sign_text`: cor = "white", "orange", "magenta", "light_blue", "yellow", "lime", "pink", "gray", "light_gray", "cyan", "purple", "blue", "brown", "green", "red", "black"
- `:add_modifier`: operacao = "add", "multiply_base", "multiply_total"
- `:stop_sound`: canal = "music", "records", "weather", "blocks", "hostile", "neutral", "players", "ambient", "voice"
- `:add_stat`: tipo = "custom", "mined", "crafted", "used", "broken", "picked_up", "dropped", "killed", "killed_by"
- `:set_path_cost`: terreno = "water", "water_border", "lava", "fire", "fire_in_neighbor", "damaging", "damaging_in_neighbor", "walkable", "door_open", "door_wood_closed", "door_iron_closed", "trapdoor", "fence", "rail", "leaves", "powder_snow", "sticky_honey", "cocoa"
- `:set_arrow_pickup`: quem = "everyone", "creative", "nobody"
- `:set_display_billboard`: modo = "center", "fixed", "vertical", "horizontal"
- `:set_team_color`: cor = "black", "dark_blue", "dark_green", "dark_aqua", "dark_red", "dark_purple", "gold", "gray", "dark_gray", "blue", "green", "aqua", "red", "light_purple", "yellow", "white"
- `:set_dragon_phase`: fase = "circling", "strafing", "landing", "takeoff", "charging", "hovering"
- `:reset_stat`: tipo = "custom", "mined", "crafted", "used", "broken", "picked_up", "dropped", "killed", "killed_by"
- `:set_mob_limit`: categoria = "monsters", "animals", "water", "bats"
- `:unequip`: encaixe = "head", "chest", "legs", "feet", "main", "off"
- `:set_display_alignment`: modo = "center", "left", "right"
- `:set_team_name_tags`: quem = "always", "never", "own_team", "other_teams"
- `:set_team_death_messages`: quem = "always", "never", "own_team", "other_teams"
- `:set_display_item_mode`: modo = "ground", "gui", "head", "fixed", "first_person", "third_person"
