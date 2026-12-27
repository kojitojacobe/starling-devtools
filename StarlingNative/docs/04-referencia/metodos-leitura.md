<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Métodos de entidade: leitura

Leem o mundo sem mudar nada. Só valem em eventos **com acesso ao mundo** (veja
[eventos.md](eventos.md)). `ponto` aceita uma entidade ou um `vec`. Numa entidade
`nil`, devolvem o valor neutro (0, `false`, `""`, `vec(0, 0, 0)`, `nil`).

| Método | Devolve | O que faz | Exemplo |
| --- | --- | --- | --- |
| `:pos()` | vec | posição (pés) | `mob:pos()` |
| `:eye_pos()` | vec | posição dos olhos | `mob:eye_pos()` |
| `:velocity()` | vec | velocidade em blocos/tick | `mob:velocity()` |
| `:distance(ponto)` | número | distância até uma entidade ou vec | `mob:distance(mob:pos())` |
| `:health()` | número | vida atual | `mob:health()` |
| `:max_health()` | número | vida máxima | `mob:max_health()` |
| `:is_alive()` | booleano | está vivo (false se morreu ou sumiu) | `mob:is_alive()` |
| `:type()` | texto | id do tipo, ex.: "minecraft:bee" | `mob:type()` |
| `:is_player()` | booleano | é um jogador | `mob:is_player()` |
| `:on_ground()` | booleano | está pisando no chão | `mob:on_ground()` |
| `:in_water()` | booleano | está dentro da água | `mob:in_water()` |
| `:in_lava()` | booleano | está dentro da lava | `mob:in_lava()` |
| `:on_fire()` | booleano | está pegando fogo | `mob:on_fire()` |
| `:has_tag(tag)` | booleano | tag de comando (/tag) | `mob:has_tag("guarda")` |
| `:can_see(outra)` | booleano | linha de visão livre | `mob:can_see(alvo)` |
| `:target()` | entidade | o alvo atual do mob (ou nil) | `mob:target()` |
| `:time_of_day()` | número | 0 a 24000 | `mob:time_of_day()` |
| `:is_day()` | booleano | é dia no mundo da entidade | `mob:is_day()` |
| `:is_night()` | booleano | é noite no mundo da entidade | `mob:is_night()` |
| `:nearest(tipo, raio?)` | entidade | o mais perto do tipo ("*" = qualquer ser vivo, "player" = jogador), ou nil | `mob:nearest("minecraft:zombie")` |
| `:nearby(tipo, raio?)` | lista | todos do tipo no raio, do mais perto ao mais longe | `mob:nearby("minecraft:zombie")` |
| `:block_at(ponto)` | texto | id do bloco no ponto, ex.: "minecraft:stone" | `mob:block_at(mob:pos())` |
| `:is_raining()` | booleano | chove onde a entidade está | `mob:is_raining()` |
| `:is_thundering()` | booleano | tempestade com raios no mundo | `mob:is_thundering()` |
| `:biome()` | texto | bioma onde a entidade está, ex.: "minecraft:plains" | `mob:biome()` |
| `:dimension()` | texto | ex.: "minecraft:overworld" | `mob:dimension()` |
| `:attribute(atributo)` | número | valor final do atributo, ex.: "minecraft:movement_speed" | `mob:attribute("minecraft:movement_speed")` |
| `:offhand_item()` | texto | item na mão secundária ("minecraft:air" se vazia) | `mob:offhand_item()` |
| `:count_item(item)` | número | quantos desse item o jogador tem no inventário | `jogador:count_item("minecraft:diamond")` |
| `:item_data(mao, chave)` | texto | texto guardado no item da mão ("main" ou "off"); "" se não tem | `mob:item_data("main", "visitas")` |
| `:item_number(mao, chave)` | número | número guardado no item da mão ("main" ou "off"); 0 se não tem | `mob:item_number("main", "visitas")` |
| `:photo_count(mao)` | número | quantas fotos (poses) o item da mão guarda ("main" ou "off") | `mob:photo_count("main")` |
| `:photo_list_count(mao)` | número | quantas fotos a lista do item da mão guarda (álbum, pilha) | `mob:photo_list_count("main")` |
| `:photo_generation(mao)` | número | geração da foto da mão: 0 original, 1 cópia, 2 cópia de cópia; -1 se não é foto | `mob:photo_generation("main")` |
| `:item_cooldown(item)` | booleano | o jogador está no cooldown desse item | `jogador:item_cooldown("minecraft:diamond")` |
| `:held_item()` | texto | item na mão principal ("minecraft:air" se vazia) | `mob:held_item()` |
| `:look_dir()` | vec | para onde olha (vetor de comprimento 1) | `mob:look_dir()` |
| `:looking_at(distancia?)` | vec | centro do bloco que olha (ou o fim do alcance) | `mob:looking_at()` |
| `:held_count()` | número | quantos itens há na mão principal | `mob:held_count()` |
| `:is_sleeping()` | booleano | dormindo numa cama | `mob:is_sleeping()` |
| `:gamemode()` | texto | "survival", "creative", "adventure" ou "spectator" ("" se não é jogador) | `jogador:gamemode()` |
| `:block_property(ponto, propriedade)` | texto | propriedade do bloco: "facing" de uma cama dá "north"...; "" se não tem | `mob:block_property(mob:pos(), "facing")` |
| `:can_see_sky(ponto)` | booleano | o céu aparece daquele ponto | `mob:can_see_sky(mob:pos())` |
| `:effect_level(efeito)` | número | nível do efeito (1 = I), 0 se não tem | `mob:effect_level("minecraft:speed")` |
| `:effect_time(efeito)` | número | ticks que faltam do efeito, 0 se não tem | `mob:effect_time("minecraft:speed")` |
| `:has_effect(efeito)` | booleano | tem o efeito agora | `mob:has_effect("minecraft:speed")` |
| `:is_crouching()` | booleano | agachado (jogadores) | `mob:is_crouching()` |
| `:in_remote_view()` | booleano | o jogador está vendo por outro ponto (:view_from) agora? | `jogador:in_remote_view()` |
| `:name()` | texto | nome como o jogo mostra (jogador, nome dado ou o do tipo) | `mob:name()` |
| `:food()` | número | fome do jogador, 0 a 20 | `jogador:food()` |
| `:xp_level()` | número | nível de experiência do jogador | `jogador:xp_level()` |
| `:air()` | número | ar debaixo d'água, em ticks (300 = cheio) | `mob:air()` |
| `:is_sprinting()` | booleano | correndo | `mob:is_sprinting()` |
| `:is_swimming()` | booleano | nadando (jogadores) | `mob:is_swimming()` |
| `:is_baby()` | booleano | é filhote | `mob:is_baby()` |
| `:vehicle()` | entidade | em que está montado (ou nil) | `mob:vehicle()` |
| `:block_light(ponto)` | número | luz de tochas e blocos no ponto, 0 a 15 | `mob:block_light(mob:pos())` |
| `:sky_light(ponto)` | número | luz do céu no ponto, 0 a 15 (não muda com a hora) | `mob:sky_light(mob:pos())` |
| `:fall_distance()` | número | quantos blocos já caiu desde que saiu do chão (0 no chão) | `mob:fall_distance()` |
| `:under_water()` | booleano | a cabeça está debaixo d'água | `mob:under_water()` |
| `:frozen_ticks()` | número | ticks de congelamento (neve fofa); a partir de 140 o frio dá dano | `mob:frozen_ticks()` |
| `:has_passengers()` | booleano | alguém está montado nela | `mob:has_passengers()` |
| `:is_invisible()` | booleano | está invisível | `mob:is_invisible()` |
| `:is_glowing()` | booleano | tem o contorno brilhante | `mob:is_glowing()` |
| `:is_silent()` | booleano | está sem sons (:set_silent) | `mob:is_silent()` |
| `:is_riding()` | booleano | está montado em algo | `mob:is_riding()` |
| `:ticks_lived()` | número | ticks desde que a entidade apareceu no mundo carregado | `mob:ticks_lived()` |
| `:fire_ticks()` | número | ticks de fogo que faltam (0 ou menos = sem fogo) | `mob:fire_ticks()` |
| `:yaw()` | número | para que lado olha, em graus (0 = sul, 90 = oeste, 180 = norte, -90 = leste) | `mob:yaw()` |
| `:pitch()` | número | inclinação do olhar em graus (-90 = para cima, 90 = para baixo) | `mob:pitch()` |
| `:hit_wall()` | booleano | bateu numa parede no último movimento | `mob:hit_wall()` |
| `:absorption()` | número | corações dourados (absorção), em pontos de vida | `mob:absorption()` |
| `:is_blocking()` | booleano | está defendendo com o escudo levantado | `mob:is_blocking()` |
| `:day()` | número | quantos dias já passaram no mundo (começa em 0) | `mob:day()` |
| `:difficulty()` | texto | dificuldade do mundo: "peaceful", "easy", "normal" ou "hard" | `mob:difficulty()` |
| `:selected_slot()` | número | espaço escolhido na barra de itens, 1 a 9 (0 se não é jogador) | `jogador:selected_slot()` |
| `:has_hidden_photo()` | booleano | o jogador tem uma foto guardada por :take_photo_from() | `jogador:has_hidden_photo()` |
| `:render_stat(contador)` | número | quanto os modelos do Blockbench deste mod custaram no último segundo, no aparelho de quem joga sozinho ou abriu o mundo (0 num servidor dedicado) | `mob:render_stat("faces")` |
| `:variant()` | texto | a aparência do mob agora ("default" se for a normal) | `mob:variant()` |
| `:layer(camada)` | texto | a opção ligada nessa camada ("" se nenhuma) | `mob:layer("saddle")` |
| `:post_effect_strength(filtro)` | número | a força atual do filtro, de 0 (desligado) a 1 | `jogador:post_effect_strength("meu_filtro")` |
| `:has_post_effect(filtro)` | booleano | o filtro está ligado agora, em qualquer força | `jogador:has_post_effect("meu_filtro")` |
| `:world_number(chave)` | número | número inteiro guardado no mundo (vale para todo mundo, salva com o save); 0 se não existe | `mob:world_number("visitas")` |
| `:entity_number(chave)` | número | número inteiro guardado nesta entidade (salva com ela); 0 se não existe | `mob:entity_number("visitas")` |
| `:player_text(chave)` | texto | texto guardado no jogador (sobrevive à morte e ao sair do jogo); "" se não existe | `jogador:player_text("visitas")` |
| `:block_number(ponto, chave)` | número | número inteiro guardado no bloco do ponto (salva com o mundo); 0 se não existe | `mob:block_number(mob:pos(), "visitas")` |
| `:game_time()` | número | ticks desde que o mundo foi criado (não volta ao dormir) | `mob:game_time()` |
| `:sea_level()` | número | altura do nível do mar (63 no mundo normal) | `mob:sea_level()` |
| `:is_hardcore()` | booleano | o mundo está no modo hardcore | `mob:is_hardcore()` |
| `:game_rule_on(regra)` | booleano | regra do jogo ligada? ex.: "keep_inventory" (false se não existe) | `mob:game_rule_on("keep_inventory")` |
| `:game_rule_number(regra)` | número | valor de uma regra numérica, ex.: "random_tick_speed" (0 se não existe) | `mob:game_rule_number("random_tick_speed")` |
| `:is_raining_here()` | booleano | está chovendo em cima da entidade (false em deserto, neve ou debaixo de teto) | `mob:is_raining_here()` |
| `:looking_at_entity(alcance?)` | entidade | a entidade que esta entidade está olhando, até o alcance (parede bloqueia); nil se nenhuma | `mob:looking_at_entity()` |
| `:is_creative()` | booleano | o jogador está no criativo | `jogador:is_creative()` |
| `:is_spectator()` | booleano | o jogador está no espectador | `jogador:is_spectator()` |
| `:saturation()` | número | saturação da fome (0 a 20; gasta antes da barra) | `jogador:saturation()` |
| `:xp_total()` | número | experiência total juntada (pontos, não níveis) | `jogador:xp_total()` |
| `:is_flying()` | booleano | o jogador está voando (criativo ou :set_can_fly) | `jogador:is_flying()` |
| `:inventory_item(espaco)` | texto | item de um espaço do inventário (1-9 = barra, 10-36 = resto); "minecraft:air" se vazio | `jogador:inventory_item(1)` |
| `:equipment(encaixe)` | texto | o que veste ou segura: "head", "chest", "legs", "feet", "main" ou "off"; "minecraft:air" se nada | `mob:equipment("head")` |
| `:arrow_count()` | número | flechas presas no corpo | `mob:arrow_count()` |
| `:is_gliding()` | booleano | está planando de élitro | `mob:is_gliding()` |
| `:is_climbing()` | booleano | está subindo escada, cipó ou andaime | `mob:is_climbing()` |
| `:last_attacker()` | entidade | quem bateu nela por último (ou nil) | `mob:last_attacker()` |
| `:is_tamed()` | booleano | é um animal domado | `mob:is_tamed()` |
| `:owner()` | entidade | dono (animal domado, flecha, projétil) ou nil | `mob:owner()` |
| `:uuid()` | texto | identificador fixo da entidade, ex.: "1f3a...-..." (não muda ao recarregar) | `mob:uuid()` |
| `:facing()` | texto | para que lado olha: "north", "south", "east" ou "west" | `mob:facing()` |
| `:is_powered(ponto)` | booleano | o bloco recebe sinal de redstone de algum vizinho | `mob:is_powered(mob:pos())` |
| `:redstone_power(ponto)` | número | força do sinal de redstone mais forte que chega ao ponto (0 a 15) | `mob:redstone_power(mob:pos())` |
| `:is_air(ponto)` | booleano | o ponto está vazio (ar) | `mob:is_air(mob:pos())` |
| `:light_level(ponto)` | número | luz no ponto (0 a 15): a maior entre a de blocos e a do céu, sem contar a hora do dia | `mob:light_level(mob:pos())` |
| `:held_damage()` | número | quanto o item da mão principal já se gastou (0 = novo) | `mob:held_damage()` |
| `:held_max_damage()` | número | durabilidade total do item da mão principal (0 se ele não gasta) | `mob:held_max_damage()` |
| `:held_name()` | texto | nome dado ao item da mão principal (bigorna ou :set_held_name); "" se não tem | `jogador:held_name()` |
| `:distance_to(ponto)` | número | distância até um ponto | `mob:distance_to(mob:pos())` |
| `:biome_at(ponto)` | texto | bioma de um ponto, ex.: "minecraft:desert" | `mob:biome_at(mob:pos())` |
| `:xp_progress()` | número | quanto da barra de experiência está cheia (0 a 1) | `jogador:xp_progress()` |
| `:is_moving()` | booleano | está andando na horizontal | `mob:is_moving()` |
| `:is_seated()` | booleano | está sentado num bloco com seat deste mod | `mob:is_seated()` |
| `:block_pos()` | vec | posição do bloco onde a entidade está (números inteiros) | `mob:block_pos()` |
| `:previous_pos()` | vec | posição no tick anterior | `mob:previous_pos()` |
| `:body_yaw()` | número | direção do corpo, em graus (a da cabeça é :head_yaw) | `mob:body_yaw()` |
| `:head_yaw()` | número | direção da cabeça, em graus | `mob:head_yaw()` |
| `:width()` | número | largura da entidade, em blocos | `mob:width()` |
| `:height()` | número | altura da entidade, em blocos | `mob:height()` |
| `:eye_height()` | número | altura dos olhos a partir dos pés, em blocos | `mob:eye_height()` |
| `:pose()` | texto | pose atual: "standing", "crouching", "swimming", "sleeping", "gliding"... | `mob:pose()` |
| `:is_sitting()` | booleano | está sentado (gato, lobo, raposa, panda, camelo) | `mob:is_sitting()` |
| `:hit_vertical()` | booleano | bateu no chão ou no teto no último movimento | `mob:hit_vertical()` |
| `:block_below()` | texto | id do bloco em que pisa, ex.: "minecraft:grass_block" | `mob:block_below()` |
| `:block_below_pos()` | vec | posição do bloco em que pisa | `mob:block_below_pos()` |
| `:max_air()` | número | ar máximo, em ticks (300 no jogador) | `mob:max_air()` |
| `:damage_cooldown()` | número | ticks de proteção depois de levar dano (começa em 20) | `mob:damage_cooldown()` |
| `:is_invulnerable()` | booleano | não leva dano (:set_invulnerable) | `mob:is_invulnerable()` |
| `:is_fire_immune()` | booleano | fogo e lava não machucam | `mob:is_fire_immune()` |
| `:has_gravity()` | booleano | cai como as outras entidades (:set_no_gravity desliga) | `mob:has_gravity()` |
| `:custom_name()` | texto | nome dado à entidade (etiqueta ou :set_name); "" se não tem | `mob:custom_name()` |
| `:is_name_visible()` | booleano | o nome aparece de qualquer distância (:show_name) | `mob:is_name_visible()` |
| `:category()` | texto | grupo do tipo: "monster", "creature", "ambient", "water_creature", "misc"... | `mob:category()` |
| `:portal_cooldown()` | número | ticks até poder usar um portal de novo | `mob:portal_cooldown()` |
| `:root_vehicle()` | entidade | a montaria de baixo de todas (ou nil se não está montada) | `mob:root_vehicle()` |
| `:passengers()` | lista | quem está montado nela | `mob:passengers()` |
| `:driver()` | entidade | quem dirige a montaria (ou nil) | `mob:driver()` |
| `:shares_vehicle(outra)` | booleano | as duas estão na mesma montaria | `mob:shares_vehicle(alvo)` |
| `:leash_holder()` | entidade | quem segura o laço (ou nil; numa cerca também é nil) | `mob:leash_holder()` |
| `:is_leashed()` | booleano | está presa por um laço, na mão de alguém ou numa cerca | `mob:is_leashed()` |
| `:gliding_ticks()` | número | há quantos ticks está planando | `mob:gliding_ticks()` |
| `:last_victim()` | entidade | o último ser vivo em que bateu (ou nil) | `mob:last_victim()` |
| `:kill_credit()` | entidade | quem levaria o crédito se morresse agora (ou nil) | `mob:kill_credit()` |
| `:attribute_base(atributo)` | número | valor base do atributo, sem os modificadores (:attribute dá o final) | `mob:attribute_base("minecraft:movement_speed")` |
| `:has_modifier(atributo, nome)` | booleano | tem o modificador posto com :add_modifier | `mob:has_modifier("minecraft:movement_speed", "bonus")` |
| `:is_using_item()` | booleano | está comendo, puxando o arco ou levantando o escudo | `mob:is_using_item()` |
| `:use_ticks_left()` | número | ticks que faltam para terminar de usar o item (0 se não usa) | `mob:use_ticks_left()` |
| `:xp_to_next_level()` | número | pontos de experiência que o nível atual pede | `jogador:xp_to_next_level()` |
| `:item_cooldown_left(item)` | número | quanto falta da espera do item, de 1 (começou) a 0 (pronto) | `jogador:item_cooldown_left("minecraft:diamond")` |
| `:attack_charge()` | número | carga do ataque, de 0 a 1 (1 = golpe com força total) | `jogador:attack_charge()` |
| `:can_harm(outro)` | booleano | pode machucar o outro jogador (PvP e times) | `jogador:can_harm(alvo)` |
| `:can_reach(alvo)` | booleano | a entidade está ao alcance da mão | `jogador:can_reach(alvo)` |
| `:can_harvest(ponto)` | booleano | a ferramenta da mão consegue tirar item do bloco | `jogador:can_harvest(mob:pos())` |
| `:ender_item(espaco)` | texto | item no espaço (1 a 27) do baú do Ender ("minecraft:air" se vazio) | `jogador:ender_item(1)` |
| `:fly_speed()` | número | velocidade de voo (0.05 é a normal) | `jogador:fly_speed()` |
| `:can_fly()` | booleano | pode voar (criativo, espectador ou :set_can_fly) | `jogador:can_fly()` |
| `:stat(tipo, id)` | número | estatística do jogador: tipo "mined" com o id do bloco, "custom" com "minecraft:jump"... | `jogador:stat("custom", "minecraft:jump")` |
| `:has_advancement(conquista)` | booleano | completou a conquista, ex.: "minecraft:story/mine_stone" | `jogador:has_advancement("minecraft:story/mine_stone")` |
| `:knows_recipe(receita)` | booleano | já descobriu a receita | `jogador:knows_recipe("minecraft:torch")` |
| `:language()` | texto | idioma do jogo do jogador, ex.: "pt_br" | `jogador:language()` |
| `:ping()` | número | atraso da conexão, em milissegundos | `jogador:ping()` |
| `:permission_level()` | número | nível de operador, de 0 a 4 (2 ou mais usa comandos) | `jogador:permission_level()` |
| `:last_death_pos()` | vec | onde morreu pela última vez (vec(0, 0, 0) se nunca) | `jogador:last_death_pos()` |
| `:last_death_dimension()` | texto | dimensão da última morte ("" se nunca morreu) | `jogador:last_death_dimension()` |
| `:respawn_pos()` | vec | onde vai renascer: a cama, a âncora ou o começo do mundo | `jogador:respawn_pos()` |
| `:inventory_count(espaco)` | número | quantos itens há no espaço (1 a 36) | `jogador:inventory_count(1)` |
| `:empty_slots()` | número | quantos dos 36 espaços do inventário estão vazios | `jogador:empty_slots()` |
| `:held_enchantment(encantamento)` | número | nível do encantamento no item da mão (0 se não tem) | `mob:held_enchantment("minecraft:sharpness")` |
| `:held_lore()` | texto | descrição do item da mão (linhas separadas por \n) | `mob:held_lore()` |
| `:item_has_tag(item, tag)` | booleano | o item está na tag, ex.: "minecraft:planks" | `mob:item_has_tag("minecraft:diamond", "minecraft:planks")` |
| `:surface_y(ponto)` | número | altura livre acima do bloco mais alto naquela coluna (0 se não está carregada) | `mob:surface_y(mob:pos())` |
| `:min_y()` | número | o bloco mais baixo da dimensão (-64 no mundo normal) | `mob:min_y()` |
| `:max_y()` | número | o bloco mais alto da dimensão (319 no mundo normal) | `mob:max_y()` |
| `:seed()` | texto | semente do mundo, como texto | `mob:seed()` |
| `:is_loaded(ponto)` | booleano | aquela parte do mundo está carregada | `mob:is_loaded(mob:pos())` |
| `:is_village(ponto)` | booleano | o ponto fica numa vila | `mob:is_village(mob:pos())` |
| `:local_difficulty(ponto)` | número | dificuldade local, de 0 a 6.75 (sobe com o tempo jogado na região) | `mob:local_difficulty(mob:pos())` |
| `:rain_level()` | número | força da chuva agora, de 0 a 1 | `mob:rain_level()` |
| `:world_spawn()` | vec | ponto de início do mundo | `mob:world_spawn()` |
| `:find_biome(bioma, raio?)` | vec | o bioma mais perto (até 6400 blocos; é pesado, não use a cada tick); vec(0, 0, 0) se não achou | `mob:find_biome("minecraft:desert")` |
| `:find_structure(estrutura, raio?)` | vec | a estrutura mais perto, como /locate (raio de 0 a 100; é pesado, não use a cada tick); vec(0, 0, 0) se não achou | `mob:find_structure("minecraft:village_plains")` |
| `:in_structure(ponto, estrutura)` | booleano | o ponto fica dentro da estrutura | `mob:in_structure(mob:pos(), "minecraft:village_plains")` |
| `:biome_temperature(ponto)` | número | temperatura do bioma (deserto 2, planície 0.8, neve 0 ou menos) | `mob:biome_temperature(mob:pos())` |
| `:biome_has_tag(ponto, tag)` | booleano | o bioma do ponto está na tag, ex.: "minecraft:is_forest" | `mob:biome_has_tag(mob:pos(), "minecraft:is_forest")` |
| `:border_size()` | número | largura da borda do mundo, em blocos | `mob:border_size()` |
| `:border_center()` | vec | centro da borda do mundo (y é sempre 0) | `mob:border_center()` |
| `:inside_border(ponto)` | booleano | o ponto está dentro da borda do mundo | `mob:inside_border(mob:pos())` |
| `:block_has_tag(ponto, tag)` | booleano | o bloco está na tag, ex.: "minecraft:logs" | `mob:block_has_tag(mob:pos(), "minecraft:logs")` |
| `:container_size(ponto)` | número | quantos espaços tem o baú (ou outro bloco que guarda itens); 0 se não guarda | `mob:container_size(mob:pos())` |
| `:container_item(ponto, espaco)` | texto | item no espaço do baú, a partir de 1 ("minecraft:air" se vazio) | `mob:container_item(mob:pos(), 1)` |
| `:container_count(ponto, espaco)` | número | quantos itens há no espaço do baú, a partir de 1 | `mob:container_count(mob:pos(), 1)` |
| `:count_container_item(ponto, item)` | número | quantos desse item há no baú inteiro | `mob:count_container_item(mob:pos(), "minecraft:diamond")` |
| `:block_state(ponto)` | texto | bloco com as propriedades, ex.: "minecraft:oak_log[axis=y]" | `mob:block_state(mob:pos())` |
| `:is_sturdy(ponto)` | booleano | dá para apoiar algo em cima do bloco (tocha, trilho) | `mob:is_sturdy(mob:pos())` |
| `:count_blocks(de, ate, bloco)` | número | quantos blocos desse tipo há na área (até 32768 blocos; maior que isso dá 0) | `mob:count_blocks(mob:pos(), mob:pos(), "minecraft:stone")` |
| `:find_block(bloco, raio?)` | vec | centro do bloco mais perto desse tipo (raio até 16); vec(0, 0, 0) se não achou | `mob:find_block("minecraft:stone")` |
| `:fluid_at(ponto)` | texto | fluido no ponto: "minecraft:water", "minecraft:lava" ou "" (vale em bloco alagado) | `mob:fluid_at(mob:pos())` |
| `:fluid_amount(ponto)` | número | quanto fluido há no ponto, de 0 a 8 | `mob:fluid_amount(mob:pos())` |
| `:is_fluid_source(ponto)` | booleano | é uma fonte de fluido (não água corrente) | `mob:is_fluid_source(mob:pos())` |
| `:fluid_flow(ponto)` | vec | para onde a correnteza empurra | `mob:fluid_flow(mob:pos())` |
| `:clear_line(de, ate)` | booleano | não há bloco sólido entre os dois pontos | `mob:clear_line(mob:pos(), mob:pos())` |
| `:ray_hit(de, ate)` | vec | onde a linha entre os pontos bate num bloco (o segundo ponto, se não bate) | `mob:ray_hit(mob:pos(), mob:pos())` |
| `:has_path(de, ate)` | booleano | há caminho a pé entre os dois pontos, abrindo portas de madeira | `mob:has_path(mob:pos(), alvo:pos())` |
| `:has_space(ponto, largura?, altura?)` | booleano | cabe algo desse tamanho no ponto (o padrão é o de um jogador) | `mob:has_space(mob:pos())` |
| `:entities_at(ponto, tipo, raio?)` | lista | entidades do tipo em volta de um ponto, da mais perto à mais longe | `mob:entities_at(mob:pos(), "minecraft:zombie")` |
| `:event_pos()` | vec | onde aconteceu o que disparou a função (a posição da entidade, se o gatilho não diz o lugar) | `mob:event_pos()` |
| `:event_id()` | texto | o id que o gatilho conta: bloco, item, mob, efeito ou dano ("" se não conta nenhum) | `mob:event_id()` |
| `:event_value()` | número | o número que o gatilho conta: dano, quantidade, distância, nível (0 se não conta nenhum) | `mob:event_value()` |
| `:players()` | lista | todos os jogadores do servidor, em qualquer dimensão | `mob:players()` |
| `:player_count()` | número | quantos jogadores estão no servidor | `mob:player_count()` |
| `:is_aggressive()` | booleano | o mob está em postura de ataque | `mob:is_aggressive()` |
| `:has_ai()` | booleano | a IA do mob está ligada (:set_no_ai desliga) | `mob:has_ai()` |
| `:is_navigating()` | booleano | o mob está seguindo um caminho | `mob:is_navigating()` |
| `:has_home()` | booleano | o mob tem uma casa (:set_home) | `mob:has_home()` |
| `:home_pos()` | vec | centro da casa do mob (vec(0, 0, 0) se não tem) | `mob:home_pos()` |
| `:in_home(ponto)` | booleano | o ponto está na área da casa do mob (sempre true se ele não tem casa) | `mob:in_home(mob:pos())` |
| `:can_pick_up_items()` | booleano | o mob pega itens do chão | `mob:can_pick_up_items()` |
| `:is_left_handed()` | booleano | a mão principal é a esquerda | `mob:is_left_handed()` |
| `:is_persistent()` | booleano | o mob não some quando fica longe (:set_persistent) | `mob:is_persistent()` |
| `:equipment_drop_chance(encaixe)` | número | chance de soltar a peça ao morrer, de 0 a 1 (mais de 1 = solta sem gastar) | `mob:equipment_drop_chance("head")` |
| `:in_melee_range(alvo)` | booleano | o alvo está ao alcance do golpe do mob | `mob:in_melee_range(alvo)` |
| `:arrow_damage()` | número | dano base da flecha (2 na normal) | `mob:arrow_damage()` |
| `:profession()` | texto | profissão do aldeão, ex.: "minecraft:farmer" ("" se não é aldeão) | `mob:profession()` |
| `:villager_level()` | número | nível do aldeão, de 1 a 5 (0 se não é aldeão) | `mob:villager_level()` |
| `:villager_type()` | texto | roupa do aldeão pelo bioma, ex.: "minecraft:desert" | `mob:villager_type()` |
| `:ground_item()` | texto | id do item, quando a entidade é um item no chão ("" se não é) | `mob:ground_item()` |
| `:ground_item_count()` | número | quantos itens há na pilha do chão | `mob:ground_item_count()` |
| `:team()` | texto | time em que está ("" se nenhum) | `mob:team()` |
| `:is_food(item)` | booleano | o item é comida (também as de outros mods) | `mob:is_food("minecraft:bread")` |
| `:food_value(item)` | número | quantos pontos de fome a comida dá (pão: 5); 0 se não é comida | `mob:food_value("minecraft:bread")` |
| `:food_saturation(item)` | número | quanta saturação a comida dá (pão: 6) | `mob:food_saturation("minecraft:bread")` |
| `:can_always_eat(item)` | booleano | dá para comer mesmo sem fome, como a maçã dourada | `mob:can_always_eat("minecraft:golden_apple")` |
| `:eat_seconds(item)` | número | quantos segundos leva para comer ou beber o item; 0 se não dá | `mob:eat_seconds("minecraft:bread")` |
| `:food_remainder(item)` | texto | o que sobra depois de comer, ex.: "minecraft:bowl"; "minecraft:air" se nada | `mob:food_remainder("minecraft:mushroom_stew")` |
| `:food_has_effect(item, efeito)` | booleano | consumir o item pode dar esse efeito | `mob:food_has_effect("minecraft:spider_eye", "minecraft:poison")` |
| `:is_drink(item)` | booleano | o item é de beber (leite, frasco de mel, poção) | `mob:is_drink("minecraft:milk_bucket")` |
| `:is_meat(item)` | booleano | o item é carne (a lista dos lobos: tag minecraft:meat) | `mob:is_meat("minecraft:beef")` |
| `:is_fish(item)` | booleano | o item é peixe (tag minecraft:fishes) | `mob:is_fish("minecraft:cod")` |
| `:is_raw_food(item)` | booleano | o item vira comida quando é assado | `mob:is_raw_food("minecraft:beef")` |
| `:is_cooked_food(item)` | booleano | o item é uma comida que sai do defumador | `mob:is_cooked_food("minecraft:cooked_beef")` |
| `:is_animal_food(item, animal)` | booleano | o animal come esse item | `mob:is_animal_food("minecraft:wheat", "minecraft:cow")` |
| `:eats(item)` | booleano | este mob come o item (para seguir e se reproduzir) | `mob:eats("minecraft:wheat")` |
| `:cooked_item(item)` | texto | no que a comida crua se transforma; "minecraft:air" se não dá para assar | `mob:cooked_item("minecraft:beef")` |
| `:cook_seconds(item)` | número | segundos para assar no defumador (ou na fogueira, se só ela assa) | `mob:cook_seconds("minecraft:beef")` |
| `:cook_xp(item)` | número | experiência que assar um item dá | `mob:cook_xp("minecraft:beef")` |
| `:smelted_item(item)` | texto | no que a fornalha transforma o item; "minecraft:air" se em nada | `mob:smelted_item("minecraft:raw_iron")` |
| `:burn_seconds(item)` | número | segundos que o item queima como combustível (carvão: 80); 0 se não queima | `mob:burn_seconds("minecraft:coal")` |
| `:compost_chance(item)` | número | chance (0 a 1) de o item subir o nível da composteira | `mob:compost_chance("minecraft:wheat")` |
| `:needs_food()` | booleano | a barra de fome não está cheia | `jogador:needs_food()` |
| `:can_eat(item)` | booleano | o jogador consegue comer o item agora | `jogador:can_eat("minecraft:bread")` |
| `:can_sprint()` | booleano | tem fome suficiente para correr (mais de 6) | `jogador:can_sprint()` |
| `:exhaustion()` | número | cansaço acumulado (0 a 40); a cada 4 o jogo gasta saturação ou fome | `jogador:exhaustion()` |
| `:missing_food()` | número | quantos pontos faltam para encher a fome | `jogador:missing_food()` |
| `:food_percent()` | número | a fome de 0 a 100, pronta para uma barra | `jogador:food_percent()` |
| `:is_starving()` | booleano | a fome chegou a 0 (o jogador perde vida) | `jogador:is_starving()` |
| `:is_hungry()` | booleano | a fome está em 6 ou menos (não corre mais) | `jogador:is_hungry()` |
| `:holds_food(mao?)` | booleano | segura uma comida | `mob:holds_food()` |
| `:held_food_value(mao?)` | número | pontos de fome da comida da mão | `mob:held_food_value()` |
| `:is_eating()` | booleano | está comendo ou bebendo um alimento agora | `mob:is_eating()` |
| `:eating_item()` | texto | o alimento que está comendo; "minecraft:air" se nenhum | `mob:eating_item()` |
| `:eat_seconds_left()` | número | segundos que faltam para terminar de comer | `mob:eat_seconds_left()` |
| `:has_food()` | booleano | tem alguma comida no inventário | `jogador:has_food()` |
| `:count_food()` | número | quantos itens de comida tem no inventário | `jogador:count_food()` |
| `:total_food_value()` | número | pontos de fome de toda a comida do inventário somada | `jogador:total_food_value()` |
| `:best_food()` | texto | a comida do inventário que mais alimenta; "minecraft:air" se não há | `jogador:best_food()` |
| `:weakest_food()` | texto | a comida do inventário que menos alimenta; "minecraft:air" se não há | `jogador:weakest_food()` |
| `:crop_age(ponto)` | número | idade da plantação no ponto (trigo: 0 a 7) | `mob:crop_age(mob:pos())` |
| `:crop_max_age(ponto)` | número | a última idade dessa plantação; 0 se o bloco não cresce | `mob:crop_max_age(mob:pos())` |
| `:is_crop_mature(ponto)` | booleano | a plantação está pronta para colher | `mob:is_crop_mature(mob:pos())` |
| `:cake_slices(ponto)` | número | fatias que sobram no bolo (0 a 7) | `mob:cake_slices(mob:pos())` |
| `:honey_level(ponto)` | número | mel da colmeia ou do ninho (0 a 5; com 5 dá para colher) | `mob:honey_level(mob:pos())` |
| `:compost_level(ponto)` | número | nível da composteira (0 a 8; com 8 tem farinha de osso) | `mob:compost_level(mob:pos())` |
| `:cauldron_level(ponto)` | número | nível do caldeirão com água ou neve (0 a 3) | `mob:cauldron_level(mob:pos())` |
| `:is_lit(ponto)` | booleano | a fogueira, a fornalha ou a vela está acesa | `mob:is_lit(mob:pos())` |
| `:move_input()` | vec | o que o jogador aperta para andar, de -1 a 1: x = direita (negativo: esquerda), y = 1 com o pulo apertado, z = frente (negativo: trás); serve para pilotar uma montaria, e vale também no toque | `local aperta = jogador:move_input()` |
| `:is_jumping()` | booleano | está no meio de um pulo | `mob:is_jumping()` |
| `:can_breathe_underwater()` | booleano | respira debaixo d'água | `mob:can_breathe_underwater()` |
| `:can_freeze()` | booleano | congela na neve fofa (couro no corpo protege) | `mob:can_freeze()` |
| `:stinger_count()` | número | ferrões de abelha presos no corpo | `mob:stinger_count()` |
| `:sleeping_pos()` | vec | o centro da cama onde dorme (vec(0, 0, 0) acordado) | `mob:sleeping_pos()` |
| `:is_immune_to_effect(efeito)` | booleano | não pega esse efeito (ex.: aranha e veneno) | `mob:is_immune_to_effect("minecraft:speed")` |
| `:effect_count()` | número | quantos efeitos de poção estão ativos | `mob:effect_count()` |
| `:effect_at(indice)` | texto | o id do efeito ativo na posição (1 é o primeiro; "" se não há) | `mob:effect_at(1)` |
| `:is_immune_to_damage(dano)` | booleano | não sofre esse tipo de dano | `mob:is_immune_to_damage("minecraft:fall")` |
| `:eye_fluid()` | texto | o líquido onde estão os olhos ("" fora de líquido) | `mob:eye_fluid()` |
| `:has_collision()` | booleano | bate nos blocos (false = atravessa paredes) | `mob:has_collision()` |
| `:invulnerable_ticks()` | número | ticks que faltam da proteção que a entidade tem ao nascer | `mob:invulnerable_ticks()` |
| `:up_dir()` | vec | a direção que é "para cima" para quem olha pelos olhos dela | `mob:up_dir()` |
| `:turned()` | número | quantos graus o mob girou no último tick (negativo = para a esquerda; 0 em jogadores) | `mob:turned()` |
| `:watchers()` | lista | os jogadores que recebem esta entidade (estão perto o bastante para vê-la) | `mob:watchers()` |
| `:all_passengers()` | lista | todos os que estão em cima dela, também os montados em outros passageiros | `mob:all_passengers()` |
| `:is_host()` | booleano | é o dono do mundo (quem abriu o jogo) | `jogador:is_host()` |
| `:may_build()` | booleano | pode quebrar e pôr blocos (false na aventura e no espectador) | `jogador:may_build()` |
| `:can_use_commands()` | booleano | tem permissão para comandos e blocos de comando | `jogador:can_use_commands()` |
| `:sleep_ticks()` | número | há quantos ticks está deitado na cama (100 = sono profundo) | `jogador:sleep_ticks()` |
| `:is_sleep_ignored()` | booleano | está fora da conta de quem precisa dormir | `jogador:is_sleep_ignored()` |
| `:previous_gamemode()` | texto | o modo de jogo de antes ("" se nunca mudou) | `jogador:previous_gamemode()` |
| `:nickname()` | texto | o apelido dado por :set_nickname ("" sem apelido) | `jogador:nickname()` |
| `:recipe_count()` | número | quantas receitas o jogador já descobriu | `jogador:recipe_count()` |
| `:can_float()` | booleano | sabe boiar e nadar | `mob:can_float()` |
| `:can_open_doors()` | booleano | abre portas no caminho | `mob:can_open_doors()` |
| `:navigation_speed()` | número | a velocidade do caminho que está fazendo | `mob:navigation_speed()` |
| `:home_radius()` | número | o raio da casa dada por :set_home (0 sem casa) | `mob:home_radius()` |
| `:is_ai_paused()` | booleano | a IA foi pausada por :pause_ai | `mob:is_ai_paused()` |
| `:idle_ticks()` | número | há quantos ticks o mob está sem nada para fazer | `mob:idle_ticks()` |
| `:goal_count()` | número | quantos comportamentos de IA o mob tem | `mob:goal_count()` |
| `:is_goal_running(nome)` | booleano | esse comportamento de IA está rodando agora | `mob:is_goal_running("melee_attack")` |
| `:in_raid()` | booleano | faz parte de uma invasão | `mob:in_raid()` |
| `:is_on_rails()` | booleano | o carrinho está nos trilhos | `mob:is_on_rails()` |
| `:minecart_fuel()` | número | ticks de combustível do carrinho com fornalha | `mob:minecart_fuel()` |
| `:orb_value()` | número | os pontos de um orbe de experiência | `mob:orb_value()` |
| `:hooked_entity()` | entidade | o que a boia de pesca fisgou (ou nil) | `mob:hooked_entity()` |
| `:is_critical_arrow()` | booleano | a flecha é crítica (arco puxado até o fim) | `mob:is_critical_arrow()` |
| `:pierce_level()` | número | quantas entidades a flecha ainda atravessa | `mob:pierce_level()` |
| `:trading_with()` | entidade | o jogador que está negociando com este aldeão (ou nil) | `mob:trading_with()` |
| `:trade_count()` | número | quantas trocas o aldeão oferece | `mob:trade_count()` |
| `:dragon_phase()` | texto | o que o dragão está fazendo: circling, strafing, landing, breathing, charging... | `mob:dragon_phase()` |
| `:dragon_crystals()` | número | quantos cristais do End ainda curam o dragão | `mob:dragon_crystals()` |
| `:minecart_max_speed()` | número | a velocidade máxima do carrinho, em blocos por tick | `mob:minecart_max_speed()` |
| `:minecart_fuse()` | número | quantos ticks faltam para o carrinho com TNT explodir (-1 se apagado) | `mob:minecart_fuse()` |
| `:is_hopper_enabled()` | booleano | o carrinho com funil está pegando itens | `mob:is_hopper_enabled()` |
| `:can_pass_doors()` | booleano | o mob atravessa portas abertas | `mob:can_pass_doors()` |
| `:walking_to()` | vec | o ponto para onde o mob está indo agora (a posição dele se está parado) | `mob:walking_to()` |
| `:can_use_portal()` | booleano | ela pode atravessar portais | `mob:can_use_portal()` |
| `:bed_direction()` | texto | para que lado fica a cabeceira da cama onde ela dorme (texto vazio se não dorme) | `mob:bed_direction()` |
| `:pickup_delay()` | número | quantos ticks faltam para o item caído poder ser pego | `mob:pickup_delay()` |
| `:in_open_water()` | booleano | a boia da vara está em água aberta, onde vêm tesouros | `mob:in_open_water()` |
| `:xp_cooldown()` | número | quantos ticks faltam para pegar o próximo orbe | `jogador:xp_cooldown()` |
| `:counts_for_sleep()` | booleano | o jogador já dormiu o bastante para a noite passar | `jogador:counts_for_sleep()` |
| `:attack_delay()` | número | quantos ticks o item da mão leva para carregar o golpe | `jogador:attack_delay()` |
| `:is_fake_player()` | booleano | é um jogador criado por um mod, sem ninguém jogando | `jogador:is_fake_player()` |
| `:has_infinite_items()` | booleano | os itens dele não acabam (modo criativo) | `jogador:has_infinite_items()` |
| `:has_menu_open()` | booleano | está com um baú, bancada ou outra tela do jogo aberta | `jogador:has_menu_open()` |
| `:cursor_item()` | texto | o item que ele segura com o cursor numa tela aberta (ar se nenhum) | `jogador:cursor_item()` |
| `:standing_on()` | vec | o centro do bloco que segura o jogador (a posição dele se está no ar) | `jogador:standing_on()` |
| `:client_name()` | texto | o nome do programa que o jogador usa para entrar | `jogador:client_name()` |
| `:walking_speed()` | número | a velocidade pedida na última ordem de andar do mob | `mob:walking_speed()` |
| `:hook_owner()` | entidade | quem jogou esta boia de pesca (ou nil) | `mob:hook_owner()` |
| `:arrow_pickup()` | texto | quem pode pegar a flecha: everyone, creative ou nobody | `mob:arrow_pickup()` |
| `:attack_ticks()` | número | quantos ticks a carga do golpe já tem | `jogador:attack_ticks()` |
| `:pos_ahead(distancia?)` | vec | o ponto à frente dela, na altura dos pés | `mob:pos_ahead()` |
| `:pos_behind(distancia?)` | vec | o ponto atrás dela, na altura dos pés | `mob:pos_behind()` |
| `:pos_left(distancia?)` | vec | o ponto à esquerda dela | `mob:pos_left()` |
| `:pos_right(distancia?)` | vec | o ponto à direita dela | `mob:pos_right()` |
| `:random_pos(raio?)` | vec | um ponto sorteado em volta, na mesma altura | `mob:random_pos()` |
| `:random_ground_pos(raio?)` | vec | um ponto sorteado em volta, em cima do chão e com espaço para ficar em pé (o próprio lugar, se não achou) | `mob:random_ground_pos()` |
| `:ground_pos(ponto)` | vec | o chão firme embaixo do ponto, até 64 blocos (o próprio ponto, se não há) | `mob:ground_pos(mob:pos())` |
| `:height_above_ground()` | número | blocos entre os pés e o chão (64 é o máximo) | `mob:height_above_ground()` |
| `:angle_to(ponto)` | número | graus entre a frente dela e o ponto (0 = bem na frente, 180 = atrás) | `mob:angle_to(mob:pos())` |
| `:is_facing(ponto, graus?)` | booleano | está virada para o ponto (sem contar para cima ou para baixo) | `mob:is_facing(mob:pos())` |
| `:is_behind(alvo)` | booleano | está nas costas do alvo | `mob:is_behind(alvo)` |
| `:is_looking_at(ponto, graus?)` | booleano | olha direto para o ponto, contando a altura | `mob:is_looking_at(mob:pos())` |
| `:direction_to(ponto)` | texto | o lado do ponto: "north", "north_east", "east"... | `mob:direction_to(mob:pos())` |
| `:vec_to(ponto)` | vec | a direção até o ponto, com tamanho 1 | `mob:vec_to(mob:pos())` |
| `:flat_distance(ponto)` | número | a distância até o ponto sem contar a altura | `mob:flat_distance(mob:pos())` |
| `:speed()` | número | a velocidade do mob em blocos por segundo (em jogadores conta só empurrões e quedas) | `mob:speed()` |
| `:moved_distance()` | número | quantos blocos o mob andou no último tick (0 em jogadores) | `mob:moved_distance()` |
| `:in_box(de, ate)` | booleano | está dentro da caixa entre os dois pontos | `mob:in_box(mob:pos(), mob:pos())` |
| `:is_near_block(bloco, raio?)` | booleano | há um bloco desse tipo por perto (até 8 blocos) | `mob:is_near_block("minecraft:stone")` |
| `:is_underground()` | booleano | há pelo menos 4 blocos firmes acima da cabeça (caverna ou base enterrada) | `mob:is_underground()` |
| `:is_enclosed()` | booleano | há parede ou teto nos quatro lados e em cima, até 8 blocos (dentro de casa ou caverna) | `mob:is_enclosed()` |
| `:count_near(tipo, raio?)` | número | quantas entidades do tipo há no raio | `mob:count_near("minecraft:zombie")` |
| `:farthest(tipo, raio?)` | entidade | a entidade do tipo mais longe dentro do raio (ou nil) | `mob:farthest("minecraft:zombie")` |
| `:random_near(tipo, raio?)` | entidade | uma entidade do tipo sorteada no raio (ou nil) | `mob:random_near("minecraft:zombie")` |
| `:weakest_near(tipo, raio?)` | entidade | a do tipo com menos vida no raio (ou nil) | `mob:weakest_near("minecraft:zombie")` |
| `:strongest_near(tipo, raio?)` | entidade | a do tipo com mais vida no raio (ou nil) | `mob:strongest_near("minecraft:zombie")` |
| `:monsters_near(raio?)` | lista | todos os monstros no raio, do mais perto ao mais longe | `mob:monsters_near()` |
| `:animals_near(raio?)` | lista | todos os animais no raio, do mais perto ao mais longe | `mob:animals_near()` |
| `:items_near(raio?)` | lista | os itens caídos no raio, do mais perto ao mais longe | `mob:items_near()` |
| `:visible_near(tipo, raio?)` | lista | as do tipo que ela consegue ver (sem parede no meio) | `mob:visible_near("minecraft:zombie")` |
| `:looked_at_by(raio?)` | entidade | um jogador que está olhando para ela, sem parede no meio (ou nil) | `mob:looked_at_by()` |
| `:circle_pos(raio, graus)` | vec | um ponto no círculo em volta dela; 0 é a frente, 90 a direita | `mob:circle_pos(1, 90)` |
| `:pos_toward(ponto, distancia)` | vec | o ponto a essa distância dela, na direção do outro | `mob:pos_toward(mob:pos(), 1)` |
| `:pos_between(ponto, parte?)` | vec | um ponto no caminho entre ela e o outro (0 é ela, 1 é o outro) | `mob:pos_between(mob:pos())` |
| `:height_diff(ponto)` | número | quantos blocos o ponto está acima dela (negativo = abaixo) | `mob:height_diff(mob:pos())` |
| `:is_right_of(ponto)` | booleano | o ponto está à direita de para onde ela olha | `mob:is_right_of(mob:pos())` |
| `:players_near(raio)` | lista | os outros jogadores em volta, do mais perto ao mais longe | `mob:players_near(1)` |
| `:nearest_player(raio)` | entidade | o outro jogador mais perto (ou nil) | `mob:nearest_player(1)` |
| `:villagers_near(raio)` | lista | os aldeões em volta, do mais perto ao mais longe | `mob:villagers_near(1)` |
| `:same_dimension(alvo)` | booleano | os dois estão na mesma dimensão | `mob:same_dimension(alvo)` |
| `:block_friction(ponto)` | número | o quanto o bloco escorrega (0.6 é o normal, gelo é 0.98) | `mob:block_friction(mob:pos())` |
| `:block_hardness(ponto)` | número | quão duro é o bloco: terra 0.5, pedra 1.5, obsidiana 50; -1 = não quebra (rocha-matriz) | `mob:block_hardness(mob:pos())` |
| `:block_light_emission(ponto)` | número | a luz que o próprio bloco solta (0 a 15) | `mob:block_light_emission(mob:pos())` |
| `:break_speed(ponto)` | número | a velocidade da mão vazia no bloco | `mob:break_speed(mob:pos())` |
| `:is_suffocating(ponto)` | booleano | o bloco sufoca quem fica dentro dele | `mob:is_suffocating(mob:pos())` |
| `:floor_height(ponto)` | número | a altura do topo do bloco, de 0 a 1 (laje = 0.5; 0 se não há onde pisar) | `mob:floor_height(mob:pos())` |
| `:in_world(ponto)` | booleano | o ponto está entre o fundo e o teto do mundo | `mob:in_world(mob:pos())` |
| `:is_ticking(ponto)` | booleano | o jogo move entidades nesse lugar (perto de algum jogador) | `mob:is_ticking(mob:pos())` |
| `:can_place(ponto, bloco)` | booleano | o bloco sobrevive ali (ex.: flor precisa de terra) | `mob:can_place(mob:pos(), "minecraft:poppy")` |
| `:fluid_height(ponto)` | número | a altura do líquido no bloco, de 0 a 1 | `mob:fluid_height(mob:pos())` |
| `:conducts_redstone(ponto)` | booleano | o bloco passa sinal de redstone adiante | `mob:conducts_redstone(mob:pos())` |
| `:direct_power(ponto)` | número | o sinal de redstone que entra direto no bloco (0 a 15) | `mob:direct_power(mob:pos())` |
| `:lightning_target(ponto)` | vec | onde um raio cairia perto do ponto (conta o para-raios) | `mob:lightning_target(mob:pos())` |
| `:can_spawn(tipo, ponto)` | booleano | o jogo deixaria esse mob nascer sozinho ali agora (luz, chão e bioma) | `mob:can_spawn("minecraft:zombie", mob:pos())` |
| `:entity_count(tipo)` | número | quantas entidades do tipo há nas partes carregadas do mundo | `mob:entity_count("minecraft:zombie")` |
| `:loaded_chunks()` | número | quantos pedaços de 16x16 do mundo estão carregados | `mob:loaded_chunks()` |
| `:moon_phase()` | número | a fase da lua: 0 é cheia, 4 é nova | `mob:moon_phase()` |
| `:sky_darkness()` | número | o quanto a noite e a chuva escurecem o céu (0 a 11) | `mob:sky_darkness()` |
| `:ticks_until(hora)` | número | quantos ticks faltam para essa hora do dia (0 a 23999) | `mob:ticks_until(18000)` |
| `:raid_wave()` | número | a onda da invasão onde ela está (0 sem invasão) | `mob:raid_wave()` |
| `:raid_waves()` | número | quantas ondas a invasão tem | `mob:raid_waves()` |
| `:raid_health()` | número | a vida somada dos invasores vivos | `mob:raid_health()` |
| `:is_dragon_dead()` | booleano | o dragão deste End já foi derrotado | `mob:is_dragon_dead()` |
| `:is_slime_chunk(ponto)` | booleano | nascem slimes no fundo desse pedaço do mundo | `mob:is_slime_chunk(mob:pos())` |
| `:is_chunk_forced(ponto)` | booleano | o pedaço de 16x16 fica sempre carregado | `mob:is_chunk_forced(mob:pos())` |
| `:forced_chunks()` | número | quantos pedaços do mundo ficam sempre carregados | `mob:forced_chunks()` |
| `:enchant_power(ponto, mesa)` | número | quanto o bloco (uma estante) ajuda a mesa de encantamentos | `mob:enchant_power(mob:pos(), mob:pos())` |
| `:redstone_from(ponto, lado)` | número | o sinal de redstone que o bloco solta para um lado (0 a 15) | `mob:redstone_from(mob:pos(), "up")` |
| `:container_viewers(ponto)` | número | quantos jogadores estão com esse baú aberto | `mob:container_viewers(mob:pos())` |
| `:tick_rate()` | número | quantos ticks o jogo tenta fazer por segundo (20 é o normal) | `mob:tick_rate()` |
| `:world_type()` | texto | como o mundo é gerado: minecraft:noise (normal), minecraft:flat (plano) | `mob:world_type()` |
| `:world_height()` | número | a altura útil do mundo, em blocos (no Nether é 128) | `mob:world_height()` |
| `:entity_on_line(de, ate, folga?)` | entidade | a primeira entidade que a linha entre os dois pontos atinge, sem contar a própria (ou nil) | `mob:entity_on_line(mob:pos(), mob:pos())` |
| `:xp_near(raio)` | número | os pontos de experiência em orbes soltos em volta dela | `mob:xp_near(1)` |
| `:mob_limit(categoria)` | número | o limite de mobs que nascem sozinhos: monsters, animals, water ou bats | `mob:mob_limit("monsters")` |
| `:monsters_can_spawn()` | booleano | monstros podem nascer sozinhos neste mundo | `mob:monsters_can_spawn()` |
| `:raid_omen()` | número | o nível de mau presságio da invasão | `mob:raid_omen()` |
| `:raid_progress()` | número | o quanto a barra da invasão está cheia, de 0 a 1 | `mob:raid_progress()` |
| `:raid_total_health()` | número | a vida somada da onda quando ela começou | `mob:raid_total_health()` |
| `:raid_status()` | texto | ongoing, victory, loss, stopped ou texto vazio sem invasão | `mob:raid_status()` |
| `:raiders()` | lista | os invasores vivos da invasão onde ela está | `mob:raiders()` |
| `:is_replaceable(ponto)` | booleano | dá para pôr outro bloco por cima sem quebrar (ar, água, grama alta) | `mob:is_replaceable(mob:pos())` |
| `:blast_resistance(ponto)` | número | o quanto o bloco resiste a explosões (pedra 6, obsidiana 1200) | `mob:blast_resistance(mob:pos())` |
| `:is_unobstructed(ponto, tipo)` | booleano | nenhum mob ou jogador atrapalha pôr esse bloco no ponto | `mob:is_unobstructed(mob:pos(), "minecraft:zombie")` |
| `:chunk_viewers(ponto)` | número | quantos jogadores estão vendo esse pedaço de 16x16 | `mob:chunk_viewers(mob:pos())` |
| `:clock_ticks()` | número | o relógio do mundo em ticks, contando todos os dias (0 no Nether) | `mob:clock_ticks()` |
| `:real_ms()` | número | relógio de verdade em milissegundos (com :game_time() dá para medir os ticks por segundo) | `mob:real_ms()` |
| `:raid_bonus_wave()` | booleano | a invasão tem uma onda extra | `mob:raid_bonus_wave()` |
| `:raid_started()` | booleano | a invasão já soltou a primeira onda | `mob:raid_started()` |
| `:has_item(item, quantidade?)` | booleano | tem pelo menos essa quantidade no inventário | `jogador:has_item("minecraft:diamond")` |
| `:is_inventory_full()` | booleano | não há espaço vazio no inventário | `jogador:is_inventory_full()` |
| `:find_slot(item)` | número | o primeiro espaço com o item, de 1 a 36 (0 se não tem) | `jogador:find_slot("minecraft:diamond")` |
| `:random_item()` | texto | o id de um item sorteado do inventário ("minecraft:air" se vazio) | `jogador:random_item()` |
| `:held_durability()` | número | a durabilidade do item da mão, de 0 (quebrando) a 1 (novo); 1 se ele não gasta | `mob:held_durability()` |
| `:max_stack(item)` | número | quantos desse item cabem numa pilha | `mob:max_stack("minecraft:diamond")` |
| `:held_max_stack()` | número | quantos do item da mão cabem numa pilha | `mob:held_max_stack()` |
| `:item_exists(item)` | booleano | existe um item com esse id (também de outros mods) | `mob:item_exists("minecraft:diamond")` |
| `:is_holding(item)` | booleano | tem o item em uma das mãos | `mob:is_holding("minecraft:diamond")` |
| `:is_wearing(item)` | booleano | está vestindo o item | `mob:is_wearing("minecraft:diamond")` |
| `:worn_count()` | número | quantas peças de armadura está vestindo (0 a 4) | `mob:worn_count()` |
| `:armor_points()` | número | os pontos de armadura (a barrinha de escudos) | `mob:armor_points()` |
| `:is_display()` | booleano | é um enfeite (texto, bloco ou item flutuante) | `mob:is_display()` |
| `:team_size(time)` | número | quantos membros o time tem | `mob:team_size("azuis")` |
| `:armor_set()` | texto | o conjunto que veste completo, pelo material do [armor], ex.: "ruby"; "" se nenhum | `mob:armor_set()` |
| `:armor_pieces(material)` | número | quantas peças desse material está vestindo (0 a 4) | `mob:armor_pieces("ruby")` |

