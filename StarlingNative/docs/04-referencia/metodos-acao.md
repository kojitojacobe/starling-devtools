<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Métodos de entidade: ações

Mudam o mundo. Só valem em eventos **com acesso ao mundo**. Numa entidade `nil`
não fazem nada. Ids de partícula e de efeito precisam ser escritos entre aspas no
próprio método (o compilador pede essas chaves ao jogo no carregamento).

| Método | Devolve | O que faz |
| --- | --- | --- |
| `:set_block(ponto, bloco)` | booleano | troca o bloco ("minecraft:air" apaga); true se trocou |
| `:explode(raio, quebra_blocos?, fogo?)` | nada | explosão no lugar da entidade (raio até 16) |
| `:spawn(tipo, ponto)` | entidade | faz nascer uma entidade no ponto; devolve ela (ou nil) |
| `:drop_item(item, quantidade?)` | nada | solta um item no chão |
| `:set_held_item(item, quantidade?)` | nada | item na mão principal ("" esvazia) |
| `:set_attribute(atributo, valor)` | booleano | muda o valor base do atributo |
| `:set_name(nome)` | nada | nome sobre a cabeça ("" tira) |
| `:tell(mensagem)` | nada | mensagem no chat (só jogadores) |
| `:broadcast(mensagem)` | nada | mensagem no chat de todos os jogadores do servidor |
| `:set_food(fome)` | nada | muda a fome do jogador (0 a 20) |
| `:give_xp(pontos)` | nada | dá pontos de experiência ao jogador (negativo tira) |
| `:set_air(ticks)` | nada | muda o ar debaixo d'água |
| `:set_baby(filhote)` | booleano | vira filhote ou adulto; false se a espécie não tem filhote |
| `:ride(veiculo)` | booleano | monta na entidade; true se montou |
| `:dismount()` | nada | desce do que está montado |
| `:particles_at(particula, ponto, quantidade?, espalhar?)` | nada | partículas num ponto (espalhar = vec por eixo) |
| `:clear_effects()` | nada | tira todos os efeitos |
| `:effect_color(efeito, cor)` | nada | cor das partículas do efeito nesta entidade (chame antes de :add_effect) |
| `:move_held_item(alvo)` | booleano | passa o item da mão principal (com todos os dados) para a mão principal de `alvo`; false se a mão de `alvo` está ocupada ou a própria está vazia. Mobs guardam o item sem mostrar (bom para "encaixar" algo num mob) |
| `:give(item, quantidade?)` | nada | põe no inventário do jogador (o que não couber cai no chão) |
| `:action_bar(texto)` | nada | texto acima da barra de itens (só jogadores) |
| `:run_command(comando)` | booleano | roda um comando como esta entidade (@s e ~ são ela); true se deu certo |
| `:consume_held(quantidade?)` | nada | gasta itens da mão principal |
| `:damage_held(quanto?)` | nada | gasta durabilidade do item da mão principal |
| `:set_offhand_item(item, quantidade?)` | nada | item na mão secundária ("" esvazia) |
| `:damage_offhand(quanto?)` | nada | gasta durabilidade do item da mão secundária |
| `:set_item_cooldown(item, ticks)` | nada | começa o cooldown do item para o jogador (a barra por cima do ícone) |
| `:drop_at(ponto, item, quantidade?)` | nada | solta um item no chão, no ponto |
| `:take_item(item, quantidade?)` | booleano | tira o item do inventário; se não há o bastante, não tira nada e devolve false |
| `:set_item_data(mao, chave, valor)` | nada | guarda um texto no item da mão ("main" ou "off"); vai junto com o item |
| `:set_item_number(mao, chave, valor)` | nada | guarda um número no item da mão ("main" ou "off") |
| `:convert_item(mao, item)` | booleano | troca o item da mão por outro, mantendo quantidade, dados, fotos e nome |
| `:take_photo_into(mao, preto_e_branco?, alcance?, limite?, exposicao?, filtro?)` | booleano | fotografa e guarda a foto como pose no item da mão (um filme); false se ele já tem `limite` poses. `exposicao`: -2 a 2, clareia (+) ou escurece (-); `filtro`: cor de corante ("red", "light_blue"...) que tinge a foto, "" sem filtro |
| `:print_photo(mao, indice, modelo?, nome?)` | booleano | imprime a pose `indice` (1 = a primeira) do item da mão como foto no inventário |
| `:take_photo(modelo?, preto_e_branco?, nome?, alcance?, exposicao?, filtro?)` | booleano | fotografa o que o jogador vê; a foto chega ao inventário em 16 ticks (false se já há uma sendo revelada). `exposicao` e `filtro` como em :take_photo_into() |
| `:photo_list_add(mao, de, limite?)` | booleano | guarda a foto da mão `de` na lista do item da mão `mao` (um álbum); false se `de` não tem uma foto simples ou a lista já tem `limite` fotos |
| `:photo_list_take(mao, indice)` | booleano | tira a foto `indice` (1 = a primeira) da lista do item da mão e dá ao jogador |
| `:show_photo_list(mao, indice, ticks?)` | booleano | mostra no meio da tela, por `ticks`, a foto `indice` da lista do item da mão (chame no on_hold para manter aberta) |
| `:stack_photo(mao, de, limite?, modelo?, nome?)` | booleano | põe a foto da mão `de` embaixo da foto da mão `mao` (pilha); a pilha mostra a de cima e usa `modelo`/`nome` no inventário; false se passaria de `limite` fotos |
| `:unstack_photo(mao)` | booleano | tira a foto de cima da pilha da mão e dá ao jogador (ela volta ao visual de antes) |
| `:place_photo_frames(mao, tamanho?, invisivel?, item_moldura?)` | booleano | pendura a foto da mão onde o jogador olha (parede, chão ou teto) numa moldura de até `tamanho` x `tamanho` blocos (o maior que couber), feita de molduras vanilla fixas; `item_moldura` volta ao desmontar |
| `:glow_photo_frames()` | booleano | a moldura de fotos que o jogador olha passa a brilhar no escuro; false se não há moldura ou ela já brilha |
| `:remove_photo_frames()` | booleano | desmonta a moldura de fotos que o jogador olha: devolve a foto e o item da moldura |
| `:add_chromatic_layer(folha, filme, indice, modelo?, nome?)` | número | imprime a pose `indice` do filme como mais uma camada na folha (1ª vermelho, 2ª verde, 3ª azul); na 3ª a folha vira a foto colorida. Devolve quantas camadas há (0 se falhou) |
| `:copy_photo(mao, modelo?, nome?)` | booleano | dá ao jogador uma cópia da foto da mão (geração + 1); false se o item não é foto |
| `:edit_photo(mao, efeito, modelo?, nome?)` | booleano | muda a foto da mão: efeito "aged" (envelhecida, sépia) ou "black_and_white"; modelo e nome trocam o visual e o nome ("" mantém); false se o item não é foto |
| `:view_from(ponto, alvo, ticks?)` | booleano | a vista do jogador vai para `ponto`, olhando para `alvo`, por `ticks`; ele fica parado enquanto isso (bom para tripés e cenas) |
| `:view_reset()` | nada | a vista volta ao jogador |
| `:show_screen(tela, ticks?)` | nada | mostra uma tela de behavior/screens/ para o jogador |
| `:play_animation(gatilho)` | nada | toca um gatilho de [triggers] dos controls (todos os jogadores veem) |
| `:stop_animation()` | nada | para a animação disparada |
| `:hide_screen(tela)` | nada | esconde a tela |
| `:show_boss_bar(nome, cor?, estilo?)` | nada | barra de chefe no alto da tela, acompanhando a vida; quem está a até 48 blocos vê |
| `:hide_boss_bar()` | nada | tira a barra de chefe deste mob |
| `:toast(titulo, texto?, item?)` | nada | aviso no canto da tela (como uma conquista), com texto e ícone de item opcionais |
| `:set_sidebar(titulo, linhas)` | nada | placar lateral só deste jogador; as linhas vão separadas por "\n" (até 15) |
| `:clear_sidebar()` | nada | tira o placar lateral deste jogador |
| `:show_ui(interface)` | nada | mostra uma interface (HUD) de behavior/interface/ para o jogador |
| `:hide_ui(interface)` | nada | esconde uma interface (HUD) do jogador |
| `:set_ui_value(interface, chave, valor)` | nada | muda um número do [data] da interface só para este jogador |
| `:set_ui_text(interface, chave, texto)` | nada | muda um texto do [data] da interface só para este jogador |
| `:flash(cor, ticks?)` | nada | pisca a tela inteira numa cor |
| `:show_text(texto, ticks?)` | nada | texto grande no meio da tela |
| `:move_to(ponto, velocidade?)` | nada | anda até o ponto (navegação do mob) |
| `:stop()` | nada | para de andar |
| `:look_at(ponto)` | nada | vira cabeça e corpo |
| `:set_target(alvo)` | nada | nil limpa o alvo |
| `:jump()` | nada | pula (só mobs, não jogadores) |
| `:swing()` | nada | balança o braço |
| `:attack(alvo, dano)` | booleano | golpe corpo a corpo; true se feriu |
| `:hurt(dano, tipo_de_dano?)` | booleano | fere esta entidade |
| `:heal(quanto)` | nada | cura essa quantidade de vida |
| `:set_health(vida)` | nada | muda a vida (até a vida máxima) |
| `:add_effect(efeito, ticks?, amplificador?)` | nada | amplificador 0 = nível I |
| `:remove_effect(efeito)` | nada | tira um efeito |
| `:set_fire(ticks)` | nada | põe fogo (0 apaga) |
| `:set_velocity(v)` | nada | troca a velocidade (blocos/tick) |
| `:push(v)` | nada | soma à velocidade |
| `:teleport(ponto)` | nada | teleporta para o ponto |
| `:play_sound(som, volume?, tom?)` | nada | toca um som no lugar da entidade |
| `:particles(particula, quantidade?, espalhar?)` | nada | partículas simples, no meio do corpo |
| `:remove()` | nada | some sem morrer (sem drops) |
| `:kill()` | nada | mata na hora |
| `:add_tag(tag)` | nada | acrescenta uma tag de comando (/tag) |
| `:remove_tag(tag)` | nada | tira uma tag de comando |
| `:set_glowing(ligado)` | nada | contorno brilhante visto através das paredes |
| `:set_invisible(ligado)` | nada | fica invisível |
| `:set_no_gravity(ligado)` | nada | para de cair (flutua) |
| `:extinguish()` | nada | apaga o fogo da entidade |
| `:set_silent(ligado)` | nada | a entidade não faz mais sons (passos, gritos, dano) |
| `:set_invulnerable(ligado)` | nada | não toma dano (só /kill e o vazio ainda matam) |
| `:set_frozen_ticks(ticks)` | nada | muda o congelamento (140 ou mais = tela de gelo e dano do frio) |
| `:eject_passengers()` | nada | derruba todo mundo montado nela |
| `:set_sprinting(ligado)` | nada | começa ou para de correr |
| `:show_name(ligado)` | nada | o nome (:set_name) aparece sempre sobre a cabeça, não só ao olhar |
| `:set_rotation(yaw, pitch?)` | nada | vira para os graus pedidos (mesmos ângulos de :yaw() e :pitch()) |
| `:set_persistent(ligado)` | nada | o mob não some mais quando o jogador vai longe (como um mob com nome) |
| `:set_absorption(pontos)` | nada | muda os corações dourados (absorção), em pontos de vida |
| `:set_weather(tempo, segundos?)` | nada | muda o clima do mundo da entidade: "clear", "rain" ou "thunder", por tantos segundos |
| `:set_xp_level(nivel)` | nada | muda o nível de experiência do jogador |
| `:add_post_effect(filtro)` | nada | liga um filtro de tela de assets/shaders/ no jogador (ou um minecraft:, ex.: "minecraft:creeper") |
| `:remove_post_effect(filtro)` | nada | desliga um filtro de tela do jogador |
| `:clear_post_effects()` | nada | desliga todos os filtros de tela do jogador |
| `:set_world_number(chave, valor)` | nada | guarda um número inteiro no mundo (arredonda) |
| `:add_world_number(chave, quanto?)` | número | soma ao número do mundo e devolve o novo valor |
| `:set_entity_number(chave, valor)` | nada | guarda um número inteiro nesta entidade (arredonda) |
| `:add_entity_number(chave, quanto?)` | número | soma ao número da entidade e devolve o novo valor |
| `:set_player_text(chave, valor)` | nada | guarda um texto no jogador ("" apaga) |
| `:set_block_number(ponto, chave, valor)` | nada | guarda um número inteiro no bloco do ponto (arredonda) |
| `:add_block_number(ponto, chave, quanto?)` | número | soma ao número do bloco e devolve o novo valor |
| `:clear_block_data(ponto)` | nada | apaga todos os números do bloco (os dados não somem sozinhos quando o bloco quebra: chame no on_break) |
| `:set_time(hora)` | nada | muda a hora do dia (0 = manhã, 6000 = meio-dia, 13000 = noite, 18000 = meia-noite) |
| `:strike_lightning(ponto, so_efeito?)` | nada | cai um raio no ponto (so_efeito = true: só luz e som, sem fogo nem dano) |
| `:break_block(ponto, soltar?)` | booleano | quebra o bloco com som e partículas (soltar = false: sem drops); true se quebrou |
| `:set_game_rule(regra, valor)` | booleano | muda uma regra do jogo, como /gamerule (ex.: "keep_inventory", "true"); true se mudou |
| `:fill_blocks(de, ate, bloco)` | booleano | enche a caixa entre os dois pontos com o bloco, como /fill (até 32768 blocos); true se encheu |
| `:drop_xp(ponto, quantidade)` | nada | solta bolinhas de experiência no ponto |
| `:show_title(titulo, subtitulo?, ticks?)` | nada | título grande na tela do jogador, com subtítulo opcional, como /title |
| `:set_spawnpoint(ponto)` | booleano | muda onde o jogador renasce; true se mudou |
| `:clear_inventory(item?)` | booleano | esvazia o inventário do jogador (com um id, tira só esse item), como /clear |
| `:set_gamemode(modo)` | nada | muda o modo de jogo: "survival", "creative", "adventure" ou "spectator" |
| `:set_saturation(valor)` | nada | muda a saturação |
| `:add_exhaustion(quanto)` | nada | cansa o jogador (a cada 4 pontos gasta 1 de saturação ou de fome) |
| `:set_can_fly(ligado)` | nada | deixa o jogador voar como no criativo (false derruba quem voa); volta ao normal ao trocar de modo |
| `:set_selected_slot(espaco)` | nada | troca o espaço escolhido da barra (1 a 9) |
| `:set_equipment(encaixe, item, quantidade?)` | nada | veste ou põe na mão (mobs e jogadores); "" esvazia o encaixe |
| `:set_arrow_count(n)` | nada | muda as flechas presas no corpo |
| `:knockback(forca, de)` | nada | empurrão de golpe para longe do ponto (0.4 = golpe normal; respeita resistência a repulsão) |
| `:set_no_ai(ligado)` | nada | desliga a IA do mob (fica parado como estátua; :move_to não anda enquanto ligado) |
| `:set_block_property(ponto, propriedade, valor)` | booleano | muda uma propriedade do bloco (ex.: "open" para "true"); true se mudou |
| `:rotate_block(ponto)` | booleano | gira o bloco 90° no sentido horário (blocos com "facing" na horizontal); true se girou |
| `:play_sound_at(ponto, som, volume?, tom?)` | nada | toca um som num ponto do mundo (quem está perto ouve) |
| `:fall_block(ponto)` | booleano | faz o bloco do ponto cair como areia; true se caiu |
| `:set_held_name(nome)` | nada | dá um nome ao item da mão principal ("" tira o nome) |
| `:repair_held(quanto)` | nada | conserta o item da mão principal em tantos pontos de durabilidade |
| `:sit(ponto)` | booleano | senta num bloco com seat (como tocar nele); true se sentou |

