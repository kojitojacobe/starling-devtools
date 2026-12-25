<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Eventos

O 1º parâmetro é sempre a entidade dona do script; os outros podem ser omitidos.
Sem acesso ao mundo, valem só contas, `vars`, `:cooldown()`, `:age()` e `config()`.

## Mob (`behavior/scripts/mobs/<mob-id>.lua` e `scripts/vanilla/<nome>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_spawn(mob)` | sim | — | quando o mob nasce (não ao recarregar o mundo) |
| `on_tick(mob)` | sim | — | a cada tick (20 por segundo); é onde a IA roda |
| `on_death(mob, fonte)` | sim | — | quando o mob morre |
| `on_hurt(mob, dano, fonte)` | não | número | antes de o mob tomar dano; devolva o novo dano |
| `on_attack(mob, alvo, dano, tipo)` | não | número | antes de o mob ferir alguém; devolva o novo dano |
| `on_load(mob)` | sim | — | quando o mob volta ao carregar o mundo ou o chunk |
| `on_kill(mob, vitima, tipo)` | sim | — | quando o mob mata alguém (vítima, tipo da vítima) |
| `on_lightning(mob)` | sim | — | quando um raio atinge o mob |
| `on_interact(mob, item, jogador)` | sim | booleano | clique direito no mob (item na mão de quem clicou, quem clicou); devolva true para consumir o clique |
| `on_heal(mob, quanto)` | não | número | antes de o mob se curar; devolva a nova cura (0 cancela) |
| `on_fall(mob, distancia)` | não | número | quando o mob cai no chão (distância da queda); devolva a nova distância (0 = sem dano) |
| `on_target(mob, alvo)` | não | booleano | quando o mob escolhe um alvo novo; devolva false para recusar |
| `on_mount(mob, veiculo, montando)` | sim | booleano | o mob sobe (montando = true) ou desce (false) de um veículo ou montaria; devolva false para impedir |
| `on_ridden(mob, passageiro, montando)` | sim | booleano | alguém sobe (montando = true) ou desce (false) do mob; devolva false para impedir |
| `on_tame(mob, jogador)` | sim | booleano | um jogador acertou a tentativa de domar o mob; devolva false para ela falhar |
| `on_breed(mob, parceiro, filhote)` | sim | — | o mob cruzou com outro (parceiro, filhote; o filhote pode ser nil) |
| `on_projectile(mob, projetil, tipo)` | sim | booleano | um projétil vai acertar o mob (o projétil, o tipo dele); devolva false para ele atravessar sem efeito |
| `on_equip(mob, encaixe, item)` | sim | — | um encaixe do equipamento do mob mudou (encaixe: main, off, head, chest, legs, feet, body ou saddle; o item novo, minecraft:air se ficou vazio) |
| `on_xp_drop(mob, quantidade)` | sim | número | o mob morreu e vai soltar experiência; devolva a nova quantidade (0 = nenhuma) |
| `on_teleport(mob, de, para)` | sim | — | o mob foi teleportado (de onde, para onde) |
| `on_knockback(mob, forca)` | não | número | o mob vai ser empurrado por um golpe (força); devolva a nova força (0 = sem empurrão) |
| `on_totem(mob)` | não | booleano | um Totem da Imortalidade vai salvar o mob; devolva false para o totem não agir |
| `on_drown(mob, dano)` | não | número | o mob vai tomar dano por afogamento (dano); devolva o novo dano (0 = não se afoga neste tick) |
| `on_tamed(mob, jogador)` | sim | — | o mob foi domado (depois de já ter dono) |
| `on_break_door(mob, ponto)` | sim | — | o mob quebrou uma porta |
| `on_change_block(mob, ponto, de, para)` | sim | — | o mob mudou um bloco (onde, o bloco de antes, o novo) |
| `on_destroy_block(mob, ponto, bloco)` | sim | booleano | o mob vai destruir um bloco (wither, devastador, enderman pegando um bloco, zumbi na porta); devolva false para impedir |
| `on_drop_item(mob, item, quantidade)` | sim | — | o mob vai soltar um item (id, quantidade) |
| `on_enter_hive(mob, ponto)` | sim | — | a abelha entrou na colmeia (onde fica a colmeia) |
| `on_unleash(mob)` | sim | — | o laço do mob foi tirado ou arrebentou |
| `on_portal(mob, ponto)` | sim | — | o mob terminou de esperar no portal e vai atravessar |
| `on_travel(mob, dimensao, causa)` | sim | booleano | o mob vai para outra dimensão (qual, causa: nether_portal, end_portal, end_gateway ou teleport); devolva false para impedir |
| `on_convert(mob, tipo)` | sim | booleano | o mob vai virar outro (zumbi na água, porco no raio; o tipo novo); devolva false para impedir |
| `on_converted(mob, novo)` | sim | — | o mob virou outro (o mob novo) |
| `on_split(mob, tamanho, filhos)` | sim | booleano | o slime morreu e vai se dividir (tamanho, quantos filhos); devolva false para impedir |
| `on_loot(mob, matador)` | sim | booleano | o mob morreu e vai soltar os itens (quem o matou, ou nil); devolva false para não soltar nada |
| `on_equipment_drop(mob, item, chance)` | sim | número | o mob morreu e vai sortear se solta um item do equipamento (item, chance de 0 a 1); devolva a nova chance |
| `on_shear(mob, jogador)` | sim | booleano | um jogador vai tosquiar o mob; devolva false para impedir |
| `on_dispenser_shear(mob, ponto)` | sim | — | um ejetor tosquiou o mob (onde fica o ejetor) |
| `on_love(mob, jogador)` | sim | — | o mob entrou no modo de procriar (quem o alimentou, ou nil) |
| `on_effect(mob, efeito, nivel)` | sim | — | o mob recebeu um efeito (id, nível: 1 = I) |
| `on_effect_check(mob, efeito)` | sim | booleano | um efeito vai ser posto no mob (id); devolva false para ele ser imune |
| `on_effect_removed(mob, efeito)` | sim | booleano | um efeito vai ser tirado do mob antes de acabar (leite, comando); devolva false para impedir |
| `on_charged(mob)` | sim | — | um raio carregou o creeper |
| `on_ignite(mob, jogador)` | sim | — | um jogador acendeu o creeper |
| `on_pick(mob, jogador)` | sim | booleano | um jogador clicou no mob com o botão do meio (pegar o ovo); devolva false para impedir |
| `on_named(mob, jogador, nome)` | sim | — | um jogador deu nome ao mob com uma etiqueta (o nome) |
| `on_age_lock(mob, jogador, travado)` | sim | — | um jogador travou (true) ou destravou (false) o crescimento do filhote |
| `on_spectate(mob, jogador)` | sim | — | um espectador passou a ver pelos olhos do mob |
| `on_stop_spectate(mob, jogador)` | sim | — | um espectador parou de ver pelos olhos do mob |
| `on_seen(mob, jogador)` | sim | — | o mob entrou no alcance de um jogador (o jogo dele passou a receber o mob) |
| `on_unseen(mob, jogador)` | sim | — | o mob saiu do alcance de um jogador |
| `on_explosion(mob, centro)` | sim | booleano | uma explosão vai atingir o mob (o centro dela); devolva false para ele escapar sem dano nem empurrão |
| `on_explosion_push(mob, centro)` | sim | número | uma explosão vai empurrar o mob; devolva por quanto multiplicar o empurrão (0 = nenhum, 2 = o dobro) |
| `on_player_attack(mob, jogador)` | sim | booleano | um jogador vai bater no mob (antes do dano); devolva false para o golpe não contar |
| `on_trample(mob, ponto)` | sim | booleano | o mob caiu numa terra arada e vai estragá-la; devolva false para impedir |
| `on_place_block(mob, ponto, bloco)` | sim | booleano | o mob vai colocar um bloco (enderman, golem de neve); devolva false para impedir |
| `on_shot_hit(mob, alvo, tipo)` | sim | booleano | um projétil que o mob atirou acertou (em quem, ou nil se foi um bloco; o tipo do projétil); devolva false para ele atravessar |
| `on_trade(mob, jogador)` | sim | — | um jogador fechou uma troca com o aldeão |
| `on_breathe(mob, respira)` | sim | booleano | a cada tick: o mob consegue respirar?; devolva false para ele ir ficando sem ar, true para respirar em qualquer lugar |
| `on_damaged(mob, dano, tipo)` | não | — | o mob acabou de perder vida (quanto, tipo do dano), já com armadura e efeitos |
| `on_damage_dealt(mob, alvo, dano)` | não | — | o mob acabou de ferir alguém (quem, quanto de vida tirou) |
| `on_shield(mob, dano)` | não | booleano | o mob vai levar um golpe; devolva true para bloquear tudo, como um escudo |
| `on_jump(mob)` | não | — | o mob pulou |
| `on_jump_power(mob, forca)` | não | número | o mob vai pular (força, 0.42 no normal); devolva a nova força |
| `on_walk_speed(mob, velocidade)` | não | número | a cada tick andando ou nadando (velocidade); devolva a nova |
| `on_fly_speed(mob, velocidade)` | não | número | a cada tick no ar (aceleração); devolva a nova |
| `on_visibility(mob, visibilidade)` | não | número | outro mob procura este como alvo (visibilidade: 1 = normal); devolva a nova (0.5 = só é visto pela metade da distância) |
| `on_griefing(mob, pode)` | não | booleano | o mob quer mudar o mundo (explodir blocos, pegar itens, comer grama); devolva false para impedir ou true para deixar mesmo com a regra desligada |
| `on_ender_teleport(mob, para)` | não | booleano | o enderman ou shulker vai se teleportar sozinho (para onde); devolva false para impedir |
| `on_effect_expired(mob, efeito)` | não | booleano | o tempo de um efeito do mob acabou; devolva false para ele ficar |
| `on_despawn(mob)` | não | booleano | a cada tick, quando o jogo confere se o mob deve sumir; devolva false para ele nunca sumir sozinho |
| `on_invulnerable(mob, tipo, imune)` | não | booleano | o jogo pergunta se o mob é imune a um dano (tipo do dano, resposta normal); devolva true para ele ser imune |
| `on_try_change_block(mob, ponto, de, para)` | sim | booleano | o mob vai trocar um bloco (centro, id de antes, id novo), como a ovelha que come a grama; devolva false para impedir |
| `on_looting(mob, matador, nivel)` | sim | número | o sorteio dos itens do mob pergunta o nível de Pilhagem (quem o matou, ou nil; nível); devolva o novo nível |
| `on_stared(mob, jogador)` | não | booleano | um jogador encarou o enderman (só o id); devolva false para ele não se irritar |
| `on_sound(mob, som, volume)` | não | número | um som preso ao mob vai tocar, como a tosquia ou o pulo da cabra (id do som, volume); devolva o novo volume (0 = mudo) |
| `on_enter_water(mob)` | sim | — | o mob entrou na água |
| `on_leave_water(mob)` | sim | — | o mob saiu da água |
| `on_enter_lava(mob)` | sim | — | o mob entrou na lava |
| `on_catch_fire(mob)` | sim | — | o mob começou a pegar fogo |
| `on_extinguish(mob)` | sim | — | o fogo do mob apagou |
| `on_land(mob)` | sim | — | o mob tocou o chão depois de estar no ar |
| `on_low_health(mob)` | sim | — | a vida do mob caiu para 25% ou menos |
| `on_full_health(mob)` | sim | — | a vida do mob voltou ao máximo |
| `on_day_start(mob)` | sim | — | amanheceu no mundo do mob |
| `on_night_start(mob)` | sim | — | anoiteceu no mundo do mob |
| `on_rained_on(mob)` | sim | — | começou a chover em cima do mob |
| `on_leave_lava(mob)` | sim | — | o mob saiu da lava |
| `on_half_health(mob)` | sim | — | a vida do mob caiu para a metade ou menos |
| `on_submerge(mob)` | sim | — | a cabeça do mob entrou na água |
| `on_surface(mob)` | sim | — | a cabeça do mob saiu da água |
| `on_rain_shelter(mob)` | sim | — | o mob deixou de tomar chuva |
| `on_turn_invisible(mob)` | sim | — | o mob ficou invisível |
| `on_turn_visible(mob)` | sim | — | o mob deixou de estar invisível |
| `on_glow_start(mob)` | sim | — | o mob começou a brilhar com contorno |
| `on_glow_stop(mob)` | sim | — | o mob parou de brilhar |
| `on_enter_darkness(mob)` | sim | — | o mob entrou num lugar escuro (luz 3 ou menos) |
| `on_leave_darkness(mob)` | sim | — | o mob saiu do escuro |
| `on_go_outside(mob)` | sim | — | o mob saiu para o céu aberto |
| `on_go_inside(mob)` | sim | — | o mob ficou embaixo de um teto |
| `on_freeze(mob)` | sim | — | o mob congelou de vez na neve fofa |
| `on_thaw(mob)` | sim | — | o mob descongelou por completo |
| `on_enter_village(mob)` | sim | — | o mob entrou numa vila |
| `on_leave_village(mob)` | sim | — | o mob saiu de uma vila |
| `on_leave_ground(mob)` | sim | — | o mob saiu do chão, por pulo ou queda |
| `on_noon(mob)` | sim | — | deu meio-dia no mundo do mob |
| `on_midnight(mob)` | sim | — | deu meia-noite no mundo do mob |
| `on_sunrise(mob)` | sim | — | o sol começou a nascer no mundo do mob |
| `on_sunset(mob)` | sim | — | o sol começou a se pôr no mundo do mob |
| `on_rain_start(mob)` | sim | — | começou a chover no mundo do mob |
| `on_rain_stop(mob)` | sim | — | parou de chover no mundo do mob |
| `on_thunder_start(mob)` | sim | — | começou uma tempestade no mundo do mob |
| `on_effects_start(mob)` | sim | — | o mob ganhou o primeiro efeito de poção |
| `on_effects_end(mob)` | sim | — | o mob ficou sem nenhum efeito de poção |
| `on_climb(mob)` | sim | — | o mob começou a subir uma escada ou parede |
| `on_low_air(mob)` | sim | — | o mob ficou com pouco ar |
| `on_enter_web(mob)` | sim | — | o mob entrou numa teia |
| `on_enter_powder_snow(mob)` | sim | — | o mob entrou na neve fofa |
| `on_player_near(mob)` | sim | — | um jogador chegou a 16 blocos do mob |
| `on_player_far(mob)` | sim | — | não há mais nenhum jogador a 16 blocos do mob |
| `on_lose_target(mob)` | sim | — | o mob ficou sem alvo |
| `on_grow_up(mob)` | sim | — | o filhote virou adulto |
| `on_noise(mob, barulho, ponto)` | sim | booleano | o mob fez um barulho que o sculk e o Warden percebem, como um passo (id do barulho, onde); devolva false para ninguém perceber |
| `on_death_message(mob)` | sim | booleano | o animal domado morreu e o jogo vai avisar o dono no chat; devolva false para não avisar |

