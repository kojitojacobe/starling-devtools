# `BlockEntityPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `block_entity`

Initial saved data for a declared block entity (`EntityBlock.newBlockEntity`),
fired inside the write that creates it (`LevelChunk.setBlockState`), on
a server and on a client of one. `state` is the actual placed state for a
block declared through `stateful_block_entity`; its properties are available
through the Host's state registry. The declaration owns the type id. No
answer creates no entity for a state-aware factory; other declared types
start with an empty compound. The level is read-only, as `newBlockEntity`
gets no level.
Side: both.

Return `Some` to set `entity`; the first part returning `Some` wins.

```rust
fn block_entity(&self, level: LevelSide, event: &mut BlockEntityEvent<'_>) -> Option<Compound>;
```

### `block_entity_client_tick`

A client tick of this client's copy of the mod block entity
(`ClientLevel.tickBlockEntities`), when its type is yours and its
registered type's ticker accepts this state on the client:
once per client tick while the level runs, in vanilla's ticker order
among the others, whether or not the copy is drawn. `event.subject`
is a [`BlockEntityClientScope`](mod_api::BlockEntityClientScope): borrow a
read-only [`BlockEntityReadView`](mod_api::BlockEntityReadView) through
`with_view` for the resident copy's handle, position, level, block state,
data slots, item slots and merged NBT (`block_entity_update_tag`), and
borrow `ClientHost` sequentially through `host()` to start, stop and fade
sounds or add particles. Never called on a server, and never again for a
copy removed or whose chunk unloaded.
Side: client.

```rust
fn block_entity_client_tick(&self, event: &mut BlockEntityClientTickEvent<'_>);
```

### `block_entity_data_received`

The synchronized `tag` has been merged into this client's block entity.
`source` distinguishes chunk data from a later update packet. Empty chunk
compounds send no notice; empty update-packet compounds do. Absent tags
send no notice. Called once for each accepted tag,
only for a matching mod block entity that the client created.
`event.subject` is a [`BlockEntityClientReadScope`](mod_api::BlockEntityClientReadScope):
`with_view` lends a read-only view of the resident block entity with the merged
data already applied, and `host()` borrows `&dyn ClientHost`. This notice cannot
change the received tag. Missing tags and vanilla block entities call nothing.
Related NeoForge receive paths `IBlockEntityExtension.onDataPacket` and
`handleUpdateTag` perform loading; they are not counterparts of this notice,
which runs after the merge.
Side: client.

```rust
fn block_entity_data_received(&self, event: &mut BlockEntityDataReceivedEvent<'_>);
```

### `block_entity_load_additional`

The engine applied saved data to this mod block entity on the logical
server (`BlockEntity.loadAdditional`). `tag` is the applied mod payload, and
`event.subject` is a [`BlockEntityLevelReadScope`](mod_api::BlockEntityLevelReadScope):
`with_view` lends a read-only [`BlockEntityReadView`](mod_api::BlockEntityReadView)
carrying the instance's handle, `worldPosition`, level, block state and updated
data, and `host()` borrows `&dyn LevelHost`, so a listener can store the applied
data under its dimension and position, also after a later `/data merge`. The notice
cannot change the tag or write to the world. On a holder without declared inventory slots,
`tag` includes any saved `Items` field as mod-owned NBT, even rows that look
like canonical item stacks. Lists keep their saved order. For a declared
inventory, modeled stacks remain separate from the mod payload.

This runs for chunk loads, block data commands, cloning, structure and
block-item placement with data, and falling blocks that carry data.
For a newly attached entity it precedes `block_entity_on_load`, which
fires once per instance even for fresh placement without saved data.
Direct Mod API storage edits (`merge_data`, `replace_data`) and
transaction restores do not emit this notice. Client network updates
use `block_entity_data_received` instead.
Side: server.

```rust
fn block_entity_load_additional(&self, event: &mut BlockEntityLoadAdditionalEvent<'_>);
```

### `block_entity_on_load`

The mod block entity has been added to its level, with saved
data already applied, before its first tick (`IBlockEntityExtension.onLoad`).
Fires once for each instance on both logical sides, including placement.
A chunk loaded again creates new instances and calls this hook again.
On a server, `block_entity_load_additional` reports the saved-data application first.
`event.subject` is a [`BlockEntitySideScope`](mod_api::BlockEntitySideScope):
`Server(scope)` lends a mutable [`BlockEntityView`](mod_api::BlockEntityView)
and `&mut dyn ServerHost` sequentially, while `Client(scope)` lends a read-only
[`BlockEntityReadView`](mod_api::BlockEntityReadView) and `&mut dyn ClientHost`
sequentially.
`block_entity_save_additional` is the separate server-side serialization hook.
Side: both.

```rust
fn block_entity_on_load(&self, event: &mut BlockEntityOnLoadEvent<'_>);
```

