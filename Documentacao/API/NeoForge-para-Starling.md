# NeoForge → Starling

> Gerado de Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3), das declarações oficiais `#[hook(neoforge = ...)]` do código do jogo.
> Regere com `java/port/gerar_tabela_neoforge.py`. Versão para máquina: `java/lib/neoforge-starling.json`.

Como usar: ache o evento ou o método Java do mod original na primeira coluna; a segunda diz o hook do
Starling (trait `Hooks`) ou o método de Part (`BlockPart`, `ItemPart`...). A assinatura exata está em
`Hooks/` ou `Parts/`. Se não estiver aqui, não há equivalente direto: procure em `Hooks/` por palavra.

**Confiança** (não trate tudo como certo):
- `oficial`: declarado pelo Starling em `#[hook(neoforge = ...)]`. Mesmo assim, confira a assinatura e o comentário.
- `curado`: evento de registro mapeado à mão para o `Registrar`; nomes conferidos, uso aproximado.
- `media`: tirado de nota oficial ("none (vanilla X.y)") ou de citação cujo nome bate com o método; provável, confirme.
- `baixa`: o comentário só cita o método Java; pode não ser equivalente. Leia o comentário antes de usar.

## Eventos NeoForge (350)

| Evento NeoForge | Starling | Lado | Tipo | Confiança |
|---|---|---|---|---|
| `AddAttributeTooltipsEvent` | `add_attribute_tooltips` | client | escuta | oficial |
| `AddClientReloadListenersEvent` | `add_client_reload_listeners` | client | escuta | oficial |
| `AddPackFindersEvent` | `add_pack_finders`; `data_pack_files` | both | escuta | oficial |
| `AddSectionGeometryEvent` | `add_section_geometry` | client | escuta | oficial |
| `AddServerReloadListenersEvent` | `add_server_reload_listeners` | server | escuta | oficial |
| `AdvancementEvent.AdvancementEarnEvent` | `player_advancement_done` | server | escuta | oficial |
| `AdvancementEvent.AdvancementProgressEvent` | `player_advancement_progress` | server | escuta | oficial |
| `AlterGroundEvent` | `alter_ground` | server | coleta (cada mod adiciona) | oficial |
| `AnimalTameEvent` | `animal_tame` | server | cancelável (Flow::Cancel) | oficial |
| `AnvilCraftEvent.Post` | `anvil_craft_post` | server | escuta | oficial |
| `AnvilCraftEvent.Pre` | `anvil_craft_pre` | server | cancelável (Flow::Cancel) | oficial |
| `AnvilUpdateEvent` | `anvil_update` | both | cancelável (Flow::Cancel) | oficial |
| `ArmorHurtEvent` | `armor_hurt` | server | cancelável (Flow::Cancel) | oficial |
| `ArrowLooseEvent` | `arrow_loose` | server | cancelável (Flow::Cancel) | oficial |
| `ArrowNockEvent` | `arrow_nock` | server | cancelável (Flow::Cancel) | oficial |
| `AttackEntityEvent` | `attack_entity`; `client_attack_target`; `hanging_break` | server | cancelável (Flow::Cancel) | oficial |
| `BabyEntitySpawnEvent` | `baby_entity_spawn` | server | cancelável (Flow::Cancel) | oficial |
| `BlockDropsEvent` | `block_drops`; `loot_drops` | server | cancelável (Flow::Cancel) | oficial |
| `BlockEntityTypeAddBlocksEvent` | `block_entity_type_add_blocks` | both | coleta (cada mod adiciona) | oficial |
| `BlockEvent.BlockToolModificationEvent` | `block_tool_modification` | both | cancelável (Flow::Cancel) | oficial |
| `BlockEvent.EntityMultiPlaceEvent` | `entity_place` | server | cancelável (Flow::Cancel) | oficial |
| `BlockEvent.EntityPlaceEvent` | `entity_place` | server | cancelável (Flow::Cancel) | oficial |
| `BlockEvent.FarmlandTrampleEvent` | `farmland_trample` | server | cancelável (Flow::Cancel) | oficial |
| `BlockEvent.FluidPlaceBlockEvent` | `fluid_place_block` | server | cancelável (Flow::Cancel) | oficial |
| `BlockEvent.NeighborNotifyEvent` | `neighbor_changed` (BlockPart); `neighbor_notify` | server | escuta | oficial |
| `BlockEvent.PortalSpawnEvent` | `portal_spawn` | server | cancelável (Flow::Cancel) | oficial |
| `BlockGrowFeatureEvent` | `block_grow_feature` | server | cancelável (Flow::Cancel) | oficial |
| `BonemealEvent` | `bonemeal`; `is_valid_bonemeal_target` (BlockPart) | both | cancelável (Flow::Cancel) | oficial |
| `BreakBlockEvent` | `break_block` | server | cancelável (Flow::Cancel) | oficial |
| `BuildCreativeModeTabContentsEvent` | `build_creative_mode_tab_contents` | both | escuta | oficial |
| `CalculateDetachedCameraDistanceEvent` | `camera_distance` | client | escuta | oficial |
| `CalculatePlayerTurnEvent` | `calculate_player_turn` | client | escuta | oficial |
| `CanContinueSleepingEvent` | `can_continue_sleeping` | server | substitui (primeiro Some vence) | oficial |
| `CanPlayerSleepEvent` | `can_player_sleep` | server | escuta | oficial |
| `ChunkDataEvent.Load` | `chunk_data_load` | server | escuta | oficial |
| `ChunkDataEvent.Save` | `chunk_data_save` | server | escuta | oficial |
| `ChunkEvent.Load` | `chunk_load`; `client_chunk_load` | server | escuta | oficial |
| `ChunkEvent.Unload` | `chunk_unload`; `client_chunk_unload` | server | escuta | oficial |
| `ChunkTicketLevelUpdatedEvent` | `chunk_ticket_level_updated` | server | escuta | oficial |
| `ChunkWatchEvent.Sent` | `chunk_sent` | server | escuta | oficial |
| `ChunkWatchEvent.UnWatch` | `chunk_unwatch` | server | escuta | oficial |
| `ChunkWatchEvent.Watch` | `chunk_watch` | server | escuta | oficial |
| `ClientChatEvent` | `client_chat` | client | cancelável (Flow::Cancel) | oficial |
| `ClientChatReceivedEvent` | `client_chat_received` | client | cancelável (Flow::Cancel) | oficial |
| `ClientChatReceivedEvent.Player` | `client_chat_received` | client | cancelável (Flow::Cancel) | oficial |
| `ClientChatReceivedEvent.System` | `client_chat_received` | client | cancelável (Flow::Cancel) | oficial |
| `ClientInformationUpdatedEvent` | `client_information_updated` | server | escuta | oficial |
| `ClientPauseChangeEvent.Post` | `client_pause_change_post` | client | escuta | oficial |
| `ClientPauseChangeEvent.Pre` | `client_pause_change_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ClientPlayerChangeGameTypeEvent` | `client_player_change_game_type` | client | escuta | oficial |
| `ClientPlayerNetworkEvent.Clone` | `client_player_clone` | client | escuta | oficial |
| `ClientPlayerNetworkEvent.LoggingIn` | `client_player_logging_in` | client | escuta | oficial |
| `ClientPlayerNetworkEvent.LoggingOut` | `client_player_logging_out` | client | escuta | oficial |
| `ClientResourceLoadFinishedEvent` | `client_resources_reloaded` | client | escuta | oficial |
| `ClientStoppedEvent` | `client_stopped` | client | escuta | oficial |
| `ClientStoppingEvent` | `client_stopping` | client | escuta | oficial |
| `ClientTickEvent.Post` | `client_tick_post` | client | escuta | oficial |
| `ClientTickEvent.Pre` | `client_tick_pre` | client | escuta | oficial |
| `CommandEvent` | `player_command` | server | cancelável (Flow::Cancel) | oficial |
| `ComputeFovModifierEvent` | `compute_fov_modifier` | client | escuta | oficial |
| `CreateFluidSourceEvent` | `create_fluid_source` | server | escuta | oficial |
| `CriticalHitEvent` | `critical_hit` | both | escuta | oficial |
| `CropGrowEvent.Post` | `crop_grow_post` | server | escuta | oficial |
| `CropGrowEvent.Pre` | `crop_grow_pre` | server | escuta | oficial |
| `CustomClickActionEvent` | `custom_click_action` | server | cancelável (Flow::Cancel) | oficial |
| `CustomizeGuiOverlayEvent.BossEventProgress` | `customize_boss_event_progress` | client | cancelável (Flow::Cancel) | oficial |
| `CustomizeGuiOverlayEvent.Chat` | `customize_chat_overlay` | client | escuta | oficial |
| `DataMapsUpdatedEvent` | `data_maps_updated` | both | escuta | oficial |
| `DefaultDataComponentsBoundEvent` | `default_components_bound` | both | escuta | oficial |
| `DifficultyChangeEvent` | `difficulty_changed` | server | escuta | oficial |
| `EffectParticleModificationEvent` | `effect_particle_modification` | server | escuta | oficial |
| `EnchantedBlockLootEvent` | `enchanted_block_loot` | server | escuta | oficial |
| `EnchantedEntityLootEvent` | `enchanted_entity_loot` | server | escuta | oficial |
| `EnchantmentLevelSetEvent` | `enchantment_level_set` | server | escuta | oficial |
| `EndermanAngerEvent` | `enderman_anger` | server | cancelável (Flow::Cancel) | oficial |
| `EntityAttributeCreationEvent` | `register` —  EntityAttributesRegistrar::declare_entity_attributes (ver Registro/entity_attributes.md) | both | registro | curado |
| `EntityAttributeModificationEvent` | `register` —  EntityAttributesRegistrar::modify_entity_attributes (ver Registro/entity_attributes.md) | both | registro | curado |
| `EntityEvent.EnteringSection` | `entity_entering_section` | both | escuta | oficial |
| `EntityEvent.EntityConstructing` | `entity_constructing` | both | escuta | oficial |
| `EntityEvent.Size` | `entity_size` | both | coleta (cada mod adiciona) | oficial |
| `EntityInvulnerabilityCheckEvent` | `entity_invulnerability_check` | both | escuta | oficial |
| `EntityJoinLevelEvent` | `entity_join_level` | server | cancelável (Flow::Cancel) | oficial |
| `EntityLeaveLevelEvent` | `entity_leave_level` | both | escuta | oficial |
| `EntityMobGriefingEvent` | `entity_mob_griefing` | server | escuta | oficial |
| `EntityMountEvent` | `entity_mount` | server | cancelável (Flow::Cancel) | oficial |
| `EntityRenderersEvent.AddLayers` | `register_entity_layers` | client | escuta | oficial |
| `EntityRenderersEvent.CreateSkullModels` | `create_skull_models` | client | coleta (cada mod adiciona) | oficial |
| `EntityRenderersEvent.RegisterLayerDefinitions` | `register_layer_definitions` | client | coleta (cada mod adiciona) | oficial |
| `EntityRenderersEvent.RegisterRenderers` | `block_entity_submit` (BlockEntityPart); `register_entity_renderers` | client | escuta | oficial |
| `EntityStruckByLightningEvent` | `entity_struck_by_lightning` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTeleportEvent.EnderEntity` | `ender_entity_teleport` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTeleportEvent.EnderPearl` | `ender_pearl_teleport` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTeleportEvent.ItemConsumption` | `item_consumption_teleport` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTeleportEvent.SpreadPlayersCommand` | `spread_players_teleport` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTeleportEvent.TeleportCommand` | `teleport_command` | server | cancelável (Flow::Cancel) | oficial |
| `EntityTickEvent.Post` | `entity_tick_post` | both | escuta | oficial |
| `EntityTickEvent.Pre` | `entity_tick_pre` | both | cancelável (Flow::Cancel) | oficial |
| `EntityTravelToDimensionEvent` | `entity_travel_to_dimension` | server | cancelável (Flow::Cancel) | oficial |
| `ExplosionEvent.Detonate` | `explosion_detonate` | server | coleta (cada mod adiciona) | oficial |
| `ExplosionEvent.Start` | `explosion_start` | server | cancelável (Flow::Cancel) | oficial |
| `ExplosionKnockbackEvent` | `explosion_knockback` | server | coleta (cada mod adiciona) | oficial |
| `ExtendPoiTypesEvent` | `extend_poi_types` | server | escuta | oficial |
| `ExtractBlockOutlineRenderStateEvent` | `block_highlight` | client | cancelável (Flow::Cancel) | oficial |
| `FMLClientSetupEvent` | `client_setup` | client | escuta | oficial |
| `FMLCommonSetupEvent` | `register` —  uma vez na inicialização; não há setup comum separado (aproximado) (ver Hooks/01-Ciclo-Registro-e-Servidor/) | both | registro | curado |
| `FinalizeSpawnEvent` | `finalize_spawn` | server | cancelável (Flow::Cancel) | oficial |
| `FlipFrameEvent` | `flip_frame` | client | escuta | oficial |
| `FluidTooltipEvent` | `fluid_tooltip` | client | escuta | oficial |
| `FrameGraphSetupEvent` | `frame_graph_setup` | client | escuta | oficial |
| `GameRuleChangedEvent` | `game_rule_changed` | server | escuta | oficial |
| `GameShuttingDownEvent` | `game_shutting_down` | both | escuta | oficial |
| `GatherEffectScreenTooltipsEvent` | `gather_effect_screen_tooltips` | client | escuta | oficial |
| `GatherSkippedAttributeTooltipsEvent` | `gather_skipped_attribute_tooltips` | client | escuta | oficial |
| `GetEnchantmentLevelEvent` | `get_enchantment_level` | both | escuta | oficial |
| `GetEquipmentDropChanceEvent` | `get_equipment_drop_chance` | server | escuta | oficial |
| `GrindstoneEvent.OnPlaceItem` | `grindstone_place` | server | cancelável (Flow::Cancel) | oficial |
| `GrindstoneEvent.OnTakeItem` | `grindstone_take` | server | cancelável (Flow::Cancel) | oficial |
| `InputEvent.InteractionKeyMappingTriggered` | `interaction_key_mapping_triggered`; `key_mapping_pre` | client | cancelável (Flow::Cancel) | oficial |
| `InputEvent.Key` | `input_key`; `key_mapping_pre` | client | escuta | oficial |
| `InputEvent.MouseButton.Post` | `mouse_button_post` | client | escuta | oficial |
| `InputEvent.MouseButton.Pre` | `mouse_button_pre` | client | cancelável (Flow::Cancel) | oficial |
| `InputEvent.MouseScrollingEvent` | `mouse_scrolling` | client | cancelável (Flow::Cancel) | oficial |
| `ItemAttributeModifierEvent` | `item_attribute_modifier` | both | escuta | oficial |
| `ItemEntityPickupEvent.Post` | `item_picked_up_post` | server | escuta | oficial |
| `ItemEntityPickupEvent.Pre` | `item_picked_up` | server | escuta | oficial |
| `ItemExpireEvent` | `item_expire` | server | escuta | oficial |
| `ItemFishedEvent` | `item_fished` | server | coleta (cada mod adiciona) | oficial |
| `ItemStackedOnOtherEvent` | `item_stacked_on_other` | both | cancelável (Flow::Cancel) | oficial |
| `ItemTooltipEvent` | `item_tooltip`; `tooltip` (ItemPart) | client | escuta | oficial |
| `ItemTossEvent` | `item_toss` | server | cancelável (Flow::Cancel) | oficial |
| `LevelEvent.CreateSpawnPosition` | `create_spawn_position` | server | cancelável (Flow::Cancel) | oficial |
| `LevelEvent.Load` | `client_level_load`; `level_load` | client | escuta | oficial |
| `LevelEvent.PotentialSpawns` | `potential_spawns` | server | cancelável (Flow::Cancel) | oficial |
| `LevelEvent.Save` | `level_save` | server | escuta | oficial |
| `LevelEvent.Unload` | `client_level_unload`; `level_unload` | client | escuta | oficial |
| `LevelTickEvent.Post` | `level_tick_post` | both | escuta | oficial |
| `LevelTickEvent.Pre` | `level_tick_pre` | both | escuta | oficial |
| `LivingBreatheEvent` | `living_breathe` | server | escuta | oficial |
| `LivingChangeTargetEvent` | `living_change_target` | server | cancelável (Flow::Cancel) | oficial |
| `LivingConversionEvent.Post` | `living_conversion_post` | server | escuta | oficial |
| `LivingConversionEvent.Pre` | `living_conversion_pre` | server | cancelável (Flow::Cancel) | oficial |
| `LivingDamageEvent.Post` | `hurt_enemy` (ItemPart); `living_damage_post` | server | escuta | oficial |
| `LivingDamageEvent.Pre` | `living_damage_pre` | server | escuta | oficial |
| `LivingDeathEvent` | `living_death` | server | cancelável (Flow::Cancel) | oficial |
| `LivingDestroyBlockEvent` | `living_destroy_block` | server | cancelável (Flow::Cancel) | oficial |
| `LivingDropsEvent` | `living_drops`; `loot_drops` | server | cancelável (Flow::Cancel) | oficial |
| `LivingDrownEvent` | `living_drown` | server | cancelável (Flow::Cancel) | oficial |
| `LivingEntityUseItemEvent.Finish` | `living_entity_use_item_finish` | both | escuta | oficial |
| `LivingEntityUseItemEvent.Start` | `living_entity_use_item_start`; `use_duration` (ItemPart) | both | cancelável (Flow::Cancel) | oficial |
| `LivingEntityUseItemEvent.Stop` | `living_entity_use_item_stop` | both | cancelável (Flow::Cancel) | oficial |
| `LivingEntityUseItemEvent.Tick` | `living_entity_use_item_tick`; `on_use_tick` (ItemPart) | both | cancelável (Flow::Cancel) | oficial |
| `LivingEquipmentChangeEvent` | `living_equipment_change` | server | escuta | oficial |
| `LivingEvent.LivingJumpEvent` | `living_jump` | both | escuta | oficial |
| `LivingEvent.LivingVisibilityEvent` | `living_visibility` | server | escuta | oficial |
| `LivingExperienceDropEvent` | `living_experience_drop` | server | cancelável (Flow::Cancel) | oficial |
| `LivingFallEvent` | `fall_on` (BlockPart); `living_fall` | server | coleta (cada mod adiciona) | oficial |
| `LivingGetProjectileEvent` | `living_get_projectile` | both | coleta (cada mod adiciona) | oficial |
| `LivingHealEvent` | `living_heal` | both | cancelável (Flow::Cancel) | oficial |
| `LivingIncomingDamageEvent` | `living_incoming_damage` | server | cancelável (Flow::Cancel) | oficial |
| `LivingKnockBackEvent` | `living_knockback` | server | cancelável (Flow::Cancel) | oficial |
| `LivingShieldBlockEvent` | `living_shield_block` | server | escuta | oficial |
| `LivingSwapItemsEvent.Hands` | `player_swap_hands` | server | cancelável (Flow::Cancel) | oficial |
| `LivingUseTotemEvent` | `living_use_totem` | server | cancelável (Flow::Cancel) | oficial |
| `LootTableLoadEvent` | `loot_table_load` | server | coleta (cada mod adiciona) | oficial |
| `MobDespawnEvent` | `mob_despawn` | server | escuta | oficial |
| `MobEffectEvent.Added` | `mob_effect_added` | server | escuta | oficial |
| `MobEffectEvent.Applicable` | `mob_effect_applicable` | server | substitui (primeiro Some vence) | oficial |
| `MobEffectEvent.Expired` | `mob_effect_expired` | server | cancelável (Flow::Cancel) | oficial |
| `MobEffectEvent.Remove` | `mob_effect_remove` | server | cancelável (Flow::Cancel) | oficial |
| `MobSpawnEvent.PositionCheck` | `mob_spawn_position_check` | server | escuta | oficial |
| `MobSpawnEvent.SpawnPlacementCheck` | `mob_spawn_placement_check` | server | escuta | oficial |
| `MobSplitEvent` | `mob_split` | server | cancelável (Flow::Cancel) | oficial |
| `ModConfigEvent` | `register` —  ConfigSpecsRegistrar::register_config (ver Registro/configs.md) | both | registro | curado |
| `ModConfigEvent.Reloading` | `setting_changed` | both | escuta | oficial |
| `ModMismatchEvent` | `mod_mismatch` | both | coleta (cada mod adiciona) | oficial |
| `ModelEvent.BakingCompleted` | `model_baking_completed` | client | escuta | oficial |
| `ModelEvent.RegisterLoaders` | `register_model_loaders` | client | coleta (cada mod adiciona) | oficial |
| `ModelEvent.RegisterStandalone` | `standalone_models` | client | coleta (cada mod adiciona) | oficial |
| `ModifyCustomSpawnersEvent` | `modify_custom_spawners` | server | escuta | oficial |
| `ModifyDefaultComponentsEvent` | `modify_default_components` | both | coleta (cada mod adiciona) | oficial |
| `MovementInputUpdateEvent` | `movement_input_update` | client | escuta | oficial |
| `NoteBlockEvent.Change` | `note_block_change` | server | cancelável (Flow::Cancel) | oficial |
| `NoteBlockEvent.Play` | `note_block_play` | server | cancelável (Flow::Cancel) | oficial |
| `OnDatapackSyncEvent` | `datapack_sync` | server | coleta (cada mod adiciona) | oficial |
| `PermissionsChangedEvent` | `permissions_changed` | server | cancelável (Flow::Cancel) | oficial |
| `PistonEvent.Post` | `piston_post` | server | escuta | oficial |
| `PistonEvent.Pre` | `piston_pre` | server | cancelável (Flow::Cancel) | oficial |
| `PlayLevelSoundEvent.AtEntity` | `play_level_sound_at_entity` | both | cancelável (Flow::Cancel) | oficial |
| `PlayLevelSoundEvent.AtPosition` | `play_level_sound_at_position` | both | cancelável (Flow::Cancel) | oficial |
| `PlaySoundEvent` | `play_sound_source` | client | escuta | oficial |
| `PlayStreamingSourceEvent` | `play_streaming_source` | client | escuta | oficial |
| `PlayerBrewedPotionEvent` | `player_brewed_potion` | server | escuta | oficial |
| `PlayerContainerEvent.Close` | `player_container_close` | server | escuta | oficial |
| `PlayerContainerEvent.Open` | `mod_container_viewers`; `player_container_open` | server | escuta | oficial |
| `PlayerDestroyItemEvent` | `player_destroy_item` | both | escuta | oficial |
| `PlayerEnchantItemEvent` | `player_enchant_item` | server | escuta | oficial |
| `PlayerEvent.BreakSpeed` | `player_break_speed` | both | cancelável (Flow::Cancel) | oficial |
| `PlayerEvent.Clone` | `player_clone` | server | escuta | oficial |
| `PlayerEvent.HarvestCheck` | `player_harvest_check` | both | coleta (cada mod adiciona) | oficial |
| `PlayerEvent.ItemCraftedEvent` | `item_crafted` | server | escuta | oficial |
| `PlayerEvent.ItemSmeltedEvent` | `item_smelted` | both | escuta | oficial |
| `PlayerEvent.ItemSmithedEvent` | `player_item_smithed` | server | escuta | oficial |
| `PlayerEvent.LoadFromFile` | `player_load_from_file` | server | escuta | oficial |
| `PlayerEvent.NameFormat` | `player_name_format` | both | coleta (cada mod adiciona) | oficial |
| `PlayerEvent.PlayerChangeGameModeEvent` | `player_game_mode_changed` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerEvent.PlayerChangedDimensionEvent` | `player_changed_dimension` | server | escuta | oficial |
| `PlayerEvent.PlayerLoggedInEvent` | `player_logged_in` | server | escuta | oficial |
| `PlayerEvent.PlayerLoggedOutEvent` | `player_logged_out` | server | escuta | oficial |
| `PlayerEvent.PlayerRespawnEvent` | `player_respawned` | server | escuta | oficial |
| `PlayerEvent.SaveToFile` | `player_save_to_file` | server | escuta | oficial |
| `PlayerEvent.StartTracking` | `player_start_tracking` | server | escuta | oficial |
| `PlayerEvent.StopTracking` | `player_stop_tracking` | server | escuta | oficial |
| `PlayerEvent.TabListNameFormat` | `player_tab_list_name_format` | server | coleta (cada mod adiciona) | oficial |
| `PlayerFlyableFallEvent` | `player_flyable_fall` | server | escuta | oficial |
| `PlayerHeartTypeEvent` | `player_heart_type` | client | escuta | oficial |
| `PlayerInteractEvent.EntityInteract` | `entity_interact` | both | substitui (primeiro Some vence) | oficial |
| `PlayerInteractEvent.EntityInteractSpecific` | `entity_interact_specific` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerInteractEvent.LeftClickBlock` | `left_click_block` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerInteractEvent.LeftClickEmpty` | `left_click_empty` | client | escuta | oficial |
| `PlayerInteractEvent.RightClickBlock` | `hanging_place`; `right_click_block` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerInteractEvent.RightClickEmpty` | `right_click_empty` | client | escuta | oficial |
| `PlayerInteractEvent.RightClickItem` | `right_click_item`; `use_item` (ItemPart) | both | cancelável (Flow::Cancel) | oficial |
| `PlayerRespawnPositionEvent` | `player_respawn_position` | server | escuta | oficial |
| `PlayerSetSpawnEvent` | `player_set_spawn` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerSpawnPhantomsEvent` | `player_spawn_phantoms` | server | substitui (primeiro Some vence) | oficial |
| `PlayerSwitchHotbarSlotEvent.Post` | `player_switch_hotbar_slot_post` | server | escuta | oficial |
| `PlayerSwitchHotbarSlotEvent.Pre` | `player_switch_hotbar_slot_pre` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerTickEvent` | `inventory_tick` (ItemPart) | server | escuta | oficial |
| `PlayerTickEvent.Post` | `player_tick_post` | both | escuta | oficial |
| `PlayerTickEvent.Pre` | `player_tick_pre` | both | escuta | oficial |
| `PlayerWakeUpEvent` | `player_bed_leave` | server | escuta | oficial |
| `PlayerXpEvent.LevelChange` | `player_xp_level_change` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerXpEvent.PickupXp` | `pickup_xp` | server | cancelável (Flow::Cancel) | oficial |
| `PlayerXpEvent.XpChange` | `player_xp_change` | server | cancelável (Flow::Cancel) | oficial |
| `PotionBrewEvent.Post` | `potion_brew_post` | server | escuta | oficial |
| `PotionBrewEvent.Pre` | `potion_brew_pre` | server | cancelável (Flow::Cancel) | oficial |
| `PrepareRenderBuffersEvent` | `prepare_render_buffers` | client | escuta | oficial |
| `ProjectileImpactEvent` | `projectile_impact` | server | cancelável (Flow::Cancel) | oficial |
| `RecipesReceivedEvent` | `recipes_received` | client | escuta | oficial |
| `RegisterCapabilitiesEvent` | `register` —  BlocksRegistrar::provide_block_capability / ItemsRegistrar::provide_item_capability / EntitiesRegistrar::provide_entity_capability (ver Registro/capability_registration.md) | both | registro | curado |
| `RegisterCauldronFluidContentEvent` | `register_cauldron_fluid_content` | server | escuta | oficial |
| `RegisterCauldronInteractionEvent` | `register_cauldron_interaction` | both | escuta | oficial |
| `RegisterClientCommandsEvent` | `register_client_commands` | client | coleta (cada mod adiciona) | oficial |
| `RegisterClientExtensionsEvent` | `register_client_item_extensions` | client | escuta | oficial |
| `RegisterClientTooltipComponentFactoriesEvent` | `register_client_tooltip_component_factories` | client | escuta | oficial |
| `RegisterColorHandlersEvent.BlockTintSources` | `register_block_tint_sources` | client | escuta | oficial |
| `RegisterColorHandlersEvent.ColorResolvers` | `register_color_resolvers` | client | escuta | oficial |
| `RegisterColorHandlersEvent.ItemTintSources` | `register_item_tint_sources` | client | coleta (cada mod adiciona) | oficial |
| `RegisterCommandsEvent` | `register_commands` | server | coleta (cada mod adiciona) | oficial |
| `RegisterConditionalItemModelPropertyEvent` | `item_model_property` | client | escuta | oficial |
| `RegisterConfigurationTasksEvent` | `register_configuration_tasks` | server | escuta | oficial |
| `RegisterDebugEntriesEvent` | `register_debug_entries` | client | coleta (cada mod adiciona) | oficial |
| `RegisterDebugRenderersEvent` | `register_debug_renderers` | client | coleta (cada mod adiciona) | oficial |
| `RegisterDimensionTransitionScreenEvent` | `register_dimension_transition_screen` | client | coleta (cada mod adiciona) | oficial |
| `RegisterEntitySpectatorShadersEvent` | `register_entity_spectator_shaders` | client | coleta (cada mod adiciona) | oficial |
| `RegisterEvent` | `blocks`; `component_types`; `items`; `map_decoration_types`; `register_enchantment_effects`; `register_villager_professions` | both | coleta (cada mod adiciona) | oficial |
| `RegisterFluidModelsEvent` | `register_fluid_models` | client | coleta (cada mod adiciona) | oficial |
| `RegisterGameTestsEvent` | `register_game_tests` | server | escuta | oficial |
| `RegisterGuiLayersEvent` | `register_gui_layers` | client | escuta | oficial |
| `RegisterItemModelsEvent` | `register_item_models` | client | coleta (cada mod adiciona) | oficial |
| `RegisterJsonAnimationTypesEvent` | `register_json_animation_types` | client | coleta (cada mod adiciona) | oficial |
| `RegisterKeyMappingsEvent` | `register` —  KeyMappingsRegistrar::register_key_mapping (ver Registro/key_mappings.md) | both | registro | curado |
| `RegisterMenuScreensEvent` | `register` —  MenusRegistrar::register_menu_screen (ver Registro/menus.md) | both | registro | curado |
| `RegisterParticleGroupsEvent` | `register_particle_groups` | client | coleta (cada mod adiciona) | oficial |
| `RegisterParticleProvidersEvent` | `register_particle_providers` | client | escuta | oficial |
| `RegisterPayloadHandlersEvent` | `register` —  PayloadsRegistrar::add_typed_payload / add_payload / add_client_payload_handler (ver Registro/payloads.md) | both | registro | curado |
| `RegisterPipelineModifiersEvent` | `register_pipeline_modifiers` | client | coleta (cada mod adiciona) | oficial |
| `RegisterPresetEditorsEvent` | `register_preset_editors` | client | coleta (cada mod adiciona) | oficial |
| `RegisterRangeSelectItemModelPropertyEvent` | `register_range_select_item_model_property` | client | coleta (cada mod adiciona) | oficial |
| `RegisterRecipePropertiesEvent` | `recipe_property_sets` | both | coleta (cada mod adiciona) | oficial |
| `RegisterRenderPipelinesEvent` | `register_render_pipelines` | client | coleta (cada mod adiciona) | oficial |
| `RegisterRenderStateModifiersEvent` | `register_render_state_modifiers` | client | escuta | oficial |
| `RegisterSelectItemModelPropertyEvent` | `register_select_item_model_property` | client | coleta (cada mod adiciona) | oficial |
| `RegisterSpawnPlacementsEvent` | `register` —  SpawnPlacementsRegistrar::register_spawn_placement (ver Registro/spawn_placements.md) | both | registro | curado |
| `RegisterSpecialModelRendererEvent` | `register_special_model_renderer` | client | escuta | oficial |
| `RegisterSpriteSourcesEvent` | `register_sprite_sources` | client | coleta (cada mod adiciona) | oficial |
| `RegisterTextureAtlasesEvent` | `register_texture_atlases` | client | coleta (cada mod adiciona) | oficial |
| `RenderArmEvent` | `render_arm` | client | cancelável (Flow::Cancel) | oficial |
| `RenderFrameEvent.Post` | `render_frame_post` | client | escuta | oficial |
| `RenderFrameEvent.Pre` | `render_frame_pre` | client | escuta | oficial |
| `RenderGuiEvent.Post` | `render_gui_post` | client | escuta | oficial |
| `RenderGuiEvent.Pre` | `render_gui_pre` | client | cancelável (Flow::Cancel) | oficial |
| `RenderGuiLayerEvent.Post` | `gui_layer_post` | client | escuta | oficial |
| `RenderGuiLayerEvent.Pre` | `gui_layer_pre` | client | cancelável (Flow::Cancel) | oficial |
| `RenderHandEvent` | `render_hand` | client | cancelável (Flow::Cancel) | oficial |
| `RenderItemInFrameEvent` | `render_item_in_frame` | client | cancelável (Flow::Cancel) | oficial |
| `RenderLevelStageEvent` | `render_level_stage` | client | escuta | oficial |
| `RenderLevelStageEvent.AfterLevel` | `world_drawn` (?) | client | escuta | oficial |
| `RenderLivingEvent.Post` | `render_living_post` | client | escuta | oficial |
| `RenderLivingEvent.Pre` | `render_living_pre` | client | cancelável (Flow::Cancel) | oficial |
| `RenderNameTagEvent.CanRender` | `render_name_tag_can_render` | client | escuta | oficial |
| `RenderNameTagEvent.DoRender` | `render_name_tag_do_render` | client | cancelável (Flow::Cancel) | oficial |
| `RenderPlayerEvent.Post` | `render_player_post` | client | escuta | oficial |
| `RenderPlayerEvent.Pre` | `render_player_pre` | client | cancelável (Flow::Cancel) | oficial |
| `RenderTooltipEvent.GatherComponents` | `render_tooltip_gather_components` | client | cancelável (Flow::Cancel) | oficial |
| `RenderTooltipEvent.Pre` | `render_tooltip_pre` | client | cancelável (Flow::Cancel) | oficial |
| `RenderTooltipEvent.Texture` | `render_tooltip_texture` | client | escuta | oficial |
| `ScreenEvent.CharacterTyped.Post` | `screen_char_typed_post` | client | escuta | oficial |
| `ScreenEvent.CharacterTyped.Pre` | `screen_char_typed_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.Closing` | `screen_closing` | client | escuta | oficial |
| `ScreenEvent.Init.Post` | `screen_init_post` | client | escuta | oficial |
| `ScreenEvent.Init.Pre` | `screen_init_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.KeyPressed.Post` | `screen_key_pressed_post` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.KeyPressed.Pre` | `screen_key_pressed_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.KeyReleased.Post` | `screen_key_released_post` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.KeyReleased.Pre` | `screen_key_released_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.MouseButtonPressed.Post` | `screen_mouse_button_pressed_post` | client | coleta (cada mod adiciona) | oficial |
| `ScreenEvent.MouseButtonPressed.Pre` | `screen_mouse_button_pressed_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.MouseButtonReleased.Post` | `screen_mouse_button_released_post` | client | coleta (cada mod adiciona) | oficial |
| `ScreenEvent.MouseButtonReleased.Pre` | `screen_mouse_button_released_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.MouseDragged.Post` | `screen_mouse_dragged_post` | client | escuta | oficial |
| `ScreenEvent.MouseDragged.Pre` | `screen_mouse_dragged_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.MouseScrolled.Post` | `screen_mouse_scrolled_post` | client | escuta | oficial |
| `ScreenEvent.MouseScrolled.Pre` | `screen_mouse_scrolled_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.Opening` | `screen_opening` | client | substitui (primeiro Some vence) | oficial |
| `ScreenEvent.Preedit.Post` | `screen_preedit_post` | client | escuta | oficial |
| `ScreenEvent.Preedit.Pre` | `screen_preedit_pre` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.Render.Background` | `screen_render_background` | client | escuta | oficial |
| `ScreenEvent.Render.Foreground` | `screen_render_foreground` | client | escuta | oficial |
| `ScreenEvent.Render.Post` | `screen_render_post` | client | escuta | oficial |
| `ScreenEvent.Render.Pre` | `screen_render_pre`; `screen_transparent_background` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenEvent.RenderInventoryMobEffects` | `screen_render_inventory_mob_effects` | client | cancelável (Flow::Cancel) | oficial |
| `ScreenshotEvent` | `screenshot` | client | cancelável (Flow::Cancel) | oficial |
| `SelectMusicEvent` | `music` | client | escuta | oficial |
| `ServerAboutToStartEvent` | `server_about_to_start` | server | escuta | oficial |
| `ServerChatEvent` | `server_chat` | server | cancelável (Flow::Cancel) | oficial |
| `ServerStartedEvent` | `server_started` | server | escuta | oficial |
| `ServerStartingEvent` | `server_starting` | server | escuta | oficial |
| `ServerStoppedEvent` | `server_stopped` | server | escuta | oficial |
| `ServerStoppingEvent` | `server_stopping` | server | escuta | oficial |
| `ServerTickEvent.Post` | `server_tick` | server | escuta | oficial |
| `ServerTickEvent.Pre` | `server_tick` | server | escuta | oficial |
| `SleepFinishedTimeEvent` | `sleep_finished_time` | server | cancelável (Flow::Cancel) | oficial |
| `SoundEngineLoadEvent` | `sound_engine_load` | client | escuta | oficial |
| `SpawnClusterSizeEvent` | `spawn_cluster_size` (EntityPart) | server | escuta | oficial |
| `StatAwardEvent` | `player_stat_award` | server | cancelável (Flow::Cancel) | oficial |
| `SubmitCustomGeometryEvent` | `submit_custom_geometry` | client | escuta | oficial |
| `SweepAttackEvent` | `sweep_attack` | both | cancelável (Flow::Cancel) | oficial |
| `TagsUpdatedEvent` | `tags_updated` | both | escuta | oficial |
| `TextureAtlasStitchedEvent` | `texture_atlas_stitched` | client | escuta | oficial |
| `ToastAddEvent` | `toast_add` | client | cancelável (Flow::Cancel) | oficial |
| `TradeWithVillagerEvent` | `trade_with_villager` | server | coleta (cada mod adiciona) | oficial |
| `UseItemOnBlockEvent` | `use_on` (ItemPart); `use_item_on_block` | both | substitui (primeiro Some vence) | oficial |
| `VanillaGameEvent` | `vanilla_game_event` | server | cancelável (Flow::Cancel) | oficial |
| `ViewportEvent.ComputeFogColor` | `compute_fog_color` | client | escuta | oficial |
| `ViewportEvent.ComputeFov` | `compute_fov` | client | escuta | oficial |
| `ViewportEvent.RenderFog` | `render_fog` | client | escuta | oficial |
| `VillageSiegeEvent` | `village_siege` | server | cancelável (Flow::Cancel) | oficial |
| `WindowResizeEvent` | `window_resize` | client | escuta | oficial |
| `XpOrbTargetingEvent` | `xp_orb_targeting` | server | escuta | oficial |

