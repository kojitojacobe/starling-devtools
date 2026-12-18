# `BlockPart` (parte 1/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `add_destroy_effects`

Asked on the client before a non-air state's destruction debris. `state` is the
destroyed state, not what the client now sees at `pos`; an invisible state can still
be asked. Return `Flow::Cancel` to replace or omit the burst, or `Flow::Continue` for
the normal burst (even if the state normally suppresses terrain particles). The break
sound is independent. `random` is the client level's random.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later parts are skipped.

```rust
fn add_destroy_effects(&self, host: &mut dyn ClientHost, event: &mut AddDestroyEffectsEvent<'_>) -> Flow;
```

### `add_hit_effects`

Asked on the client for the non-air, visible block being hit, after its optional hit
sound and before any outline sampling. Return `Flow::Cancel` to replace or omit the
crumb, or `Flow::Continue` for the normal crumb (even if the state normally suppresses
terrain particles). The supplied face is the one being hit. `random` is the level's
random, also used by a call to `LevelRef::add_breaking_particles` during this callback.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later parts are skipped.

```rust
fn add_hit_effects(&self, host: &mut dyn ClientHost, event: &mut AddHitEffectsEvent<'_>) -> Flow;
```

### `adjacent_block_path_type`

The optional contribution of the neighbour `event.state` at `event.pos`
(`IBlockExtension.getAdjacentBlockPathType`). `event.path_type` is that
neighbour's own classified type, not the node's type. The readonly host
reads the owning level. `Some` immediately becomes the node's type and
ends the scan, even if equal to its current type; `None` keeps that
neighbour's fluid and vanilla fallback, never suppressing it. Vanilla
water contributes through its classified path type: a solid waterlogged
block remains `Blocked`. Custom fluids default to `WaterBorder`. Neighbours
are visited x, then y, then z, each from -1 to 1, excluding the node's
own column. No mob is supplied. These answers run after static
classification; per-search evaluator caches remain.
Diverges from upstream: new hook.
Side: server.

Return `Some` to set `adjacent`; the first part returning `Some` wins.

```rust
fn adjacent_block_path_type(&self, host: &dyn Host, event: &mut AdjacentBlockPathTypeEvent) -> Option<mod_api::PathType>;
```

### `affect_neighbors_after_removal`

`Block.affectNeighborsAfterRemoval` for a mod's block: an authoritative server removed the
block `state` from `pos` (`moved`: a piston pushed it) and has run its template class's own
updates. Push onto `updates` the neighbour updates it wants, in order: `OutputSignal`
(`updateNeighbourForOutputSignal`), `Neighbours` (`updateNeighborsAt`) and
`NeighboursExcept(direction)` (`updateNeighborsAtExceptFromFacing`); the level runs each
at once, as the block's own override would. Answered from inside the level's write: it
reads, and cannot write blocks or spawn entities.
Side: server.

Every part gets `event.updates` in order and may add, change or remove updates.

```rust
fn affect_neighbors_after_removal(&self, level: &dyn LevelHost, event: &mut AffectNeighborsAfterRemovalEvent<'_>);
```

### `analog_output`

`BlockState.getAnalogOutputSignal`: the signal a comparator reads from
the block `state` at `pos`, `face` the side that touches the comparator
(or the conductor in front of it). `output` holds vanilla's answer:
change it when the block is yours (0 to 15; anything else is clamped).
Asked only for blocks `has_analog_output` answered for, from
inside the level's update: don't change the world here. When the
answer changes without the block's state changing, call
`level.update_neighbors(host, pos, state, NeighbourUpdate::OutputSignal)`; a change of
state through `LevelRef::set_block` or `LevelRef::set_block_property`
(or `LevelWriteHost` inside a block tick, with neighbour updates on)
tells the comparators itself, as vanilla's `Level.setBlock` does.
Authoritative servers only. Version 2 supplies `&mut dyn LevelRandomHost`: use
`container_signal` for vanilla's comparator read, which may unpack unopened loot.
The level's random stream remains in vanilla order. Other world edits stay forbidden.
Side: server.

Every part gets `event.output` in order and may add, change or remove output.

```rust
fn analog_output(&self, level: &mut dyn LevelRandomHost, event: &mut AnalogOutputEvent);
```

### `animate_tick`

A client's random display tick of the block `state` at `pos` (`Block.animateTick`):
`ClientLevel.animateTick` picked `pos` among the 667 random positions within 16 and the
667 within 32 blocks of the player it samples each client tick. Add particles with
`host.add_particle` and play sounds with `host.play_local_sound`: a torch's smoke, a
furnace's flames, redstone ore's dust. `level` is the client's level, `random` its random
(`ClientLevel.random`, the one vanilla lends `animateTick`), so a port keeps Java's odds:
`random.next_float() < 0.04` as `random.nextFloat() < 0.04f`. Only parts on the picked
state's block are called, inside the pick: after the block's own vanilla effects, before
its fluid's and the next pick. A block with no part answering costs the sampler one table
lookup. Never called on a server, nor for a screen's scene. A resource pack's Polytone
`disable_particles` on the block stops the part's call too, as it stops the block's own.
Side: client.

```rust
fn animate_tick(&self, host: &mut dyn ClientHost, event: &mut AnimateTickEvent<'_>);
```

### `beacon_color_multiplier`

The colour the block `state` at `pos` gives the beam of the beacon at `beacon_pos`
(`IBlockExtension.getBeaconColorMultiplier`), asked as the beacon builds its beam sections
one block at a time. `color` starts at the block's own answer: the beacon's white and a
stained glass block's or pane's dye colour, empty for the rest. Set `Some(rgb)` to tint
the beam as stained glass does (a colour unlike the section below starts a new section
mixed half and half with it), or `None` to let the beam pass untinted, or stop at an
opaque block other than bedrock, as vanilla does. The beam takes the red, green and blue
channels; alpha is ignored. Asked on both sides, since a client builds the beam it draws
from the blocks it has, with the level read-only: register the mod on both and answer
the same on each. With no part attached to the state, the game checks the hook
subscription and the block key before any event conversion, so the cost is one table
lookup per block above a beacon. Diverges from upstream: new hook.
Side: both.

Every part gets `event.color` in order and may add, change or remove color.

```rust
fn beacon_color_multiplier(&self, host: &dyn Host, event: &mut BeaconColorMultiplierEvent<'_>);
```

### `block_jump_factor`

The jump factor of a block state this part is attached to (`Block.getJumpFactor`, which `Entity.getBlockJumpFactor` reads for the player, the cube, the panda, the rabbit and every other living jumper) is being read; vanilla's values are 0.5 for honey and 1.0 for the rest. A part may change `factor` (`event.factor`). The entity reads the block at its feet and, when that gives 1.0, the block below it, so a changed factor takes part in that choice exactly as the block's own would. It runs for each read, on both sides and on the client's replayed ticks, so register the mod on both and keep the listener a pure function of its inputs. It is given the loop `context` of the side that ticks the entity, and takes no `Host`. NeoForge's counterpart `Block.getJumpFactor()` is a method of the block, with no bus event, so this is a part method only; a mod reacting to its own blocks uses this part. Diverges from upstream: new hook.
Side: both.

```rust
fn block_jump_factor(&self, context: &dyn LoopContext, event: &mut BlockJumpFactorEvent);
```

### `block_path_type`

The optional classification of `event.state` at `event.pos`
(`IBlockExtension.getBlockPathType`). Asked before every vanilla rule,
including air and `is_pathfindable`. `Some` replaces the whole static
classification; `None` declines to vanilla. The read-only level host is the
level that owns `pos`, so the same state may answer differently at different
positions.
No mob is supplied: engine callers in NeoForge pass null. The server's
4096-slot positional cache stores the final static classification, including
Open, until a matching block-updated notification or slot collision. It
survives time, reload and chunk lifetime. Ordinary writes clear only on
actual change with UPDATE_CLIENTS and full status at least BLOCK_TICKING;
direct block-entity notifications clear even unchanged state. Neighbour
and mob-specific adjustments run afterwards, outside that cache.
Diverges from upstream: new hook.
Side: server.

Return `Some` to set `path_type`; the first part returning `Some` wins.

```rust
fn block_path_type(&self, level: &dyn LevelHost, event: &mut BlockPathTypeEvent) -> Option<mod_api::PathType>;
```

### `block_render_visibility`

Hides a block state from the mesher: set `event.hidden` and the state draws nothing, as if its blocks were air. Its neighbours' faces toward it show, it no longer hides what is behind it, and its fluid layer and block entity are not drawn; light, collision and the server are untouched. The answer depends on the state alone and is resolved at mesh time, never per frame: the game asks once for every state when the client joins a world, and again for every state each time a mod calls `ClientHost::refresh_render_visibility` (a toggle, an ore scanner). Attach the part to vanilla blocks with `block_part_tag`. With no mod answering, the mesher pays nothing.
Side: client.

Every part gets `event.hidden` in order and may add, change or remove hidden.

```rust
fn block_render_visibility(&self, host: &dyn ClientHost, event: &mut BlockRenderVisibilityEvent);
```

### `block_signal`

The redstone signal the block `state` at `pos` gives on its `face`, the
side that touches the block reading it: `BlockState.getDirectSignal`
when `direct` (what passes through a block it touches, as a lever's
does), else `getSignal`. `signal` holds vanilla's answer: change it when
the block is yours (0 to 15; anything else is clamped). Asked very often,
from inside the level's update, so answer from your own state: check the
block first, and don't read or change the world here. When the answer
changes, and once the block is placed, call
`level.update_neighbors(host, pos, state, NeighbourUpdate::Neighbours)`. Authoritative
servers only.
Side: server.

```rust
fn block_signal(&self, level: &dyn LevelHost, event: &mut BlockSignalEvent);
```

### `block_speed_factor`

