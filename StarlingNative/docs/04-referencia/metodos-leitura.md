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

`?` = opcional. Padrões: `:nearest` raio = 16; `:nearby` raio = 16; `:looking_at` distancia = 5; `:looking_at_entity` alcance = 5.