### `block_entity_render_bounding_box`

Where the mod block entity at `pos` draws, for culling
(NeoForge's `getRenderBoundingBox`): `bounds` is min x, y, z then max
x, y, z, in blocks from the block's lower north-west corner. It starts
as the block with a block of margin around it; widen it when your
`block_entity_submit` draws further (a tall shaft, a beam), or
set an infinite value for one never frustum-culled; the view distance
(`block_entity_view_distance`) still applies. Asked once a frame for each
within its view distance (`block_entity_view_distance`) whose chunk is drawn.
`entity` borrows the same resident data as `block_entity_submit`.
Side: client.

Every part gets `event.bounds` in order and may add, change or remove bounds.

```rust
fn block_entity_render_bounding_box(&self, host: &dyn ClientHost, event: &mut BlockEntityRenderBoundingBoxEvent<'_>);
```

### `block_entity_save_additional`

Write live mod state into `tag`, a copy of the instance's stored payload
(`BlockEntity.saveAdditional`). Edits affect only the output; the entity,
its inventory, identity, position, and engine-managed attachments and
shapes are not changed. Parts of the entity's type run in dispatch order.
For a holder without declared inventory slots, `tag` holds any persisted
`Items` as mod-owned NBT. Canonical-looking item rows keep their saved list
order; they are not reconstructed in slot order. The listener may replace or
remove this field. Declared slots remain engine-owned inventory, serialized
by the engine after the listeners run.
`event.pos` and `event.level` are the instance's own `worldPosition` and level, read-only and
filled by the engine, so a listener can find its live state by dimension and position, including
during unload or a removed block's loot roll. Every call has a level: the hook is not asked
without one.
Malformed payloads, including overlong modified-UTF-8 names and
strings, fall back to the stored payload before any output is used.
If the region writer cannot encode or
admit the complete chunk record, it retries that snapshot with stored
block-entity payloads instead of listener edits.

Asked on the logical server thread for chunk saves (including unload),
command reads, and copies into items, loot or templates. The read-only
level host cannot write or trigger another save. Use `tag` for stored
fields during unload or a removed block's loot roll, when the level
may no longer expose the entity.
This is not the one-time attachment notice `block_entity_on_load`, nor
the client sync payload `block_entity_update_tag`.
Side: server.

```rust
fn block_entity_save_additional(&self, level_: &dyn LevelHost, event: &mut BlockEntitySaveAdditionalEvent<'_>);
```

### `block_entity_submit`

Draw the mod block entity at `pos`, of block `block`
(`mymod:machine`), on this client: once a frame while it is in view
(vanilla's `BlockEntityRenderer.submit`: within its view distance, 64 blocks unless
`block_entity_view_distance` says otherwise, its chunk
faded in, and its bounds, `block_entity_render_bounding_box`,
in the frustum), when its `id` is yours. `state` is the block's state
(`blockEntity.getBlockState()`: read its `facing` with
`native_block_state_property`), `entity` holds what the server sent
(`block_entity_update_tag`) without copying it. Add geometry with `draw.quad`, `draw.cube`,
`draw.block` (taking a resolved `BlockState`) and `draw.item` under
`draw`'s pose stack, which starts at the
block's lower north-west corner, in blocks; `draw` also has the partial
tick, the game time and the block's light.
When `DrawContext::draw_scene` reuses this renderer, `entity` is supplied
by the scene, the draw is full bright, and `pos` is scene-local, not a
position to look up in the client level. `BlockEntityDrawContext::block_entity` reuses it
the same way for a block entity a mod carries: `entity` is the `SceneBlockEntity`, `pos`
is the draw's own block, and `draw` is one level deep (a nested `block_entity` is refused).
Side: client.

```rust
fn block_entity_submit(&self, host: &dyn ClientHost, event: &mut BlockEntitySubmitEvent<'_>);
```

### `block_entity_tick`

A server tick of a resident mod block entity of your registered `kind`.
The game skips the callback if the current block does not support that
entity type, as in `LevelChunk.BoundTickingBlockEntity.tick`. The first
invalid visit logs a warning; a valid tick clears it for the next episode.
`event.subject.with_view` lends its live storage. To reach the level or
another object, return from the loan and call `event.subject.host()`.
Ask for another loan afterwards; it returns `None` if the level, chunk
load, generation or block-entity type validity (`BlockEntityType.isValid`
for the live block state) no longer matches. In-place block-state updates
to another valid state remain borrowable with the live state. For a
Part-state edit, first get the handle with
`event.subject.with_view(|view| view.handle())`, then borrow
`event.subject.host()` to call `edit_state`. Keep a handle only to use
across calls.

Setters apply checked writes in place, without cloning the row on
read-only or unchanged loans. Edits join the ambient transaction; abort
restores any one-shot client fields waiting before its first edit. Nothing
opens a per-listener transaction and there is no tick reply. Use
`event.subject.transaction` when one operation must edit the subject and
other storage atomically. Views do not automatically mark the chunk
unsaved, notify neighbors, or send a block update; call `set_changed`
explicitly through `event.subject.host()` when persisted state changes
(matching vanilla `BlockEntity.setChanged` / `AbstractFurnaceBlockEntity.serverTick`).
Normal menu synchronization reads the resident data slots. With no Part
subscribed for this type, there is no ticker. An optional selector on
`BlockEntityTypeBuilder::ticker_when` restricts the registered states and sides.
Side: server.

```rust
fn block_entity_tick(&self, event: &mut BlockEntityTickEvent<'_>);
```

### `block_entity_update_tag`

What clients get of the block entity at `pos` when its `id` is
yours (`BlockEntity.getUpdateTag`): set `tag` to it, read from
`entity` alone. Asked on the server whenever a chunk holding it is
sent and whenever its block changes, on the server thread; a client's copy of the block
entity (made by `block_entity` there) merges it into its `nbt`.
Leave it unset to send no tag of yours. A block change puts the one-shot fields of
`BlockEntityView::set_client_update_fields` over it, and sends them alone when it is unset.
Side: server.

Return `Some` to set `tag`; the first part returning `Some` wins.

```rust
fn block_entity_update_tag(&self, event: &mut BlockEntityUpdateTagEvent<'_>) -> Option<Compound>;
```

### `block_entity_view_distance`

How far from the camera the mod block entity of block `block` draws, in blocks
(vanilla's `BlockEntityRenderer.getViewDistance`): 64 unless a part answers. Set
`distance` for your own block: further for something seen from afar (a beacon-like
beam, a large display), nearer for small detail. It is asked once for each mod block,
the first time this client draws block entities, and kept: never per frame. A value
that isn't finite and above 0 is ignored. Beyond NeoForge: the renderer's own method,
no event.
Side: client.

Every part gets `event.distance` in order and may add, change or remove distance.

```rust
fn block_entity_view_distance(&self, host: &dyn ClientHost, event: &mut BlockEntityViewDistanceEvent<'_>);
```

### `can_place_item`

`Container.canPlaceItem`: whether `slot` of this mod block entity's container admits
the offered nonempty `stack`. `Some(true)` or `Some(false)` replaces the declared
`ModContainer::insert_rules` answer; `None` keeps it. A subscribed slot refuses
insertion if the entity snapshot, block state or offered stack cannot be represented.
Face, input-slot and stack limits still apply.

This is a read-only query on the entity's position, block state, saved data and
current slots, with no Host. The state is the block at this entity's own position,
not the block of the hopper, dropper or other caller.
Hoppers, droppers, default `ITEMS` and `STORAGE` inserts, and nonempty `/loot insert`
and `/loot replace block` offers ask it. Inserts query with the remaining offer
before clamping to room. Default `STORAGE.space_for` does not ask this hook: for a
subscribed slot it bounds insertion by physical room after face and input checks.
Menus use `menu_slot_rules` instead (`Slot.mayPlace`).

Seed a filter from an accepted write, not this query. Default `ITEMS` and `STORAGE`
writes to engine-managed slots emit `contents_changed` on commit (after source
settlement when the commit happens during `menu_quick_move`). A provider writing its
own storage can issue an explicit `set_changed` or seed the filter itself.
Side: server.

Return `Some` to set `allowed`; the first part returning `Some` wins.

```rust
fn can_place_item(&self, event: &mut CanPlaceItemEvent<'_>) -> Option<bool>;
```

### `can_take_item_through_face`

`WorldlyContainer.canTakeItemThroughFace`: whether the nonempty `stack` in `slot` of this
mod block entity's container may leave through `face`. `Some(true)` or `Some(false)`
replaces the declared answer, which is whether `ModContainer::outputs` lists the slot;
`None` keeps it. A subscribed container refuses the take if the entity snapshot, block
state or stack cannot be represented. The face's slots (`ModContainer::faces`,
`getSlotsForFace`) still bound which slots are asked.

This is a read-only query on the entity's position, block state, saved data and current
slots, with a read-only `Host` for anything else the answer turns on (an attachment, the
registries). The state is the block at this entity's own position. A hopper
below pulling through `Down` (`HopperBlockEntity.canTakeItemFromContainer`) asks it, and
so do `ITEMS` and `STORAGE` extracts through a side. An extract with no side does not:
as NeoForge's unsided item handler, it skips the face rules. Menus use
`menu_slot_rules` instead (`Slot.mayPickup`).
Side: server.

Return `Some` to set `allowed`; the first part returning `Some` wins.

```rust
fn can_take_item_through_face(&self, host: &dyn Host, event: &mut CanTakeItemThroughFaceEvent<'_>) -> Option<bool>;
```

### `menu_quick_move`

A player shift-clicked slot `slot` of the menu of the mod block
entity (`AbstractContainerMenu.quickMoveStack`, the method a Java
menu overrides), on the server, before the game's own routing:
move the stack where your block wants it. `subject` lends sequential
access to the live resident block entity (`subject.with_view(...)`),
the server `Host` (`subject.host()`), and atomic transactions
(`subject.transaction(...)`); `with_view` returns `None` if the block
entity was removed or replaced during the call. `slot` is the menu's
index: below `container_slots` it is a container slot (the block's own,
a linked slot, or a crafting result); from there on the player's inventory
(27 main slots, then the hotbar). After the live slot allows pickup,
`stack` copies what it holds. Take what you move out of `stack` and return
`Flow::Cancel`. The same source keeps the remainder (`None` empties it)
and the client gets the menu again. A result handler consumes its own inputs;
the remainder stays available for the inputs it leaves until the grid changes.
Left unhandled, the game undoes the listener's journaled writes before routing the
same menu click without a second pickup check. A later Part sees accepted proposals.

Writes through `subject.with_view(...)` validate at the boundary and apply to
the live resident block entity in place. Journaled writes and the source remainder
commit together; a refused move (invalid remainder, changed source or stale menu)
rolls them back. Implicit container notices (`BlockEntity.setChanged`) are delivered
after settlement, only to still-resident holders, and before `menu_slot_take`.
Explicit `BlockEntityRef::set_changed` calls are immediate; a same-block write made
by that notice's callback does not queue another notice.
A panicking callback loses its journaled writes and outputs and is disabled for this hook.
A later Part can still handle the move; if none does, a quick-move Part panic
causes a resync instead of falling back. A panic contained in a nested hook does
not by itself reject the move.

For a mod container on a vanilla menu type and on a mod menu type,
the left or right button, a slot that holds something and that the
mod's screen shows; not for a spectator or a dead player, a menu no
longer valid, nor during a drag.
Asked once per click, where vanilla asks `quickMoveStack` again while
it keeps moving the same item. The player's state is swapped in, so
`subject.host().players().acting_player()` names them.
Side: server.

Return `Flow::Cancel` to take it: this sets `handled`, and later parts are skipped.

```rust
fn menu_quick_move(&self, event: &mut MenuQuickMoveEvent<'_>) -> Flow;
```

### `on_chunk_unloaded`

The chunk holding this mod block entity is unloading
(`IBlockEntityExtension.onChunkUnloaded`): told once for each of its
mod block entities, on each side that holds a copy of it, before the
copy is dropped. `pos` is where it stands, `block_entity` its handle (the
one `host.block_entity` gave while it was loaded) and `entity` its data.
Release what your mod keeps for it here. Use the borrowed `entity` to
read its data while the row leaves the world; the handle identifies it,
but need not resolve through the Host during eviction. As
with `chunk_unload`, changes made in it aren't saved: the chunk
was saved before it unloads. Not told when the world closes, or on a
client when its level goes (a respawn, a dimension change, leaving).
Side: both.

```rust
fn on_chunk_unloaded(&self, host: HostSide, event: &mut OnChunkUnloadedEvent<'_>);
```

### `pre_remove_side_effects`

On the authoritative server, the block at `pos` is being replaced.
`state` is its outgoing state. Read the retiring block entity through
`entity`; its attachments are still available through the level host.
Use `effects` to suppress the base container scatter, scatter additional
slots, spawn positioned item entities or award experience. For item spawns,
`motion: Option<[f64; 3]>` selects random (`None`) or explicit (`Some`) velocity.
A non-finite motion returns `NonFiniteMotion` without affecting other calls.

The game scatters base contents first unless suppressed, then applies
contributed slots, positioned items and experience in that order.
Calls within each group keep their order. An empty slot takes the
position draws of `Containers.dropItemStack` without spawning anything.
Nothing from a panicking Part is applied. The level host permits reads
and random draws, not arbitrary writes; its `dimension()` names the dimension
the block is removed in. Update flag 256 skips the call.
Side: server.

```rust
fn pre_remove_side_effects(&self, level: &mut dyn LevelRandomHost, event: &mut PreRemoveSideEffectsEvent<'_>);
```

### `stateful_block_entity`

Opt a block with a registered block entity type into state-aware creation.
Asked once per block when a level's immutable factory ownership table is built.
Set true and never clear an earlier answer. For these blocks, `block_entity`
receives the actual state and no answer creates no entity. Existing entities
survive property changes within the same block.
Side: both.

```rust
fn stateful_block_entity(&self, host: &dyn Host, event: &mut StatefulBlockEntityEvent<'_>);
```
