# `LevelRef` (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A level of the open world, by its dimension (`minecraft:the_nether`).
`Host::level` makes one, and `entity.level(host)` gives an entity's.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: recipe_for, register_passage, relight_chunks, remove_block, remove_passage, request_chunk, request_save, respawn_data, roll_loot, saved_chunk_reader, schedule_block_tick, schedule_fluid_tick, sea_level, seed, send_block_updated, send_particles, send_particles_batch, set_appearance, set_biome, set_block, set_block_property, set_break_progress, set_client_break_progress, set_clock_time, set_connection_group, set_game_rule, set_map_data, set_placed_by, set_respawn_data, set_spawn_flags, set_spawn_limits, set_weather, set_weather_levels, set_world_border_center, set_world_border_damage, set_world_border_size, set_world_border_warning, should_tick_blocks_at, signal, spawn_entity, spawn_falling_block, spawn_flags, spawn_item, spawn_item_with_motion, spawn_limits, spawn_mob, state_for_placement, state_is_suffocating, strike_lightning, structures_at, structures_with_piece_at, summon, tick_rate, update_from_neighbour_shapes, update_neighbors, visit_all_entities, visit_block_collision, visit_block_collisions, visit_block_shape, visit_columns, visit_datapack_entries, visit_entities_in, visit_entities_in_parked, visit_experience_orbs, visit_forced_chunks, visit_game_rules, visit_loaded_chunks, visit_map_data, visit_mod_forced_chunks, visit_online_players, visit_raids, visit_structure_template, visit_surface_heights, weather, with_random, world_border

### `recipe_for`

Side: server.
Match and assemble through the engine's recipe matcher, without consuming inputs.
Covers minecraft:crafting, smelting, blasting, smoking, campfire_cooking,
stonecutting and smithing, including data-pack recipes of those types.
Registered crafting serializers match through minecraft:crafting. Read-only and unregistered
mod-owned types return RecipeLookupError::NotMatchable; cache recipes_of_type once
per load/reload and match those in mod memory (no per-tick host crossing).
A valid input without a match returns Ok(None); invalid shapes/items and unavailable
levels are typed refusals. Crafting inputs carry row-major slots matching `width * height`;
a zero area has no slots and is still offered to registered crafting serializers.

```rust
pub fn recipe_for(self, host: &dyn Host, recipe_type: &Identifier, inputs: &RecipeInput) -> Result<Option<RecipeMatch>, RecipeLookupError>;
```

### `register_passage`

Side: server.
Registers `passage` in the level ([`Passage`], #3775) and numbers it. The engine
tells it to every Sunrise client holding its chunk ([`Passage::chunk`]) at the end of
the server's tick, and to a client that gets the chunk later as the chunk is sent
(`chunk_sent`); a client forgets it with the chunk. Passages are not saved and a
datapack reload does not bring them back: they hold until `remove_passage`, the
level's close or the world's, so a mod registers its own again in `level_load`. An
id is never given again while the game runs. A level holds 256 at most and a chunk 8.
A passage removed before the tick's end is never told. Refused with nothing
registered for a stale handle, a client, a passage that isn't a finite rectangle
with unit axes at a right angle and sides above 0 and at most 32 blocks, one with a
corner past vanilla's position limits, a full level or chunk, and once every id was
given.

```rust
pub fn register_passage(self, host: &mut dyn ServerHost, passage: Passage) -> Result<PassageId, PassageRegistrationError>;
```

### `relight_chunks`

Side: server.
Queues the loaded chunks `chunks` (chunk coordinates) of any open server level (active or
parked), and the loaded chunks around them, to be lit again whole from their blocks, for a
mod that wrote blocks by other means (`edit_blocks` queues the same relight for its own
chunks). Accepted at once and never lit during the call: the owning level's light engine
schedules and batches the queued columns across its light updates (matching vanilla
`ThreadedLevelLightEngine`), and a column whose eight neighbours are not all loaded waits
until they are. Re-queuing a column whose earlier light job is still in flight discards the
stale result when it arrives, then the scheduler can submit the latest work for that column.
Light changes go to the players watching the chunk's level as usual. There is no completion
event: read the new light on a later tick (`level_brightness`), or call `chunk_resend`
immediately to send the chunk to its current holders once its light work has been applied.
Returns how many columns were newly queued,
the ring included; a column not loaded, or already waiting in the queue, is not counted.
Each refusal queues nothing and is named by `ChunkRefusal`: `Stale` (stale handle or
unloaded level) and `Client`.

```rust
pub fn relight_chunks(self, host: &mut dyn ServerHost, chunks: &[[i32;2]]) -> Result<u32, ChunkRefusal>;
```

### `remove_block`

Side: server.
Remove a block in place (`Level.removeBlock`), preserving its fluid.
In a Host transaction the removal is tentative and its effects wait for commit,
with the same block-entity rules as [`LevelRef::set_block`].

```rust
pub fn remove_block(self, host: &mut dyn ServerHost, pos: [i32;3], moved: bool) -> bool;
```

### `remove_passage`

Side: server.
Removes the level's passage `id`: the clients that were told of it are told it is
gone at the end of the server's tick. True when it was registered in this level.
False for another level's or an unknown id, a stale handle and a client.

```rust
pub fn remove_passage(self, host: &mut dyn ServerHost, id: PassageId) -> bool;
```

### `request_chunk`

Side: server.
Enqueues a non-blocking load/generation request for chunk `pos` (`[x, z]`, in chunks) to
reach `ChunkLevel.FULL_CHUNK_LEVEL` (level 33 — accessible, not ticking: no entity ticks,
no random ticks, no block or block-entity ticks, no natural spawning), using the level's
existing chunk streaming worker pool.

- No request count cap (matching vanilla `ServerChunkCache.getChunkFuture`).
- Does not block the server tick; player view and `/forceload` chunks always sort ahead of
  mod async requests.
- Completions are captured on the tick thread during spare tick time (`server_has_time()`),
  so large batches cannot stall a tick.
- Once the chunk is captured into a [`ChunkSnapshot`] (or cancelled), its transient
  level-33 ticket is released and the chunk unloads and saves through vanilla's ordinary
  unload/save path.
- Pending and undrained requests owned by a mod are dropped (and their tickets released)
  automatically if that mod is disabled or the level closes.

Returns `Err(ChunkLoadError::Unloaded)` for a stale handle, client, closed or paused
level, outside a mod callback, or out-of-bounds `pos` (`!ChunkPos.isValid`), or
`Err(ChunkLoadError::Failed)` if generation previously failed at `pos`.

```rust
pub fn request_chunk(self, host: &mut dyn ServerHost, pos: [i32;2]) -> Result<ChunkRequestRef, ChunkLoadError>;
```

### `request_save`

Side: server.
Ask for the level to be saved: its level data, chunks and entities, as the autosave and
`/save-all` save a level. The save runs at the start of the next server tick, not inside
the call; multiple requests before then save it once. True when the request was taken,
not when the save succeeds. `level_save` fires with the level's dimension after the save
pass. Individual record failures are logged but do not fail the pass. A failed awaited
storage flush does fail the pass and suppresses `level_save`. False for a stale handle
and on a client.

```rust
pub fn request_save(self, host: &mut dyn ServerHost) -> bool;
```

### `respawn_data`

Side: server.
The world's respawn data (`LevelData.getRespawnData`): the world spawn, the level it is
in and the way a player appearing there faces, as `/setworldspawn` sets them. The world
has one, so every level of a world answers the same. None on a client, for a stale
handle, and before the world has chosen its spawn.

```rust
pub fn respawn_data(self, host: &dyn Host) -> Option<RespawnData>;
```

### `roll_loot`

Side: server.
One roll of the loot table `table` (`mymod:sifting/gravel`, the world's data packs
merged), handed back instead of dropped: `LootTable.getRandomItems(LootParams)` with
`origin` as ORIGIN, `tool` as TOOL when given and `entity` as THIS_ENTITY when given,
the context `/loot … fish <table> <pos> <tool>` gives. The roll draws from the table's
random sequence, else the level random, as vanilla's does, so it moves later draws: that
is why this is a write. The stacks come split to their stack sizes, empties left out.
A `minecraft:location_check` tests this level at `origin` moved by its offsets
(`LocationCheck.test`): its biome, structure, smoke, light, block and fluid tests fail
where that position isn't loaded (`LocationPredicate.matches`). There is no
BLOCK_STATE or BLOCK_ENTITY, so a `minecraft:match_block` fails.
Mods' loot kinds see `origin` and this level; no `loot_drops` event, since nothing
drops. None for a table that isn't there, a stale or parked handle, a client, and a
stale `entity`.

```rust
pub fn roll_loot(self, host: &mut dyn ServerHost, table: &str, origin: [f64;3], tool: Option<&ItemStack>, entity: Option<EntityRef>) -> Result<Option<Vec<ItemStack>>, StackWriteError>;
```

### `saved_chunk_reader`

Side: server.
Returns a thread-safe handle for reading **last saved** chunks from this level's
Anvil storage off the server tick thread, without loading them into the live world.

Returns `None` on a client, for a stale handle, or for an unsaved/ephemeral level.

```rust
pub fn saved_chunk_reader(self, host: &dyn Host) -> Option<SavedChunkReader>;
```

### `schedule_block_tick`

Side: server.
Queue a tick of `block` at `pos` in `delay` game ticks
(`ScheduledTickAccess.scheduleTick(pos, block, delay, priority)`, which `LevelAccessor`
inherits and `ServerLevel.getBlockTicks().schedule` backs): the queue `update_shape`'s
`schedule_block_tick` fills, so the tick is saved with its chunk and is ignored when the
block at `pos` is no longer `block` as it comes due. Run order (`LevelTicks.collectTicks`):
a chunk's own queue runs by trigger tick, then priority, then the order scheduled. Across
chunks there is no single order: each chunk with a due tick competes by its next tick's
priority, then the order scheduled, not by trigger tick. Ticks that come due on the same
game tick therefore run by priority, then the order scheduled, in every chunk; but when
ticks of different trigger ticks are due together (a chunk that could not tick, a pass
over its budget), an older `Low` tick in one chunk can run after a newer `High` tick in
another. `Ok(true)` when queued or already queued:
vanilla keeps one tick per block and position (`LevelChunkTicks.schedule`), so a repeat
with another delay or priority is dropped and the first keeps its deadline and priority.
Inside a transaction the tick is queued when it commits, and its delay counts from there.
`Ok(false)` when the position's chunk has no tick container (unloaded, or loaded with no
tick list yet), for a position a carrier transfer holds and for a block with no world
form. The height is not checked, as `LevelTicks.schedule` checks only the container.
`Err` for a stale handle, a client or a level not in place. The in-line hosts'
`LevelTicksHost::schedule_block_tick_with_priority` makes the same engine call into the
same queue with the same [`TickPriority`].