## Item (`behavior/scripts/items/<item-id>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_use(jogador)` | sim | booleano | clique direito com o item na mão; devolva true para consumir o clique |
| `on_use_block(jogador, ponto, bloco)` | sim | booleano | clique direito num bloco com o item (centro do bloco, id do bloco); true consome |
| `on_hit(jogador, alvo)` | sim | booleano | o jogador bate numa entidade com o item; devolva false para cancelar |
| `on_break(jogador, ponto, bloco)` | sim | booleano | o jogador quebra um bloco com o item (centro do bloco, id); devolva false para impedir |
| `on_hold(jogador)` | sim | — | a cada tick com o item na mão principal |
| `on_consume(jogador)` | sim | — | terminou de usar o item (comer, beber) |
| `on_use_start(jogador)` | sim | booleano | começou a usar o item segurando o botão (comer, beber, puxar o arco, escudo); devolva false para impedir |
| `on_using(jogador, faltam)` | sim | — | a cada tick enquanto segura o uso (ticks que faltam para terminar) |
| `on_release(jogador, faltavam)` | sim | booleano | soltou o uso antes do fim, como ao atirar com o arco (ticks que faltavam); devolva false para o item não agir (o arco não atira) |
| `on_toss(jogador)` | sim | booleano | jogou o item no chão (tecla Q); devolva false para impedir |
| `on_pickup(jogador, quantidade)` | sim | — | pegou o item do chão (quantidade) |
| `on_craft(jogador, quantidade)` | sim | — | fabricou o item numa bancada (quantidade) |
| `on_smelt(jogador, quantidade)` | sim | — | tirou o item pronto de uma fornalha (quantidade) |
| `on_broken(jogador)` | sim | — | o item quebrou de tanto uso (ferramenta, arma, armadura) |
| `on_select(jogador, espaco)` | sim | — | passou a segurar o item ao trocar de espaço na barra (espaço, 1 a 9) |
| `on_critical(jogador, tipo, multiplicador)` | sim | número | acertou um golpe crítico com o item (tipo do alvo, multiplicador do dano, 1.5 no normal); devolva o novo multiplicador |
| `on_click_block(jogador, ponto, bloco)` | sim | booleano | clique esquerdo num bloco com o item (centro do bloco, id); devolva false para o bloco não ser quebrado |
| `on_broke_block(jogador, ponto, bloco)` | sim | — | o bloco acabou de quebrar com o item (centro do bloco, id) |
| `on_interact(jogador, alvo)` | sim | booleano | clique direito numa entidade com o item; devolva false para impedir |
| `on_kill(jogador, vitima, tipo)` | sim | — | matou alguém com o item na mão (vítima, tipo dela) |
| `on_sweep(jogador, tipo)` | sim | booleano | um golpe em área vai acontecer (tipo do alvo); devolva false para acertar só o alvo |
| `on_enchant(jogador, niveis)` | sim | — | encantou o item na mesa (níveis gastos) |
| `on_smith(jogador)` | sim | — | pegou o item pronto da mesa de ferraria |
| `on_mend(jogador, reparo)` | sim | — | Remendo consertou o item (durabilidade recuperada) |
| `on_cooldown(jogador, ticks)` | sim | booleano | o item vai entrar em recarga (ticks); devolva false para impedir |
| `on_swing(jogador)` | sim | — | balançou o item na mão, acertando ou não |
| `on_deselect(jogador, espaco)` | sim | booleano | vai deixar de segurar o item ao trocar de espaço na barra (espaço novo, 1 a 9); devolva false para impedir |
| `on_swap(jogador)` | sim | booleano | vai trocar o item da mão principal para a outra (tecla F); devolva false para impedir |
| `on_shoot(jogador, carga)` | sim | número | vai atirar com o arco ou a besta (carga em ticks); devolva a nova carga (-1 = não atira) |
| `on_shear(jogador, alvo)` | sim | booleano | vai tosquiar um mob com o item na mão; devolva false para impedir |
| `on_frame(jogador, acao)` | sim | — | pôs ou girou o item numa moldura (a ação: put ou rotate) |
| `on_equip(jogador, encaixe)` | sim | — | vestiu o item ou passou a segurá-lo (encaixe: main, off, head, chest, legs ou feet) |
| `on_unequip(jogador, encaixe)` | sim | — | tirou o item do corpo ou da mão (encaixe) |
| `on_wear(jogador, encaixe)` | sim | — | a cada tick com o item vestido (encaixe: head, chest, legs ou feet) |
| `on_offhand(jogador)` | sim | — | a cada tick com o item na outra mão |
| `on_cast(jogador)` | sim | booleano | vai lançar a vara de pesca; devolva false para impedir |
| `on_bite(jogador)` | sim | booleano | um peixe mordeu a isca; devolva false para ele escapar |
| `on_fish(jogador)` | sim | booleano | vai puxar o que pescou; devolva false para impedir |
| `on_fill(jogador, ponto)` | sim | booleano | vai encher o balde vazio (centro do bloco); devolva false para impedir |
| `on_nock(jogador, tem_flecha)` | sim | booleano | vai começar a puxar o arco (se tem flecha); devolva false para impedir |
| `on_brew(jogador)` | sim | — | tirou a poção pronta do suporte de poções |
| `on_riptide(jogador)` | sim | — | foi lançado pelo tridente com Correnteza |
| `on_shot_hit(jogador, alvo, tipo)` | sim | booleano | um projétil do jogador acertou algo enquanto ele segura o item (alvo, ou nil se foi um bloco; tipo do projétil); devolva false para não acertar |
| `on_screenshot(jogador)` | sim | — | F2 com o item na mão principal: a captura não vira PNG; dentro deste evento :take_photo() e :take_photo_into() usam a imagem da tela em vez dos raios |
| `on_try_pickup(jogador)` | sim | booleano | o jogador encosta no item caído, a cada tick; devolva false para ele não poder pegar |

