# Hooks: Blocos Mundo e Fluidos

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `alter_ground`, `beacon_state_change`, `bell_ring`, `block_break_progress_update`, `block_burn`, `block_changed`, `block_cook`, `block_damage_abort`, `block_dispense_armor`, `block_drops`, `block_entity_type_add_blocks`, `block_fade`, `block_failed_dispense`, `block_form`, `block_grow_feature`, `block_ignite`, `block_interaction_range`, `block_lock_check`, `block_receive_game`, `block_shear_entity`, `block_spread`, `block_tool_modification`, `break_block`, `can_continue_sleeping`, `can_start_swimming`, `chunk_data_load`, `chunk_data_save`, `chunk_load`, `chunk_sent`, `chunk_ticket_level_updated`, `chunk_unload`, `chunk_unwatch`, `chunk_watch`, `create_fluid_source`, `crop_grow_post`, `crop_grow_pre`, `farmland_trample`, `fluid_flow`, `fluid_level_change`, `fluid_passage`, `fluid_place_block`, `fluid_tick`, `fluid_tooltip`, `hanging_break`, `hanging_place`, `is_valid_book_shelf`, `leaves_decay`, `level_load`, `level_save`, `level_tick_post`, `level_tick_pre`, `level_unload`, `moisture_change`, `neighbor_notify`, `note_block_change`, `note_block_play`, `piston_post`, `piston_pre`, `portal_create`, `portal_spawn`, `sculk_bloom`, `spawner_active`, `sponge_absorb`, `tick_target_millis`, `tick_weather_effects`, `time_skip`, `vanilla_game_event`, `vault_change_state`, `vault_loot`, `weather_change`, `world_border_bounds_change_finish`, `world_border_bounds_changed`, `world_border_center_changed`, `world_save_start`, `world_saved`

### `alter_ground`

A tree's `alter_ground` decorator (`AlterGroundDecorator.place`, the
podzol under a big spruce) is about to turn the ground around
`positions`: the lowest of its trunk or roots (`logs` if it has no roots,
`logs` and `roots` when they start level, else `roots`); only those at
the first one's Y are placed around. `logs`, `leaves` and `roots` are the
decorator context's lists, each sorted by Y. Set `provider` to your own
`GroundProvider::Mod` to choose a canonical `BlockState` for the ground;
to change it only where you like, wrap the provider you found and ask it
for the rest, since several mods may each wrap the one before. Once per decorated tree, before any
ground is placed; the hook itself draws nothing. Server-side, on the
worldgen worker threads (and on the server thread when a sapling grows),
with the server's worldgen `context`: no `Host`, no writes.
Side: server.

Every mod gets `event.provider` in order and may add, change or remove provider.

```rust
fn alter_ground(&self, context: &dyn WorldgenHost, event: &mut AlterGroundEvent<'_>);

pub struct AlterGroundEvent {
    pub logs: & 'a [[i32 ; 3]],
    pub leaves: & 'a [[i32 ; 3]],
    pub roots: & 'a [[i32 ; 3]],
    pub positions: & 'a [[i32 ; 3]],
    pub provider: & 'a mut GroundProvider,
}
```

### `beacon_state_change`

A beacon at `pos` activated or deactivated after its beam was checked.
`active` says whether it now has a complete pyramid. Server-side.
Side: server.

```rust
fn beacon_state_change(&self, host: &mut dyn ServerHost, event: &mut BeaconStateChangeEvent<'_>);

pub struct BeaconStateChangeEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub active: bool,
}
```

### `bell_ring`

On an authoritative server, a bell at `pos` is about to ring. Set
`cancel` to stop the ring and its raider reveal.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn bell_ring(&self, level: &dyn LevelHost, event: &mut BellRingEvent) -> Flow;