The speed factor of a block state this part is attached to (`Block.getSpeedFactor`, which `Entity.getBlockSpeedFactor` reads for the player, mobs, boats and minecarts where vanilla reads it) is being read; vanilla's values are 0.4 for honey and soul sand and 1.0 for the rest. A part may change `factor` (`event.factor`). The entity reads the block at its feet and, when that is not water or a bubble column and gives 1.0, the block below it, so a changed factor takes part in that choice exactly as the block's own would. It runs for each read, on both sides and on the client's replayed ticks, so register the mod on both and keep the listener a pure function of its inputs. It is given the loop `context` of the side that ticks the entity, and takes no `Host`. NeoForge's counterpart `Block.getSpeedFactor()` is a method of the block, with no bus event, so this is a part method only; a mod reacting to its own blocks uses this part. Diverges from upstream: new hook.
Side: both.

```rust
fn block_speed_factor(&self, context: &dyn LoopContext, event: &mut BlockSpeedFactorEvent);
```

### `bounce_on`

An entity bounced off a block state this part is attached to (`Block.bounceOn`). `event.fall_distance` is the distance stored after fall handling, so a grounded boat can report zero. It fires only when the entity bounced, just before vanilla sets its movement. `event.movement` is the movement the bounce leaves it (`x`, `y`, `z`): change it to change what the entity keeps. It runs inside the entity's move, on the level random host: it reads blocks and draws the level's random in vanilla's order, but writes nothing. Runs on the server for players, mobs and other bodies that bounce in the base move.
Side: server.

Every part gets `event.movement` in order and may add, change or remove movement.

```rust
fn bounce_on(&self, level: &mut dyn LevelRandomHost, event: &mut BounceOnEvent<'_>);
```

### `bounce_restitution`

A simulating entity's downward block collision asks for the contacted state's restitution
(`IBlockExtension.getBounceRestitution`, through `IEntityExtension.getBlockBounciness`).
`event.state` and `event.pos` are the pair selected by `Entity.move` at `getOnPosLegacy`.
That position uses the supporting block's column but need not be the supporting cell.
`event.entity` is the entity's id and `event.kind` is its type.

Set `event.factor` to change the block's coefficient, seeded with the block's own value.
For a nonliving entity the block's factor is multiplied by `0.8` in `f32` before comparing
it with the entity's bounciness. Non-finite edits are ignored; a zero factor does not veto
the entity's own bounciness. The query is skipped for a fall no faster than effective
gravity, a body suppressing bounce, or a state in `#minecraft:suppresses_bounce`.
This is distinct from `bounce_on`, which runs after the bounce is decided.

The read-only `LevelSide` is the side simulating the movement. Register on both sides and
answer as a pure function of the event and level: prediction and replay may ask again.
No random draws, persistent writes or counters should change an answer. Only Parts on the
selected state are asked; a client interpolating packets does not query a block.
Side: both.

Every part gets `event.factor` in order and may add, change or remove factor.

```rust
fn bounce_restitution(&self, level: LevelSide, event: &mut BounceRestitutionEvent<'_>);
```

### `break_progress_positions`

When a crack is set or changes stage, supply additional positions drawn
at that same stage. Only parts on the cracked `state` are called, for
both the local player's predicted crack and other players' cracks.
`positions` starts empty; the original `pos` is always drawn separately.
Answers are stored with the crack, not requested during rendering, and
disappear when the crack clears, expires or its client level closes.

Display bounds: at most 64 distinct extras, anywhere in the supplied
`level`. The origin and duplicates are dropped, and so is every extra past
the 64th; they produce a debug log, never a panic. The crack over a
position's block model is drawn only within vanilla's 32-block camera
distance (`LevelExtractor.extractBlockDestroyAnimation`), so an extra far
from the camera costs nothing there; a block entity's own draws read the
stage through `BlockEntityDrawContext::crumbling_stage`, as vanilla's
block-entity overlay does, with no distance filter of its own. These limits constrain only the display, not block
interaction. This hook changes neither break speed nor what breaks.
Side: client.

Every part gets `event.positions` in order and may add, change or remove positions.

```rust
fn break_progress_positions(&self, host: &mut dyn ClientHost, event: &mut BreakProgressPositionsEvent<'_>);
```

### `can_be_connected_to`

On an authoritative server, whether the block `state` at `pos` lets the fence, wall, or
iron bars or pane `connector` beside it connect to it
(`IBlockExtension.canBeConnectedTo`): the block being connected to answers, not the
connecting one. `kind` names the connector's vanilla rule, `direction` points from the
block toward the connector and `face_solid` is whether the block's face toward it is
sturdy. Asked once the connector's vanilla rule answered, each time the connector is
placed or settles its shape toward the block. `Some(true)` connects, `Some(false)`
refuses and `None` keeps vanilla's rule. The connector's own `connects_to` is asked
after, starting from this answer, and has the last word. A panicking part is contained
and vanilla's answer is used. The level is read-only. With no part attached to the
state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn can_be_connected_to(&self, level: &dyn LevelHost, event: &mut CanBeConnectedToEvent) -> Option<bool>;
```

### `can_be_hydrated`

Whether `fluid` at `fluid_pos` waters the farmland this part is attached to, the block
`state` at `pos` (`IBlockExtension.canBeHydrated`): set `hydrates` to `Some(true)` or
`Some(false)`, or leave it `None` for vanilla's rule, a fluid in `#minecraft:water`.
`FarmlandBlock.randomTick` scans the 9×2×9 box from `pos` (x and z from −4 to 4, y 0 and 1)
and asks only where the fluid is not empty, in x, then y, then z order; the first position
that hydrates ends the scan, and the farmland goes to moisture 7. A session water ticket
waters the farmland without scanning. Asked on an authoritative server; the level is read-only.
With no Part attached to the farmland, the scan is vanilla's.

If the content owner subscribed and is switched off, only earlier enabled Parts can answer.
An enabled mod's session water ticket or a fluid accepted by an earlier Part can still wet
the block. Otherwise the random tick keeps its state: water-tag fallback, rain and dry-out
are held. This does not prevent trampling. Diverges from upstream: new hook.
Side: server.

Return `Some` to set `hydrates`; the first part returning `Some` wins.

```rust
fn can_be_hydrated(&self, level: &dyn LevelHost, event: &mut CanBeHydratedEvent) -> Option<bool>;
```

### `can_drop_from_explosion`

On an authoritative server, whether the block `state` at `pos`, destroyed by
`explosion`, drops (`IBlockExtension.canDropFromExplosion`), asked where
`BlockBehaviour.onExplosionHit` asks `Block.dropFromExplosion`. `Some(false)` skips
what the drop runs: the block's `spawnAfterBreak` (an infested block's silverfish, an
ore's experience) and its loot; `Some(true)` runs them, even for TNT; `None` keeps
vanilla's answer, where only TNT drops nothing. The block is removed either way, and a
TNT still primes (`TntBlock.wasExploded` is not part of the answer). A panicking part
is contained and vanilla's answer is used. The level is read-only. With no part
attached to the state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Return `Some` to set `drops`; the first part returning `Some` wins.

```rust
fn can_drop_from_explosion(&self, level: &dyn LevelHost, event: &mut CanDropFromExplosionEvent<'_>) -> Option<bool>;
```

### `can_entity_destroy`

On an authoritative server, whether `entity` may destroy the block `state` at `pos`
(`IBlockExtension.canEntityDestroy`), asked where vanilla asks its per-block rule: the
wither's block break (`WitherBoss.canDestroy`: not `#wither_immune`), a dangerous
wither skull's blast (the entity is the skull, readable during the blast; only a block
it may destroy has its resistance capped at 0.8), the dragon's `checkWalls` (a
`#dragon_transparent` block is skipped before the part is asked, and a
`#dragon_immune` block stays even on a yes), a zombie's door breaking (asked as the
goal starts) and the turtle-egg `RemoveBlockGoal`'s target choice. `Some(true)` makes a
block vanilla spares destroyable for that entity, `Some(false)` spares one it would
break (the dragon is then in a wall), and `None` keeps vanilla's rule. The griefing
gate (`entity_mob_griefing`) runs first, so with griefing off nothing breaks whatever
the part says, and `living_destroy_block` can still keep a block the part allowed (the
egg goal's target choice fires no such event). Ravager: griefing event only. A
panicking part is contained and vanilla's rule is used. Asked every tick for each
block in the dragon's head, neck and body: answer fast, from the inputs. The host is
read-only. With no part attached to the state, the cost is one table lookup. Diverges
from upstream: new hook.
Side: server.

Return `Some` to set `may_destroy`; the first part returning `Some` wins.

```rust
fn can_entity_destroy(&self, host: &dyn Host, event: &mut CanEntityDestroyEvent) -> Option<bool>;
```

### `can_harvest_block`

Whether the player `player`'s tool harvests the block `state` at `pos`
(`IBlockExtension.canHarvestBlock`, what `Player.hasCorrectToolForDrops` asks of the block).
`can_harvest` starts with vanilla's answer: false for a block that needs a tool the player's
held item is not, true otherwise. Set it for your own block; false breaks the block and drops
nothing, and the dig is slowed as vanilla slows a wrong tool. The part answers first and the
global `player_harvest_check` hears the result, so a mod reacting to every block still has the
last word. Asked wherever the harvest rule is: the dig's progress (both sides, so a client
predicts it), the break and a door's break.
Side: both.

Every part gets `event.can_harvest` in order and may add, change or remove can_harvest.

```rust
fn can_harvest_block(&self, host: HostSide, event: &mut CanHarvestBlockEvent);
```

### `can_place_liquid`

`LiquidBlockContainer.canPlaceLiquid`: may the block at `pos` take `fluid`?
The first answering `BlockPart` returns `Some(true)` to accept as a
container on any template, or `Some(false)` to refuse as a container.
`None` leaves it to the next part, then to the template. A bucket may
still replace a replaceable block, or try the block beside the hit.