## Bloco (`behavior/scripts/blocks/<bloco-id>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_use(jogador, ponto)` | sim | booleano | clique direito no bloco; devolva true para consumir o clique (o item da mão não é usado) |
| `on_break(jogador, ponto)` | sim | booleano | o jogador quebra o bloco; devolva false para impedir |
| `on_place(jogador, ponto)` | sim | booleano | o jogador coloca o bloco; devolva false para impedir |
| `on_click(jogador, ponto)` | sim | booleano | clique esquerdo no bloco; devolva false para ele não ser quebrado |
| `on_destroyed(jogador, ponto)` | sim | — | o bloco acabou de ser quebrado (já não está lá) |
| `on_bonemeal(jogador, ponto)` | sim | booleano | o jogador usa farinha de osso no bloco; devolva false para impedir |
| `on_stop_dig(jogador, ponto)` | sim | — | o jogador parou de quebrar o bloco antes do fim |
| `on_pick(jogador, ponto)` | sim | booleano | o jogador pega o bloco com o botão do meio; devolva false para impedir |
| `on_open(jogador, ponto)` | sim | booleano | o jogador vai abrir o menu do bloco (bloco com inventário); devolva false para impedir |
| `on_step(jogador, ponto)` | sim | — | o jogador começou a pisar no bloco |
| `on_leave(jogador, ponto)` | sim | — | o jogador saiu de cima do bloco (também ao pular) |
| `on_stand(jogador, ponto)` | sim | — | a cada tick em cima do bloco |
| `on_land(jogador, ponto)` | sim | — | o jogador caiu ou pulou em cima do bloco |
| `on_sneak(jogador, ponto)` | sim | — | o jogador agachou em cima do bloco |
| `on_jump(jogador, ponto)` | sim | — | o jogador pulou de cima do bloco |
| `on_enter(jogador, ponto)` | sim | — | os pés do jogador entraram no bloco (um que dá para atravessar) |
| `on_inside(jogador, ponto)` | sim | — | a cada tick com os pés dentro do bloco |
| `on_exit(jogador, ponto)` | sim | — | os pés do jogador saíram de dentro do bloco |
| `on_close(jogador, ponto)` | sim | — | o jogador fechou o menu do bloco |
| `on_shot(jogador, ponto, tipo)` | sim | booleano | um projétil de um jogador acertou o bloco (tipo do projétil); devolva false para não acertar |
| `on_explode(jogador, ponto)` | sim | booleano | uma explosão vai destruir o bloco (`jogador` é o mais perto); devolva false para ele resistir |
| `on_mob_step(jogador, ponto, mob)` | sim | — | um mob deu um passo em cima do bloco (o jogador mais perto, o centro do bloco, o mob) |
| `on_mob_land(jogador, ponto, mob)` | sim | — | um mob caiu em cima do bloco (o jogador mais perto, o centro do bloco, o mob) |
| `on_gone(jogador, ponto)` | sim | — | o bloco foi destruído por qualquer motivo que o jogo anuncia, não só por jogador (o jogador mais perto, o centro) |