pub struct BellRingEvent {
    pub dimension: LevelDimension,
    pub player: Option < u128 >,
    pub pos: BlockPos,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_break_progress_update`

A server guest's block-breaking animation changed to `progress` at
`pos` (0 through 9).
Side: server.

```rust
fn block_break_progress_update(&self, host: &mut dyn ServerHost, event: &mut BlockBreakProgressUpdateEvent<'_>);

pub struct BlockBreakProgressUpdateEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub progress: i32,
}
```

### `block_burn`

On an authoritative server, fire is about to burn the block at `pos`
away. Set `cancel` to keep that block.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_burn(&self, level: &dyn LevelHost, event: &mut BlockBurnEvent) -> Flow;

pub struct BlockBurnEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_changed`

An authoritative server committed a changed state through `Level.setBlock`.
The world contains `new`; block side effects and neighbour updates follow.
`flags` are the [`BlockUpdateFlags`](crate::BlockUpdateFlags) applied to the write that
reached the level, not to any intermediate changes staged in a transaction. `KNOWN_SHAPE`
skips the neighbour shape passes, not this notice. Each listener gets its own event.
Side: server.

```rust
fn block_changed(&self, level: &dyn LevelHost, event: &mut BlockChangedEvent);

pub struct BlockChangedEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub old: BlockState,
    pub new: BlockState,
    pub flags: BlockUpdateFlags,
}
```

### `block_cook`

A block finished cooking `item` into `result` at `pos`.
Side: server.

```rust
fn block_cook(&self, host: &mut dyn ServerHost, event: &mut BlockCookEvent<'_>);

pub struct BlockCookEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
    pub result: & 'a str,
}
```

### `block_damage_abort`

A server player stopped digging `pos` before the block broke, after
the server cleared the dig and sent the block back to the client.
The player's state is not swapped in.
Side: server.

```rust
fn block_damage_abort(&self, host: &mut dyn ServerHost, event: &mut BlockDamageAbortEvent<'_>);

pub struct BlockDamageAbortEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `block_dispense_armor`

A dispenser equipped `item` on the first eligible `target` in front
of its block at `pos`. `target` is `player`, `mob` or `armor_stand`.
The equip, item consumption, sound and game event have completed.
Server-side.
Side: server.

```rust
fn block_dispense_armor(&self, host: &mut dyn ServerHost, event: &mut BlockDispenseArmorEvent<'_>);

pub struct BlockDispenseArmorEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub item: & 'a str,
    pub target: & 'a str,
}
```

### `block_drops`

NeoForge's `BlockDropsEvent`: `Block.dropResources` has prepared the item
entities but has not joined them to the level. Fires for player and mob
block breaks using this path, and level-side breaks (pistons, water,
neighbour updates, `/setblock destroy`). Not fired for explosions,
dispensers or other loot-table drops. Use `can_drop_from_explosion` to
decide whether a blasted block drops, and `loot_drops` to edit its stacks
before the blast merges them. Player and mob loot also runs `loot_drops`
first; other level-side breaks do not.

`breaker` is the breaking player's UUID, if any; `breaker_entity` is the
player or mob that broke the block, if known. `tool` lends the breaking
stack as an [`ItemStackView`]; it is absent if empty or unrepresentable.
Call [`ItemStackView::project`] to copy components on demand.
`block_entity` is the original break subject's
resident handle, never a replacement. If the original was removed or
stored only in the chunk, `block_entity_data` lends its read-only payload,
including `CustomName` but not identity or position. A break of a block
without a block entity has neither field.

`drops` is a live [`PreparedBlockDrops`] view. Positions and motion have
already been drawn. Inspect scalar fields without projecting components,
edit in place with [`PreparedDropMut`] to keep each item's constructor
RNG, or copy/add/replace entries with owned [`ItemDrop`] captures.
Stack writes validate per edit with [`StackWriteError`], leaving other
entries, experience, and cancellation unchanged if an edit is refused.

`experience` is the award at the centre after enchantments. When accepted,
item entities join before the experience award. Cancel to suppress the
items, experience and other `spawnAfterBreak` effects (such as silverfish);
bees from `playerDestroy` still come out. With the `block_drops` gamerule
off, positions are still drawn but the initial list is empty and neither
items nor experience spawn. Authoritative server only; uses a read-only
level host.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_drops(&self, level: &dyn LevelHost, event: &mut BlockDropsEvent<'_>) -> Flow;

pub struct BlockDropsEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub breaker: Option < u128 >,
    pub breaker_entity: Option < EntityRef >,
    pub block_entity: Option < BlockEntityRef >,
    pub block_entity_data: Option < & 'a Compound >,
    pub tool: Option < ItemStackView < 'a > >,
    pub drops: PreparedBlockDrops < 'a >,
    pub experience: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_entity_type_add_blocks`

Extend existing types' valid blocks (NeoForge `BlockEntityTypeAddBlocksEvent`).
Fired after content declarations, before worlds load. `event.types` is the list of
registered types. Use `event.modify(kind, blocks)` for a direct addition, or
`event.modify_matching(predicate, blocks)` for all matching registered keys. Neither
changes the block's factory or ticker.
Duplicate additions are harmless; unknown keys or incompatible classes fail startup.
Existing sign-template memberships remain valid without a listener.
Blocks must share the common vanilla superclass of the type's existing blocks.
Side: both.

```rust
fn block_entity_type_add_blocks(&self, context: &RegistrationContext, event: &mut BlockEntityTypeAddBlocksEvent<'_>);

pub struct BlockEntityTypeAddBlocksEvent {
    pub types: & 'a [mod_api :: BlockEntityTypeKey],
    pub(super) additions: & 'a mut Vec < (mod_api :: BlockEntityTypeKey , mod_api :: BlockKey) >,
}
```

### `block_fade`

A block at `pos` is about to fade from `from` to `to` because of
melting or coral death. Set `cancel` to keep it. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_fade(&self, level: &dyn LevelHost, event: &mut BlockFadeEvent) -> Flow;

pub struct BlockFadeEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub from: BlockState,
    pub to: BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_failed_dispense`

A dispenser at `pos` failed to dispense `item`. Server-side.
Side: server.

```rust
fn block_failed_dispense(&self, host: &mut dyn ServerHost, event: &mut BlockFailedDispenseEvent<'_>);

pub struct BlockFailedDispenseEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub item: & 'a str,
}
```

### `block_form`

Precipitation is about to form ice or place or thicken snow at `pos`.
`from` and `to` are block state IDs. Set `cancel` to keep the old state.
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_form(&self, level: &dyn LevelHost, event: &mut BlockFormEvent) -> Flow;

pub struct BlockFormEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub from: BlockState,
    pub to: BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_grow_feature`

A sapling, azalea, mushroom or fungus at `pos` is about to grow into the
configured `feature`, `None` when vanilla has none to place (a lone dark
oak sapling). Set `cancel`, or `feature` to `None`, to keep the block;
set `feature` to another key to grow that one. Server-side.
Draw from the level's live stream with
`host.with_random(|rng| rng.next_int_bound(bound))`.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_grow_feature(&self, level: &mut dyn LevelRandomHost, event: &mut BlockGrowFeatureEvent<'_>) -> Flow;

pub struct BlockGrowFeatureEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub feature: & 'a mut Option < String >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_ignite`

On an authoritative server, fire is about to be placed at `pos` by
flint and steel, a fire charge, lava, lightning or fire spread. Set
`player` is the acting server player when there is one. Set `cancel` to
leave the position unchanged.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_ignite(&self, level: &dyn LevelHost, event: &mut BlockIgniteEvent<'_>) -> Flow;

pub struct BlockIgniteEvent {
    pub dimension: LevelDimension,
    pub player: Option < u128 >,
    pub pos: BlockPos,
    pub cause: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_interaction_range`

Whether the player `player` (by UUID) may reach the block at `pos`: vanilla's
`Player.isWithinBlockInteractionRange(pos, buffer)`, their eyes within their
`block_interaction_range` plus `buffer` of the block. `within` arrives with vanilla's
answer; set it to `true` to let the player act on a block further away, such as the
blocks a remote-access block reaches, or to `false` to keep them from a block in reach.
Asked on the server at: a use, a break or a pick-block request (`buffer` 1); the
still-valid check of an open container, crafting table, station or lectern menu, and of
a sign being edited or a lectern's book being read (`buffer` 4). A use's
other checks (the hit point within a block of the block's centre, spawn protection,
the world border) still apply. Asked often, for every player with a menu open: answer
from what you already hold. NeoForge has no event for this.
Side: server.

```rust
fn block_interaction_range(&self, context: &dyn LoopContext, event: &mut BlockInteractionRangeEvent);

pub struct BlockInteractionRangeEvent {
    pub player: u128,
    pub pos: BlockPos,
    pub buffer: f64,
    pub within: bool,
}
```

### `block_lock_check`

A guest's block inventory lock check at `pos`. `locked` is the
vanilla result and may be changed. The guest's state is not swapped in.
Side: server.

Return `Flow::Cancel` to take it: this sets `locked`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_lock_check(&self, host: &mut dyn ServerHost, event: &mut BlockLockCheckEvent<'_>) -> Flow;

pub struct BlockLockCheckEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_receive_game`

A sculk sensor or shrieker received a vibration for `event` at `pos`.
Set `cancel` to suppress its response. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event_.cancelled` and may set it back to
`false`.

```rust
fn block_receive_game(&self, host: &mut dyn ServerHost, event_: &mut BlockReceiveGameEvent<'_>) -> Flow;
```

### `block_shear_entity`

A dispenser sheared `entity` of kind `kind` at the block in front of
its own block at `pos`, after the shearing effects. Server-side.
Side: server.

```rust
fn block_shear_entity(&self, host: &mut dyn ServerHost, event: &mut BlockShearEntityEvent<'_>);

pub struct BlockShearEntityEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub entity: u32,
    pub kind: & 'a str,
}
```

### `block_spread`

On an authoritative server, a fluid flows or fire spreads from `from`
into `to` (`kind` is `fluid` or `fire`): `FlowingFluid.spreadTo`, and
`FireBlock.tick` setting fire to `to` or burning it (`checkBurnOut`).
Set `canceled` to leave the block at `to` as it is. Fluids ask on
every flow: answer fast.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_spread(&self, level: &dyn LevelHost, event: &mut BlockSpreadEvent<'_>) -> Flow;

pub struct BlockSpreadEvent {
    pub dimension: LevelDimension,
    pub kind: & 'a str,
    pub from: BlockPos,
    pub to: BlockPos,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `block_tool_modification`

A tool is about to transform a block. Cancel or replace the final state;
`None` suppresses the transformation. The block's own `tool_modified_state` part answers
first, and a block whose part cancelled the action never reaches this hook.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn block_tool_modification(&self, host: &dyn Host, event: &mut BlockToolModificationEvent<'_>) -> Flow;

pub struct BlockToolModificationEvent {
    pub stack: & 'a ItemStack,
    pub tool: & 'a ToolUse,
    pub final_state: & 'a mut Option < BlockState >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `break_block`

A player attempts to break the block `state` at `pos`, air included: where
`ServerPlayerGameMode.destroyBlock` posts NeoForge `CommonHooks.fireBlockBreak`.
`event.cancelled` starts `true` when the held item, game mode, or game-master
check refuses the break; listeners registered with `#[listener(receive_cancelled)]`
can observe restricted attempts, and clearing `event.cancelled` bypasses the held
item check while game-mode and game-master restrictions still prevent removal.
Set `canceled` (return `Flow::Cancel`) to keep the block: nothing is destroyed or
dropped, and a guest sees it back. Set `exp_to_drop` to `Some(amount)` to replace
the experience sample later, after item drops are prepared;
`None` keeps sampling. A subscribed block part's `exp_drop` answer is
supplied as this event's initial amount. `block_drops` sees and may change that
amount afterwards; cancellation or disabled block drops suppresses it. If a listener
already removed the block or completed a nested player break at that position in
that level (even if a non-air block or fluid remains), the outer break does not
apply removal effects again. A break of the same block made from inside this callback does
not call it again; it removes the block as a nested break.

Version 3: fires for a block read from the level at the position even when it is air or its
column was not resident (loaded to read it), and a nested break of the same block from the
outstanding callback does not dispatch again.
Server-side, for every player of the world (the
helpers read the acting one). Diverges from upstream: renamed from
`destroy_block`, to NeoForge's `BreakBlockEvent`.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn break_block(&self, host: &mut dyn ServerHost, event: &mut BreakBlockEvent<'_>) -> Flow;

pub struct BreakBlockEvent {
    pub pos: [i32 ; 3],
    pub state: BlockState,
    pub exp_to_drop: & 'a mut Option < u32 >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `can_continue_sleeping`

`CanContinueSleepingEvent`: a sleeping living entity's check that it may go on
sleeping, run each tick for a server player the dead and health checks would not
already wake, and for a sleeping villager or wandering trader. `entity` is its UUID,
`name` a player's name (empty for a mob) and `kind` its type (`minecraft:player`).
`problem` is what vanilla found (`getProblem`): `NotPossibleHere` when the bed at `pos`
is gone, `NotPossibleNow` when a player's bed rule no longer lets them sleep (daytime),
none when nothing is wrong. `may_continue` starts empty, meaning `problem.is_none()` (`mayContinueSleeping`);
set it `Some(true)` to keep them asleep, `Some(false)` to wake them. The player's state is not swapped in
on a guest tick.
Side: server.

Return `Some` to set `may_continue`; the first mod returning `Some` wins.

```rust
fn can_continue_sleeping(&self, host: &mut dyn ServerHost, event: &mut CanContinueSleepingEvent<'_>) -> Option<bool>;

pub struct CanContinueSleepingEvent {
    pub entity: u128,
    pub name: & 'a str,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    pub problem: Option < SleepProblem >,
}
```

### `can_start_swimming`

Replace `IEntityExtension.canStartSwimming` for the player being simulated.
`Entry` is asked of a sprinting player who isn't already swimming or
flying, before excluding passengers. `ShallowWater` is asked in local
sprint eligibility when the vanilla shallow-water clause is false but
the body touches a swimmable fluid; a `false` answer then means shallow.
The first `Some(true)` or `Some(false)` wins. If no listener answers,
Sunrise uses vanilla's saved-eye and feet-cell entry checks, or the
ordinary vanilla shallow-water result. This does not change the player's
fluid samples, flight or existing swim. Declare `side = "both"` and
install the mod on both sides. Base the answer on facts available to
both sides that tick; the server remains authoritative for position.
Side: both.

Return `Some` to set `can_start_swimming`; the first mod returning `Some` wins.

```rust
fn can_start_swimming(&self, host: &dyn Host, event: &mut CanStartSwimmingEvent) -> Option<bool>;

pub struct CanStartSwimmingEvent {
    pub player: PlayerRef,
    pub side: LogicalSide,
    pub check: mod_api :: SwimmingCheck,
}
```

### `chunk_data_load`

The disk record's attachments have decoded, before the chunk is published.
Runs on the owning server thread with a restricted Host. Read and edit `data` through
its typed methods and borrow captured metadata from `host.job()`. Missing records
and proto-to-full promotion do not fire this hook. Codec and key errors refuse
only that operation. A listener that panics loses only its edits and is disabled
for this hook for the session. Other listeners' edits still publish.
Side: server.

```rust
fn chunk_data_load(&self, context: &dyn ChunkDiskHost, event: &mut ChunkDataLoadEvent<'_>);

pub struct ChunkDataLoadEvent {
    pub data: & 'a mut ChunkDiskData,
}
```

### `chunk_data_save`

A chunk snapshot has been captured on the owning server thread, before
background encoding. The callback runs on that server thread.
`data` belongs only to that snapshot: typed edits change the disk record,
never the live chunk. Exactly once per captured record, for full and proto
chunks alike. The restricted Host cannot resolve live chunks or mutate the
world; `host.job()` borrows the owning level's identity and this record's
metadata. A failed job, including invalid or over-budget disk NBT, retains
its snapshot and the prior disk record.
After a callback panics or hits a codec error, later listeners still run on
the last accepted envelopes, but the job cannot publish. A phase refusal
discards only that callback's proposal; only a panic disables a callback
for this hook for the session.
Side: server.

```rust
fn chunk_data_save(&self, context: &dyn ChunkDiskHost, event: &mut ChunkDataSaveEvent<'_>);

pub struct ChunkDataSaveEvent {
    pub data: & 'a mut ChunkDiskData,
}
```

### `chunk_load`

Chunk `chunk` (`[x, z]`, in chunks) of `dimension` came into the world
(NeoForge's `ChunkEvent.Load`): `new` when it was just generated, false
when read from the save. A flat world's chunk that leaves before it's
first lit isn't saved, so it's generated, and new, again; one generated
as the players left is new when it next comes, unless the server
restarts first, or the level closes for being empty, which drops its
memory of what never saved. Its blocks and block entities are there,
but its saved entities join afterwards and its light may not be ready:
change the world from a later tick. The chunks around the spawn come
before `server_started`. Not told of a chunk a client receives.
The chunks leaving in the same tick were already copied for their last
save: an edit made here to one of them (a neighbour's block entity, say)
is not in that copy, and is dropped with the chunk.
Server-side.
Side: server.

```rust
fn chunk_load(&self, host: &mut dyn ServerHost, event: &mut ChunkLoadEvent<'_>);

pub struct ChunkLoadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
    pub new: bool,
}
```

### `chunk_sent`

`chunk`'s packet went to `player` (NeoForge's `ChunkWatchEvent.Sent`,
at the end of `PlayerChunkSender.sendChunk`), after `chunk_watch`, so
a mod can send its own data for the chunk now. Told after the server's
network step for the level, with the state after that step, as
`chunk_watch`. Server-side.
Side: server.

```rust
fn chunk_sent(&self, host: &mut dyn ServerHost, event: &mut ChunkSentEvent);

pub struct ChunkSentEvent {
    pub player: PlayerRef,
    pub chunk: ChunkRef,
}
```

### `chunk_ticket_level_updated`

`chunk`'s ticket level went from `old` to `new` (NeoForge's
`ChunkTicketLevelUpdatedEvent`, from `ChunkMap.updateChunkScheduling`):
a player, a forced chunk, a portal or the dragon fight's arena began or
ceased to keep it alive or ticking. It is the level of the chunk's
loading tickets (`DistanceManager`'s chunk tracker), not the
simulation distance's. A level is a `ChunkTicketLevel`: the number
`ChunkLevel` gives, 31 and lower entity ticking, 32 block ticking and 33
loaded without ticking, or `Unloaded`; none is clamped to the ticking
range. Never told with `old == new`.

Told in order, once for each time a chunk's level changed: a chunk that
changes twice in a tick is told twice, the second `old` the first `new`.
Within one update of the level's tickets the chunks come by position (x,
then z), which is not vanilla's order. A new level's tickets tell every
chunk they keep loaded as coming from `Unloaded`. Told once a tick, in
the server's tick of the level, after the tickets were updated for
every player there; a level with no player in it is not ticked and
tells nothing until it is. NeoForge's `chunkHolder` is not given:
Sunrise keeps no chunk holders. Server-side.
Side: server.

```rust
fn chunk_ticket_level_updated(&self, host: &mut dyn ServerHost, event: &mut ChunkTicketLevelUpdatedEvent);

pub struct ChunkTicketLevelUpdatedEvent {
    pub chunk: ChunkRef,
    pub old: mod_api :: ChunkTicketLevel,
    pub new: mod_api :: ChunkTicketLevel,
}
```

### `chunk_unload`

Chunk `chunk` of `dimension` left the world (NeoForge's
`ChunkEvent.Unload`), including eviction of idle columns while the level
remains open. Don't read its blocks. Its block entities are still there, but changes made in
this hook aren't saved: as in vanilla, the chunk is saved before it unloads.
Not told when the world closes, which `level_unload` and
`server_stopping`/`server_stopped` tell.
Server-side.
Side: server.

```rust
fn chunk_unload(&self, host: &mut dyn ServerHost, event: &mut ChunkUnloadEvent<'_>);

pub struct ChunkUnloadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
}
```

### `chunk_unwatch`

`player` stopped watching `chunk` (NeoForge's `ChunkWatchEvent.UnWatch`,
`ChunkMap.dropChunk`): it left their view, or they leave the level
(through a portal or a teleport, or respawning) or the server. Once for
each chunk `chunk_watch` told of. After a disconnect the player handle
no longer reads. Told after the server's network step for the level,
with the state after that step, as `chunk_watch`. Not told when the
server stops. Server-side.
Side: server.

```rust
fn chunk_unwatch(&self, host: &mut dyn ServerHost, event: &mut ChunkUnwatchEvent);

pub struct ChunkUnwatchEvent {
    pub player: PlayerRef,
    pub chunk: ChunkRef,
}
```

### `chunk_watch`

`player` started watching `chunk` (NeoForge's `ChunkWatchEvent.Watch`):
the chunk came into their view and goes to their client, once until
`chunk_unwatch`. Vanilla tells it as the chunk is queued
(`ChunkMap.markChunkPendingToSend`); Sunrise picks a chunk only as it
sends it, so this comes just before `chunk_sent` for the same chunk.
Told after the server's network step for the level, and a handler sees
the state after that step; the order per player and chunk is vanilla's.
Server-side.
Side: server.

```rust
fn chunk_watch(&self, host: &mut dyn ServerHost, event: &mut ChunkWatchEvent);

pub struct ChunkWatchEvent {
    pub player: PlayerRef,
    pub chunk: ChunkRef,
}
```

### `create_fluid_source`

A fluid source at `pos` (`state`) is about to count towards turning
the flowing fluid beside it into a source (NeoForge's
`CreateFluidSourceEvent`, `FlowingFluid.getNewLiquid`): two counted
sources beside a block over a solid block or a source make it one.
Asked for each horizontal neighbour source, whenever the game works
out a block's new fluid, spread checks included: answer fast.
`can_convert` starts as the fluid's rule (`water_source_conversion`
or `lava_source_conversion`). Server-side.
Side: server.

```rust
fn create_fluid_source(&self, level: &dyn LevelHost, event: &mut CreateFluidSourceEvent);

pub struct CreateFluidSourceEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub can_convert: bool,
}
```

### `crop_grow_post`

A crop-like block grew (NeoForge's `CropGrowEvent.Post`).
Diverges from NeoForge: original_state is always the pre-growth state.
`state` is what is at `pos` now. Sugar cane reports the new cane above
it, and kelp and vines the new head, while `original_state` names the
growing plant before growth. A full-age stem fires even without fruit;
sugar cane fires only when adding a cane, not when only aging. Cactus
and chorus report the plant's position. Server-side.
Side: server.

```rust
fn crop_grow_post(&self, level: &mut dyn LevelRandomHost, event: &mut CropGrowPostEvent);

pub struct CropGrowPostEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub original_state: BlockState,
    pub state: BlockState,
}
```

### `crop_grow_pre`

A crop-like block at `pos` is about to grow on a random tick
(NeoForge's `CropGrowEvent.Pre`): crops, stems, nether wart, cocoa,
sweet berries and bamboo at their own position; cactus and chorus
flowers at the block above; sugar cane at its own position; kelp,
weeping and twisting vines and cave vines at the block they grow
into. `state` is the growing block. Leave `result` at `Default` for
vanilla's own chance, or set `True` to grow now or `False` to stop
it (`DO_NOT_GROW`). Vanilla's random roll is drawn either way, in
vanilla's order. Server-side.
Side: server.

```rust
fn crop_grow_pre(&self, level: &mut dyn LevelRandomHost, event: &mut CropGrowPreEvent<'_>);

pub struct CropGrowPreEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub result: & 'a mut TriState,
}
```

### `farmland_trample`

A player or mob that fell onto farmland is about to turn it to its base block
(`BlockEvent.FarmlandTrampleEvent`, from `FarmlandBlock.fallOn`). `entity` is the landing
living entity: read its pose, sneak state and type through the handle. It fires after
vanilla's own chance and checks (the draw, the mob-griefing rule or spawn protection,
and the size test), so a listener only ever sees a trample that was going to happen.
Cancel and the farmland and its crop stay as they are; the entity takes its fall
damage either way.

The listener has the entity's level and can read and write it. The server asks inside
the landing, before the lift, block write or fall damage. A completed listener's writes
commit whether it cancels or not, matching NeoForge's `CommonHooks.onFarmlandTrample`:
cancellation skips only the trample apply (the lift, base-block write and block-change
game event). If the landing entity is gone or the block at `pos` is no longer `state`,
the apply refuses without recomputing, rolling back only a partial lift while keeping
the listener's committed writes. Otherwise, an allowed trample first lifts every
intersecting body, then writes the base block and posts the block-change game event.
If a listener panics or incurs a phase refusal, only its own writes and cancel flag are
discarded; later eligible listeners still run. Only a panic disables that mod's callback
for the session. Fall damage follows whether the trample applies or not. With no
listener, the lift, write and damage run in the same order, without a transaction.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn farmland_trample(&self, host: &mut dyn ServerHost, event: &mut FarmlandTrampleEvent) -> Flow;

pub struct FarmlandTrampleEvent {
    pub entity: mod_api :: LivingRef,
    pub pos: BlockPos,
    pub state: BlockState,
    pub fall_distance: f64,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `fluid_flow`

The current of the fluid block at `pos` (`FlowingFluid.getFlow`, the vector that pushes an entity standing in it) is about to push a player, mob, item, experience orb, armor stand or arrow. `fluid` is the fluid's id (`minecraft:water`, `minecraft:flowing_lava`...); a mod may change `flow`, so it can rotate, strengthen or still a current. It runs for each fluid block the entity touches, so keep it short. The vector the renderer reads to turn a fluid's texture is not changed. Fires on both sides, on the client's replayed ticks too, with the loop `context` of the side that ticks the entity (its registries, settings and mod list): register the mod on both, and keep the listener a pure function of its inputs so prediction and the server agree. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: both.

```rust
fn fluid_flow(&self, context: &dyn LoopContext, event: &mut FluidFlowEvent<'_>);

pub struct FluidFlowEvent {
    pub fluid: & 'a str,
    pub pos: BlockPos,
    pub flow: & 'a mut [f64 ; 3],
}
```

### `fluid_level_change`

A flowing fluid at `pos` is about to change level. `fluid` is `water`
or `lava`; the levels are 0 through 8. Set `cancel` to keep the old
level. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn fluid_level_change(&self, level: &dyn LevelHost, event: &mut FluidLevelChangeEvent<'_>) -> Flow;

pub struct FluidLevelChangeEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub fluid: & 'a str,
    pub from: i32,
    pub to: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `fluid_passage`

May `fluid` flow from the cell `from` (`from_state`) one step toward `direction`, into the
cell `to` (`to_state`)? Vanilla's `FlowingFluid.canPassThrough` family has no event; this
is asked where Sunrise checks `canMaybePassThrough`: the downward step of `spread`, the
side choice of `getSpread` and every step of the slope search (`getSlopeDistance`), so
closing a side changes which sides the fluid picks, not only whether one cell fills.
`fluid` is `water`, `lava` or a mod fluid's id; `direction` says which step is asked, and
a listener may answer only for the horizontal ones.

`passes` starts as true and is asked only after the game's own answer was true (the
target can hold a fluid, is not a source of it and its shapes leave the face open):
a listener can close a side, never open a wall. The answer is not kept: it never enters
the occlusion cache or the published passage cache, which stay shape-only, and it is not
asked from the other uses of `canPassThroughWall` (`getNewLiquid`, `isWaterHole`), which
decide a cell's own level, not where it flows.

Read-only, and asked often while a fluid spreads: answer from reads, fast. A changed
answer reschedules no fluid tick by itself; when it follows a block change, that change's
neighbour updates already reschedule the adjacent fluids. `block_spread` is unchanged.
Server-side.
Side: server.

```rust
fn fluid_passage(&self, level: &dyn LevelHost, event: &mut FluidPassageEvent<'_>);

pub struct FluidPassageEvent {
    pub dimension: LevelDimension,
    pub fluid: & 'a str,
    pub from: BlockPos,
    pub from_state: BlockState,
    pub direction: Direction,
    pub to: BlockPos,
    pub to_state: BlockState,
    pub passes: bool,
}
```

### `fluid_place_block`

Liquid at `liquid_pos` is about to place `state` at `pos`. Set
`cancel` to prevent placement or change `new_state` to replace it.
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn fluid_place_block(&self, level: &dyn LevelHost, event: &mut FluidPlaceBlockEvent<'_>) -> Flow;

pub struct FluidPlaceBlockEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub liquid_pos: BlockPos,
    pub state: BlockState,
    pub new_state: & 'a mut BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `fluid_tick`

The fluid at `pos` is about to run its scheduled tick (`FlowingFluid.tick`). `fluid` is
`water`, `lava` or a mod fluid's id. Set `cancel` and the tick does nothing at all: no
level change, no spreading and no new tick. For a mod that simulates a fluid itself;
`fluid_level_change` and `block_spread` still ask about each change of a tick that runs.
A cancelled tick schedules nothing; a mod taking over must re-schedule itself.
It's asked once per tick, so keep it cheap. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn fluid_tick(&self, level: &dyn LevelHost, event: &mut FluidTickEvent<'_>) -> Flow;

pub struct FluidTickEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub fluid: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `fluid_tooltip`

`FluidTooltipEvent`: the tooltip of `stack`, a fluid the game draws a slot of (the recipe
viewer's fluid wells), once its name, its amount in millibuckets and, with F3+H, its id
are in `lines`, each with a colour as `rgba` packs it (`u32::MAX` keeps the text's own).
Add, change, reorder or remove lines, and an empty list draws nothing. It fires before
the tooltip is laid out or drawn, with no item and no `item_tooltip` involved: a tank's
or a fluid slot's tooltip has neither. Asked each frame the tooltip shows, only while a
mod listens. Client-side.
Side: client.

```rust
fn fluid_tooltip(&self, host: &dyn ClientHost, event: &mut FluidTooltipEvent<'_>);

pub struct FluidTooltipEvent {
    pub stack: & 'a FluidStack,
    pub lines: & 'a mut Vec < (Text , u32) >,
}
```

### `hanging_break`

An item frame (`minecraft:item_frame`, `minecraft:glow_item_frame`) or
a painting (`minecraft:painting`), `kind` its entity type and `pos` the
block it hangs in, is about to break: a server player's hit
(`player`, their state swapped in, so `PlayerRef::tell` answers them), a
blast, or the wall it hangs on gone (`player` None for both). Where
`BlockAttachedEntity.hurtServer` and its survival check would kill
it, before anything drops or sounds. Set `cancel` and it stays, as it
was. A hit that only takes the item out of a frame does not break the
frame and is not asked. The game's own player's hit is not asked, nor
is `/kill`. The listener may change the world: straight after it returns
without cancelling, the game finds the frame or painting again by its entity
id; if it is gone, or an empty frame being broken now holds an item, nothing
breaks and nothing is removed.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn hanging_break(&self, host: &mut dyn ServerHost, event: &mut HangingBreakEvent<'_>) -> Flow;

pub struct HangingBreakEvent {
    pub player: Option < u128 >,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `hanging_place`

A server player places a hanging entity: an item frame
(`minecraft:item_frame`, `minecraft:glow_item_frame`), a painting
(`minecraft:painting`) or a leash knot (`minecraft:leash_knot`, when a
lead is tied to a fence that has none yet), `kind` its entity type and
`pos` the block it takes (the fence's for a knot). Where
`HangingEntityItem.useOn` and `LeadItem.useOn` create it, once it is
known to fit and before anything is placed or used up. Set `cancel`
and nothing is placed: the item stays in the player's hand. The
player's state is swapped in, so `PlayerRef::tell` answers them. Only for
guests of a server; `/summon`, a dispenser and the game's own player
are not heard, nor is a lead tied to a mob or a boat.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn hanging_place(&self, host: &mut dyn ServerHost, event: &mut HangingPlaceEvent<'_>) -> Flow;

pub struct HangingPlaceEvent {
    pub player: u128,
    pub name: & 'a str,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `is_valid_book_shelf`

Whether the position `offset` from the enchanting table at `table_pos` counts as a
bookshelf (`EnchantingTableBlock.isValidBookShelf`), asked for each position the table
scans: vanilla's 32 and the offsets mods added with
`add_enchanting_table_offsets`. `valid` starts at vanilla's answer: the block there
gives a nonzero `enchant_power_bonus` and the block halfway to the table (each of x and
z halved, rounding toward zero) is in `#minecraft:enchantment_power_transmitter`.
Set it to `true` for a position the default refuses, a blocked midpoint for example,
or to `false` for one it accepts.

The offer sum (`EnchantmentMenu.slotsChanged`) adds the `enchant_power_bonus` of the
block at each valid position, so `valid = true` on a block with no bonus adds 0. The
client's enchant particles (`EnchantingTableBlock.animateTick`) ask it too, only after
the position's `nextInt(16)` draw passes, and spawn a particle for each valid position.
Both sides ask it, so a mod that changes it must be on both: a client without it shows
vanilla's particles and the server's offers stay authoritative. `level` is read-only.
Only called when a mod listens; with none, the scan costs what vanilla's does.
Side: both.

Every mod gets `event.valid` in order and may add, change or remove valid.

```rust
fn is_valid_book_shelf(&self, host: &dyn Host, event: &mut IsValidBookShelfEvent);

pub struct IsValidBookShelfEvent {
    pub level: LevelRef,
    pub table_pos: BlockPos,
    pub offset: BlockPos,
    pub valid: bool,
}
```

### `leaves_decay`

A non-persistent leaf block at distance 7 is about to decay at `pos`.
Set `cancel` to keep it. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn leaves_decay(&self, level: &dyn LevelHost, event: &mut LeavesDecayEvent) -> Flow;

pub struct LeavesDecayEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `level_load`

`dimension`'s level opened on the server (NeoForge's `LevelEvent.Load`,
posted in `MinecraftServer.createLevels`): before any of its chunks
(`chunk_load`), so a mod sets up what it keeps for the level
here. At startup the Overworld fires first, before its initial world
spawn is chosen; the remaining levels follow the configured
`LEVEL_STEM` registry traversal. Do not assume any particular order
among them. Each fires before the next level is available. Idle column
eviction leaves the level open: it does not fire `level_unload`, and
revisiting that level does not fire `level_load` again.
Explicitly opened runtime levels can fire this while parked:
`event.dimension` names the opened level, not the Host's current level.
Server-side.
Side: server.

```rust
fn level_load(&self, host: &mut dyn ServerHost, event: &mut LevelLoadEvent<'_>);

pub struct LevelLoadEvent {
    pub dimension: & 'a str,
}
```

### `level_save`

`dimension`'s level was saved (NeoForge's `LevelEvent.Save`, in
`ServerLevel.save`): its level data, chunks and entities, by the
autosave, `/save-all`, a pause, a closing level or the server
stopping, and the integrated server's initial save before
`server_starting`. A world-wide save visits levels in their creation
order, regardless of which level is active. Idle chunk eviction is
not a level save. Individual record failures are reported and do not
suppress this hook; a failed awaited storage flush does. Server-side.

On a full server save the placed players are saved before any level,
and world metadata is saved after the levels. The integrated server's
initial save has no placed owner and does not write the owner's player file.
A new world's metadata still names the profile when known.
Side: server.

```rust
fn level_save(&self, host: &mut dyn ServerHost, event: &mut LevelSaveEvent<'_>);

pub struct LevelSaveEvent {
    pub dimension: & 'a str,
}
```

### `level_tick_post`

After a successful level tick pass on either logical side; never after a failed tick.
The server ticks eligible levels in its loaded creation order.
`host.server_has_time()` says whether optional work still fits in the tick
(`LevelTickEvent.hasTime`); always true on a client.
Side: both.

```rust
fn level_tick_post(&self, host: HostSide, event: &mut LevelTickPostEvent);

pub struct LevelTickPostEvent {
    pub level: LevelRef,
}
```

### `level_tick_pre`

Before a level's tick pass on either logical side. `level` identifies the level.
The server ticks eligible levels in its loaded creation order.
`host.server_has_time()` says whether optional work still fits in the tick
(`LevelTickEvent.hasTime`); always true on a client.
Side: both.

```rust
fn level_tick_pre(&self, host: HostSide, event: &mut LevelTickPreEvent);

pub struct LevelTickPreEvent {
    pub level: LevelRef,
}
```

### `level_unload`

`dimension`'s level closed (NeoForge's `LevelEvent.Unload`, posted after
`level.close()` in `MinecraftServer.stopServer`): drop what the mod kept
for it. Fires when an explicitly unloaded runtime level closes or during
`MinecraftServer.stopServer`'s per-level close loop (in creation order,
after network shutdown, player save/disconnect, and a successful final
world save), only after that level's own close (`save.flush()`)
succeeds. Idle non-Overworld levels evict chunks/entities without
closing or firing `level_unload`. If the final world save fails/panics
or a level's own close fails, its `level_unload` does not fire;
`server_stopped` still fires unconditionally after retiring storage.
Don't read its blocks. Server-side.
Side: server.

```rust
fn level_unload(&self, host: &mut dyn ServerHost, event: &mut LevelUnloadEvent<'_>);

pub struct LevelUnloadEvent {
    pub dimension: & 'a str,
}
```

### `moisture_change`

Farmland at `pos` is about to change moisture from `from` to `to`.
Set `cancel` to keep its old moisture. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn moisture_change(&self, level: &dyn LevelHost, event: &mut MoistureChangeEvent) -> Flow;

pub struct MoistureChangeEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub from: i32,
    pub to: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `neighbor_notify`

The block at `pos` (`state`) is about to tell its neighbours it
changed (NeoForge's `BlockEvent.NeighborNotifyEvent`): at
`ServerLevel.updateNeighborsAt`, which notifies all six sides
(`skipped_side` is `None`), and `updateNeighborsAtExceptFromFacing`,
which notifies all but `skipped_side`. Set `cancel` and no neighbour
hears, on both paths. Asked for every such update, redstone
included: answer fast. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn neighbor_notify(&self, level: &dyn LevelHost, event: &mut NeighborNotifyEvent) -> Flow;

pub struct NeighborNotifyEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub skipped_side: Option < Direction >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `note_block_change`

A player is tuning a note block on the authoritative server, not in
client prediction. `context` gives its dimension, position, instrument
and old note; `new_note` starts as vanilla's cycled note. Set it to 0
through 24; an out-of-range value keeps vanilla's. Cancel to leave the
note unchanged and prevent playback.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn note_block_change(&self, level: &dyn LevelHost, event: &mut NoteBlockChangeEvent<'_>) -> Flow;

pub struct NoteBlockChangeEvent {
    pub context: & 'a NoteBlockChange,
    pub new_note: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `note_block_play`

The note block at `pos` is about to play (NeoForge's
`NoteBlockEvent.Play`, in `NoteBlock.playNote`), once a block above
no longer mutes it. `player` and `player_entity_id` name the player
who tuned or punched it, and are `None` for redstone.
`instrument` is its instrument and `note` its note, 0 to 24; change
either to play another (a note out of range keeps the block's own).
Set `cancel` and it doesn't play: no sound, no particle, no
`note_block_play` game event. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn note_block_play(&self, level: &dyn LevelHost, event: &mut NoteBlockPlayEvent<'_>) -> Flow;

pub struct NoteBlockPlayEvent {
    pub dimension: LevelDimension,
    pub player: Option < u128 >,
    pub player_entity_id: Option < i32 >,
    pub pos: BlockPos,
    pub instrument: & 'a mut NoteInstrument,
    pub note: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `piston_post`

On an authoritative server, the piston at `piston` pushed the blocks at
`push` one step `direction` (`[0, 1, 0]` is up; pulling when it
retracts, `extending` false) and destroyed those at `destroy`
(NeoForge's `PistonEvent.Post`, at the end of `PistonBaseBlock.moveBlocks`,
after the neighbour updates). It only hears; `piston_pre` is the veto.
Server-side. Diverges from upstream: `piston_move` is split into
`piston_pre` and `piston_post`.
Side: server.

```rust
fn piston_post(&self, level: &dyn LevelHost, event: &mut PistonPostEvent<'_>);

pub struct PistonPostEvent {
    pub dimension: LevelDimension,
    pub piston: BlockPos,
    pub direction: [i32 ; 3],
    pub extending: bool,
    pub push: & 'a [BlockPos],
    pub destroy: & 'a [BlockPos],
}
```

### `piston_pre`

On an authoritative server, the piston at `piston` is about to push
the blocks at `push` one step `direction` (`[0, 1, 0]` is up; pulling
when it retracts, `extending` false) and destroy those at `destroy`
(NeoForge's `PistonEvent.Pre`, in `PistonBaseBlock.moveBlocks`, once its
structure resolved). Set
`canceled` and nothing moves, as when the structure can't; a sticky
piston then retracts without its block, and clients are sent the
blocks rather than the retraction to replay. Diverges from upstream: `piston_move` is renamed to
`piston_pre`, and `piston_post` is new.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn piston_pre(&self, level: &dyn LevelHost, event: &mut PistonPreEvent<'_>) -> Flow;

pub struct PistonPreEvent {
    pub dimension: LevelDimension,
    pub piston: BlockPos,
    pub direction: [i32 ; 3],
    pub extending: bool,
    pub push: & 'a [BlockPos],
    pub destroy: & 'a [BlockPos],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `portal_create`

A Nether portal was built for a dimension travel, or an End platform
was made for an arrival. `pos` is the lower corner of the Nether
portal rectangle or the End platform origin. The completed blocks are
already in the world.
Side: server.

```rust
fn portal_create(&self, host: &mut dyn ServerHost, event: &mut PortalCreateEvent<'_>);

pub struct PortalCreateEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `portal_spawn`

A fire placed at `pos` (`state`) found an empty obsidian frame, `shape`,
and is about to fill it with a nether portal (`BlockEvent.PortalSpawnEvent`,
in `BaseFireBlock.onPlace`), in the Overworld or the Nether. Set
`cancel` and no portal forms: the fire stays where it can survive, as
without a frame. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn portal_spawn(&self, level: &dyn LevelHost, event: &mut PortalSpawnEvent) -> Flow;

pub struct PortalSpawnEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub shape: PortalShape,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sculk_bloom`

A sculk catalyst at `pos` has begun blooming after taking experience.
The catalyst block state has changed. Server-side.
Side: server.

```rust
fn sculk_bloom(&self, host: &mut dyn ServerHost, event: &mut SculkBloomEvent<'_>);

pub struct SculkBloomEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `spawner_active`

Whether a monster spawner in `dimension` is active this tick: vanilla's
`BaseSpawner.isNearPlayer`, an alive, non-spectator player within its
`RequiredPlayerRange` (always, for a negative range). `active` comes in as that answer.
Set it true and the spawner ticks with no player near, or false and it stays idle with
one beside it, without rewriting the spawner's saved `RequiredPlayerRange`. `spawner` is
a spawner block (`Block`) or a spawner minecart (`Minecart`, server only); a trial spawner
has its own rules and is not asked. Asked on both sides, each tick before the spawner
does anything: on the server before `serverTick` counts its delay down and spawns (the
`spawnerBlocksWork` rule still applies after it), on a client before `clientTick` spins
the mob and adds its particles.
Register the mod on both sides and answer the same on each, as the client draws what
the server does. Diverges from upstream: new hook (NeoForge has no event; mods mix into
`isNearPlayer`).
Side: both.

```rust
fn spawner_active(&self, host: &dyn Host, event: &mut SpawnerActiveEvent<'_>);

pub struct SpawnerActiveEvent {
    pub dimension: & 'a str,
    pub spawner: Spawner,
    pub active: bool,
}
```

### `sponge_absorb`

A sponge at `pos` absorbed water and became wet. Server-side.
Side: server.

```rust
fn sponge_absorb(&self, level: &dyn LevelHost, event: &mut SpongeAbsorbEvent);

pub struct SpongeAbsorbEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
}
```

### `tick_target_millis`

How many milliseconds a client tick lasts (`Minecraft.getTickTargetMillis`, the target the
window's `DeltaTracker.Timer` divides the frame's time by): `millis` comes in as vanilla's
(50 at 20 ticks a second, longer when the server's `/tick rate` is slower); set it to speed
up or slow down the client's fixed-step clock, a "timer". Asked once a frame, in menus too,
before the frame's client ticks run (at most ten a frame). An answer that is not a finite
number above zero keeps vanilla's. Only the window's clock changes: a server still ticks
at its own rate. Client-side. Beyond NeoForge: there is no counterpart. Diverges from
upstream: new hook.
Side: client.

```rust
fn tick_target_millis(&self, host: &dyn ClientHost, event: &mut TickTargetMillisEvent);

pub struct TickTargetMillisEvent {
    pub millis: f32,
}
```

### `tick_weather_effects`

Each client tick, before the client runs vanilla's per-tick weather effects
(`ClientLevel.tickWeatherEffects`): the rain splash particles around the camera, the
smoke where rain falls on lava, magma blocks and lit campfires, and the ambient rain
sound. `dimension` is the level the client shows, `game_time` its clock, `camera` the
camera's position and `rain` the rain level (0 when it isn't raining). Set `canceled` to
skip all of it for this tick, the splash scan and the sound timer included, and run your
own weather (NeoForge's `CustomWeatherEffectRenderer.tickRain` returning true). Asked
every tick a level is shown, raining or not, and with the Sunrise Weather option off,
which turns vanilla's effects off on its own. Client-side; the rain columns drawn each
frame are not part of it.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn tick_weather_effects(&self, host: &dyn ClientHost, event: &mut TickWeatherEffectsEvent<'_>) -> Flow;

pub struct TickWeatherEffectsEvent {
    pub dimension: & 'a str,
    pub game_time: i64,
    pub camera: [f64 ; 3],
    pub rain: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `time_skip`

A manual clock write is about to move the clock: `cause` is `command` for
`/time` or `mod` for a level clock setter. Set `cancel` to keep `from`.
Waking sleepers uses `sleep_finished_time` alone.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn time_skip(&self, host: &mut dyn ServerHost, event: &mut TimeSkipEvent<'_>) -> Flow;

pub struct TimeSkipEvent {
    pub dimension: & 'a str,
    pub from: i64,
    pub to: i64,
    pub cause: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `vanilla_game_event`

A vanilla game event is about to reach its listeners (NeoForge's
`VanillaGameEvent`, vanilla's `Level.gameEvent`): every event, in
`dimension`. `event` is its id (`minecraft:step`), `pos` where it
happened and `cause` the network id of the entity that caused it
(None for none). `affected_state` is the block state the event touched
(`GameEvent.Context.affectedState`, with `cause` its `sourceEntity`): the
block a player broke or placed, the block a mob stepped on; None where
vanilla passes none (`Context.of(entity)`).
Canceling keeps the sculk sensors, wardens and allays from hearing it.
A stock dispenser publishes fluid pickup before routing the remainder.
Inside a transaction, including `fluid_util::dispense_container`, publication waits for the outermost commit. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event_.cancelled` and may set it back to
`false`.

```rust
fn vanilla_game_event(&self, host: &mut dyn ServerHost, event_: &mut VanillaGameEventEvent<'_>) -> Flow;
```

### `vault_change_state`

A vault at `pos` changed to `state`. Its block state is updated.
Server-side.
Side: server.

```rust
fn vault_change_state(&self, host: &mut dyn ServerHost, event: &mut VaultChangeStateEvent<'_>);

pub struct VaultChangeStateEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub state: & 'a str,
}
```

### `vault_loot`

A vault at `pos` is about to eject a loot item.
Side: server.

```rust
fn vault_loot(&self, host: &mut dyn ServerHost, event: &mut VaultLootEvent<'_>);

pub struct VaultLootEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
}
```

### `weather_change`

Before an explicit server-wide weather parameter write by `/weather`, a
mod or a GameTest weather environment. GameTest saves its level's actual
weather type and proposes it again on teardown.
`dimension` is the origin of the write, not its scope. `clear_ticks`
is the requested clear timer and `weather_ticks` sets both the rain
and thunder timers. These timers and the `raining` and `thundering`
flags are read-only proposals: editing your event copy changes neither
the write nor what other listeners see. Natural weather ticks and
direct strength changes do not fire this hook.

Return `Flow::Cancel` or set `event.cancelled` to skip the proposed write.
A veto is accepted only on normal return and is logged with the mod's ID.
A final veto makes `LevelRef::set_weather` return `false`. A panic is
logged with the mod's ID and shown in an error toast; it disables only
that mod's weather callback for the session. Phase and reentry refusals
are logged each time without disabling the callback. A nested setter
skips callbacks for this hook already running on the thread; other
eligible listeners still run.
A veto or failure does not undo Host writes.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn weather_change(&self, host: &mut dyn ServerHost, event: &mut WeatherChangeEvent<'_>) -> Flow;

pub struct WeatherChangeEvent {
    pub dimension: & 'a str,
    pub clear_ticks: i32,
    pub weather_ticks: i32,
    pub raining: bool,
    pub thundering: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `world_border_bounds_change_finish`

When a moving server border reaches its target size at the start of `level`'s
normal tick, after the server's tick functions, including on an idle parked level.
Starting or replacing an extent does not finish it. Read the final bounds with
`event.level.world_border(host)`. A panic is logged with the mod's ID, shown in an
error toast and disables just that mod's callback for the session. Nested dispatch
skips callbacks for this hook already running on the thread. Other refusals are
logged each time.
Side: server.

```rust
fn world_border_bounds_change_finish(&self, host: &mut dyn ServerHost, event: &mut WorldBorderBoundsChangeFinishEvent);

pub struct WorldBorderBoundsChangeFinishEvent {
    pub level: LevelRef,
}
```

### `world_border_bounds_changed`

After the server sets `level`'s border size. `lerp_ticks` is `None` for a fixed
size and `Some(requested_ticks)` for a timed write, including a timed equal-size
write. A timed equal-size write doesn't start a moving extent. Loads and client packets
do not fire this hook. A panic is logged with the mod's ID, shown in an error toast and
disables just that mod's callback for the session. Nested dispatch skips callbacks for
this hook already running on the thread. Other refusals are logged each time.
Side: server.

```rust
fn world_border_bounds_changed(&self, host: &mut dyn ServerHost, event: &mut WorldBorderBoundsChangedEvent);

pub struct WorldBorderBoundsChangedEvent {
    pub level: LevelRef,
    pub lerp_ticks: Option < i64 >,
}
```

### `world_border_center_changed`

After the server sets `level`'s border center, including an equal-value direct write.
Read the named border with `event.level.world_border(host)`. Loads and client packets
do not fire this hook. A panic is logged with the mod's ID, shown in an error toast and
disables just that mod's callback for the session. Nested dispatch skips callbacks for
this hook already running on the thread. Other refusals are logged each time.
Side: server.

```rust
fn world_border_center_changed(&self, host: &mut dyn ServerHost, event: &mut WorldBorderCenterChangedEvent);

pub struct WorldBorderCenterChangedEvent {
    pub level: LevelRef,
}
```

### `world_save_start`

The server is starting a world save cycle, before anything is written: before the
players, the levels' chunks and the world's metadata (level.dat). What a listener changes
here goes out in this same cycle: block entities it marks changed, saved data and player
data it updates, including on the stop's final save before leaving players are written.
`wait` is the flag `world_saved` reports at the cycle's end: true when this save flushes
its chunk writes before returning (`/save-all flush`, the initial save on open, the final
save on stop), false for an autosave or an integrated pause. Once for every cycle, paired
with one `world_saved` unless the cycle fails; a cycle the server refuses to start (a
transfer still settling, or a nested save started from this notice) asks neither. A
listener panic discards that listener's journaled writes and disables this callback for
the session. Not asked on a client of a remote server.
Side: server.

```rust
fn world_save_start(&self, host: &mut dyn ServerHost, event: &mut WorldSaveStartEvent);

pub struct WorldSaveStartEvent {
    pub wait: bool,
}
```

### `world_saved`

The server completed a world save cycle. `wait` says chunk writes were
flushed before returning. This includes the integrated server's initial
save before `server_starting`; the final save comes after player removal.
A listener panic discards that listener's journaled writes and disables this
callback for the session. It does not fail the save or skip level close.
Side: server.

```rust
fn world_saved(&self, host: &mut dyn ServerHost, event: &mut WorldSavedEvent);

pub struct WorldSavedEvent {
    pub wait: bool,
}
```
