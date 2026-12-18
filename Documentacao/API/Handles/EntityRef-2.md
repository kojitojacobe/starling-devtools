# `EntityRef` (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

An entity of the open world, for the `Host` methods that read or change one
(`entity.position(host)`). It holds the world's epoch and the entity's id: ids
are shared by every server level and never reused while the server world is
open. An entity that changes dimension on its own (a lone mob, a general entity)
is rebuilt under a new id, as in vanilla, so its old handle goes stale; a vehicle a
player rides keeps its id, and its handle still resolves in the new level. Follow
the entity's UUID across a change of level.
On a client the epoch identifies one client level and changes when that level
is replaced. Server reads and writes reject a handle from an earlier epoch,
of an entity that is gone, or used on a client. `Host::entity` makes a server
handle from an event's entity id; `ClientHost::crosshair_target` supplies a
client handle for an entity hit.

The base state vanilla gives every `Entity` is read and written through one rule for
every kind: the remaining fire ticks and `isOnFire`, `fireImmune`, `isSilent`,
`hasGlowingTag`, `isNoGravity` and `isInvulnerable`, saved as `Fire`, `Silent`,
`Glowing`, `NoGravity` and `Invulnerable` as `Entity.saveWithoutId` writes them. `None`
or `false` from them means a stale handle, a non-finite input or the wrong side. The
exceptions are a fishing bobber, a leash knot and a dragon's part, which keep no entity
data: they read the defaults and refuse writes. Kinds the game keeps as saved data hold
`Fire` as the saved short.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: teleport_to_level, tick_count, ticks_frozen, up_vector, uuid, vehicle, vertical_collision, view_vector, visit_fluid_heights, visit_indirect_passengers, visit_parts, visit_passengers, visit_trackers, with_random

### `teleport_to_level`

