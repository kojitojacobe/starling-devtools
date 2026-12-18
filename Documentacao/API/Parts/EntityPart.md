# `EntityPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `can_rider_interact`

Whether this candidate counts normally in the client's ordinary entity
pick despite sharing the camera's root vehicle. Mirrors NeoForge's
`IEntityExtension.canRiderInteract`, false by default. Only parts attached
to the candidate's type are asked, in dependency order; `allowed` starts
false and the last write wins. `event.subject` is an
[`EntityClientScope`](mod_api::EntityClientScope): `with_view` lends a
read-only [`EntityClientView`](mod_api::EntityClientView) of the candidate
(handle, kind, position, rotation, UUID), and `host()` borrows `&mut dyn ClientHost`
sequentially. Asked only at the same-vehicle branch of
`ProjectileUtil.getEntityHitResult`, after a non-inside ray intersection
qualifies against the running nearest distance. True lets this candidate
update that distance normally. Inside-box selection does not ask it.
Both the tick and frame pick use this rule. Attack-range component rays
have no same-vehicle restriction and do not ask it. No server reach or
interaction checks change.
Side: client.

Every part gets `event.allowed` in order and may add, change or remove allowed.

```rust
fn can_rider_interact(&self, event: &mut CanRiderInteractEvent<'_>);
```

### `general_entity_hurt`

What damage does to a general entity row of type `kind` (`mymod:potato`): vanilla's
`Entity.hurtServer(ServerLevel, DamageSource, float)`, which a non-living entity class
overrides to say whether the hit counted. Create's potato shots, contraptions and
super glue do. Every route that hurts an entity reaches it: `EntityRef::hurt` and
`/damage`, a player's attack, a vanilla projectile that hits the row, an explosion in
reach, and a burning row's fire damage.

One answer per kind, as a Java class has one `hurtServer`. Only the mod that declares
the entity type may attach a part that implements this hook; a part another mod, or any
mod on a vanilla type, attaches refuses the load. Other mods veto a hit through
`entity_invulnerability_check`, which is NeoForge's `EntityInvulnerabilityCheckEvent`.
No priority chain exists.

The engine's guards run first, in the order of vanilla's `Entity.isInvulnerableToBase`:
the row is removed; or it is `Invulnerable` and the source is neither
`#bypasses_invulnerability` nor a creative player's; or the source is `#is_fire` and the
type is fire immune; or the source is `#is_fall` and the type is in
`#fall_damage_immune`. Then `entity_invulnerability_check` is asked, as vanilla's
`isInvulnerableTo` does. A refusal by any of them returns false from the hit and never
calls the part.