## Efeito (`behavior/scripts/effects/<efeito>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_added(alvo, nivel)` | sim | — | o efeito começou na entidade (nível: 1 = I) |
| `on_tick(alvo, nivel)` | sim | — | a cada tick enquanto a entidade tem o efeito (nível) |
| `on_removed(alvo)` | sim | — | o efeito acabou ou foi tirado |
| `on_hurt(alvo, nivel, dano, tipo)` | não | número | o alvo vai tomar dano (nível, dano, tipo do dano); devolva o novo dano (0 = nenhum) |
| `on_attack(alvo, nivel, vitima, dano)` | não | número | o alvo vai ferir alguém (nível, id da vítima, dano); devolva o novo dano (0 = nenhum) |
| `on_heal(alvo, nivel, quanto)` | não | número | o alvo vai se curar (nível, quanto); devolva a nova cura (0 = nenhuma) |
| `on_jump_power(alvo, nivel, forca)` | não | número | o mob vai pular (nível, força: 0.42 no normal); devolva a nova força. Não muda jogadores |
| `on_walk_speed(alvo, nivel, velocidade)` | não | número | a cada tick do mob andando ou nadando (nível, velocidade); devolva a nova. Não muda jogadores |
| `on_death(alvo, nivel, tipo)` | sim | booleano | o alvo vai morrer (nível, tipo do dano); devolva false para ele sobreviver com meio coração |
| `on_kill(alvo, nivel, vitima, tipo)` | sim | — | o alvo matou alguém (nível, vítima, tipo dela) |
| `on_hit(alvo, nivel, vitima)` | sim | booleano | um jogador com o efeito bate numa entidade (nível, ela); devolva false para impedir |
| `on_break(alvo, nivel, ponto, bloco)` | sim | booleano | um jogador com o efeito quebra um bloco (nível, centro, id); devolva false para impedir |
| `on_projectile(alvo, nivel, tipo)` | sim | booleano | um projétil vai acertar o alvo (nível, tipo do projétil); devolva false para atravessar |
| `on_lightning(alvo, nivel)` | sim | booleano | um raio vai atingir o alvo; devolva false para poupar |
| `on_mount(alvo, nivel, montaria)` | sim | booleano | o alvo vai montar em algo (nível, a montaria); devolva false para impedir |
| `on_effect_check(alvo, nivel, efeito)` | sim | booleano | outro efeito vai entrar no alvo (nível deste, id do outro); devolva false para ele ser imune |
| `on_cleanse(alvo, nivel)` | sim | booleano | o efeito vai ser tirado antes da hora, como pelo leite; devolva false para ele ficar |
| `on_breathe(alvo, nivel, respira)` | sim | booleano | a cada tick, se o alvo consegue respirar (nível, resposta normal); devolva a nova resposta |
| `on_damaged(alvo, nivel, dano, tipo)` | não | — | o alvo perdeu vida (nível, quanto perdeu, tipo de dano) |
| `on_damage_dealt(alvo, nivel, ferido, dano)` | não | — | o alvo tirou vida de alguém (nível, id de quem, quanto) |
| `on_shield(alvo, nivel, dano)` | não | booleano | o alvo recebe um golpe com o escudo na mão (nível, dano); devolva true para bloquear, false para o golpe passar |
| `on_jump(alvo, nivel)` | não | — | o alvo pulou (nível) |
| `on_fly_speed(alvo, nivel, velocidade)` | não | número | a velocidade do alvo no ar, a cada tick (nível, velocidade); devolva a nova. Não muda jogadores |
| `on_visibility(alvo, nivel, visibilidade)` | não | número | um mob procura o alvo (nível, o quanto ele aparece: 1 é o normal); devolva o novo valor |
| `on_invulnerable(alvo, nivel, tipo, imune)` | não | booleano | o jogo pergunta se o alvo é imune a um dano (nível, tipo, resposta normal); devolva a nova resposta |
| `on_ender_teleport(alvo, nivel, destino)` | não | booleano | o alvo vai se teleportar como um enderman (nível, destino); devolva false para impedir |
| `on_noise(alvo, nivel, barulho, ponto)` | sim | booleano | o alvo fez um barulho que o sculk e o Warden percebem (nível, id do barulho, onde); devolva false para ninguém perceber |

## Menu (`behavior/scripts/forms/<nome>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_submit(player, button, values)` | sim | — | o jogador tocou um botão do menu (o id do botão e os campos de [[inputs]], em values.<id>) |

## Projétil (`behavior/scripts/projectiles/<nome>.lua`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `on_launch(projectile, owner)` | sim | — | acabou de sair (quem atirou, ou nil) |
| `on_tick(projectile)` | sim | — | a cada tick no ar |
| `on_hit(projectile, target, owner)` | sim | booleano | vai acertar uma entidade, antes do dano (ela e quem atirou); devolva false para atravessar |
| `on_hit_block(projectile, point, block, owner)` | sim | booleano | vai acertar um bloco (o centro, o id e quem atirou); devolva false para atravessar |
| `on_expire(projectile)` | sim | — | vai sumir porque o lifetime acabou |

## Função (o script de um `behavior/func/<nome>.toml`)

| Evento | Acesso ao mundo | Devolve | Quando |
| --- | --- | --- | --- |
| `run(jogador)` | sim | — | quando a função é executada (um dos gatilhos do TOML ou call()) |

Os parâmetros depois de `jogador` são os `args` do comando (veja [gatilhos.md](gatilhos.md)).