```rust
pub fn schedule_block_tick(self, host: &mut dyn ServerHost, pos: [i32;3], block: BlockKey, delay: i32, priority: TickPriority) -> Result<bool, LevelWriteError>;
```

### `schedule_fluid_tick`

Side: server.
Queue a tick of `fluid` at `pos` in `delay` game ticks
(`ScheduledTickAccess.scheduleTick(pos, fluid, delay, priority)`), the queue
`level_fluid_tick`'s due tick comes from. Results as for `schedule_block_tick`, one tick
per fluid and position; `Ok(false)` also for a fluid with no world form.

```rust
pub fn schedule_fluid_tick(self, host: &mut dyn ServerHost, pos: [i32;3], fluid: FluidKey, delay: i32, priority: TickPriority) -> Result<bool, LevelWriteError>;
```

### `sea_level`

Side: server.
`Level.getSeaLevel`: 63 in the Overworld, 32 in the Nether, 0 in the End; for a level of the
noise generator the `sea_level` of its noise settings (a data pack's too, when it replaces
them), for a superflat level -63 regardless of noise settings (a mod's explicit
`DimensionSettings::sea_level` still wins), for another level the `sea_level` its
`DimensionSettings` gave, else 63. This is the value the level reports and the game uses for
mob spawning and behaviour, rain and snow, and maps; terrain and aquifers use the generator's
own sea level instead. Superflat's value is -63, a sea-level value and not a water-placement
rule: it fills its configured layers. None for a stale handle and on a client.

```rust
pub fn sea_level(self, host: &dyn Host) -> Option<i32>;
```

### `seed`

Side: server.
The world's seed (`WorldOptions.seed`), as `/seed` shows it.

```rust
pub fn seed(self, host: &dyn Host) -> Option<i64>;
```

### `send_block_updated`

Side: server.
Tell the clients the block at `pos` changed (`Level.sendBlockUpdated`): its state and
block entity data are sent again at the end of the tick, without writing anything, for
a mod that changed what a block shows by other means than a block write. False, with
nothing queued, for a stale or parked handle, a client, and an unloaded or out-of-height
position. True with no player to notify (no one is in the level) when the position is
valid: the chunk is marked changed and nothing is sent.
Inside a transaction this waits for the root commit; abort publishes no notice.
Outside a transaction this executes immediately. True means accepted or queued,
not already delivered.

