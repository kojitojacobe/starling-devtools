# `BlockPart` (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `rotate`

A structure template is about to place the block `state` at `pos` turned by `rotation`
(`IBlockExtension.rotate`, where vanilla runs `state.mirror(mirror).rotate(rotation)`):
`state` is already mirrored, by the game and the `mirror` hook, and `rotated` starts at
the game's own answer (vanilla's table, or a mod block's template's). Set it to another
state of the same block to place that instead. A state of another block, or one the game
does not have, is refused and the game's answer kept. Asked for every block a template
places: world generation's structures, `/place template`, the structure block and the
jigsaw pieces that join them, and the template reads `LevelRef::visit_structure_template`
visits. Server-side, on the worldgen worker threads and on the server thread, with the
server's worldgen `context`: no `Host`, no writes; `context.state_property` reads a
property of a state and `context.state_with_property` builds states. A panicking part is
contained and the game's answer kept. Diverges from upstream: new hook.
Side: server.

Every part gets `event.rotated` in order and may add, change or remove rotated.

```rust
fn rotate(&self, context: &dyn WorldgenHost, event: &mut RotateEvent<'_>);
```

### `set_placed_by`

Runs on the server once for the placed block, after vanilla's `Block.setPlacedBy`
work and before `ItemPart::on_block_placed_by` for a block-item placement.
`state` is the placed block's state, read before the game-level steps that
can remove it (such as a wither pattern). `stack` is the original, read-only stack before consumption,
or `None` if no stack was supplied. `placer` is `None` for a dispenser or for
code placement. `LevelRef::set_placed_by` also reaches this part, without
firing the item notice. Writes through the `ServerHost` participate in the
current transaction, if one is open.
Side: server.

```rust
fn set_placed_by(&self, host: &mut dyn ServerHost, event: &mut SetPlacedByEvent<'_>);
```

### `should_check_weak_power`

`IBlockExtension.shouldCheckWeakPower`: set `check` to decide whether
indirect power is read through this block. `check` starts with vanilla's
conductor answer. `direction` is the input side of the block being powered,
opposite the queried block's output side. Authoritative servers only.
Side: server.

Every part gets `event.check` in order and may add, change or remove check.

```rust
fn should_check_weak_power(&self, level: &dyn LevelHost, event: &mut ShouldCheckWeakPowerEvent);
```

### `should_display_fluid_overlay`