`event.accepted` starts `false`: a part that does not set it refuses the hit, as an
entity that takes no damage does, and it is the hit's answer (`hurtServer`'s result), so
a refused arrow bounces as it does off any entity that refuses. `event.source` is the
hit's source: its damage type, the entity ids of its direct and causing entities
(0 for none) and its position. Read its tags through `event.subject.host().tags()`
(`damage_type_in_tag`, vanilla's `DamageSource.is(TagKey)`). `event.amount` is the
damage dealt, never negative or non-finite.

The engine adds nothing to an accepted hit: a row has no health, armour or knockback,
and no kill credit. The part breaks the row, drops items, plays sounds or sets its own
velocity through `event.subject`, an [`EntityServerScope`](mod_api::EntityServerScope)
as `general_entity_tick`'s: `with_view` lends the live row and `host()` borrows
`&mut dyn ServerHost` sequentially. `event.mark_hurt()` is vanilla's `Entity.markHurt`
(the row's velocity is sent to clients) and `event.damage_event()` is
`gameEvent(GameEvent.ENTITY_DAMAGE)`, each applied once the part returns.
The part runs inside the caller's transaction: a rollback undoes its writes and its
answer. A panic in the part refuses the hit. Server-side.
Side: server.

```rust
fn general_entity_hurt(&self, event: &mut GeneralEntityHurtEvent<'_>);
```

### `general_entity_tick`

The authoritative tick of one general entity row of type `kind`
(`mymod:robot`) in the server level's entity phase:
`ServerLevel.tickNonPassenger`'s `entity.tick()` for a row the type
registry owns (#792 stage 4). The row's `Entity.commonTick` and
`Entity.baseTick` have run first: its tick count went up, its previous
position is its current one, its boarding cooldown counted down, and
`updateFluidInteraction` refreshed its fluids (the eye is `0.85` of the
type's height above its feet), pushed its velocity by a current
(`isPushedByFluid`; a riding row's velocity is zeroed first, as
`rideTick` does, and the current then pushes it too), reset its fall
distance in water and halved it in lava. A row below the world
(`y < min_y - 64`, `checkBelowWorld`) is discarded there and hears no
tick. Nothing applies gravity or moves the row: the listener's own
gravity, drag and `move_by` do, as a vanilla `Entity` subclass's
`tick()` does. A rider is ticked after
its vehicle, depth-first as `tickPassenger` recurses. A passenger
dismounted before its join-order slot can tick as a root if it has
not already ticked this pass. Rows that joined this tick first tick
next pass; parked levels and rows outside entity-ticking chunks do
not tick. Canceling `entity_tick_pre` skips the row's own tick;
cancellation alone does not skip its passengers' ticks. A listener
can separately change the riding graph. `event.subject` is an
[`EntityServerScope`](mod_api::EntityServerScope): `with_view` lends
a live [`EntitySubjectView`](mod_api::EntitySubjectView) of the row
(handle, kind, position, velocity, rotation, UUID and checked velocity,
rotation and fall-distance writes), and `host()` borrows `&mut dyn ServerHost`
sequentially for attachments (`view.handle()` is their holder) and other world
operations. Told only for general entity
types: vanilla families tick their own paths (#6509 owns bringing
them to one join-order walk), so a part attached to `minecraft:zombie`
hears no tick from this hook. Server-side.
Side: server.

```rust
fn general_entity_tick(&self, event: &mut GeneralEntityTickEvent<'_>);
```

### `is_shearable`

Whether `entity` can be sheared now with `shears` (NeoForge's `IShearable.isShearable`),
asked where a player's shears (`player` is who holds them) or a dispenser's (`player`
none) meet it, before the `player_shear_entity` or `block_shear_entity` hook. The first
part to answer wins, in dispatch order: `Some(true)` shears it through
[`EntityPart::on_sheared`] in place of the species' own shearing, `Some(false)` leaves it
unsheared (a player's click then does nothing), and `None` leaves it to the next part and
then to the species. `shears` is a read-only view over the resident stack; call
`shears.project()` only when components or an owned snapshot are needed. Both sides ask it,
as `ShearsItem.interactLivingEntity` does (a client predicting a player's click answers
the same question the server does); `host` says which side asks, and a dispenser's ask is
the server's alone.
Side: both.

Return `Some` to set `shearable`; the first part returning `Some` wins.

```rust
fn is_shearable(&self, host: HostSide, event: &mut IsShearableEvent<'_>) -> Option<bool>;
```

### `on_sheared`

Shears `entity` (NeoForge's `IShearable.onSheared`): called on the part whose
[`EntityPart::is_shearable`] said `Some(true)`, once the shear hooks let it through.
Change the entity and play its sound here, and append drops to `event.drops`: the game
spawns each as `IShearable.spawnShearedDrop` does (a snow golem's at its eye height, a
bogged's and a mooshroom's at the top of its box, a mooshroom's with no pickup delay, any
other one block above its feet with a small random push drawn only once the item joined), posts the shear game event and damages the shears. `shears` is a read-only
view over the resident stack; call `shears.project()` only when components or an owned
snapshot are needed. Both sides run it
(`ShearsItem.interactLivingEntity` calls `onSheared` on both): a client predicting the click
changes its copy of the entity and plays its sound, and the `drops` it fills are discarded
there, since only the server spawns drops, damages the shears and shears for a dispenser
(`host` says which side runs).
Side: both.

Every part gets `event.drops` in order and may add, change or remove drops.

```rust
fn on_sheared(&self, host: HostSide, event: &mut OnShearedEvent<'_>);
```

### `register_behaviors`

The mob's mod brain behaviors, joined into the species' brain beside
vanilla's (#824): built wherever the brain is built — its first tick and
every rebuild — started and stopped in `Brain.tick`'s order, fresh state
each build, nothing saved. Branch on the mob with `event.behaviors.mob()`.

Staged where the brain is constructed or rebuilt (or at construction for
species with no brain, where adds refuse with [`BehaviorRefusal::NoBrain`])
and dispatched with a scoped server host at the owning server boundary; the
listener's transactional writes and the staged behaviors apply to the
original brain together, refusing without recomputing if the mob or its
brain changed while listeners ran. Server-side.
Side: server.

```rust
fn register_behaviors(&self, host: &mut dyn ServerHost, event: &mut RegisterBehaviorsEvent<'_, '_>);
```

### `register_goals`

The mob's mod goals, added to its two selectors as `GoalSelector.addGoal`
does in vanilla's `registerGoals`: fresh at every construction, so a goal's
state is never saved. Branch on the mob with `event.goals.mob()`.

Staged at `Mob` construction and dispatched with a scoped server host at
the owning server boundary; the listener's transactional writes and the
staged goals apply together, and apply refuses without recomputing if the
mob or its selectors changed while listeners ran. Server-side.
Side: server.

```rust
fn register_goals(&self, host: &mut dyn ServerHost, event: &mut RegisterGoalsEvent<'_, '_>);
```

### `rider_position`

Where a mod's vehicle puts one of its passengers: vanilla's `Entity.positionRider(Entity,
MoveFunction)`, which a vehicle class overrides to place its riders (Create's contraption
and seat entities do). The part is attached to the vehicle's own entity type, and only
the mod that declares that type may attach it: a `rider_position` part on another mod's
type, or on a vanilla type, refuses the load, so each type has one answer.

Asked where Sunrise seats a passenger of a mod-declared general entity (`vehicle`) on
both sides: the server's tick, and the client's own simulation of the ride. Vanilla asks
`positionRider` once per tick, at the tick's end; renderers interpolate between the
positions two ticks leave. `passenger` is any rider (a mob, a general entity or a player);
read its kind, position and attachments through `host`, which says nothing it could not
tell on both sides.

`Some(position)` is the passenger's world position (its feet, `Entity.position`), used as
it is. `None` keeps vanilla's placement: the vehicle's passenger attachment turned by its
yaw, less the passenger's own vehicle attachment. A vehicle type with no part gets that
placement, and a vanilla vehicle is never asked. A component that is not finite is
refused, and vanilla's placement stands for that call.

The answer is never sent: both sides compute it, so a mod that places a player needs the
mod on both sides and answers from what both know that tick; the server keeps vanilla's
movement checks and its position wins. The host is the read-only one: a listener runs on
replayed ticks and must be a pure function of its inputs.
Side: both.

Return `Some` to set `position`; the first part returning `Some` wins.

```rust
fn rider_position(&self, host: &dyn Host, event: &mut RiderPositionEvent) -> Option<[f64;3]>;
```

### `spawn_cluster_size`

NeoForge's `SpawnClusterSizeEvent`: how many mobs one natural spawn group may contain.
Runs at the group-size comparison in `NaturalSpawner.spawnCategoryForPosition`
(`EventHooks.getMaxSpawnClusterSize`), after the mob was finalized, added to the level
with its passengers and counted by the spawn state, so `mob` is a resident mob: `host`
reads it as the level holds it, and a mod that took it out in its join listener leaves a
handle that no longer resolves.
`vanilla` is the species' `Mob.getMaxSpawnClusterSize`; `size` starts there. Every part
of the mob's type sees `size` as the parts before it left it, in dispatch order, and
writes the one signed size the group is compared with: the group stops growing once
its count reaches `size`, so a size of 0 or less ends it with the mob just spawned.
The host is the read-only one: a listener runs on replayed ticks and must be a pure
function of its inputs.
Side: server.

```rust
fn spawn_cluster_size(&self, host: &dyn Host, event: &mut SpawnClusterSizeEvent);
```
