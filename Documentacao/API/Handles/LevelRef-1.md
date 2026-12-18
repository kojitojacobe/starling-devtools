# `LevelRef` (parte 1/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A level of the open world, by its dimension (`minecraft:the_nether`).
`Host::level` makes one, and `entity.level(host)` gives an entity's.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: add_breaking_particles, add_terrain_particle, add_water_ticket, appearance, award_experience, best_neighbor_signal, biome_at, biome_effects, biome_in_tag, biome_properties, biome_spawners, block, block_break_effect, block_break_speed, block_drops, block_entities, block_event, block_face_sturdy, block_floor_height, block_property, block_random_tick, block_state, block_tick, block_transform, bone_meal, brightness, can_see_sky, can_spawn_entities_in_chunk, can_survive, capability, capability_generation, check_light, check_spawn_rules, chunk_ref, client_biome, clip, clock, clock_marker_time, clock_time, connection_group, datapack_read, day_time, destroy_block, detached_generator, difficulty, dimension, dimension_shape, dimension_type, direct_signal, direct_signal_to, dispense_default, dispense_with_remainder, dragon_fight, dragon_fight_reset_spike_crystals, dragon_fight_try_respawn, drain_chunk_requests, drop_resources, edit_blocks, enabled_features, entity_by_uuid, entity_ticking, epoch, explode, explosion_destroy_blocks, explosion_resistance, explosion_resistances, find_closest_biome, find_nearest_structure, find_or_create_portal_exit, fire_odds, fluid_can_be_replaced_with, fluid_flow, fluid_height, fluid_height_for_camera, fluid_shape, fluid_state, fluid_tick, fluid_tick_delay, friction, game_event, game_rule, game_rule_bool, game_rule_int, game_time, generator_type, get_enchant_power_bonus, get_light_emission, get_sky_darken, global_level_event, has_collisions, has_neighbor_signal, has_water_ticket, height, in_place, in_spawnable_bounds, in_world_bounds, invalidate_capabilities, is_hardcore, is_loaded, is_raining, is_raining_at, is_redstone_conductor, is_thundering, is_unobstructed, is_village, level_event, lightning_target, line_of_sight, load_chunk, local_difficulty, logical_height, neighbor_changed, next_sound_seed, pickup_fluid, place_block, place_feature, place_fluid, place_placed_feature, place_template, play_fluid_effects, play_seeded_sound, play_sound, pop_resource, portal_destination, raid, raid_at, ray_trace_entities, ray_trace_nearest_entity

### `add_breaking_particles`

Side: client.
Queues the ordinary hit crumb on `face` for the supplied state at `pos`
(`ClientLevel.addBreakingParticles`). Uses the level random and the state's outline.
Does not play a sound or redispatch the hit Part. Tint sources can still be asked.
`Ok(false)` means no sprite or outline. Returns an error for an unavailable level or
an unknown state. The engine still controls group admission.

```rust
pub fn add_breaking_particles(self, host: &mut dyn ClientHost, pos: [i32;3], state: BlockState, face: Direction) -> Result<bool, LevelWriteError>;
```

### `add_terrain_particle`

Side: client.
Queues one `TerrainParticle` with the given world position and velocity. The sprite
comes from the supplied state; `source_pos` is where its tint is sampled.
Does not play a sound or redispatch the destroy Part. Tint sources can still be asked.
`Ok(false)` means non-finite input or no sprite. Returns an error for an unavailable
level or an unknown state. The engine still controls group admission.

```rust
pub fn add_terrain_particle(self, host: &mut dyn ClientHost, state: BlockState, source_pos: [i32;3], at: [f64;3], velocity: [f64;3]) -> Result<bool, LevelWriteError>;
```

### `add_water_ticket`

Side: server.
Mark the half-open box `min <= pos < max` as watered (`FarmlandWaterManager.addAABBTicket`).
For 5x1x5 farmland starting at [0, 64, 0], use min [0, 64, 0], max [5, 65, 5].
Farmland checks tickets before its vanilla water scan; rain and water still hydrate it.
Any holder of the returned [`WaterTicket`] can remove it; overlaps are independent.
Remove it when the sprinkler stops. Each ticket attaches to the covered chunk closest to
its horizontal center (master chunk); unloading that chunk on the server invalidates the
ticket (`FarmlandWaterManager.removeTickets` / `SimpleTicket.unload`), while unloading
other covered chunks leaves it active. When added during an enabled mod call, the ticket
is also attributed to that mod for cleanup on disable (a disabled installed mod is
refused); level unload invalidates all tickets in the level. Never saved: re-add in
`level_load` or the block entity's load listener. Reads/writes reach parked server levels.
None on clients, for stale/unavailable levels, for disabled installed mods, or for empty
or reversed bounds. Queries test indexed tiles without loading chunks or calling mod
predicates.

```rust
pub fn add_water_ticket(self, host: &mut dyn ServerHost, min: [i32;3], max: [i32;3]) -> Option<WaterTicket>;
```

### `appearance`

Side: both.
The appearance the block at `pos` presents to its neighbours' connected textures, or
`Ok(None)` when none is published, the position is unloaded or out of height. Errors as
`connection_group`. It is stored in the same per-position cell as the connection group,
so it is derived visual state, synced to Sunrise clients, never saved, and cleared when
the block at `pos` is replaced by a different block.

```rust
pub fn appearance(self, host: &dyn Host, pos: [i32;3]) -> Result<Option<Appearance>, LevelReadError>;
```

### `award_experience`

Side: server.
Awards `amount` experience at `x y z` as vanilla's `ExperienceOrb.award`
does: orbs of the largest sizes first (2477, 1237, ... 3, 1), each
drawing the id `tryMergeToExisting` compares from the level random and
merging into an orb of the same value whose box meets the 1 block box
around `x y z`, or else a new orb with its own random motion. The
`block_drops` rule doesn't apply (vanilla's blocks check it before
they award). True once the orbs are awarded, even if a mod keeps a new
one out (`entity_join_level`). False, with no orbs, for 0, a
value that isn't finite, on a client, for a stale handle or a level
not in place.

```rust
pub fn award_experience(self, host: &mut dyn ServerHost, x: f64, y: f64, z: f64, amount: u32) -> bool;
```

### `best_neighbor_signal`

Side: server.
The strongest power reaching the block at `pos` from its six neighbours
(`SignalGetter.getBestNeighborSignal`, what a dispenser or a piston reads), 0 to 15.
None as for `signal`.

```rust
pub fn best_neighbor_signal(self, host: &dyn Host, pos: [i32;3]) -> Option<i32>;
```

### `biome_at`

Side: server.
The biome id selected by `LevelReader.getBiome` and this level's biome zoom.
Reads an active or parked server level. None for a
stale handle or an unloaded selected noise column. Never generates or loads chunks.

```rust
pub fn biome_at(self, host: &dyn Host, pos: [i32;3]) -> Option<String>;
```

### `biome_effects`

Side: both.
A biome's own sky, fog and water colours (`BiomeSpecialEffects`), from the level's biome
table. None for a stale handle or an unknown biome. Reads no chunks.

```rust
pub fn biome_effects(self, host: &dyn Host, biome: &str) -> Option<BiomeEffects>;
```

### `biome_in_tag`

Side: both.
Whether a biome is in a biome tag (`Holder.is(TagKey)`), by the level's tag tables: the
vanilla tags, the world's data packs and mods' biome tags merged. `tag` is a namespaced
id (`minecraft:is_forest`), with or without a leading `#`. A tag no pack defines holds
nothing, so false. None for a stale handle, an unknown biome or a level that has no tag
tables loaded. Reads no chunks.

```rust
pub fn biome_in_tag(self, host: &dyn Host, biome: &str, tag: &str) -> Option<bool>;
```

### `biome_properties`

Side: both.
A biome's climate by id (`minecraft:plains`), from the level's biome table, data packs
included: temperature, downfall, whether it has precipitation and the frozen modifier
(`Biome.ClimateSettings`). None for a stale handle or an unknown biome. Reads no chunks.

```rust
pub fn biome_properties(self, host: &dyn Host, biome: &str) -> Option<BiomeProperties>;
```

### `biome_spawners`

Side: both.
A biome's natural spawners by category (`MobSpawnSettings.getMobs`), from the level's
biome table, data packs and biome modifiers included, categories sorted by name. None for a
stale handle or an unknown biome. This is the biome's own list; `potential_spawns` is
what a position gets after mods edit it. Reads no chunks.

```rust
pub fn biome_spawners(self, host: &dyn Host, biome: &str) -> Option<Vec<BiomeSpawners>>;
```

### `block`

Side: both.
The block at `pos` without its properties: `minecraft:oak_stairs`.
None as for `block_state`. API 381.

```rust
pub fn block(self, host: &dyn Host, pos: [i32;3]) -> Option<BlockKey>;
```

### `block_break_effect`

Side: server.
Plays the break effect of `state` at `pos`: the particles and the sound of a block of
that state breaking, for the players near it (`Level.levelEvent(2001, pos,
Block.getId(state))`). Nothing is written: the block at `pos` stays. False off the level
in place, for a stale handle and on a client.
Inside an open transaction, follows the same commit/rollback deferral as
[`level_level_event`](Self::level_level_event).

```rust
pub fn block_break_effect(self, host: &mut dyn ServerHost, pos: [i32;3], state: BlockState) -> bool;
```

### `block_break_speed`