Whether a fluid's side beside a block state uses the fluid's overlay sprite (water's `water_overlay`)
instead of its flowing sprite (`IBlockExtension.shouldDisplayFluidOverlay`): set `event.overlay`.
`overlay` starts with vanilla's test, true beside a `HalfTransparentBlock` or `LeavesBlock` (for a content
block, its template's class), so a part can turn the overlay on or off. `event.fluid` is the fluid as it is
asked: a source at amount 8, or a flowing fluid at amount 7, not falling. A fluid with no overlay sprite,
such as lava, draws its flowing sprite whatever the answer. The answer depends on the state and the fluid
alone and is resolved at join or explicit visibility refresh, never on a meshing worker: the client asks once for every state and fluid where
it resolves `block_render_visibility` (joining a world, `ClientHost::refresh_render_visibility`), and the
meshing workers read the table. The level and position are dropped: the meshing workers run no mod code.
With no part answering, nothing is asked and meshes are unchanged. Diverges from upstream: new hook.
Side: client.

Every part gets `event.overlay` in order and may add, change or remove overlay.

```rust
fn should_display_fluid_overlay(&self, host: &dyn ClientHost, event: &mut ShouldDisplayFluidOverlayEvent);
```

### `should_hide_adjacent_fluid_face`

Whether a block state hides the face a fluid beside it draws toward it
(`IBlockExtension.shouldHideAdjacentFluidFace`): set `event.hidden` and the fluid's face toward the block is
not drawn. `event.direction` points from the fluid to the block (Sunrise's reading, not checked), and
`event.fluid` is the fluid as it is asked: a source at amount 8, or a flowing fluid at amount 7, not falling.
`hidden` starts false. Vanilla's tests still apply first: a fluid beside the same fluid, or behind a face
that occludes it, draws no face there whatever the answer. The answer depends on the state and the fluid
alone and is resolved at join or explicit visibility refresh, never on a meshing worker: the client asks once for every state and fluid where
it resolves `block_render_visibility` (joining a world, `ClientHost::refresh_render_visibility`), and the
meshing workers read the table. The level and position are not arguments. With no part answering, nothing
is asked and meshes are unchanged. Diverges from upstream: new hook.
Side: client.

Every part gets `event.hidden` in order and may add, change or remove hidden.

```rust
fn should_hide_adjacent_fluid_face(&self, host: &dyn ClientHost, event: &mut ShouldHideAdjacentFluidFaceEvent);
```

### `should_redstone_wire_connect_to`

`BlockBehaviour.shouldRedstoneWireConnectTo`: set `connected` to say
whether redstone wire connects to the block `state` at `pos`.
`direction` points from the wire toward the neighbouring block, or is
None when the wire asks about the block above or below. `connected` holds vanilla's answer: change
it when the block is yours. Asked whenever wire settles its shape:
answer from `state` and `pos` without touching the world. When the
answer changes, and once the wire is placed, update its neighbours
(`level.update_neighbors`). Authoritative servers only.
Side: server.

Every part gets `event.connected` in order and may add, change or remove connected.

```rust
fn should_redstone_wire_connect_to(&self, level: &dyn LevelHost, event: &mut ShouldRedstoneWireConnectToEvent);
```

### `smoke_source`

`CampfireBlock.isSmokeSource` on both sides for the
block `state` under a campfire, as the campfire is placed or the block
under it changes: `Some(true)` for your own blocks makes the campfire a
signal fire whose smoke rises higher, as over a hay bale. The level is
read-only. The client asks during placement prediction. `None` keeps
vanilla's hay-bale check; `Some(false)` overrides it.
Side: both.

Return `Some` to set `smoke`; the first part returning `Some` wins.

```rust
fn smoke_source(&self, level: LevelSide, event: &mut SmokeSourceEvent) -> Option<bool>;
```

### `sound_type`

A block state's contextual sound type (`IBlockExtension.getSoundType`) is being read. `pos`
and `state` describe the block; `entity` is the id and type of the entity stepping, landing,
placing or digging, or `None` for a break or a dispenser placement. `cause` names the
action, and `sound` starts with the state's base sound type. Edit its event keys or base
volume and pitch without affecting the sound type's identity. The placing item
may supply its own placement event, and a horse's hoof sound uses the returned
type's identity. The game applies the action's normal factors and
lets the sound engine resolve it. An event absent from the sound resources plays nothing.
Supply keys parsed at load time, not raw names parsed again on every call.

The read-only level host (`LevelSide`) reads the side that asked, at the shared selection
sites and in client prediction alike: a part can pick a sound from a neighbouring block
(`IBlockExtension.getSoundType` receives a `LevelReader`). It reads blocks, states, light,
fluids, weather, enabled features, tags and resident block entities without loading
chunks, and has no container, shape or signal view.

Runs on the side that plays the sound. Keep answers a pure function of the inputs: the
placer's client and the server must agree. Mining hits and sculk growth do not ask this
hook. A mod that panics in this callback is reported and skipped by this hook for the
rest of the session; its unfinished edit is not used.
Side: both.

```rust
fn sound_type(&self, level: LevelSide, event: &mut SoundTypeEvent<'_>);
```

### `state_at_viewpoint`

The block state the camera at `viewpoint` sees of the block `state` at `pos`
(`IBlockExtension.getStateAtViewpoint`), so a partial fluid block, a tank or a
waterlogged mod block can show underwater fog only while the eye is really inside the
liquid. `seen` starts at `state`: set it to the state whose fluid and powder snow the
camera should read. Asked as the client finds the fluid at the camera
(`Camera.getFluidInCamera`) for the block at the eye, the block above it and the blocks
at the near plane's centre and corners: the fog, the field of view in a fluid, the
water vision, the sky's dark disc and conduit power's underwater vision read it. The
first-person water overlay uses the player's tick-sampled eye fluid instead; change its
eligibility with `camera_submersion`. The client host is read-only; answer from the event
alone, as the game asks every frame. With no
part on any block the subscription check skips the asks; otherwise each block read costs
one table lookup. Diverges from upstream: new hook.
Side: client.

Every part gets `event.seen` in order and may add, change or remove seen.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn state_at_viewpoint(&self, host: &dyn ClientHost, event: &mut StateAtViewpointEvent<'_>);
```

### `state_for_placement`

Choose a block's placement candidate (`Block.getStateForPlacement(BlockPlaceContext)`),
with `state` the block's own default state. This is not a placement notice:
code holding a `ServerHost` can call `LevelRef::state_for_placement` to ask
for a candidate without placing anything. The Part still has only its
`LevelHost` through `LevelSide`, not the caller's `ServerHost`.
Answer only for your blocks: put the state you want in `answer` as
`Some(Some(state))`, including a registered state of another block.
If this is an actual placement, survival and entity obstruction use that
candidate at the placement position, but the selected block's
`getStateForPlacement` is not called. A mod selecting a multi-cell block is responsible for
checking its footprint: `setPlacedBy` does not recheck its companion
cell. Sunrise also requires creative-operator permission to select a
game-master block. An unknown state falls back to ordinary placement.
Refuse with `Some(None)`: the block goes nowhere and the stack is kept,
as vanilla's `null`. Left empty, the block's own placement runs. `context` is
vanilla's `BlockPlaceContext` (the clicked face, the clicked position,
`source` distinguishing `PlacementSource::Player { yaw, pitch, sneaking, rotation }`
from a non-player `PlacementSource::Directional { direction }`, whether the
clicked block is being replaced, and the item key in hand, not an item stack
or its components). `rotation` overrides `getRotation` alone, for a fake player
whose placement rotation differs from its yaw (`PlaneDirectionalPlaceContext`),
while the horizontal and nearest-looking directions still follow `yaw` and `pitch`.
For a directional source, whether the clicked block is
replaced is the game's answer from the clicked block, as
`DirectionalPlaceContext.replacingClickedOnBlock()` is, and a block whose own
rule reads the placer's vertical look (pointed dripstone) has no vanilla answer:
left empty, that placement is refused (`PlacementStateError::NoVerticalLook`
for `LevelRef::state_for_placement`), and answering replaces that rule. `fluid` is
the fluid in the position the block would go in, which a waterlogged block reads. Build the state from `state` with
`native_state_with_property`, and know whether `state` is yours with
`native_state_block`. It is asked for every placer that goes
through vanilla's placement (a player's `BlockItem.place`, a
dispenser's `DirectionalPlaceContext`). The item's `must_survive` controls
the ordinary final survival check. Standing/wall candidate survival and
entity obstruction are independent. A trait mod returns
`Some(Some(state))` to choose a state, `Some(None)` to refuse, or
`None` to leave the answer to the next mod or vanilla. Changes to the event's fluid
copy are mod-provided data forwarded to later Parts, never consumed by the engine.
Asked on both sides, as vanilla asks it: a client asks it from its
placement prediction, with its loaded copy of the level (match
`LevelSide`). Reads a client can't answer, tag tests among them, are
`None` there, and `BlockEntityPartState::state_in` gives its default:
never answer from those as if they were the server's. A client refusal
keeps its stack unspent until the server answers. Answer `None` on a
client where only a server can decide: the template's rule then
predicts, and the server still decides.
Side: both.

Return `Some` to propose `answer`; the first accepted answer wins.

```rust
fn state_for_placement(&self, level: LevelSide, event: &mut StateForPlacementEvent<'_>) -> Option<Option<BlockState>>;
```

### `step_on`

`Block.stepOn` in `Entity.applyEffectsFromBlocks`, before inside-block effects.
It runs on the block at `getOnPosLegacy` for a grounded body affected by blocks,
including an item whose idle tick did not move. `state` and `pos` name that same
contact; the position need not be the actual supporting cell. Each applicable
effects pass gets its own callback.

`stepping_carefully` is the body's `Entity.isSteppingCarefully` at this contact.
`movement` is its current velocity. Set it to change the velocity before the
inside effects and later drag. There is no veto.
`bounds` is the body's current world-space box, `[min, max]` in XYZ order.
Only Parts on the contacted state run, after that block's vanilla step behavior.
The server lends the level random host as `fall_on` does, and accepts
`event.write_entity(EntityWrite::…)` for the stepping entity before the inside scan.
Hurt writes apply to players, mobs, dropped items and experience orbs.
Use `LevelHost::entity_type_is_living(event.kind)` when the block only affects living
bodies, as magma does.
Boats and minecarts take `Hurt` from this contact; their `entity_inside`
contact does not deal it yet (#4177). Armor stands and projectiles ignore contact hurt.
`event.request(LandingWrite::…)` queues a change at `pos` through the `fall_on`
drain: requests apply at the batch end if `pos` still holds `state`.
A Part's invalid block state or non-finite movement or damage discards only its
own outputs; earlier edits remain, and the next Part sees the last accepted movement.
The client lends a read-only level and accepts only movement edits.
Keep movement answers consistent between the two sides and on replay.
Side: both.

Every part gets `event.movement` in order and may add, change or remove movement.

```rust
fn step_on(&self, level: LevelRandomSide, event: &mut StepOnEvent<'_>);
```

### `tick_block`

An authoritative server's `ServerLevel.tickBlock` is about to run a
due scheduled tick of the block `state` at `pos` (`BlockState.tick`):
the block is still the one the tick was scheduled for. Change the
block with `LevelWriteHost::set_block_property` and set `handled` to skip the
block's own tick; a block changed without `handled` takes its own
tick as it is now, if it is still the tick's block.
If the block's owner subscribes and is disabled, the occurrence is held
before dispatch, including for any enabled Parts attached to the block.
Once re-enabled, the held occurrence is dispatched once with its original
deadline, priority and order.
Side: server.

Return `Flow::Cancel` to take it: this sets `handled`, and later parts are skipped.

```rust
fn tick_block(&self, level: &mut dyn LevelWriteHost, event: &mut TickBlockEvent) -> Flow;
```

### `tool_modified_state`

The state the block `state` becomes under a tool action (`IBlockExtension.getToolModifiedState`:
an axe's strip, scrape or wax-off, a shovel's flatten or douse, a hoe's till), asked of the
block a tool is used on (`tool.pos`). `final_state` starts with vanilla's answer, `None` for a
block the tool does nothing to: set it to `Some(new)` to allow the action or replace its
result (a mod log an axe strips, a path a shovel makes), and `Cancel` it to deny the action,
so the tool does nothing. `tool.simulated` says the game is only asking what the tool would
do (`LevelRef::block_transform`, NeoForge's `simulate`): answer the same and change nothing in
the world. A part answers before the global `block_tool_modification`, which still hears the
result and may change or cancel it; a cancelled part skips it. Asked for the block's own parts only, so
a block with none costs nothing.
A disabled owner's subscribed transform suppresses the unchanged template result,
not the ability's notification or a listener's replacement. The global hook still
sees the candidate, and later abilities can be tried if this one has no result.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later parts are skipped.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn tool_modified_state(&self, host: &dyn Host, event: &mut ToolModifiedStateEvent<'_>) -> Flow;
```

### `update_shape`

An authoritative server is about to compute the state the block
`state` at `pos` takes now that its neighbour in `direction` is
`neighbour` (`BlockBehaviour.updateShape`). `state` may not be in the
world yet (a piston landing it): decide from `state`, not from the
block at `pos`. Answer only for your own blocks: put the new state in
`new` (`state` keeps the block as it is; air breaks it, with its drops,
on a neighbour update) and the block's own `updateShape` doesn't run,
nor the ticks it would schedule. The level is read-only, as vanilla's
`LevelReader`; ticks go through `native_schedule_block_tick` and
`native_schedule_fluid_tick` with `ticks` (`ScheduledTickAccess`). It
runs often, at least six times per `setBlock` that updates shapes
(more for redstone wire's diagonals and knock-on updates): keep it
short.
A disabled owner's subscribed update keeps the input state instead of running the template.
Side: server.

Return `Some` to propose `new`; the first accepted answer wins.

```rust
fn update_shape(&self, level: &mut dyn LevelTicksHost, event: &mut UpdateShapeEvent) -> Option<BlockState>;
```

### `use_item_on`

`BlockBehaviour.useItemOn`: the block's own behaviour, with the
held item, on either hand and both logical sides, after the `Block` phase.
`None` defers to the template; `TryWithEmptyHand` selects `useWithoutItem`
on the main hand, and `Pass` or `Fail` lets the item try its `useOn`.
`Success` predicts a swing; `SuccessServer` and `Consume` do not.
The client host allows reads and local effects, not server writes.
A disabled owner's subscribed interaction passes without running the block template.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn use_item_on(&self, host: HostSide, event: &mut UseItemOnEvent<'_>) -> Option<mod_api::InteractionResult>;
```

### `use_without_item`

`BlockBehaviour.useWithoutItem`: the captured state's empty-hand method,
on the main hand of either logical side when the selected block-use result
is `TryWithEmptyHand`, including from cancellation of the `Block` phase.
`event.click.stack` still describes what the hand holds. `None` defers to
the template; a supplied result replaces it. `Pass`, `Fail` and
`TryWithEmptyHand` proceed to the item without retrying the empty method.
Only `Success` predicts a swing; the client host allows reads and local effects.
A disabled owner's subscribed interaction passes without running the block template.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn use_without_item(&self, host: HostSide, event: &mut UseWithoutItemEvent<'_>) -> Option<mod_api::InteractionResult>;
```

### `weak_changes`

Whether this block receives block entity changes through an adjacent conductor. Starts false.
Side: server.

Every part gets `event.receive` in order and may add, change or remove receive.

```rust
fn weak_changes(&self, level: &dyn LevelHost, event: &mut WeakChangesEvent);
```
