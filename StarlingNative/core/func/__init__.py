"""Funções: código que não pertence a um mob (`behavior/func/<nome>.toml` + um script Lua).

    script = "scripts/func/chuva.lua"   # caminho dentro de behavior/

    [[trigger]]
    type = "command"                    # /chuva forte 3
    command = "chuva"                   # pode ter palavras fixas: "boiled spawn"
    permission = 2                      # 0 todos, 2 precisa de cheats (padrão 0)
    args = [{ name = "modo", type = "word" }, { name = "vezes", type = "integer" }]

    [[trigger]]
    type = "use_item"                   # clique direito com o item
    item = "meumod:varinha"

    [[trigger]]
    type = "timer"                      # para cada jogador online, a cada `every` ticks
    every = 24000
    chance = 0.1

    [[trigger]]
    type = "join"                       # eventos do jogador: veja PLAYER_TRIGGERS

    [[trigger]]
    type = "call"                       # só por call("chuva", jogador) de outros scripts

O script tem `function run(jogador, ...)`: os parâmetros depois do jogador são os `args` do
comando (texto, número ou booleano). Nos outros gatilhos eles chegam vazios (0, "" ou false).
`call()` funciona sempre, com ou sem o gatilho "call". O estado (`vars`, `cooldown`) da função é
um só para o mundo todo.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..script.api import BOOL, NUM, STR
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
COMMAND_RE = re.compile(r"^[a-z0-9_]+( [a-z0-9_]+)*$")
ITEM_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
# Gatilhos que rodam a função para um jogador quando algo acontece com ele.
PLAYER_TRIGGERS = {
    "sleep": "deita na cama",
    "wake": "sai da cama",
    "join": "entra no mundo/servidor",
    "leave": "sai do mundo/servidor",
    "respawn": "renasce (depois de morrer ou de voltar do End)",
    "dimension": "muda de dimensão (portal, /tp)",
    "craft": "pega o resultado de uma receita na mesa de trabalho ou no inventário",
    "level_up": "sobe de nível de experiência",
    "advancement": "completa um avanço (conquista)",
    "toss": "joga um item fora (tecla de soltar ou arrastando para fora do inventário)",
    "chat": "manda uma mensagem no chat",
    "enchant": "encanta um item na mesa de encantamentos",
    "brew": "tira uma poção pronta do suporte de poções",
    "smith": "pega o resultado da mesa de ferraria",
    "anvil": "pega o resultado da bigorna (renomear, consertar, encantar)",
    "shear": "tosquia um mob (ovelha, vaca-cogumelo, golem de neve...)",
    "gamemode": "vai mudar de modo de jogo (`:gamemode()` ainda mostra o antigo)",
    "teleport": "é teleportado por `/tp` ou `/teleport`",
    "sprint": "começa a correr",
    "fly": "começa a voar (criativo ou espectador)",
    "elytra_boost": "usa um foguete enquanto plana com élitros",
    "riptide": "se lança com um tridente com Correnteza",
    "egg": "joga um ovo",
    "bucket_mob": "pega um mob com o balde (peixe, axolote, girino)",
    "open_container": "abre um menu com itens (baú, fornalha, aldeão, bancada...)",
    "pickup_xp": "toca numa orbe de experiência (antes de recebê-la)",
    "set_spawn": "vai mudar o ponto de renascimento (cama, âncora, `/spawnpoint`)",
    "swap_hands": "troca os itens das duas mãos",
    "name_entity": "dá nome a um mob com uma etiqueta",
    "recipe_unlock": "desbloqueia uma receita no livro de receitas",
    "mend": "o encantamento Remendo conserta um item com experiência",
    "bed_enter": "vai deitar numa cama (antes de `sleep`, que confere se dá para dormir)",
    "deep_sleep": "dorme 5 segundos seguidos (já conta para pular a noite)",
    "fish": "puxa a vara com um peixe fisgado (pega o que pescou)",
    "sign_book": "assina um livro",
    "pickup_item": "pega um item do chão",
    "pickup_arrow": "pega uma flecha do chão",
    "bucket_empty": "despeja um balde (água, lava, neve fofa, peixe); só para quem entrou num servidor",
    "ignite_creeper": "acende um creeper com isqueiro ou bola de fogo",
    "place_hanging": "pendura uma moldura, quadro ou nó de laço; só para quem entrou num servidor",
    "sign_edit": "termina de escrever numa placa",
    "trade": "escolhe uma troca no menu do aldeão",
    "shield_disabled": "tem o escudo desativado por um golpe de machado",
    "hotbar": "troca de espaço na barra de itens",
    "xp_gain": "vai ganhar pontos de experiência",
    "armor_stand": "põe ou tira um item de um suporte de armadura",
    "unleash": "solta o laço de um mob",
    "lectern_book": "põe um livro num atril",
    "item_frame": "põe, gira, tira o item de uma moldura ou a quebra",
    "flower_pot": "planta algo num vaso de flor",
    "bow_draw": "começa a puxar o arco",
    # 1.1.0
    "stop_digging": "para de quebrar um bloco antes de ele quebrar",
    "creative_item": "pega ou põe um item pelo inventário do criativo",
    "grindstone": "pega o resultado do rebolo (tira encantamentos)",
    "advancement_step": "cumpre um critério de um avanço (um passo, não o avanço inteiro)",
    "swing": "golpeia com a mão (balança a arma), acertando ou não",
    "beacon": "escolhe os efeitos de um sinalizador",
    "item_cooldown": "um item entra em recarga (pérola do End, escudo, item com `:cooldown()`)",
    "lectern_page": "vira a página do livro de um atril",
    "loom": "escolhe um padrão no tear",
    "map": "preenche um mapa vazio",
    "open_sign": "abre uma placa para escrever",
    "pick_block": "pega um bloco ou mob com o botão do meio (escolher bloco)",
    "recipe_book": "clica numa receita do livro de receitas",
    "spectate": "passa a ver pelos olhos de um mob no modo espectador",
    "stonecutter": "escolhe uma receita no cortador de pedra",
    "lectern_take": "tira o livro de um atril",
    "end_gateway": "vai passar por um portal de passagem do End",
    "age_lock": "trava ou destrava o crescimento de um filhote com um dente-de-leão dourado",
    "level_down": "perde níveis de experiência (encantar, bigorna, comando)",
    "siege": "um cerco de zumbis começa perto de uma vila onde ele está",
    # 1.3.0
    "kill": "mata um mob ou outro jogador (quem leva o crédito pela morte)",
    "armor_hurt": "a armadura que ele veste vai perder durabilidade com um golpe",
    "feed": "alimenta um animal e ele entra no modo de procriar",
    "breed": "faz dois animais terem um filhote (antes de o filhote aparecer)",
    "food_change": "a barra de fome vai mudar (comer, ficar com fome, `:set_food`)",
    "close_container": "fecha um menu com itens (baú, fornalha, bancada...)",
    "tnt": "acende uma TNT (isqueiro, bola de fogo ou flecha com fogo)",
    "lightning": "faz cair um raio com um tridente com Canalização",
    "break_hanging": "quebra uma moldura ou um quadro",
    "world_loaded": "termina de carregar o mundo depois de entrar, renascer ou mudar de dimensão",
}
# 2.0.0: rodam no tick seguinte ao acontecimento (core/native/ganchos.py). `id`, `valor` e `lugar` são o que
# `jogador:event_id()`, `:event_value()` e `:event_pos()` devolvem.
QUEUED_TRIGGERS = {
    "attack": "bate numa entidade (id: o tipo dela)",
    "interact_entity": "clica com o botão direito numa entidade (id: o tipo dela)",
    "critical": "acerta um golpe crítico (id: o tipo do alvo; valor: multiplicador do dano)",
    "sweep": "acerta um golpe em área com a espada (id: o tipo do alvo)",
    "hit_block": "clica com o botão esquerdo num bloco (id: o bloco)",
    "use_block": "clica com o botão direito num bloco, ou toca nele (id: o bloco)",
    "break_block": "termina de quebrar um bloco (id: o bloco)",
    "place_block": "coloca um bloco (id: o bloco)",
    "shoot": "atira com o arco ou a besta (id: a arma; valor: carga em ticks)",
    "bucket_fill": "enche um balde vazio",
    "bonemeal": "usa farinha de osso (id: o bloco)",
    "trample": "estraga uma terra arada ao cair nela (id: o bloco; valor: distância da queda)",
    "smelt": "tira o item pronto da fornalha (id: o item; valor: quantidade)",
    "item_used_up": "gasta ou quebra o último item da mão (id: o item; valor: quantos havia)",
    "use_start": "começa a segurar o uso de um item: comer, beber, arco, escudo (id: o item; valor: a duração em ticks)",
    "use_release": "solta o uso de um item antes do fim (id: o item; valor: ticks que faltavam)",
    "consume": "termina de usar um item: comer, beber (id: o item)",
    "trade_done": "fecha uma troca com um aldeão (id: o item recebido; valor: quantidade)",
    "stop_spectating": "para de ver pelos olhos de um mob no modo espectador",
    "ender_pearl": "é teleportado por uma pérola do End (lugar: o destino; valor: o dano)",
    "chorus_teleport": "come uma fruta do coro e vai ser teleportado (id: o item; lugar: de onde saiu)",
    "use_portal": "atravessa um portal (id: nether_portal, end_portal ou end_gateway)",
    "death_respawn": "renasce depois de morrer",
    "end_return": "volta do End depois dos créditos",
    "bed_missing": "renasce, mas a cama ou a âncora não estava mais lá",
    "inventory_change": "tem alguma mudança no inventário",
    "stat": "ganha pontos numa estatística (id: a estatística; valor: quanto)",
    "see_entity": "tem uma entidade nova no alcance (id: o tipo dela)",
    "lose_entity": "tem uma entidade que saiu do alcance (id: o tipo dela)",
    "anvil_prepare": "põe itens na bigorna e ela calcula o resultado",
    "craft_prepare": "monta uma receita e o resultado aparece",
    "enchant_prepare": "põe um item na mesa de encantamentos e as opções aparecem (valor: custo da 3ª opção)",
    "run_command": "digita um comando qualquer (id: o comando, sem a barra)",
    "ring_bell": "toca um sino",
    "play_note": "toca um bloco musical (valor: a nota, 0 a 24)",
    "ignite_block": "acende fogo num bloco (id: a causa)",
    "cauldron": "muda o nível de um caldeirão (id: o motivo; valor: nível novo)",
    "mount": "monta num veículo ou animal (id: o tipo dele)",
    "dismount": "desce de um veículo ou animal (id: o tipo dele)",
    "projectile_hit": "acerta algo com um projétil (id: o tipo da entidade; \"\" se foi um bloco)",
    "heal": "recupera vida (valor: quanto)",
    "fall": "cai no chão (valor: distância da queda)",
    "jump": "pula",
    "hurt": "perde vida (id: o tipo do dano; valor: quanto)",
    "deal_damage": "fere alguém (id: o tipo da vítima; valor: quanto de vida tirou)",
    "shield_block": "bloqueia um golpe com o escudo (id: o tipo do dano; valor: dano bloqueado)",
    "totem": "é salvo por um Totem da Imortalidade (id: o item)",
    "death": "morre (id: o tipo do dano)",
    "equip": "troca um item das mãos ou da armadura (id: o item novo)",
    "effect_add": "recebe um efeito (id: o efeito; valor: nível, 1 = I)",
    "effect_end": "tem um efeito que acabou sozinho (id: o efeito; valor: nível)",
    # 2.2.0
    "fall_damage": "se machuca ao cair (id: o dano; valor: quanto)",
    "fire_damage": "se queima no fogo, na fogueira ou no magma (id: o dano; valor: quanto)",
    "lava_damage": "se queima na lava (id: o dano; valor: quanto)",
    "drown_damage": "leva dano por falta de ar (id: o dano; valor: quanto)",
    "hunger_damage": "leva dano de fome (id: o dano; valor: quanto)",
    "freeze_damage": "leva dano de frio (id: o dano; valor: quanto)",
    "suffocate_damage": "sufoca dentro de um bloco ou apertado (id: o dano; valor: quanto)",
    "magic_damage": "leva dano de magia, veneno ou Decomposição (id: o dano; valor: quanto)",
    "explosion_damage": "leva dano de explosão (id: o dano; valor: quanto)",
    "lightning_damage": "leva dano de um raio (id: o dano; valor: quanto)",
    "plant_damage": "se fura num cacto ou arbusto de amoras (id: o dano; valor: quanto)",
    "projectile_damage": "é atingido por um projétil (id: o dano; valor: quanto)",
    "mob_damage": "apanha de um mob (id: o dano; valor: quanto)",
    "pvp_damage": "apanha de outro jogador (id: o dano; valor: quanto)",
    "death_fall": "morre de queda (id: o dano)",
    "death_burn": "morre queimado (id: o dano)",
    "death_drown": "morre afogado (id: o dano)",
    "death_void": "morre no vazio (id: o dano)",
    "death_mob": "é morto por um mob (id: o dano)",
    "death_pvp": "é morto por outro jogador (id: o dano)",
    "death_explosion": "morre numa explosão (id: o dano)",
    "kill_player": "mata outro jogador (id: o dano)",
    "kill_boss": "mata um chefe: dragão, Wither, Warden ou guardião ancião (id: o tipo)",
    "attack_player": "bate em outro jogador",
    "attack_villager": "bate num aldeão",
    "break_ore": "quebra um minério (id: o bloco)",
    "break_log": "quebra um tronco de árvore (id: o bloco)",
    "break_leaves": "quebra folhas (id: o bloco)",
    "break_glass": "quebra um vidro (id: o bloco)",
    "break_spawner": "quebra um gerador de monstros (id: o bloco)",
    "break_chest": "quebra um baú (id: o bloco)",
    "ride_horse": "monta num cavalo, burro ou mula (id: o tipo)",
    "ride_minecart": "entra num carrinho (id: o tipo)",
    "ride_boat": "entra num barco ou jangada (id: o tipo)",
    "touch_item": "encosta num item no chão, mesmo sem poder pegar; repete a cada tick (id: o item)",
    "bundle_select": "escolhe um item dentro da trouxa (valor: a posição)",
    "safe_fall": "cai no modo criativo, sem se machucar (valor: blocos)",
    "phantom_check": "passa pelo sorteio dos phantoms, por estar sem dormir",
    "settings_change": "muda idioma, distância de visão ou outra opção do jogo que o servidor vê",
    "click_action": "toca num texto do chat ou botão com ação própria (id: a ação)",
    "permission_change": "vai ganhar ou perder permissão de comandos (valor: 0 a 4)",
    "vehicle_move": "anda de barco ou carrinho; repete a cada tick (id: o tipo)",
    "pushed": "é empurrado pelo jogo, por golpe, explosão ou script (valor: a força)",
    "recipe_filter": "abre, fecha ou filtra o livro de receitas (valor: 1 = só o que dá para fazer)",
    "grindstone_prepare": "põe algo no rebolo e o resultado aparece",
    "section_change": "passa para outro cubo de 16 blocos, também para cima e para baixo (valor: o andar)",
    "vehicle_hit": "bate num barco ou carrinho (id: o tipo; valor: o dano)",
    "block_loot": "quebra um bloco que vai soltar itens (id: o bloco; valor: experiência)",
    "horn": "toca o chifre de cabra",
    "drink": "bebe algo",
    "fluid_pickup": "tira um líquido do mundo",
    "fluid_pour": "põe um líquido no mundo",
    "spread_command": "é espalhado pelo comando /spreadplayers",
    "fish_catch": "puxa a linha com algo no anzol (valor: o desgaste da vara)",
    "pack_status": "responde ao pacote de texturas do servidor (valor: 0 = carregou)",
    "kill_monster": "mata um monstro (id: o tipo)",
    "kill_animal": "mata um animal (id: o tipo)",
    "kill_villager": "mata um aldeão (id: o tipo)",
    "kill_golem": "mata um golem (id: o tipo)",
    "drink_potion": "bebe uma poção (id: o item)",
    "drink_milk": "bebe leite (id: o item)",
    "eat_golden_apple": "come uma maçã dourada (id: o item)",
    "eat_bad_food": "come algo que faz mal: carne podre, olho de aranha, frango cru (id: o item)",
    "break_crop": "quebra uma plantação (id: o bloco)",
    "break_bed": "quebra uma cama (id: o bloco)",
    "break_sculk": "quebra um bloco de sculk (id: o bloco)",
    "break_obsidian": "quebra obsidiana (id: o bloco)",
    "break_stone": "quebra pedra, ardósia, netherrack ou pedra do End (id: o bloco)",
    "place_torch": "põe uma tocha (id: o bloco)",
    "place_bed": "põe uma cama (id: o bloco)",
    "place_tnt": "põe TNT (id: o bloco)",
    "place_chest": "põe um baú (id: o bloco)",
    "ride_pig": "monta num porco (id: o tipo da montaria)",
    "ride_strider": "monta num strider (id: o tipo da montaria)",
    "ride_camel": "monta num camelo (id: o tipo da montaria)",
    "ride_happy_ghast": "monta num ghast feliz (id: o tipo da montaria)",
    "chat_message": "escreve uma mensagem no chat (id: o texto escrito)",
}
# Estados comparados a cada tick do jogador.
STATE_TRIGGERS = {
    "sneak": "começa a agachar",
    "unsneak": "para de agachar",
    "sprint_stop": "para de correr",
    "fly_stop": "para de voar (criativo ou espectador)",
    "swim": "começa a nadar",
    "swim_stop": "para de nadar",
    "enter_water": "entra na água",
    "leave_water": "sai da água",
    "enter_lava": "entra na lava",
    "leave_lava": "sai da lava",
    "glide": "começa a planar com élitros",
    "glide_stop": "para de planar",
    "catch_fire": "começa a pegar fogo",
    "extinguish": "para de pegar fogo",
    "climb": "começa a subir uma escada ou trepadeira",
    "land": "encosta no chão depois de estar no ar",
    "raise_shield": "levanta o escudo",
    "low_health": "fica com 3 corações ou menos",
    "full_health": "fica com a vida cheia",
    "hungry": "fica com 3 coxinhas de fome ou menos",
    "rained_on": "começa a tomar chuva",
    "day_start": "vê o dia começar",
    "night_start": "vê a noite começar",
    "biome_change": "entra em outro bioma (id: o bioma)",
    "chunk_change": "passa para outro chunk (id: x,z do chunk)",
    # 2.2.0
    "submerge": "afunda a cabeça na água",
    "surface": "tira a cabeça da água",
    "low_air": "fica com pouco ar",
    "no_air": "fica sem ar e começa a se afogar",
    "half_health": "fica com metade da vida ou menos",
    "one_heart": "fica com 1 coração ou menos",
    "well_fed": "fica com a fome cheia",
    "starving": "fica com a fome zerada",
    "leave_ground": "sai do chão, por pulo ou queda",
    "climb_stop": "para de subir ou descer uma escada ou trepadeira",
    "lower_shield": "abaixa o escudo",
    "rain_shelter": "para de tomar chuva",
    "walk_start": "começa a se mover",
    "walk_stop": "fica parado por meio segundo",
    "freeze": "congela de vez na neve fofa e começa a levar dano",
    "thaw": "descongela por completo",
    "turn_invisible": "fica invisível",
    "turn_visible": "deixa de estar invisível",
    "glow_start": "começa a brilhar com contorno",
    "glow_stop": "para de brilhar",
    "absorption_start": "ganha corações amarelos",
    "absorption_end": "perde os corações amarelos",
    "enter_darkness": "entra num lugar escuro (luz 3 ou menos)",
    "leave_darkness": "sai do escuro",
    "go_outside": "sai para o céu aberto",
    "go_inside": "fica embaixo de um teto",
    "rain_start": "vê a chuva começar no mundo, também a natural",
    "rain_stop": "vê a chuva parar no mundo",
    "thunder_start": "vê a tempestade começar",
    "thunder_stop": "vê a tempestade acabar",
    "noon": "vê o meio-dia chegar",
    "sunset": "vê o sol começar a se pôr",
    "midnight": "vê a meia-noite chegar",
    "sunrise": "vê o sol começar a nascer",
    "full_moon": "vê anoitecer com lua cheia",
    "new_moon": "vê anoitecer sem lua",
    "enter_village": "entra numa vila",
    "leave_village": "sai de uma vila",
    "enter_raid": "entra na área de uma invasão",
    "leave_raid": "sai da área de uma invasão ou ela termina",
    "enter_nether": "chega ao Nether",
    "leave_nether": "sai do Nether",
    "enter_end": "chega ao End",
    "leave_end": "sai do End",
    "enter_deep": "desce abaixo da altura 0",
    "leave_deep": "sobe acima da altura 0",
    "high_place": "passa da altura 200",
    "fall_void": "cai no vazio, abaixo do fundo do mundo",
    "long_fall": "está caindo há 10 blocos ou mais",
    "hands_empty": "fica com as duas mãos vazias",
    "tool_worn": "fica com 10% ou menos da durabilidade do item da mão",
    "inventory_full": "fica sem espaço vazio no inventário",
    "inventory_space": "volta a ter espaço no inventário cheio",
    "armor_full": "fica com as 4 peças de armadura",
    "armor_none": "tira a última peça de armadura",
    "player_near": "chega a 16 blocos de outro jogador",
    "player_far": "fica sem outro jogador a 16 blocos",
    "monster_near": "fica com um monstro a 12 blocos",
    "monster_gone": "fica sem monstros a 12 blocos",
    "targeted": "vira o alvo de um mob",
    "untargeted": "deixa de ser o alvo dos mobs",
    "effects_start": "ganha o primeiro efeito de poção",
    "effects_end": "fica sem nenhum efeito de poção",
    "enter_powder_snow": "entra na neve fofa",
    "enter_web": "entra numa teia",
    "leave_web": "sai de uma teia",
    "enter_portal": "pisa dentro de um portal do Nether",
    "leave_portal": "sai de dentro de um portal do Nether",
    "step_ice": "pisa no gelo",
    "step_magma": "pisa num bloco de magma",
    "step_soul_sand": "pisa na areia das almas",
    "step_slime": "pisa num bloco de slime",
    "look_mob": "passa a olhar para uma entidade a até 16 blocos",
    "look_away": "para de olhar para a entidade",
    "look_up": "olha para cima",
    "look_down": "olha para baixo",
    "held_change": "passa a segurar outro item (id: o item)",
    "offhand_change": "muda o item da outra mão (id: o item)",
    "helmet_change": "troca o capacete (id: o novo; ar se tirou)",
    "chestplate_change": "troca o peitoral (id: o novo; ar se tirou)",
    "leggings_change": "troca a calça (id: a nova; ar se tirou)",
    "boots_change": "troca as botas (id: as novas; ar se tirou)",
    "ground_change": "pisa em outro tipo de bloco (id: o bloco)",
    "look_block": "olha para outro tipo de bloco a até 5 blocos (id: o bloco)",
    "facing_change": "vira para outro lado (id: o lado)",
    "pose_change": "muda de pose: em pé, agachado, nadando (id: a pose)",
    "health_change": "ganha ou perde vida (valor: a vida nova)",
    "armor_change": "ganha ou perde pontos de armadura (valor: os pontos)",
    "max_health_change": "muda a vida máxima (valor: a nova)",
    "air_change": "ganha ou perde ar (valor: o ar em ticks)",
    "light_change": "passa para um lugar com outra luz (valor: 0 a 15)",
    "altitude_change": "sobe ou desce um bloco (valor: a altura)",
    "hour_change": "vê passar uma hora do jogo (valor: a hora, de 0 a 23)",
    "new_day": "vê começar outro dia do mundo (valor: o número do dia)",
    "enter_cold": "entra num bioma frio, onde neva",
    "enter_hot": "entra num bioma quente e seco, como o deserto",
    "border_near": "chega a 10 blocos da borda do mundo",
    "animal_near": "fica com um animal a 12 blocos",
    "no_saturation": "gasta a saturação: a partir daí a fome começa a cair",
    "xp_change": "ganha ou perde experiência (valor: o total de pontos)",
    "speed_change": "fica mais rápido ou mais lento (valor: o atributo de velocidade)",
    "poison_start": "é envenenado",
    "wither_start": "recebe Decomposição",
    "regeneration_start": "começa a se regenerar",
    "slowness_start": "fica lento por um efeito",
    "blindness_start": "fica cego",
    "darkness_start": "recebe a Escuridão do Warden",
    "nausea_start": "fica enjoado",
    "levitation_start": "começa a levitar",
    "strength_start": "ganha Força",
    "weakness_start": "fica fraco",
    "slow_falling_start": "ganha Queda Lenta",
    "fire_resistance_start": "fica resistente ao fogo",
    "bad_omen_start": "recebe o Mau Presságio",
    "village_hero_start": "vira herói da vila",
    "enter_ocean": "entra num oceano",
    "enter_forest": "entra numa floresta",
    "enter_jungle": "entra numa selva",
    "enter_swamp": "entra num pântano",
    "enter_deep_dark": "entra na Escuridão Profunda, onde vive o Warden",
    "step_grass": "pisa na grama",
    "step_sand": "pisa na areia",
    "step_snow": "pisa na neve",
    "step_honey": "pisa num bloco de mel",
    "hold_weapon": "passa a segurar uma arma",
    "hold_light": "passa a segurar uma tocha ou lanterna",
    "creeper_near": "fica com um creeper a 8 blocos",
    "villager_near": "fica com um aldeão a 12 blocos",
    "idle_start": "fica 30 segundos sem sair do lugar",
    "idle_stop": "volta a andar depois de 30 segundos parado",
    "haste_start": "ganha Pressa",
    "jump_boost_start": "ganha Supersalto",
    "hunger_start": "recebe o efeito Fome",
    "water_breathing_start": "passa a respirar na água",
    "night_vision_start": "ganha Visão Noturna",
    "mining_fatigue_start": "recebe Fadiga",
    "enter_river": "entra num rio",
    "enter_mountain": "chega ao topo de uma montanha",
    "enter_mushroom": "entra num campo de cogumelos",
    "enter_lush_cave": "entra numa caverna exuberante",
    "enter_cherry": "entra num bosque de cerejeiras",
    "enter_badlands": "entra nas terras áridas",
    "step_farmland": "pisa em terra arada",
}
# Coisas do mundo: a função roda para o jogador mais perto do lugar.
WORLD_TRIGGERS = {
    "block_burn": "o fogo consome um bloco",
    "leaves_decay": "uma folha cai sozinha",
    "block_fade": "um bloco derrete ou um coral morre (id: o bloco de antes)",
    "block_form": "o frio forma gelo ou neve (id: o bloco novo)",
    "tree_grow": "uma muda ou um cogumelo vira árvore (id: a árvore)",
    "crop_grow": "uma plantação cresce (id: o bloco)",
    "sponge": "uma esponja puxa água",
    "piston": "um pistão empurra ou puxa (valor: quantos blocos)",
    "hopper_pickup": "um funil pega um item do chão (id: o item; valor: quantidade)",
    "portal_light": "um portal do Nether é aceso",
    "anvil_damage": "uma bigorna se desgasta (id: o bloco novo; ar se ela quebrou)",
    "beacon_on": "um sinalizador liga",
    "beacon_off": "um sinalizador desliga",
    "campfire_start": "algo é posto para assar na fogueira (id: o item)",
    "block_cook": "a fogueira termina de assar (id: o resultado)",
    "furnace_start": "uma fornalha começa a assar um item (id: o item)",
    "furnace_smelt": "uma fornalha termina um item (id: o resultado)",
    "brewing_start": "um suporte de poções começa a preparar (id: o ingrediente)",
    "compost": "algo é posto na composteira (id: o item)",
    "crafter_craft": "um fabricador automático fabrica (id: a receita)",
    "dispense_armor": "um ejetor veste alguém (id: o item)",
    "dispenser_shear": "um ejetor tosquia um mob (id: o tipo do mob)",
    "creeper_charged": "um raio carrega um creeper",
    "crystal_destroyed": "um cristal da luta do dragão é destruído",
    "mob_break_door": "um mob quebra uma porta (id: o tipo do mob)",
    "mob_change_block": "um mob muda um bloco: enderman, ovelha, devastador (id: o tipo do mob)",
    "exp_bottle": "um frasco de experiência quebra (valor: experiência)",
    "explosion": "uma explosão vai acontecer (valor: raio)",
    "firework": "um foguete estoura (valor: quantas explosões)",
    "item_despawn": "um item no chão some por tempo (id: o item)",
    "potion_splash": "uma poção arremessada quebra (id: o item)",
    "raid_wave": "uma onda de invasão aparece (valor: número da onda)",
    "raid_start": "uma invasão começa",
    "raid_victory": "os jogadores vencem uma invasão",
    "raid_loss": "os jogadores perdem uma invasão",
    "sculk_bloom": "um catalisador de sculk espalha sculk",
    "target_hit": "um projétil acerta um bloco alvo (valor: força do sinal, 0 a 15)",
    "vault_state": "um cofre das câmaras muda de estado (id: o estado)",
    "vehicle_create": "um barco ou carrinho é colocado (id: o tipo)",
    "vehicle_destroy": "um barco ou carrinho é destruído (id: o tipo)",
    "wind_burst": "uma carga de vento estoura",
    "mob_convert": "um mob vira outro (id: o tipo novo)",
    "chunk_generate": "um pedaço novo do mundo é gerado (lugar: o meio dele)",
    # 2.2.0
    "tune_note": "afina um bloco musical (valor: a nota nova)",
    "portal_build": "o jogo monta um portal do outro lado da viagem",
    "vault_loot": "um cofre das câmaras solta um item (id: o item)",
    "brewing_fuel": "um suporte de poções gasta pó de blaze (id: o item)",
    "furnace_fuel": "uma fornalha queima mais combustível (id: o item)",
    "brewing_done": "um suporte de poções termina de preparar",
    "item_drop": "um item aparece caído no mundo (id: o item; valor: quantidade)",
    "orb_merge": "dois orbes de experiência se juntam (valor: os pontos)",
    "block_change": "qualquer bloco vira outro, por qualquer motivo (id: o novo)",
    "fire_spread": "o fogo se espalha para outro bloco",
    "fluid_spread": "água ou lava escorre para outro bloco",
    "fluid_block": "água e lava se encontram e formam um bloco (id: o bloco)",
    "soil_wet": "a terra arada fica mais úmida (valor: 0 a 7)",
    "soil_dry": "a terra arada seca (valor: 0 a 7)",
    "piston_extend": "um pistão vai empurrar (valor: quantos blocos)",
    "piston_retract": "um pistão vai recolher (valor: quantos blocos)",
    "dispense_fail": "um ejetor não consegue usar o item (id: o item)",
    "mob_spawn": "um mob nasce sozinho (id: o tipo)",
    "spawner_spawn": "um gerador cria um mob (id: o tipo)",
    "egg_spawn": "um ovo gerador cria um mob (id: o tipo)",
    "patrol_spawn": "um saqueador de patrulha aparece (id: o tipo)",
    "structure_spawn": "um mob aparece junto com um pedaço novo do mundo (id: o tipo)",
    "pet_death": "um animal domado morre e avisa o dono (id: o tipo)",
    "mob_shoot": "um mob prepara uma flecha para atirar (id: o tipo do mob)",
    "mob_death": "um mob morre, por qualquer motivo (id: o tipo)",
    "mob_hurt": "um mob se machuca, por qualquer motivo (id: o tipo)",
    "mob_eat": "um mob come (id: o tipo)",
    "mob_step": "um mob dá um passo; acontece muito (id: o tipo)",
    "mob_shot": "um mob atira um projétil (id: o tipo)",
    "mob_place": "um mob ou o jogo põe um bloco (id: o tipo do mob)",
    "wing_flap": "um bicho bate as asas: dragão, abelha, papagaio, phantom (id: o tipo)",
    "projectile_land": "um projétil para em algum lugar (id: o tipo dele)",
    "splash": "algo cai na água (id: o tipo)",
    "lightning_near": "um raio cai no mundo",
    "fuse_lit": "um pavio é aceso: TNT ou creeper (id: o tipo)",
    "explode": "uma explosão acontece",
    "block_on": "uma alavanca, botão ou placa de pressão liga (id: o bloco)",
    "block_off": "uma alavanca, botão ou placa de pressão desliga (id: o bloco)",
    "tripwire": "algo passa no fio de uma armadilha (id: o bloco)",
    "jukebox_play": "uma jukebox começa a tocar",
    "jukebox_stop": "uma jukebox para de tocar",
    "chest_open": "um baú ou barril é aberto por alguém",
    "chest_close": "um baú ou barril é fechado",
    "wither_spawn": "um Wither termina de nascer",
    "anvil_break": "uma bigorna quebra",
    "anvil_land": "uma bigorna cai no chão",
    "chorus_grow": "a planta do coro cresce",
    "chorus_wither": "a flor do coro para de crescer",
    "end_portal_open": "o portal do End é aberto na fortaleza",
    "dripstone_land": "uma estalactite cai no chão",
    "lava_fizz": "a lava chia: tocou na água ou queimou algo",
    "torch_burnout": "uma tocha de redstone se apaga de tanto piscar",
    "eye_place": "alguém põe um olho do End na moldura do portal",
    "dripstone_drip": "uma estalactite pinga",
    "eye_break": "um olho do End se quebra no ar",
    "gateway_open": "um portal de passagem do End aparece",
    "copper_spark": "um raio solta faíscas no cobre",
    "wax_on": "alguém passa cera num bloco",
    "wax_off": "alguém tira a cera de um bloco",
    "scrape_copper": "alguém raspa a ferrugem do cobre",
    "shriek": "um gritador de sculk grita",
    "brush_finish": "alguém termina de escovar um bloco suspeito",
    "egg_crack": "um ovo de sniffer racha",
    "trial_spawn": "um gerador das câmaras cria um mob",
    "trial_reward": "um gerador das câmaras solta o prêmio",
    "door_open": "uma porta se abre, por qualquer motivo (id: o bloco)",
    "door_close": "uma porta se fecha (id: o bloco)",
    "trapdoor_open": "um alçapão se abre (id: o bloco)",
    "trapdoor_close": "um alçapão se fecha (id: o bloco)",
    "gate_open": "um portão de cerca se abre (id: o bloco)",
    "gate_close": "um portão de cerca se fecha (id: o bloco)",
    "lamp_on": "uma lâmpada de redstone acende (id: o bloco)",
    "lamp_off": "uma lâmpada de redstone apaga (id: o bloco)",
    "bulb_on": "um bulbo de cobre acende (id: o bloco)",
    "bulb_off": "um bulbo de cobre apaga (id: o bloco)",
    "campfire_lit": "uma fogueira apagada é acesa (id: o bloco)",
    "campfire_out": "uma fogueira se apaga (id: o bloco)",
    "candle_lit": "uma vela é acesa (id: o bloco)",
    "candle_out": "uma vela se apaga (id: o bloco)",
    "hive_full": "uma colmeia fica cheia de mel (id: o bloco)",
    "dispenser_on": "um ejetor ou liberador recebe sinal (id: o bloco)",
    "waterlogged": "um bloco se enche de água (id: o bloco)",
    "sculk_click": "um sensor de sculk percebe um barulho",
    "mob_teleport": "um mob se teleporta: enderman, shulker ou raposa (id: o tipo)",
    "mob_equip": "um mob veste uma armadura ou pega um equipamento (id: o tipo)",
    "grindstone_use": "alguém usa o rebolo",
    "smithing_use": "alguém usa a mesa de ferraria",
    "anvil_use": "alguém usa uma bigorna",
    "water_evaporate": "a água evapora, como no Nether",
    "cobweb_spawn": "o efeito Tecelagem cria teias",
    "trial_ominous": "um gerador das câmaras fica sinistro",
    "crop_ripe": "trigo, cenoura ou batata fica no ponto de colher (id: o bloco)",
    "composter_full": "uma composteira fica pronta (id: o bloco)",
    "observer_on": "um observador percebe uma mudança (id: o bloco)",
    "rail_on": "um trilho recebe energia (id: o bloco)",
    "rail_off": "um trilho perde a energia (id: o bloco)",
    "detector_rail": "um carrinho passa num trilho detector (id: o bloco)",
    "rod_strike": "um raio acerta um para-raios (id: o bloco)",
    "ore_glow": "um minério de redstone brilha: alguém tocou nele (id: o bloco)",
    "bed_occupied": "alguém deita numa cama, jogador ou aldeão (id: o bloco)",
    "crafter_on": "um fabricador recebe sinal (id: o bloco)",
}
# Coisas do mundo inteiro: a função roda uma vez para cada jogador do mundo.
GLOBAL_TRIGGERS = {
    "dragon_respawn": "o ritual para reviver o dragão começa",
    "weather_change": "o tempo é mudado por comando ou mod, sem contar o tempo natural (id: clear, rain ou thunder)",
    "time_skip": "a hora é mudada por comando ou mod (id: a causa; valor: a hora nova)",
    "night_skip": "os jogadores dormem e a noite é pulada (valor: a hora nova, em ticks)",
    "difficulty_change": "a dificuldade muda (id: a nova)",
    "game_rule_change": "uma regra do jogo muda (id: a regra; valor: o novo; 1 = ligada)",
    "spawn_change": "o ponto de nascimento do mundo muda",
    # 2.2.0
    "dragon_win": "o dragão é derrotado (valor: 1 se não foi a primeira vez)",
    "tick_rate_change": "a velocidade do jogo é mudada pelo /tick",
    "world_saved": "o mundo termina de ser salvo",
    "border_change": "a borda do mundo muda de tamanho (valor: em quantos ticks)",
    "sleep_count": "muda quantas pessoas estão dormindo (valor: quantas)",
    "border_move": "o centro da borda do mundo muda",
    "border_stop": "a borda do mundo termina de crescer ou encolher",
    "save_start": "o jogo começa a salvar o mundo",
}
# Todos os gatilhos, com o que a documentação diz de cada um (docs/ é gerada daqui).
TRIGGER_DOCS = {
    "command": "um comando: `command`, `permission` (0 a 4) e `args` opcionais",
    "use_item": "clique direito com o item `item` na mão",
    "timer": "para cada jogador online, a cada `every` ticks (`chance` opcional, 0 a 1)",
    "key": "aperta a tecla `key` (letra, número ou f1 a f12); `name` é o nome em Opções > Controles",
    **PLAYER_TRIGGERS,
    **QUEUED_TRIGGERS,
    **STATE_TRIGGERS,
    **WORLD_TRIGGERS,
    **GLOBAL_TRIGGERS,
    "call": "só por `call(\"nome\", jogador)` de outros scripts (documenta a intenção)",
}
TRIGGER_TYPES = tuple(TRIGGER_DOCS)
# tipo do argumento no comando -> tipo no Lua
ARG_TYPES = {"word": STR, "string": STR, "text": STR, "integer": NUM, "number": NUM, "boolean": BOOL}

KEY_NAME_RE = re.compile(r"[a-z0-9]|f([1-9]|1[0-2])")


@dataclass
class Command:
    words: str
    permission: int
    args: list  # [(nome, tipo do comando)]

    @property
    def usage(self) -> str:
        return " ".join([self.words] + [f"<{n}:{t}>" for n, t in self.args])


@dataclass
class Func:
    name: str
    path: str
    script: str  # caminho completo no .star
    commands: list = field(default_factory=list)
    items: list = field(default_factory=list)
    timers: list = field(default_factory=list)  # [(every, chance)]
    keys: list = field(default_factory=list)  # [(tecla, nome em Controles)]
    player_triggers: set = field(default_factory=set)  # chaves dos *_TRIGGERS
    arg_types: tuple = ()  # tipos Lua dos argumentos do run
    arg_names: tuple = ()


def compile_func(path: str, data: bytes, files: dict[str, bytes], errors: list[Diagnostic]) -> Func | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo da função deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"script", "trigger"}, path, errors)
    script = doc.get("script")
    if not isinstance(script, str) or not script.endswith(".lua"):
        errors.append(_diag(path, "script obrigatório: o caminho de um .lua dentro de behavior/"))
        return None
    full = script if script.startswith("behavior/") else f"behavior/{script}"
    if not full.startswith("behavior/scripts/"):
        errors.append(_diag(path, "script precisa estar em behavior/scripts/ (ex.: scripts/func/x.lua)"))
        return None
    if full not in files:
        errors.append(_diag(path, f"script aponta para arquivo inexistente: {full}"))
        return None
    fn = Func(name, path, full)
    triggers = doc.get("trigger", [])
    if not isinstance(triggers, list) or not triggers:
        errors.append(_diag(path, f"declare pelo menos um [[trigger]] ({', '.join(TRIGGER_TYPES)})"))
        return fn
    for i, t in enumerate(triggers):
        where = f"{path} [[trigger]] #{i + 1}"
        if not isinstance(t, dict):
            errors.append(_diag(where, "precisa ser uma tabela"))
            continue
        kind = t.get("type")
        if kind == "command":
            _expect_keys(t, {"type", "command", "permission", "args"}, where, errors)
            words = t.get("command")
            if not isinstance(words, str) or not COMMAND_RE.fullmatch(words):
                errors.append(_diag(where, "command deve ser o nome do comando, sem barra (ex.: \"chuva\")"))
                continue
            perm = t.get("permission", 0)
            if isinstance(perm, bool) or not isinstance(perm, int) or not 0 <= perm <= 4:
                errors.append(_diag(where, "permission deve ser de 0 (todos) a 4"))
                perm = 0
            args = []
            raw = t.get("args", [])
            if not isinstance(raw, list):
                errors.append(_diag(where, "args deve ser uma lista [{ name = ..., type = ... }]"))
                raw = []
            for j, a in enumerate(raw):
                if not isinstance(a, dict) or not NAME_RE.fullmatch(str(a.get("name", ""))) \
                        or a.get("type") not in ARG_TYPES:
                    errors.append(_diag(where, f"args[{j}] precisa de name (minúsculas) e type: "
                                               f"{', '.join(ARG_TYPES)}"))
                    continue
                if a["type"] == "text" and j != len(raw) - 1:
                    errors.append(_diag(where, "um argumento do tipo text (o resto da linha) precisa ser o último"))
                args.append((a["name"], a["type"]))
            types = tuple(ARG_TYPES[t] for _, t in args)
            if args:
                if fn.arg_types and fn.arg_types != types:
                    errors.append(_diag(where, "todos os comandos com args de uma função precisam ter os mesmos "
                                               "tipos de argumento (eles viram os parâmetros do run)"))
                fn.arg_types, fn.arg_names = types, tuple(n for n, _ in args)
            fn.commands.append(Command(words, perm, args))
        elif kind == "use_item":
            _expect_keys(t, {"type", "item"}, where, errors)
            item = t.get("item")
            if not isinstance(item, str) or not ITEM_RE.fullmatch(item):
                errors.append(_diag(where, "item deve ser um id namespace:nome"))
                continue
            fn.items.append(item)
        elif kind == "timer":
            _expect_keys(t, {"type", "every", "chance"}, where, errors)
            every, chance = t.get("every"), t.get("chance", 1.0)
            if isinstance(every, bool) or not isinstance(every, int) or every < 1:
                errors.append(_diag(where, "every deve ser um inteiro de ticks >= 1 (20 = 1 segundo)"))
                continue
            if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not 0 <= chance <= 1:
                errors.append(_diag(where, "chance deve ser um número de 0 a 1"))
                continue
            fn.timers.append((every, float(chance)))
        elif kind == "key":
            _expect_keys(t, {"type", "key", "name"}, where, errors)
            key, nome = t.get("key"), t.get("name")
            if not isinstance(key, str) or not KEY_NAME_RE.fullmatch(key):
                errors.append(_diag(where, 'key deve ser uma letra, um número ou f1 a f12, em minúsculas (ex.: "r")'))
                continue
            if not isinstance(nome, str) or not nome.strip():
                errors.append(_diag(where, "name é obrigatório: o nome da tecla em Opções > Controles"))
                continue
            fn.keys.append((key, nome))
        elif kind == "call":
            _expect_keys(t, {"type"}, where, errors)
        elif kind in TRIGGER_DOCS:
            _expect_keys(t, {"type"}, where, errors)
            fn.player_triggers.add(kind)
        else:
            errors.append(_diag(where, f"type deve ser um de: {', '.join(TRIGGER_TYPES)}"))
    return fn