Side: both.
How fast `tool` (None is an empty hand) mines the block at `pos`: the tool's own mining
speed on that block (`ItemStack.getDestroySpeed`, 1.0 for no tool; for a block it has no
rule for, the tool's default mining speed), before the player's enchantments, attributes, water, ground and
`player_break_speed` hooks, which `player_break_speed` itself hears. None for a stale
handle or an unloaded or out-of-height position. Reads no chunks.

```rust
pub fn block_break_speed(self, host: &dyn Host, pos: [i32;3], tool: Option<&ItemStack>) -> Option<f32>;
```

### `block_drops`

Side: server.
What the block at `pos` would drop (`Block.getDrops(state, level, pos, blockEntity,
entity, tool)`), without breaking it or spawning anything: its loot table rolled with
`tool` (None is an empty hand) and `entity` as the breaker, with what its block entity
copies into the drops (a shulker box's contents, a banner's patterns, a pot's sherds).
The roll is given the block's centre as ORIGIN and its block entity as BLOCK_ENTITY,
saved as `BlockEntity.saveWithFullMetadata` gives it (stored components included), so
a `minecraft:match_block` tests the block state, then its NBT and components against
that entity. A `minecraft:location_check` tests this level at the centre moved by its
offsets (`LocationCheck.test`): its biome, structure, smoke, light, block and fluid
tests fail where that position isn't loaded (`LocationPredicate.matches`).
The roll draws from the table's random sequence, else the level random, as vanilla's
does, so it moves later draws: that is why this is a write. No `block_drops` event,
item entity or experience: that is `destroy_block`. None for a refused write, a stale or
parked handle, a client, an unloaded or out-of-height position, and a stale `entity`.

```rust
pub fn block_drops(self, host: &mut dyn ServerHost, pos: [i32;3], tool: Option<&ItemStack>, entity: Option<EntityRef>) -> Result<Option<Vec<ItemStack>>, StackWriteError>;
```

### `block_entities`

Side: server.
The block entities of the named open server level, active or parked, whose positions lie
in the box from `min` (inclusive) to `max` (exclusive) on each axis and within the level's
build height (`LevelHeightAccessor.isInsideBuildHeight`), in no order. Only chunks
already loaded are read (`ServerChunkCache.getChunkNow`), from their live entries
(`LevelChunk.getBlockEntities`): nothing is loaded or generated, and saved entries not
yet made live are not listed. A moving piston's (`minecraft:piston`) is listed, and one taken
out for its tick is still listed with its own type. Empty for a box
with no block entity, including one of zero volume, one outside the build height and one
that meets no loaded chunk; any corners are valid, `i32::MIN` and `i32::MAX` included,
and there is no cap on the chunks a box covers. None for reversed bounds (`min` above
`max` on an axis), a stale handle, or on a client.

```rust
pub fn block_entities(self, host: &dyn Host, min: [i32;3], max: [i32;3]) -> Option<Vec<BlockEntityAt>>;
```

### `block_event`

Side: server.
Queues block event `a`, `b` for `block` at `pos`, as `ServerLevel.blockEvent(pos, block,
a, b)` does: after this tick's scheduled ticks the level runs the block's
`triggerEvent` with them (a powered piston's 0 extends it, a note block's plays its
note, a bell's 1 rings it) if `pos` still holds `block`, and a handled event reaches the
players' copy of the block. The same event queued twice runs once; one in a chunk
that isn't ticking waits for it. True means queued, not handled. False for a block
key no block has, a position outside the level's build height, a parked level, a stale
handle or a client.

```rust
pub fn block_event(self, host: &mut dyn ServerHost, pos: [i32;3], block: BlockKey, a: i32, b: i32) -> bool;
```

### `block_face_sturdy`

Side: both.
`BlockState.isFaceSturdy` in an open server level or the current client level,
including shapes published by local block entities. None for stale or unavailable
levels, unloaded or out-of-height blocks, or a shape query error. Never loads chunks.

```rust
pub fn block_face_sturdy(self, host: &dyn Host, pos: [i32;3], face: BlockFace, support: SupportType) -> Option<bool>;
```

### `block_floor_height`

Side: both.
`BlockGetter.getBlockFloorHeight` with the normal collision shapes and an empty
entity context. The result is relative to the block: negative infinity means no floor.
None for a stale level, an unloaded column or a position outside build height.
Reads parked server levels and the current client level without loading chunks.

```rust
pub fn block_floor_height(self, host: &dyn Host, pos: [i32;3]) -> Option<f64>;
```

### `block_property`

Side: both.
Property `key` of the block state at `pos` (`StateHolder.getValue`):
`east` for `facing`. None for a block without it, or as for
`block_state`. API 381.
The value borrows `host`, not `key`.

```rust
pub fn block_property<'h>(self, host: &'h dyn Host, pos: [i32;3], key: &str, ) -> Option<&'h str>;
```

### `block_random_tick`

Side: server.
Random-tick `pos` now, as `ServerLevel.tickChunk` does for a position it picked: the
block's `randomTick` when it ticks randomly (its part first), then lava's fluid random
tick, with the same random draws and level events. False as for `block_tick`.

```rust
pub fn block_random_tick(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `block_state`

Side: both.
The block state ID at `pos` (`Level.getBlockState`), without formatting a string.
None for a chunk that isn't loaded or a `y` outside the world. On a client, the
state is the one the server sent for a chunk the client holds, in the level it shows
or in one the server opened for viewing (`host.level`): a viewed level reads its own
world, never the player's, and never loads a column.

```rust
pub fn block_state(self, host: &dyn Host, pos: [i32;3]) -> Option<BlockState>;
```

### `block_tick`

Side: server.
Run the block at `pos`'s scheduled tick now (`ServerLevel.tickBlock`): the path a due
tick from the queue takes, the block's part first, else `BlockState.tick`, with the same
random draws and level events. The queue is not read or changed; `schedule_block_tick`
queues one. False for a refused write, a stale or parked handle, a client and an
unloaded or out-of-height position.

```rust
pub fn block_tick(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `block_transform`

Side: server.
Preview a held tool's transformation without changing the block or stack. The existing
block-tool hook fires with `simulated` true; listeners must not mutate the level in a
simulation. The player must be live in the level in place, and the block must be loaded;
parked levels cannot provide the hook's level context. A stale handle, invalid face,
unavailable player or level, or no transformation returns None.

```rust
pub fn block_transform(self, host: &dyn Host, player: PlayerRef, hand: Hand, stack: &ItemStack, pos: [i32;3], hit: BlockHit) -> Option<BlockTransformPreview>;
```

### `bone_meal`

Side: both.
Apply bone meal to the block at `pos` as a dispenser does (`BoneMealItem.growCrop`, then
`growWaterPlant`), with no player and no item: the mods' `bonemeal` hook first, level event
1505 when something grew. True when something grew; false for a refused write, a stale or
parked handle, a client, and a block that did not grow.

```rust
pub fn bone_meal(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `brightness`

Side: both.
The stored light of one layer at `pos` (`BlockAndLightGetter.getBrightness`), 0 to 15.
On a client, reads the light the server sent for the named level, whether shown or open
for viewing. Like `block_state`, returns None for a stale or unavailable level (including
a closed view), or a position outside build height or in an unloaded chunk. Never loads chunks.

```rust
pub fn brightness(self, host: &dyn Host, layer: LightLayer, pos: [i32;3]) -> Option<i32>;
```

### `can_see_sky`

Side: both.
`BlockAndLightGetter.canSeeSky`: whether the level's published sky light at `pos` is 15.
Works in an open server level or the current client level; stale or unavailable levels
return None. Never loads chunks. See `LevelHost::can_see_sky` for the light storage rules
at its boundaries.

```rust
pub fn can_see_sky(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `can_spawn_entities_in_chunk`

Side: server.
`ServerLevel.canSpawnEntitiesInChunk`: whether natural spawning may place
a mob in chunk `pos` (`[x, z]`), the question it asks of every spawn
position outside the chunk it started in. Sunrise's answer is the one
its spawner uses: the chunk is loaded. Reads parked levels and loads
nothing. None on a client and for a stale handle.

```rust
pub fn can_spawn_entities_in_chunk(self, host: &dyn Host, pos: [i32;2]) -> Option<bool>;
```

### `can_survive`

Side: both.
Whether the supplied candidate state can survive at `pos` (`BlockState.canSurvive`),
evaluated with the level's normal block rules and survival Parts. `state` need not be
placed there. Vegetation checks the soil's `can_sustain_plant` Part before the plant's
own `may_place_on` Part. This does not run placement, obstruction, permission, or
`must_survive` checks. On a client, this is a prediction from its loaded local level.
On a server, this reads any open level named by the handle, including one that is parked
while another dimension is in play. On a client, it predicts only from its loaded local
level. `pos` must be in bounds and loaded; unknown states, unavailable hosts or phases,
and recursive queries return `Err(LevelReadError::Unavailable)`. A dead handle returns
`Err(LevelReadError::Stale)`. It reads without loading, placing, scheduling ticks, or
changing the level.

```rust
pub fn can_survive(self, host: &dyn Host, pos: [i32;3], state: BlockState) -> Result<bool, LevelReadError>;
```

### `capability`

`key`'s handler for the block at `pos` in this level, reached through `side`
(`Level.getCapability`): the first provider to answer, of those mods registered
`before_game` for the block or for the type of the block entity there, the game's own,
and the mods' others, each group in registration order across both kinds. Against the
game's own and against another mod's at the same priority, a mod should not count on its
place: one that must be asked first registers `before_game`. None
for a stale handle, and for a level not in place ([`LevelRef::in_place`]), whose block
entities the game doesn't write: no provider is asked for one. Disabled mods' providers
are skipped; re-enabling a mod makes its registrations available to the next lookup.

```rust
pub fn capability<T: ?Sized + 'static>(self, host: &mut dyn ServerHost, key: &CapabilityKey<T>, pos: [i32;3], side: Option<Direction>, ) -> Option<Capability<T>>;
```

### `capability_generation`

Side: server.
The capability generation at `pos`: a number that changes when a provider says its
answer there changed ([`LevelRef::invalidate_capabilities`]) and when the chunk of a
position a provider invalidated unloads, and never comes back to a number it was while
the level is open. [`BlockCapabilityCache`] compares it with the block entity and the
block state there. Only the change means anything, not the number. Reads parked
levels. None for a stale handle, a client, an unloaded position and one outside build
height. Constant time, no allocation.

```rust
pub fn capability_generation(self, host: &dyn Host, pos: [i32;3]) -> Option<u64>;
```

### `check_light`

Side: both.
Check the block light at `pos` again (`LevelLightEngine.checkBlock`), at the level's
next light update, as an edit there is checked; checking the same position again before
then queues nothing. A block declaring `dynamic_light` is asked `light_emission` again
first: the light engine never asks on its own, so a part whose answer reads more than
the block's state (the block below, the depth, synced block-entity data) calls this
when that changes. On a server, clients take the new light from the server's light
update and ask their own parts again. On a client, it asks the client's `light_emission`
part again and queues on the client's own `light_edits` to relight locally; nothing goes
to the server. False, with nothing queued, off the level in place, for a stale handle,
for a viewed foreign client level, before client login, and for a position that isn't
loaded or is outside build height.
Pass the active server or client hook host, or borrow its `HostSide`.

```rust
pub fn check_light(self, host: &mut (impl HostSideMut + ?Sized), pos: [i32;3]) -> bool;
```

### `check_spawn_rules`

Side: server.
`SpawnPlacements.checkSpawnRules` for the entity type `kind` (a full id) at `pos` in the
level in place: the type's placement predicate (vanilla's, or one a mod registered
through `register_spawn_placement`) with the light reads `light` names, then the
`mob_spawn_placement_check` hook as natural spawning asks it (NeoForge's
`MobSpawnEvent.SpawnPlacementCheck`), so other mods' spawn checks apply. `reason` is
the reason the rule and the hook are told. A type with no placement entry, a non-mob
included, passes its vanilla rule, as in `SpawnPlacements.checkSpawnRules`; registered
predicates and the hook still answer for it.

Peaceful: `SpawnPlacements.checkSpawnRules` refuses a type `EntityType.isAllowedInPeaceful`
refuses before it asks the predicate, so at Peaceful difficulty such a type (a zombie)
answers `Ok(false)` whatever `light` says, and neither the predicate nor the hook is
called.

[`LightOverride::Real`] uses the level's light. [`LightOverride::Level`] supplies one
value for sky and block light everywhere the predicate reads them, including the sky
light used to determine sky visibility. It changes what light checks see; it does not
skip them. Values above vanilla's `LightEngine.MAX_LEVEL` (15) are clamped to 15.
[`LightOverride::Any`] tries 0 through 15 in order, stopping at the first passing result
after the hook. The override affects the predicate and thus `default_result`; the hook's
`level` handle still reads the real level, including its light and sky visibility.

This query does not spawn anything. [`LevelRef::spawn_entity`] does not run placement
checks; call this query first if the spawn should depend on them.

Random: vanilla's predicate draws advance the caller's `RandomSource`. This call has no
caller stream: the predicate and the hook draw from one copy of the level random taken
at the call and never written back. The level's stream does not move, so two calls at
an unchanged state draw the same rolls; within a call, each `Any` try draws after the
one before. A listener must be a pure function of its inputs, as it must on replayed
ticks.

`Ok(false)` for an unloaded position and an id that names no entity type.
`Err(Stale)` for a stale handle. `Err(Unavailable)` on a client, for a level not in
place, for a light override this build does not know, and for a call made while
another runs on this thread (a `mob_spawn_placement_check` listener asking again), so a
listener cannot recurse. Also `Err(Unavailable)` while the engine holds the level random
out of the level for its own pass (natural spawning, a spawner's or trial spawner's tick,
a vault's, a raid's, zombie reinforcements): a listener those passes call cannot ask,
since there is no level stream to copy until the pass ends.

```rust
pub fn check_spawn_rules(self, host: &dyn Host, kind: &str, pos: [i32;3], reason: SpawnReason, light: LightOverride) -> Result<bool, LevelReadError>;
```

### `chunk_ref`

Side: server.
A handle for chunk `pos` of an open level, loaded or not, so a mod can
force an unloaded chunk. None for a stale handle, on a client, and for
a chunk outside the world (`ChunkPos` past 30 million blocks).

```rust
pub fn chunk_ref(self, host: &dyn Host, pos: [i32;2]) -> Option<ChunkRef>;
```

### `client_biome`

Side: client.
The biome in the client's current level (`LevelReader.getBiome`). None before
login, for a stale or foreign dimension, or an unloaded selected column. Never loads chunks.

```rust
pub fn client_biome(self, host: &dyn Host, pos: [i32;3]) -> Option<String>;
```

### `clip`

Side: both.
Clip a ray from `from` to `to` against collider, outline or visual shapes
(`ClipContext.Block.COLLIDER`, `OUTLINE`, `VISUAL`) and fluids (`BlockGetter.clip` /
`BlockGetter.clipWithInteractionOverride`, not `CollisionGetter.clipIncludingBorder`).
`fluids` selects which fluid states stop the ray (`ClipFluid`), using
`FluidState.getShape` with neighbour-dependent height; in each cell, block and fluid hits
compare squared distance at the actual hit point and the block wins a tie. No traversal
cell cap or length limit is applied.

`context` is the collision context block shapes answer to: `CollisionContext::Empty` is
`CollisionContext.empty()`, `CollisionContext::Entity(entity)` is
`CollisionContext.of(entity)`, so scaffolding, powder snow and a mod's
`BlockPart::collision_shape` answer for that entity. Collider mode reads dynamic collision
shapes too (bamboo, shulker boxes, moving pistons, published block-entity shapes).

Reads the named resident world and loads nothing. Cells above or below build height read
as air (`BlockGetter.getBlockState`). A cell in a column that is not loaded stops the
ray at once with [`ClipOutcome::Unloaded`], naming that cell: it is neither a miss nor
air. This holds on a client (including a viewed level from `host.level`) and on a
server (including a parked level). Collider mode uses the full collision registry;
visual mode reads `BlockState.getVisualShape` (see `ClipBlock::Visual`): a block that
keeps vanilla's default clips as in collider mode, a block whose visual shape is its
outline as in outline mode.

`Err(ClipError::NonFiniteRay)` when an endpoint is NaN or infinite.
`Err(ClipError::StaleLevel)` for a stale or unreadable level or a stale entity in
`context`, and for a ray that reaches
a shape the level cannot answer (outline mode on a block with dynamic outline geometry
and no outline implementation, or a shape query error): no miss is invented for it.

```rust
pub fn clip(self, host: &dyn Host, from: [f64;3], to: [f64;3], blocks: ClipBlock, fluids: ClipFluid, context: CollisionContext) -> Result<ClipOutcome, ClipError>;
```

### `clock`

Side: server.
The clock the level follows (`DimensionType.defaultClock`), whose time
[`level_clock_time`](Self::level_clock_time) reads: to set it, run it at a rate of its
own or pause it. None for a level without a default clock (the Nether), a stale handle
and a client.

```rust
pub fn clock(self, host: &dyn Host) -> Option<WorldClockRef>;
```

### `clock_marker_time`

Side: server.
The next clock time after [`level_clock_time`](Self::level_clock_time) at which the
level's own clock reaches `marker`, a time marker of its timelines (as `/time set <marker>`
moves to it). Today only the Overworld's clock defines markers, so a level following any
other clock (a mod dimension's own) answers None for every marker. None too for a marker
the clock does not define, a time past `i64::MAX`, a level without a default clock, a stale
handle and a client.

```rust
pub fn clock_marker_time(self, host: &dyn Host, marker: &Identifier) -> Option<i64>;
```

### `clock_time`

Side: server.
The time of the level's own clock in ticks: the clock its dimension type names as
`default_clock`, which its sky, spawning and beds go by and `/time` sets there. A mod's
level with a `day_cycle` clock of its own counts it apart from the Overworld's; a level
without a default clock, like the Nether, is None, as is a stale handle and a client.

```rust
pub fn clock_time(self, host: &dyn Host) -> Option<i64>;
```

### `connection_group`

Side: both.
The mod-published connection group at `pos`, or `Ok(None)` when unset, unloaded, or out
of height. Returns `Err(LevelReadError::Stale)` for a stale handle or closed level, and
`Err(LevelReadError::Unavailable)` when the host is not readable in this phase.
Connection groups are derived visual state: they are synced to Sunrise clients with chunk
loads and updates, never saved to disk, and cleared when the block at `pos` is replaced by
a different block (same-block state changes preserve the group).

```rust
pub fn connection_group(self, host: &dyn Host, pos: [i32;3]) -> Result<Option<u64>, LevelReadError>;
```

### `datapack_read`

Side: both.
Borrow the published entry `entry` of `registry` (on a client, from the snapshot its
server last sent). The active set stays pinned for the duration of `visit`, even if its
publication is cleared or replaced. No registry lock is held while `visit` runs.

`visit` runs exactly once on `Ok(())`. Read `entry.values` in schema order or use
[`DatapackEntry::get`] by field name. The borrow ends when `visit` returns; retain IDs
and look them up again, or clone only the fields you need as an owned snapshot.

On the logical server, both the active dimension and any loaded parked server dimension
are accepted, matching vanilla `Level.registryAccess()`; stale epochs and unloaded
dimensions are refused. On a client, `client_level_load` reads the entering level's
configuration and `client_level_unload` reads the retiring configuration even if the next
has already arrived; the retiring client `LevelRef` stops resolving after Unload. An
unavailable set, unknown or unavailable registry, or stale or unloaded level returns
[`DatapackReadError::UnknownRegistry`]; a missing entry in the registry returns
[`DatapackReadError::MissingEntry`]. A host without a world backend returns [`DatapackReadError::Unavailable`]. No error calls `visit`.

```rust
pub fn datapack_read(self, host: &dyn Host, registry: &str, entry: &str, visit: &mut dyn FnMut(&DatapackEntry)) -> Result<(), DatapackReadError>;
```

### `day_time`

Side: both.
The time of day in ticks (`Level.getOverworldClockTime`), shared by
every level; it keeps counting past 24000. On a client, the synchronized
Overworld clock, advanced at its server-supplied rate, even when the
displayed dimension has a different default clock. API 381.

```rust
pub fn day_time(self, host: &dyn Host) -> Option<i64>;
```

### `destroy_block`

Side: server.
Destroy a block in the level in place (`Level.destroyBlock(pos, drop, breaker, maxUpdates)`),
optionally dropping resources with `tool` (None is an empty hand) and `breaker` as the
loot's `this` entity and the `minecraft:block_destroy` game event's source. With `collect`,
return the dropped stacks without spawning their item entities; otherwise return an empty
list after spawning them. The one level drop path runs loot, block-drop hooks and
experience once, in vanilla's random order. `drop` false suppresses resources entirely.
`Ok(None)` means nothing broke: air, a refused write, a stale or foreign `breaker`, a
stale handle, a client, an unloaded/out-of-height position, or a parked level. In a
transaction in the block's level, loot is prepared against the old block, the new state
is immediately readable, and spawning and break effects are deferred to commit. Another
level's transaction alone does not defer the operation.

```rust
pub fn destroy_block(self, host: &mut dyn ServerHost, pos: [i32;3], drop: bool, tool: Option<&ItemStack>, breaker: Option<EntityRef>, collect: bool) -> Result<Option<Vec<ItemStack>>, StackWriteError>;
```

### `detached_generator`

Side: server.
Returns a thread-safe detached generator bound to this level's seed, dimension type, data
packs, and mod worldgen hooks, callable off the server tick thread without mutating the
live world or save directory.

Returns `None` on a client, for a stale handle, or when the level has no generator.

```rust
pub fn detached_generator(self, host: &dyn Host) -> Option<DetachedChunkGenerator>;
```

### `difficulty`

Side: server.
The difficulty (`Level.getDifficulty`): `peaceful`, `easy`, `normal`
or `hard`, as `/difficulty` names it.

```rust
pub fn difficulty(self, host: &dyn Host) -> Option<&'static str>;
```

### `dimension`

The level's dimension. `level.dimension().id(host)` borrows its name.

```rust
pub fn dimension(self) -> DimensionKey;
```

### `dimension_shape`

Side: both.
Dimension shape of a loaded server level, including parked levels.

```rust
pub fn dimension_shape(self, host: &dyn Host) -> Option<LevelDimensionShape>;
```

### `dimension_type`

Side: both.
The level's dimension type (`Level.dimensionType()` and its gameplay attributes): coordinate
scale, ambient light, fixed time, infiniburn, monster spawn light, sky and the gameplay
switches a mod's `DimensionSettings` or a data pack sets. A level whose type neither gave
fields for has the Overworld's. None for a stale handle; on a client, the level it shows.

```rust
pub fn dimension_type(self, host: &dyn Host) -> Option<LevelDimensionType<'_>>;
```

### `direct_signal`

Side: server.
The strong power alone that the block at `pos` gives that way
(`SignalGetter.getDirectSignal(pos, direction)`), 0 to 15. None as for `signal`.

```rust
pub fn direct_signal(self, host: &dyn Host, pos: [i32;3], direction: Direction) -> Option<i32>;
```

### `direct_signal_to`

Side: server.
The strongest strong power reaching the block at `pos` from its six neighbours
(`SignalGetter.getDirectSignalTo`), 0 to 15. None as for `signal`.

```rust
pub fn direct_signal_to(self, host: &dyn Host, pos: [i32;3]) -> Option<i32>;
```

### `dispense_default`

Side: server.
Drop one item as `DefaultDispenseItemBehavior.execute` does. Use the
returned remainder in the dispenser's answer; the caller plays the answer's
event and smoke. The detached stack keeps its actual count until one item
is dropped; placement limits apply only to the final slot write. An enclosing
transaction defers the drop in the dispenser's level until commit.
A missing or mismatched dispenser returns `InvalidDispenser`.
A parked level cannot be used while a Host transaction is open.

```rust
pub fn dispense_default(self, host: &mut dyn ServerHost, pos: [i32;3], facing: Direction, stack: ItemStack) -> Result<Option<ItemStack>, LevelWriteError>;
```

### `dispense_with_remainder`

Side: server.
`DefaultDispenseItemBehavior.consumeWithRemainder`: one item of `stack` is used.
If it was the last, the slot gets `remainder`; otherwise the remainder goes
into the dispenser or out its front with a click and smoke. Returns the detached
active-slot remainder immediately; inside a transaction, insertion into another
slot is provisional and slot notices, overflow drops, click and smoke are published
in the source level only when the enclosing transaction commits at the root.
A missing or mismatched dispenser returns `InvalidDispenser`.
A parked level cannot be used while a Host transaction is open.

```rust
pub fn dispense_with_remainder(self, host: &mut dyn ServerHost, pos: [i32;3], facing: Direction, stack: ItemStack, remainder: ItemStack) -> Result<Option<ItemStack>, LevelWriteError>;
```

### `dragon_fight`

Side: server.
The level's dragon fight (`EnderDragonFight`): whether it is won, whether a dragon of
it was killed before, the respawn stage and the crystals on the pillars, whether or
not its dragon lives. Sunrise runs the End's fight only; it reads whether the End is in
place or parked, from the End's opening (`ServerLevel`'s constructor sets the fight up).
None for a stale handle, a client and a level other than the End.

```rust
pub fn dragon_fight(self, host: &dyn Host) -> Option<DragonFightState>;
```

### `dragon_fight_reset_spike_crystals`

Side: server.
`EnderDragonFight.resetSpikeCrystals`: every crystal on a pillar top loses its
protection and its beam, as an aborted or finished respawn leaves them. False for a
stale handle, a client, and a level other than the End or parked.

```rust
pub fn dragon_fight_reset_spike_crystals(self, host: &mut dyn ServerHost) -> bool;
```

### `dragon_fight_try_respawn`

Side: server.
`EnderDragonFight.tryRespawn`, as placing an End crystal does: when the fight is won
and no respawn is under way, and a crystal stands on each side of the exit portal, the
portal turns back to end stone and the respawn starts at
[`DragonRespawnStage::Start`] (the `dragon_respawn_stage` hook hears it). With no exit
portal yet, an active one is placed first, as vanilla does. True when a respawn
started. False for a stale handle, a client, a level other than the End or parked,
and when vanilla starts nothing.

```rust
pub fn dragon_fight_try_respawn(self, host: &mut dyn ServerHost) -> bool;
```

### `drain_chunk_requests`

Side: server.
Drains every chunk request owned by the calling mod on this level that has completed or
failed since the previous drain call. Never blocks; returns `Some(Vec::new())` when no
requests have completed yet, or `None` if the level handle is stale, closed, on a client,
or called outside a mod callback.

```rust
pub fn drain_chunk_requests(self, host: &mut dyn ServerHost) -> Option<Vec<CompletedChunkRequest>>;
```

### `drop_resources`

Side: server.
Drop the resources of the block at `pos` without breaking it
(`Block.dropResources(state, level, pos, blockEntity, entity, tool)`): what
`destroy_block` drops, with `tool` (None is an empty hand) and `breaker` as the loot's
`this` entity, the block entity's contribution (a shulker box's contents), the
`block_drops` hook and the block's experience (`Block.spawnAfterBreak`), under the
`doTileDrops` game rule. Unlike `destroy_block` it sends no break particles or sound
(level event 2001), leaves the block in place and posts no `minecraft:block_destroy` game
event: a mod that breaks many blocks at once sends the effect once, drops each block's
resources, then removes the blocks and posts the game events itself. With `collect`,
return the stacks without spawning their item entities; otherwise an empty list after
spawning them. `Ok(None)` for air, a stale or foreign `breaker`, a stale handle, a
client, an unloaded or out-of-height position, or a parked level. In a transaction in
the block's level, the loot is rolled
now and the spawns wait for commit, as `destroy_block`'s do.

```rust
pub fn drop_resources(self, host: &mut dyn ServerHost, pos: [i32;3], tool: Option<&ItemStack>, breaker: Option<EntityRef>, collect: bool) -> Result<Option<Vec<ItemStack>>, StackWriteError>;
```

### `edit_blocks`

Side: server.
Applies the runs of `edit` at once straight into the chunks of this server level (active
or parked), with what `fill ... strict` does for block entities (a block replaced by
another loses its block entity, and a new block gets the one `set_block` would give it, a
mod block's included); no neighbour is told, and changed chunks go to players whole. Runs
in unloaded chunks and parts of runs outside the column's height are skipped. Returns the
number of blocks changed, or a typed [`BlockEditError`] with nothing changed.
The new blocks are visible immediately. If this level has an open transaction, strict
and ordinary writes replay in call order at the level's outermost commit; an abort restores
the blocks, resident block entities and connection groups without broadcasting changes.
Without an open transaction in this level, the edit commits at once, even if another
level has a transaction open. Strict writes never spill container contents.

```rust
pub fn edit_blocks(self, host: &mut dyn ServerHost, edit: &BlockEdit) -> Result<u64, BlockEditError>;
```

### `enabled_features`

Side: server.
`LevelReader.enabledFeatures` of the level a handle names. Every level of a world shares
the world's flags. None for a stale handle and on a client.

```rust
pub fn enabled_features(self, host: &dyn Host) -> Option<FeatureFlags>;
```

### `entity_by_uuid`

The loaded entity of this server level with `uuid`, as vanilla's
`ServerLevel.getEntity(UUID)` reads the level's entity lookup; NeoForge mods call the
same vanilla method, which NeoForge does not extend. It reads the named open level
whether it is the one in place for this hook or parked while the server ticks
another, through the level's UUID index: it never switches, loads or scans a level.
To search every level, as vanilla's `ServerLevel.getEntityInAnyDimension(UUID)`
does, ask the hook's own level first, then each other level of
[`Levels::visit_levels`]:

```
use core::ops::ControlFlow;
use mod_api::prelude::*;
use mod_api::{EntityRef, EntityUuid, LevelRef, ServerHost};
fn find_anywhere(host: &dyn ServerHost, own: LevelRef, uuid: EntityUuid) -> Option<EntityRef> {
    own.entity_by_uuid(host, uuid).or_else(|| {
        let mut found = None;
        let _ = host.levels().visit_levels(&mut |level| {
            found = (level != own).then(|| level.entity_by_uuid(host, uuid)).flatten();
            match found {
                Some(_) => ControlFlow::Break(()),
                None => ControlFlow::Continue(()),
            }
        });
        found
    })
}
```

Returns `None` for an entity in a hidden section of the level in place or whose chunk is
not loaded, one resident in another
level, a dragon part, an entity held out of lookup, taken from its resident storage,
unavailable under a scoped item loan or queued for removal, a vehicle being
destroyed, a stale handle, a level that is not open, and outside server world access.
The lookup leaves entity and level state alone.

The handle it returns is an ordinary [`EntityRef`]: the calls that read an entity of a
parked level (`kind`, `uuid`, `level`) answer for it, and the others refuse it while
its level is parked, as they refuse any entity outside the level in place.

```rust
pub fn entity_by_uuid(self, host: &dyn ServerHost, uuid: EntityUuid) -> Option<EntityRef>;
```

### `entity_ticking`

Side: server.
`Some(true)` when this resident, in-bounds position has entity-ticking tickets.
`Some(false)` for unloaded or out-of-bounds positions or tickets that forbid ticking.
With no ticket system, resident in-bounds chunks tick; an active but empty ticket
system permits none. This reads the current ticket decision, not a tick guarantee.
`None` for stale handles, a client or a level not currently in place. Parked
levels cannot answer because the live ticket state belongs to the level in place.
Does not load chunks. Each call shares the ticket map through a reference count;
it does not allocate a memo table or refresh a resident-chunk cache.

```rust
pub fn entity_ticking(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `epoch`

The open of the world the handle belongs to.

```rust
pub fn epoch(self) -> WorldEpoch;
```

### `explode`

Side: server.
Explodes at `center` as vanilla's full `Level.explode(source,
damageSource, calculator, x, y, z, radius, fire, interaction,
smallParticles, largeParticles, blockParticles, sound)` does
(`native_explode`), `source` being the exploding entity, or none. The
causing entity comes from it, never from the caller: a primed TNT's
owner, a living entity itself, a projectile's owner when that is
living, else none. With both the damage is
`minecraft:player_explosion`, else `minecraft:explosion`, unless
`settings` names a damage type, and a kill credits the causing entity.
`interaction` says what happens to blocks (`Mob` asks the source's
`entity_mob_griefing`, `Trigger` only works buttons, levers, doors and
the like); `fire` lights some of the air around whatever it is.
`settings` holds the damage calculator, particles and sound, each
vanilla's default when `None`. There is no radius limit, as in
vanilla: a big blast costs the blocks its rays find, and one of 0 or
below finds none. Refused, with nothing exploded and no hook told, as
[`ExplodeError`] says.

```rust
pub fn explode(self, host: &mut dyn ServerHost, source: Option<EntityRef>, center: [f64;3], radius: f32, fire: bool, interaction: ExplosionInteraction, settings: ExplosionSettings) -> Result<(), ExplodeError>;
```

### `explosion_destroy_blocks`

Side: server.
Destroys the blocks at `positions` as the blast `level.explode(host, source, center,
radius, fire, interaction)` would destroy them, without casting its rays, hurting or
pushing entities, or any packet or sound: a mod that casts its own rays breaks what they
found with it, spread over ticks if it likes. A Sunrise addition. Each call is one
explosion to the hooks: `explosion_start` first, which may cancel it (then nothing breaks
and the answer is 0), then, for a radius of at least 0.00001, `explosion_detonate` with
the positions as its block list, in the order given, a repeated one once; listeners may
remove, add or reorder positions (`ExplosionEvent.Detonate`), and the resulting list is
kept in order with multiplicity intact, filtered only to loaded chunks within the level's
height. Then the block step in vanilla's order: the positions shuffled with the level's
random, and each block hit as
the blast hits one (air skipped; `can_drop_from_explosion`; loot with the radius under
the decay interaction; experience when the causing entity is a player;
`on_block_exploded`, whose default sets air and primes TNT owned by the causing entity),
the drops of the whole call merged and popped after the last block; then, with `fire`, a
third of the cells left air above a solid block catch fire, under `None` too. `None`
breaks nothing else, and `Trigger` only works the blocks it may. Unlike vanilla's rays, a
position in a chunk that isn't loaded is skipped, never loaded and not counted, and so is
one outside the level's height. The number of blocks destroyed: those that were not air
when their turn came. `Err`, with nothing changed, for a stale level or `source`, or a
centre or radius that isn't finite.

```rust
pub fn explosion_destroy_blocks(self, host: &mut dyn ServerHost, positions: &[[i32;3]], source: Option<EntityRef>, center: [f64;3], radius: f32, fire: bool, interaction: ExplosionInteraction) -> Result<u32, ExplosionDestroyError>;
```

### `explosion_resistance`

Side: server.
The resistance the blast `level.explode(host, source, center, radius, fire, interaction)`
would set off would meet in the cell at `pos`, as its rays read it
(`ExplosionDamageCalculator.getBlockExplosionResistance`), without exploding anything. The
larger of the block's answer (its parts' `explosion_resistance` first, then its own value)
and the fluid's (water and lava 100); `NoResistance` for air with no fluid. The blast's
calculator is the one `explode` gives that source, read from the same selection: as
vanilla's `EntityBasedExplosionDamageCalculator` asks the source, a primed TNT minecart's
rails and the blocks under them resist 0 (and the blast spares them), and a dangerous
wither skull caps a block it may destroy at 0.8; any other source has the default one.
A respawn anchor's water cell
belongs to the anchor's own sourceless blast, which no description names, so no read sees
it. The causing entity and damage type come from `source` as for `explode`, and parts are
asked with that `ExplosionStart`. `Unavailable` for a stale level or `source`, a chunk
that isn't loaded (it is never loaded) or a state the game doesn't know; None only from a
host without a game. The level does not change.

```rust
pub fn explosion_resistance(self, host: &mut dyn ServerHost, pos: [i32;3], source: Option<EntityRef>, center: [f64;3], radius: f32, fire: bool, interaction: ExplosionInteraction) -> Option<ExplosionResistance>;
```

### `explosion_resistances`

Side: server.
`level_explosion_resistance` for every cell of `cells`, one answer a cell in the order
`cells` gives them. A state is asked once per call only when every part on its block that
answers `explosion_resistance` declares the answer pure
(`BlockPart::explosion_resistance_is_pure`); otherwise its parts are asked once a cell.
Refused, with nothing read, for an inverted area or an area whose cell count
overflows what one allocation can hold: it runs on the server tick, so read big areas in
pieces.

```rust
pub fn explosion_resistances(self, host: &mut dyn ServerHost, cells: &ResistanceCells, source: Option<EntityRef>, center: [f64;3], radius: f32, fire: bool, interaction: ExplosionInteraction) -> Result<Vec<ExplosionResistance>, ResistanceCellsError>;
```

### `find_closest_biome`

Side: server.
`ServerLevel.findClosestBiome3d`: search this level's generator for an id or `#tag`.
The result follows vanilla's sampled spiral and vertical order; it is not a search
through edited biome cells. Does not load resident chunks or switch parked levels.
None for no match, a stale/unavailable level, an unavailable generator, a negative
radius, or nonpositive sampling steps.
Positive vertical steps larger than the build height sample only the clamped origin.

```rust
pub fn find_closest_biome(self, host: &dyn Host, biome: &str, parameters: BiomeSearch) -> Option<BiomeSearchResult>;
```

### `find_nearest_structure`

Side: server.
`ServerLevel.findNearestMapStructure` without skipping known starts: the
nearest start of `structure`, an id or a `#tag`, searched in this
level's generator as `/locate structure` does. Random-spread structure
sets are searched in squares of placement cells out to
[`StructureSearch::radius`]; concentric rings (strongholds) check every
ring position whatever the radius. Starts are built as the search needs
them, without loading or generating chunks or switching parked levels.
None for no start, a structure that does not generate in this level,
a world without structures, a stale level, a client, a negative radius,
or an origin outside vanilla's `Level.isInWorldBoundsHorizontal` bound
(`-30_000_000..30_000_000`).

```rust
pub fn find_nearest_structure(self, host: &dyn Host, structure: &str, parameters: StructureSearch) -> Option<StructureSearchResult>;
```

### `find_or_create_portal_exit`

Side: server.
`LevelRef::portal_destination`, then the exit portal built by `PortalForcer.createPortal`
(the spiral search, obsidian frame and the entry's axis) when none was found, with the
`portal_create` hook told as for travel, which cannot veto it. Refused inside a transaction
(`InTransaction`): a built portal cannot be rolled back. Needs the chunks around the
built exit loaded (`ChunksNotLoaded`); opens no level. `NoExit` when none was found and
none could be built.

```rust
pub fn find_or_create_portal_exit(self, host: &mut dyn ServerHost, portal_pos: [i32;3], size: [f64;2]) -> Result<PortalExit, PortalError>;
```

### `fire_odds`

Side: both.
The fire odds of the supplied `state` at `pos`, asked from its side `face`, the one
facing the fire or the air fire may take: `(ignite, burn)` as fire itself reads them
(`FireBlock.getIgniteOdds` and `getBurnOdds`; NeoForge's
`IBlockExtension.getFlammability` and `getFireSpreadSpeed`). The mods' `fire_odds`
answers come first, then the world's `neoforge:flammable` data map, then vanilla's
table (`FireBlock.bootStrap`). Ignite odds are at least 0 and burn odds 0 to 300; a
waterlogged state is `(0, 0)`. `state` need not be placed there. `pos` must be in
bounds and loaded; an unknown state, an unavailable host or phase and a query nested in
another block query of the same state at the same position return
`Err(LevelReadError::Unavailable)`, a dead handle `Err(LevelReadError::Stale)`. On a
client this is a prediction from its loaded local level. It reads without loading,
placing or changing the level.

```rust
pub fn fire_odds(self, host: &dyn Host, pos: [i32;3], state: BlockState, face: Direction) -> Result<(i32, i32), LevelReadError>;
```

### `fluid_can_be_replaced_with`

Side: both.
`FluidState.canBeReplacedWith(level, pos, fluid, direction)` for the fluid at `pos`: whether
`fluid` flowing in `direction` takes its place. The empty fluid yields to anything, water
only to a non-water fluid flowing down, lava to water once it stands 4/9 of a block high,
and a mod's world fluid to nothing. False for a `fluid` with no world form. None as for
`fluid_height`.

```rust
pub fn fluid_can_be_replaced_with(self, host: &dyn Host, pos: [i32;3], fluid: FluidKey, direction: Direction) -> Option<bool>;
```

### `fluid_flow`

Side: both.
`FluidState.getFlow` at `pos`: the current that pushes an entity there, after the
`fluid_flow` hook, as entities feel it. Zero where no fluid flows. None as for
`block_state`.

```rust
pub fn fluid_flow(self, host: &dyn Host, pos: [i32;3]) -> Option<Vec3>;
```

### `fluid_height`

Side: both.
`FluidState.getHeight(level, pos)` of the fluid at `pos`: 0 for none, a full block under
the same fluid, else the fluid's own height (`amount / 9`). None as for `block_state`.
An unloaded block above counts as no fluid there.

```rust
pub fn fluid_height(self, host: &dyn Host, pos: [i32;3]) -> Option<f32>;
```

### `fluid_height_for_camera`

Side: both.
The surface height of the fluid at `pos` that the camera's immersion test reads: a source
with a block above whose underside is sturdy fills its cell (1), anything else is
`fluid_height`. None as for `fluid_height`.

```rust
pub fn fluid_height_for_camera(self, host: &dyn Host, pos: [i32;3]) -> Option<f32>;
```

### `fluid_shape`

Side: both.
The fluid's shape at `pos` (`FluidState.getShape`), as block-local boxes: none for no
fluid, else one box from the floor to the fluid's height (`FluidState.getHeight`), a
full block under the same fluid, else the fluid's own height (`amount / 9`). None as for
`block_state`; an unloaded block above counts as no fluid there.

```rust
pub fn fluid_shape(self, host: &dyn Host, pos: [i32;3]) -> Option<Vec<[f64;6]>>;
```

### `fluid_state`

Side: server.
The fluid state at `pos` of the level `level` names (`BlockGetter.getFluidState`). None
for a stale handle, a chunk that isn't loaded or a `y` outside the world: a read never
loads a chunk.

```rust
pub fn fluid_state(self, host: &dyn Host, pos: [i32;3]) -> Option<FluidState>;
```

### `fluid_tick`

Side: server.
Run the flow step of the fluid at `pos` now (`FluidState.tick`, which `ServerLevel.tickFluid`
calls for a due fluid tick): the fluid levels, spreads and schedules its next step with
the same random draws, hooks and level events as a queued one. Ticking the empty fluid does
nothing. The queue is not read or changed; `schedule_fluid_tick` queues one. False for a
refused write, a stale or parked handle, a client and an unloaded or out-of-height
position.

```rust
pub fn fluid_tick(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `fluid_tick_delay`

Side: server.
`Fluid.getTickDelay(level)`: the game ticks between a flow step of `fluid` at `pos` and the
next. Water is 5, lava 30 (10 in the Nether, where it flows fast) and the empty fluid 0; a
flowing form answers as its source. A mod's world fluid answers what it declared, as its
`fluid_rules` parts change it at `pos`, floored at 1. None for a stale handle, a client,
a level parked while the server ticks another, a position that isn't loaded or is outside
the world, and a fluid with no world form.

```rust
pub fn fluid_tick_delay(self, host: &dyn Host, fluid: FluidKey, pos: [i32;3]) -> Option<i32>;
```

### `friction`

Side: both.
The contextual friction of `state` at `pos` (`IBlockExtension.getFriction`).
The state need not occupy the position. `entity` is the optional live handle passed to the block's part. A stale entity
is refused. Returns `Ok(None)` for a nested query that repeats
an active read or exceeds the nesting bound. A stale level, unknown state, or
unavailable host or phase returns a typed read error.
The query never loads chunks or changes the world.

```rust
pub fn friction(self, host: &dyn Host, pos: [i32;3], state: BlockState, entity: Option<EntityRef>) -> Result<Option<f32>, LevelReadError>;
```

### `game_event`

Side: server.
Sends game event `event` (`minecraft:block_change`...) from `at`, as
`Level.gameEvent(event, at, context)` does: sculk sensors, shriekers,
wardens and allays receive the optional source and affected state. An accepted game event
is posted at the call, even in a transaction; it is not a deferred presentation effect.
Returns false without emitting for an unknown event, invalid position,
stale or foreign source, unregistered state, client or inactive level.

```rust
pub fn game_event(self, host: &mut dyn ServerHost, event: &str, at: [f64;3], context: GameEventContext) -> bool;
```

### `game_rule`

Side: server.
Game rule `rule` (`minecraft:keep_inventory` or `keep_inventory`), as
`/gamerule` queries it: `Ok(None)` for an unknown rule. A gone/reopened level
returns `Stale`; an unreadable side or backend returns `Unavailable`.

```rust
pub fn game_rule(self, host: &dyn Host, rule: &str) -> Result<Option<GameRuleValue>, LevelReadError>;
```

### `game_rule_bool`

Side: server.
Read a registered boolean game rule.

```rust
pub fn game_rule_bool(self, host: &dyn Host, key: BoolGameRuleKey) -> Option<bool>;
```

### `game_rule_int`

Side: server.
Read a registered integer game rule (`GameRules.getInt`), always within the range it was
declared with. None for a stale handle, a level the server has not opened, or a client.

```rust
pub fn game_rule_int(self, host: &dyn Host, key: IntGameRuleKey) -> Option<i32>;
```

### `game_time`

Side: both.
The level's game time (`Level.getGameTime`). On clients this is the
synchronized time advanced by the local level tick. API 381.

```rust
pub fn game_time(self, host: &dyn Host) -> Option<i64>;
```

### `generator_type`

Side: server.
The id of the chunk generator this level was made with, as `BuiltInRegistries.CHUNK_GENERATOR`
names its codec (`level.getChunkSource().getGenerator()`): `minecraft:noise`,
`minecraft:flat` (a superflat world, and a level a mod opened with layers or air),
`minecraft:debug`, or the name a mod registered its generator under
(`register_chunk_generator`). Reports the generator the server actually built, not
necessarily the one named in a pack or saved stem: a flat stem takes precedence over
the saved Debug preset. None for a stale level and on a client.

```rust
pub fn generator_type(self, host: &dyn Host) -> Option<Identifier>;
```

### `get_enchant_power_bonus`

Side: both.
The enchanting power of the supplied `state` at `pos` (`IBlockStateExtension.getEnchantPowerBonus`).
The state need not occupy that position; `table_pos` is context passed to the Part,
not a block that the query looks up. The tag default is 1.0 for providers, 0.0 otherwise.
Returns the Part's answer unchanged, even if it is non-finite. This read never loads
chunks or applies transmitter, bookshelf offset or offer-cost rules.
Returns `Stale` for a stale handle, or `Unavailable` for an unreadable view or an
unknown state. If an enchanting-power provider for this state is already active
on this thread in this game, returns `Unavailable` even at a different level or position.
Delegation to another state is allowed.

```rust
pub fn get_enchant_power_bonus(self, host: &dyn Host, pos: [i32;3], state: BlockState, table_pos: [i32;3]) -> Result<f32, LevelReadError>;
```

### `get_light_emission`

Side: both.
`IBlockStateExtension.getLightEmission`: the source light of `state` at `pos`, not
the propagated light there. The state need not occupy `pos`. A dynamic state's Part
answer is returned unchanged; a static state or a Part that declines uses the state's
declared emission. No chunks are loaded or relit. A stale handle returns `Stale`;
an unavailable level, host view or state returns `Unavailable`. If a light-emission
provider for this state is already active on this thread in this game, the read returns
`Unavailable` even at a different level or position. Delegation to another state is
allowed. `Ok(0)` is zero emission.

```rust
pub fn get_light_emission(self, host: &dyn Host, pos: [i32;3], state: BlockState) -> Result<u8, LevelReadError>;
```

### `get_sky_darken`

Side: both.
`Level.getSkyDarken`: the sky-light reduction from dimension, time and weather.
Reads any loaded server level, including parked levels, or the current client level.
None for a stale or unavailable level. Does not load chunks.

```rust
pub fn get_sky_darken(self, host: &dyn Host) -> Option<i32>;
```

### `global_level_event`

Side: server.
Plays level event `id` at `pos` with `data` for every player on the
server, in every level and at any distance (`ServerLevel.globalLevelEvent`).
Vanilla's ids are the wither's spawn (`1023`), the dragon's death
(`1028`) and an End portal opening (`1038`): the client has a sound for
them only through this global form, played two blocks from the camera
towards the position the player is sent. Each player gets a position
of their own: `pos` in this level within 32 blocks of its centre, the
block 32 blocks from them towards that centre further away, and the
block they stand in for a player in another level.
With the `global_sound_events` game rule off it is a plain
[`level_event`](Self::level_level_event), as vanilla falls back: only
the players of this level near `pos` get it. False for the same events
and data `level_event` refuses, a parked level, a stale handle or a
client.
Inside an open transaction, delivery waits for the outermost commit for the owning level
(the level active at the call). It checks `global_sound_events` at commit, publishes in
journal order and is discarded on abort.

```rust
pub fn global_level_event(self, host: &mut dyn ServerHost, id: i32, pos: [i32;3], data: i32) -> bool;
```

### `has_collisions`

Side: both.
Whether the block collision walk finds a shape for `aabb` (`[min_x, min_y, min_z,
max_x, max_y, max_z]`): `CollisionGetter.noBlockCollision(null, aabb)`, negated.
Like [`LevelRef::visit_block_collisions`], it skips missing chunks, ignores entities
and the world border, and returns `None` for unavailable levels, invalid bounds or
query errors. Stops at the first hit without lending or collecting geometry.

```rust
pub fn has_collisions(self, host: &dyn Host, aabb: [f64;6]) -> Option<bool>;
```

### `has_neighbor_signal`

Side: server.
Whether any neighbour powers the block at `pos` (`SignalGetter.hasNeighborSignal`),
asking no side past the first that does. False where `signal` is None.

```rust
pub fn has_neighbor_signal(self, host: &dyn Host, pos: [i32;3]) -> bool;
```

### `has_water_ticket`

Side: server.
Whether any watered-area ticket covers this block
(`FarmlandWaterManager.hasBlockWaterTicket`). Minimum bounds are inclusive and
maximum bounds exclusive on all three axes. Reads active and parked levels, loads no
chunks, and calls no mod predicates. False on clients or for a stale/unavailable level.

```rust
pub fn has_water_ticket(self, host: &dyn Host, pos: [i32;3]) -> bool;
```

### `height`

Side: both.
The lowest block `y` and the height of the level
(`LevelHeightAccessor.getMinY`, `getHeight`). Reads any loaded server level
or the client's current level. None for a stale handle, before client login,
or for a dimension unavailable on this side. Does not load chunks. API 381.

```rust
pub fn height(self, host: &dyn Host) -> Option<(i32, i32)>;
```

### `in_place`

Side: server.
Whether this is the level in place: the one the server ticks now, whose block entities
the game's own capabilities read and write and whose capabilities
`LevelRef::capability` looks up. False for a level parked while the server ticks
another (its blocks can still be read), for a handle of an earlier open, and on a
client.

```rust
pub fn in_place(self, host: &dyn Host) -> bool;
```

### `in_spawnable_bounds`

Side: both.
`Level.isInSpawnableBounds`: 30,000,000 blocks on x and z, 20,000,000 on y. None as for
`native_level_height`. Does not load chunks.

```rust
pub fn in_spawnable_bounds(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `in_world_bounds`

Side: both.
`Level.isInWorldBounds`: `pos` within 30,000,000 blocks on x and z and inside the level's
build height. None as for `native_level_height`. Does not load chunks.

```rust
pub fn in_world_bounds(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `invalidate_capabilities`

Side: server.
Tells kept capabilities at `pos` that a provider's answer there changed with no change
of block or block entity (NeoForge's `invalidateCapabilities`), such as a machine whose
side configuration changed: the capability generation there moves on
([`LevelRef::capability_generation`]), so a [`BlockCapabilityCache`] there looks again
at its next `get`. Inside a transaction it happens at the root commit, and an aborted
one changes nothing. Block and block entity changes, chunk unloads and mod switches
need no call: the cache sees them itself. False, with nothing changed, off the level in
place, for a stale handle, on a client and for a position that isn't loaded.

```rust
pub fn invalidate_capabilities(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `is_hardcore`

Side: both.
Whether the world is hardcore (`LevelData.isHardcore`): set when the world is created and
the same in every dimension. A client reads what the server's login packet said, as
vanilla's HUD does for its hardcore hearts. None for a stale handle, a level the server
has not opened, or on a client a level it is not in.

```rust
pub fn is_hardcore(self, host: &dyn Host) -> Option<bool>;
```

### `is_loaded`

Side: both.
Whether `pos` is inside the world's height and its chunk is loaded
(`Level.isLoaded`, which is false outside `isInValidBounds`): a block
read or write there finds the world. False on a client or for a stale
handle: the position is not loaded here. On a client, a chunk it holds is loaded
(`ClientLevel.hasChunkAt`). API 381.

```rust
pub fn is_loaded(self, host: &dyn Host, pos: [i32;3]) -> bool;
```

### `is_raining`

Side: server.
Whether it rains (`Level.isRaining`: a rain level above the double value `0.2`,
in a dimension that can have weather). This includes a strength of `0.2_f32`.

```rust
pub fn is_raining(self, host: &dyn Host) -> Option<bool>;
```

### `is_raining_at`

Side: both.
`Level.isRainingAt(pos)` in the level a handle names, a server's current or parked level
or the client's current synchronized level: it rains there and `pos` is under open sky
in a biome that rains. None for a stale handle, an unavailable level, or where `pos` is
not loaded or outside the world's height; a read never loads a chunk.

```rust
pub fn is_raining_at(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `is_redstone_conductor`

Side: server.
`BlockState.isRedstoneConductor(level, pos)` of the block at `pos`: whether it passes
redstone power through it (a full block that conducts: stone yes; glass, slabs and
pistons' heads no). It takes the level and position as vanilla's call does. None for a
stale handle, a client or an unloaded `pos`; a read never loads a chunk.

```rust
pub fn is_redstone_conductor(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `is_thundering`

Side: server.
Whether it thunders in the named server level (`Level.isThundering`): its
own rain-scaled thunder strength exceeds the double value `0.9` in a level
that can have weather. Does not read the shared thunder flag.

```rust
pub fn is_thundering(self, host: &dyn Host) -> Option<bool>;
```

### `is_unobstructed`

Side: server.
Whether no entity that blocks building is in `state`'s collision shape at `pos`:
`CollisionGetter.isUnobstructed(state, pos, CollisionContext.empty())`, which is
`EntityGetter.isUnobstructed(null, shape)` over `state.getCollisionShape(level, pos,
context).move(pos)`. It is the empty-context form of the test `BlockItem.canPlace` makes
with `CollisionContext.placementContext(player)`: no player context is exposed, so a shape
that depends on the entity context is its empty-context shape. The state need not be the
block stored there. An entity counts when it is alive, not a
spectator and `Entity.blocksBuilding` (players, mobs, minecarts, boats, armor stands that
are not markers, end crystals, primed TNT, falling blocks that landed from a fall), and
when its bounding box overlaps the shape itself, not merely the shape's bounds. A state
with an empty collision shape is always unobstructed. No entity is excepted, as with
`null`. Reads open server levels, active or parked, and loads nothing.
`Err(Stale)` for a stale handle, `Err(Unavailable)` on a client, when the level cannot be
read or when the state's collision shape cannot be evaluated.

```rust
pub fn is_unobstructed(self, host: &dyn Host, pos: [i32;3], state: BlockState) -> Result<bool, LevelReadError>;
```

### `is_village`

Side: server.
`ServerLevel.isVillage`: whether `pos` is within one section of a section
with an occupied village point of interest. Uses the same village centers
as raids. Returns `Stale` for a stale level, or `Unavailable` if the level
is not in place or the position is unloaded or outside build height.
Does not open levels, load chunks, or take tickets.

```rust
pub fn is_village(self, host: &dyn Host, pos: [i32;3]) -> Result<bool, LevelReadError>;
```

### `level_event`

Side: server.
Plays level event `id` at `pos` with `data` for the players near it
(`Level.levelEvent(null, id, pos, data)`): `1000`s are sounds, `2000`s
particles, as vanilla's `LevelEvent` numbers them (`2001` breaks a
block with state id `data`). No player is left out, the acting one
included. False for an event that carries a block state (2001, 2014,
3008) when `data` isn't one.
Inside an open transaction, delivery waits for the outermost commit for the owning level
(the level active at the call), in journal order, and is discarded on abort.

```rust
pub fn level_event(self, host: &mut dyn ServerHost, id: i32, pos: [i32;3], data: i32) -> bool;
```

### `lightning_target`

Side: server.
`ServerLevel.findLightningTargetAround`: the closest lightning rod near the column at
`pos`'s `x` and `z`, else a living entity under open sky within 3 blocks of it, picked
with the level random as vanilla does (so this moves later draws), else the top of the
column. Strikes nothing. None for a refused level, a stale or parked handle, a client and
an unloaded column.

```rust
pub fn lightning_target(self, host: &mut dyn ServerHost, pos: [i32;3]) -> Option<[i32;3]>;
```

### `line_of_sight`

Side: server.
Whether nothing solid lies on the segment `from`..`to`: delegates to
[`LevelRef::clip`] with `ClipBlock::Collider`, `ClipFluid::None` and
`CollisionContext::Empty`: true for `ClipOutcome::Miss`, false for a hit. This
two-position empty-context query has no 128-block entity distance check (unlike
`LivingEntity.hasLineOfSight(Entity)`). Fluids, entities and the world border do not
block it; out-of-height cells read as air. Returns `None` when `clip` returns an error
or `ClipOutcome::Unloaded`: an unloaded column is not an answer either way.

```rust
pub fn line_of_sight(self, host: &dyn Host, from: [f64;3], to: [f64;3]) -> Option<bool>;
```

### `load_chunk`

Side: server.
Load chunk `pos` (`[x, z]`, in chunks) of the level from its save, or generate it, to
FULL, as vanilla's `Level.getChunk(x, z)` does (`ServerChunkCache.getChunk(x, z,
ChunkStatus.FULL, true)`), then read or write it with the level's other calls.
`Ok` once the chunk is full, its initial light done; a chunk already full answers `Ok` at
once. A chunk among the level's four most recent FULL lookups (this
call's, or a resident read's such as `host.chunk`), cleared at the end of every tick of
the level's chunks, answers with no ticket (`ServerChunkCache.getChunk`'s cache).
To light it, the 8 chunks around it are loaded too (vanilla only generates them part of
the way); they hold no ticket and unload with the next unload sweep.

**The call blocks the server tick until the chunk is loaded or generated**, as
vanilla's does: a chunk that has never been generated can take a long while, so load the
chunks a mod needs ahead of time rather than many in one tick. There is no timeout, as in
vanilla; the call gives up with `ChunkLoadError::Unloaded` if the level closes meanwhile,
and with `ChunkLoadError::Failed` once generation panics for the chunk or one its generation needs around it (a
mod's chunk generator: vanilla would crash, Sunrise contains it and reports it).

Like vanilla, the call places an `UNKNOWN` ticket at FULL's level on the chunk: it keeps
the chunk loaded, not ticking, through the next ticket purge and expires at the one after
(`TicketType.UNKNOWN`'s one-tick timeout), after which the chunk unloads as any other
with no ticket. Depending on when in the tick the call runs, the first purge can come in
the same tick. Nothing is forced or saved: to keep a chunk, use `ChunkRef::set_forced`
or a `TicketController`'s ticket.

Works in any open level, not only the one in place. Loading a chunk of a parked level
does not put that level in place: block writes that need the level in place
(`set_block`) still answer `LevelWriteError::Unavailable` there. The `chunk_load`
listeners of each chunk the call brings in run during the call, while that chunk is
loaded and before the call returns, as NeoForge's `ChunkEvent.Load` does inside
`getChunk`. `Unloaded`, with no ticket, for a
stale handle, on a client, for a level the server has not opened, for a chunk past
`ChunkPos.isValid` (beyond `ChunkPyramid.MAX_CHUNK_COORDINATE_VALUE` on x or z, where
vanilla's block reads and writes stop, `Level.isInValidBounds`, and vanilla's future is
`ChunkHolder.UNLOADED_CHUNK`), and while the level's generation is paused or stopped.

```rust
pub fn load_chunk(self, host: &mut dyn ServerHost, pos: [i32;2]) -> Result<(), ChunkLoadError>;
```

### `local_difficulty`

Side: server.
The local difficulty at `pos` (`ServerLevel.getCurrentDifficultyAt`), as mobs spawned
there are finalized with: the world difficulty scaled by the level's age, the chunk's
inhabited time and the moon (both 0 for a chunk that isn't loaded). Its
`special_multiplier` is vanilla's `getSpecialMultiplier`. None for a stale handle, a level
the server has not opened, or a client.

```rust
pub fn local_difficulty(self, host: &dyn Host, pos: [i32;3]) -> Option<Difficulty>;
```

### `logical_height`

Side: both.
The dimension's logical height (`ServerLevel.getLogicalHeight`), which may differ
from build height. Reads active and parked server levels or the client's current level.
None for a stale or unavailable level. Does not load chunks.

```rust
pub fn logical_height(self, host: &dyn Host) -> Option<i32>;
```

### `neighbor_changed`

Side: server.
Tell the block at `pos` that `source`'s block beside it changed (`Level.neighborChanged`),
as a diode tells the block in front of it before updating that block's neighbours.
Typed errors refuse stale/unavailable levels or invalid states; Ok(false) means an
unloaded or out-of-height position. Errors never mutate the level.

```rust
pub fn neighbor_changed(self, host: &mut dyn ServerHost, pos: [i32;3], source: BlockState) -> Result<bool, LevelWriteError>;
```

### `next_sound_seed`

Side: server.
Draws the next seed of the stream this level's sounds take theirs from
(`Level.soundSeedGenerator.nextLong()`), without playing a sound: the draw vanilla's
`Level.playSound` makes before it calls `playSeededSound`. A mod that models a
`playSound` call draws here first and then plays the sound with
[`LevelRef::play_seeded_sound`](crate::LevelRef::play_seeded_sound), or plays nothing,
and the stream has moved exactly as vanilla's would. [`LevelRef::play_sound`](crate::LevelRef::play_sound),
[`EntityRef::play_sound`](crate::EntityRef::play_sound), [`EntityRef::play_bound_sound`](crate::EntityRef::play_bound_sound)
draw from the same stream, and so do the sounds the game itself sends; the seeded plays
draw nothing. The server keeps one stream for all its levels, where vanilla gives each
level its own: a draw here also moves the seeds of sounds played in other levels.

The draw happens at the call, inside an open transaction too, and is not undone when
the transaction aborts, as with [`LevelRef::with_random`](crate::LevelRef::with_random).
A level sound such a transaction holds draws its own seed only when it is published at
commit, so it takes a later seed than a draw made after it in the same transaction.
`None` on a client, for a stale handle, a level that is not open and where the server
sends no sounds.

```rust
pub fn next_sound_seed(self, host: &mut dyn ServerHost) -> Option<i64>;
```

### `pickup_fluid`

Side: server.
`BucketPickup.pickupBlock` for a mod's fluid container (NeoForge's
`FluidUtil.tryPickupFluid`): takes the fluid source at `pos` in the level in place, a
waterlogged block's water or a bubble column's, as an empty bucket would, `player`
picking it up when given (only a creative player drains a barrier). What came out, a
bucket of it. `Ok(None)`, with nothing done, where the block gives no fluid (a flowing
fluid, powder snow, any other block), in another level, or in a chunk that isn't loaded.
`Err(TransactionError::InvalidContext)`, with nothing done, for a context other than this
host's innermost open transaction.

Kept by transaction `tx`: the block is decided and written at the call, so later reads
in the transaction see it drained and a second pickup there gets nothing; its updates, a
drained block's drops when it no longer survives, and the bucket's fill sound and
`minecraft:fluid_pickup` (from `player`) follow at the outermost commit. An abort leaves
the world as it was, with no drop, sound or event, where NeoForge's may have changed it.

```rust
pub fn pickup_fluid(self, host: &mut dyn ServerHost, pos: [i32;3], player: Option<PlayerRef>, tx: &TransactionContext) -> Result<Option<FluidStack>, TransactionError<()>>;
```

### `place_block`

Side: server.
Write `state` at `pos` as a placement does and run `Block.setPlacedBy` for it, with no
player: a bed places its head, a door its upper half, a tall plant its top. The write
is `level_set_block`'s with `NEIGHBORS | CLIENTS` (plus `KNOWN_SHAPE` when
`update_neighbour_shapes` is false; without it the neighbours' shapes update, so fences
and walls connect). `setPlacedBy` gets no placer and no item. Nothing else of
`BlockItem.place` runs: no survival or obstruction check, item placement sound, placement
game event or advancement. A carrier-transfer fence can refuse a direct placement write
(the origin, a companion or a callback write) with `Ok(false)`; neighbour updates follow
the level's normal rules. A completed wither pattern in an open Host transaction returns
`LevelWriteError::InTransaction`.

```rust
pub fn place_block(self, host: &mut dyn ServerHost, pos: [i32;3], state: BlockState, update_neighbour_shapes: bool) -> Result<bool, LevelWriteError>;
```

### `place_feature`

Side: server.
Place the feature `feature` (a `minecraft:worldgen/feature` id, `minecraft:oak` or
`mymod:ender_tree`) at `pos`, as `/place feature` does (`Feature.place` with the level's
random and chunk generator): the blocks it sets reach players as any block change does.
The bool is what the feature reported: `Ok(true)` when it says it placed, `Ok(false)` when
it says it didn't (a tree with no room). A feature may set blocks before it reports
`false`; they are kept, as `/place feature` keeps them. Refusals are checked before the
feature runs, change nothing and are named by
`PlaceFeatureRefusal`: `Stale`, `Client`, `NotInPlace` (only the level being ticked is
written), `NotLoaded` (a chunk of the 3x3 around `pos` is not loaded, or `pos` is out of
height) and `UnknownFeature`.

```rust
pub fn place_feature(self, host: &mut dyn ServerHost, feature: &str, pos: [i32;3]) -> Result<bool, PlaceFeatureRefusal>;
```

### `place_fluid`

Side: server.
`BucketItem.emptyContents` of a bucket of `fluid` for a mod's fluid container (NeoForge's
`FluidUtil.tryPlaceFluid`), with no hit result: at `pos` in the level in place, its source
into air or a block it replaces (broken with its drops), into an accepting container
(a part can accept nonwater), or hissing away where water evaporates (the Nether).
The acceptance query lends `player` when supplied. With `validate`, a container's
false placement answer fails instead of emptying the bucket (NeoForge's `validatePlaced`).
`Ok(true)` when it was placed or hissed away; `Ok(false)`, with nothing done, for a fluid
with no world form, where it can't be placed, in another level, or in a chunk that isn't
loaded. `Err(TransactionError::InvalidContext)`, with nothing done, for a context other
than this host's innermost open transaction.

Kept by transaction `tx` as [`level_pickup_fluid`](Self::level_pickup_fluid) is: the
block written at the call, its updates, the fluid tick, a replaced block's drops, a doused
block's sound and the bucket's empty sound and `minecraft:fluid_place` (from `player`) at
the outermost commit, nothing of it after an abort.

```rust
pub fn place_fluid(self, host: &mut dyn ServerHost, pos: [i32;3], fluid: FluidKey, player: Option<PlayerRef>, validate: bool, tx: &TransactionContext) -> Result<bool, TransactionError<()>>;
```

### `place_placed_feature`

Side: server.
Place the placed feature `placed_feature` (a `minecraft:worldgen/placed_feature` id,
`minecraft:oak_checked` or `mymod:ender_tree_checked`) at `pos`, as
`PlacedFeature.place` does with the level's random and chunk generator:
its placement modifiers run in order from `pos`, depth first, and its feature is placed at
every position they give. Direct placement has no top feature: a position reaching a
`minecraft:biome` modifier refuses with `PlaceFeatureRefusal::BiomeFilter`, rather than
checking biome membership. If earlier modifiers yield no positions, it returns `Ok(false)`.
Earlier modifiers consume random draws even when the filter refuses. This call's feature
has not run when its filter refuses; nested placement may have written before an inner
refusal. `Ok(true)` means any invocation reported success; `Ok(false)` means no positions
remained or all invocations failed. Blocks set before failure are kept. Other refusals
are checked before placement, as for `level_place_feature`, with `UnknownFeature` for an
id the placed-feature registry lacks.

```rust
pub fn place_placed_feature(self, host: &mut dyn ServerHost, placed_feature: &str, pos: [i32;3]) -> Result<bool, PlaceFeatureRefusal>;
```

### `place_template`

Side: server.
Places structure template `source` at `at` in this server level (active or parked) the
way `/place template` and a structure block's load place one, with `rotation`, `mirror`
and `pivot`, the level position the turn and mirroring go around (`at`, which
`/place template` uses, turns the template about its own origin). Blocks, block-entity
data and the template's own entities go through vanilla placement, so states are mirrored
then turned, block entities keep their data and get the loot seed a placement gives them,
and entities are spawned as the game spawns them: no processor runs, nothing is `strict`,
and neighbours of a replaced block are not told. A template read from structure NBT is
read by the game's own loader within vanilla's limits (`NbtAccounter.unlimitedHeap`,
gzipped or plain). Refuses with nothing placed via a typed [`StructureTemplateError`].
API @API:structure_template@.

```rust
pub fn place_template(self, host: &mut dyn ServerHost, source: &StructureTemplateSource, at: [i32;3], pivot: [i32;3], rotation: StructureRotation, mirror: StructureMirror) -> Result<(), StructureTemplateError>;
```

### `play_fluid_effects`

Side: server.
The bucket's sound and game event for `fluid` at the centre of `pos` in the level in
place, as `FluidUtil.triggerSoundAndGameEvent` plays them (`pickup`: the fill sound and
`minecraft:fluid_pickup`, else the empty sound and `minecraft:fluid_place`; a tank-only
fluid has no sound), from `player` when given, at the outermost commit of transaction
`tx`: nothing if it aborts. `Ok(false)`, with nothing queued, in another level;
`Err(TransactionError::InvalidContext)` for a context other than this host's innermost open
transaction.

```rust
pub fn play_fluid_effects(self, host: &mut dyn ServerHost, pos: [i32;3], fluid: FluidKey, pickup: bool, player: Option<PlayerRef>, tx: &TransactionContext) -> Result<bool, TransactionError<()>>;
```

### `play_seeded_sound`

Side: server.
[`LevelRef::play_sound`](crate::LevelRef::play_sound) with the seed the caller gives,
as `ServerLevel.playSeededSound(except, x, y, z, sound, source, volume, pitch, seed)`
plays it: the clients pick the sound's variant with `seed`, and the level's sound-seed
stream does not move. Pair it with
[`LevelRef::next_sound_seed`](crate::LevelRef::next_sound_seed) to model
`Level.playSound`, or pass a seed vanilla code drew elsewhere (a `getRandom().nextLong()`).
`except`, the checks, the `play_level_sound_at_position` hook and the transaction rules
are `play_sound`'s; the seed is kept through them. True means queued, not heard.

```rust
pub fn play_seeded_sound(self, host: &mut dyn ServerHost, sound: &str, at: [f64;3], source: SoundSource, volume: f32, pitch: f32, except: Option<PlayerRef>, seed: i64) -> bool;
```

### `play_sound`

Side: server.
Plays sound event `sound` at `at` for the players in this level
within range (16 blocks, times the volume above 1), as
`ServerLevel.playSound(except, ...)` does, under `source`'s volume
slider. `except` leaves that player out (a client that already played the sound itself
for its own action); None plays it to everyone, as `playSound(null, ...)`. A fake player
has no client to leave out, so it excludes no one; a stale or client-side `except` queues
nothing. The server sends registered events by ID and other valid keys by name, with
volume and pitch as supplied. True means queued, not heard.
The request joins the innermost open transaction in the level active at the call. The
`play_level_sound_at_position` hook runs synchronously; only the resolved sound waits for
the owning level's outermost commit, in journal order, and is discarded on abort. Delivery
uses the level named by the request, even if parked. Outside a transaction, a queued sound
draws its seed at the call even if a later hook cancels it. Inside one, it draws a seed only
when the resolved sound is published.

```rust
pub fn play_sound(self, host: &mut dyn ServerHost, sound: &str, at: [f64;3], source: SoundSource, volume: f32, pitch: f32, except: Option<PlayerRef>) -> bool;
```

### `pop_resource`

Side: server.
Drops `stack` as a broken block drops it (`Block.popResource`): an
item entity at a random point within a quarter block of the middle of
`pos` (three draws from the level random, made for an empty stack and
with `block_drops` off too), with its own random motion and the
default pickup delay of 10 ticks. None, with nothing spawned, for an
empty stack or an unknown item, with the `block_drops` rule off, on a
client, for a stale handle, a level not in place, once the entity ids run out, or an
item a mod kept out (`entity_join_level`).
Inside a transaction its join waits for the root commit, so a mod keeping the item out is not
known at the call: the handle is returned and reads stale from the commit on.

```rust
pub fn pop_resource(self, host: &mut dyn ServerHost, pos: [i32;3], stack: ItemStack) -> Result<Option<EntityRef>, StackWriteError>;
```

### `portal_destination`

Side: server.
Where an entity of box `size` (width, height), not a player, centred in the portal block
at `portal_pos` of this level arrives through it
(`getPortalDestination`), changing nothing. Nether portals search the closest portal
around the scaled, border-clamped exit; End portals answer the End's fixed spawn point or
the Overworld's shared spawn; End gateways answer their stored exit. No platform, ticket,
sound or hook. Diverges from vanilla, which loads chunks: loaded state only, and
`ChunksNotLoaded` for a level not open or a chunk of the search (16 blocks into the
Nether, 128 out, plus a chunk) not loaded.

```rust
pub fn portal_destination(self, host: &dyn Host, portal_pos: [i32;3], size: [f64;2]) -> Result<PortalExit, PortalError>;
```

### `raid`

Side: server.
`Raids.get(id)`: the raid saved under `id` in the requested level, if
`Raids` still holds it (a stopped raid goes at its next tick).

```rust
pub fn raid(self, host: &dyn Host, id: i32) -> Option<RaidRef>;
```

### `raid_at`

Side: server.
`ServerLevel.getRaidAt(pos)`: the closest active raid whose centre is
less than 96 blocks away (`Raids.getNearbyRaid`, 9216 squared).

```rust
pub fn raid_at(self, host: &dyn Host, pos: [i32;3]) -> Option<RaidRef>;
```

### `ray_trace_entities`

Side: server.
Every entity the segment from `from` to `to` passes through, nearest first: the test
`ProjectileUtil.getEntityHitResult` makes on each candidate, each entity's box
inflated by `margin` on every side (`AABB.inflate`: positive grows, negative shrinks)
and clipped against the segment. A ray that starts inside the adjusted box does not
hit that entity, as in vanilla. `exclude` (the shooter) is skipped. Hits at equal
returned distances keep spatial traversal order. Candidates are those
[`LevelRef::visit_entities_in`] finds, so the same kinds are left out. Returns an
empty list on a valid miss and `None` for non-finite geometry or a refused spatial
query.

Use this when you need every hit or must process hits in nearest-first order.
If you just need the nearest hit matching a filter (such as `canHitEntity` or
`isPickable`), use [`LevelRef::ray_trace_nearest_entity`] instead.

```rust
pub fn ray_trace_entities(self, host: &dyn Host, from: [f64;3], to: [f64;3], margin: f64, exclude: Option<EntityRef>) -> Option<Vec<EntityRayHit>>;
```

### `ray_trace_nearest_entity`

Side: both.
The nearest accepted hit on the segment from `from` to `to`, without collecting hits.
Uses the candidates of [`LevelRef::visit_entities_in`] in the segment's bounds padded
by `margin.abs()`. Matching `ProjectileUtil.getEntityHitResult`, each non-excluded
candidate is passed to `accept(entity)` in spatial traversal order **before** reading
its bounding box and clipping against the segment. Accepted candidates have their box
inflated by `margin` (`AABB.inflate`: positive grows, negative shrinks; any finite
value is accepted) and clipped against the segment. A ray starting inside the
adjusted box does not hit it, and `exclude` (for example, the shooter) is skipped
before calling `accept`.

`accept` can make shared reads on the same host; no residency guard is held. Among
accepted candidates that the segment clips, the smallest squared distance from `from`
wins. An exact tie in squared distance keeps the first visited hit. Use
[`LevelRef::ray_trace_entities`] if you need an ordered list or must process hits
nearest first.

Returns `Ok(Some(hit))` on a match or `Ok(None)` when no accepted candidate is hit.
A stale level returns [`LevelReadError::Stale`]. A non-finite margin, non-finite
endpoints or padded bounds, a parked or undisplayed level, or unavailable world
access return [`LevelReadError::Unavailable`]. A refusal does not call `accept`.

```rust
pub fn ray_trace_nearest_entity(self, host: &dyn Host, from: [f64;3], to: [f64;3], margin: f64, exclude: Option<EntityRef>, accept: &mut dyn FnMut(EntityRef) -> bool) -> Result<Option<EntityRayHit>, LevelReadError>;
```
