<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Métodos de entidade: leitura

Leem o mundo sem mudar nada. Só valem em eventos **com acesso ao mundo** (veja
[eventos.md](eventos.md)). `ponto` aceita uma entidade ou um `vec`. Numa entidade
`nil`, devolvem o valor neutro (0, `false`, `""`, `vec(0, 0, 0)`, `nil`).

| Método | Devolve | O que faz |
| --- | --- | --- |
| `:pos()` | vec | posição (pés) |
| `:eye_pos()` | vec | posição dos olhos |
| `:velocity()` | vec | velocidade em blocos/tick |
| `:distance(ponto)` | número | distância até uma entidade ou vec |
| `:health()` | número | vida atual |
| `:max_health()` | número | vida máxima |
| `:is_alive()` | booleano | está vivo (false se morreu ou sumiu) |
| `:type()` | texto | id do tipo, ex.: "minecraft:bee" |
| `:is_player()` | booleano | é um jogador |
| `:on_ground()` | booleano | está pisando no chão |
| `:in_water()` | booleano | está dentro da água |
| `:in_lava()` | booleano | está dentro da lava |
| `:on_fire()` | booleano | está pegando fogo |
| `:has_tag(tag)` | booleano | tag de comando (/tag) |
| `:can_see(outra)` | booleano | linha de visão livre |
| `:target()` | entidade | o alvo atual do mob (ou nil) |
| `:time_of_day()` | número | 0 a 24000 |
| `:is_day()` | booleano | é dia no mundo da entidade |
| `:is_night()` | booleano | é noite no mundo da entidade |
| `:nearest(tipo, raio?)` | entidade | o mais perto do tipo ("*" = qualquer ser vivo, "player" = jogador), ou nil |
| `:nearby(tipo, raio?)` | lista | todos do tipo no raio, do mais perto ao mais longe |
| `:block_at(ponto)` | texto | id do bloco no ponto, ex.: "minecraft:stone" |
| `:is_raining()` | booleano | chove onde a entidade está |
| `:is_thundering()` | booleano | tempestade com raios no mundo |
| `:biome()` | texto | bioma onde a entidade está, ex.: "minecraft:plains" |
| `:dimension()` | texto | ex.: "minecraft:overworld" |
| `:attribute(atributo)` | número | valor final do atributo, ex.: "minecraft:movement_speed" |
| `:offhand_item()` | texto | item na mão secundária ("minecraft:air" se vazia) |
| `:count_item(item)` | número | quantos desse item o jogador tem no inventário |
| `:item_data(mao, chave)` | texto | texto guardado no item da mão ("main" ou "off"); "" se não tem |
| `:item_number(mao, chave)` | número | número guardado no item da mão ("main" ou "off"); 0 se não tem |
| `:photo_count(mao)` | número | quantas fotos (poses) o item da mão guarda ("main" ou "off") |
| `:photo_list_count(mao)` | número | quantas fotos a lista do item da mão guarda (álbum, pilha) |
| `:photo_generation(mao)` | número | geração da foto da mão: 0 original, 1 cópia, 2 cópia de cópia; -1 se não é foto |
| `:item_cooldown(item)` | booleano | o jogador está no cooldown desse item |
| `:held_item()` | texto | item na mão principal ("minecraft:air" se vazia) |
| `:look_dir()` | vec | para onde olha (vetor de comprimento 1) |
| `:looking_at(distancia?)` | vec | centro do bloco que olha (ou o fim do alcance) |
| `:held_count()` | número | quantos itens há na mão principal |
| `:is_sleeping()` | booleano | dormindo numa cama |
| `:gamemode()` | texto | "survival", "creative", "adventure" ou "spectator" ("" se não é jogador) |
| `:block_property(ponto, propriedade)` | texto | propriedade do bloco: "facing" de uma cama dá "north"...; "" se não tem |
| `:can_see_sky(ponto)` | booleano | o céu aparece daquele ponto |
| `:effect_level(efeito)` | número | nível do efeito (1 = I), 0 se não tem |
| `:effect_time(efeito)` | número | ticks que faltam do efeito, 0 se não tem |
| `:has_effect(efeito)` | booleano | tem o efeito agora |
| `:is_crouching()` | booleano | agachado (jogadores) |
| `:in_remote_view()` | booleano | o jogador está vendo por outro ponto (:view_from) agora? |
| `:name()` | texto | nome como o jogo mostra (jogador, nome dado ou o do tipo) |
| `:food()` | número | fome do jogador, 0 a 20 |
| `:xp_level()` | número | nível de experiência do jogador |
| `:air()` | número | ar debaixo d'água, em ticks (300 = cheio) |
| `:is_sprinting()` | booleano | correndo |
| `:is_swimming()` | booleano | nadando (jogadores) |
| `:is_baby()` | booleano | é filhote |
| `:vehicle()` | entidade | em que está montado (ou nil) |
| `:block_light(ponto)` | número | luz de tochas e blocos no ponto, 0 a 15 |
| `:sky_light(ponto)` | número | luz do céu no ponto, 0 a 15 (não muda com a hora) |
| `:fall_distance()` | número | quantos blocos já caiu desde que saiu do chão (0 no chão) |
| `:under_water()` | booleano | a cabeça está debaixo d'água |
| `:frozen_ticks()` | número | ticks de congelamento (neve fofa); a partir de 140 o frio dá dano |
| `:has_passengers()` | booleano | alguém está montado nela |
| `:is_invisible()` | booleano | está invisível |
| `:is_glowing()` | booleano | tem o contorno brilhante |
| `:is_silent()` | booleano | está sem sons (:set_silent) |
| `:is_riding()` | booleano | está montado em algo |
| `:ticks_lived()` | número | ticks desde que a entidade apareceu no mundo carregado |
| `:fire_ticks()` | número | ticks de fogo que faltam (0 ou menos = sem fogo) |
| `:yaw()` | número | para que lado olha, em graus (0 = sul, 90 = oeste, 180 = norte, -90 = leste) |
| `:pitch()` | número | inclinação do olhar em graus (-90 = para cima, 90 = para baixo) |
| `:hit_wall()` | booleano | bateu numa parede no último movimento |
| `:absorption()` | número | corações dourados (absorção), em pontos de vida |
| `:is_blocking()` | booleano | está defendendo com o escudo levantado |
| `:day()` | número | quantos dias já passaram no mundo (começa em 0) |
| `:difficulty()` | texto | dificuldade do mundo: "peaceful", "easy", "normal" ou "hard" |
| `:selected_slot()` | número | espaço escolhido na barra de itens, 1 a 9 (0 se não é jogador) |
| `:variant()` | texto | a aparência do mob agora ("default" se for a normal) |
| `:post_effect_strength(filtro)` | número | a força atual do filtro, de 0 (desligado) a 1 |
| `:has_post_effect(filtro)` | booleano | o filtro está ligado agora, em qualquer força |
| `:world_number(chave)` | número | número inteiro guardado no mundo (vale para todo mundo, salva com o save); 0 se não existe |
| `:entity_number(chave)` | número | número inteiro guardado nesta entidade (salva com ela); 0 se não existe |
| `:player_text(chave)` | texto | texto guardado no jogador (sobrevive à morte e ao sair do jogo); "" se não existe |
| `:block_number(ponto, chave)` | número | número inteiro guardado no bloco do ponto (salva com o mundo); 0 se não existe |
| `:game_time()` | número | ticks desde que o mundo foi criado (não volta ao dormir) |
| `:sea_level()` | número | altura do nível do mar (63 no mundo normal) |
| `:is_hardcore()` | booleano | o mundo está no modo hardcore |
| `:game_rule_on(regra)` | booleano | regra do jogo ligada? ex.: "keep_inventory" (false se não existe) |
| `:game_rule_number(regra)` | número | valor de uma regra numérica, ex.: "random_tick_speed" (0 se não existe) |
| `:is_raining_here()` | booleano | está chovendo em cima da entidade (false em deserto, neve ou debaixo de teto) |
| `:looking_at_entity(alcance?)` | entidade | a entidade que esta entidade está olhando, até o alcance (parede bloqueia); nil se nenhuma |
| `:is_creative()` | booleano | o jogador está no criativo |
| `:is_spectator()` | booleano | o jogador está no espectador |
| `:saturation()` | número | saturação da fome (0 a 20; gasta antes da barra) |
| `:xp_total()` | número | experiência total juntada (pontos, não níveis) |
| `:is_flying()` | booleano | o jogador está voando (criativo ou :set_can_fly) |
| `:inventory_item(espaco)` | texto | item de um espaço do inventário (1-9 = barra, 10-36 = resto); "minecraft:air" se vazio |
| `:equipment(encaixe)` | texto | o que veste ou segura: "head", "chest", "legs", "feet", "main" ou "off"; "minecraft:air" se nada |
| `:arrow_count()` | número | flechas presas no corpo |
| `:is_gliding()` | booleano | está planando de élitro |
| `:is_climbing()` | booleano | está subindo escada, cipó ou andaime |
| `:last_attacker()` | entidade | quem bateu nela por último (ou nil) |
| `:is_tamed()` | booleano | é um animal domado |
| `:owner()` | entidade | dono (animal domado, flecha, projétil) ou nil |
| `:uuid()` | texto | identificador fixo da entidade, ex.: "1f3a...-..." (não muda ao recarregar) |
| `:facing()` | texto | para que lado olha: "north", "south", "east" ou "west" |
| `:is_powered(ponto)` | booleano | o bloco recebe sinal de redstone de algum vizinho |
| `:redstone_power(ponto)` | número | força do sinal de redstone mais forte que chega ao ponto (0 a 15) |
| `:is_air(ponto)` | booleano | o ponto está vazio (ar) |
| `:light_level(ponto)` | número | luz no ponto (0 a 15): a maior entre a de blocos e a do céu, sem contar a hora do dia |
| `:held_damage()` | número | quanto o item da mão principal já se gastou (0 = novo) |
| `:held_max_damage()` | número | durabilidade total do item da mão principal (0 se ele não gasta) |
| `:held_name()` | texto | nome dado ao item da mão principal (bigorna ou :set_held_name); "" se não tem |
| `:distance_to(ponto)` | número | distância até um ponto |
| `:biome_at(ponto)` | texto | bioma de um ponto, ex.: "minecraft:desert" |
| `:xp_progress()` | número | quanto da barra de experiência está cheia (0 a 1) |
| `:is_moving()` | booleano | está andando na horizontal |
| `:is_seated()` | booleano | está sentado num bloco com seat deste mod |
| `:block_pos()` | vec | posição do bloco onde a entidade está (números inteiros) |
| `:previous_pos()` | vec | posição no tick anterior |
| `:body_yaw()` | número | direção do corpo, em graus (a da cabeça é :head_yaw) |
| `:head_yaw()` | número | direção da cabeça, em graus |
| `:width()` | número | largura da entidade, em blocos |
| `:height()` | número | altura da entidade, em blocos |
| `:eye_height()` | número | altura dos olhos a partir dos pés, em blocos |
| `:pose()` | texto | pose atual: "standing", "crouching", "swimming", "sleeping", "gliding"... |
| `:is_sitting()` | booleano | está sentado (gato, lobo, raposa, panda, camelo) |
| `:hit_vertical()` | booleano | bateu no chão ou no teto no último movimento |
| `:block_below()` | texto | id do bloco em que pisa, ex.: "minecraft:grass_block" |
| `:block_below_pos()` | vec | posição do bloco em que pisa |
| `:max_air()` | número | ar máximo, em ticks (300 no jogador) |
| `:damage_cooldown()` | número | ticks de proteção depois de levar dano (começa em 20) |
| `:is_invulnerable()` | booleano | não leva dano (:set_invulnerable) |
| `:is_fire_immune()` | booleano | fogo e lava não machucam |
| `:has_gravity()` | booleano | cai como as outras entidades (:set_no_gravity desliga) |
| `:custom_name()` | texto | nome dado à entidade (etiqueta ou :set_name); "" se não tem |
| `:is_name_visible()` | booleano | o nome aparece de qualquer distância (:show_name) |
| `:category()` | texto | grupo do tipo: "monster", "creature", "ambient", "water_creature", "misc"... |
| `:portal_cooldown()` | número | ticks até poder usar um portal de novo |
| `:root_vehicle()` | entidade | a montaria de baixo de todas (ou nil se não está montada) |
| `:passengers()` | lista | quem está montado nela |
| `:driver()` | entidade | quem dirige a montaria (ou nil) |
| `:shares_vehicle(outra)` | booleano | as duas estão na mesma montaria |
| `:leash_holder()` | entidade | quem segura o laço (ou nil; numa cerca também é nil) |
| `:is_leashed()` | booleano | está presa por um laço, na mão de alguém ou numa cerca |
| `:gliding_ticks()` | número | há quantos ticks está planando |
| `:last_victim()` | entidade | o último ser vivo em que bateu (ou nil) |
| `:kill_credit()` | entidade | quem levaria o crédito se morresse agora (ou nil) |
| `:attribute_base(atributo)` | número | valor base do atributo, sem os modificadores (:attribute dá o final) |
| `:has_modifier(atributo, nome)` | booleano | tem o modificador posto com :add_modifier |
| `:is_using_item()` | booleano | está comendo, puxando o arco ou levantando o escudo |
| `:use_ticks_left()` | número | ticks que faltam para terminar de usar o item (0 se não usa) |
| `:xp_to_next_level()` | número | pontos de experiência que o nível atual pede |
| `:item_cooldown_left(item)` | número | quanto falta da espera do item, de 1 (começou) a 0 (pronto) |
| `:attack_charge()` | número | carga do ataque, de 0 a 1 (1 = golpe com força total) |
| `:can_harm(outro)` | booleano | pode machucar o outro jogador (PvP e times) |
| `:can_reach(alvo)` | booleano | a entidade está ao alcance da mão |
| `:can_harvest(ponto)` | booleano | a ferramenta da mão consegue tirar item do bloco |
| `:ender_item(espaco)` | texto | item no espaço (1 a 27) do baú do Ender ("minecraft:air" se vazio) |
| `:fly_speed()` | número | velocidade de voo (0.05 é a normal) |
| `:can_fly()` | booleano | pode voar (criativo, espectador ou :set_can_fly) |
| `:stat(tipo, id)` | número | estatística do jogador: tipo "mined" com o id do bloco, "custom" com "minecraft:jump"... |
| `:has_advancement(conquista)` | booleano | completou a conquista, ex.: "minecraft:story/mine_stone" |
| `:knows_recipe(receita)` | booleano | já descobriu a receita |
| `:language()` | texto | idioma do jogo do jogador, ex.: "pt_br" |
| `:ping()` | número | atraso da conexão, em milissegundos |
| `:permission_level()` | número | nível de operador, de 0 a 4 (2 ou mais usa comandos) |
| `:last_death_pos()` | vec | onde morreu pela última vez (vec(0, 0, 0) se nunca) |
| `:last_death_dimension()` | texto | dimensão da última morte ("" se nunca morreu) |
| `:respawn_pos()` | vec | onde vai renascer: a cama, a âncora ou o começo do mundo |
| `:inventory_count(espaco)` | número | quantos itens há no espaço (1 a 36) |
| `:empty_slots()` | número | quantos dos 36 espaços do inventário estão vazios |
| `:held_enchantment(encantamento)` | número | nível do encantamento no item da mão (0 se não tem) |
| `:held_lore()` | texto | descrição do item da mão (linhas separadas por \n) |
| `:item_has_tag(item, tag)` | booleano | o item está na tag, ex.: "minecraft:planks" |
| `:surface_y(ponto)` | número | altura livre acima do bloco mais alto naquela coluna (0 se não está carregada) |
| `:min_y()` | número | o bloco mais baixo da dimensão (-64 no mundo normal) |
| `:max_y()` | número | o bloco mais alto da dimensão (319 no mundo normal) |
| `:seed()` | texto | semente do mundo, como texto |
| `:is_loaded(ponto)` | booleano | aquela parte do mundo está carregada |
| `:is_village(ponto)` | booleano | o ponto fica numa vila |
| `:local_difficulty(ponto)` | número | dificuldade local, de 0 a 6.75 (sobe com o tempo jogado na região) |
| `:rain_level()` | número | força da chuva agora, de 0 a 1 |
| `:world_spawn()` | vec | ponto de início do mundo |
| `:find_biome(bioma, raio?)` | vec | o bioma mais perto (até 6400 blocos; é pesado, não use a cada tick); vec(0, 0, 0) se não achou |
| `:find_structure(estrutura, raio?)` | vec | a estrutura mais perto, como /locate (raio de 0 a 100; é pesado, não use a cada tick); vec(0, 0, 0) se não achou |
| `:in_structure(ponto, estrutura)` | booleano | o ponto fica dentro da estrutura |
| `:biome_temperature(ponto)` | número | temperatura do bioma (deserto 2, planície 0.8, neve 0 ou menos) |
| `:biome_has_tag(ponto, tag)` | booleano | o bioma do ponto está na tag, ex.: "minecraft:is_forest" |
| `:border_size()` | número | largura da borda do mundo, em blocos |
| `:border_center()` | vec | centro da borda do mundo (y é sempre 0) |
| `:inside_border(ponto)` | booleano | o ponto está dentro da borda do mundo |
| `:block_has_tag(ponto, tag)` | booleano | o bloco está na tag, ex.: "minecraft:logs" |
| `:container_size(ponto)` | número | quantos espaços tem o baú (ou outro bloco que guarda itens); 0 se não guarda |
| `:container_item(ponto, espaco)` | texto | item no espaço do baú, a partir de 1 ("minecraft:air" se vazio) |
| `:container_count(ponto, espaco)` | número | quantos itens há no espaço do baú, a partir de 1 |
| `:count_container_item(ponto, item)` | número | quantos desse item há no baú inteiro |
| `:block_state(ponto)` | texto | bloco com as propriedades, ex.: "minecraft:oak_log[axis=y]" |
| `:is_sturdy(ponto)` | booleano | dá para apoiar algo em cima do bloco (tocha, trilho) |
| `:count_blocks(de, ate, bloco)` | número | quantos blocos desse tipo há na área (até 32768 blocos; maior que isso dá 0) |
| `:find_block(bloco, raio?)` | vec | centro do bloco mais perto desse tipo (raio até 16); vec(0, 0, 0) se não achou |
| `:fluid_at(ponto)` | texto | fluido no ponto: "minecraft:water", "minecraft:lava" ou "" (vale em bloco alagado) |
| `:fluid_amount(ponto)` | número | quanto fluido há no ponto, de 0 a 8 |
| `:is_fluid_source(ponto)` | booleano | é uma fonte de fluido (não água corrente) |
| `:fluid_flow(ponto)` | vec | para onde a correnteza empurra |
| `:clear_line(de, ate)` | booleano | não há bloco sólido entre os dois pontos |
| `:ray_hit(de, ate)` | vec | onde a linha entre os pontos bate num bloco (o segundo ponto, se não bate) |
| `:has_path(de, ate)` | booleano | há caminho a pé entre os dois pontos, abrindo portas de madeira |
| `:has_space(ponto, largura?, altura?)` | booleano | cabe algo desse tamanho no ponto (o padrão é o de um jogador) |
| `:entities_at(ponto, tipo, raio?)` | lista | entidades do tipo em volta de um ponto, da mais perto à mais longe |
| `:event_pos()` | vec | onde aconteceu o que disparou a função (a posição da entidade, se o gatilho não diz o lugar) |
| `:event_id()` | texto | o id que o gatilho conta: bloco, item, mob, efeito ou dano ("" se não conta nenhum) |
| `:event_value()` | número | o número que o gatilho conta: dano, quantidade, distância, nível (0 se não conta nenhum) |
| `:players()` | lista | todos os jogadores do servidor, em qualquer dimensão |
| `:player_count()` | número | quantos jogadores estão no servidor |
| `:is_aggressive()` | booleano | o mob está em postura de ataque |
| `:has_ai()` | booleano | a IA do mob está ligada (:set_no_ai desliga) |
| `:is_navigating()` | booleano | o mob está seguindo um caminho |
| `:has_home()` | booleano | o mob tem uma casa (:set_home) |
| `:home_pos()` | vec | centro da casa do mob (vec(0, 0, 0) se não tem) |
| `:in_home(ponto)` | booleano | o ponto está na área da casa do mob (sempre true se ele não tem casa) |
| `:can_pick_up_items()` | booleano | o mob pega itens do chão |
| `:is_left_handed()` | booleano | a mão principal é a esquerda |
| `:is_persistent()` | booleano | o mob não some quando fica longe (:set_persistent) |
| `:equipment_drop_chance(encaixe)` | número | chance de soltar a peça ao morrer, de 0 a 1 (mais de 1 = solta sem gastar) |
| `:in_melee_range(alvo)` | booleano | o alvo está ao alcance do golpe do mob |
| `:arrow_damage()` | número | dano base da flecha (2 na normal) |
| `:profession()` | texto | profissão do aldeão, ex.: "minecraft:farmer" ("" se não é aldeão) |
| `:villager_level()` | número | nível do aldeão, de 1 a 5 (0 se não é aldeão) |
| `:villager_type()` | texto | roupa do aldeão pelo bioma, ex.: "minecraft:desert" |
| `:ground_item()` | texto | id do item, quando a entidade é um item no chão ("" se não é) |
| `:ground_item_count()` | número | quantos itens há na pilha do chão |
| `:team()` | texto | time em que está ("" se nenhum) |
| `:is_food(item)` | booleano | o item é comida (também as de outros mods) |
| `:food_value(item)` | número | quantos pontos de fome a comida dá (pão: 5); 0 se não é comida |
| `:food_saturation(item)` | número | quanta saturação a comida dá (pão: 6) |
| `:can_always_eat(item)` | booleano | dá para comer mesmo sem fome, como a maçã dourada |
| `:eat_seconds(item)` | número | quantos segundos leva para comer ou beber o item; 0 se não dá |
| `:food_remainder(item)` | texto | o que sobra depois de comer, ex.: "minecraft:bowl"; "minecraft:air" se nada |
| `:food_has_effect(item, efeito)` | booleano | consumir o item pode dar esse efeito |
| `:is_drink(item)` | booleano | o item é de beber (leite, frasco de mel, poção) |
| `:is_meat(item)` | booleano | o item é carne (a lista dos lobos: tag minecraft:meat) |
| `:is_fish(item)` | booleano | o item é peixe (tag minecraft:fishes) |
| `:is_raw_food(item)` | booleano | o item vira comida quando é assado |
| `:is_cooked_food(item)` | booleano | o item é uma comida que sai do defumador |
| `:is_animal_food(item, animal)` | booleano | o animal come esse item |
| `:eats(item)` | booleano | este mob come o item (para seguir e se reproduzir) |
| `:cooked_item(item)` | texto | no que a comida crua se transforma; "minecraft:air" se não dá para assar |
| `:cook_seconds(item)` | número | segundos para assar no defumador (ou na fogueira, se só ela assa) |
| `:cook_xp(item)` | número | experiência que assar um item dá |
| `:smelted_item(item)` | texto | no que a fornalha transforma o item; "minecraft:air" se em nada |
| `:burn_seconds(item)` | número | segundos que o item queima como combustível (carvão: 80); 0 se não queima |
| `:compost_chance(item)` | número | chance (0 a 1) de o item subir o nível da composteira |
| `:needs_food()` | booleano | a barra de fome não está cheia |
| `:can_eat(item)` | booleano | o jogador consegue comer o item agora |
| `:can_sprint()` | booleano | tem fome suficiente para correr (mais de 6) |
| `:exhaustion()` | número | cansaço acumulado (0 a 40); a cada 4 o jogo gasta saturação ou fome |
| `:missing_food()` | número | quantos pontos faltam para encher a fome |
| `:food_percent()` | número | a fome de 0 a 100, pronta para uma barra |
| `:is_starving()` | booleano | a fome chegou a 0 (o jogador perde vida) |
| `:is_hungry()` | booleano | a fome está em 6 ou menos (não corre mais) |
| `:holds_food(mao?)` | booleano | segura uma comida |
| `:held_food_value(mao?)` | número | pontos de fome da comida da mão |
| `:is_eating()` | booleano | está comendo ou bebendo um alimento agora |
| `:eating_item()` | texto | o alimento que está comendo; "minecraft:air" se nenhum |
| `:eat_seconds_left()` | número | segundos que faltam para terminar de comer |
| `:has_food()` | booleano | tem alguma comida no inventário |
| `:count_food()` | número | quantos itens de comida tem no inventário |
| `:total_food_value()` | número | pontos de fome de toda a comida do inventário somada |
| `:best_food()` | texto | a comida do inventário que mais alimenta; "minecraft:air" se não há |
| `:weakest_food()` | texto | a comida do inventário que menos alimenta; "minecraft:air" se não há |
| `:crop_age(ponto)` | número | idade da plantação no ponto (trigo: 0 a 7) |
| `:crop_max_age(ponto)` | número | a última idade dessa plantação; 0 se o bloco não cresce |
| `:is_crop_mature(ponto)` | booleano | a plantação está pronta para colher |
| `:cake_slices(ponto)` | número | fatias que sobram no bolo (0 a 7) |
| `:honey_level(ponto)` | número | mel da colmeia ou do ninho (0 a 5; com 5 dá para colher) |
| `:compost_level(ponto)` | número | nível da composteira (0 a 8; com 8 tem farinha de osso) |
| `:cauldron_level(ponto)` | número | nível do caldeirão com água ou neve (0 a 3) |
| `:is_lit(ponto)` | booleano | a fogueira, a fornalha ou a vela está acesa |
| `:armor_set()` | texto | o conjunto que veste completo, pelo material do [armor], ex.: "ruby"; "" se nenhum |
| `:armor_pieces(material)` | número | quantas peças desse material está vestindo (0 a 4) |

`?` = opcional. Padrões: `:nearest` raio = 16; `:nearby` raio = 16; `:looking_at` distancia = 5; `:looking_at_entity` alcance = 5; `:find_biome` raio = 1600; `:find_structure` raio = 50; `:find_block` raio = 8; `:has_space` largura = 0.6, altura = 1.8; `:entities_at` raio = 16; `:holds_food` mao = "main"; `:held_food_value` mao = "main".
