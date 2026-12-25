<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: mude o core e rode o script. -->

# Hooks do Starling

Um **hook** é um ponto do jogo em que o Starling avisa os mods. Num starmod você não escreve hooks:
usa os [gatilhos](gatilhos.md) e os [eventos](eventos.md), e o compilador liga cada um ao hook certo.
Esta página mostra a ligação, para quem quer saber de onde vem um aviso ou mexe no compilador.

São 252 hooks ligados a gatilhos e eventos. Um hook pode servir a vários: o `block_changed`, por
exemplo, avisa de portas, lâmpadas e trilhos. Os gatilhos de estado e alguns eventos antigos (`on_tick`,
`on_spawn`) não aparecem, porque não saem de um hook só deles.

| Hook do Starling | Gatilhos de função | Eventos de script |
| --- | --- | --- |
| `anvil_craft_post` | `anvil` | — |
| `anvil_damaged` | `anvil_damage` | — |
| `anvil_update` | `anvil_prepare` | — |
| `armor_hurt` | `armor_hurt` | — |
| `armor_stand_manipulate` | `armor_stand` | — |
| `arrow_loose` | `shoot` | `on_shoot` (item) |
| `arrow_nock` | `bow_draw` | `on_nock` (item) |
| `attack_entity` | `attack`, `attack_player`, `attack_villager` | `on_player_attack` (mob), `on_hit` (efeito) |
| `baby_entity_spawn` | `breed` | — |
| `beacon_state_change` | `beacon_on`, `beacon_off` | — |
| `bell_ring` | `ring_bell` | — |
| `block_burn` | `block_burn` | — |
| `block_changed` | `block_change`, `block_on`, `block_off`, `tripwire`, `door_open`, `door_close`, `trapdoor_open`, `trapdoor_close`, `gate_open`, `gate_close`, `lamp_on`, `lamp_off`, `bulb_on`, `bulb_off`, `campfire_lit`, `campfire_out`, `candle_lit`, `candle_out`, `hive_full`, `dispenser_on`, `waterlogged`, `crop_ripe`, `composter_full`, `observer_on`, `rail_on`, `rail_off`, `detector_rail`, `rod_strike`, `ore_glow`, `bed_occupied`, `crafter_on` | — |
| `block_cook` | `block_cook` | — |
| `block_damage_abort` | `stop_digging` | `on_stop_dig` (bloco) |
| `block_dispense_armor` | `dispense_armor` | — |
| `block_drops` | `block_loot` | — |
| `block_fade` | `block_fade` | — |
| `block_failed_dispense` | `dispense_fail` | — |
| `block_form` | `block_form` | — |
| `block_grow_feature` | `tree_grow` | — |
| `block_ignite` | `ignite_block` | — |
| `block_shear_entity` | `dispenser_shear` | `on_dispenser_shear` (mob) |
| `block_spread` | `fire_spread`, `fluid_spread` | — |
| `bonemeal` | `bonemeal` | `on_bonemeal` (bloco) |
| `break_block` | — | `on_break` (efeito) |
| `brewing_fuel` | `brewing_fuel` | — |
| `brewing_start` | `brewing_start` | — |
| `bucket_empty` | `bucket_empty` | — |
| `campfire_start` | `campfire_start` | — |
| `can_player_sleep` | `sleep` | — |
| `cauldron_level_changed` | `cauldron` | — |
| `chunk_load` | `chunk_generate` | — |
| `client_information_updated` | `settings_change` | — |
| `compost_item` | `compost` | — |
| `crafter_craft` | `crafter_craft` | — |
| `creative_slot` | `creative_item` | — |
| `creeper_ignite` | `ignite_creeper` | `on_ignite` (mob) |
| `creeper_power` | `creeper_charged` | `on_charged` (mob) |
| `critical_hit` | `critical` | — |
| `crop_grow_post` | `crop_grow` | — |
| `custom_click_action` | `click_action` | — |
| `difficulty_changed` | `difficulty_change` | — |
| `dragon_fight_won` | `dragon_win` | — |
| `dragon_respawn_stage` | `dragon_respawn` | — |
| `enchant_item` | — | `on_enchant` (item) |
| `enchanted_entity_loot` | — | `on_looting` (mob) |
| `end_crystal_destroyed` | `crystal_destroyed` | — |
| `ender_entity_teleport` | — | `on_ender_teleport` (mob), `on_ender_teleport` (efeito) |
| `ender_pearl_teleport` | `ender_pearl` | — |
| `enderman_anger` | — | `on_stared` (mob) |
| `entity_break_door` | `mob_break_door` | `on_break_door` (mob) |
| `entity_change_block` | `mob_change_block` | `on_change_block` (mob) |
| `entity_change_block_pre` | — | `on_try_change_block` (mob) |
| `entity_drop_item` | — | `on_drop_item` (mob) |
| `entity_enter_block` | — | `on_enter_hive` (mob) |
| `entity_enter_love_mode` | `feed` | `on_love` (mob) |
| `entity_entering_section` | `section_change` | — |
| `entity_interact_specific` | `interact_entity` | `on_interact` (item) |
| `entity_invulnerability_check` | — | `on_invulnerable` (mob), `on_invulnerable` (efeito) |
| `entity_mob_griefing` | — | `on_griefing` (mob) |
| `entity_mount` | `mount`, `dismount`, `ride_horse`, `ride_minecart`, `ride_boat`, `ride_pig`, `ride_strider`, `ride_camel`, `ride_happy_ghast` | `on_mount` (efeito) |
| `entity_place` | `place_block`, `place_torch`, `place_bed`, `place_tnt`, `place_chest` | `on_place_block` (mob) |
| `entity_portal` | — | `on_portal` (mob) |
| `entity_struck_by_lightning` | — | `on_lightning` (efeito) |
| `entity_tame` | — | `on_tamed` (mob) |
| `entity_travel_to_dimension` | `use_portal` | `on_travel` (mob) |
| `entity_unleash` | — | `on_unleash` (mob) |
| `exp_bottle` | `exp_bottle` | — |
| `experience_orb_merge` | `orb_merge` | — |
| `explosion_knockback` | — | `on_explosion_push` (mob) |
| `explosion_prime` | `explosion` | — |
| `farmland_trample` | `trample` | `on_trample` (mob) |
| `fill_bucket` | `bucket_fill` | `on_fill` (item) |
| `finalize_spawn` | `mob_spawn`, `spawner_spawn`, `egg_spawn`, `patrol_spawn`, `structure_spawn` | — |
| `firework_explode` | `firework` | — |
| `fluid_place_block` | `fluid_block` | — |
| `food_level_changed` | `food_change` | — |
| `furnace_burn` | `furnace_fuel` | — |
| `furnace_smelt` | `furnace_smelt` | — |
| `furnace_start_smelt` | `furnace_start` | — |
| `game_rule_changed` | `game_rule_change` | — |
| `get_equipment_drop_chance` | — | `on_equipment_drop` (mob) |
| `grindstone_place` | `grindstone_prepare` | — |
| `grindstone_take` | `grindstone` | — |
| `hanging_break` | `break_hanging` | — |
| `hanging_place` | `place_hanging` | — |
| `hopper_pickup_item` | `hopper_pickup` | — |
| `inventory_block_start` | — | `on_open` (bloco) |
| `item_consumption_teleport` | `chorus_teleport` | — |
| `item_crafted` | `craft` | — |
| `item_expire` | `item_despawn` | — |
| `item_fished` | `fish_catch` | — |
| `item_picked_up` | `touch_item` | `on_try_pickup` (item) |
| `item_picked_up_post` | `pickup_item` | — |
| `item_smelted` | `smelt` | — |
| `item_spawn` | `item_drop` | — |
| `item_toss` | `toss` | — |
| `leaves_decay` | `leaves_decay` | — |
| `left_click_block` | `hit_block` | `on_click_block` (item), `on_click` (bloco) |
| `lightning_strike` | `lightning` | — |
| `living_breathe` | — | `on_breathe` (mob), `on_breathe` (efeito) |
| `living_conversion_post` | `mob_convert` | `on_converted` (mob) |
| `living_conversion_pre` | — | `on_convert` (mob) |
| `living_damage_post` | `hurt`, `deal_damage`, `fall_damage`, `fire_damage`, `lava_damage`, `drown_damage`, `hunger_damage`, `freeze_damage`, `suffocate_damage`, `magic_damage`, `explosion_damage`, `lightning_damage`, `plant_damage`, `projectile_damage`, `mob_damage`, `pvp_damage` | `on_damaged` (mob), `on_damage_dealt` (mob), `on_damaged` (efeito), `on_damage_dealt` (efeito) |
| `living_death` | — | `on_death` (efeito) |
| `living_death_message` | `pet_death` | `on_death_message` (mob) |
| `living_death_post` | `kill`, `death`, `death_fall`, `death_burn`, `death_drown`, `death_void`, `death_mob`, `death_pvp`, `death_explosion`, `kill_player`, `kill_boss`, `kill_monster`, `kill_animal`, `kill_villager`, `kill_golem` | `on_kill` (item), `on_kill` (efeito) |
| `living_destroy_block` | — | `on_destroy_block` (mob) |
| `living_drops` | — | `on_loot` (mob) |
| `living_entity_use_item_finish` | `consume`, `drink_potion`, `drink_milk`, `eat_golden_apple`, `eat_bad_food` | — |
| `living_entity_use_item_start` | `use_start` | — |
| `living_entity_use_item_stop` | `use_release` | — |
| `living_equipment_change` | `equip` | `on_equip` (item), `on_unequip` (item) |
| `living_fall` | `fall` | — |
| `living_flying_speed` | — | `on_fly_speed` (mob), `on_fly_speed` (efeito) |
| `living_get_projectile` | `mob_shoot` | — |
| `living_heal` | `heal` | `on_heal` (efeito) |
| `living_incoming_damage` | — | `on_hurt` (efeito), `on_attack` (efeito) |
| `living_jump` | `jump` | `on_jump` (mob), `on_jump` (efeito) |
| `living_jump_power` | — | `on_jump_power` (mob), `on_jump_power` (efeito) |
| `living_shield_block` | `shield_block` | `on_shield` (mob), `on_shield` (efeito) |
| `living_speed` | — | `on_walk_speed` (mob), `on_walk_speed` (efeito) |
| `living_use_totem` | `totem` | — |
| `living_visibility` | — | `on_visibility` (mob), `on_visibility` (efeito) |
| `mob_despawn` | — | `on_despawn` (mob) |
| `mob_effect_added` | `effect_add` | `on_effect` (mob) |
| `mob_effect_applicable` | — | `on_effect_check` (mob), `on_effect_check` (efeito) |
| `mob_effect_expired` | `effect_end` | `on_effect_expired` (mob) |
| `mob_effect_remove` | — | `on_effect_removed` (mob), `on_cleanse` (efeito) |
| `mob_split` | — | `on_split` (mob) |
| `moisture_change` | `soil_wet`, `soil_dry` | — |
| `note_block_change` | `tune_note` | — |
| `note_block_play` | `play_note` | — |
| `permissions_changed` | `permission_change` | — |
| `pickup_xp` | `pickup_xp` | — |
| `piston_post` | `piston` | — |
| `piston_pre` | `piston_extend`, `piston_retract` | — |
| `play_level_sound_at_entity` | — | `on_sound` (mob) |
| `player_advancement_done` | `advancement` | — |
| `player_advancement_progress` | `advancement_step` | — |
| `player_attack_cooldown_reset` | `swing` | `on_swing` (item) |
| `player_bed_enter` | `bed_enter` | — |
| `player_bed_leave` | `wake` | — |
| `player_brewed_potion` | `brew` | `on_brew` (item) |
| `player_bucket_entity` | `bucket_mob` | — |
| `player_bundle_item_select` | `bundle_select` | — |
| `player_change_beacon_effect` | `beacon` | — |
| `player_changed_dimension` | `dimension` | — |
| `player_client_loaded_world` | `world_loaded` | — |
| `player_clone` | `death_respawn`, `end_return` | — |
| `player_command` | `run_command` | — |
| `player_container_close` | `close_container` | `on_close` (bloco) |
| `player_container_open` | `open_container` | — |
| `player_deep_sleep` | `deep_sleep` | — |
| `player_destroy_item` | `item_used_up` | — |
| `player_destroyed_block` | `break_block`, `break_ore`, `break_log`, `break_leaves`, `break_glass`, `break_spawner`, `break_chest`, `break_crop`, `break_bed`, `break_sculk`, `break_obsidian`, `break_stone` | `on_broke_block` (item), `on_destroyed` (bloco) |
| `player_edit_book` | `sign_book` | — |
| `player_egg_throw` | `egg` | — |
| `player_elytra_boost` | `elytra_boost` | — |
| `player_enchant_item` | `enchant` | — |
| `player_fish` | `fish` | `on_cast` (item), `on_bite` (item), `on_fish` (item) |
| `player_flower_pot_manipulate` | `flower_pot` | — |
| `player_flyable_fall` | `safe_fall` | — |
| `player_game_mode_changed` | `gamemode` | — |
| `player_insert_lectern_book` | `lectern_book` | — |
| `player_inventory_changed` | `inventory_change` | — |
| `player_item_cooldown` | `item_cooldown` | `on_cooldown` (item) |
| `player_item_frame_change` | `item_frame` | `on_frame` (item) |
| `player_item_mend` | `mend` | `on_mend` (item) |
| `player_item_smithed` | `smith` | `on_smith` (item) |
| `player_lectern_page_change` | `lectern_page` | — |
| `player_level_change` | `level_up` | — |
| `player_logged_in` | `join` | — |
| `player_logged_out` | `leave` | — |
| `player_loom_pattern_select` | `loom` | — |
| `player_map_filled` | `map` | — |
| `player_name_entity` | `name_entity` | `on_named` (mob) |
| `player_open_sign` | `open_sign` | — |
| `player_pick_item` | `pick_block` | `on_pick` (mob), `on_pick` (bloco) |
| `player_pickup_arrow` | `pickup_arrow` | — |
| `player_recipe_book_click` | `recipe_book` | — |
| `player_recipe_book_settings_change` | `recipe_filter` | — |
| `player_recipe_discovered` | `recipe_unlock` | — |
| `player_respawn_position` | `bed_missing` | — |
| `player_respawned` | `respawn` | — |
| `player_riptide` | `riptide` | `on_riptide` (item) |
| `player_set_spawn` | `set_spawn` | — |
| `player_shear_entity` | `shear` | `on_shear` (mob), `on_shear` (item) |
| `player_shield_disable` | `shield_disabled` | — |
| `player_spawn_phantoms` | `phantom_check` | — |
| `player_sprint` | `sprint` | — |
| `player_start_spectating_entity` | `spectate` | `on_spectate` (mob) |
| `player_start_tracking` | `see_entity` | `on_seen` (mob) |
| `player_stat_award` | `stat` | — |
| `player_stonecutter_recipe_select` | `stonecutter` | — |
| `player_stop_spectating_entity` | `stop_spectating` | `on_stop_spectate` (mob) |
| `player_stop_tracking` | `lose_entity` | `on_unseen` (mob) |
| `player_swap_hands` | `swap_hands` | `on_swap` (item) |
| `player_switch_hotbar_slot_post` | `hotbar` | — |
| `player_switch_hotbar_slot_pre` | — | `on_deselect` (item) |
| `player_take_lectern_book` | `lectern_take` | — |
| `player_teleport_end_gateway` | `end_gateway` | — |
| `player_teleported` | `teleport` | — |
| `player_toggle_entity_age_lock` | `age_lock` | `on_age_lock` (mob) |
| `player_toggle_flight` | `fly` | — |
| `player_unleash_entity` | `unleash` | — |
| `player_velocity` | `pushed` | — |
| `player_xp_change` | `xp_gain` | — |
| `player_xp_level_change` | `level_down` | — |
| `portal_create` | `portal_build` | — |
| `portal_spawn` | `portal_light` | — |
| `potion_brew_post` | `brewing_done` | — |
| `potion_splash` | `potion_splash` | — |
| `prepare_item_craft` | `craft_prepare` | — |
| `prepare_item_enchant` | `enchant_prepare` | — |
| `projectile_impact` | `projectile_hit` | `on_shot_hit` (mob), `on_shot_hit` (item), `on_shot` (bloco), `on_projectile` (efeito) |
| `raid_spawn_wave` | `raid_wave` | — |
| `raid_state_change` | `raid_start`, `raid_victory`, `raid_loss` | — |
| `resource_pack_status` | `pack_status` | — |
| `right_click_block` | `use_block` | — |
| `sculk_bloom` | `sculk_bloom` | — |
| `server_chat` | `chat`, `chat_message` | — |
| `server_level_event` | `wither_spawn`, `anvil_break`, `anvil_land`, `chorus_grow`, `chorus_wither`, `end_portal_open`, `dripstone_land`, `lava_fizz`, `torch_burnout`, `eye_place`, `dripstone_drip`, `eye_break`, `gateway_open`, `copper_spark`, `wax_on`, `wax_off`, `scrape_copper`, `shriek`, `brush_finish`, `egg_crack`, `trial_spawn`, `trial_reward`, `grindstone_use`, `smithing_use`, `anvil_use`, `water_evaporate`, `cobweb_spawn`, `trial_ominous` | — |
| `server_tick_rate_changed` | `tick_rate_change` | — |
| `sign_changed` | `sign_edit` | — |
| `sleep_finished_time` | `night_skip` | — |
| `sleep_status_announce` | `sleep_count` | — |
| `spawn_change` | `spawn_change` | — |
| `sponge_absorb` | `sponge` | — |
| `spread_players_teleport` | `spread_command` | — |
| `sweep_attack` | `sweep` | `on_sweep` (item) |
| `target_hit` | `target_hit` | — |
| `time_skip` | `time_skip` | — |
| `tnt_primed` | `tnt` | — |
| `trade_select` | `trade` | — |
| `trade_with_villager` | `trade_done` | `on_trade` (mob) |
| `vanilla_game_event` | `horn`, `drink`, `fluid_pickup`, `fluid_pour`, `mob_death`, `mob_hurt`, `mob_eat`, `mob_step`, `mob_shot`, `mob_place`, `wing_flap`, `projectile_land`, `splash`, `lightning_near`, `fuse_lit`, `explode`, `jukebox_play`, `jukebox_stop`, `chest_open`, `chest_close`, `sculk_click`, `mob_teleport`, `mob_equip` | `on_noise` (mob), `on_mob_step` (bloco), `on_mob_land` (bloco), `on_gone` (bloco), `on_noise` (efeito) |
| `vault_change_state` | `vault_state` | — |
| `vault_loot` | `vault_loot` | — |
| `vehicle_create` | `vehicle_create` | — |
| `vehicle_damage` | `vehicle_hit` | — |
| `vehicle_destroy` | `vehicle_destroy` | — |
| `vehicle_moved` | `vehicle_move` | — |
| `village_siege` | `siege` | — |
| `weather_change` | `weather_change` | — |
| `wind_burst` | `wind_burst` | — |
| `world_border_bounds_change_finish` | `border_stop` | — |
| `world_border_bounds_changed` | `border_change` | — |
| `world_border_center_changed` | `border_move` | — |
| `world_save_start` | `save_start` | — |
| `world_saved` | `world_saved` | — |