A player's bucket lends that player as `user`, including during client
prediction. The fluid utility lends its optional player; dispensers and
spreading fluid lend `None`. The host is
read-only on both sides. Answer from its reads, not from side effects.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn can_place_liquid(&self, level: LevelSide, event: &mut CanPlaceLiquidEvent) -> Option<bool>;
```

### `can_stick_to`

Whether the block state this part is attached to sticks to `other`, the state beside it
(`IBlockExtension.canStickTo`): set `sticks` to decide. `sticks` starts with vanilla's
answer: false for honey beside slime (as `is_slime_block` tells slime), otherwise true when
either state is sticky (`is_sticky_block`). Two blocks stick when each says it sticks to the
other, as `PistonStructureResolver` asks (NeoForge's `canStickToEachOther`), so a part that
answers false for one neighbour is enough to let go of it and a part cannot make a block
stick to one that refuses. The pair is asked from both sides, and the other block's part, if it
has one, answers its own side. Asked on an authoritative server while a piston resolves its
structure: answer from the two states, without touching the world. With no part attached to
the state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Every part gets `event.sticks` in order and may add, change or remove sticks.

```rust
fn can_stick_to(&self, level: &dyn LevelHost, event: &mut CanStickToEvent);
```

### `can_survive`

`BlockState.canSurvive` for `state` at `pos`
(`BlockBehaviour.canSurvive`), before the block answers it: as it is
placed (`BlockItem.canPlace`), from a shape update of a block whose
template checks it (a plant, a torch, a sign: false breaks the block
with its drops), and wherever else vanilla asks. `state` may not be in
the world yet, so decide from `state`. Answer only for your own
blocks: `Some(false)` refuses the spot, `Some(true)` allows it, and
the block's own rule doesn't run. The level is read-only. Asked on
every shape update of such a block: keep it short.
Asked on both sides, as vanilla asks it: a client asks it from its
placement prediction and its own shape updates, with its loaded copy of
the level (match `LevelSide`). Reads a client can't answer, tag tests
among them, are `None` there, and `BlockEntityPartState::state_in` gives
its default: never answer from those as if they were the server's.
Answer `None` on a client where only a server can decide: the template's
rule then predicts, and the server still decides.
Version 2 is catalog metadata; rebuild for the `LevelSide` signature.
A disabled owner's subscribed rule keeps that block type where it is already present
or settling after a piston move or fall, but refuses a new placement.
Side: both.

Return `Some` to set `survives`; the first part returning `Some` wins.

```rust
fn can_survive(&self, level: LevelSide, event: &mut CanSurviveEvent) -> Option<bool>;
```

### `can_sustain_plant`

`IBlockExtension.canSustainPlant` for the soil `ground` at `ground_pos` and the plant
`state` above it, asked before the plant answers its own `mayPlaceOn` (`may_place_on`)
wherever vanilla's plant rule reads its ground: when the plant is placed, from its shape
update and wherever else vanilla asks. `Some(true)` lets the plant stand there,
`Some(false)` refuses it (a planted one pops off when its ground changes to this block), and
left `None` the plant's own `may_place_on` answers, as vanilla's does. Answer only for your
own soil. The level is read-only. Runs on every shape update of a plant over a part's block:
keep it short.
Asked on both sides, as vanilla asks it: a client asks it from its placement prediction and
its own shape updates, with its loaded copy of the level (match `LevelSide`). Reads a client
can't answer, tag tests among them, are `None` there, and `BlockEntityPartState::state_in`
gives its default: never answer from those as if they were the server's. Answer `None` on a
client where only a server can decide: the template's rule then predicts, and the server
still decides.
Version 2 is catalog metadata; rebuild for the `LevelSide` signature.
A disabled owner's subscribed soil rule supports plants
of this type already above it or settling there, but does not authorize a new planting.
Side: both.

Return `Some` to set `sustains`; the first part returning `Some` wins.

```rust
fn can_sustain_plant(&self, level: LevelSide, event: &mut CanSustainPlantEvent) -> Option<bool>;
```

### `clone_item_stack`

`IBlockExtension.getCloneItemStack`, asked by
`ServerGamePacketListenerImpl.handlePickItemFromBlock` on the server.
`player` is the requesting player, available for reads through the Host.
`include_data` is true for a creative player picking with Ctrl. The request
carries no client hit face. Leave `stack` unset to keep the game's item.
Creative breaking, such as a beehive's `playerWillDestroy`, does not ask this query.
Side: server.

Return `Some` to propose `stack`; the first accepted answer wins.

```rust
fn clone_item_stack(&self, host: &dyn Host, event: &mut CloneItemStackEvent<'_>) -> Option<ItemStack>;
```

### `collision_shape`

The collision shape of the block state `state` at `pos` is being read for the collision
query `query` (vanilla's `BlockBehaviour.getCollisionShape(state, level, pos, context)`),
by an entity's move, a placement check or a projectile's path. `query` is vanilla's
`EntityCollisionContext`, captured when the query was made: the entity's id and class,
descending, placement, always-fluid, the main-hand item, and `is_above`. `shape`
starts as `None`, which keeps the shape the block would otherwise have (its declared one,
a context-keyed one, or the one its block entity published); a part that answers
`Some(shape)` replaces it for this query with a block-local [`VoxelShape`]. Build it
with `VoxelShape::try_from_boxes`, which rejects invalid geometry rather than imposing
a box count. A Part that panics or traps loses only its answer; the previously accepted
shape stands, and later Parts can still answer. It is asked on the owning tick thread
for every query that meets the state, as vanilla asks `getCollisionShape` for every block
of every sweep, so a change to the part's own state is seen by the next query. Fluid
passage and face support never ask. It
is given the loop `context` of the side that ticks the entity and takes no `Host`: the
part answers from `query` and the state it keeps itself, keyed by the entity's id (or by
`pos` and `query.dimension()`, the level the query is in) and synced to the client, which
asks the same question for its own prediction. A collision
query made inside the callback gets the empty-context answer, never a nested call.
Diverges from upstream: new hook.
Side: both.

```rust
fn collision_shape(&self, context: &dyn LoopContext, event: &mut CollisionShapeEvent<'_>);
```

### `connects_to`

Whether a fence, wall, or iron bars or pane of yours connects a side:
set `connected` to say whether the block `state` at `pos` connects toward
`neighbour`, the state beside it, `direction` pointing from the block to
that neighbour and `face_solid` whether the neighbour's face toward the
block is sturdy. `kind` names vanilla's rule, and `connected` holds its
answer: `ConnectionKind::Fence` is `FenceBlock.connectsTo` (a solid face, a
fence of the same kind or a gate across the arm), `Wall` is
`WallBlock.connectsTo` (a wall, a solid face, iron bars or a pane, or a
gate across the side; a connected side is still low or tall from the
block above) and `Bars` is `IronBarsBlock.attachsTo` for iron bars and
glass panes (a solid face, bars or a pane, or a wall; vanilla's rule
ignores `direction`). Change it, to false as well as to true, when the
block is your own. The neighbour's part answers first, in
`can_be_connected_to`, and `connected` starts from its answer: this
hook has the last word. Asked whenever the block settles its shape
toward a side or is placed, inside the level's update: answer from the
arguments without touching the world. Only the block's own part is asked, so
vanilla blocks cost nothing. Authoritative servers only. Contract version
`2`: version `1` was `fence_connects_to`, for fences alone and without
`kind`. Diverges from upstream: new hook.
Side: server.

Every part gets `event.connected` in order and may add, change or remove connected.

```rust
fn connects_to(&self, level: &dyn LevelHost, event: &mut ConnectsToEvent);
```

### `contents_changed`

A server-only, non-cancellable backing-block notice at `Container.setChanged` /
`BlockEntity.setChanged`, after the write and before dirty/comparator updates. Default
`ITEMS` and item `STORAGE` handlers coalesce implicit notices per backing block at root
commit, for vanilla containers and engine-managed mod slots. During `menu_quick_move`,
implicit notices publish only after a committed move settles its source slot (including
when the source is emptied), and never after an unhandled or refused move. If the original
backing container was removed or replaced, neither its replacement nor watchers receive
the deferred notice. Explicit `set_changed` notifies immediately, even for equal contents
and inside a transaction; the notice survives abort.
Direct `set_item_slot`, writes to storage a mod provides itself, and rollback restores
synthesize no notice. Nested writes to the backing block whose notice is active still
apply, with dirty/comparator updates, but do not re-enter or queue a second notice for
that block. Another block notifies normally. Double containers notify each backing
component, not the other half merely refreshed for comparators.
Vehicle/menu placeholder coordinates are excluded. The source level, pos and state
always name the changed backing block: `level` and `pos` are the `StorageSlot::level` and
`StorageSlot::pos` of any slot of the container that changed, so a double chest notifies
the owning half's `pos`. `observer` is `None` for its own Parts, or `Some`
for Parts of a block entity watching that source through `watch_contents`. Source Parts
run first, then a snapshot of observers in registration order; a stale observer is skipped.
A self-watch never duplicates the source callback. Registration changes affect the next
notice. Replaces the Create port positional `contents_changed` mixin for depot, package
and schematic storage; there is no matching NeoForge bus event.
Each Part runs in the existing storage journal. A panic discards that Part's tentative writes (including successful nested transactions), not the backing change that raised the notice or another Part's writes.
Side: server.

```rust
fn contents_changed(&self, host: &mut dyn ServerHost, event: &mut ContentsChangedEvent);
```

### `destroy_progress`

`BlockBehaviour.getDestroyProgress(state, player, level, pos)`: the share of `state` that
one tick of mining by `player` removes at `pos`, which the dig adds up until it
reaches 1. Answer for your own block in place of the game's math (hardness, tool, harvest
rule, efficiency, effects, block-break speed, submerged mining, the on-ground penalty and
`player_break_speed`), as a block that mines like another overrides it in vanilla: leave
`progress` unset to keep that math. `0.0` never breaks; `1.0` or more breaks at once.
To mine as another block, ask `PlayerRef::destroy_progress` for that block's position and
state from here, on the server (it takes a server host): inside this answer that query
gives the game's own math for the state and asks no Part again, so a chain of answers
cannot run without bound.
Asked on both sides wherever the dig's progress is, so a client predicts it: register the
mod on both and answer the same from both. A client without the mod predicts the game's
math, and the server's dig decides. Every tick of a dig asks it: keep it short.
Side: both.

Return `Some` to set `progress`; the first part returning `Some` wins.

```rust
fn destroy_progress(&self, host: HostSide, event: &mut DestroyProgressEvent) -> Option<f32>;
```

### `dispense_method`

`DispenserBlock.getDispenseMethod`, before the item's `dispense_item`:
the block the dispenser faces chooses what the dispense does, for any
item, including vanilla items, on the authoritative server (not
droppers). `state` is the block at `pos` moved by `facing` (air
included), and the part is asked only for that block. An answer wins:
no item part is asked and vanilla's behaviour
doesn't run. The answer is `dispense_item`'s: a remainder of None
empties the slot, `Some(stack)` replaces it (the hook owns
consumption: no extra item is removed afterwards), and `event` is the
level event played with the smoke: 1000 the click, 1001 the fail sound,
or 0 for no sound or smoke. Leave answer None and `dispense_item` decides.
In an open transaction in the dispenser's level, sound and smoke follow the behaviour's
published effects at the outermost commit and are discarded on abort.
The remainder is detached until the dispenser writes its slot. An invalid remainder is
reported without writing or notifying the slot, and no other behaviour runs. A disabled
owner's subscribed method skips the slot write and dispense events unless an earlier
enabled Part supplies a reply the engine accepts.
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn dispense_method(&self, host: &mut dyn ServerHost, event: &mut DispenseMethodEvent<'_>) -> Option<mod_api::Dispensed>;
```

### `enchant_power_bonus`

The enchanting power the supplied `state` at `pos` gives the table at `table_pos`
(`IBlockExtension.getEnchantPowerBonus`). `power` starts at 1.0 for a block in
`#minecraft:enchantment_power_provider`, 0.0 otherwise. Explicit reads return the answer
unchanged; offers and particle sampling ignore a non-finite override.

`level` is the read-only level for a live offer or explicit query. An explicit query can
occur during another callback and can ask about a state that doesn't occupy `pos`, with
either position outside the table's usual bookshelf scan. A nested query for a state
already answering enchanting power is refused regardless of level or position.
Offers and particle sampling apply the offset and transmitter checks. Only offers
convert the sum to a cost.

`level` is `None` when rebuilding the client particle snapshot at world entry, parts
reload or after received tags and their listeners have been published. Both positions are
the origin for this state-only snapshot. Particles use the cached answers, not a per-frame
dispatch. Any nonzero answer qualifies its state when the intervening block transmits.
Side: both.

Every part gets `event.power` in order and may add, change or remove power.

```rust
fn enchant_power_bonus(&self, host: &dyn Host, event: &mut EnchantPowerBonusEvent);
```

### `entity_inside`

An entity's block sweep crossed a block state this part is attached to (`Block.entityInside`), and the part is told mid-sweep, where vanilla runs the block's own `entityInside`. `event.precise` is `Entity.checkInsideBlocks`' flag: the entity moved nearly a block, or its box at the target touches the block. It runs inside the entity's move on the level random host (`&mut dyn LevelRandomHost`): it reads blocks and draws the level's random in vanilla's order, interleaved with the vanilla blocks the same walk visits. `event.apply` queues one of the five `InsideBlockEffectType`s, and `event.run_before`/`event.run_after` queue owned callbacks around an effect slot. When the sweep flushes (`InsideBlockEffectApplier.StepBasedCollector.applyAndClear`), each callback is lent an `&mut InsideEntityView<'_>` over the swept entity and its live level, stopping as soon as the entity dies. Level writes (`set_block`, `destroy_block`) apply directly to the live level with no touched-block state-unchanged skip or sibling-write rollback, and `hurt_with_source` resolves optional source handles directly without exposing a `Taken` refusal. A panic in the part call drops its staged work; a panic in a queued callback leaves completed live writes in place unless an existing transaction journals them. Either panic disables that mod's `entity_inside` callback for the session, logs the mod's ID, and queues a client error toast. Other mods' callbacks and built-in effects continue while the entity is alive. Fires for players, mobs, items and projectiles alike, each on the shared walk inside its own tick or batch. An item runs one sweep, after `step_on`; the same ordered slots hold built-in effects and Part callbacks.
Side: server.

Every part gets `event.effects` in order and may add, change or remove effects.

```rust
fn entity_inside(&self, level: &mut dyn LevelRandomHost, event: &mut EntityInsideEvent<'_>);
```

### `exp_drop`

Experience before enchantments (`IBlockExtension.getExpDrop`). First answer
replaces vanilla sampling; the global break_block event may override it.
Negative answers are clamped to 0; positive values are awarded as given.
A panic unwinds before the answer is applied.
Side: server.

Return `Some` to set `experience`; the first part returning `Some` wins.

```rust
fn exp_drop(&self, level: &dyn LevelHost, event: &mut ExpDropEvent<'_>) -> Option<i32>;
```

### `explosion_resistance`

On an authoritative server, the explosion resistance of the block `state` at `pos`
against `explosion` (`IBlockExtension.getExplosionResistance`), asked as a ray of the
blast enters the block (`ExplosionDamageCalculator.getBlockExplosionResistance`). The
answer replaces only the block's own value (`BlockProperties.explosion_resistance`);
vanilla combines it with the cell's fluid via `max` (`0.0` for empty fluid, `100.0` for
water or lava). What vanilla applies after the block's value keeps winning: a respawn
anchor's water cell, a TNT minecart's rails and the blocks under them (never asked) and
a dangerous wither skull's 0.8 cap. Any finite answer is accepted (negative answers
combine with the cell's fluid resistance via `max`); a non-finite answer is refused and
the block's own value is used; a panicking part is contained and the block's own value
is used. A ray asks once per block it enters, so keep the answer a pure function of the
inputs. The level is read-only. With no part attached to the state, the cost is one
table lookup. Diverges from upstream: new hook.
Side: server.

Return `Some` to set `resistance`; the first part returning `Some` wins.

```rust
fn explosion_resistance(&self, level: &dyn LevelHost, event: &mut ExplosionResistanceEvent<'_>) -> Option<f32>;
```

### `explosion_resistance_is_pure`

Whether this part's `explosion_resistance` answer depends only on the state and the explosion, not on the position or the level around it: then a batched read (`LevelRef::explosion_resistances`) asks it once a state per call instead of once a cell. False unless the part says so; the answer stays a pure function of its inputs either way.

```rust
fn explosion_resistance_is_pure(&self) -> bool;
```

### `fall_on`

An entity landed on a block state this part is attached to (`Block.fallOn`), after falling `event.distance` blocks. Writable `event.distance` and `event.damage_multiplier` feed the fall calculation before hurt and sounds. The multiplier starts at the block's vanilla value (normally 1.0). Damage is `floor((distance + 1e-6 - safe_fall_distance) * damage_multiplier * fall_damage_multiplier_attribute)`, with safe fall distance 3 by default. Halving distance is not halving damage. Zero multiplier or a distance within the safe fall prevents damage and generic fall sounds. An entity that cannot be hurt by the fall (creative, fall immune) is told with zero multiplier and keeps its immunity, and a cancelled fall still lands. It runs inside the entity's move, on the level random host: it reads blocks and draws the level's random in vanilla's order, and cannot write. A write the override makes (farmland turning to dirt, a turtle egg breaking) is asked with `event.request(LandingWrite::SetBlock(state))` or `LandingWrite::DestroyBlock { drop }` and lands at the block the entity landed on once the entity's batch has ticked, in the order asked, if the block is still the state it landed on. SetBlock takes an API BlockState. The complete requested batch is checked before queuing: an invalid key or ordinal refuses all writes and sibling outputs from that callback, including distance and multiplier. The original landed-state guard is checked once per batch, not between its ordered writes. Players, mobs and dropped items land here (an item as an `EntityRef` of kind `minecraft:item`, with zero multiplier: items take none); projectiles and the other entities do not.
Side: server.

Every part gets `event.damage_multiplier` in order and may add, change or remove damage_multiplier.

```rust
fn fall_on(&self, level: &mut dyn LevelRandomHost, event: &mut FallOnEvent<'_>);
```

### `falling_tick`

A falling block of `state` ticked and is still in the air
(`IFallableExtension.fallingTick`): `entity` is the falling block, and `pos` the block
it is in (`Entity.blockPosition`) after its move. Heard once for each tick that ends with
it still falling, not in the tick it lands, drops as an item or is removed (that is
`Fallable.onLand`'s moment). The part can write to the level and, through `entity`, to
the falling block: its velocity, its position. The tick is recorded as it ends and
delivered once the level's falling blocks, primed TNT and orbs have ticked in this pass,
so a write lands on the stored falling block; a falling block gone by then is skipped.
Diverges from NeoForge: server only, where NeoForge also calls it on the client. Only a
state a part listens to is recorded; with no such part, one table lookup per falling
block per tick. Diverges from upstream: new hook.
Side: server.

```rust
fn falling_tick(&self, host: &mut dyn ServerHost, event: &mut FallingTickEvent);
```

### `fence_gate_in_wall`

Whether `state`, the neighbour of a fence gate, counts as a wall for
that gate's `in_wall` property (`FenceGateBlock.isWall`). Asked of the
neighbour's block part, on placement and horizontal shape updates on
both sides. `Some(true)` lowers the gate, `Some(false)` rejects this
neighbour, and `None` keeps vanilla's `minecraft:walls` tag check.
This does not change wall connections or pathfinding. Answer from
the state alone; the host is read-only.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn fence_gate_in_wall(&self, level: LevelSide, event: &mut FenceGateInWallEvent) -> Option<bool>;
```

### `fire_odds`

How fire treats the block `state` at `pos` on either side
(`FireBlock.setFlammable(block, igniteOdds, burnOdds)`). The client
reads ignite odds for placement and shape prediction; only the server burns blocks.
From the block's side `face`, the one facing the fire or the air fire may take, put
`(ignite, burn)` in `odds` for your own blocks, and vanilla's table
isn't read. Ignite odds above zero let fire stand beside the block and
spread into the air around it (planks 5, wool 30, leaves 30); burn odds
are how fast fire destroys it (planks 20, wool 60, leaves 60). `(0, 0)`
never burns, and a face with ignite odds of zero isn't flammable. Negative
answers become zero; burn odds cap at 300 (horizontal rolls are 300,
vertical rolls 250), and spread speed uses saturating arithmetic. A waterlogged state never burns and
isn't asked. Answer only for your own blocks and leave `odds` empty
otherwise; the level is read-only. Asked hundreds of times per fire
tick: keep it short.
Side: both.

Return `Some` to set `odds`; the first part returning `Some` wins.

```rust
fn fire_odds(&self, level: LevelSide, event: &mut FireOddsEvent) -> Option<(i32, i32)>;
```

### `friction`

The friction of `state` at `pos` (`IBlockExtension.getFriction`), for
an optional entity handle. The state need not occupy that position.
The read-only level host reads the side that made the query: blocks, states, light,
fluids, weather, enabled features, tags and resident block entities, as the other
level hosts do, without loading chunks. It has no container, shape or signal view and
answers `None` for those. Block-entity handles are the side's own: a client's is not
the server's, so answer from state both sides hold.
Set `event.friction` to answer; it starts at the state's own coefficient. Any finite answer is used as
given, as vanilla uses what `getFriction` returns; a non-finite one keeps that coefficient.
Runs on both sides, including during client replay. Keep the answer a pure
function of the event and the level reads.
Side: both.

```rust
fn friction(&self, level: LevelSide, event: &mut FrictionEvent);
```

### `has_analog_output`

`BlockState.hasAnalogOutputSignal`: set `output` for a block of yours
that comparators read (how full or far along it is, as a composter's
level), so they ask `analog_output`. Asked from inside the
level's update: answer from `state` alone. Authoritative servers only.
Side: server.

Every part gets `event.output` in order and may add, change or remove output.

```rust
fn has_analog_output(&self, level: &dyn LevelHost, event: &mut HasAnalogOutputEvent);
```

### `ignited_by_lava`

On an authoritative server, whether lava sets fire beside the block
`state` at `pos` (`LavaFluid.isFlammable`, the only reader of
`BlockStateBase.ignitedByLava`), asked from its side `face`, the one
that faces the air the fire would take, as lava's random tick looks
for something to light. `Some(true)` lets lava light it, `Some(false)`
refuses it, and left `None` the block's own flag answers, as vanilla's
does (planks, wool and leaves yes; stone no). Answer only for your own
blocks. The level is read-only.
Side: server.

Return `Some` to set `ignites`; the first part returning `Some` wins.

```rust
fn ignited_by_lava(&self, level: &dyn LevelHost, event: &mut IgnitedByLavaEvent) -> Option<bool>;
```

### `is_bonemeal_success`

`BonemealableBlock.isBonemealSuccess` for a block that answered
`is_valid_bonemeal_target`, after it did: set `success` to grow
it this time. Vanilla draws the level's random here
(`isBonemealSuccess(Level, RandomSource, BlockPos, BlockState)`).
Use `host.with_random(|rng| rng.next_int_bound(bound))` to draw from that
live stream in vanilla's order.
Authoritative servers only.
Side: server.

Every part gets `event.success` in order and may add, change or remove success.

```rust
fn is_bonemeal_success(&self, level: &mut dyn LevelRandomHost, event: &mut IsBonemealSuccessEvent);
```

### `is_fertile`

Whether the soil this part is attached to, the block `state` at `pos` under a growing crop,
counts as moist (`IBlockExtension.isFertile`): set `fertile` to decide. `fertile` starts
with vanilla's answer, `moisture > 0`. `CropBlock.getGrowthSpeed` asks it for each of the
3×3 blocks under a crop, stem or pitcher crop on its random tick, but only for a block in
`#minecraft:grows_crops`: a fertile one adds 3 to the speed, any other tagged block 1
(a quarter of that off-centre), so a block outside the tag is never asked. Asked on an
authoritative server; the level is read-only. With no part attached to the state, the
cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Every part gets `event.fertile` in order and may add, change or remove fertile.

```rust
fn is_fertile(&self, level: &dyn LevelHost, event: &mut IsFertileEvent);
```

### `is_fire_source`

On an authoritative server, whether the block `state` at `pos`, under a
fire, keeps that fire burning (`FireBlock.tick`'s check of the
dimension's `infiniburn` tag), asked on every tick of the fire above it:
`Some(true)` makes the fire endless, as netherrack does in the
overworld (rain doesn't put it out and it never burns out), and
`Some(false)` refuses a block the tag lists. Left `None`, the
dimension's tag answers. Asked only for the block under a fire, so its
side is always the top. Answer only for your own blocks. The level is
read-only.
Side: server.

Return `Some` to set `source`; the first part returning `Some` wins.

```rust
fn is_fire_source(&self, level: &dyn LevelHost, event: &mut IsFireSourceEvent) -> Option<bool>;
```

### `is_ladder`

Whether a living entity climbs the block state this part is attached to (`IBlockExtension.isLadder`, which `LivingEntity.onClimbable` asks of the block the entity stands in). `entity` is the climber's id and `pos` the block it stands in; `state` is that block's state. `ladder` starts with vanilla's answer, whether the block is in `#minecraft:climbable`, and a part may set either value: `true` makes the block climbable as a ladder is, `false` refuses it though the tag lists it. A gliding entity (`isFallFlying`) in a `#minecraft:can_glide_through` block, a spectator and a player who is flying are never asked, as vanilla never climbs for them, and an open trapdoor over a ladder climbs as before. Read for the player, the mobs, and the climbing a mod reads through `LivingRef::is_climbing`. It fires on both sides and on the client's replayed ticks, so register the mod on both and keep the listener a pure function of its inputs. It is given the loop `context` of the side that ticks the entity, and takes no `Host`. With no part attached to the state, the owning game checks the hook subscription and prepared API block key before any event conversion, so the cost is one table lookup. Armor stands never ask it. Diverges from upstream: new hook.
Side: both.

```rust
fn is_ladder(&self, context: &dyn LoopContext, event: &mut IsLadderEvent);
```

### `is_pathfindable`

Changes whether a path of a `PathComputationType` (`Land`, `Water` or `Air`) may go through a block state. `event.pathfindable` starts with the block's own answer. The answer depends on the state and the type alone: the game asks once per state and type when parts resolve, at world load and on every `/reload`, so path finding and spawning read the stored answer and a part cannot answer from a position, level or time. The state's `PathType` follows the `Land` answer as vanilla's does, unless the block has a type of its own (air, doors, fences, leaves, rails...): `Blocked` when it is no, else `Water` for a water state, else `Open`. `block_path_type` is asked after it.
Side: server.

Every part gets `event.pathfindable` in order and may add, change or remove pathfindable.

```rust
fn is_pathfindable(&self, host: &dyn Host, event: &mut IsPathfindableEvent);
```

### `is_possible_to_respawn_in`

Whether a player can respawn inside `state` at a forced spawn point
(`Block.isPossibleToRespawnInThis`). The server asks for the saved point
and the block above it when no applicable bed or anchor rule handles
the spawn, including when a bed or anchor cannot set spawn here.
`Some(true)` accepts the space, `Some(false)` refuses it, and `None`
keeps the block's vanilla predicate. The state alone determines the
answer; the host is read-only. This does not choose a bed or anchor's
stand-up position (see `respawn_position`).
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn is_possible_to_respawn_in(&self, host: &dyn Host, event: &mut IsPossibleToRespawnInEvent) -> Option<bool>;
```

### `is_scaffolding`

Whether the block state this part is attached to stops a sneaking player's slide down a climbable as scaffolding does (`IBlockExtension.isScaffolding`, which `LivingEntity.handleOnClimbable` asks of the block the player stands in). `entity` is the player's id and `pos` the block the player's position is in; `state` is that block's state. `scaffolding` starts with vanilla's answer, whether the state is `minecraft:scaffolding`, and a part may set either value: `true` lets a sneaking player keep sliding down a climbable in the block, as in scaffolding, and `false` stops the slide there though it is scaffolding. It is asked whenever the player is on a climbable and moving down, sneaking or not; the answer only matters while sneaking, and vanilla asks it of a `Player` only, so mobs never ask it. It fires on both sides and on the client's replayed ticks, so register the mod on both and keep the listener a pure function of its inputs. It is given the loop `context` of the side that ticks the player, and takes no `Host`. With no part attached to the state, the owning game checks the hook subscription and prepared API block key before any event conversion, so the cost is one table lookup. Diverges from upstream: new hook.
Side: both.

```rust
fn is_scaffolding(&self, context: &dyn LoopContext, event: &mut IsScaffoldingEvent);
```

### `is_signal_source`

`BlockState.isSignalSource`: set `source` for a block of yours that
gives a signal, so redstone wire beside it connects to it. Authoritative
servers only.
Side: server.

```rust
fn is_signal_source(&self, level: &dyn LevelHost, event: &mut IsSignalSourceEvent);
```

### `is_slime_block`

Whether the block state this part is attached to counts as a slime block to a piston
(`IBlockExtension.isSlimeBlock`, which `PistonStructureResolver` asks wherever it tells slime
from honey): set `slime` to decide. `slime` starts with vanilla's answer, true for
`minecraft:slime_block` only. The structure resolver reads it for the one pair that never
sticks, slime beside honey, so a block answering true is held apart from honey as slime is;
stickiness itself is `is_sticky_block`'s. Asked on an authoritative server while a piston
resolves its structure: answer from the state, without touching the world. With no part
attached to the state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Every part gets `event.slime` in order and may add, change or remove slime.

```rust
fn is_slime_block(&self, level: &dyn LevelHost, event: &mut IsSlimeBlockEvent);
```

### `is_sticky_block`

Whether the block state this part is attached to is sticky to a piston
(`IBlockExtension.isStickyBlock`): set `sticky` to decide. `sticky` starts with vanilla's
answer, true for `minecraft:slime_block` and `minecraft:honey_block`. A sticky block pulls
along the blocks beside it that `can_stick_to` lets it hold, so a piston moving one drags
its neighbours, and a structure of them moves as one (still at most twelve blocks). A
block that is not sticky still moves with a sticky neighbour that holds on to it, because
sticking needs one sticky side. Asked on an authoritative server while a piston resolves its
structure: answer from the state, without touching the world. With no part attached to the
state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Every part gets `event.sticky` in order and may add, change or remove sticky.

```rust
fn is_sticky_block(&self, level: &dyn LevelHost, event: &mut IsStickyBlockEvent);
```

### `is_valid_bonemeal_target`

A block nothing in Sunrise knows a `BonemealableBlock` for is about to
take bone meal: vanilla's `BonemealableBlock.isValidBonemealTarget`,
`state` the block's own state at `pos`. Answer `valid` for your own
blocks: the meal is used up on one as vanilla uses it up (the growth
particles and the sound follow, whether or not the roll below grows
it), from a player's `BoneMealItem.useOn`, from a dispenser and, on a
crop (a villager bonemeals only a `CropBlock`), from a villager. Asked
on both sides, as vanilla asks it on both, so a client predicts the
use with your answer: say no where you can only grow on a server
(match `LevelSide`). `Some(false)` refuses the meal, even on a block
whose template takes it (vanilla's `growCrop` then keeps the meal);
left `None`, the block keeps the `BonemealableBlock` its template gives
it, or takes no bone meal. A disabled owner's subscribed Part refuses bone meal.
Side: both.

Return `Some` to set `valid`; the first part returning `Some` wins.

```rust
fn is_valid_bonemeal_target(&self, level: LevelSide, event: &mut IsValidBonemealTargetEvent) -> Option<bool>;
```

### `item_after_vertical_collision`

`native_item_after_vertical_collision` lends a dropped item's active stack after vertical collision response, before block effects, merging and pickup. The block is the one selected by the legacy on-position query. `client` identifies prediction. Set `discard` (trait `Flow::Cancel`) or set the stack to None to consume the item without loot or pickup. A movement skipped by the normal item tick sends no notification. Bundles need "hooks": @API:item_after_vertical_collision@.
Side: both.

Return `Flow::Cancel` to take it: this sets `discard`, and later parts are skipped.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn item_after_vertical_collision(&self, host: HostSide, event: &mut ItemAfterVerticalCollisionEvent<'_>) -> Flow;
```

### `light_emission`

The light the block `state` emits at `pos` in `dimension`
(`IBlockExtension.getLightEmission`), for a block that declares
`dynamic_light: true`. The declaration is per block, not per state as
`hasDynamicLightEmission` is, because it lives on the block's row: every state
of a declared block is asked, and parts on other blocks are never asked, at any
moment (NeoForge asks on a block change and a queued check whether or not the
block declares). `emission` starts empty: set `Some(level)` to replace the
state's own light at that position, or leave it empty to keep it.
`LevelRef::get_light_emission` can explicitly query a candidate state that is not
the state at `pos`. Treat `state` as the emitter and use the named dimension and
position for context. Explicit reads return the raw value; only publication to
the light queue clamps an answer above 15. Asked
only on the thread that owns the level, both sides, with that level read-only,
as a chunk holding the block comes in, as an edit sets it and at
`LevelRef::check_light` (`LevelLightEngine.checkBlock`, on either side —
locally on a client without sending anything to the server); the light engine keeps
the answer until the cell's state changes or the chunk unloads, its workers
read only that answer, and it never asks on its own: an answer that reads more
than the state (the block below, the depth) calls `check_light` when that
changes. A client also asks its own parts again, at most once per cell, for the
sections a server's light update changed: a Sunrise addition, as the contract
asks on no light packet, for an answer that reads data the client receives
later. Not asked for the block's own rendered light, ambient occlusion or the
spawn rule, which take the state's light. The game may ask more often than the
contract does, so keep the answer a pure function of the level, `pos` and
`state`. Diverges from upstream: new hook.
Side: both.

Return `Some` to set `emission`; the first part returning `Some` wins.

```rust
fn light_emission(&self, host: &dyn Host, event: &mut LightEmissionEvent) -> Option<u8>;
```

### `makes_open_trapdoor_above_climbable`

Whether an open trapdoor above the block state this part is attached to climbs like a ladder (`IBlockExtension.makesOpenTrapdoorAboveClimbable`, which `LivingEntity.onClimbable` asks of the block under the open trapdoor a living entity stands in). `state` is that block's state and `pos` its position; `trapdoor` is the open trapdoor's state above it. `climbable` starts with vanilla's answer, true for a `minecraft:ladder` facing the trapdoor's way, and a part may set either value. Asked only once the trapdoor itself was not a ladder (`is_ladder` and the `#minecraft:climbable` tag), so it never makes a block that is a ladder stop climbing. A gliding entity in a `#minecraft:can_glide_through` block, a spectator and a player who is flying are never asked. Read for the player, the mobs, and the climbing a mod reads through `LivingRef::is_climbing`. It fires on both sides and on the client's replayed ticks, so register the mod on both and keep the listener a pure function of its inputs. It is given the loop `context` of the side that ticks the entity, and takes no `Host`. With no part attached to the state below, the owning game checks the hook subscription and prepared API block key before any event conversion, so the cost is one table lookup. Armor stands never ask it. Diverges from upstream: new hook.
Side: both.

```rust
fn makes_open_trapdoor_above_climbable(&self, context: &dyn LoopContext, event: &mut MakesOpenTrapdoorAboveClimbableEvent);
```

### `map_color`

The map colour the block `state` at `pos` in `dimension` shows on a map
(`IBlockExtension.getMapColor`, which `BlockState.getMapColor` asks): set `color` to a
`MapColor` id. `color` starts with the state's own colour, `StateFacts.map_color`. `MapItem.update`
asks it at four places: the dirt (10) and stone (11) noise of a level with a ceiling,
asked of the default states of those blocks at `BlockPos::ZERO`; every step of the scan
down from the surface, where 0 (`NONE`) keeps the scan going; and the final colour of the
scanned block, or of its fluid's block when the fluid is not sturdy on top. An answer
above 61 is not a `MapColor` id and is refused: the game logs it once per block, keeps
the colour the hook started with, and never panics. Asked on a server only, with the
level read-only. With no part attached to the state, the cost is one table lookup.
Diverges from upstream: new hook.
Side: server.

Every part gets `event.color` in order and may add, change or remove color.

```rust
fn map_color(&self, host: &dyn Host, event: &mut MapColorEvent);
```

### `may_place_on`

`VegetationBlock.mayPlaceOn` for the plant `state` on `ground` at
`ground_pos`. The plant inherits vegetation rules from its template or
opts into them in its block declaration. Only when the soil's
`can_sustain_plant` leaves the decision to the plant does this method
answer what it can stand on. Answer only for your own blocks. The level
is read-only.
Asked on both sides, as vanilla asks it: a client asks it from its
placement prediction and its own shape updates, with its loaded copy of
the level (match `LevelSide`). Reads a client can't answer, tag tests
among them, are `None` there, and `BlockEntityPartState::state_in` gives
its default: never answer from those as if they were the server's.
Answer `None` on a client where only a server can decide: the plant's
default rule then predicts, and the server still decides.
Version 2 is catalog metadata; rebuild for the `LevelSide` signature.
A disabled owner's subscribed rule preserves a plant of this type already
at the position or settling there, but does not authorize a new planting.
Side: both.

Return `Some` to set `may`; the first part returning `Some` wins.

```rust
fn may_place_on(&self, level: LevelSide, event: &mut MayPlaceOnEvent) -> Option<bool>;
```

### `minecart_pass`

A minecart passed over a rail block state this part is attached to (the moment `AbstractMinecart` calls `activateMinecart` on an activator rail, for every rail; Forge's `IBaseRailExtension.onMinecartPass`, which NeoForge 26.3 no longer has, so this hook has no counterpart). `event.entity` is the cart, `event.pos` the rail. With the old minecart physics it fires once per tick the cart is on a rail; with `minecart_improvements` once per track iteration, so a fast cart can pass several times in a tick. It fires after the cart's batch has ticked, not mid-move, so a write the part makes (a velocity change through the cart handle) lands on the stored cart, and a pass whose cart is gone or whose rail changed is dropped. Only a rail state a part listens for is recorded; with no such part nothing is kept. Diverges from upstream: new hook.
Side: server.

```rust
fn minecart_pass(&self, host: &mut dyn ServerHost, event: &mut MinecartPassEvent);
```

### `mirror`

A structure template is about to place the block `state` at `pos` mirrored by `mirror`
(vanilla's `BlockBehaviour.mirror(BlockState, Mirror)`, which a block overrides to flip its
own properties, as `state.mirror(mirror).rotate(rotation)` places it): `mirrored` starts
at the game's own answer (vanilla's table, or a mod block's template's). Set it to another
state of the same block to place that instead; the `rotate` hook then turns that state. A
state of another block, or one the game does not have, is refused and the game's answer
kept. Asked wherever `rotate` is for a mirrored template: world generation's structures,
`/place template`, the structure block, and the template reads
`LevelRef::visit_structure_template` visits; asked with `StructureMirror::None` too, as
vanilla's `StructureTemplate.placeInWorld` calls `mirror(NONE)`. Server-side, on the
worldgen worker threads and on the server thread, with the server's worldgen `context`: no
`Host`, no writes; `context.state_property` reads a property of a state and
`context.state_with_property` builds states. A panicking part is contained and the game's
answer kept. Diverges from upstream: new hook.
Side: server.

Every part gets `event.mirrored` in order and may add, change or remove mirrored.

```rust
fn mirror(&self, context: &dyn WorldgenHost, event: &mut MirrorEvent<'_>);
```

### `neighbor_changed`

An authoritative server is about to deliver `neighborChanged`.
State and block IDs are valid in this level's registries for this call.
The host is the level writer vanilla's `neighborChanged` gets: a part may read
its inputs (`signal`, `has_neighbor_signal`), schedule its tick, as a diode does
(`DiodeBlock.checkTickOnNeighbor`), and set blocks, as `RedstoneLampBlock` lights
itself at once (`level.setBlock(pos, state.cycle(LIT), 2)`). A write's own
neighbour updates run next, before the rest of the update that delivered this
call (`CollectingNeighborUpdater`), as `Level.setBlock` from inside
`neighborChanged` runs them. The block's own handling then runs with the state
it was called with.
Side: server.

```rust
fn neighbor_changed(&self, level: &mut dyn LevelWriteHost, event: &mut NeighborChangedEvent);
```

### `on_block_exploded`

An explosion destroys this block, before removal and while its live block
entity is readable. Writes are allowed; the engine still replaces the cell
with air afterwards, including a replacement written by the part.
Side: server.

```rust
fn on_block_exploded(&self, host: &mut dyn ServerHost, event: &mut OnBlockExplodedEvent<'_>);
```

### `on_block_state_change`

A write through `Level.setBlock` held and the block at `pos` changed from `old` to
`new` (`IBlockExtension.onBlockStateChange`), heard at the end of the write, where
vanilla runs `updatePOIOnBlockStateChange`: after the block-entity removal, `on_place`,
the client update, the neighbour updates and the neighbours' shape updates. The parts
of `old`'s block hear it, then, when the block changed, the parts of `new`'s block;
`state` is the state whose block's parts are asked. A write that `on_place` replaced
with another block is not heard; the write that replaced it is. Heard on both sides:
a server's writes, a client's replay of a piston's move and the blocks a client takes
from the server (`LevelSide` names which). Applied local predictions are heard at once
with `predicted: true`; server writes, settled corrections and all server-side writes
have `predicted: false`. A held server update is unheard until acknowledgement; a
confirmed prediction is not heard twice, and a denial hears predicted-to-server once.
Equal-state writes and unapplied guesses are not heard. The level is read-only.
A panicking part is contained. With no listener, one flag check builds nothing.
Diverges from upstream: new hook.
Side: both.

```rust
fn on_block_state_change(&self, level: LevelSide, event: &mut OnBlockStateChangeEvent);
```

### `on_caught_fire`

On an authoritative server, a neighbour of fire passed its burn roll.
`state` is still at `pos`; `face` points toward the fire. The spread,
burn and (when replacing with fire) ignite cancel gates run first.
The listener may write or schedule ticks, but the pending fire/air
replacement overwrites any write at `pos`, then TNT is primed.
Fire spread has no igniter and an empty stack, so neither is passed.
Lava, lightning, spread into air, flint and steel, TNT use, burning
projectiles, redstone and dispensers are outside this spread-only hook.
Side: server.

```rust
fn on_caught_fire(&self, level: &mut dyn LevelWriteHost, event: &mut OnCaughtFireEvent);
```

### `on_destroyed_by_player`

A player removes the block `state` at `pos` (`IBlockExtension.onDestroyedByPlayer`, called
from NeoForge's `ServerPlayerGameMode.destroyBlock` as the removal), with `tool`, a copy of
the stack in the player's hand taken before the tool wore (`None` for a bare hand), and
`will_harvest`, whether the break will drop loot (never in creative). `state` is the state
`playerWillDestroy` left, which has already run (a pot's cracking, piglin anger, a
tripwire's disarming, a creative shulker box's or beehive's drop). `will_harvest` is the
one harvest answer of the break: the tool's `hasCorrectToolForDrops` with the mods' harvest
listeners (`can_harvest_block`, then `player_harvest_check`) already applied, asked once
before the tool wore, as NeoForge's `canHarvestBlock`. Asked after `break_block` allowed
the break and after the tool wore, so the stack in the hand is no longer `tool`.
`destroyed` is whether the block was actually destroyed: `Some(true)` says the part
removed it itself, `Some(false)` that it stays (a block of layers losing one layer: change
it with the `host` and leave it standing), and either answer replaces the game's own
removal. `Some(false)` ends the break there: no drops or statistic, though the tool has
worn. Left `None`, vanilla's removal runs. Server-side, for every player of the world; the
first part answering wins. Asked of the block's own parts only, so a block with none costs
nothing.

Version 2: `playerWillDestroy` runs before the part, and no longer only when none answers;
`will_harvest` is the final answer including the mods' harvest listeners; `tool` is the
pre-wear copy; the tool wears before the removal, not after.
Side: server.

Return `Some` to set `destroyed`; the first part returning `Some` wins.

```rust
fn on_destroyed_by_player(&self, host: &mut dyn ServerHost, event: &mut OnDestroyedByPlayerEvent<'_>) -> Option<bool>;
```

### `on_destroyed_by_push_reaction`

On an authoritative server, a piston's move destroys the block `state` at `pos`
(`IBlockExtension.onDestroyedByPushReaction`), `direction` the way the blocks move and
`fluid` the fluid state the cell holds.
It is heard in `PistonBaseBlock.moveBlocks` after the block dropped its resources and
while it is still in its cell, before the cell becomes air. The removal still happens:
a write to `pos` is overwritten, and so is a write to any other cell of the move (the
other destroyed cells, the pushed blocks and the cells they move into, the arm), since
the pushed blocks were read before the destroy loop. Writes elsewhere stay; `ticks`
is the move's, so scheduled ticks stay too. A cancelled move (`piston_pre`) and a
client's replay of the move are not heard. A panicking part is contained. With no part
attached to the state, the cost is one table lookup per destroyed block. Diverges from
upstream: new hook; the removal is not replaceable here.
Side: server.

```rust
fn on_destroyed_by_push_reaction(&self, level: &mut dyn LevelWriteHost, event: &mut OnDestroyedByPushReactionEvent);
```

### `on_neighbor_change`

A neighbouring block entity changed, was created or removed. Vanilla comparator processing runs first.
Side: server.

```rust
fn on_neighbor_change(&self, level: &dyn LevelHost, event: &mut OnNeighborChangeEvent);
```

### `on_place`

A block of `state` was just written into the level on an authoritative server
(`BlockBehaviour.onPlace`, called from `LevelChunk.setBlockState`). It is heard for every
write that sets a new state and does not skip it: a player's placement, `/setblock`,
`/fill`, a structure, a piston landing a block. `old_state` is the state the write
replaced (the same block when only a property changed) and `moved_by_piston` says the
write came from a piston. A write whose flags skip `onPlace`
(`Block.UPDATE_SKIP_ON_PLACE`), and one whose block was already replaced again by the
removal of the old state, are not heard.
State IDs are valid in this level's registries for this call.

The host is the level writer `neighbor_changed` gets: a part may read its inputs
(`signal`, `has_neighbor_signal`), schedule its tick and set blocks, as `CopperBulbBlock`
does through `checkAndFlip` (`level.setBlockAndUpdate`). A write
goes through the level's ticks, so its neighbour updates run as vanilla's do, before the
rest of the write that delivered this call. The part runs before the block's own
`onPlace` handling, which then runs with the state it was called with. Dispatched only
to the parts on the placed state.
Side: server.

```rust
fn on_place(&self, level: &mut dyn LevelWriteHost, event: &mut OnPlaceEvent);
```

### `on_tree_grow`

A trunk placer is about to place the block under its trunk at `pos`, where the soil
`state` this part is attached to stands (`IBlockExtension.onTreeGrow`, asked from
`TrunkPlacer.placeBelowTrunkBlock`). Answer `Some(Some(state))` to place `state` there
through the tree's trunk setter, `Some(None)` to place nothing, or `None` to leave it to the
tree's `below_trunk_provider` (vanilla's trees place dirt unless the soil is in
`#minecraft:cannot_replace_below_tree_trunk`). A part that answers skips the provider and
its draws. Asked once per trunk, four times for the 2×2 trunks (giant, mega jungle, dark
oak). Draw only from `event.random`, the tree's own: your draws fall between the tree's, in
call order. Server-side, on the worldgen worker threads and on the server thread when a
sapling grows, with the server's worldgen `context`: no `Host`, no writes. NeoForge's
`feature` argument is left out: an inline tree feature has no key. Diverges from upstream:
new hook. A disabled owner's subscribed Part keeps the soil unchanged; the rest of
the tree still grows.
Side: server.

Return `Some` to set `soil`; the first part returning `Some` wins.

```rust
fn on_tree_grow(&self, context: &dyn WorldgenHost, event: &mut OnTreeGrowEvent<'_>) -> Option<Option<BlockState>>;
```

### `perform_bonemeal`

`BonemealableBlock.performBonemeal` for a block that answered
`is_valid_bonemeal_target` and whose `is_bonemeal_success`
said yes: grow it here, `state` its state at `pos`. The meal is used up
either way. Change the block with `LevelWriteHost::set_block_property`,
and schedule with `LevelTicksHost::schedule_block_tick`.
Authoritative servers only.
Side: server.

```rust
fn perform_bonemeal(&self, level: &mut dyn LevelWriteHost, event: &mut PerformBonemealEvent);
```

### `piston_carries_block_entity`

Whether a piston carries your block `state` at `pos` with its block
entity: asked at the last step of `PistonBaseBlock.isPushable`, after
the block's push reaction, for a block that is otherwise pushable,
whenever a piston's structure takes the block in. Left `None`, vanilla's
rule holds: a block with a block entity does not move, and any other
block does. `Some(false)` keeps the block in place at that position.
`Some(true)` lets a piston move it even with a block entity, which
travels with the block: taken out of the world as the move starts, with
its saved data and its attachments and without its removal side effects
(nothing drops), and put where the block lands as a new block entity of
that position, with a new ticker slot; a handle to the old position no
longer resolves. If the moving block is replaced before it lands, the
block entity is removed there as a broken block's is (a container drops
its contents). A save mid-move keeps it in the moving piston's tag. A
block entity, including a chest, moves only after its reaction permits movement
and this hook answers true. While the block moves it draws as its state, without its
block entity's drawing. Asked on both sides, as a client replays the
move on its own copy: answer the same on both, from the arguments,
without touching the world. Only attached block parts are asked; blocks
without a subscribed part pay only the dispatch guards. A block that only needs to move or not, or
to be popped or pushed only, is the push reaction's question, asked
before this one. The order is reaction first, then this shared block-entity
rule for push-pull, ignore-entity and push only; a wrong-direction push-only
answer refuses before this hook. Popped destroys and drops without asking it.
This hook is asked only for an otherwise-pushable block. A live owned payload
is required: data-only or unmaterialized vanilla entities remain refused.
Diverges from vanilla: push only never discards a block entity.
NeoForge has no counterpart: its
`IBlockExtension.getRelocability` is an unrelated region-copy query that
pistons do not ask. Diverges from upstream: new hook.
Side: both.

Return `Some` to set `movable`; the first part returning `Some` wins.

```rust
fn piston_carries_block_entity(&self, level: LevelSide, event: &mut PistonCarriesBlockEntityEvent) -> Option<bool>;
```

### `piston_push_reaction`

Resolve a state's piston reaction at load and reload on both sides. None keeps the
properties' reaction. Answers must depend only on state. Unbreakable blocks still
refuse movement. The reaction is checked first; push-pull, ignore-entity and push only
then reach the shared block-entity rule. An otherwise-pushable block with a block entity
moves only when `piston_carries_block_entity` answers true, using the carry machinery
to move its data and attachments without drops. No answer or false refuses the move.
Popped remains destruction with ordinary drops, and never asks the carries hook.
The carries hook is asked only for an otherwise-pushable block. Carrying also requires
a live owned payload; raw-only or currently borrowed native payloads remain refused.
Diverges from vanilla: push only never discards a block entity.
Side: both.

Return `Some` to set `reaction`; the first part returning `Some` wins.

```rust
fn piston_push_reaction(&self, event: &mut PistonPushReactionEvent) -> Option<mod_api::PushReaction>;
```

### `place_liquid`

`LiquidBlockContainer.placeLiquid`, before the template fills `state` at
`pos`. A bucket supplies a source `fluid`; spreading supplies the state
that would flow there. Live structure templates supply the displaced
fluid or a neighbouring source, without asking `can_place_liquid`.
The first `Some(bool)` replaces the template. Return true after storing
the fluid and scheduling any tick it needs, or false when it was not
placed. `None` leaves it to the next part, then to the template. A plain
bucket still empties on false, unlike a validated fluid-container operation.

Server only. As in vanilla, what a part writes stays written whatever it
answers: player buckets and the fluid utility keep its writes in the outer
transaction (a panicking part's are discarded), and spreading, dispensers
and live template restores write through the direct level write host. If a
transaction is open, those direct paths log and skip the part, leaving the
template's answer. On either host, `container_signal` reads stored
slots without generating deferred loot.
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn place_liquid(&self, level: &mut dyn LevelWriteHost, event: &mut PlaceLiquidEvent) -> Option<bool>;
```

### `play_break_sound`

Asked before the client plays a block's break sound: level event 2001, which a server
sends for a broken block and the client's own predicted break also plays; the server thread
never asks it. Return `Flow::Cancel` when the part played its own sound through
`ClientHost` (or wants none) and vanilla should stay silent. Otherwise vanilla plays the state's break sound at the block's centre,
at `(volume + 1) / 2` and pitch `* 0.8`. Air is never asked. The destroy particles that
follow are `add_destroy_effects`' business and are drawn either way.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later parts are skipped.

```rust
fn play_break_sound(&self, host: &mut dyn ClientHost, event: &mut PlayBreakSoundEvent) -> Flow;
```

### `play_hit_sound`

Asked before a mining hit sound, including the initial hit, every fourth breaking
tick, and the level-event route. Return Flow::Cancel when the part handled the
sound through ClientHost and vanilla should stay silent.
Otherwise vanilla plays the state's hit sound at (volume + 1) / 8 and pitch * 0.5.
The position and face identify the current hit; sculk growth is outside this hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later parts are skipped.

```rust
fn play_hit_sound(&self, host: &mut dyn ClientHost, event: &mut PlayHitSoundEvent) -> Flow;
```

### `rail_can_make_slopes`

Whether the rail `state` at `pos` may climb toward a raised rail beside it
(`IBaseRailBlockExtension.canMakeSlopes`). `can` starts true, as for every vanilla rail;
set false to keep it flat as it connects to its neighbours (`RailState`). Asked on an
authoritative server as a rail is placed or a neighbour changes it: answer from the
state and the position, without touching the world. With no part attached to the
state, the cost is one table lookup. Diverges from upstream: new hook.
Side: server.

Every part gets `event.can` in order and may add, change or remove can.

```rust
fn rail_can_make_slopes(&self, level: &dyn LevelHost, event: &mut RailCanMakeSlopesEvent);
```

### `rail_direction`

The track the rail `state` at `pos` lays for `cart`
(`IBaseRailBlockExtension.getRailDirection`), so a switch track or a one-way rail can
turn a cart differently from its stored shape. `shape` starts at the rail's `shape`
property. `cart` is the minecart moving on it, or `None` when the rail asks for itself:
as it connects to its neighbours (`RailState`) and as a minecart item is placed on it.
The cart's movement asks wherever it reads the track under it. Asked on both sides,
since a client predicts its own cart's motion: register the mod on both and answer the
same on each, from the level host and the event alone. With no part attached to the
state, the cost is one table lookup per rail read. Diverges from upstream: new hook.
Side: both.

Every part gets `event.shape` in order and may add, change or remove shape.

```rust
fn rail_direction(&self, level: LevelSide, event: &mut RailDirectionEvent<'_>);
```

### `rail_flexible`

Whether the rail `state` at `pos` may make corners
(`IBaseRailBlockExtension.isFlexibleRail`). `flexible` starts true for a plain rail and
false for the straight ones (powered, detector, activator); set false to keep it
straight at a junction. Asked on an authoritative server as the rail and its neighbours
connect (`RailState`): answer from the state and the position, without touching the
world. With no part attached to the state, the cost is one table lookup. Diverges from
upstream: new hook.
Side: server.

Every part gets `event.flexible` in order and may add, change or remove flexible.

```rust
fn rail_flexible(&self, level: &dyn LevelHost, event: &mut RailFlexibleEvent);
```

### `rail_valid_shape`

Whether the rail `state` may take `shape` (`IBaseRailBlockExtension.isValidRailShape`),
asked as it connects to its neighbours (`RailState`) before the shape is written.
`valid` starts true when the rail's `shape` property has that value; set false to refuse
it, and the rail keeps its current shape. A part can't make valid a shape the property
lacks. Asked on an authoritative server: answer from the state and the shape, without
touching the world. With no part attached to the state, the cost is one table lookup.
Diverges from upstream: new hook.
Side: server.

Every part gets `event.valid` in order and may add, change or remove valid.

```rust
fn rail_valid_shape(&self, level: &dyn LevelHost, event: &mut RailValidShapeEvent);
```

### `random_tick`

An authoritative server's `ServerLevel.tickChunk` is about to
random-tick the block `state` at `pos` (`BlockState.randomTick`):
only blocks that tick randomly, a mod's as its vanilla template block
does. Bone meal's random ticks (`StemBlock.performBonemeal`) don't
fire it. Change the block with `LevelWriteHost::set_block_property` and set
`handled` to skip the block's own random tick (a mod crop growing its
own way); a block changed without `handled` takes its own random tick
as it is now, if it still ticks randomly. Lava's fluid random tick
runs either way.
Its disabled owner's subscribed Part keeps the block inert instead of running the template tick.
Side: server.

Return `Flow::Cancel` to take it: this sets `handled`, and later parts are skipped.

```rust
fn random_tick(&self, level: &mut dyn LevelWriteHost, event: &mut RandomTickEvent) -> Flow;
```

### `remove_block`

Choose the state left by removing your block. Return a state in `answer`
to replace vanilla's fluid block (air when dry), or leave it unanswered.
`replacement` is the state written when the listener leaves `answer`
unanswered: the fluid's legacy block (air when dry, water for a waterlogged block).
Only the removed block's Part is asked, on the authoritative server.
The replacement must be a registered block state; an invalid answer is
refused with a diagnostic and vanilla's replacement is written instead.
The normal setBlock effects and flags 3 (+64 when moved by a piston)
apply to the written state. The level is read-only during this call.
Side: server.

Return `Some` to propose `answer`; the first accepted answer wins.

```rust
fn remove_block(&self, level: &dyn LevelHost, event: &mut RemoveBlockEvent) -> Option<BlockState>;
```

### `respawn_position`

Where a player whose respawn point is the block `state` at `pos` stands up when they
respawn there (`IBlockExtension.getRespawnPosition`), or that they can't respawn there.
`entity_type` is the respawning entity's type, always `minecraft:player`, and
`orientation` the yaw saved with the respawn point. `position` starts at vanilla's answer:
a bed's or a charged respawn anchor's stand-up spot facing the block, a forced point's
free column, or empty where vanilla finds no spot. Set `Some((position, yaw, pitch))` to
stand the player there, or `None` to send them to the world spawn with
`missing_respawn_block` set. An answer with a non-finite value is ignored. An anchor still
loses a charge only when the answer is a spot. Asked on the server as the respawn point
is resolved, before `player_respawn_position`, which receives the answer as its original
position and may still redirect it, and as a player leaves the End, which resolves the
point the same way. A same-level End exit clamps the answer's pitch to `-90..=90`
when it teleports the player. The level is read-only. NeoForge asks only beds; this is asked
for any block, so a mod block that is neither a bed nor an anchor can be a respawn point.
With no part attached to the state, the game checks the hook subscription and the block
key before any event conversion, so the cost is one table lookup per respawn. Diverges
from upstream: new hook.
Side: server.

Every part gets `event.position` in order and may add, change or remove position.

```rust
fn respawn_position(&self, host: &dyn Host, event: &mut RespawnPositionEvent<'_>);
```