Side: server.
Sends the entity to `pos` in the level `dimension` (`minecraft:the_nether`,
or a level a mod registered), as `Entity.teleport` does with a portal's
transition: `pos` is in that level's own coordinates (nothing scales it
by `coordinate_scale`), a level nobody has entered opens first, and the
entity keeps its motion as it is, unturned (`Relative.DELTA`; a
minecart's is clamped to 0.4 along x and z, its `getKnownMovement`). A
mod that wants it stopped or turned sets its velocity first
(`EntityRef::set_delta_movement`). It takes a player, a mob, a boat, a minecart (a
vehicle takes its passengers along), an item, a primed TNT, an experience
orb, an arrow, a trident, a firework and the thrown items and fireballs a
chunk saves. Into another level anything but a player is recreated there
with its stack, owner, thrower and portal cooldown, under a new handle:
the old one is stale. That move is a change of level, not a section
crossing: the section-crossing report (`entity_entering_section`) does not
tell it, the entity's later moves there are told as any entity's, and this
call adds no report of its own. A player arrives after the current tick,
still (its client holds its motion), and `player_teleported` and
`player_changed_dimension` report the move. `player_changed_dimension`
(NeoForge's `PlayerChangedDimensionEvent`) is the point after which the
player is in the target level, that level in place and the player's state
in it: a mod's "entered" and "left" go by that hook, not by this call's
return, when the player is still in the level it left. In the entity's own level it
moves as `entity_teleport_to` does, keeping its motion. False for a stale
handle, what `entity_teleport_to` refuses, a dimension that isn't
registered, a primed TNT a mob rides, and the kinds it cannot move into
another level (armor stands, falling blocks, ender pearls, wind charges,
entities Sunrise doesn't simulate). A fake player stays where it is, and
so does an entity whose travel a mod cancels (`entity_travel_to_dimension`);
the call is still true. Nothing builds ground at the destination. An entity of a parked
level (one [`LevelRef::visit_entities_in_parked`] or [`LevelRef::entity_by_uuid`] found)
moves from that level, put in place for the move as `/execute in` does, into the level
in place or another one, with its data and UUID (`Entity.teleportCrossDimension`); the
call is false for it inside a Host transaction.

```rust
pub fn teleport_to_level(self, host: &mut dyn ServerHost, dimension: &str, pos: [f64;3], rotation: Option<[f32;2]>) -> bool;
```

### `tick_count`

Side: both.
Ticks the entity has lived (`Entity.tickCount`). Wraps as vanilla's `int` does.
On a server: living entities, item entities, experience orbs, minecarts and general
entity rows.
On a client: every entity of the level it shows, from the client copy's own
counter. It counts each tick the client level gives the entity
(`Entity.commonTick`) from when the server added it: a frozen level counts only
the players and what carries them, and the local player counts before its own
update, so also before it has loaded and while it sleeps. A root counts at its own
visit, after its `entity_tick_pre` lets it through (not when canceled); a passenger
counts before its own tick, whatever its Pre answers. The new local player of a
respawn or a dimension change starts at 0 when it is admitted, before the server's
first teleport.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn tick_count(self, host: &dyn Host) -> Option<i32>;
```

### `ticks_frozen`

Side: both.
Returns the entity's frozen ticks (`Entity.getTicksFrozen`): players and mobs. On a
client, the count the server synced (`DATA_TICKS_FROZEN`) for the local player and the
mobs it tracks, as the frost overlay and the frozen hearts read it. A mod derives
`isFullyFrozen` (at least 140, `Entity.BASE_TICKS_REQUIRED_TO_FREEZE`) and
`getPercentFrozen` from it. None for other kinds or stale handles.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn ticks_frozen(self, host: &dyn Host) -> Option<i32>;
```

### `up_vector`

Side: both.
The unit vector that points up out of the entity's head
(`Entity.getUpVector`): its view vector turned a quarter of a turn
toward the zenith, so a level look gives straight up and a look down
leans it forward. From the entity's pitch and yaw.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn up_vector(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `uuid`

Side: server.
The entity's UUID (`Entity.getUUID`), the one it is saved with; an
entity that has none yet gets it now, as a new vanilla entity does.
On a client, the one the server added it with (a player's is its
profile's). API 373.

```rust
pub fn uuid(self, host: &mut dyn ServerHost) -> Option<u128>;
```

### `vehicle`

Side: both.
What the entity rides (`Entity.getVehicle`): `None` when it rides
nothing, its actual vehicle is retained off-level and has no resident handle,
or the supplied handle is stale. `is_passenger` still reports the relationship.
On a client, the vehicle the passenger has boarded from the server's list, if
this window has a handle for it. Lists for unknown vehicles or entities that
cannot accept passengers (markers and ominous item spawners) have no effect.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn vehicle(self, host: &dyn Host) -> Option<EntityRef>;
```

### `vertical_collision`

Side: server.
Whether the entity's last collided move was stopped vertically
(`Entity.verticalCollision`): a general entity row's, as for
[`EntityRef::horizontal_collision`]. None for a stale handle and for the other kinds.

```rust
pub fn vertical_collision(self, host: &dyn Host) -> Option<bool>;
```

### `view_vector`

Side: server.
The unit vector the entity looks along (`Entity.getViewVector`, from
its pitch and yaw). API 379.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn view_vector(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `visit_fluid_heights`

Side: both.
Visits the fluids the entity touched at its last fluid update, with their depths
(NeoForge's `IEntityExtension.getFluidTypeHeight`), highest first, water before lava on a
tie. `Break(())` stops at once and is returned; `Continue(())` means the visit completed,
without a call if the entity touched no fluid. A general entity row's come from its last
base tick on the server.

The fluids tracked are `minecraft:water` and `minecraft:lava`. On a client this reads the
predicted local player or the tracked mob's last client fluid update. A stale handle
returns [`EntityReadError::Stale`]; another kind or a missing body returns
[`EntityReadError::Unavailable`]. Neither refusal calls `visit`.

```rust
pub fn visit_fluid_heights(self, host: &dyn Host, visit: &mut dyn for<'a>FnMut(&'a str, f64) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_indirect_passengers`

Side: server.
Visit every entity riding this one, at any depth (`Entity.getIndirectPassengers`): each
passenger in boarding order, followed by those riding it. Traverses retained off-level
intermediaries without lending a handle for them; resident descendants are still visited.
Return `ControlFlow::Break(())` to stop (`Ok(Break(()))`). `Ok(Continue(()))` means
the visit completed, including when there are no resident descendants. A stale vehicle
returns [`EntityReadError::Stale`]; a parked vehicle, a client or an unavailable world view
returns [`EntityReadError::Unavailable`]. A refusal never calls `visit`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_indirect_passengers(self, host: &dyn Host, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_parts`

Side: both.
Visit the entities a multipart entity is made of (NeoForge `IEntityExtension.getParts`).
For the dragon, `EnderDragon.getSubEntities` orders its head, neck, body, three tail
segments and two wings. Each is a handle of the part's own entity id, the eight after
the dragon's, with the dragon's type, its own position, rotation, velocity and box,
and no living state; the handle stops resolving with the dragon.
Return `ControlFlow::Break(())` to stop (`Ok(Break(()))`). `Ok(Continue(()))` means
the visit completed, without calling `visit` for a non-multipart entity. A stale handle
returns [`EntityReadError::Stale`]. If the world is unreadable, the body is parked or
only packet-tracked, or not all parts can be resolved, returns
[`EntityReadError::Unavailable`]. No refusal calls `visit`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_parts(self, host: &dyn Host, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_passengers`

Side: both.
Visit the entities riding this one (`Entity.getPassengers`), in `addPassenger`'s order:
each behind those aboard, except that a server player goes first when the first is no
player. Only resident handles are visited; retained off-level passengers are omitted.
Dying passengers stay aboard until removed. On a client, unknown passengers and
links that would form a cycle do not board; the visit follows packet seat order and
does not require a projected vehicle body. Return `ControlFlow::Break(())` to stop
(`Ok(Break(()))`). `Ok(Continue(()))` means the visit completed, including when no
passenger has a handle. A stale or untracked vehicle returns [`EntityReadError::Stale`];
an unavailable world view or a parked server body returns [`EntityReadError::Unavailable`].
A refusal never calls `visit`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_passengers(self, host: &dyn Host, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_trackers`

Side: server.
The players this entity is sent to (`ChunkMap.TrackedEntity.seenBy`), in the order the
server keeps its players: those in the entity's level whose client has the entity from
its tracking pass. A player is not among its own trackers. Fake players track nothing.
A stale handle returns `Stale`; a side, backend or level that cannot expose its tracking
state returns `Unavailable`. Return `Break(())` to stop, or `Continue(())` to visit the
next player. A readable entity with no trackers completes without a call.

```rust
pub fn visit_trackers(self, host: &dyn Host, visit: &mut dyn FnMut(PlayerRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `with_random`

Use the entity's live `Entity.getRandom` stream for `draw`. The hit leaves the
draws in the stream in listener order. Returns `None` without running `draw`
if this hit does not lend the entity.

```rust
pub fn with_random<T>(self, hit: &mut dyn HitHost, draw: impl FnOnce(&mut dyn crate::RandomSource) -> T, ) -> Option<T>;
```