## Métodos Java (vanilla e extensões NeoForge) (757)

Override de um destes métodos no mod Java vira o hook/método de Part ao lado.

| Método Java | Starling | Lado | Tipo | Confiança |
|---|---|---|---|---|
| `*.addDecoration` | `map_decorations` | client | citação | baixa |
| `*.addEffect` | `mob_effect_applicable` | server | citação | baixa |
| `*.addFreshEntity` | `entity_join_level` | server | citação | baixa |
| `*.aiStep` | `living_equipment_change` | server | citação | baixa |
| `*.areAllEffectsAmbient` | `effect_particle_modification` | server | citação | baixa |
| `*.areEnoughDeepSleeping` | `sleep_skip_night`; `sleepers_needed` | server | citação | baixa |
| `*.areEnoughSleeping` | `sleep_status_announce`; `sleepers_needed` | server | citação | baixa |
| `*.bobView` | `render_view_transform` | client | citação | baixa |
| `*.broadcastEntityEvent` | `living_death_post` | server | citação | baixa |
| `*.brokenByAnything` | `living_drops` | server | citação | baixa |
| `*.calculatePitch` | `play_sound` | client | citação | baixa |
| `*.canBeAffected` | `mob_effect_added` | server | citação | baixa |
| `*.canMaybePassThrough` | `fluid_passage` | server | citação | baixa |
| `*.canPassThroughWall` | `fluid_passage` | server | citação | baixa |
| `*.canSleepThroughNights` | `sleep_status_announce` | server | citação | baixa |
| `*.canTeleportEntity` | `player_passage_cross` | server | citação | baixa |
| `*.checkBurnOut` | `block_spread` | server | citação | baixa |
| `*.checkDespawn` | `mob_despawn` | server | citação | baixa |
| `*.checkTotemDeathProtection` | `living_death_protection` | server | citação | baixa |
| `*.chunkHolder` | `chunk_ticket_level_updated` | server | citação | baixa |
| `*.clearClientLevel` | `client_level_unload` | client | citação | baixa |
| `*.clientTick` | `spawner_active` | both | citação | baixa |
| `*.completeUsingItem` | `living_entity_use_item_finish` | both | citação | baixa |
| `*.containerMenu` | `player_container_close`; `player_container_open` | server | citação | baixa |
| `*.createResult` | `anvil_update` | both | citação | baixa |
| `*.damageRodBy` | `item_fished` | server | citação | baixa |
| `*.detectEquipmentUpdates` | `living_equipment_change` | server | citação | baixa |
| `*.didChunkChange` | `entity_entering_section` | both | citação | baixa |
| `*.dropAllDeathLoot` | `living_experience_drop` | server | citação | baixa |
| `*.finalizeSpawn` | `finalize_spawn` | server | citação | baixa |
| `*.finishUsingItem` | `living_entity_use_item_finish` | both | citação | baixa |
| `*.forceAddEffect` | `mob_effect_added` | server | citação | baixa |
| `*.getAmount` | `client_take_item_entity` | client | citação | baixa |
| `*.getAmountRemoved` | `item_smelted` | both | citação | baixa |
| `*.getArmPose` | `get_arm_pose` | client | citação | baixa |
| `*.getAttacker` | `enchanted_entity_loot` | server | citação | baixa |
| `*.getBoundChatType` | `client_chat_received` | client | citação | baixa |
| `*.getCausedByPlayer` | `baby_entity_spawn` | server | citação | baixa |
| `*.getDirectEntity` | `living_incoming_damage` | server | citação | baixa |
| `*.getDropChance` | `get_equipment_drop_chance` | server | citação | baixa |
| `*.getEnchantmentCost` | `enchantment_level_set` | server | citação | baixa |
| `*.getEntity` | `entity_join_level` | server | citação | baixa |
| `*.getHealth` | `living_heal` | both | citação | baixa |
| `*.getHitResult` | `ender_pearl_teleport` | server | citação | baixa |
| `*.getImage` | `screenshot` | client | citação | baixa |
| `*.getKey` | `input_key` | client | citação | baixa |
| `*.getKeycode` | `input_key` | client | citação | baixa |
| `*.getMusicVolume` | `music` | client | citação | baixa |
| `*.getNewLiquid` | `fluid_passage` | server | citação | baixa |
| `*.getOriginalChance` | `get_equipment_drop_chance` | server | citação | baixa |
| `*.getProblem` | `can_continue_sleeping` | server | citação | baixa |
| `*.getProjectile` | `arrow_nock` | server | citação | baixa |
| `*.getScanCode` | `input_key` | client | citação | baixa |
| `*.getSlopeDistance` | `fluid_passage` | server | citação | baixa |
| `*.getSmelting` | `item_smelted` | both | citação | baixa |
| `*.getSourcePosition` | `living_incoming_damage` | server | citação | baixa |
| `*.getSpread` | `fluid_passage` | server | citação | baixa |
| `*.getTeamColor` | `entity_outline` | client | citação | baixa |
| `*.getWeaponItem` | `living_incoming_damage` | server | citação | baixa |
| `*.globalLevelEvent` | `server_level_event` | server | citação | baixa |
| `*.growCrop` | `bonemeal` | both | citação | baixa |
| `*.handlePlayerAbilities` | `player_toggle_flight` | server | citação | baixa |
| `*.handlePlayerCommand` | `player_sprint` | server | citação | baixa |
| `*.handlePunch` | `player_attack_cooldown_reset` | server | citação | baixa |
| `*.hurtHelmet` | `armor_hurt` | server | citação | baixa |
| `*.hurtServer` | `living_damage_post`; `living_incoming_damage` | server | citação | baixa |
| `*.interactLivingEntity` | `entity_interact` | both | citação | baixa |
| `*.isDiscrete` | `living_visibility` | server | citação | baixa |
| `*.isEyeInWater` | `camera_submersion` | client | citação | baixa |
| `*.isNearPlayer` | `spawner_active` | both | citação | baixa |
| `*.isNewChunk` | `client_chunk_load` | client | citação | baixa |
| `*.isValidBonemealTarget` | `bonemeal` | both | citação | baixa |
| `*.isWaterHole` | `fluid_passage` | server | citação | baixa |
| `*.itemDamage` | `living_shield_block` | server | citação | baixa |
| `*.jumpFromGround` | `living_jump_power` | both | citação | baixa |
| `*.keepAllPlayerData` | `player_clone` | server | citação | baixa |
| `*.lastHurt` | `living_damage_pre` | server | citação | baixa |
| `*.leftPos` | `screen_room` | client | citação | baixa |
| `*.mayContinueSleeping` | `can_continue_sleeping` | server | citação | baixa |
| `*.oldState` | `player_destroyed_block` | both | citação | baixa |
| `*.onClose` | `mod_container_viewers` | server | citação | baixa |
| `*.onOpen` | `mod_container_viewers` | server | citação | baixa |
| `*.onQuickCraft` | `item_smelted`; `player_item_smithed` | both | citação | baixa |
| `*.openMenu` | `menu_extra_data` | server | citação | baixa |
| `*.openerCountChanged` | `mod_container_viewers` | server | citação | baixa |
| `*.playerDestroy` | `block_drops`; `player_destroyed_block` | server | citação | baixa |
| `*.playerWillDestroy` | `player_destroyed_block` | both | citação | baixa |
| `*.reallyHurt` | `living_incoming_damage`; `entity_invulnerability_check` | server | citação | baixa |
| `*.registerDefinition` | `register_block_state_models` | client | citação | baixa |
| `*.registerEntityRenderer` | `register_entity_renderers` | client | citação | baixa |
| `*.removeCount` | `item_smelted` | both | citação | baixa |
| `*.removeVehicle` | `entity_mount` | server | citação | baixa |
| `*.renderBackground` | `screen_render_background` | client | citação | baixa |
| `*.renderMapHand` | `render_arm` | client | citação | baixa |
| `*.renderPlayerArm` | `render_arm` | client | citação | baixa |
| `*.repositionElements` | `screen_init_post` | client | citação | baixa |
| `*.respawnDragon` | `dragon_respawn_stage` | server | citação | baixa |
| `*.restoreFrom` | `entity_constructing` | both | citação | baixa |
| `*.runServer` | `server_stopped` | server | citação | baixa |
| `*.scanForMerges` | `experience_orb_can_merge` | server | citação | baixa |
| `*.serverTick` | `spawner_active` | both | citação | baixa |
| `*.setBlockAndUpdate` | `dragon_fight_won` | server | citação | baixa |
| `*.setEnchantmentLevel` | `enchanted_block_loot` | server | citação | baixa |
| `*.setExperienceLevels` | `player_xp_level_change` | server | citação | baixa |
| `*.setHealth` | `living_heal` | both | citação | baixa |
| `*.setSprinting` | `player_sprint` | server | citação | baixa |
| `*.setSuccessful` | `bonemeal` | both | citação | baixa |
| `*.setTimeAddition` | `sleep_finished_time` | server | citação | baixa |
| `*.setupAnim` | `get_arm_pose`; `living_model_posed` | client | citação | baixa |
| `*.shouldCauseSideEffects` | `living_damage_post` | server | citação | baixa |
| `*.shouldShow` | `add_attribute_tooltips` | client | citação | baixa |
| `*.sourceEntity` | `vanilla_game_event` | server | citação | baixa |
| `*.spawnAfterBreak` | `block_drops` | server | citação | baixa |
| `*.spawnerBlocksWork` | `spawner_active` | both | citação | baixa |
| `*.stopServer` | `server_about_to_start`; `server_stopped`; `server_stopping` | server | citação | baixa |
| `*.submitNameTag` | `render_name_tag_do_render` | client | citação | baixa |
| `*.swapItem` | `armor_stand_manipulate` | server | citação | baixa |
| `*.takeXpDelay` | `pickup_xp` | server | citação | baixa |
| `*.tickNonPassenger` | `entity_tick_pre` | both | citação | baixa |
| `*.toBlow` | `explosion_detonate` | server | citação | baixa |
| `*.travelFallFlying` | `living_travel_moved` | both | citação | baixa |
| `*.travelFlying` | `living_travel_moved` | both | citação | baixa |
| `*.travelInAir` | `living_travel_moved` | both | citação | baixa |
| `*.travelInFluid` | `living_travel_moved` | both | citação | baixa |
| `*.tryMergeToExisting` | `experience_orb_can_merge` | server | citação | baixa |
| `*.updateNeighborsAtExceptFromFacing` | `neighbor_notify` | server | citação | baixa |
| `*.updateSleepingPlayerList` | `sleep_status_announce` | server | citação | baixa |
| `*.useItemOn` | `right_click_block` | both | citação | baixa |
| `*.withUnsignedContent` | `server_chat` | server | citação | baixa |
| `AbstractClientPlayer.getFieldOfViewModifier` | `compute_fov_modifier` | client | citação | baixa |
| `AbstractClientPlayer.getSkin` | `resolve_player_skin` | client | coleta (cada mod adiciona) | media |
| `AbstractContainerMenu.canTakeItemForPickAll` | `menu_pick_all` (MenuPart) | both | escuta | media |
| `AbstractContainerMenu.clickMenuButton` | `menu_button` (MenuPart) | server | escuta | media |
| `AbstractContainerMenu.clicked` | `menu_clicked` (MenuPart) | server | método de Part | baixa |
| `AbstractContainerMenu.doClick` | `menu_slot_rules` (MenuPart) | both | método de Part | baixa |
| `AbstractContainerMenu.quickMoveStack` | `menu_quick_move` (BlockEntityPart) | server | método de Part | baixa |
| `AbstractContainerMenu.removed` | `menu_removed` (MenuPart) | server | escuta | media |
| `AbstractContainerMenu.slotsChanged` | `menu_slot_changed` (MenuPart) | server | método de Part | baixa |
| `AbstractContainerMenu.stillValid` | `menu_still_valid` (MenuPart) | server | escuta | media |
| `AbstractContainerMenu.tryItemClickBehaviourOverride` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `AbstractCraftingMenu.handlePlacement` | `recipe_book_place` (MenuPart) | server | método de Part | baixa |
| `AbstractCubeMob.remove` | `mob_split` | server | citação | baixa |
| `AbstractFurnaceBlockEntity.awardUsedRecipesAndPopExperience` | `item_smelted` | both | citação | baixa |
| `AbstractFurnaceBlockEntity.serverTick` | `block_entity_tick` (BlockEntityPart) | server | método de Part | baixa |
| `AddServerReloadListenersEvent.getRegistryAccess` | `add_server_reload_listeners` | server | citação | baixa |
| `AlterGroundDecorator.place` | `alter_ground` | server | citação | baixa |
| `Animal.spawnChildFromBreeding` | `baby_entity_spawn` | server | citação | baixa |
| `AnvilMenu.createResult` | `anvil_update` | both | citação | baixa |
| `AnvilMenu.onTake` | `anvil_craft_pre`; `anvil_update` | server | citação | baixa |
| `AnvilMenu.setCost` | `anvil_update` | both | citação | baixa |
| `ApplyBonusCount.run` | `enchanted_block_loot` | server | citação | baixa |
| `ArmorSlot.mayPlace` | `can_equip` (ItemPart) | both | método de Part | baixa |
| `ArmorStand.interactAt` | `armor_stand_manipulate` | server | citação | baixa |
| `AvatarRenderer.extractRenderState` | `get_arm_pose` | client | citação | baixa |
| `BaseFireBlock.onPlace` | `portal_spawn` | server | citação | baixa |
| `BaseSpawner.isNearPlayer` | `spawner_active` | both | citação | baixa |
| `BaseSpawner.serverTick` | `finalize_spawn` | server | citação | baixa |
| `Block.affectNeighborsAfterRemoval` | `affect_neighbors_after_removal` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `Block.animateTick` | `animate_tick` (BlockPart) | client | escuta | media |
| `Block.attack` | `left_click_block` | server | citação | baixa |
| `Block.bounceOn` | `bounce_on` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `Block.destroy` | `player_destroyed_block` | both | citação | baixa |
| `Block.dropFromExplosion` | `can_drop_from_explosion` (BlockPart) | server | método de Part | baixa |
| `Block.dropResources` | `block_drops` | server | citação | baixa |
| `Block.entityInside` | `entity_inside` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `Block.fallOn` | `fall_on` (BlockPart) | server | método de Part | media |
| `Block.getJumpFactor` | `block_jump_factor` (BlockPart) | both | escuta | media |
| `Block.getSpeedFactor` | `block_speed_factor` (BlockPart) | both | escuta | media |
| `Block.getStateForPlacement` | `state_for_placement` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `Block.isPossibleToRespawnInThis` | `is_possible_to_respawn_in` (BlockPart) | server | substitui (primeiro Some vence) | media |
| `Block.neighborChanged` | `neighbor_changed` (BlockPart) | server | escuta | media |
| `Block.setPlacedBy` | `set_placed_by` (BlockPart); `on_block_placed_by` (ItemPart); `entity_place` | server | escuta | media, baixa |
| `Block.stepOn` | `step_on` (BlockPart) | both | coleta (cada mod adiciona) | media |
| `BlockAttachedEntity.hurtServer` | `hanging_break` | server | citação | baixa |
| `BlockBehaviour.canSurvive` | `can_survive` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `BlockBehaviour.getAnalogOutputSignal` | `analog_output` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BlockBehaviour.getCollisionShape` | `collision_shape` (BlockPart) | both | escuta | media |
| `BlockBehaviour.getDestroyProgress` | `destroy_progress` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `BlockBehaviour.getSignal` | `block_signal` (BlockPart) | server | escuta | media |
| `BlockBehaviour.hasAnalogOutputSignal` | `has_analog_output` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BlockBehaviour.isPathfindable` | `is_pathfindable` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BlockBehaviour.isSignalSource` | `is_signal_source` (BlockPart) | server | escuta | media |
| `BlockBehaviour.mirror` | `mirror` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BlockBehaviour.onExplosionHit` | `can_drop_from_explosion` (BlockPart) | server | método de Part | baixa |
| `BlockBehaviour.onPlace` | `on_place` (BlockPart) | server | escuta | media |
| `BlockBehaviour.randomTick` | `random_tick` (BlockPart) | server | cancelável (Flow::Cancel) | media |
| `BlockBehaviour.shouldRedstoneWireConnectTo` | `should_redstone_wire_connect_to` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BlockBehaviour.tick` | `tick_block` (BlockPart) | server | cancelável (Flow::Cancel) | media |
| `BlockBehaviour.updateShape` | `update_shape` (BlockPart) | server | substitui (primeiro Some vence) | media |
| `BlockBehaviour.useItemOn` | `use_item_on` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `BlockBehaviour.useWithoutItem` | `use_without_item` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `BlockColors.register` | `register_block_tint_sources` | client | citação | baixa |
| `BlockEntity.getUpdateTag` | `block_entity_update_tag` (BlockEntityPart) | server | substitui (primeiro Some vence) | media |
| `BlockEntity.loadAdditional` | `block_entity_load_additional` (BlockEntityPart) | server | escuta | media |
| `BlockEntity.preRemoveSideEffects` | `pre_remove_side_effects` (BlockEntityPart) | server | escuta | media |
| `BlockEntity.saveAdditional` | `block_entity_save_additional` (BlockEntityPart) | server | escuta | media |
| `BlockEntity.saveWithoutMetadata` | `player_destroyed_block` | both | citação | baixa |
| `BlockEntity.setChanged` | `block_entity_tick` (BlockEntityPart); `menu_quick_move` (BlockEntityPart); `contents_changed` (BlockPart); `menu_slot_take` (MenuPart) | server | método de Part | baixa |
| `BlockEntityRenderer.getViewDistance` | `block_entity_view_distance` (BlockEntityPart) | client | coleta (cada mod adiciona) | media |
| `BlockEntityRenderer.submit` | `block_entity_submit` (BlockEntityPart) | client | método de Part | baixa |
| `BlockEntityType.isValid` | `block_entity_tick` (BlockEntityPart) | server | método de Part | baixa |
| `BlockItem.canPlace` | `must_survive` (ItemPart); `can_survive` (BlockPart) | both | método de Part | baixa |
| `BlockItem.mustSurvive` | `must_survive` (ItemPart) | both | substitui (primeiro Some vence) | media |
| `BlockItem.place` | `state_for_placement` (BlockPart); `entity_place` | both | método de Part | baixa |
| `BlockItem.updatePlacementContext` | `placement_context` (ItemPart) | both | substitui (primeiro Some vence) | media |
| `BlockItemExtension.onBlockPlacedBy` | `on_block_placed_by` (ItemPart) | server | escuta | oficial |
| `BlockProperties.explosion_resistance` | `explosion_resistance` (BlockPart) | server | método de Part | media |
| `BlockState.canSurvive` | `can_survive` (BlockPart) | both | método de Part | media |
| `BlockState.getAnalogOutputSignal` | `analog_output` (BlockPart) | server | método de Part | baixa |
| `BlockState.getDirectSignal` | `block_signal` (BlockPart) | server | método de Part | baixa |
| `BlockState.getMapColor` | `map_color` (BlockPart) | server | método de Part | baixa |
| `BlockState.hasAnalogOutputSignal` | `has_analog_output` (BlockPart) | server | método de Part | baixa |
| `BlockState.isSignalSource` | `is_signal_source` (BlockPart) | server | método de Part | media |
| `BlockState.randomTick` | `random_tick` (BlockPart) | server | método de Part | media |
| `BlockState.tick` | `tick_block` (BlockPart) | server | método de Part | baixa |
| `BlockStateBase.ignitedByLava` | `ignited_by_lava` (BlockPart) | server | método de Part | media |
| `BoneMealItem.growCrop` | `bonemeal` | both | citação | baixa |
| `BoneMealItem.useOn` | `is_valid_bonemeal_target` (BlockPart) | both | método de Part | baixa |
| `BonemealableBlock.isBonemealSuccess` | `is_bonemeal_success` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `BonemealableBlock.isValidBonemealTarget` | `is_valid_bonemeal_target` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `BonemealableBlock.performBonemeal` | `perform_bonemeal` (BlockPart) | server | escuta | media |
| `BonusLevelTableCondition.test` | `enchanted_block_loot` | server | citação | baixa |
| `BowItem.use` | `arrow_nock` | server | citação | baixa |
| `Brain.tick` | `register_behaviors` (EntityPart) | server | método de Part | baixa |
| `BrewingStandBlockEntity.doBrew` | `potion_brew_post`; `potion_brew_pre` | server | citação | baixa |
| `BrewingStandMenu.PotionSlot.onTake` | `player_brewed_potion` | server | citação | baixa |
| `BucketItem.emptyContents` | `bucket_empty` | server | cancelável (Flow::Cancel) | media |
| `BucketItem.use` | `bucket_empty`; `fill_bucket` | server | citação | baixa |
| `BucketPickup.pickupBlock` | `fill_bucket` | server | citação | baixa |
| `BundleContents.canItemBeInBundle` | `can_fit_inside_container_items` (ItemPart) | both | método de Part | baixa |
| `BundleItem.overrideOtherStackedOnMe` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `BundleItem.overrideStackedOnOther` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `Camera.alignWithEntity` | `camera_position`; `compute_camera_angles` | client | citação | baixa |
| `Camera.getFluidInCamera` | `camera_submersion`; `state_at_viewpoint` (BlockPart) | client | escuta | media, baixa |
| `Camera.setPosition` | `camera_position` | client | citação | baixa |
| `Camera.setRotation` | `compute_camera_angles` | client | citação | baixa |
| `CampfireBlock.isSmokeSource` | `smoke_source` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `ChunkMap.dropChunk` | `chunk_unwatch` | server | citação | baixa |
| `ChunkMap.markChunkPendingToSend` | `chunk_watch` | server | citação | baixa |
| `ChunkMap.updateChunkScheduling` | `chunk_ticket_level_updated` | server | citação | baixa |
| `ClientBrandRetriever.getClientModName` | `client_identity` | client | citação | baixa |
| `ClientChatReceivedEvent.Player.getPlayerChatMessage` | `client_chat_received` | client | citação | baixa |
| `ClientCommandHandler.getSource` | `register_client_commands` | client | citação | baixa |
| `ClientHandshakePacketListenerImpl.handleLoginFinished` | `client_identity` | client | citação | baixa |
| `ClientInformation.createDefault` | `client_information_updated` | server | citação | baixa |
| `ClientLevel.animateTick` | `animate_tick` (BlockPart) | client | método de Part | media |
| `ClientLevel.destroyBlockProgress` | `client_break_progress` | client | escuta | media |
| `ClientLevel.doAddParticle` | `client_particle_add` | client | citação | baixa |
| `ClientLevel.random` | `animate_tick` (BlockPart) | client | método de Part | baixa |
| `ClientLevel.setBlock` | `client_block_changed` | client | escuta | media |
| `ClientLevel.tickBlockEntities` | `block_entity_client_tick` (BlockEntityPart) | client | método de Part | baixa |
| `ClientLevel.tickWeatherEffects` | `tick_weather_effects` | client | citação | baixa |
| `ClientPacketListener.handleTakeItemEntity` | `client_take_item_entity` | client | escuta | media |
| `ClientPacketListener.sendCommand` | `player_commands_sent` | server | citação | baixa |
| `CommandNode.addChild` | `register_commands` | server | citação | baixa |
| `Commands.performCommand` | `player_command` | server | citação | baixa |
| `CommonHooks.fireBlockBreak` | `break_block` | server | citação | baixa |
| `CommonHooks.onAnvilUpdate` | `anvil_update` | both | citação | baixa |
| `CommonHooks.onFarmlandTrample` | `farmland_trample` | server | citação | baixa |
| `CommonHooks.onGrindstoneChange` | `grindstone_place` | server | citação | baixa |
| `CommonHooks.onGrindstoneTake` | `grindstone_take` | server | citação | baixa |
| `CommonHooks.onLivingKnockBack` | `living_knockback` | server | citação | baixa |
| `Component.getString` | `render_name_tag_do_render` | client | citação | baixa |
| `Connection.genericsFtw` | `client_packet` | client | citação | baixa |
| `Connection.send` | `client_packet_send` | client | citação | baixa |
| `Consumable.canConsume` | `can_eat` | both | citação | baixa |
| `Container.canPlaceItem` | `can_place_item` (BlockEntityPart) | server | substitui (primeiro Some vence) | media |
| `Container.getMaxStackSize` | `menu_slot_rules` (MenuPart) | both | método de Part | baixa |
| `Container.setChanged` | `contents_changed` (BlockPart) | server | método de Part | baixa |
| `Container.setItem` | `menu_slot_changed` (MenuPart) | server | escuta | media |
| `Containers.dropItemStack` | `pre_remove_side_effects` (BlockEntityPart) | server | método de Part | baixa |
| `Context.of` | `vanilla_game_event` | server | citação | baixa |
| `Creaking.checkCanMove` | `gaze_disguise` | server | citação | baixa |
| `CropBlock.getGrowthSpeed` | `is_fertile` (BlockPart) | server | método de Part | baixa |
| `CustomWeatherEffectRenderer.tickRain` | `tick_weather_effects` | client | cancelável (Flow::Cancel) | oficial |
| `DamageSource.getEntity` | `living_incoming_damage` | server | citação | baixa |
| `DebugScreenEntry.isAllowed` | `register_debug_entries` | client | citação | baixa |
| `DedicatedServer.initServer` | `server_starting` | server | citação | baixa |
| `DiodeBlock.checkTickOnNeighbor` | `neighbor_changed` (BlockPart) | server | método de Part | baixa |
| `DispenserBlock.getDispenseMethod` | `dispense_item` (ItemPart); `dispense_method` (BlockPart) | server | substitui (primeiro Some vence) | media |
| `DropChances.byEquipment` | `get_equipment_drop_chance` | server | citação | baixa |
| `DropChances.isPreserved` | `get_equipment_drop_chance` | server | citação | baixa |
| `EffectsInInventory.extractRenderState` | `screen_render_inventory_mob_effects` | client | citação | baixa |
| `EnchantingTableBlock.animateTick` | `is_valid_book_shelf` | both | citação | baixa |
| `EnchantingTableBlock.isValidBookShelf` | `is_valid_book_shelf` | both | citação | baixa |
| `EnchantmentHelper.enchantItem` | `apply_enchantments` (ItemPart) | server | método de Part | baixa |
| `EnchantmentMenu.clickMenuButton` | `apply_enchantments` (ItemPart); `player_enchant_item` | server | método de Part | baixa |
| `EnchantmentMenu.slotsChanged` | `enchantment_level_set`; `is_valid_book_shelf` | server | citação | baixa |
| `EnderDragon.hurt` | `living_incoming_damage` | server | citação | baixa |
| `EnderDragonFight.onCrystalDestroyed` | `end_crystal_destroyed` | server | citação | baixa |
| `EnderDragonFight.setDragonKilled` | `dragon_fight_won` | server | citação | baixa |
| `EnderDragonFight.setRespawnStage` | `dragon_respawn_stage` | server | citação | baixa |
| `EnderDragonFight.tick` | `dragon_fight_tick` | server | citação | baixa |
| `Enderman.isBeingStaredBy` | `enderman_anger`; `gaze_disguise` | server | citação | baixa |
| `Entity.applyEffectsFromBlocks` | `step_on` (BlockPart) | both | método de Part | baixa |
| `Entity.baseTick` | `general_entity_tick` (EntityPart) | server | método de Part | baixa |
| `Entity.blockPosition` | `falling_tick` (BlockPart) | server | método de Part | baixa |
| `Entity.canSimulateMovement` | `entity_move` | both | citação | baixa |
| `Entity.checkInsideBlocks` | `entity_inside` (BlockPart) | server | método de Part | baixa |
| `Entity.commonTick` | `general_entity_tick` (EntityPart) | server | método de Part | baixa |
| `Entity.getBlockJumpFactor` | `block_jump_factor` (BlockPart) | both | método de Part | baixa |
| `Entity.getBlockSpeedFactor` | `block_speed_factor` (BlockPart) | both | método de Part | baixa |
| `Entity.getId` | `on_entity_swing` (ItemPart); `on_left_click_entity` (ItemPart); `apply_effect_tick` (MobEffectPart); `living_entity_use_item_start`; `armor_stand_manipulate`; `attack_entity`; `entity_interact` | both | método de Part | baixa |
| `Entity.getInputVector` | `living_travel` | both | citação | baixa |
| `Entity.hurtServer` | `general_entity_hurt` (EntityPart) | server | escuta | media |
| `Entity.isCurrentlyGlowing` | `entity_outline` | client | citação | baixa |
| `Entity.isInvulnerableTo` | `entity_invulnerability_check` | both | citação | baixa |
| `Entity.isInvulnerableToBase` | `general_entity_hurt` (EntityPart) | server | método de Part | baixa |
| `Entity.isSteppingCarefully` | `step_on` (BlockPart) | both | método de Part | baixa |
| `Entity.markHurt` | `general_entity_hurt` (EntityPart) | server | método de Part | baixa |
| `Entity.move` | `bounce_restitution` (BlockPart); `living_travel_moved`; `entity_move` | both | método de Part | baixa |
| `Entity.moveRelative` | `living_travel` | both | citação | baixa |
| `Entity.onSyncedDataUpdated` | `entity_size` | both | citação | baixa |
| `Entity.playSound` | `play_level_sound_at_position` | both | citação | baixa |
| `Entity.position` | `rider_position` (EntityPart) | both | método de Part | baixa |
| `Entity.positionRider` | `rider_position` (EntityPart) | both | substitui (primeiro Some vence) | media |
| `Entity.refreshDimensions` | `entity_size` | both | citação | baixa |
| `Entity.setDeltaMovement` | `living_travel` | both | citação | baixa |
| `Entity.setPosRaw` | `entity_entering_section` | both | citação | baixa |
| `Entity.startRiding` | `entity_mount` | server | citação | baixa |
| `Entity.teleportCrossDimension` | `entity_constructing` | both | citação | baixa |
| `Entity.thunderHit` | `entity_struck_by_lightning` | server | citação | baixa |
| `Entity.tick` | `general_entity_tick` (EntityPart) | server | escuta | media |
| `Entity.turn` | `player_turn`; `calculate_player_turn` | client | escuta | media, baixa |
| `EntityBlock.newBlockEntity` | `block_entity` (BlockEntityPart); `stateful_block_entity` (BlockEntityPart) | both | substitui (primeiro Some vence) | media |
| `EntityCallbacks.onTrackingEnd` | `entity_leave_level` | both | citação | baixa |
| `EntityModel.setupAnim` | `living_model_posed` | client | escuta | media |
| `Equippable.canBeEquippedBy` | `can_equip` (ItemPart) | both | método de Part | baixa |
| `EventHooks.canEntityGrief` | `entity_mob_griefing` | server | citação | baixa |
| `EventHooks.finalizeMobSpawnSpawner` | `finalize_spawn` | server | citação | baixa |
| `EventHooks.getMaxSpawnClusterSize` | `spawn_cluster_size` (EntityPart) | server | método de Part | baixa |
| `EventHooks.onItemExpire` | `item_expire` | server | citação | baixa |
| `ExperienceOrb.canMerge` | `experience_orb_can_merge` | server | escuta | media |
| `ExperienceOrb.followNearbyPlayer` | `xp_orb_targeting` | server | citação | baixa |
| `ExperienceOrb.playerTouch` | `pickup_xp` | server | citação | baixa |
| `ExperienceOrb.repairPlayerItems` | `xp_repair_ratio` (ItemPart) | server | método de Part | baixa |
| `ExperienceOrb.tryMergeToExisting` | `experience_orb_merge` | server | cancelável (Flow::Cancel) | media |
| `ExplosionDamageCalculator.getBlockExplosionResistance` | `explosion_resistance` (BlockPart) | server | método de Part | baixa |
| `Fallable.onLand` | `falling_tick` (BlockPart) | server | método de Part | baixa |
| `FarmlandBlock.fallOn` | `farmland_trample` | server | citação | baixa |
| `FarmlandBlock.randomTick` | `can_be_hydrated` (BlockPart) | server | método de Part | baixa |
| `FenceBlock.connectsTo` | `connects_to` (BlockPart) | server | coleta (cada mod adiciona) | media |
| `FenceGateBlock.isWall` | `fence_gate_in_wall` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `FinalizeSpawnEvent.getSpawner` | `finalize_spawn` | server | citação | baixa |
| `FireBlock.tick` | `is_fire_source` (BlockPart); `block_spread` | server | método de Part | baixa |
| `FishingHook.catchingFish` | `player_fish` | server | citação | baixa |
| `FishingHook.retrieve` | `item_fished`; `player_fish` | server | citação | baixa |
| `FishingHook.tick` | `fishing_medium` | both | citação | baixa |
| `FishingRodItem.use` | `player_fish` | server | citação | baixa |
| `FlowingFluid.canPassThrough` | `fluid_passage` | server | citação | baixa |
| `FlowingFluid.getFlow` | `fluid_flow` | both | escuta | media |
| `FlowingFluid.getNewLiquid` | `create_fluid_source` | server | citação | baixa |
| `FlowingFluid.spreadTo` | `block_spread` | server | citação | baixa |
| `FlowingFluid.tick` | `fluid_tick` | server | citação | baixa |
| `FluidUtil.getFirstStackContained` | `contained_fluid` (ItemPart) | client | método de Part | baixa |
| `FogRenderer.setupColor` | `compute_fog_color` | client | mixin-curado | media |
| `FogRenderer.setupFog` | `render_fog` | client | mixin-curado | media |
| `Fox.FoxBreedGoal.breed` | `baby_entity_spawn` | server | citação | baixa |
| `FramerateLimitTracker.getFramerateLimit` | `framerate_limit` | client | escuta | media |
| `FurnaceResultSlot.checkTakeAchievements` | `item_smelted` | both | citação | baixa |
| `GameEvent.Context.affectedState` | `vanilla_game_event` | server | citação | baixa |
| `GameRenderer.bobHurt` | `render_view_transform` | client | citação | baixa |
| `GameRenderer.getFov` | `compute_fov` | client | mixin-curado | media |
| `GameRules.set` | `game_rule_changed` | server | citação | baixa |
| `GhostSlots.setSlot` | `recipe_book_ghost` (MenuPart) | client | método de Part | baixa |
| `GoalSelector.addGoal` | `register_goals` (EntityPart) | server | método de Part | baixa |
| `GrindstoneMenu.createResult` | `grindstone_place` | server | citação | baixa |
| `GrindstoneMenu.java` | `grindstone_take` | server | citação | baixa |
| `GrindstoneMenu.mergeItems` | `can_grindstone_repair` (ItemPart) | both | método de Part | baixa |
| `Gui.render` | `render_gui_pre` | client | mixin-curado | media |
| `Gui.renderChat` | `customize_chat_overlay` | client | citação | baixa |
| `Gui.setScreen` | `screen_opening` | client | citação | baixa |
| `GuiEventListener.preeditUpdated` | `screen_preedit_pre` | client | citação | baixa |
| `GuiGraphicsExtractor.componentHoverEffect` | `component_hover` | client | cancelável (Flow::Cancel) | media |
| `GuiGraphicsExtractor.itemBar` | `item_bar` (ItemPart) | client | método de Part | media |
| `GuiGraphicsExtractor.itemDecorations` | `item_bar` (ItemPart) | client | método de Part | baixa |
| `HangingEntityItem.useOn` | `hanging_place` | server | cancelável (Flow::Cancel) | media |
| `HopperBlockEntity.canTakeItemFromContainer` | `can_take_item_through_face` (BlockEntityPart) | server | método de Part | baixa |
| `Hud.HeartType.forPlayer` | `player_heart_type` | client | citação | baixa |
| `Hud.extractItemHotbar` | `hotbar_attack_indicator_progress` | client | citação | baixa |
| `Hud.extractSelectedItemName` | `highlight_tip` (ItemPart) | client | método de Part | baixa |
| `HumanoidModel.setupAnim` | `humanoid_setup_anim` | client | escuta | media |
| `IBaseRailBlockExtension.canMakeSlopes` | `rail_can_make_slopes` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBaseRailBlockExtension.getRailDirection` | `rail_direction` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBaseRailBlockExtension.isFlexibleRail` | `rail_flexible` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBaseRailBlockExtension.isValidRailShape` | `rail_valid_shape` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBaseRailExtension.onMinecartPass` | `minecart_pass` (BlockPart) | server | método de Part | baixa |
| `IBlockEntityExtension.handleUpdateTag` | `block_entity_update_tag` (BlockEntityPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockEntityExtension.onChunkUnloaded` | `on_chunk_unloaded` (BlockEntityPart) | both | escuta | oficial |
| `IBlockEntityExtension.onDataPacket` | `block_entity_data_received` (BlockEntityPart) | client | método de Part | baixa |
| `IBlockEntityExtension.onLoad` | `block_entity_on_load` (BlockEntityPart) | both | escuta | oficial |
| `IBlockEntityRendererExtension.getRenderBoundingBox` | `block_entity_render_bounding_box` (BlockEntityPart) | client | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.canBeConnectedTo` | `can_be_connected_to` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.canBeHydrated` | `can_be_hydrated` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.canDropFromExplosion` | `can_drop_from_explosion` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.canEntityDestroy` | `can_entity_destroy` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.canHarvestBlock` | `can_harvest_block` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.canStickTo` | `can_stick_to` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.canSustainPlant` | `can_sustain_plant` (BlockPart); `may_place_on` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getAdjacentBlockPathType` | `adjacent_block_path_type` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getBeaconColorMultiplier` | `beacon_color_multiplier` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getBlockPathType` | `block_path_type` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getBounceRestitution` | `bounce_restitution` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getCloneItemStack` | `clone_item_stack` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getEnchantPowerBonus` | `enchant_power_bonus` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getExpDrop` | `exp_drop` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getExplosionResistance` | `explosion_resistance` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getFireSpreadSpeed` | `fire_odds` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getFlammability` | `fire_odds` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getFriction` | `friction` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.getLightEmission` | `light_emission` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getMapColor` | `map_color` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getPistonPushReaction` | `piston_push_reaction` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.getRelocability` | `piston_carries_block_entity` (BlockPart) | both | método de Part | baixa |
| `IBlockExtension.getRespawnPosition` | `respawn_position` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getSoundType` | `sound_type` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.getStateAtViewpoint` | `state_at_viewpoint` (BlockPart) | client | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.getToolModifiedState` | `tool_modified_state` (BlockPart) | both | cancelável (Flow::Cancel) | oficial |
| `IBlockExtension.getWeakChanges` | `weak_changes` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.ignitedByLava` | `ignited_by_lava` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.isFertile` | `is_fertile` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.isFireSource` | `is_fire_source` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.isFlammable` | `fire_odds` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.isLadder` | `is_ladder` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.isScaffolding` | `is_scaffolding` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.isSlimeBlock` | `is_slime_block` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.isStickyBlock` | `is_sticky_block` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.makesOpenTrapdoorAboveClimbable` | `makes_open_trapdoor_above_climbable` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.onBlockExploded` | `on_block_exploded` (BlockPart) | server | escuta | oficial |
| `IBlockExtension.onBlockStateChange` | `on_block_state_change` (BlockPart) | both | escuta | oficial |
| `IBlockExtension.onCaughtFire` | `on_caught_fire` (BlockPart) | server | escuta | oficial |
| `IBlockExtension.onDestroyedByPlayer` | `on_destroyed_by_player` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.onDestroyedByPushReaction` | `on_destroyed_by_push_reaction` (BlockPart) | server | escuta | oficial |
| `IBlockExtension.onNeighborChange` | `on_neighbor_change` (BlockPart) | server | escuta | oficial |
| `IBlockExtension.onTreeGrow` | `on_tree_grow` (BlockPart) | server | substitui (primeiro Some vence) | oficial |
| `IBlockExtension.rotate` | `rotate` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.shouldCheckWeakPower` | `should_check_weak_power` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.shouldDisplayFluidOverlay` | `should_display_fluid_overlay` (BlockPart) | client | coleta (cada mod adiciona) | oficial |
| `IBlockExtension.shouldHideAdjacentFluidFace` | `should_hide_adjacent_fluid_face` (BlockPart) | client | coleta (cada mod adiciona) | oficial |
| `IBlockStateExtension.getBeaconColorMultiplier` | `beacon_color_multiplier` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockStateExtension.getEnchantPowerBonus` | `enchant_power_bonus` (BlockPart) | both | coleta (cada mod adiciona) | oficial |
| `IBlockStateExtension.getLightEmission` | `light_emission` (BlockPart) | both | substitui (primeiro Some vence) | oficial |
| `IBlockStateExtension.getRespawnPosition` | `respawn_position` (BlockPart) | server | coleta (cada mod adiciona) | oficial |
| `IBlockStateExtension.getStateAtViewpoint` | `state_at_viewpoint` (BlockPart) | client | coleta (cada mod adiciona) | oficial |
| `IClientBlockExtensions.addDestroyEffects` | `add_destroy_effects` (BlockPart) | client | cancelável (Flow::Cancel) | oficial |
| `IClientBlockExtensions.addHitEffects` | `add_hit_effects` (BlockPart) | client | cancelável (Flow::Cancel) | oficial |
| `IClientBlockExtensions.playBreakSound` | `play_break_sound` (BlockPart) | client | cancelável (Flow::Cancel) | oficial |
| `IClientBlockExtensions.playHitSound` | `play_hit_sound` (BlockPart) | client | cancelável (Flow::Cancel) | oficial |
| `IClientItemExtensions.getArmPose` | `get_arm_pose` | client | substitui (primeiro Some vence) | oficial |
| `IDispensibleContainerItemExtension.emptyContents` | `empty_contents` (ItemPart) | server | substitui (primeiro Some vence) | oficial |
| `IEntityExtension.canRiderInteract` | `can_rider_interact` (EntityPart) | client | coleta (cada mod adiciona) | oficial |
| `IEntityExtension.canStartSwimming` | `can_start_swimming` | both | substitui (primeiro Some vence) | oficial |
| `IEntityExtension.getBlockBounciness` | `bounce_restitution` (BlockPart) | both | método de Part | baixa |
| `IFallableExtension.fallingTick` | `falling_tick` (BlockPart) | server | escuta | oficial |
| `IGuiContainerHandler.getGuiExtraAreas` | `screen_exclusion_areas` | client | citação | baixa |
| `IItemDecorator.render` | `item_decorations` (ItemPart) | client | escuta | oficial |
| `IItemExtension.applyEnchantments` | `apply_enchantments` (ItemPart) | server | escuta | oficial |
| `IItemExtension.canContinueUsing` | `can_continue_using` (ItemPart) | both | escuta | oficial |
| `IItemExtension.canEquip` | `can_equip` (ItemPart) | both | escuta | oficial |
| `IItemExtension.canFitInsideContainerItems` | `can_fit_inside_container_items` (ItemPart) | both | escuta | oficial |
| `IItemExtension.canGrindstoneRepair` | `can_grindstone_repair` (ItemPart) | both | escuta | oficial |
| `IItemExtension.canPerformAction` | `can_perform_action` (ItemPart) | both | escuta | oficial |
| `IItemExtension.damageItem` | `damage_item` (ItemPart) | server | cancelável (Flow::Cancel) | oficial |
| `IItemExtension.getCraftingRemainder` | `crafting_remainder` (ItemPart) | server | escuta | oficial |
| `IItemExtension.getCreatorModId` | `creator_mod_id` (ItemPart) | both | coleta (cada mod adiciona) | oficial |
| `IItemExtension.getHighlightTip` | `highlight_tip` (ItemPart) | client | escuta | oficial |
| `IItemExtension.getXpRepairRatio` | `xp_repair_ratio` (ItemPart) | server | escuta | oficial |
| `IItemExtension.isCombineRepairable` | `is_combine_repairable` (ItemPart) | both | escuta | oficial |
| `IItemExtension.isGazeDisguise` | `gaze_disguise` | server | escuta | oficial |
| `IItemExtension.isNotReplaceableByPickAction` | `is_not_replaceable_by_pick_action` (ItemPart) | server | escuta | oficial |
| `IItemExtension.isPiglinCurrency` | `is_piglin_currency` (ItemPart) | both | escuta | oficial |
| `IItemExtension.isPrimaryItemFor` | `is_primary_item_for` (ItemPart) | server | escuta | oficial |
| `IItemExtension.makesPiglinsNeutral` | `makes_piglins_neutral` (ItemPart) | server | escuta | oficial |
| `IItemExtension.onDestroyed` | `item_destroyed` (ItemPart) | server | coleta (cada mod adiciona) | oficial |
| `IItemExtension.onDroppedByPlayer` | `on_dropped_by_player` (ItemPart) | server | cancelável (Flow::Cancel) | oficial |
| `IItemExtension.onEntityItemUpdate` | `on_entity_item_update` (ItemPart) | server | cancelável (Flow::Cancel) | oficial |
| `IItemExtension.onEntitySwing` | `on_entity_swing` (ItemPart) | both | cancelável (Flow::Cancel) | oficial |
| `IItemExtension.onItemUseFirst` | `on_item_use_first` (ItemPart) | both | substitui (primeiro Some vence) | oficial |
| `IItemExtension.onLeftClickEntity` | `on_left_click_entity` (ItemPart) | server | cancelável (Flow::Cancel) | oficial |
| `IItemExtension.onStopUsing` | `on_stop_using` (ItemPart) | both | escuta | oficial |
| `IItemExtension.shouldCauseBlockBreakReset` | `should_cause_block_break_reset` (ItemPart) | client | escuta | oficial |
| `IItemExtension.shouldCauseReequipAnimation` | `should_cause_reequip_animation` (ItemPart) | client | escuta | oficial |
| `IItemExtension.supportsEnchantment` | `supports_enchantment` (ItemPart) | both | substitui (primeiro Some vence) | oficial |
| `IPlayerExtension.openMenu` | `menu_extra_data` | server | substitui (primeiro Some vence) | oficial |
| `IShearable.isShearable` | `is_shearable` (EntityPart) | both | substitui (primeiro Some vence) | oficial |
| `IShearable.onSheared` | `on_sheared` (EntityPart) | both | coleta (cada mod adiciona) | oficial |
| `IShearable.spawnShearedDrop` | `on_sheared` (EntityPart) | both | método de Part | baixa |
| `InsideBlockEffectApplier.StepBasedCollector.applyAndClear` | `entity_inside` (BlockPart) | server | método de Part | baixa |
| `IntegratedServer.initServer` | `server_starting` | server | citação | baixa |
| `Inventory.add` | `item_picked_up_post` | server | citação | baixa |
| `Inventory.getSuitableHotbarSlot` | `is_not_replaceable_by_pick_action` (ItemPart) | server | método de Part | baixa |
| `Inventory.tick` | `inventory_tick` (ItemPart) | server | método de Part | baixa |
| `IronBarsBlock.attachsTo` | `connects_to` (BlockPart) | server | método de Part | baixa |
| `Item.appendHoverText` | `tooltip` (ItemPart); `item_tooltip` | client | método de Part | baixa |
| `Item.canFitInsideContainerItems` | `can_fit_inside_container_items` (ItemPart) | both | método de Part | media |
| `Item.getName` | `item_name` (ItemPart) | both | coleta (cada mod adiciona) | oficial |
| `Item.getTooltipImage` | `tooltip_image` (ItemPart) | client | substitui (primeiro Some vence) | media |
| `Item.getUseAnimation` | `use_animation` (ItemPart) | both | escuta | media |
| `Item.getUseDuration` | `use_duration` (ItemPart) | both | escuta | media |
| `Item.hurtEnemy` | `hurt_enemy` (ItemPart) | server | escuta | media |
| `Item.inventoryTick` | `inventory_tick` (ItemPart) | server | escuta | media |
| `Item.isBarVisible` | `item_bar` (ItemPart) | client | escuta | media |
| `Item.onUseTick` | `on_use_tick` (ItemPart) | both | método de Part | media |
| `Item.overrideOtherStackedOnMe` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `Item.overrideStackedOnOther` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `Item.releaseUsing` | `release_using` (ItemPart) | both | método de Part | media |
| `Item.use` | `use_duration` (ItemPart); `use_item` (ItemPart); `right_click_block`; `right_click_item` | both | método de Part | baixa |
| `Item.useOn` | `right_click_block` | both | citação | baixa |
| `ItemEntity.hurtServer` | `item_destroyed` (ItemPart) | server | método de Part | baixa |
| `ItemEntity.playerTouch` | `item_picked_up`; `item_picked_up_post` | server | citação | baixa |
| `ItemEntity.tick` | `on_entity_item_update` (ItemPart); `item_expire` | server | método de Part | baixa |
| `ItemInHandLayer.submitArmWithItem` | `held_item_tint` (ItemPart) | client | substitui (primeiro Some vence) | media |
| `ItemInHandRenderer.renderArmWithItem` | `render_hand` | client | mixin-curado | media |
| `ItemInHandRenderer.renderHandsWithItems` | `render_hand` | client | mixin-curado | media |
| `ItemInHandRenderer.renderPlayerArm` | `render_arm` | client | mixin-curado | media |
| `ItemStack.addAttributeTooltips` | `gather_skipped_attribute_tooltips`; `add_attribute_tooltips` | client | citação | baixa |
| `ItemStack.enchant` | `apply_enchantments` (ItemPart) | server | método de Part | baixa |
| `ItemStack.getAllEnchantments` | `get_enchantment_level` | both | citação | baixa |
| `ItemStack.getAttributeModifiers` | `item_attribute_modifier` | both | citação | baixa |
| `ItemStack.getEnchantmentLevel` | `get_enchantment_level` | both | citação | baixa |
| `ItemStack.getHoverName` | `item_name` (ItemPart) | both | método de Part | baixa |
| `ItemStack.getTooltipLines` | `render_tooltip_gather_components`; `item_tooltip` | client | citação | baixa |
| `ItemStack.hurtAndBreak` | `damage_item` (ItemPart) | server | método de Part | baixa |
| `ItemStack.interactLivingEntity` | `item_interact_mob` (ItemPart) | both | método de Part | baixa |
| `ItemStack.isDamageableItem` | `can_grindstone_repair` (ItemPart) | both | método de Part | baixa |
| `ItemStack.matches` | `item_attribute_modifier` | both | citação | baixa |
| `ItemStack.onDestroyed` | `item_destroyed` (ItemPart) | server | método de Part | baixa |
| `ItemStack.onUseTick` | `on_use_tick` (ItemPart) | both | método de Part | media |
| `ItemStack.releaseUsing` | `release_using` (ItemPart) | both | método de Part | media |
| `ItemStack.useOn` | `use_on` (ItemPart) | - | método de Part | media |
| `ItemUtils.onContainerDestroyed` | `item_destroyed` (ItemPart) | server | método de Part | baixa |
| `KeyboardHandler.charTyped` | `screen_char_typed_pre` | client | citação | baixa |
| `KeyboardHandler.keyPress` | `input_key`; `key_mapping_pre` | client | mixin-curado | media |
| `LavaFluid.isFlammable` | `ignited_by_lava` (BlockPart) | server | método de Part | baixa |
| `LeadItem.useOn` | `hanging_place` | server | citação | baixa |
| `Level.gameEvent` | `vanilla_game_event` | server | citação | baixa |
| `Level.mayInteract` | `fill_bucket` | server | citação | baixa |
| `Level.playSeededSound` | `play_level_sound_at_entity`; `play_level_sound_at_position` | both | citação | baixa |
| `Level.removeBlock` | `remove_block` (BlockPart); `player_destroyed_block` | server | substitui (primeiro Some vence) | media, baixa |
| `Level.setBlock` | `analog_output` (BlockPart); `neighbor_changed` (BlockPart); `on_block_state_change` (BlockPart); `client_block_changed`; `block_changed` | server | método de Part | baixa |
| `LevelChunk.BoundTickingBlockEntity.tick` | `block_entity_tick` (BlockEntityPart) | server | método de Part | baixa |
| `LevelChunk.setBlockState` | `block_entity` (BlockEntityPart); `on_place` (BlockPart) | both | método de Part | baixa |
| `LevelExtractor.extractBlockDestroyAnimation` | `break_progress_positions` (BlockPart) | client | método de Part | baixa |
| `LevelLightEngine.checkBlock` | `light_emission` (BlockPart) | both | método de Part | baixa |
| `LevelReader.getHeightmapPos` | `dragon_fight_won` | server | citação | baixa |
| `LevelRenderer.addSkyPass` | `render_level_stage` | client | citação | baixa |
| `LevelRenderer.destroyBlockProgress` | `break_progress_positions` (BlockPart) | client | coleta (cada mod adiciona) | media |
| `LevelRenderer.prepareTranslucents` | `prepare_render_buffers` | client | citação | baixa |
| `LevelRenderer.renderLevel` | `render_level_stage` | client | mixin-curado | media |
| `LevelRenderer.submitFeatures` | `submit_custom_geometry` | client | citação | baixa |
| `LevelTickEvent.hasTime` | `level_tick_post`; `level_tick_pre` | both | citação | baixa |
| `LiquidBlockContainer.canPlaceLiquid` | `can_place_liquid` (BlockPart) | both | substitui (primeiro Some vence) | media |
| `LiquidBlockContainer.placeLiquid` | `place_liquid` (BlockPart) | server | substitui (primeiro Some vence) | media |
| `LivingEntity.actuallyHurt` | `living_damage_pre` | server | citação | baixa |
| `LivingEntity.addEffect` | `on_effect_added` (MobEffectPart); `mob_effect_added` | server | método de Part | baixa |
| `LivingEntity.applyItemBlocking` | `living_shield_block` | server | citação | baixa |
| `LivingEntity.baseTick` | `living_breathe`; `living_drown` | server | citação | baixa |
| `LivingEntity.canBeAffected` | `mob_effect_applicable` | server | citação | baixa |
| `LivingEntity.causeFallDamage` | `living_fall` | both | mixin-curado | media |
| `LivingEntity.checkTotemDeathProtection` | `living_death_protection`; `living_use_totem` | server | coleta (cada mod adiciona) | media, baixa |
| `LivingEntity.collectEquipmentChanges` | `living_equipment_change` | server | citação | baixa |
| `LivingEntity.completeUsingItem` | `living_entity_use_item_finish` | both | citação | baixa |
| `LivingEntity.detectEquipmentUpdates` | `living_equipment_change` | server | citação | baixa |
| `LivingEntity.die` | `living_death`; `living_death_post` | server | citação | baixa |
| `LivingEntity.doHurtEquipment` | `armor_hurt` | server | citação | baixa |
| `LivingEntity.dropAllDeathLoot` | `living_drops` | server | citação | baixa |
| `LivingEntity.getFlyingSpeed` | `living_flying_speed` | both | escuta | media |
| `LivingEntity.getJumpPower` | `living_jump_power` | both | escuta | media |
| `LivingEntity.getProjectile` | `living_get_projectile` | both | citação | baixa |
| `LivingEntity.getSpeed` | `living_speed` | both | escuta | media |
| `LivingEntity.getVisibilityPercent` | `living_visibility` | server | citação | baixa |
| `LivingEntity.handleOnClimbable` | `is_scaffolding` (BlockPart) | both | método de Part | baixa |
| `LivingEntity.heal` | `living_heal` | both | citação | baixa |
| `LivingEntity.hurt` | `living_incoming_damage` | server | mixin-curado | media |
| `LivingEntity.hurtServer` | `living_incoming_damage` | server | citação | baixa |
| `LivingEntity.isEquippableInSlot` | `can_equip` (ItemPart) | both | método de Part | baixa |
| `LivingEntity.jumpFromGround` | `living_jump` | both | mixin-curado | media |
| `LivingEntity.knockback` | `living_knockback` | server | citação | baixa |
| `LivingEntity.makeBrain` | `register_behaviors` (EntityPart) | server | escuta | media |
| `LivingEntity.onClimbable` | `is_ladder` (BlockPart); `makes_open_trapdoor_above_climbable` (BlockPart) | both | método de Part | baixa |
| `LivingEntity.releaseUsingItem` | `living_entity_use_item_stop` | both | citação | baixa |
| `LivingEntity.removeEffect` | `mob_effect_remove` | server | citação | baixa |
| `LivingEntity.startUsingItem` | `living_entity_use_item_start` | both | citação | baixa |
| `LivingEntity.stopUsingItem` | `on_stop_using` (ItemPart) | both | método de Part | baixa |
| `LivingEntity.swing` | `on_entity_swing` (ItemPart) | both | método de Part | baixa |
| `LivingEntity.tickEffects` | `mob_effect_expired` | server | citação | baixa |
| `LivingEntity.travel` | `living_travel`; `living_travel_moved` | both | citação | baixa |
| `LivingEntity.updateSynchronizedMobEffectParticles` | `effect_particle_modification` | server | citação | baixa |
| `LivingEntity.updatingUsingItem` | `can_continue_using` (ItemPart) | both | método de Part | baixa |
| `LivingEntityRenderer.render` | `render_living_pre` | client | mixin-curado | media |
| `LivingHealEvent.getEntity` | `living_heal` | both | citação | baixa |
| `LocalPlayer.onGameModeChanged` | `client_player_change_game_type` | client | citação | baixa |
| `LocalPlayer.playSound` | `play_level_sound_at_entity` | both | citação | baixa |
| `MapItem.update` | `map_color` (BlockPart) | server | método de Part | baixa |
| `Minecraft.disconnect` | `client_player_logging_out` | client | citação | baixa |
| `Minecraft.getSituationalMusic` | `music` | client | citação | baixa |
| `Minecraft.getTickTargetMillis` | `tick_target_millis` | client | escuta | media |
| `Minecraft.handleKeybinds` | `camera_type_cycle`; `interaction_key_mapping_triggered`; `key_mapping_pre` | client | citação | baixa, media |
| `Minecraft.pick` | `client_pick` | client | coleta (cada mod adiciona) | media |
| `Minecraft.setLevel` | `client_level_unload` | client | citação | baixa |
| `Minecraft.setScreen` | `screen_opening` | client | mixin-curado | media |
| `Minecraft.startAttack` | `interaction_key_mapping_triggered`; `key_mapping_pre` | client | mixin-curado | media |
| `Minecraft.startUseItem` | `interaction_key_mapping_triggered`; `key_mapping_pre` | client | mixin-curado | media |
| `Minecraft.tick` | `client_tick_pre`; `client_tick_post` | client | mixin-curado | media |
| `MinecraftServer.createLevels` | `level_load` | server | citação | baixa |
| `MinecraftServer.loadLevel` | `server_about_to_start` | server | citação | baixa |
| `MinecraftServer.onTickRateChanged` | `server_tick_rate_changed` | server | escuta | media |
| `MinecraftServer.runServer` | `server_stopping` | server | citação | baixa |
| `MinecraftServer.setDifficulty` | `difficulty_changed` | server | citação | baixa |
| `MinecraftServer.stopServer` | `level_unload` | server | citação | baixa |
| `Mob.checkDespawn` | `mob_despawn` | server | citação | baixa |
| `Mob.convertTo` | `living_conversion_pre` | server | citação | baixa |
| `Mob.dropCustomDeathLoot` | `get_equipment_drop_chance` | server | citação | baixa |
| `Mob.equipItemIfPossible` | `can_equip` (ItemPart) | both | método de Part | baixa |
| `Mob.finalizeSpawn` | `finalize_spawn` | server | citação | baixa |
| `Mob.getMaxSpawnClusterSize` | `spawn_cluster_size` (EntityPart) | server | método de Part | baixa |
| `Mob.registerGoals` | `register_goals` (EntityPart) | server | escuta | media |
| `MobEffect.applyEffectTick` | `apply_effect_tick` (MobEffectPart) | server | escuta | media |
| `MobEffect.onEffectAdded` | `on_effect_added` (MobEffectPart) | server | escuta | media |
| `MobEffect.shouldApplyEffectTickThisTick` | `should_apply_effect_tick_this_tick` (MobEffectPart) | server | escuta | media |
| `MobSplitEvent.getChildren` | `mob_split` | server | citação | baixa |
| `MouseHandler.handleAccumulatedMovement` | `screen_mouse_moved_pre` | client | citação | baixa |
| `MouseHandler.onDrop` | `screen_files_dropped` | client | citação | baixa |
| `MouseHandler.onPress` | `mouse_button_pre` | client | mixin-curado | media |
| `MouseHandler.onScroll` | `mouse_scrolling` | client | mixin-curado | media |
| `MouseHandler.turnPlayer` | `calculate_player_turn` | client | citação | baixa |
| `MoverType.isServerAndClientSimulated` | `entity_move` | both | citação | baixa |
| `Mth.lerp` | `compute_fov_modifier` | client | citação | baixa |
| `MultiPlayerGameMode.destroyBlock` | `player_destroyed_block` | both | citação | baixa |
| `NaturalSpawner.mobsAt` | `potential_spawns` | server | citação | baixa |
| `NaturalSpawner.spawnCategoryForPosition` | `spawn_cluster_size` (EntityPart) | server | método de Part | baixa |
| `NeoForgeEventHandler.builtinMobSpawnBlocker` | `finalize_spawn` | server | citação | baixa |
| `NoteBlock.playNote` | `note_block_play` | server | citação | baixa |
| `Options.setCameraType` | `camera_type_cycle` | client | citação | baixa |
| `PersistentEntitySectionManager.addEntity` | `entity_join_level` | server | citação | baixa |
| `PiglinAi.isBarterCurrency` | `is_piglin_currency` (ItemPart) | both | método de Part | baixa |
| `PiglinAi.isWearingSafeArmor` | `makes_piglins_neutral` (ItemPart) | server | método de Part | baixa |
| `PistonBaseBlock.isPushable` | `piston_carries_block_entity` (BlockPart) | both | método de Part | baixa |
| `PistonBaseBlock.moveBlocks` | `on_destroyed_by_push_reaction` (BlockPart); `piston_post`; `piston_pre` | server | método de Part | baixa |
| `PlaneDirectionalPlaceContext.getRotation` | `placement_context` (ItemPart) | both | método de Part | baixa |
| `Player.attack` | `on_left_click_entity` (ItemPart); `attack_entity`; `critical_hit` | server | método de Part | baixa |
| `Player.canEat` | `can_eat` | both | substitui (primeiro Some vence) | media |
| `Player.causeFallDamage` | `player_flyable_fall` | server | citação | baixa |
| `Player.drop` | `item_toss` | server | citação | baixa |
| `Player.getAttackStrengthScale` | `hotbar_attack_indicator_progress` | client | citação | baixa |
| `Player.getDisplayName` | `player_name_format` | both | citação | baixa |
| `Player.giveExperienceLevels` | `player_xp_level_change` | server | citação | baixa |
| `Player.giveExperiencePoints` | `player_xp_change` | server | citação | baixa |
| `Player.hasCorrectToolForDrops` | `can_harvest_block` (BlockPart) | both | método de Part | baixa |
| `Player.interactOn` | `entity_interact` | both | citação | baixa |
| `Player.isStayingOnGroundSurface` | `player_stays_on_ground_surface` | both | escuta | media |
| `Player.isSweepAttack` | `sweep_attack` | both | citação | baixa |
| `Player.isWithinBlockInteractionRange` | `block_interaction_range` | server | escuta | media |
| `Player.maybeBackOffFromEdge` | `player_stays_on_ground_surface` | both | citação | baixa |
| `Player.remove` | `player_container_close` | server | citação | baixa |
| `Player.stopSleepInBed` | `player_bed_leave` | server | citação | baixa |
| `Player.tick` | `player_tick_pre`; `player_tick_post` | both | mixin-curado | media |
| `Player.travel` | `living_travel` | both | citação | baixa |
| `PlayerChunkSender.sendChunk` | `chunk_sent` | server | citação | baixa |
| `PlayerInteractEvent.RightClickItem.getHand` | `use_item` (ItemPart) | both | método de Part | baixa |
| `PlayerList.deop` | `permissions_changed` | server | citação | baixa |
| `PlayerList.loadPlayerData` | `player_load_from_file` | server | citação | baixa |
| `PlayerList.op` | `permissions_changed` | server | citação | baixa |
| `PlayerList.remove` | `player_container_close`; `player_logged_out` | server | citação | baixa |
| `PlayerList.respawn` | `player_respawned` | server | citação | baixa |
| `PlayerList.save` | `player_save_to_file` | server | citação | baixa |
| `PlayerRenderer.render` | `render_player_pre` | client | mixin-curado | media |
| `ProjectileUtil.getEntityHitResult` | `can_rider_interact` (EntityPart) | client | método de Part | baixa |
| `RecipeBookComponent.fillGhostRecipe` | `recipe_book_ghost` (MenuPart) | client | escuta | media |
| `RecipeBookComponent.updateScreenPosition` | `screen_room` | client | citação | baixa |
| `RecipeBookMenu.handlePlacement` | `recipe_book_place` (MenuPart) | server | escuta | media |
| `RepairItemRecipe.canCombine` | `is_combine_repairable` (ItemPart) | both | método de Part | baixa |
| `ResultSlot.onTake` | `item_crafted` | server | citação | baixa |
| `STORAGE.space_for` | `can_place_item` (BlockEntityPart) | server | método de Part | baixa |
| `Screen.charTyped` | `screen_char_typed_post`; `screen_char_typed_pre` | client | citação | baixa |
| `Screen.init` | `screen_init_post`; `screen_init_pre` | client | citação | baixa |
| `Screen.keyPressed` | `screen_key_pressed_post`; `screen_key_pressed_pre` | client | citação | baixa |
| `Screen.keyReleased` | `screen_key_released_post` | client | citação | baixa |
| `Screen.mouseClicked` | `screen_mouse_button_pressed_pre` | client | citação | baixa |
| `Screen.mouseDragged` | `screen_mouse_dragged_post`; `screen_mouse_moved_pre` | client | citação | baixa |
| `Screen.mouseMoved` | `screen_mouse_moved_pre` | client | citação | baixa |
| `Screen.mouseReleased` | `screen_mouse_button_released_pre` | client | citação | baixa |
| `Screen.mouseScrolled` | `screen_mouse_scrolled_post`; `screen_mouse_scrolled_pre` | client | citação | baixa |
| `Screen.onFilesDrop` | `screen_files_dropped` | client | citação | baixa |
| `Screen.rebuildWidgets` | `screen_init_post`; `screen_init_pre` | client | citação | baixa |
| `Screen.render` | `screen_render_post` | client | citação | baixa |
| `Screen.renderTransparentBackground` | `screen_transparent_background` | client | citação | baixa |
| `Screen.renderWithTooltips` | `screen_render_pre` | client | citação | baixa |
| `ScreenView.id` | `screen_render_post`; `screen_init_post`; `screen_init_pre`; `screen_opening` | client | citação | baixa |
| `ServerCommonPacketListenerImpl.handlePong` | `player_pong` | server | citação | baixa |
| `ServerEntity.addPairing` | `player_start_tracking` | server | citação | baixa |
| `ServerEntity.removePairing` | `player_stop_tracking` | server | citação | baixa |
| `ServerExplosion.explode` | `explosion_detonate`; `explosion_start` | server | citação | baixa |
| `ServerExplosion.hurtEntities` | `explosion_knockback` | server | citação | baixa |
| `ServerGamePacketListenerImpl.handleContainerClick` | `menu_clicked` (MenuPart) | server | método de Part | baixa |
| `ServerGamePacketListenerImpl.handleInteract` | `attack_entity` | server | citação | baixa |
| `ServerGamePacketListenerImpl.handlePickItemFromBlock` | `clone_item_stack` (BlockPart) | server | método de Part | baixa |
| `ServerGamePacketListenerImpl.handleSetCreativeModeSlot` | `creative_slot` | server | cancelável (Flow::Cancel) | media |
| `ServerGamePacketListenerImpl.updateSignText` | `sign_changed` | server | citação | baixa |
| `ServerLevel.announceSleepStatus` | `sleep_status_announce` | server | citação | baixa |
| `ServerLevel.emptyTime` | `dragon_fight_tick` | server | citação | baixa |
| `ServerLevel.explode` | `explosion_start` | server | citação | baixa |
| `ServerLevel.levelEvent` | `server_level_event` | server | cancelável (Flow::Cancel) | media |
| `ServerLevel.save` | `level_save` | server | citação | baixa |
| `ServerLevel.tick` | `dragon_fight_tick`; `sleep_finished_time`; `sleep_skip_night`; `sleepers_needed` | server | citação | baixa |
| `ServerLevel.tickBlock` | `tick_block` (BlockPart) | server | método de Part | media |
| `ServerLevel.tickChunk` | `random_tick` (BlockPart) | server | método de Part | baixa |
| `ServerLevel.tickNonPassenger` | `general_entity_tick` (EntityPart) | server | método de Part | baixa |
| `ServerLevel.updateNeighborsAt` | `neighbor_notify` | server | citação | baixa |
| `ServerLifecycleHooks.handleServerStopped` | `server_stopped` | server | citação | baixa |
| `ServerLoginPacketListenerImpl.finishLoginAndWaitForClient` | `player_login_profile` | server | citação | baixa |
| `ServerPlaceRecipe.placeRecipe` | `recipe_book_place` (MenuPart) | server | método de Part | baixa |
| `ServerPlayer.doCloseContainer` | `player_container_close` | server | citação | baixa |
| `ServerPlayer.doTick` | `living_equipment_change` | server | citação | baixa |
| `ServerPlayer.getTabListDisplayName` | `player_tab_list_name_format` | server | citação | baixa |
| `ServerPlayer.openMenu` | `container_opened`; `player_container_open` | server | citação | baixa |
| `ServerPlayer.restoreFrom` | `player_clone` | server | citação | baixa |
| `ServerPlayer.setCamera` | `player_start_spectating_entity` | server | citação | baixa |
| `ServerPlayer.setExperienceLevels` | `player_level_change` | server | citação | baixa |
| `ServerPlayer.setRespawnPosition` | `player_set_spawn` | server | citação | baixa |
| `ServerPlayer.startSleepInBed` | `can_player_sleep` | server | citação | baixa |
| `ServerPlayer.tick` | `entity_tick_pre` | both | citação | baixa |
| `ServerPlayerGameMode.destroyBlock` | `on_destroyed_by_player` (BlockPart); `break_block`; `player_destroyed_block` | server | método de Part | baixa |
| `ServerPlayerGameMode.handleBlockBreakAction` | `left_click_block` | server | citação | baixa |
| `ServerTickEvent.hasTime` | `server_tick` | server | citação | baixa |
| `ShearsItem.interactLivingEntity` | `is_shearable` (EntityPart); `on_sheared` (EntityPart) | both | método de Part | baixa |
| `ShulkerBoxSlot.mayPlace` | `can_fit_inside_container_items` (ItemPart) | both | método de Part | baixa |
| `SleepStatus.areEnoughSleeping` | `sleep_skip_night` | server | citação | baixa |
| `SleepStatus.sleepersNeeded` | `sleepers_needed`; `sleep_status_announce` | server | escuta | media, baixa |
| `Slot.getMaxStackSize` | `menu_slot_rules` (MenuPart) | both | método de Part | baixa |
| `Slot.mayPickup` | `can_take_item_through_face` (BlockEntityPart); `menu_slot_rules` (MenuPart) | server | método de Part | baixa |
| `Slot.mayPlace` | `menu_slot_rules` (MenuPart); `can_place_item` (BlockEntityPart) | both | escuta | media, baixa |
| `Slot.onTake` | `menu_slot_take` (MenuPart) | server | método de Part | baixa |
| `Slot.safeTake` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `Slot.set` | `item_stacked_on_other` (ItemPart) | both | método de Part | baixa |
| `SmithingMenu.onTake` | `player_item_smithed` | server | citação | baixa |
| `SoundEngine.calculateVolume` | `play_sound` | client | citação | baixa |
| `SoundEngine.play` | `play_sound` | client | citação | baixa |
| `SpawnPlacementCheck.getRandom` | `mob_spawn_placement_check` | server | citação | baixa |
| `SpawnPlacements.checkSpawnRules` | `mob_spawn_placement_check` | server | citação | baixa |
| `SpreadPlayersCommand.setPlayerPositions` | `spread_players_teleport` | server | citação | baixa |
| `StateFacts.map_color` | `map_color` (BlockPart) | server | método de Part | media |
| `StemBlock.performBonemeal` | `random_tick` (BlockPart) | server | método de Part | baixa |
| `StructureTemplate.placeInWorld` | `mirror` (BlockPart) | server | método de Part | baixa |
| `SulfurCube.knockback` | `living_knockback` | server | citação | baixa |
| `TamableAnimal.die` | `living_death_message` | server | coleta (cada mod adiciona) | media |
| `TeleportCommand.performTeleport` | `teleport_command` | server | citação | baixa |
| `TeleportRandomlyConsumeEffect.apply` | `item_consumption_teleport` | server | citação | baixa |
| `ThrownEnderpearl.onHit` | `ender_pearl_teleport` | server | citação | baixa |
| `TntBlock.wasExploded` | `can_drop_from_explosion` (BlockPart) | server | método de Part | baixa |
| `TrialSpawner.spawnMob` | `finalize_spawn` | server | citação | baixa |
| `TrunkPlacer.placeBelowTrunkBlock` | `on_tree_grow` (BlockPart) | server | método de Part | baixa |
| `Utf8String.read` | `player_handshake` | server | citação | baixa |
| `VegetationBlock.mayPlaceOn` | `may_place_on` (BlockPart) | both | método de Part | media |
| `WallBlock.connectsTo` | `connects_to` (BlockPart) | server | método de Part | media |
| `WitherBoss.canDestroy` | `can_entity_destroy` (BlockPart) | server | método de Part | baixa |
| `WorldlyContainer.canTakeItemThroughFace` | `can_take_item_through_face` (BlockEntityPart) | server | substitui (primeiro Some vence) | media |

## Hooks sem contraparte NeoForge (160)

Existem só no Starling (ou o NeoForge não tem evento para eles).

`anvil_damaged`, `arm_pose_transform`, `beacon_state_change`, `bell_ring`, `biome_colors`, `block_break_progress_update`, `block_burn`, `block_cook`, `block_damage_abort`, `block_dispense_armor`, `block_fade`, `block_failed_dispense`, `block_form`, `block_ignite`, `block_lock_check`, `block_receive_game`, `block_render_visibility`, `block_shear_entity`, `brewing_fuel`, `brewing_start`, `broadcast_message`, `campfire_start`, `cauldron_level_changed`, `chat_recipient`, `chat_suggestion_applied`, `client_mining_predict`, `compost_item`, `console_line`, `consume_effect`, `crafter_craft`, `creeper_ignite`, `creeper_power`, `emissive`, `enchant_item`, `entities_load`, `entities_unload`, `entity_break_door`, `entity_breed`, `entity_change_block`, `entity_change_block_pre`, `entity_drop_item`, `entity_enter_block`, `entity_enter_love_mode`, `entity_portal`, `entity_pose_change`, `entity_tame`, `entity_teleport`, `entity_toggle_glide`, `entity_unleash`, `exp_bottle`, `explosion_prime`, `firework_explode`, `fluid_level_change`, `fluid_rules`, `food_level_changed`, `furnace_burn`, `furnace_smelt`, `furnace_start_smelt`, `hand_drawn`, `hopper_inventory_search`, `hopper_pickup_item`, `ingredient`, `inventory_block_start`, `inventory_move_item`, `item_after_vertical_collision`, `item_spawn`, `leaves_decay`, `lightning_strike`, `menu_background`, `menu_button_valid`, `menu_links`, `menu_transfer`, `moisture_change`, `music_layers`, `panel_event`, `player_arm_swing`, `player_bed_enter`, `player_bucket_entity`, `player_bundle_item_select`, `player_change_beacon_effect`, `player_client_loaded_world`, `player_deep_sleep`, `player_edit_book`, `player_egg_throw`, `player_elytra_boost`, `player_exp_cooldown_change`, `player_flower_pot_manipulate`, `player_input`, `player_insert_lectern_book`, `player_inventory_changed`, `player_item_cooldown`, `player_item_frame_change`, `player_item_mend`, `player_kicked`, `player_lectern_page_change`, `player_login`, `player_loom_pattern_select`, `player_map_filled`, `player_move`, `player_name_entity`, `player_open_sign`, `player_pick_item`, `player_pickup_arrow`, `player_recipe_book_click`, `player_recipe_book_settings_change`, `player_recipe_discovered`, `player_riptide`, `player_shear_entity`, `player_shield_disable`, `player_stonecutter_recipe_select`, `player_stop_spectating_entity`, `player_swap_with_equipment_slot`, `player_take_lectern_book`, `player_teleport_end_gateway`, `player_teleported`, `player_toggle_entity_age_lock`, `player_toggle_sneak`, `player_unleash_entity`, `player_velocity`, `portal_create`, `potion_splash`, `prepare_hopper_transfer`, `prepare_item_craft`, `prepare_item_enchant`, `prepare_smithing`, `raid_spawn_wave`, `raid_state_change`, `recipe_book_categories`, `recipe_sources`, `render_needs`, `resource_pack_status`, `sculk_bloom`, `section_visibility`, `shader_params`, `spawn_change`, `sponge_absorb`, `substitute_inline_images`, `tab_complete`, `target_hit`, `time_skip`, `tnt_primed`, `trade_select`, `vault_change_state`, `vault_loot`, `vehicle_create`, `vehicle_damage`, `vehicle_destroy`, `vehicle_moved`, `viewed_level_sound`, `visuals`, `weather_change`, `whitelist_state_update`, `wind_burst`, `world_border_bounds_change_finish`, `world_border_bounds_changed`, `world_border_center_changed`, `world_save_start`, `world_saved`, `world_view_drawn`, `world_views`