```rust
pub fn send_block_updated(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `send_particles`

Side: server.
Sends `count` particles around `at` to the players in this level
within 32 blocks, as `ServerLevel.sendParticles` does: each offset is
a Gaussian times `spread`, and `speed` scales their motion (a zero
count sends one particle moving along `spread`). Block particle types
need `state`; item particles need `options.item_stack` (validated against
the item registry and stack limits). Trail and vibration remain unsupported.
A custom particle uses its registered stream codec and is sent only to Sunrise
clients. The receiving factory reads the same decoded value for every spawn.
True means queued, not drawn.
The request joins the innermost open transaction in the level active at the call, and waits
for that level's outermost commit in journal order. An abort discards it. Delivery uses the
level named by the request, even if parked.

```rust
pub fn send_particles(self, host: &mut dyn ServerHost, options: &ParticleOptions, state: Option<BlockState>, at: [f64;3], spread: [f64;3], speed: f64, count: i32) -> bool;
```

### `send_particles_batch`

Side: server.
Sends the same particle effect around each entry of `positions`, in slice order,
including repeated positions. Each sends a separate packet to players in the named
level whose block centre is strictly less than 32 blocks away, as in
`ServerLevel.sendParticles`. There is no limit on the number of positions.

Uses the same validation as `LevelRef::send_particles`. If any position or shared
argument is invalid, nothing is queued and the call returns false. An empty slice
returns true without checking the particle arguments or queueing anything, but a
stale or unknown level or a call on the logical client is still refused.
True means accepted, not that a player received or drew any particles.

The requests join the innermost open transaction in the level active at the call.
They wait for that level's outermost commit in journal order and are discarded on
abort. Delivery uses the level named by the request, even if parked.

```rust
pub fn send_particles_batch(self, host: &mut dyn ServerHost, options: &ParticleOptions, state: Option<BlockState>, positions: &[[f64;3]], spread: [f64;3], speed: f64, count: i32) -> bool;
```

### `set_appearance`

Side: server.
Set or clear the appearance the block at `pos` presents to its neighbours (`None` clears).
A connected-texture rule that reads a neighbour at `pos` reads `appearance.state` in
place of the neighbour's own state when a side of `pos` that faces the drawn block is in
`appearance.faces`: NeoForge's `BlockState.getAppearance`, with its directional part as
data. A copycat publishes its material this way.

The appearance affects connected textures only: not culling, light, collision, selection
or the block's own model. It stays a known residual that one mask cannot express the
checks Create's copycat steps and panels also make on the neighbour's offset along the
facing axis.

It follows the connection group's rules because it lives in the same cell: derived visual
state, never saved, synced to negotiated clients with the cell, cleared when the block is
replaced by a different block (a same-block state change keeps it), counted in the same
per-client cell limit, and part of open `Host` transactions. A change remeshes the cell's
section and its borders. Returns `Ok(true)` if the stored appearance changed, and
`Ok(false)` as `set_connection_group` does, or when the state is not a known block state.
Errors as `set_connection_group`.

```rust
pub fn set_appearance(self, host: &mut dyn ServerHost, pos: [i32;3], appearance: Option<Appearance>) -> Result<bool, LevelWriteError>;
```

### `set_biome`

Side: both.
Set the biome of the 4x4x4 cell holding `pos` to `biome` (`minecraft:plains`), as
`/fillbiome` does for one cell. False for a refused write, a stale or parked handle, a
client, an unknown biome and an unchanged cell.
Tentative reads see the new cells inside a transaction. Abort restores the cells
without publishing. Saving, remeshing and resending wait for the outermost commit,
once per column. Outside a transaction they run immediately.

```rust
pub fn set_biome(self, host: &mut dyn ServerHost, pos: [i32;3], biome: &str) -> bool;
```

### `set_block`

Side: server.
Set a block (`Level.setBlock`). Stale/unavailable levels and invalid states return
typed errors without mutation. Ok(false) means vanilla refused an unchanged,
unloaded or out-of-height write. Notification follows the supplied update flags.
Inside a transaction in this level, replacement effects wait for that level's
outermost commit. The server uses the block entity as it was at replacement,
including earlier edits. A direct write joins its resident row's drops before removing
the row and notifying neighbors. A join listener can replace the same position again
without dropping stacks that already belong to the first replacement's drops.
The first write only removes the original row; it leaves the listener's replacement
block entity, its contents and its saved data intact, even at the same block state.
A new block entity does not inherit the original's saved tag, including its lock.
A strict bulk edit at the same position does not change which row this write removes.
Aborting restores the original state and undoes those edits.

```rust
pub fn set_block(self, host: &mut dyn ServerHost, pos: [i32;3], state: BlockState, flags: BlockUpdateFlags) -> Result<bool, LevelWriteError>;
```

### `set_block_property`

Side: server.
Set property `key` to `value` on the block at `pos` through `Level.setBlock`,
using the supplied update flags. Preserves the block entity. Returns `Ok(false)`
for a missing property or value, an unchanged state or a refused position.
A parked level cannot be written while a Host transaction is open.

```rust
pub fn set_block_property(self, host: &mut dyn ServerHost, pos: [i32;3], key: &str, value: &str, flags: BlockUpdateFlags) -> Result<bool, LevelWriteError>;
```

### `set_break_progress`

Side: server.
Send `ServerLevel.destroyBlockProgress` in this level: stages 0..9 show a crack,
any other stage removes it. A machine uses a stable negative breaker id.
Inside a transaction, notices wait for the root commit in call order; abort publishes
no notice. Outside a transaction this executes immediately. True means accepted or
queued, not already delivered.

```rust
pub fn set_break_progress(self, host: &mut dyn ServerHost, breaker: i32, pos: [i32;3], progress: i32) -> bool;
```

### `set_client_break_progress`

Side: client.
Show or clear the crack of `breaker` on the block at `pos` in this client's own view
(`LevelRenderer.destroyBlockProgress`): stages 0..9 show a crack, any other stage removes
it. Nothing is sent to the server or to other players, and a crack not updated for 400
ticks goes away. False for a stale or foreign level or before login.

```compile_fail
use mod_api::{LevelRef, ServerHost};
fn wrong_side(level: LevelRef, host: &mut dyn ServerHost) {
    level.set_client_break_progress(host, -1, [0, 64, 0], 3);
}
```

```rust
pub fn set_client_break_progress(self, host: &mut dyn ClientHost, breaker: i32, pos: [i32;3], progress: i32) -> bool;
```

### `set_clock_time`

Side: server.
Sets the time of the level's own clock (its dimension type's `default_clock`, the one
`level_clock_time` reads) to `time` ticks, as `/time set <time>` run in that level does:
`time_skip` (cause `mod`) fires first and a mod can keep the old time, and the clock's
fraction of a tick restarts. Players see the new time with the next time sync. A time
the clock already shows is true and changes nothing. False for a negative time, a level
without a default clock, a stale handle, a client, and when a mod kept the old time.

```rust
pub fn set_clock_time(self, host: &mut dyn ServerHost, time: i64) -> bool;
```

### `set_connection_group`

Side: server.
Set or clear the mod-published connection group at `pos` (any `u64`, including `0`; `None`
clears). Connected-texture rules with `"connect_group": true` join two neighbours only when
both hold the same group; blocks with no group join nothing.

Returns `Ok(true)` if the stored group changed, or `Ok(false)` if it was already `group`,
`pos` is in an unloaded chunk or outside the level's vertical bounds, or the cell is
currently locked by an in-flight carrier transfer fence. Refuses with
`Err(LevelWriteError::Stale)` for a stale handle and `Err(LevelWriteError::Unavailable)`
on a client, parked level, or outside the world phase.

Connection groups are derived visual state and **never saved to disk**. A negotiated
client receives the cell's current authoritative block state with its group, including
in viewed levels. If only the group would be sent, a current block update goes first in
the same bundle, only to negotiated clients. To keep block-entity-backed groups across
reloads, republish them from `block_entity_on_load` (when `HostSide::Server`). Otherwise,
record loaded chunks in `chunk_load` and publish on the next server tick. Changing a
block's state properties on the same block (or weathering a copper chest / copper golem
statue) preserves the group; replacing it with a different block (or air) clears it
automatically.

Participates in open `Host` transactions: tentative writes are visible immediately,
synced on root commit, and restored silently on abort.

```rust
pub fn set_connection_group(self, host: &mut dyn ServerHost, pos: [i32;3], group: Option<u64>) -> Result<bool, LevelWriteError>;
```

### `set_game_rule`

Side: server.
Sets game rule `rule` (`minecraft:keep_inventory` or `keep_inventory`) to `value`, as
`/gamerule <rule> <value>` does (`GameRules.set` and `MinecraftServer.onGameRuleChanged`):
the world follows it (`advance_time` freezes the clocks), `game_rule_changed` fires with
no actor, and the players' clients get the rules they show. The rules are the world's,
so any open level's handle sets them. True also when the rule already had the value.
False for an unknown rule, a value of the other kind or outside the rule's range, a
stale handle and a client.

```rust
pub fn set_game_rule(self, host: &mut dyn ServerHost, rule: &str, value: GameRuleValue) -> bool;
```

### `set_map_data`

Side: server.
Repaint map `id` with `colors` (128 by 128 colour ids, row by row), pixel by pixel as
`MapItemSavedData.setColor` does: each changed pixel marks the map to save, to redraw and
to send to the players carrying or framing it. True when a pixel changed. False for
another length, a stale handle, a client and a map id nothing made.

```rust
pub fn set_map_data(self, host: &mut dyn ServerHost, id: i32, colors: &[u8]) -> bool;
```

### `set_placed_by`

Side: server.
Run `Block.setPlacedBy` on the block currently at `pos`, without a placer. `stack` is
a detached item value (`None` is the empty stack); the block may inspect its components.
Write the initial state and load any block entity data before calling. Vanilla's part can
write companion cells and produce block-specific effects, but does not load stack NBT.
The block's subscribed `BlockPart::set_placed_by` runs after vanilla's work, with
the same read-only stack and no placer. This does not notify the item's part.
`Ok(false)` at an unloaded or out-of-height origin or on carrier-transfer refusal.
The fence check covers the origin and cells the callback writes directly, including
companions; neighbour updates follow the level's normal rules.
Stale or unavailable levels and invalid stacks return typed errors before any effects.
A placement that would summon a wither is refused while a Host transaction is open.

```rust
pub fn set_placed_by(self, host: &mut dyn ServerHost, pos: [i32;3], stack: Option<&ItemStack>) -> Result<bool, LevelWriteError>;
```

### `set_respawn_data`

Side: server.
`LevelData.setRespawnData(RespawnData.of(level, ..))`, as `/setworldspawn` run in this
level does: the world spawn moves to `pos` in this handle's level, facing `yaw` (wrapped
to -180..180) and `pitch` (clamped to -90..90), a player whose own respawn point was the
old world spawn follows it, and `spawn_change` fires. False for a stale handle, a client,
a non-finite angle and a position outside the spawnable bounds.

```rust
pub fn set_respawn_data(self, host: &mut dyn ServerHost, pos: [i32;3], yaw: f32, pitch: f32) -> bool;
```

### `set_spawn_flags`

Side: server.
Sets which categories the level's natural spawning may spawn
([`SpawnFlags`]), from the next spawn pass on. Kept and refused as
`set_spawn_limits`.

```rust
pub fn set_spawn_flags(self, host: &mut dyn ServerHost, flags: SpawnFlags) -> bool;
```

### `set_spawn_limits`

Side: server.
Sets the level's natural spawning limits ([`SpawnLimits`]), from the next
spawn pass on. They hold until the world closes, while the level is
parked and across its closing and opening again, and are not saved: the
world opens with vanilla's, so a mod sets its own in `level_load`. Mobs
already in the level stay. False, with nothing set, on a client and for
a stale handle or a level that isn't open.

```rust
pub fn set_spawn_limits(self, host: &mut dyn ServerHost, limits: SpawnLimits) -> bool;
```

### `set_weather`

Side: server.
Sets the server-wide weather parameters (`MinecraftServer.setWeatherParameters`).
`level` names the origin and may be any resident level, including a parked one.
The clear timer takes `clear_ticks`, and both rain and thunder timers take
`weather_ticks`, as signed values without command parsing. Rain and thunder fade
toward the given states; `set_weather_levels` sets their strength immediately.
Returns `false` for an invalid level (including on a client) or when `weather_change`
vetoes the whole write. Refusals and vetoes are logged. A nested write skips callbacks
already running on this thread. A veto does not undo a listener's other writes.

```rust
pub fn set_weather(self, host: &mut dyn ServerHost, clear_ticks: i32, weather_ticks: i32, raining: bool, thundering: bool) -> bool;
```

### `set_weather_levels`

Side: server.
How strong the rain and thunder are now (`Level.setRainLevel`, `setThunderLevel`),
each clamped to 0 to 1 (including infinities) and set without fading on the
named resident level, even if it is parked. `ServerLevel.advanceWeatherCycle`
moves the strengths by 0.01 per normal tick toward the server-wide weather.
Does not fire `weather_change`. Returns `false` and logs the refusal for NaN,
a stale handle, a closed level or a client.

```rust
pub fn set_weather_levels(self, host: &mut dyn ServerHost, rain: f32, thunder: f32) -> bool;
```

### `set_world_border_center`

Side: server.
Sets the named level's border center (`WorldBorder.setCenter`). Finite centers
aren't subject to `/worldborder center`'s argument range: the extent itself clips
its edges to the absolute bounds. Every successful write notifies the level's
watchers and fires `world_border_center_changed`, including equal-value writes.
A nested write skips callbacks for this hook already running on this thread.
Returns `false` and logs the refusal for invalid geometry, a stale handle,
a closed level or a client.

```rust
pub fn set_world_border_center(self, host: &mut dyn ServerHost, center: [f64;2]) -> bool;
```

### `set_world_border_damage`

Side: server.
Sets the named level's border damage and safe zone (`WorldBorder.setDamagePerBlock`
and `setSafeZone`). Accepts signed finite values. These settings aren't sent to
clients. Returns `false` and logs the refusal for a non-finite value, a stale handle,
a closed level or a client.

```rust
pub fn set_world_border_damage(self, host: &mut dyn ServerHost, per_block: f64, safe_zone: f64) -> bool;
```

### `set_world_border_size`

Side: server.
Sets the named level's border size at once when `ticks <= 0` (`WorldBorder.setSize`),
or starts a timed change from its current size (`WorldBorder.lerpSizeBetween`).
Accepts finite sizes with a valid extent: after clipping the edges to the
absolute bounds and rounding them out as in `WorldBorder.StaticBorderExtent`,
`Shapes.box` requires the minima not to exceed the maxima. The command's size
range does not apply.
Every success notifies the level's watchers and fires `world_border_bounds_changed`,
including equal-value writes. A timed write to the current size sends a lerp notice
but does not start a moving extent. A nested write skips callbacks for this hook
already running on this thread. Returns `false` and logs the refusal for invalid
geometry, a stale handle, a closed level or a client.

```rust
pub fn set_world_border_size(self, host: &mut dyn ServerHost, size: f64, ticks: i64) -> bool;
```

### `set_world_border_warning`

Side: server.
Sets the named level's border warning distance (blocks) and time (ticks) through
`WorldBorder.setWarningBlocks` and `setWarningTime`. Accepts signed values and sends
each setting to that level's watchers, even if the values are unchanged. Returns
`false` and logs the refusal for a stale handle, a closed level or a client.

```rust
pub fn set_world_border_warning(self, host: &mut dyn ServerHost, distance: i32, ticks: i32) -> bool;
```

### `should_tick_blocks_at`

Side: server.
`Some(true)` when scheduled blocks, block events and block entities can tick here:
a resident, in-bounds position with block-ticking tickets and no pending entities.
`Some(false)` for unloaded or out-of-bounds positions, tickets that forbid ticking,
or a chunk waiting for its entities. With no ticket system, resident in-bounds
chunks with no pending entities tick; an active but empty ticket system permits none.
`None` for stale handles, a client or a level not currently in place. Parked
levels cannot answer because the live ticket state belongs to the level in place.
Does not load chunks. Each call shares the ticket map through a reference count
and borrows the pending-entity set without copying it or allocating a memo table.

```rust
pub fn should_tick_blocks_at(self, host: &dyn Host, pos: [i32;3]) -> Option<bool>;
```

### `signal`

Side: server.
How strongly the block at `pos` powers the block on its `direction` side, power it
conducts included (`SignalGetter.getSignal(pos, direction)`, as a block reads its
neighbour `pos` that lies `direction` from it), 0 to 15. None for another level, a stale
handle or a client. Takes a shared host and opens no transaction.

```rust
pub fn signal(self, host: &dyn Host, pos: [i32;3], direction: Direction) -> Option<i32>;
```

### `spawn_entity`

Side: server.
Spawns an entity of `kind` at `pos` in the level, as `spawn` describes
([`EntitySpawn`]): a thrown item projectile (`minecraft:snowball` or a
content thrown type), a mob (`minecraft:zombie` or a content living
type) or a code-declared general type, whichever `spawn.body` says.
Each goes the way the game's own spawns of that family go:

- [`SpawnBody::Thrown`]: `Projectile.spawnProjectile`, the route a
  thrown snowball takes. The owner is set before it joins, as
  `Projectile.setOwner` (hit credit, `Owner`, and the shot keeps clear
  of its owner until it leaves the owner's box); `entity_join_level`
  fires. It carries `item` (`ThrowableItemProjectile.setItem`), checked
  as `ServerHost::spawn_projectile_from_rotation` checks its stack. The
  owner is a player, a mob, a boat or a minecart: the shot needs its
  collision identity to keep clear of it, and any other owner refuses
  the spawn.
- [`SpawnBody::Living`]: `EntityType.spawn` with `reason`, the route
  `/summon` takes: the entity type creates it (its Parts and
  attachments with it, and `entity_constructing`), with a random yaw
  from the level random unless `spawn.rotation` names one, then
  `finalize_spawn` and `finalizeSpawn` with that reason (equipment,
  variants, jockeys), and it joins the level (`entity_join_level`), not
  persistent. In Peaceful, a type disallowed at that difficulty is refused
  before construction. A mob takes no owner. `kind` resolves as `/summon`'s
  (`cow` is `minecraft:cow`); the ender dragon takes its own creation,
  facing `spawn.rotation`'s yaw, and is refused with a velocity or a
  pitch, which it has no state for.
- [`SpawnBody::General`]: a new row of the general type, with a fresh
  UUID and the type's declared payload version, through the insertion
  `/summon` and chunk loading share. The world must enable the type's
  required Minecraft feature flags. The owner is kept on the row and
  saved (`Owner`); [`EntityRef::owner`] reads it back, for the type's
  own tick to skip its shooter and credit its damage. The row's state is
  its attachments: write them on the returned handle in the same
  transaction, and the join and the first tracking snapshot see them.

Velocity is set before the entity joins (`Entity.setDeltaMovement`).
The level's natural spawning limits, spawn flags and spawn rules don't
apply, as they don't to `/summon`; nor does a general type's `summonable`, which is
`/summon`'s alone (`EntityType.canSummon`). The new entity as a handle.
None, with nothing spawned and no random drawn, for a kind that isn't
of `spawn.body`'s family, a position, velocity or rotation that isn't
finite, a position outside the spawnable bounds
(`Level.isInSpawnableBounds`), an unloaded chunk, an owner that is
stale, in another level, given for a mob or without a collision identity
for a thrown spawn, an invalid thrown item, a
stale handle, a level not in place, a client, or exhausted entity ids;
and, with nothing left in the level, a `finalize_spawn` that cancelled
the spawn or an entity a mod kept out. Inside a transaction its join
waits for the root commit, so a mod keeping the entity out is not known
at the call: the handle is returned and reads stale from the commit on.

```rust
pub fn spawn_entity(self, host: &mut dyn ServerHost, kind: &str, pos: [f64;3], spawn: &EntitySpawn) -> Option<EntityRef>;
```

### `spawn_falling_block`

Side: server.
Spawns a falling block (`FallingBlockEntity`) of `state` at `pos` (its bottom centre)
with initial `velocity` (blocks a tick, `Entity.setDeltaMovement`) in the level,
without altering the block at `pos`: it falls, lands and places itself as sand does, or
drops as an item where it cannot. `falling` controls item dropping (`drop_item`) and
anvil-style landing damage (`hurts`, 2 a block fallen up to 40). The live entity keeps
the exact `velocity` (network packets quantize through `LpVec3` on send), accepts any
valid block state including air (which vanilla discards on its first tick in
`FallingBlockEntity.tick`), and imposes no per-level count cap.

Uses the named open server level, including one that is parked. A chunk need not
be loaded, and the call does not load it: section visibility and ticking decide
when the entity becomes active, not whether it can join (`ServerLevel.addFreshEntity`).
In the destination level, the returned handle works before the entity is
discoverable in level lookups.

Returns `Err(LevelWriteError::Stale)` for a stale handle or closed level,
`Err(LevelWriteError::Unavailable)` on a client,
and `Err(LevelWriteError::InvalidState(_))` for an unknown block state.
Returns `Ok(None)` for a non-finite position or velocity, exhausted entity ids,
or a join veto in `entity_join_level`. Outside a transaction in the destination
level, the join decision is made before this call returns. Within that level's
transaction the returned handle is provisional: the join waits for the root commit
and the handle becomes stale on abort or a veto at commit.

```rust
pub fn spawn_falling_block(self, host: &mut dyn ServerHost, state: BlockState, pos: [f64;3], velocity: [f64;3], falling: Falling) -> Result<Option<EntityRef>, LevelWriteError>;
```

### `spawn_flags`

Side: server.
Which categories the level's natural spawning may spawn ([`SpawnFlags`]):
both on until a mod turns one off. Reads parked levels. None on a
client and for a stale handle.

```rust
pub fn spawn_flags(self, host: &dyn Host) -> Option<SpawnFlags>;
```

### `spawn_item`

Side: server.
Spawns `stack` as an item entity at `x y z` (`new ItemEntity(level, x,
y, z, stack)` and `addFreshEntity`): its own random motion (up 0.2, up
to 0.1 either way across), with signed `pickup_delay` ticks before it
can be picked up, as `ItemEntity.setPickUpDelay` at construction
(vanilla passes 10 for a block's drop, 40 for a player's throw, and
32767 for never). None, with nothing
spawned, for an empty stack or an unknown item, a value that isn't
finite, on a client, for a stale handle, a level not in place, or an
item a mod kept out (`entity_join_level`).
Inside a transaction its join waits for the root commit, so a mod keeping the item out is not
known at the call: the handle is returned and reads stale from the commit on.

```rust
pub fn spawn_item(self, host: &mut dyn ServerHost, x: f64, y: f64, z: f64, stack: ItemStack, pickup_delay: i32) -> Result<Option<EntityRef>, StackWriteError>;
```

### `spawn_item_with_motion`

Side: server.
`spawn_item` with the item entity's motion set to
`motion` (blocks a tick), as `new ItemEntity(level, x, y, z, stack,
deltaX, deltaY, deltaZ)`, and the same signed `pickup_delay` ticks
before it can be picked up (`ItemEntity.setPickUpDelay`). None in the
same cases, and for a motion that isn't finite.

```rust
pub fn spawn_item_with_motion(self, host: &mut dyn ServerHost, x: f64, y: f64, z: f64, stack: ItemStack, motion: [f64;3], pickup_delay: i32) -> Result<Option<EntityRef>, StackWriteError>;
```

### `spawn_limits`

Side: server.
The level's natural spawning limits by category ([`SpawnLimits`]):
[`SpawnLimits::VANILLA`] until a mod sets others. Reads parked levels.
None on a client and for a stale handle.

```rust
pub fn spawn_limits(self, host: &dyn Host) -> Option<SpawnLimits>;
```

### `spawn_mob`

Side: server.
Spawns a mob of `kind` (`minecraft:zombie`) at `pos` in the level as
`EntityType.spawn` does with `reason`: the entity type creates it (its
Parts and attachments with it, and `entity_constructing`), with a random
yaw from the level random, then `finalize_spawn` and `finalizeSpawn`
with that reason (equipment, variants, jockeys), and it joins the level
(`entity_join_level`), not persistent, as a natural spawn joins. The same
living route as [`SpawnBody::Living`] through `level_spawn_entity`, at rest. The
level's spawn limits, flags and spawn rules don't apply, as they don't
to `/summon`. The new mob as a handle. None, with nothing spawned, for a
kind that isn't a mob or is disallowed in Peaceful at that difficulty,
a position that isn't finite or is outside the
spawnable bounds (`Level.isInSpawnableBounds`), an unloaded chunk, a
stale handle, a level not in place, a client, a `finalize_spawn` that
cancelled the spawn or a mob a mod kept out.
Inside a transaction its join waits for the root commit, so a mod keeping the mob out is not
known at the call: the handle is returned and reads stale from the commit on.

```rust
pub fn spawn_mob(self, host: &mut dyn ServerHost, kind: &str, pos: [f64;3], reason: SpawnReason) -> Option<EntityRef>;
```

### `state_for_placement`

Side: both.
Ask `Block.getStateForPlacement(BlockPlaceContext)` without placing the block.
The placement-state parts see `block`'s default state, as in a real placement.
A registered answer belonging to another block is returned as given; an unknown
answer falls back to the block's own rule, as in a real placement.
The context is taken as written, with no target or click re-resolution, except that a
`PlacementSource::Directional` context's `replace_clicked` is worked out from the block
at `hit_pos`, as `DirectionalPlaceContext.replacingClickedOnBlock()` is. Nothing is
written, notified or loaded. No additional survival, obstruction or permission check
from `BlockItem.place` runs.
Only the level in play is queried (on a client, the loaded local level). Returns
`Err(PlacementStateError::Stale)` for a stale handle or closed level, and
`Err(PlacementStateError::Unavailable)` for a parked level, an unavailable host or load
phase, or a state that the API cannot represent.
A directional question vanilla throws on is refused, not answered:
`Err(PlacementStateError::NoVerticalLook)` when the block's own rule reads the
placer's vertical look (pointed dripstone), and
`Err(PlacementStateError::ReplacingClickedCycle)` when the clicked block's
`canBeReplaced` asks `replacingClickedOnBlock` (a single slab or a snow layer clicked
with its own item), which is settled before any Part is asked. A Part's answer
replaces the block's rule, so a block whose Part answers is never `NoVerticalLook`.

Returns `Ok(None)` for vanilla's `null`, a part's `Some(None)`, an unknown block
or item key, an unloaded or out-of-bounds destination, or a non-finite hit,
player rotation or `rotation` override. `context.source` selects between player
(`BlockPlaceContext`) and directional (`DirectionalPlaceContext`) placement rules.
`None` in `context.item` means an empty hand.

```rust
pub fn state_for_placement(self, host: &dyn Host, block: BlockKey, context: &PlacementContext) -> Result<Option<BlockState>, PlacementStateError>;
```

### `state_is_suffocating`

Side: both.
`BlockState.isSuffocating(level, pos)` of the supplied `state` at `pos`: the block's own
predicate (`BlockBehaviour.Properties.isSuffocating`) as the level's suffocation rules
bind it, with the level read where the predicate reads it: on the server the open
world's rules, its data packs' `#minecraft:causes_suffocation` included; on the client
the game's built-in rules until the client receives the world's tables
(#6597). The arguments come in `visit_block_shape`'s order,
state then position. The state need not be the block stored there, so a camouflaged
block can ask about the state it shows. A shulker box (`Blocks.shulkerBox`'s predicate)
suffocates unless a `ShulkerBoxBlockEntity` at `pos` is not closed (opening, open or
closing); a block whose collision shape a block entity publishes or a declared offset
moves is tested with its shape at `pos`. A predicate that ignores the level answers as
`BlockStates::is_suffocating`, which reads the same rules. Reads open
server levels (active or parked) and the client's current level; never loads chunks.
None for an unknown state, a stale handle or an unavailable level, an unloaded or
out-of-height `pos`, and collision data that cannot answer (a collision query error, as
`visit_block_shape` returns no boxes for one).

```rust
pub fn state_is_suffocating(self, host: &dyn Host, state: BlockState, pos: [i32;3]) -> Option<bool>;
```

### `strike_lightning`

Side: server.
Strikes lightning at `at`, as summoning a `minecraft:lightning_bolt`
does: it sets fire, hurts and converts what it hits (a pig to a
zombified piglin...) and every player hears the thunder. With
`visual_only` it only flashes and sounds (`setVisualOnly`). The
`lightning_strike` hook hears it first with the cause `mod` and may
cancel it. False for a chunk that isn't loaded or a canceled strike.

```rust
pub fn strike_lightning(self, host: &mut dyn ServerHost, at: [f64;3], visual_only: bool) -> bool;
```

### `structures_at`

Side: server.
`StructureManager.getStructureAt`: as [`LevelRef::structures_with_piece_at`], with the
start's whole bounding box reaching `pos` instead of a piece's, so a position between a
structure's pieces counts.

```rust
pub fn structures_at(self, host: &dyn Host, pos: [i32;3], structure: &str) -> Option<Vec<String>>;
```

### `structures_with_piece_at`

Side: server.
`StructureManager.getStructureWithPieceAt`: the structures `structure` names (an id or a
`#tag`) with a start that one of its pieces reaches `pos` in, by the structure references
of `pos`'s loaded chunk, in their order and without repeats. Empty where none does. None
for a stale level, a client, and a chunk not loaded: never loads or generates chunks.

```rust
pub fn structures_with_piece_at(self, host: &dyn Host, pos: [i32;3], structure: &str) -> Option<Vec<String>>;
```

### `summon`

Side: server.
Spawns an entity of `kind` (`minecraft:item_display`) at `pos` in the
server level `level` names from `nbt` (its compound, as `/summon
<kind> <pos> <nbt>` takes it — vanilla `SummonCommand.createEntity` /
`ServerLevel.tryAddFreshEntityWithPassengers`, passengers included): its
[`EntityRef`]. Routes parked dimensions by handle; returns
`Err(LevelWriteError::InTransaction)` when summoning into a parked
dimension while a Host transaction is open, `Err(LevelWriteError::Stale)`
for a stale or closed level handle, and `Err(LevelWriteError::Unavailable)`
on a client or outside the world phase. Returns `Ok(None)` for a position
outside `/summon`'s bounds, an unloaded chunk, a kind Sunrise cannot load or
admit in Peaceful, exhausted entity ids, or an entity a mod kept out
(`entity_join_level`). If a UUID of the summon tree is already present in
the level, no member of the tree is added and the result is `Ok(None)`.
Inside a transaction its join waits for the root commit, so a mod keeping
it out is not known at the call: the handle is returned and reads stale
from the commit on.

```rust
pub fn summon(self, host: &mut dyn ServerHost, kind: &str, pos: [f64;3], nbt: Compound) -> Result<Option<EntityRef>, LevelWriteError>;
```

### `tick_rate`

Side: client.
The displayed level's configured ticks per second (`ClientLevel.tickRateManager().tickrate()`),
unchanged by freezing or slow frames. None for any other level, a stale handle, outside a
client level, or on the server. Returns `Err(LevelReadError::Unavailable)` when the
host cannot read a client level.

```rust
pub fn tick_rate(self, host: &dyn Host) -> Result<Option<f32>, LevelReadError>;
```

### `update_from_neighbour_shapes`

Side: server.
The state `state` takes at `pos` once it is fitted to the blocks around it
(`Block.updateFromNeighbourShapes`): a fence gets its connections, a stair its corner, a
water-logged block its fluid tick. Nothing is written, so a state placed by code is
fitted before `level_set_block` writes it; the ticks the neighbours' shapes ask for
are queued, as vanilla's do. Neighbours that are not loaded read as air. Stale or
unavailable levels and invalid states return typed errors; a position outside the
world or not loaded gives `state` back unchanged.

```rust
pub fn update_from_neighbour_shapes(self, host: &mut dyn ServerHost, pos: [i32;3], state: BlockState) -> Result<BlockState, LevelWriteError>;
```

### `update_neighbors`

Side: server.
Tell the neighbours of `pos` that a block changed there, as vanilla's own writes do:
`Neighbours` (`Level.updateNeighborsAt`: a lever's or a button's own block, and the one
it is attached to, when the signal it gives changes), `NeighboursExcept(direction)`
(`updateNeighborsAtExceptFromFacing`: a diode's front) or `OutputSignal`
(`updateNeighbourForOutputSignal`: the comparators beside it, when its comparator output
changes without its state changing). `source` is the state whose block vanilla passes as
the one that changed. Typed errors refuse stale/unavailable levels or invalid states
without mutation; Ok(false) means an unloaded or out-of-height position.

```rust
pub fn update_neighbors(self, host: &mut dyn ServerHost, pos: [i32;3], source: BlockState, update: NeighbourUpdate) -> Result<bool, LevelWriteError>;
```

### `visit_all_entities`

Side: server.
Visit members of the server level's entity lookup (`ServerLevel.getAllEntities`),
including spectators and entities outside any spatial query. Dragon parts are not
lookup members. Entities in hidden sections and vehicles being removed are skipped.

The visitor can make shared reads on the same host, including another visit.
No residency guard is held while it runs. Return `ControlFlow::Break(())` to stop;
the visit returns `Ok(ControlFlow::Break(()))`. Returning `Continue(())` for every
member gives `Ok(ControlFlow::Continue(()))`, including when there are no members.

This does not build a result list. It walks eligible lookup members lazily in
admission order, skipping any member that cannot resolve (matching
`ServerLevel.getAllEntities` and [`LevelRef::visit_entities_in`]), and stops
immediately when `visit` returns `ControlFlow::Break(())` without touching later
members.

A stale level returns [`LevelReadError::Stale`]. A parked level or a call
outside server world access returns [`LevelReadError::Unavailable`]. Neither
calls the visitor. If you need to write through the host, collect the handles
you need and use them after the visit.

Order is lookup admission order, preserved across temporary extraction;
removal and re-admission moves an entity to the end. An entity spawned
during play is admitted as it spawns, even when its id comes later. A
chunk's entities join in the order it stored them: section by section,
each in the order its entities entered it, as vanilla stores them. A
server section crossing is recorded as the entity moves
(`Callback.onMove`), whether or not a mod listens: a move out and back is
two crossings, and a passenger enters after its vehicle. Minecarts,
boats, projectiles, items, primed TNT, falling blocks, fireworks, orbs and
the other server entities that report after their own update count
several moves within one tick as one, from where it was to where it
ended; a block piston's push is recorded only while a mod listens to
`entity_entering_section`. Entities kept outside the residency families
(lingering potion clouds, lightning bolts, eyes of ender) are not
members.

```rust
pub fn visit_all_entities(self, host: &dyn Host, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_block_collision`

Side: both.
Visit the block's empty-context collision shape (`BlockState.getCollisionShape`,
`VoxelShape.forAllBoxes`). Each box is block-local
`[min_x, min_y, min_z, max_x, max_y, max_z]`. Returning `Break(())` stops the
walk and is returned to the caller. No chunk is loaded and an unloaded block
or unavailable shape yields no boxes. Works in resident server levels and
the client's current and viewed levels.

```rust
pub fn visit_block_collision(self, host: &dyn Host, pos: [i32;3], visit: &mut dyn FnMut([f64;6]) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_block_collisions`

Side: both.
Visit intersecting block collision shapes in `CollisionGetter.getBlockCollisions`
order, with an empty collision context, without entities or the world border.
`aabb` is `[min_x, min_y, min_z, max_x, max_y, max_z]`. Each borrowed shape is
in world coordinates and is not clipped to `aabb`. Clone it only if it must outlive
the callback.

Reads the named world, including a parked server level or a viewed client level.
Skips missing chunks without loading them. `Some(Continue(()))` means the scan
finished, including when empty; `Some(Break(()))` stops at the visitor's first
break with no further reads. `None` means invalid bounds (including ones outside
vanilla `Cursor3D`'s positive signed-int domain), unavailable world access (such as
a stale handle), or a query error. On a query error, earlier visits stand.

```rust
pub fn visit_block_collisions(self, host: &dyn Host, aabb: [f64;6], visit: &mut dyn FnMut(&VoxelShape) -> std::ops::ControlFlow<()>) -> Option<std::ops::ControlFlow<()>>;
```

### `visit_block_shape`

Side: both.
Visit the supplied state's block-local outline, collision or visual boxes at `pos`,
with an empty context (`BlockState.getShape` / `getCollisionShape` /
`getVisualShape`). The state need not be the block stored there; level-dependent
shapes still read the real level. Pass `block_state(host, pos)` to query the
state at that position. Interaction, occlusion and support shapes are not exposed. Reads open server levels and the current client level.
Returns None for an unknown state, a stale handle or an unavailable level.
Collision errors return no boxes.
A visitor break ends the walk immediately.

```rust
pub fn visit_block_shape(self, host: &dyn Host, state: BlockState, pos: [i32;3], kind: BlockShapeKind, visit: &mut dyn FnMut([f64;6]) -> core::ops::ControlFlow<()>) -> Option<core::ops::ControlFlow<()>>;
```

### `visit_columns`

Side: server.
Visit each column's height on `heightmap`, server-side biome JSON water colour
(`BiomeSpecialEffects.waterColor`, `0xRRGGBB`), and the complete [`BlockState`] values
from `below` blocks under to `above` blocks from that height (bottom first; air outside
the chunk's vertical range). Unloaded columns yield `None` without loading chunks.

Colormap-derived grass and foliage tints are client-side only: read blended tints on
the client with [`BlockAndTintGetter::block_tint`] in block tint callbacks or
`ClientHost::biome_tint` in other client hooks.

Works on active and parked server levels. `range` is `(below, above)`; `below + above`
must be `1..=level_height` (the dimension's build height, `LevelHeightAccessor.getHeight`).
No column-count or total-block cap applies: columns stream one at a time, and returning
`ControlFlow::Break(())` stops before sampling later columns. The visitor can make
shared reads on the same host.

Returns `Ok(ControlFlow::Break(()))` if stopped or `Ok(ControlFlow::Continue(()))` after
all input columns. Returns `Err(LevelReadError::Stale)` for a stale handle or closed
level, and `Err(LevelReadError::Unavailable)` on a client, outside server world access,
when `range` is empty or exceeds the level's build height, or when block-state
conversion is unavailable. Refusals do not call `visit`.

```rust
pub fn visit_columns(self, host: &dyn Host, columns: &[(i32, i32)], heightmap: Heightmap, range: (u32, u32), visit: &mut dyn for<'a>FnMut((i32, i32), Option<ColumnSlice<'a>>, ) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_datapack_entries`

Side: both.
Visit borrowed entry IDs (`addon:fire`) of a datapack registry in lexical order. The
published set stays pinned for the whole visit; no registry lock is held during `visit`.
Copy an ID inside `visit` to retain it. Return `ControlFlow::Break(())` to stop early
(`Ok(Break(()))`); `Continue(())` visits the next ID.

On the logical server, both the active dimension and any loaded parked dimension are
accepted, matching vanilla `Level.registryAccess()`. On a client these are the entries the
server last sent, and a declared registry omitted from the snapshot is empty. In
`client_level_load` the entering level reads its own configuration; in `client_level_unload`
the retiring level still reads its old configuration even if the next has already arrived.
`Ok(Continue(()))` means the visit completed, including for an empty registry.
A missing set, unknown registry, or stale or unloaded level returns
[`DatapackReadError::UnknownRegistry`]. A host without a world backend
returns [`DatapackReadError::Unavailable`]. Neither calls `visit`. Reads nothing from disk.

```rust
pub fn visit_datapack_entries(self, host: &dyn Host, registry: &str, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, DatapackReadError>;
```

### `visit_entities_in`

Side: both.
Visit readable entities whose bounding boxes intersect this box (`Level.getEntities`).
Face-only contact does not intersect. Inverted bounds are swapped on each axis,
as in vanilla's `AABB`.

The visitor can make shared reads on the same host, including another visit.
No residency guard is held while it runs. Return `ControlFlow::Continue(())`
to keep visiting; `ControlFlow::Break(())` stops before checking any later match.
The result is `Ok(ControlFlow::Continue(()))` on completion (including an empty
query) or `Ok(ControlFlow::Break(()))` on an early stop. No result list is built.
Collect the handles you need only if you need them after the visit, for example
to write through the host.

A stale level returns [`LevelReadError::Stale`]. Non-finite bounds, a parked
server level, a client that has not logged in or is not displaying this level,
or unavailable world access return [`LevelReadError::Unavailable`]. A refused
visit does not call the visitor. A server hook visits a parked level with
[`LevelRef::visit_entities_in_parked`].

Ordinary entities are visited in level section order, and in entry order within
each section. This includes block, item and text displays on both sides, as well as
the client's own player if not spectating and placed non-spectator guests on the
server. The dragon's intersecting parts come last, in vanilla part-table order.

Displays have zero-sized physical boxes: their position must be strictly between
the query's faces on all axes. The client uses the display's current tick position
after movement interpolation, not the last destination or its render culling box.
Ordinary crosshair picking still ignores displays.

Unresolved handles, including held-out server entities, and entities in hidden
server sections are skipped. Eyes of ender and leash knots are not visited. The projectile
list is visible during `projectile_impact`, including live owners of hits that would consume them.

```rust
pub fn visit_entities_in(self, host: &dyn Host, min: [f64;3], max: [f64;3], visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_entities_in_parked`

Side: server.
[`LevelRef::visit_entities_in`] for any open server level, the one in place or a parked
one (`server.getLevel(key).getEntities(...)` on a level no player is in): the same
entities, order, skips and refusals, each given with its position (`Entity.position`),
which reads of a parked entity's handle don't answer. A parked level is put in place for
the visit and back after it, as `/execute in` does; its unloaded chunks stay unloaded and
hold no visited entity. The visitor cannot reach the host: collect what you need, then
pass the handles to [`EntityRef::teleport_to_level`] or [`EntityRef::discard`], which
move or remove an entity of a parked level in that level.

A stale handle or a level that isn't open (nobody entered it and nothing opened it)
returns [`LevelReadError::Stale`]. A client, non-finite bounds, or a parked level while a
Host transaction is open return [`LevelReadError::Unavailable`]. A refused visit does
not call the visitor.

```rust
pub fn visit_entities_in_parked(self, host: &mut dyn ServerHost, min: [f64;3], max: [f64;3], visit: &mut dyn FnMut(EntityRef, [f64;3]) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_experience_orbs`

Side: server.
Visit experience orbs in `level` whose bounding boxes intersect `min`..`max`
(`Level.getEntities(EntityTypeTest.forClass(ExperienceOrb.class), box, ...)`),
in the level's order, without building a list. Face-only contact does not
intersect, and inverted bounds are swapped on each axis as in vanilla's
`AABB`. Orbs with `count == 0`, held-out orbs, and orbs pending removal are
skipped. Works on both active and parked server levels.

The visitor can make shared reads on the same host (including
[`ExperienceOrbRef::value`], [`ExperienceOrbRef::count`], and
[`ExperienceOrbRef::age`]). Return `ControlFlow::Continue(())` to keep
visiting or `ControlFlow::Break(())` to stop early. Returns
`Err(LevelReadError::Stale)` for a stale level and
`Err(LevelReadError::Unavailable)` on a client, outside world access, or for
non-finite bounds, without calling the visitor.

```rust
pub fn visit_experience_orbs(self, host: &dyn Host, min: [f64;3], max: [f64;3], visit: &mut dyn FnMut(ExperienceOrbRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_forced_chunks`

Side: server.
Visit the level's force-loaded chunk positions in `/forceload query` order (signed
packed chunk position). An empty set completes without a call. Return `Break(())` to
stop. A stale level returns `Stale`; an unreadable side or backend returns `Unavailable`.

```rust
pub fn visit_forced_chunks(self, host: &dyn Host, visit: &mut dyn FnMut([i32;2]) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_game_rules`

Side: server.
Visit the world's available game rules (`GameRules.availableRules`) with their borrowed
namespaced IDs and typed values (`max_minecart_speed` only with minecart improvements).
Return `Break(())` to stop. A gone or reopened level returns `Stale`; an unreadable
side or phase returns `Unavailable`.

```rust
pub fn visit_game_rules(self, host: &dyn Host, visit: &mut dyn FnMut(&str, GameRuleValue) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_loaded_chunks`

Side: server.
Visit the resident chunks of an open server level by chunk x then z. Loads nothing.
A stale level returns `Stale`; an unreadable side or backend returns `Unavailable`.
Return `Break(())` to stop or `Continue(())` to finish, including for an empty level.

```rust
pub fn visit_loaded_chunks(self, host: &dyn Host, visit: &mut dyn FnMut(ChunkRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_map_data`

Side: server.
Map `id`'s saved data (`ServerLevel.getMapData(new MapId(id))`): read from memory, or
from `data/minecraft/maps/<id>.dat` when nothing has loaded it yet, without keeping it.
Maps belong to the world, not to a level. Calls `visit` once on `Ok(Some(()))`, lending
the dimension and pixels for the call only. Copy them inside `visit` to retain them.
A missing map returns `Ok(None)`. A retired level or world generation returns
[`LevelReadError::Stale`]; a client or an absent backend
returns [`LevelReadError::Unavailable`]. None of these calls the visitor.

```rust
pub fn visit_map_data(self, host: &dyn Host, id: i32, visit: &mut dyn FnMut(MapState<'_>)) -> Result<Option<()>, LevelReadError>;
```

### `visit_mod_forced_chunks`

Side: server.
Visit the chunk tickets `controller` holds in the level, in ticket order, with their
owner, chunk position and natural-spawning flag. Return `Break(())` to stop. The
registry-issued handle authorizes this read regardless of the current callback owner.
A stale level returns `Stale`; an unreadable side or backend, or an invalid handle
(including one from another registration table), returns `Unavailable`. An empty
set completes without a call.

```rust
pub fn visit_mod_forced_chunks(self, host: &dyn Host, controller: TicketController, visit: &mut dyn FnMut(TicketOwner, [i32;2], bool) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_online_players`

Side: server.
Visit `ServerLevel.players` in level player order, without building a list.
In the active level, the local or acting player comes first, then the placed
guests in server order. A parked level has only its placed guests. Each
resolvable player is visited once under their own UUID. Fake players and
players displaced by a nested guest turn are skipped.

The visitor can make shared reads on the same host. Return `ControlFlow::Continue(())`
to keep visiting or `ControlFlow::Break(())` to stop. The visit returns
`Ok(ControlFlow::Break(()))` if stopped or `Ok(ControlFlow::Continue(()))` on
completion, including a level with no players. A stale level returns
[`LevelReadError::Stale`]; a client or unavailable world access returns
[`LevelReadError::Unavailable`]. Neither error calls the visitor. Collect
the players you need up front if you need mutable host access afterwards.

```rust
pub fn visit_online_players(self, host: &dyn Host, visit: &mut dyn FnMut(PlayerRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_raids`

Side: server.
Visits every raid in the level's `Raids` map in its iteration order, including stopped
raids until their next tick. Return `ControlFlow::Break(())` to stop; `Ok(Continue(()))`
means the visit completed, including an empty map. A stale level or unavailable raid
map returns a [`LevelReadError`] without calling the visitor.

```rust
pub fn visit_raids(self, host: &dyn Host, visit: &mut dyn FnMut(RaidRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `visit_structure_template`

Side: server.
Reads structure template `id` (`mymod:hut`, found as `StructureTemplateManager.get` finds
it: the world's saved structures, then the game's and the mods' own) as `/place template`
would place it at `at` with `rotation` and `mirror` in this server level (active or
parked), without placing anything. Lends each transformed block as a
[`StructureTemplateBlockView`] in vanilla placement order (full blocks, the others, then
those with a block entity, each by y, x, z), from the palette `/place template` picks at
`at`, stopping early on [`core::ops::ControlFlow::Break`], and returns the rotated
template size. No processor runs and template entities are omitted. Refuses before
visiting with a typed [`StructureTemplateError`].
API @API:structure_template@.

```rust
pub fn visit_structure_template(self, host: &mut dyn ServerHost, id: &str, at: [i32;3], rotation: StructureRotation, mirror: StructureMirror, visit: &mut dyn for<'a>FnMut(StructureTemplateBlockView<'a>) -> core::ops::ControlFlow<()>) -> Result<[i32;3], StructureTemplateError>;
```

### `visit_surface_heights`

Side: both.
Visit each column's height by `heightmap` (`LevelReader.getHeight(type, x, z)`) in
input order: one above the highest block that counts on that map, or `None` for a
column whose chunk is not loaded. Never loads or generates chunks.

Works on active and parked server levels and on the client's current open level.
No column-count cap applies. The visitor can make shared reads on the same host.
Return `ControlFlow::Continue(())` to keep visiting or `ControlFlow::Break(())` to
stop before sampling later columns. Returns `Ok(ControlFlow::Break(()))` if stopped
or `Ok(ControlFlow::Continue(()))` after every input column (including an empty slice).
Returns `Err(LevelReadError::Stale)` for a stale handle or closed level, and
`Err(LevelReadError::Unavailable)` when world reads are unavailable (such as outside
an open world or on a foreign client dimension). Refusals do not call `visit`.

```rust
pub fn visit_surface_heights(self, host: &dyn Host, columns: &[(i32, i32)], heightmap: Heightmap, visit: &mut dyn FnMut((i32, i32), Option<i32>) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```

### `weather`

Side: both.
The rain and thunder levels, each 0.0 to 1.0 (`Level.getRainLevel`,
`getThunderLevel` at partial tick 1.0, with thunder scaled by rain): both 0
in a level with no weather. Strengths are local to each level, including
parked levels. Reads any open server level or the client's current
synchronized level; None for a stale handle, an unavailable level or a
client not logged in.

```rust
pub fn weather(self, host: &dyn Host) -> Option<(f32, f32)>;
```

### `with_random`

Side: both.
Borrow this level's live random stream (`Level.getRandom`) for `draw` only:
`level.with_random(host, |rng| rng.next_int_bound(bound))`. Pass the active
[`ServerHost`], [`ClientHost`], or [`HostSide`]. The closure cannot keep or reseed the
stream. Draws advance that level's live stream directly in vanilla's order—on the server
including parked levels without switching or loading them, and on the client advancing
`ClientLevel.random` in order with client particles, animate ticks and local sounds.

Returns `None` without calling `draw` if the host has no game backend, the handle is
stale, the level is not resident (or is not the client's loaded level), or world access
is unavailable.

Matching vanilla `Level.getRandom()`, draws are not rolled back if `draw` panics
and unwinds, or if an enclosing transaction aborts.

```rust
pub fn with_random<T>(self, host: &mut (impl LevelRandomAccess + ?Sized), draw: impl FnOnce(&mut dyn RandomSource) -> T, ) -> Option<T>;
```

### `world_border`

Side: server.
The named level's world border as `[min_x, min_z, max_x, max_z]`, using the
previous size while it moves. Reads a resident level without switching to it.
`None` for a stale handle, a closed level or on a client.

```rust
pub fn world_border(self, host: &dyn Host) -> Option<[f64;4]>;
```