`?` = opcional. Padrões: `:explode` quebra_blocos = false, fogo = false; `:drop_item` quantidade = 1; `:set_held_item` quantidade = 1; `:particles_at` quantidade = 10, espalhar = vec(0.5, 0.5, 0.5); `:give` quantidade = 1; `:consume_held` quantidade = 1; `:damage_held` quanto = 1; `:set_offhand_item` quantidade = 1; `:damage_offhand` quanto = 1; `:drop_at` quantidade = 1; `:take_item` quantidade = 1; `:take_photo_into` preto_e_branco = false, alcance = 96, limite = 16, exposicao = 0, filtro = ""; `:print_photo` modelo = "", nome = ""; `:take_photo` modelo = "", preto_e_branco = false, nome = "", alcance = 96, exposicao = 0, filtro = ""; `:photo_list_add` limite = 16; `:show_photo_list` ticks = 3; `:stack_photo` limite = 16, modelo = "", nome = ""; `:place_photo_frames` tamanho = 3, invisivel = false, item_moldura = ""; `:add_chromatic_layer` modelo = "", nome = ""; `:copy_photo` modelo = "", nome = ""; `:edit_photo` modelo = "", nome = ""; `:view_from` ticks = 100; `:show_screen` ticks = 40; `:show_boss_bar` cor = "purple", estilo = "progress"; `:toast` texto = "", item = ""; `:flash` ticks = 10; `:show_text` ticks = 60; `:move_to` velocidade = 1; `:hurt` tipo_de_dano = "minecraft:generic"; `:add_effect` ticks = 200, amplificador = 0; `:play_sound` volume = 1, tom = 1; `:particles` quantidade = 10, espalhar = 0.5; `:set_rotation` pitch = 0; `:set_weather` segundos = 300; `:add_world_number` quanto = 1; `:add_entity_number` quanto = 1; `:add_block_number` quanto = 1; `:strike_lightning` so_efeito = false; `:break_block` soltar = true; `:show_title` subtitulo = "", ticks = 70; `:clear_inventory` item = ""; `:set_equipment` quantidade = 1; `:play_sound_at` volume = 1, tom = 1.
