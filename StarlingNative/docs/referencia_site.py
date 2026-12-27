"""Gera as páginas de referência do site (site/src/content/docs/referencia/*.mdx) a partir do core/.

Uso, na pasta do StarlingNative:
    python3 docs/referencia_site.py <pasta-saida>

Normalmente quem chama é o site/sincronizar.py. Os cartões usam os componentes CartaoMetodo,
CartaoEvento e Selo de site/src/components/. Nada aqui é escrito à mão: para mudar um método,
mude core/script/api.py; para pôr um método novo numa categoria, mude CATEGORIAS abaixo (o teste
test_todo_metodo_tem_uma_categoria falha se esquecer).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
sys.path.insert(0, str(RAIZ / "docs"))

import gatilhos_doc  # noqa: E402
import gerar_referencia  # noqa: E402
from core.func import TRIGGER_DOCS  # noqa: E402
from core.script import api  # noqa: E402

BASE = "/starling-devtools"

# slug -> (título, frase de abertura, métodos)
CATEGORIAS: dict[str, tuple[str, str, tuple[str, ...]]] = {
    "acontecimento": ("Dados do gatilho", "Dentro de uma função: onde foi, o id e o número do que a disparou.", (
        "event_pos", "event_id", "event_value",
    )),
    "entidade": ("Entidade", "Quem é a entidade: tipo, nome, tags, atributos, aparência e comandos.", (
        "type", "is_player", "uuid", "name", "set_name", "show_name", "has_tag", "add_tag", "remove_tag",
        "is_baby", "set_baby", "is_invisible", "set_invisible", "is_glowing", "set_glowing", "is_silent",
        "set_silent", "ticks_lived", "attribute", "set_attribute", "set_persistent", "air", "set_air",
        "run_command",
        "width", "height", "eye_height", "pose", "is_sitting", "max_air", "has_gravity", "custom_name",
        "is_name_visible", "category", "attribute_base", "add_modifier", "remove_modifier", "has_modifier",
        "can_breathe_underwater", "eye_fluid", "watchers", "emit_vibration", "set_locator_color",
        "minecart_fuel", "set_minecart_fuel", "prime_minecart", "set_minecart_block", "orb_value",
        "minecart_max_speed", "minecart_fuse", "set_minecart_push", "set_minecart_command", "is_hopper_enabled",
        "set_hopper_enabled", "pickup_delay", "set_frame_rotation",
        "shake_minecart",
    )),
    "vida-e-combate": ("Vida e combate", "Vida, dano, alvo, fogo, frio e quem atacou.", (
        "health", "max_health", "is_alive", "set_health", "heal", "hurt", "attack", "kill", "remove", "absorption",
        "set_absorption", "set_invulnerable", "last_attacker", "knockback", "arrow_count", "set_arrow_count",
        "is_blocking", "target", "set_target", "on_fire", "fire_ticks", "set_fire", "extinguish", "frozen_ticks",
        "set_frozen_ticks", "owner", "is_tamed",
        "damage_cooldown", "set_damage_cooldown", "is_invulnerable", "is_fire_immune", "set_fire_immune",
        "last_victim", "kill_credit",
        "can_freeze", "stinger_count", "set_stinger_count", "is_immune_to_damage", "reset_fall_distance",
        "invulnerable_ticks", "set_invulnerable_ticks", "bite",
        "set_use_ticks", "spin_attack",
    )),
    "movimento-e-posicao": ("Movimento e posição", "Onde está, para onde olha, como anda, monta e procura "
                            "outras entidades.", (
        "pos", "eye_pos", "velocity", "distance", "on_ground", "in_water", "in_lava", "under_water",
        "fall_distance", "hit_wall", "look_dir", "yaw", "pitch", "set_rotation", "move_to", "stop", "look_at",
        "jump", "set_velocity", "push", "teleport", "set_no_gravity", "is_sprinting", "set_sprinting",
        "is_swimming", "is_crouching", "is_gliding", "is_climbing", "is_sleeping", "wake_up", "vehicle", "ride", "dismount",
        "has_passengers", "is_riding", "eject_passengers", "set_no_ai", "can_see", "looking_at",
        "looking_at_entity", "nearest", "nearby",
        "facing", "distance_to", "is_moving", "sit", "is_seated",
        "block_pos", "previous_pos", "body_yaw", "set_body_yaw", "head_yaw", "set_head_yaw", "sync_velocity",
        "hit_vertical", "block_below", "block_below_pos", "portal_cooldown", "set_portal_cooldown",
        "root_vehicle", "passengers", "driver", "shares_vehicle", "teleport_dimension", "leash_to",
        "leash_to_fence", "unleash", "leash_holder", "is_leashed", "start_gliding", "stop_gliding",
        "gliding_ticks",
        "is_jumping", "move_input", "random_teleport", "sleep_at", "sleeping_pos", "has_collision",
        "set_collision", "up_dir", "turned", "all_passengers", "is_on_rails",
        "walking_to", "can_use_portal", "bed_direction", "ride_player",
    )),
    "jogador": ("Jogador", "Chat, fome, experiência, modo de jogo, voo e barra de itens. Quase todos "
                "valem só para jogadores.", (
        "tell", "broadcast", "action_bar", "show_title", "food", "set_food", "saturation", "set_saturation",
        "add_exhaustion", "xp_level", "set_xp_level", "give_xp", "xp_total", "gamemode", "set_gamemode",
        "is_creative", "is_spectator", "is_flying", "set_can_fly", "set_spawnpoint", "selected_slot",
        "set_selected_slot",
        "xp_progress",
        "feed", "xp_to_next_level", "give_levels", "set_xp_points", "attack_charge", "can_harm", "can_reach",
        "strike", "mine_block", "can_harvest", "show_fake_block", "set_tab_text", "play_private_sound",
        "stop_sound", "fly_speed", "set_fly_speed", "can_fly", "stat", "add_stat", "has_advancement",
        "give_advancement", "remove_advancement", "knows_recipe", "give_recipe", "remove_recipe", "language",
        "ping", "permission_level", "set_nickname", "set_vanished", "kick", "last_death_pos",
        "last_death_dimension", "respawn_pos",
        "is_host", "may_build", "can_use_commands", "set_xp_total", "sleep_ticks",
        "set_sleep_ignored", "is_sleep_ignored", "clear_last_death", "clear_spawnpoint", "previous_gamemode",
        "nickname", "recipe_count", "use_held", "respawn",
        "collect", "xp_cooldown", "set_xp_cooldown", "set_warden_cooldown", "mend_with_xp",
        "counts_for_sleep", "set_sleep_ticks", "set_attack_ticks", "attack_delay", "is_fake_player",
        "has_infinite_items", "has_menu_open", "close_menu", "cursor_item", "standing_on",
        "client_name", "open_container",
        "set_locator_icon", "attack_ticks", "reset_stat",
    )),
    "inventario-e-itens": ("Inventário e itens", "Mãos, inventário, equipamento, itens no chão e dados "
                           "guardados no item.", (
        "held_item", "set_held_item", "held_count", "offhand_item", "set_offhand_item", "consume_held",
        "damage_held", "damage_offhand", "move_held_item", "give_held_item", "open_storage", "storage_count", "drop_storage", "pack_into", "unpack_held", "give", "take_item", "count_item", "clear_inventory",
        "inventory_item", "equipment", "set_equipment", "drop_item", "drop_at", "item_cooldown",
        "set_item_cooldown", "item_data", "set_item_data", "item_number", "set_item_number", "convert_item",
        "held_damage", "held_max_damage", "held_name", "set_held_name", "repair_held",
        "is_using_item", "use_ticks_left", "start_using_item", "stop_using_item", "item_cooldown_left",
        "clear_item_cooldown", "open_ender_chest", "ender_item", "set_ender_item", "set_inventory_item",
        "inventory_count", "empty_slots", "throw_item", "held_enchantment", "enchant_held", "held_lore",
        "set_held_lore", "set_held_unbreakable", "armor_set", "armor_pieces", "swap_hands", "item_has_tag", "ground_item",
        "ground_item_count", "set_pickup_delay",
        "has_item", "is_inventory_full", "find_slot", "swap_slots", "drop_slot",
        "drop_inventory", "transfer_item", "random_item", "sort_inventory", "repair_inventory",
        "held_durability", "max_stack", "held_max_stack", "item_exists", "is_holding",
        "is_wearing", "worn_count", "armor_points", "unequip", "throw_item_at",
    )),
    "comida": ("Comida e fome", "O que cada comida dá, a fome do jogador, comer, cozinhar, plantações e blocos de "
               "cozinha.", (
        "is_food", "food_value", "food_saturation", "can_always_eat", "eat_seconds", "food_remainder",
        "food_has_effect", "is_drink", "is_meat", "is_fish", "is_raw_food", "is_cooked_food",
        "is_animal_food", "eats", "cooked_item", "cook_seconds", "cook_xp", "smelted_item",
        "burn_seconds", "compost_chance", "cook_held", "cook_inventory", "needs_food", "can_eat",
        "can_sprint", "exhaustion", "set_exhaustion", "add_food", "remove_food", "add_saturation",
        "fill_food", "clear_food", "missing_food", "food_percent", "is_starving", "is_hungry",
        "holds_food", "held_food_value", "is_eating", "eating_item", "eat_seconds_left", "eat",
        "eat_held", "has_food", "count_food", "total_food_value", "best_food", "weakest_food",
        "eat_from_inventory", "auto_eat", "feed_nearby", "crop_age", "crop_max_age", "is_crop_mature",
        "grow_crop", "harvest_crop", "cake_slices", "eat_cake", "honey_level", "set_honey_level",
        "compost_level", "cauldron_level", "is_lit", "set_lit",
    )),
    "baus": ("Baús e armazenamento", "Itens guardados em baús, barris, fornalhas e nos blocos com `storage`.", (
        "container_size", "container_item", "container_count", "count_container_item", "add_container_item",
        "take_container_item",
    )),
    "mundo-e-blocos": ("Mundo e blocos", "Blocos, luz, hora, clima, regras do jogo, explosões e entidades "
                       "novas.", (
        "block_at", "set_block", "break_block", "fill_blocks", "block_property", "block_light", "sky_light",
        "can_see_sky", "time_of_day", "set_time", "is_day", "is_night", "day", "game_time", "is_raining",
        "is_raining_here", "is_thundering", "set_weather", "biome", "dimension", "difficulty", "sea_level",
        "is_hardcore", "game_rule_on", "game_rule_number", "set_game_rule", "explode", "strike_lightning", "spawn",
        "drop_xp",
        "set_block_property", "set_sign_text", "rotate_block", "is_powered", "redstone_power", "is_air", "fall_block", "light_level", "biome_at",
        "surface_y", "min_y", "max_y", "seed", "is_loaded", "is_village", "local_difficulty", "rain_level",
        "world_spawn", "set_world_spawn", "find_biome", "find_structure", "in_structure", "biome_temperature",
        "biome_has_tag", "set_biome", "place_feature", "place_structure", "border_size", "border_center",
        "inside_border", "set_border_size", "set_border_center", "set_border_damage", "bone_meal",
        "block_has_tag", "drop_block_loot", "block_state", "is_sturdy", "place_block", "copy_block",
        "random_tick_block", "schedule_tick", "block_break_effect", "crack_block", "count_blocks",
        "replace_blocks", "find_block", "fluid_at", "fluid_amount", "is_fluid_source", "fluid_flow",
        "clear_line", "ray_hit", "has_path", "has_space", "entities_at", "players", "player_count", "explode_at",
        "drop_loot_table",
    )),
    "direcao-e-grupos": ("Direção e grupos", "Pontos em volta da entidade, para onde está virada, todos os que estão por perto e empurrões.", (
        "pos_ahead", "pos_behind", "pos_left", "pos_right", "random_pos",
        "random_ground_pos", "ground_pos", "height_above_ground", "angle_to", "is_facing",
        "is_behind", "is_looking_at", "direction_to", "vec_to", "flat_distance",
        "speed", "moved_distance", "in_box", "is_near_block", "is_underground",
        "is_enclosed", "count_near", "farthest", "random_near", "weakest_near",
        "strongest_near", "monsters_near", "animals_near", "items_near", "visible_near",
        "looked_at_by", "hurt_near", "heal_near", "push_near", "pull_near",
        "effect_near", "ignite_near", "tell_near", "remove_near", "alert_near",
        "dash", "step_back", "launch_up", "leap_to", "pull_to",
        "push_from", "swap_with", "teleport_near", "teleport_behind", "flee_from",
        "circle_around", "turn", "face_away",
        "circle_pos", "pos_toward", "pos_between", "height_diff", "is_right_of",
        "players_near", "nearest_player", "villagers_near", "same_dimension", "glow_near",
        "freeze_near", "clear_effects_near", "target_near", "stop_near", "gather_near",
    )),
    "formas-e-terreno": ("Formas e terreno", "Esferas, linhas e caixas de blocos, detalhes de cada bloco, invasões e o céu.", (
        "fill_sphere", "hollow_sphere", "fill_disk", "block_ring", "block_line",
        "block_column", "hollow_box", "replace_near", "block_friction", "block_hardness", "block_light_emission",
        "break_speed", "is_suffocating", "floor_height", "in_world", "is_ticking",
        "can_place", "fluid_height", "conducts_redstone", "direct_power", "lightning_target",
        "can_spawn", "spawn_group", "spawn_natural", "entity_count", "loaded_chunks",
        "vibration_at", "world_event", "moon_phase", "sky_darkness", "ticks_until",
        "set_rain_level", "set_spawning", "set_border_warning", "raid_wave", "raid_waves",
        "raid_health", "is_dragon_dead",
        "is_slime_chunk", "is_chunk_forced", "force_chunk", "forced_chunks", "enchant_power",
        "redstone_from", "pop_item", "container_viewers", "set_container_loot", "remove_block",
        "set_day_speed", "pause_time", "tick_rate", "world_type", "world_height",
        "save_world", "entity_on_line", "xp_near", "mob_limit", "set_mob_limit",
        "monsters_can_spawn", "raid_omen", "set_raid_omen", "raid_progress", "raid_total_health",
        "raid_status", "raiders", "respawn_dragon", "reset_crystals", "update_fluid",
        "tick_block", "update_neighbors", "age_copper", "clean_copper", "wax_block",
        "unwax_block", "is_replaceable", "blast_resistance",
        "is_unobstructed", "fit_block", "resend_block", "roll_container_loot", "chunk_viewers",
        "clock_ticks", "real_ms", "set_clock_ticks", "place_placed_feature", "raid_bonus_wave", "raid_started",
    )),
    "mobs": ("Mobs e aldeões", "Comportamento do mob, a casa dele, o caminho que ele faz e os aldeões.", (
        "is_aggressive", "set_aggressive", "has_ai", "pause_ai", "is_navigating", "set_navigation_speed",
        "set_home", "clear_home", "has_home", "home_pos", "in_home", "can_pick_up_items",
        "set_can_pick_up_items", "is_left_handed", "set_left_handed", "set_sitting", "set_can_open_doors",
        "set_can_float", "set_path_cost", "is_persistent", "remove_goal", "equipment_drop_chance",
        "in_melee_range", "profession", "set_profession", "villager_level", "set_villager_level",
        "villager_type", "set_villager_type",
        "can_float", "can_open_doors", "navigation_speed", "home_radius", "is_ai_paused",
        "idle_ticks", "goal_count", "is_goal_running", "fly_to", "in_raid",
        "trading_with", "trade_count", "remove_trade",
        "dragon_phase", "set_dragon_phase", "dragon_crystals", "can_pass_doors", "set_can_pass_doors",
        "set_idle_ticks", "set_brain_target", "set_jumping", "slime_hop", "set_merchant_xp",
        "walking_speed", "hook_owner", "arrow_pickup", "play_sound_on", "add_trade",
        "set_boss_bar_darkness", "set_boss_bar_fog", "set_boss_bar_music",
    )),
    "projeteis": ("Projéteis", "Atirar, arremessar e mudar flechas.", (
        "throw_projectile", "shoot", "shoot_at", "set_owner", "arrow_damage", "set_arrow_damage", "set_arrow_critical",
        "set_pierce_level", "set_arrow_pickup",
        "hooked_entity", "is_critical_arrow", "pierce_level",
        "in_open_water", "deflect",
    )),
    "enfeites-e-times": ("Enfeites e times", "Texto, bloco e item flutuantes, e os times do /team.", (
        "spawn_text", "spawn_block_display", "spawn_item_display", "set_display_text", "set_display_scale",
        "set_display_billboard", "team", "join_team", "leave_team", "set_team_color",
        "is_display", "set_display_background", "set_display_alignment", "set_display_light", "set_display_glow_color",
        "set_display_line_width", "set_display_opacity", "set_display_text_shadow", "set_display_see_through", "set_display_range",
        "set_display_ground_shadow", "set_display_smooth", "set_display_offset", "set_display_tilt", "animate_display",
        "set_display_block", "set_display_item", "set_team_prefix", "set_team_suffix", "set_friendly_fire",
        "set_team_name_tags", "set_team_collision", "team_size",
        "set_team_title", "set_team_see_invisible", "set_team_death_messages", "set_display_size",
        "set_display_item_mode",
    )),
    "efeitos-e-particulas": ("Efeitos e partículas", "Efeitos de poção e partículas.", (
        "add_effect", "remove_effect", "clear_effects", "has_effect", "effect_level", "effect_time",
        "effect_color", "particles", "particles_at",
        "is_immune_to_effect", "effect_count", "effect_at", "particle_line", "particle_ring",
        "particle_sphere", "particle_spiral", "particle_box", "particle_burst",
        "entity_event",
    )),
    "animacoes-e-sons": ("Animações e sons", "Animações do modelo (GeckoLib), braço e sons.", (
        "play_animation", "stop_animation", "render_stat", "set_variant", "variant", "set_layer", "layer", "swing", "play_sound",
        "play_sound_at",
        "broadcast_sound", "sound_behind",
    )),
    "tela-e-camera": ("Tela e câmera", "O que aparece na tela do jogador: overlays, flash, texto, filtros e "
                      "a câmera em outro ponto.", (
        "show_form", "open_book", "show_overlay", "hide_overlay", "flash", "shake_screen", "mute_world", "show_text", "view_from", "view_to", "view_reset", "in_remote_view",
        "add_post_effect", "remove_post_effect", "clear_post_effects",
        "set_post_effect_strength", "post_effect_strength", "has_post_effect",
        "broadcast_title", "broadcast_action_bar",
    )),
    "hud": ("HUD", "O HUD do mod (behavior/hud/), barra de chefe, avisos no canto da "
                  "tela e placar lateral.", (
        "show_hud", "hide_hud", "set_hud_value", "set_hud_text", "show_boss_bar", "hide_boss_bar", "toast",
        "set_sidebar", "clear_sidebar",
    )),
    "fotos": ("Fotos", "Câmera fotográfica: tirar, guardar, imprimir, empilhar e pendurar fotos.", (
        "take_photo", "take_photo_from", "has_hidden_photo", "drop_hidden_photo", "give_hidden_photo",
        "take_photo_into", "print_photo", "photo_count", "photo_list_count", "photo_generation",
        "photo_list_add", "photo_list_take", "show_photo_list", "stack_photo", "unstack_photo",
        "place_photo_frames", "glow_photo_frames", "remove_photo_frames", "add_chromatic_layer", "copy_photo",
        "edit_photo",
    )),
    "dados-salvos": ("Dados salvos", "Números e textos que ficam salvos no mundo, na entidade, no jogador "
                     "ou no bloco.", (
        "world_number", "set_world_number", "add_world_number", "entity_number", "set_entity_number",
        "add_entity_number", "player_text", "set_player_text", "block_number", "set_block_number",
        "add_block_number", "clear_block_data",
    )),
}

# Tipo interno -> (nome no Unbreakable, nota curta)
TIPOS = {
    api.NUM: ("number", ""), api.STR: ("string", ""), api.BOOL: ("boolean", ""), api.ENT: ("entity", ""),
    api.VEC: ("vec", ""), api.LIST: ("list", ""), api.UNIT: ("nada", ""), api.ID: ("entity", "só o id"),
    api.SELF: ("entity", "o próprio"), api.FONTE: ("damage_source", ""),
    api.PT: ("entity ou vec", ""),
    api.PARTICLE: ("string", "id de partícula, escrito direto entre aspas"),
    api.EFFECT: ("string", "id de efeito, escrito direto entre aspas"),
    api.LITERAL: ("string", "escrito direto entre aspas"),
    api.OVERLAY: ("string", "nome de um overlay de behavior/overlays/, entre aspas"),
    api.PROJECTILE: ("string", "nome de um projétil de behavior/projectiles/, entre aspas"),
    api.BOOK: ("string", "nome de um livro de behavior/books/, entre aspas"),
    api.FORM: ("string", "nome de um menu de behavior/forms/, entre aspas"),
    api.FORM_VALUES: ("form_values", "os campos de [[inputs]] (values.id)"),
    api.HUD: ("string", "nome de um HUD de behavior/hud/, entre aspas"),
    api.UI_SCREEN: ("screen", "a tela; veja a página HUD"),
    api.UI_DATA: ("data", "o [data] do HUD (data.chave)"),
    api.UI_PLAYER: ("player", "o próprio jogador (player.health...)"),
    api.UI_NUM: ("string", "chave de número do [data] do HUD, entre aspas"),
    api.UI_TXT: ("string", "chave de texto do [data] do HUD, entre aspas"),
    api.COLOR: ("string", "cor \"#RRGGBB\", entre aspas"),
    api.LAYER: ("string", "nome de uma camada de [visual.layers] que tenha options"),
    api.VARIANT: ("string", "nome de uma variante de [visual.variants] do mob, ou \"default\""),
    api.ANIM: ("string", "nome de um gatilho de [triggers] dos controls, entre aspas"),
    api.RENDER_STAT: ("string", "um de: " + ", ".join(api.RENDER_STATS) + ", entre aspas"),
    api.HAND: ("string", "\"main\" ou \"off\", entre aspas"),
    api.SHADER_LEVELS: ("string", "nome de um filtro com `levels` no .toml, entre aspas"),
    api.SHADER: ("string", "nome de um filtro de assets/shaders/, entre aspas"),
}

VALORES = {
    "number": "1", "string": '"texto"', "boolean": "true", "entity": "alvo", "vec": "vec(0, 64, 0)",
    "entity ou vec": "mob:pos()",
}
# Textos com sentido para cada nome de argumento, para o exemplo do cartão funcionar no jogo.
VALORES_POR_NOME = {
    "dano": '"minecraft:fall"', "evento": '"minecraft:step"', "subtitulo": '"Boa sorte"',
    "item": '"minecraft:diamond"', "bloco": '"minecraft:stone"', "tipo": '"minecraft:zombie"',
    "atributo": '"minecraft:movement_speed"', "tag": '"guarda"', "chave": '"visitas"',
    "mensagem": '"Olá!"', "texto": '"Olá!"', "titulo": '"Olá!"', "nome": '"Bob"',
    "som": '"minecraft:entity.experience_orb.pickup"', "comando": '"time set day"',
    "regra": '"keep_inventory"', "propriedade": '"facing"', "encaixe": '"head"',
    "linhas": '"Zumbis: 3/10"',
    "bioma": '"minecraft:desert"', "estrutura": '"minecraft:village_plains"', "dimensao": '"minecraft:the_nether"',
    "conquista": '"minecraft:story/mine_stone"', "receita": '"minecraft:torch"', "apelido": '"Capitão"',
    "motivo": '"Volte mais tarde"', "encantamento": '"minecraft:sharpness"', "descricao": '"Forjada no Nether"',
    "tabela": '"minecraft:chests/simple_dungeon"', "profissao": '"minecraft:farmer"', "time": '"azuis"',
    "velho": '"minecraft:stone"', "novo": '"minecraft:dirt"', "cima": '"Meu servidor"', "baixo": '"Bom jogo!"',
    "efeito": '"minecraft:poison"', "animal": '"minecraft:cow"', "material": '"ruby"',
}
VALORES_POR_METODO = {  # (método, argumento) -> valor, onde o nome sozinho não basta
    ("add_trade", "pede"): '"minecraft:emerald"', ("add_trade", "vende"): '"minecraft:diamond"', ("set_locator_icon", "estilo"): '"minecraft:bowtie"',
    ("place_placed_feature", "id"): '"minecraft:oak_checked"', ("set_clock_ticks", "ticks"): "6000", ("play_sound_on", "som"): '"minecraft:entity.pig.ambient"',
    ("reset_stat", "id"): '"minecraft:jump"', ("reset_stat", "tipo"): '"custom"', ("add_trade", "quantos"): "5",
    ("mob_limit", "categoria"): '"monsters"', ("set_mob_limit", "categoria"): '"monsters"',
    ("set_dragon_phase", "fase"): '"charging"', ("redstone_from", "lado"): '"up"', ("entity_event", "numero"): "18",
    ("circle_pos", "graus"): "90", ("slime_hop", "graus"): "90", ("set_day_speed", "vezes"): "2", ("set_team_title", "texto"): '"Time Azul"',
    ("hurt_near", "dano"): "4", ("is_goal_running", "nome"): '"melee_attack"',
    ("set_minecart_block", "bloco"): '"minecraft:tnt"', ("can_place", "bloco"): '"minecraft:poppy"',
    ("set_team_prefix", "texto"): '"[Azul] "', ("set_team_suffix", "texto"): '" *"',
    ("ticks_until", "hora"): "18000", ("world_event", "numero"): "2001", ("set_display_range", "vezes"): "2",
    ("set_display_tilt", "graus"): "vec(0, 45, 0)", ("turn", "graus"): "90", ("set_display_light", "luz"): "15",
    ("animate_display", "tamanho"): "vec(2, 2, 2)", ("animate_display", "deslocamento"): "vec(0, 1, 0)",
    ("set_game_rule", "valor"): '"true"', ("set_player_text", "valor"): '"guerreiro"',
    ("set_item_data", "valor"): '"dono"', ("set_equipment", "item"): '"minecraft:iron_helmet"',
    ("stat", "id"): '"minecraft:jump"', ("add_stat", "id"): '"minecraft:jump"',
    ("block_has_tag", "tag"): '"minecraft:logs"', ("biome_has_tag", "tag"): '"minecraft:is_forest"',
    ("item_has_tag", "tag"): '"minecraft:planks"', ("place_feature", "id"): '"minecraft:oak"',
    ("place_structure", "id"): '"minecraft:igloo/top"', ("throw_projectile", "tipo"): '"minecraft:snowball"',
    ("shoot_at", "tipo"): '"minecraft:arrow"', ("set_villager_type", "bioma"): '"minecraft:snow"',
    ("add_modifier", "nome"): '"bonus"', ("remove_modifier", "nome"): '"bonus"', ("has_modifier", "nome"): '"bonus"',
    ("remove_goal", "nome"): '"melee_attack"', ("set_display_scale", "tamanho"): "vec(2, 2, 2)",
    ("game_rule_number", "regra"): '"random_tick_speed"',
    ("is_food", "item"): '"minecraft:bread"',
    ("food_value", "item"): '"minecraft:bread"',
    ("food_saturation", "item"): '"minecraft:bread"',
    ("can_always_eat", "item"): '"minecraft:golden_apple"',
    ("eat_seconds", "item"): '"minecraft:bread"',
    ("food_remainder", "item"): '"minecraft:mushroom_stew"',
    ("food_has_effect", "item"): '"minecraft:spider_eye"',
    ("is_drink", "item"): '"minecraft:milk_bucket"',
    ("is_meat", "item"): '"minecraft:beef"',
    ("is_fish", "item"): '"minecraft:cod"',
    ("is_raw_food", "item"): '"minecraft:beef"',
    ("is_cooked_food", "item"): '"minecraft:cooked_beef"',
    ("is_animal_food", "item"): '"minecraft:wheat"',
    ("eats", "item"): '"minecraft:wheat"',
    ("cooked_item", "item"): '"minecraft:beef"',
    ("cook_seconds", "item"): '"minecraft:beef"',
    ("cook_xp", "item"): '"minecraft:beef"',
    ("smelted_item", "item"): '"minecraft:raw_iron"',
    ("burn_seconds", "item"): '"minecraft:coal"',
    ("compost_chance", "item"): '"minecraft:wheat"',
    ("can_eat", "item"): '"minecraft:bread"',
    ("eat", "item"): '"minecraft:bread"',
    ("eat_from_inventory", "item"): '"minecraft:bread"',
}
VALORES_LITERAIS = {
    api.PARTICLE: '"minecraft:flame"', api.EFFECT: '"minecraft:speed"', api.COLOR: '"#5333C9"',
    api.VARIANT: '"walking"', api.LAYER: '"saddle"',
    api.HAND: '"main"', api.RENDER_STAT: '"faces"', api.OVERLAY: '"susto"', api.HUD: '"mana"', api.FORM: '"shop"', api.BOOK: '"bestiary"', api.PROJECTILE: '"fire_ball"', api.UI_NUM: '"mana"', api.UI_TXT: '"title"', api.ANIM: '"ataque"', api.SHADER: '"meu_filtro"', api.SHADER_LEVELS: '"meu_filtro"',
}

SCRIPTS = (  # (script, título, pasta, eventos)
    ("mob", "Mob", "behavior/scripts/mobs/<mob-id>.lua e scripts/vanilla/<nome>.lua", api.EVENTS),
    ("item", "Item", "behavior/scripts/items/<item-id>.lua", api.ITEM_EVENTS),
    ("bloco", "Bloco", "behavior/scripts/blocks/<bloco-id>.lua", api.BLOCK_EVENTS),
    ("efeito", "Efeito", "behavior/scripts/effects/<efeito>.lua", api.EFFECT_EVENTS),
    ("menu", "Menu", "behavior/scripts/forms/<nome>.lua", api.FORM_EVENTS),
    ("projetil", "Projétil", "behavior/scripts/projectiles/<nome>.lua", api.PROJECTILE_EVENTS),
    ("funcao", "Função", "o script de um behavior/func/<nome>.toml", api.func_events(())),
    ("hud", "HUD", "o script de um behavior/hud/<nome>.toml (roda no jogo do jogador)",
     api.HUD_EVENTS),
)


# ------------------------------------------------------------------ escrita em MDX
def esc(texto: str) -> str:
    """Escapa `{`, `}` e `<` para o MDX, menos dentro de `código`."""
    partes = texto.split("`")
    for i in range(0, len(partes), 2):
        partes[i] = partes[i].replace("{", "&#123;").replace("}", "&#125;").replace("<", "&lt;")
    return "`".join(partes)


def celula(texto: str) -> str:
    return esc(texto).replace("|", "\\|")


def tipo_lua(kind: str) -> str:
    return TIPOS[kind][0]


def _tipo_celula(kind: str) -> str:
    nome, nota = TIPOS[kind]
    return f"`{nome}`" + (f" ({nota})" if nota else "")


def exemplo_auto(nome: str, m: api.Method, completo: bool = False) -> str:
    """O exemplo do cartão; `completo` põe também os argumentos opcionais (usado pelos testes)."""
    if m.exemplo and not completo:
        return m.exemplo
    quem = "jogador" if m.so_jogador else "mob"
    valores = []
    for a in m.args:
        if a.default is not None and not completo:
            continue
        escolhas = api.LITERAL_CHOICES.get((nome, a.name))
        if (nome, a.name) in VALORES_POR_METODO:
            valores.append(VALORES_POR_METODO[(nome, a.name)])
        elif escolhas:
            valores.append(f'"{escolhas[0]}"')
        elif a.kind in VALORES_LITERAIS:
            valores.append(VALORES_LITERAIS[a.kind])
        elif a.kind == api.LITERAL:
            valores.append('"texto"')
        elif tipo_lua(a.kind) == "string" and a.name in VALORES_POR_NOME:
            valores.append(VALORES_POR_NOME[a.name])
        else:
            valores.append(VALORES[tipo_lua(a.kind)])
    chamada = f"{quem}:{nome}({', '.join(valores)})"
    return chamada if m.returns == api.UNIT else f"local r = {chamada}"


def _assinatura(nome: str, m: api.Method) -> str:
    return f":{nome}({', '.join(a.name + ('?' if a.default else '') for a in m.args)})"


def _selos_metodo(m: api.Method) -> list[str]:
    selos = ["acao" if m.write else "leitura", "servidor"]
    if m.cliente:
        selos.append("cliente")
    if m.so_jogador:
        selos.append("jogador")
    return selos


def cartao_metodo(nome: str, m: api.Method) -> str:
    linhas = [f'<CartaoMetodo nome="{nome}" assinatura={{{json.dumps(_assinatura(nome, m))}}} '
              f'selos={{{json.dumps(_selos_metodo(m))}}}>', "",
              f"### {nome}", "",  # escondido na tela; põe o método no "Nesta página"
              esc(m.doc[:1].upper() + m.doc[1:]), ""]
    if m.args:
        linhas += ["| Parâmetro | Tipo | Obrigatório | Padrão |", "| --- | --- | --- | --- |"]
        for a in m.args:
            padrao = f"`{gerar_referencia._padrao(a.default)}`" if a.default else "—"
            linhas.append(f"| `{a.name}` | {celula(_tipo_celula(a.kind))} | {'não' if a.default else 'sim'} "
                          f"| {celula(padrao)} |")
        escolhas = [(a.name, api.LITERAL_CHOICES[(nome, a.name)]) for a in m.args
                    if (nome, a.name) in api.LITERAL_CHOICES]
        for arg, vals in escolhas:
            linhas += ["", f"Valores de `{arg}`: " + ", ".join(f'`"{v}"`' for v in vals) + "."]
        linhas.append("")
    devolve = "nada" if m.returns == api.UNIT else f"`{tipo_lua(m.returns)}`"
    linhas += [f"**Devolve:** {devolve}", "", "```lua", exemplo_auto(nome, m), "```", "</CartaoMetodo>", ""]
    return "\n".join(linhas)


def cartao_evento(nome: str, ev: api.Event, script: str) -> str:
    nomes = ev.names or tuple(f"p{i}" for i in range(len(ev.params)))
    selos = ["com-mundo" if ev.full else "sem-mundo"]
    assinatura = nome + "(" + ", ".join(nomes) + ")"
    linhas = [f'<CartaoEvento nome="{nome}" assinatura={{{json.dumps(assinatura)}}} '
              f'script="{script}" selos={{{json.dumps(selos)}}}>', "", esc(ev.doc[:1].upper() + ev.doc[1:]), "",
              "| Parâmetro | Tipo |", "| --- | --- |"]
    for pnome, ptipo in zip(nomes, ev.params):
        linhas.append(f"| `{pnome}` | {celula(_tipo_celula(ptipo))} |")
    devolve = f"`{tipo_lua(ev.returns)}` (ou nada, para deixar como está)" if ev.returns else "nada"
    corpo = f"  return {VALORES[tipo_lua(ev.returns)]}" if ev.returns else "  -- seu código aqui"
    hook = gatilhos_doc.hook_do_evento(script, nome)
    if hook:
        linhas += ["", f"**Hook do Starling:** `{hook}`"]
    linhas += ["", f"**Devolve:** {devolve}", "", "```lua", f"function {nome}({', '.join(nomes)})", corpo, "end",
               "```", "</CartaoEvento>", ""]
    return "\n".join(linhas)


# ------------------------------------------------------------------ páginas
IMPORTS = ("import CartaoMetodo from '~/components/CartaoMetodo.astro';\n"
           "import CartaoEvento from '~/components/CartaoEvento.astro';\n"
           "import Selo from '~/components/Selo.astro';\n")


def _frente(titulo: str, descricao: str, ordem: int) -> str:
    return (f"---\ntitle: {json.dumps(titulo, ensure_ascii=False)}\n"
            f"description: {json.dumps(descricao, ensure_ascii=False)}\nsidebar:\n  order: {ordem}\n---\n\n")


AVISO_GERADO = "{/* Gerado por docs/referencia_site.py a partir de core/. Não edite à mão. */}\n\n"


def pagina_categoria(slug: str, ordem: int) -> str:
    titulo, frase, nomes = CATEGORIAS[slug]
    texto = _frente(titulo, frase, ordem) + IMPORTS + "\n" + AVISO_GERADO + esc(frase) + "\n\n"
    texto += ("Todos os métodos valem em eventos **com acesso ao mundo**. Numa entidade `nil`, os de leitura "
              "devolvem o valor neutro e os de ação não fazem nada.\n\n")
    for nome in nomes:
        texto += cartao_metodo(nome, api.METHODS[nome]) + "\n"
    return texto


def pagina_eventos(ordem: int) -> str:
    texto = _frente("Eventos", "Quando cada script roda e o que ele recebe.", ordem) + IMPORTS + "\n" + AVISO_GERADO
    texto += ("O 1º parâmetro é sempre a entidade dona do script; os outros podem ser omitidos. Eventos "
              "**sem acesso ao mundo** rodam no meio de um cálculo do jogo: neles valem só contas, `vars`, "
              "`:cooldown()`, `:age()` e `config()` (veja [Onde o código roda](" + BASE
              + "/avancado/onde-o-codigo-roda/)).\n\n")
    for script, titulo, pasta, eventos in SCRIPTS:
        texto += f"## {titulo}\n\nArquivo: `{pasta}`\n\n"
        for nome, ev in eventos.items():
            texto += cartao_evento(nome, ev, script) + "\n"
    return texto


def _sem_cabecalho(md: str) -> str:
    """Tira o comentário AVISO e o título `# ` de uma página do gerar_referencia."""
    md = md.removeprefix(gerar_referencia.AVISO)
    return md.split("\n", 1)[1].lstrip("\n")


def _links_da_referencia(md: str) -> str:
    for arquivo, destino in (("eventos.md", "eventos/"), ("gatilhos.md", "gatilhos/"), ("globais.md", "globais/"),
                             ("hooks-do-starling.md", "hooks-do-starling/"), ("README.md", ""), ("metodos-leitura.md", ""), ("metodos-acao.md", "")):
        md = md.replace(f"]({arquivo})", f"]({BASE}/referencia/{destino})")
    return md


def _md_seguro(md: str) -> str:
    """Escapa um texto em Markdown linha a linha, sem mexer em blocos de código."""
    saida, em_codigo = [], False
    for linha in md.split("\n"):
        if linha.startswith("```"):
            em_codigo = not em_codigo
            saida.append(linha)
            continue
        saida.append(linha if em_codigo else esc(linha))
    return "\n".join(saida)


def pagina_globais(ordem: int) -> str:
    return (_frente("Funções globais e texto", "print, vec, math, config(), funções de texto e os métodos do "
                    "próprio mob.", ordem) + AVISO_GERADO
            + _md_seguro(_links_da_referencia(_sem_cabecalho(gerar_referencia.globais()))))


def pagina_gatilhos(ordem: int) -> str:
    """A lista completa em tabela; cada nome leva ao cartão dele."""
    md = _links_da_referencia(_sem_cabecalho(gerar_referencia.gatilhos()))
    for slug, (_t, _f, nomes) in gatilhos_doc.GRUPOS.items():
        for n in nomes:
            md = md.replace(f"\n| `{n}` | ", f"\n| [`{n}`]({BASE}/referencia/{slug}/#{n}) | ", 1)
    return _frente("Gatilhos: lista completa", "Quando o run(jogador, ...) de uma função roda.", ordem) + AVISO_GERADO + _md_seguro(md)


def cartao_gatilho(nome: str, do_mundo: bool) -> str:
    g = gatilhos_doc.gatilho(nome)
    quando = g.quando[:1].upper() + g.quando[1:] if do_mundo else "Quando o jogador " + g.quando
    linhas = [f'<CartaoMetodo nome="{nome}" assinatura={{{json.dumps("type = " + json.dumps(nome))}}} '
              f'selos={{{json.dumps(["servidor"])}}}>', "", f"### {nome}", "", esc(quando) + ".", "",
              "| No script | O que vem |", "| --- | --- |", f"| `jogador` | {celula(g.quem)} |"]
    for metodo, valor in (("event_id", g.id), ("event_value", g.valor), ("event_pos", g.lugar)):
        if valor:
            linhas.append(f"| `jogador:{metodo}()` | {celula(valor)} |")
    linhas += ["", "**Hook do Starling:** " + (f"`{g.hook}`" if g.hook else "nenhum; o compilador compara o jogador a cada tick"),
               ""]
    if nome in gatilhos_doc.FREQUENTES:
        linhas += ["**Cuidado:** acontece muitas vezes por segundo. Deixe o script curto.", ""]
    linhas += ["```toml", f'script = "scripts/func/{nome}.lua"', "", "[[trigger]]", f'type = "{nome}"', "```", "",
               "```lua", gatilhos_doc.exemplo_lua(g), "```", "</CartaoMetodo>", ""]
    return "\n".join(linhas)


def pagina_grupo_de_gatilhos(slug: str, ordem: int) -> str:
    titulo, frase, nomes = gatilhos_doc.GRUPOS[slug]
    texto = _frente(titulo, frase, ordem) + IMPORTS + "\n" + AVISO_GERADO + esc(frase) + "\n\n"
    texto += (f"O `type` vai no `[[trigger]]` de `behavior/func/<nome>.toml` (veja [Funções]({BASE}/scripts/funcoes/)). "
              f"A [lista completa]({BASE}/referencia/gatilhos/) mostra todos numa página só.\n\n")
    return texto + "\n".join(cartao_gatilho(n, slug == "gatilhos-do-mundo") for n in nomes)


def pagina_hooks(ordem: int) -> str:
    return (_frente("Hooks do Starling", "De que hook do jogo vem cada gatilho e evento.", ordem) + AVISO_GERADO
            + _md_seguro(_links_da_referencia(_sem_cabecalho(gerar_referencia.hooks()))))


TIPOS_DOC = (  # (nome no Unbreakable, nome no Lua 5.4 normal, o que é, exemplo)
    ("number", "número", "Número com vírgula (é um `f64`): vida, distância, ticks, contagens.", "local vida: number = 20"),
    ("string", "texto", "Texto entre aspas. Ids do jogo também são texto: `\"minecraft:stone\"`.",
     'local nome: string = "Rubi"'),
    ("boolean", "booleano", "`true` ou `false`.", "local bravo: boolean = false"),
    ("entity", "entidade", "Um mob, um jogador ou outra entidade; pode ser `nil` (nenhuma). Em eventos sem acesso "
     "ao mundo, só o id está disponível: guarde em `mob.vars` e use no `on_tick`.", "local alvo: entity = nil"),
    ("vec", "vec", "Três números (x, y, z): posições, direções e velocidades. Crie com `vec(x, y, z)`; campos "
     "`.x .y .z`.", "local casa: vec = vec(0, 64, 0)"),
    ("list", "lista", "Lista de entidades só para leitura, como a que `:nearby()` devolve. Percorra com `for i, e in ipairs(lista)`; "
     "`#lista` é o tamanho.", 'local perto: list = mob:nearby("player", 8)'),
    ("damage_source", "fonte", "A causa de um dano, nos eventos `on_hurt` e `on_death`: campos `.damage_type` e "
     "`.attacker`. Não pode ir para variáveis.", "local quem: entity = fonte.attacker"),
    ("form_values", "valores do menu", "O que o jogador preencheu num menu: um campo por `[[inputs]]`, em `values.<id>`. "
     "Só existe no `on_submit`.", "local quantos: number = values.amount"),
)


def pagina_tipos(ordem: int) -> str:
    texto = _frente("Tipos", "Os tipos de valor que um script usa, com o nome em cada modo do Lua.", ordem)
    texto += ("No modo `lua = \"5.4-unbreakable\"` (veja [Lua 5.4 Unbreakable](" + BASE
              + "/avancado/lua-unbreakable/)) cada variável declara o tipo com estes nomes. No modo `5.4` normal "
              "o tipo é descoberto pelo primeiro valor e as mensagens de erro usam o nome em português.\n\n")
    for nome, normal, doc, exemplo in TIPOS_DOC:
        texto += f"## `{nome}`\n\nNo modo normal: **{normal}**. {esc(doc)}\n\n```lua\n{exemplo}\n```\n\n"
    return texto


def pagina_indice(ordem: int, contagens: dict) -> str:
    texto = _frente("Visão geral", "Tudo o que um script enxerga, gerado direto do compilador.", ordem)
    texto += IMPORTS + "\n" + AVISO_GERADO
    texto += ("Tudo aqui sai direto do compilador: se está na referência, o compilador aceita. São "
              f"**{contagens['metodos']} métodos** ({contagens['leitura']} de leitura e {contagens['acao']} de "
              f"ação), **{contagens['eventos']} eventos** e **{contagens['gatilhos']} gatilhos de função**.\n\n"
              "## Os selos\n\n"
              "| Selo | Quer dizer |\n| --- | --- |\n"
              "| <Selo tipo=\"leitura\" /> | Só lê o mundo, não muda nada. |\n"
              "| <Selo tipo=\"acao\" /> | Muda o mundo (blocos, entidades, inventário...). |\n"
              "| <Selo tipo=\"servidor\" /> | Roda no servidor. Todo script do starmod roda no servidor, até no "
              "single player (que tem um servidor interno). |\n"
              "| <Selo tipo=\"cliente\" /> | Além do servidor, manda algo para o cliente do jogador: tela, câmera, "
              "filtro, animação ou o quadro de uma foto. |\n"
              "| <Selo tipo=\"jogador\" /> | Só funciona em jogadores; num mob não faz nada ou devolve o valor "
              "neutro. |\n"
              "| <Selo tipo=\"com-mundo\" /> | Evento que pode ler e mudar o mundo (usa os métodos). |\n"
              "| <Selo tipo=\"sem-mundo\" /> | Evento que roda no meio de um cálculo do jogo: só contas, `vars`, "
              "`:cooldown()`, `:age()` e `config()`. |\n\n"
              "## Métodos por categoria\n\n| Categoria | Métodos | Sobre |\n| --- | --- | --- |\n")
    for slug, (titulo, frase, nomes) in CATEGORIAS.items():
        texto += f"| [{titulo}]({BASE}/referencia/{slug}/) | {len(nomes)} | {celula(frase)} |\n"
    texto += (f"\n## Outras páginas\n\n- [Eventos]({BASE}/referencia/eventos/)\n"
              f"- [Funções globais e texto]({BASE}/referencia/globais/)\n"
              f"- [Gatilhos: lista completa]({BASE}/referencia/gatilhos/)\n"
              + "".join(f"- [{t}]({BASE}/referencia/{s}/)\n" for s, (t, _f, _n) in gatilhos_doc.GRUPOS.items())
              + f"- [Hooks do Starling]({BASE}/referencia/hooks-do-starling/)\n- [Tipos]({BASE}/referencia/tipos/)\n")
    return texto


def contar() -> dict:
    eventos = sum(len(ev) for _s, _t, _p, ev in SCRIPTS)
    return {"metodos": len(api.METHODS), "leitura": sum(1 for m in api.METHODS.values() if not m.write),
            "acao": sum(1 for m in api.METHODS.values() if m.write), "eventos": eventos,
            "gatilhos": len(TRIGGER_DOCS)}


def gerar_site(saida: Path) -> list[Path]:
    """Escreve as páginas em `saida` (…/src/content/docs/referencia) e o contagens.json em …/src/data/."""
    saida = Path(saida)
    saida.mkdir(parents=True, exist_ok=True)
    contagens = contar()
    paginas = {"index.mdx": pagina_indice(0, contagens), "eventos.mdx": pagina_eventos(1)}
    for i, slug in enumerate(CATEGORIAS):
        paginas[f"{slug}.mdx"] = pagina_categoria(slug, 10 + i)
    paginas["globais.mdx"] = pagina_globais(30)
    paginas["gatilhos.mdx"] = pagina_gatilhos(31)
    for i, slug in enumerate(gatilhos_doc.GRUPOS):
        paginas[f"{slug}.mdx"] = pagina_grupo_de_gatilhos(slug, 32 + i)
    paginas["hooks-do-starling.mdx"] = pagina_hooks(36)
    paginas["tipos.mdx"] = pagina_tipos(37)
    escritos = []
    for nome, texto in paginas.items():
        alvo = saida / nome
        alvo.write_text(texto, encoding="utf-8")
        escritos.append(alvo)
    dados = saida.parents[2] / "data" / "contagens.json"
    dados.parent.mkdir(parents=True, exist_ok=True)
    dados.write_text(json.dumps(contagens, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    escritos.append(dados)
    return escritos


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    for arquivo in gerar_site(Path(sys.argv[1])):
        print(arquivo)