`?` = opcional. Padrões: `:nearest` raio = 16; `:nearby` raio = 16; `:looking_at` distancia = 5; `:looking_at_entity` alcance = 5; `:find_biome` raio = 1600; `:find_structure` raio = 50; `:find_block` raio = 8; `:has_space` largura = 0.6, altura = 1.8; `:entities_at` raio = 16; `:holds_food` mao = "main"; `:held_food_value` mao = "main"; `:pos_ahead` distancia = 2; `:pos_behind` distancia = 2; `:pos_left` distancia = 2; `:pos_right` distancia = 2; `:random_pos` raio = 8; `:random_ground_pos` raio = 8; `:is_facing` graus = 45; `:is_looking_at` graus = 10; `:is_near_block` raio = 4; `:count_near` raio = 16; `:farthest` raio = 16; `:random_near` raio = 16; `:weakest_near` raio = 16; `:strongest_near` raio = 16; `:monsters_near` raio = 16; `:animals_near` raio = 16; `:items_near` raio = 8; `:visible_near` raio = 16; `:looked_at_by` raio = 32; `:pos_between` parte = 0.5; `:entity_on_line` folga = 0.3; `:has_item` quantidade = 1.

## Valores aceitos

- `:equipment`: encaixe = "head", "chest", "legs", "feet", "main", "off"
- `:stat`: tipo = "custom", "mined", "crafted", "used", "broken", "picked_up", "dropped", "killed", "killed_by"
- `:equipment_drop_chance`: encaixe = "head", "chest", "legs", "feet", "main", "off"
- `:redstone_from`: lado = "north", "south", "east", "west", "up", "down"
- `:mob_limit`: categoria = "monsters", "animals", "water", "bats"
