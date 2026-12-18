# `EntityRef` (parte 1/2)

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

Métodos neste arquivo: add_tag, added_to_level, air_supply, armor_stand_flags, armor_stand_pose, block_position, body_yaw, bounding_box, broadcast_event, capability, classification, clear_fire, client_nbt, collider, controlling_passenger, custom_name, custom_name_visible, damage_cooldown_time, delta_movement, detach_leash, dimensions, direction, discard, dismount_location, distance_to_sqr, eject_passengers, entities_team_damage_allowed, epoch, extinguish_fire, eye_fluid, eye_height, eye_position, fall_distance, fire_immune, fire_ticks, game_event, glowing, head_yaw, horizontal_collision, hurt, id, interpolate_to, invulnerable_time, invulnerable_to_damage, invulnerable_to_piercing_weapon, is_alive, is_crouching, is_hanging, is_in_lava, is_in_water, is_invisible, is_multipart, is_on_fire, is_passenger, is_passenger_of_same_vehicle, is_shift_key_down, is_silent, is_sitting, is_sprinting, is_swimming, is_under_water, is_vehicle, kill, kind, leash_holder, leash_to, leash_to_knot, level, main_arm, max_air_supply, merge_nbt, move_by, name, nbt, no_gravity, no_physics, on_block, on_ground, owner, permanently_invulnerable, pick, pick_result, piston_push_reaction, play_bound_sound, play_seeded_bound_sound, play_sound, portal_cooldown, pose, position, position_at, previous_position, previous_rotation, push, remove, remove_tag, reset_fall_distance, residency, ride_player, roll_death_loot, root_vehicle, rotation, run_command, run_command_with_output, set_air_supply, set_body_yaw, set_client_fire_immunity, set_collider, set_collider_pose, set_collision_exclusions, set_custom_name, set_custom_name_visible, set_damage_cooldown_time, set_delta_movement, set_fire_immunity, set_glowing, set_hanging_direction, set_head_yaw, set_invisible, set_invulnerable, set_invulnerable_time, set_item_frame_rotation, set_no_gravity, set_no_physics, set_on_ground, set_persistent, set_portal_cooldown, set_pos, set_remaining_fire_ticks, set_rotation, set_silent, set_sprinting, set_ticks_frozen, shows_vehicle_health, sound_source, spawn_at_location, spectator, sprint_particles, start_riding, stop_riding, sync_velocity, tags, teleport_to

### `add_tag`

Side: server.
Adds tag `tag` (`Entity.addTag`): false when it has it already, holds
1024, its kind cannot store tags, or the handle is stale. API 386.

```rust
pub fn add_tag(self, host: &mut dyn ServerHost, tag: &str) -> bool;
```

### `added_to_level`

Side: server.
Whether the entity is in its level: from when `entity_join_level` let
it in (false while that hook runs for it and before) until it
leaves or a mod removes it. Players, and the kinds that hook doesn't
tell (displays, markers, interactions, evoker fangs, area effect
clouds, ominous item spawners), are in it while the handle names them.
False for a stale handle or on a client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn added_to_level(self, host: &dyn Host) -> bool;
```

### `air_supply`

Side: both.
The entity's air (`Entity.getAirSupply`): players and mobs.
On a client this is the last server-synced air, never predicted. None for a stale
handle or an entity whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn air_supply(self, host: &dyn Host) -> Option<i32>;
```

### `armor_stand_flags`

Side: both.
An armor stand's client flags (`isSmall`, `showArms`, `showBasePlate`, `isMarker`). On a
client, the synced `DATA_CLIENT_FLAGS` the server last sent. None for an entity that isn't
an armor stand and for a stale handle.

```rust
pub fn armor_stand_flags(self, host: &dyn Host) -> Option<ArmorStandFlags>;
```

### `armor_stand_pose`

Side: both.
An armor stand's pose rotations (`ArmorStand.getHeadPose` ... `getRightLegPose`). On a
client, the synced `DATA_*_POSE` the server last sent, so another player's or a
command's edit shows as soon as it arrives. None for an entity that isn't an armor stand
and for a stale handle.

```rust
pub fn armor_stand_pose(self, host: &dyn Host) -> Option<ArmorStandPose>;
```

### `block_position`

Side: both.
The block the entity's position is in (`Entity.blockPosition`), derived
from `entity_position`: on a client, answers for the local player and
tracked entities (including displays). API 373.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn block_position(self, host: &dyn Host) -> Option<[i32;3]>;
```

### `body_yaw`

Side: both.
The entity's current body yaw (`LivingEntity.yBodyRot`) in degrees, without wrapping.
On a server this reads the named living entity. On a client it reads the local player.
None for a stale handle or an entity with no available living body.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn body_yaw(self, host: &dyn Host) -> Option<f32>;
```

### `bounding_box`

Side: both.
The entity's box (`Entity.getBoundingBox`): its lowest and highest
corner. A display's physical box on either side is two coincident corners at its
position. On the client this is the current tick position after movement
interpolation, not the packet destination or the render culling box.
Markers also have zero-sized boxes; interactions use their saved dimensions.
End crystals have a 2 x 2 box and dragon parts have their own boxes. Returns
`None` for the dragon itself or an unresolved handle. The local client player
uses its predicted box.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn bounding_box(self, host: &dyn Host) -> Option<[[f64;3];2]>;
```

### `broadcast_event`

Side: server.
`Level.broadcastEntityEvent(entity, id)`: sends entity event `id` (the
byte `Entity.handleEntityEvent` reads: `2` is a hurt flash, `3` a
death, `35` a totem...) to the players tracking the entity and to the
entity itself. True means queued; false for an entity outside the
level in place.
Inside an open transaction, delivery waits for the outermost commit for the owning level
(the level active at the call), in journal order, and is discarded on abort.

```rust
pub fn broadcast_event(self, host: &mut dyn ServerHost, id: u8) -> bool;
```

### `capability`

`key`'s handler for this entity (`Entity.getCapability`), its providers given `context`
(`()` for [`ENTITY_ITEMS`], the side asked about for [`ENTITY_AUTOMATION`],
[`ENTITY_ENERGY`] and [`ENTITY_FLUIDS`]): the first provider to answer, of those mods registered for its type
`before_game`, the game's own, and the mods' others, each in registration order. None for
a stale handle and for an entity outside the level in place: no provider is asked for one.
Disabled mods' providers are skipped until their mod is re-enabled.

```rust
pub fn capability<T: ?Sized + 'static, C: Copy + 'static>(self, host: &mut dyn ServerHost, key: &EntityCapabilityKey<T, C>, context: C, ) -> Option<Capability<T>>;
```

### `classification`

Side: server.
The category of the entity's type (`EntityType.getCategory`): a mob's
from its type, `Monster` for the dragon, `Misc` for every other kind.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn classification(self, host: &dyn Host) -> Option<MobCategory>;
```

### `clear_fire`

Side: server.
Clears positive fire ticks while retaining fire immunity (`Entity.clearFire`), for
every kind of entity.

```rust
pub fn clear_fire(self, host: &mut dyn ServerHost) -> bool;
```

### `client_nbt`

Side: client.
Saves the client replica as `Entity.saveWithoutId` does, without the root `id`.
This is not a copy of server NBT: it uses the replica's own state and defaults
for data the server never synced. Saved passengers have their own `id` and
follow the same nesting rules as [`EntityRef::nbt`].
Returns `None` for a stale or unmaterialised entity, a player, a dragon part,
or a fishing hook. Does not assign a UUID or send a packet.

```rust
pub fn client_nbt(self, host: &dyn ClientHost) -> Option<Compound>;
```

### `collider`

Side: server.
The collider the entity carries (`set_collider`), or None for none, a stale handle, or a
client.

```rust
pub fn collider(self, host: &dyn Host) -> Option<Collider>;
```

### `controlling_passenger`

Side: server.
The first passenger, when it steers the entity (`Entity.getControllingPassenger`): a
player in a boat, a player on a mount that is ready for one, or a mob on a mob with AI
unless `#non_controlling_rider` names it. `None` when nothing steers it, or for a stale
handle. The actual first passenger is chosen before filtering by residency:
an off-level first passenger returns `None`, never a later resident substitute.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn controlling_passenger(self, host: &dyn Host) -> Option<LivingRef>;
```

### `custom_name`

Side: both.
The entity's custom name with its style (`Entity.getCustomName`), or None when it has
none, as `setCustomName(null)` leaves it; `Entity.hasCustomName` is `is_some`. Unlike
`name` it never falls back to a player's or the type's name, and keeps the click events
`getName` removes. On a client, the name the server synced (`Entity.DATA_CUSTOM_NAME`)
for a mob, an armor stand, a general row, a lightning bolt or a text, item or block
display; other kinds read None there. None for a player and a stale handle.
Refuses text deeper than 512 component nodes.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn custom_name(self, host: &dyn Host) -> Result<Option<Text>, TextFormError>;
```

### `custom_name_visible`

Side: both.
Whether the entity's name shows over it at any distance
(`Entity.isCustomNameVisible`); false for the kinds that keep no name. A general row
keeps it; on a client, it is the value the server synced
(`Entity.DATA_CUSTOM_NAME_VISIBLE`) for a general row.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn custom_name_visible(self, host: &dyn Host) -> Option<bool>;
```

### `damage_cooldown_time`

Side: both.
`LivingEntity.damageCooldownTime`: 20 after a hit, counting down;
while it is above 10 a hit does only what it deals beyond the last
one. Mobs and players. On a client, the local player's own value
(`LocalPlayer.hurtTo`: 20 when its health drops, 10 when it rises, what
`Hud.extractPlayerHealth` blinks the hearts by) or a kept entity's (a
tracked player or mob: 20 on its damage event), counted down by the
client's tick. None for the other kinds and for an entity whose body the
client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn damage_cooldown_time(self, host: &dyn Host) -> Option<i32>;
```

### `delta_movement`

Side: both.
The entity's velocity in blocks a tick (`Entity.getDeltaMovement`). A
player's is the move its client last reported (`getKnownMovement`); an
entity Sunrise doesn't simulate (a display, a painting) has none, so
zero. On a client, another entity's is the motion the server last
sent it (`Entity.lerpMotion`). API 379.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn delta_movement(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `detach_leash`

Side: server.
Takes the lead off a mob or boat: the lead falls as an item with `drop_lead`
(`Leashable.dropLeash`), and is gone without it (`removeLeash`). A mob's removal is heard
by `entity_unleash`. False when no holder has the lead, for a stale handle, or for an
entity that takes no lead. A holder still unresolved from a save is left alone.

```rust
pub fn detach_leash(self, host: &mut dyn ServerHost, drop_lead: bool) -> bool;
```

### `dimensions`

Side: server.
The entity's width and height (`Entity.getBbWidth`, `getBbHeight`):
its box's, so a baby's or a scaled entity's own.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn dimensions(self, host: &dyn Host) -> Option<[f64;2]>;
```

### `direction`

Side: server.
The horizontal direction the entity faces (`Entity.getDirection`):
`north`, `south`, `east` or `west`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn direction(self, host: &dyn Host) -> Option<&'static str>;
```

### `discard`

Side: server.
Removes the entity with no death and no loot (`Entity.discard`): a
chest boat or a minecart with a chest still drops what it holds, and
a boat its lead, as vanilla's `remove` does. False for a player, a dragon
part (it leaves with its dragon), or a stale handle. Also returns `false`
if this entity's removal effects are already running, even if its handle still resolves.
A discarded dropped item immediately stops resolving. In an open
transaction the removal is journaled; abort restores the item and
commit delivers its removal notice. Non-item removal is immediate and
is not rolled back by this operation. An entity of a parked level is removed in that
level, put in place for the removal as `/execute in` does; the call is false for it
inside a Host transaction.

```rust
pub fn discard(self, host: &mut dyn ServerHost) -> bool;
```

### `dismount_location`

Side: server.
Where getting off this vehicle puts `passenger` as it stands now, riding it or not. This
is the game's own placement, from the code `stop_riding` runs, so it can differ from
`Entity.getDismountLocationForPassenger`. A player leaves a boat ahead of them or on top
of it, a cart beside or on top of it, a strider by vanilla's search, a happy ghast on
top, and any other mob beside or on top of it. A mob leaves a boat as a player does, a
cart by vanilla's search, a horse, camel or llama at its side or feet, and any other mob
on top: vanilla's searches for `Animal` and the strider do not reach mobs, and those
for horses, `Animal` and the cart don't reach players. Nothing rides anything else, so
there it is the top of the box. Reads only: no `mob_ride` or dismount veto is asked and
the passenger's pose stays. `None` for a stale handle, a passenger other than a player
or a mob, a player with no motion state, or a vehicle whose box Sunrise does not keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn dismount_location(self, host: &dyn Host, passenger: LivingRef) -> Option<[f64;3]>;
```

### `distance_to_sqr`

Side: server.
The square of the distance from the entity's feet to `pos`
(`Entity.distanceToSqr`). API 379.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn distance_to_sqr(self, host: &dyn Host, pos: [f64;3]) -> Option<f64>;
```

### `eject_passengers`

Side: server.
Gets every passenger off the entity (`Entity.ejectPassengers`), last
first as vanilla walks the list, so `mob_ride` hears them in its
order. False when nothing rode it, or for a stale handle.

```rust
pub fn eject_passengers(self, host: &mut dyn ServerHost) -> bool;
```

### `entities_team_damage_allowed`

Side: server.
Whether `source`'s damage may hit `entity` through their teams
(`Player.canHarmPlayer`, `Team.allowFriendlyFire`,
`DamageSource.doTeamsAllowDamage`): allies without friendly fire
cannot. Entities without a team always can. None for a stale handle.


In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn entities_team_damage_allowed(self, host: &dyn Host, source: EntityRef) -> Option<bool>;
```

### `epoch`

The open of the world the handle belongs to.

```rust
pub fn epoch(self) -> WorldEpoch;
```

### `extinguish_fire`

Side: server.
`Entity.extinguishFire`: plays the ordinary extinguish sound when the
entity is burning, then clears positive fire ticks. Fire-immune mobs
and fire-resistant dropped stacks do not play a sound; negative
fire-immunity countdowns are retained.
Uses the engine's entity/cosmetic random and normal sound route.
Every kind of entity; other kinds than players, mobs, armor stands and dropped
items use the neutral sound source. False for a stale handle.
Unlike this operation, `clear_fire` is always silent and draws no random.

```rust
pub fn extinguish_fire(self, host: &mut dyn ServerHost) -> bool;
```

### `eye_fluid`

Side: both.
The canonical name of the fluid at the entity's eyes from its last fluid update
(NeoForge's `IEntityExtension.getFirstEyeInFluidType`): `Some(None)` in air. Players,
mobs and, on the server, general entity rows; `None` for other kinds and stale handles. On a client this reads the same cached
body as `visit_fluid_heights`.

```rust
pub fn eye_fluid(self, host: &dyn Host) -> Option<Option<&'static str>>;
```

### `eye_height`

Side: both.
The height of the entity's eyes above its feet (`Entity.getEyeHeight`).
On a client, the local player's predicted dimensions or a tracked entity's own copy.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn eye_height(self, host: &dyn Host) -> Option<f64>;
```

### `eye_position`

Side: both.
Where the entity's eyes are (`Entity.getEyePosition`). On a client, the local player's
predicted position and dimensions or a tracked entity's own copy.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn eye_position(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `fall_distance`

Side: server.
The server's accumulated `Entity.fallDistance`, in blocks. For a player this is
the distance tracked from accepted moves. Zero for a kind that does not keep a fall
distance; None when the handle is stale or its body is unavailable.

```rust
pub fn fall_distance(self, host: &dyn Host) -> Option<f64>;
```

### `fire_immune`

Side: both.
`Entity.fireImmune`: type immunity or the live grant on this side. Separate
species-specific damage rules do not turn on the grant. Every kind of entity:
the type's own immunity (`EntityType.fireImmune`, a general entity's
`fire_immune` declaration) counts. `None` for a stale handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn fire_immune(self, host: &dyn Host) -> Option<bool>;
```

### `fire_ticks`

Side: server.
The ticks the entity burns for (`Entity.getRemainingFireTicks`), for every kind of
entity. `None` for a stale handle, or a kind that keeps no entity data.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn fire_ticks(self, host: &dyn Host) -> Option<i32>;
```

### `game_event`

Side: server.
`Entity.gameEvent(event)`: game event `event` (`minecraft:step`...)
at the entity's position with the entity as its source, which sculk
sensors, shriekers, wardens and allays in range hear. A player or mob
is the event's source entity; other entities retain their own id.
False for an event vanilla doesn't have, a dead guest and a guest while
another one acts. An accepted game event is posted at the call even in a transaction.

```rust
pub fn game_event(self, host: &mut dyn ServerHost, event: &str) -> bool;
```

### `glowing`

Side: server.
Returns the persistent glowing tag (`Entity.hasGlowingTag`), for every kind of entity.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn glowing(self, host: &dyn Host) -> Option<bool>;
```

### `head_yaw`

Side: server.
The yaw of the entity's head (`Entity.getYHeadRot`): a mob's or a
player's own, zero for the kinds without a head.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn head_yaw(self, host: &dyn Host) -> Option<f32>;
```

### `horizontal_collision`

Side: server.
Whether the entity's last collided move was stopped on a horizontal axis
(`Entity.horizontalCollision`): a general entity row's, written by every `Entity.move`
of any cause and cleared with it when the row has `noPhysics`. None for a stale handle
and for the other kinds, whose flag Sunrise keeps inside their own tick.

```rust
pub fn horizontal_collision(self, host: &dyn Host) -> Option<bool>;
```

### `hurt`

Hurts the entity for `amount` through `Entity.hurtServer`. Pass the
exact registered `damage_type` id, vanilla or modded: the hurt source
keeps that id regardless of the entities supplied (for example,
`minecraft:explosion` does not become `minecraft:player_explosion`).
`direct` dealt the damage (such as an arrow); `causing` is responsible
(such as its shooter). The normal armor, cooldown, hooks and damage
broadcast still apply. True when the damage was accepted, false if
refused (including an unregistered type), and None for a stale target.
Accepted does not mean health was lost: `hurtServer` can report success
without any (a heart-bound creaking's reaction, a ghast's reflected
large fireball on hurt cooldown).
Stale direct or causing handles are treated as absent.
A general entity answers as its type's `general_entity_hurt` part does, after the
engine's guards, and `Some(false)` when its type has no such part. Every kind that has
no hurt path yet refuses.

```rust
pub fn hurt(self, host: &mut dyn ServerHost, damage_type: &str, amount: f32, direct: Option<EntityRef>, causing: Option<EntityRef>) -> Option<bool>;
```

### `id`

The entity's id (the network id events carry).

```rust
pub fn id(self) -> u32;
```

### `interpolate_to`

Side: client.
Moves or interpolates an observed remote entity to `position` (and
optional `[yaw, pitch]` rotation in degrees), as vanilla's
`Entity.moveOrInterpolateTo` does: routes to the entity family's own
interpolation handler (its own step count), and falls back to setting
the position and rotation directly for families without a handler (as
vanilla's `InterpolationHandler.NO_OP` does).

This updates client display state for bodies the server owns; the next
server update wins. Returns `false` and changes nothing for a body the
client simulates (the local player, a vehicle the local player is
driving, or a `SERVER_AND_CLIENT` body such as an item, primed TNT,
falling block, projectile, experience orb or dying dragon), for any
non-finite coordinate or angle, for a stale or untracked handle, or
outside a client world.

```rust
pub fn interpolate_to(self, host: &mut dyn ClientHost, position: [f64;3], rotation: Option<[f32;2]>) -> bool;
```

### `invulnerable_time`

Side: both.
`Entity.invulnerableTime`: the entity-level invulnerability
window, its own field on a mob and a player — never the living damage
cooldown — and the saved `invulnerable_time` tag for the other kinds.
Counted down by the base tick; `isTemporarilyInvulnerable` is it above
zero. None for a stale handle or a kind that keeps none. On a client, the
local player's own value or a kept entity's (a tracked player or mob),
which the server doesn't send: the client's own copy. None for the other
kinds and for an entity whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn invulnerable_time(self, host: &dyn Host) -> Option<i32>;
```

### `invulnerable_to_damage`

Side: server.
`Entity.isInvulnerableTo` for a source of `damage_type`: the entity's own
decision, the guard every mob damage hook runs after — dead or
removed, fire immunity, or the `Invulnerable` flag nothing but
`#bypasses_invulnerability` gets past. None for a stale handle or a
kind with no such decision (the player's paths answer their refusals
at hurt time).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn invulnerable_to_damage(self, host: &dyn Host, damage_type: &str) -> Option<bool>;
```

### `invulnerable_to_piercing_weapon`

Side: server.
`Entity.isInvulnerableToPiercingWeapon` (`isInvulnerable`): the
`Invulnerable` flag; the temporary window `Entity.invulnerableTime`
opens is not represented, so no hit answers through it. None
for a stale handle or a kind without the flag.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn invulnerable_to_piercing_weapon(self, host: &dyn Host) -> Option<bool>;
```

### `is_alive`

Side: both.
Whether the entity is alive (`Entity.isAlive`): not removed, and for a living entity
(`LivingEntity.isAlive`: a player, a mob, an armor stand, the dragon) its health above
0, so a dying mob reads false from the tick its health reaches 0 while its death
animation still plays. NeoForge mods call the same vanilla method. On a client it reads
the client's copy: the local player's health from the server, another living entity's
synced health (`LivingEntity.DATA_HEALTH_ID`). None, not false, for a stale handle and
for an entity whose body the client doesn't keep.

```rust
pub fn is_alive(self, host: &dyn Host) -> Option<bool>;
```

### `is_crouching`

Side: both.
Whether the entity crouches (`Entity.isCrouching`: the crouching
pose). On a client the local player answers `LocalPlayer.isCrouching`, its own crouching
flag computed before its input each tick, which can differ from its pose for a tick (and
stays false while flying); a kept entity (a tracked player or mob) answers from the pose
the server last sent. None for a stale handle or an entity whose body the client doesn't
keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_crouching(self, host: &dyn Host) -> Option<bool>;
```

### `is_hanging`

Side: both.
Whether this is a vanilla `HangingEntity`: a painting, item frame or glow item frame.
Leash knots and cushions are block-attached but do not inherit `HangingEntity`.
`Ok(None)` for a stale handle; `Err(LevelReadError::Unavailable)` if the host
does not support that read.

```rust
pub fn is_hanging(self, host: &dyn Host) -> Result<Option<bool>, LevelReadError>;
```

### `is_in_lava`

Side: both.
Whether the entity is in lava (`Entity.isInLava`): players, mobs and, on the server,
general entity rows.
On a client, the local player's own predicted state, or a kept entity's (a tracked player
or mob) last client update. None for a stale handle or an entity whose body the client
doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_in_lava(self, host: &dyn Host) -> Option<bool>;
```

### `is_in_water`

Side: both.
Whether the entity touched water at its last fluid update
(`Entity.isInWater`): players, mobs and, on the server, general entity rows.
On a client, the local player's own fluid state, or a kept entity's (a tracked player
or mob) last client update. None for a stale handle or an entity whose body the client
doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_in_water(self, host: &dyn Host) -> Option<bool>;
```

### `is_invisible`

Side: server.
Whether the entity's model is hidden (`Entity.isInvisible`): the
invisibility effect on a player or a mob, the flag of a mob, an armor
stand or an item frame.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_invisible(self, host: &dyn Host) -> Option<bool>;
```

### `is_multipart`

Side: both.
Whether the entity is made of parts that are entities of their own
(`Entity.isMultipartEntity`): the ender dragon. Its parts are not the
mod API's behaviour Parts. A part is not itself multipart. None for a
stale handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_multipart(self, host: &dyn Host) -> Option<bool>;
```

### `is_on_fire`

Side: both.
`Entity.isOnFire`: not fire immune, and positive remaining fire ticks OR the
client's synced shared flag 0. Every kind of entity, and every entity a client
tracks. Reads this side's own immunity and fire state. The synced flag does not
set the client's remaining fire ticks. `None` for a stale handle.

```rust
pub fn is_on_fire(self, host: &dyn Host) -> Option<bool>;
```

### `is_passenger`

Side: both.
Whether the entity rides another (`Entity.isPassenger`), including a retained
off-level vehicle that cannot be returned by `vehicle`. On a client, whether the
entity boarded from the server's passenger list. Stale or untracked handles return `None`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_passenger(self, host: &dyn Host) -> Option<bool>;
```

### `is_passenger_of_same_vehicle`

Side: server.
Whether both entities share a root vehicle (`Entity.isPassengerOfSameVehicle`): true for
an entity and itself, false for two distinct entities riding nothing. Compares
actual object roots even when they are retained off-level and have no handle.
`None` for stale handles or a cycle with no root.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_passenger_of_same_vehicle(self, host: &dyn Host, other: EntityRef) -> Option<bool>;
```

### `is_shift_key_down`

Side: both.
`isSecondaryUseActive`: the local client's live semantic sneak state (not the
physical key binding or last tick's crouching pose); the server's shift-key flag.
False for non-player entities, None for a stale or unreachable handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_shift_key_down(self, host: &dyn Host) -> Option<bool>;
```

### `is_silent`

Side: server.
Whether the entity makes no sounds (`Entity.isSilent`, its `Silent` tag), for every
kind of entity.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_silent(self, host: &dyn Host) -> Option<bool>;
```

### `is_sitting`

Side: both.
Whether the entity sits, by its own vanilla test: `Panda.isSitting`,
`Camel.isCamelSitting` (a camel husk too), `Fox.isSitting` and
`TamableAnimal.isInSittingPose` (wolf, cat, parrot, nautilus, zombie nautilus). A mod
entity answers by its template's test. On a client, the synced flags the server last sent
for a kept mob. None for a kind with no sitting test (players included), a stale handle, or
an entity whose body the client doesn't keep.

```rust
pub fn is_sitting(self, host: &dyn Host) -> Option<bool>;
```

### `is_sprinting`

Side: both.
Whether the entity sprints (`Entity.isSprinting`): a player, or a
cat or ocelot dashing after its target (their shared sprinting flag);
false for the other kinds. On a client, the local player's own predicted state, or a kept
entity's (a tracked player or mob) last client update. None for a stale handle or an entity
whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_sprinting(self, host: &dyn Host) -> Option<bool>;
```

### `is_swimming`

Side: both.
The player's swimming flag (`Entity.isSwimming`), not the swimming pose
(which also covers crawling). On a client, the local player's own state,
not an authoritative server answer. None for other players (a client keeps them as
tracked bodies without the flag), other kinds and stale handles.

```rust
pub fn is_swimming(self, host: &dyn Host) -> Option<bool>;
```

### `is_under_water`

Side: both.
`Entity.isUnderWater`: the previous eye-in-water sample AND current water contact,
not just the current eye fluid. The local client player instead follows
`LocalPlayer.isUnderWater`: the saved eye sample alone, even without current water contact.
Players and mobs, using the client's own cached state on a client, and general entity
rows on the server.
None for other kinds or stale handles.

```rust
pub fn is_under_water(self, host: &dyn Host) -> Option<bool>;
```

### `is_vehicle`

Side: both.
Whether anything rides the entity (`Entity.isVehicle`), including retained
off-level passengers omitted from `visit_passengers`. Dying is not removal.
On a client, whether any passenger boarded from the server's list.
Stale or untracked handles return `None`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_vehicle(self, host: &dyn Host) -> Option<bool>;
```

### `kill`

Side: server.
Kills the entity as `/kill` does (vanilla `Entity.kill(ServerLevel)` and
`LivingEntity.kill(ServerLevel)` -> `hurtServer(level, damageSources().genericKill(), Float.MAX_VALUE)`):
a living entity dies and drops its loot, and any other entity is removed
and posts `minecraft:entity_die`. Reaches entities in parked dimensions
as well as the level in place. Returns `Ok(true)` when killed or staged
for the transaction's outermost commit; staging makes the handle stale
until commit or abort, without running death or removal effects.
Returns `Ok(false)` for a live target that refuses the kill (including
disembodied dragon parts or a mob already dying). Returns
`Err(LevelWriteError::Unavailable)` on a client or outside the world phase,
`Err(LevelWriteError::Stale)` for a stale, held-out, or missing handle,
and `Err(LevelWriteError::InTransaction)` when the entity lives in a
parked dimension while a Host transaction is open.

```rust
pub fn kill(self, host: &mut dyn ServerHost) -> Result<bool, LevelWriteError>;
```

### `kind`

Side: both.
The entity's resolved type key (`Entity.getType`). Compare keys directly;
request `key.id(host)` explicitly when its canonical name is needed.
A general row returns its declared type. On a client, answers for the
local player and tracked entities (including displays). On a server, this
read, `entity_uuid` and `entity_level` also answer for a mob a kill credit
names in another loaded level. On a client, the matching remote copy's type is also
available during its constructor `entity_size` callback. API 373.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn kind(self, host: &dyn Host) -> Option<EntityTypeKey>;
```

### `leash_holder`

Side: server.
The live holder of a mob's or boat's lead (`Leashable.getLeashHolder`), or `Unleashed`
when no lead exists. `None` means an entity that takes no lead, or that the entity,
holder or saved holder is unavailable, stale or in a parked level. Does not load a level.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn leash_holder(self, host: &dyn Host) -> Option<LeashHolder>;
```

### `leash_to`

Side: server.
Gives the holder the mob's or boat's lead (`Leashable.setLeashedTo`): the entity lets go
of any other holder and gets off its vehicle, where a mod's `mob_ride` lets it. As
there, neither `canBeLeashed` nor the distance is asked: a holder too far away snaps
the lead on the next tick. False for a stale handle, the entity itself, a holder other
than a player, mob or boat, or an entity that takes no lead.

```rust
pub fn leash_to(self, host: &mut dyn ServerHost, holder: EntityRef) -> bool;
```

### `leash_to_knot`

Side: server.
Ties the mob's or boat's lead to the fence at `pos`, as `entity_leash_to` does to
an entity; the knot is there while a lead hangs on it. False for a stale handle, an
entity that takes no lead, or no fence at `pos`.

```rust
pub fn leash_to_knot(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `level`

Side: both.
The level the entity is in (`Entity.level`): on a client, the
client's level. API 373.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn level(self, host: &dyn Host) -> Option<LevelRef>;
```

### `main_arm`

Side: both.
The arm the entity's main hand is on (`LivingEntity.getMainArm`): a player's or a
mannequin's main hand (`Avatar.DATA_PLAYER_MAIN_HAND`; on a server, the Main Hand the
player's client reported), a mob's left-handed flag, the right arm for an armor stand.
On a client, every entity it tracks, as the server last sent it, and the local player's
own Main Hand option. Sunrise keeps no left-handed flag for the ender dragon, which reads
right. None for an entity that isn't living and for a stale handle.

```rust
pub fn main_arm(self, host: &dyn Host) -> Option<MainHand>;
```

### `max_air_supply`

Side: both.
The most air the entity holds (`Entity.getMaxAirSupply`): 300, a
dolphin's 4800, an axolotl's 6000.
On a client this is the maximum for its kept copy's kind, not a new server query.
None for a stale handle or an entity whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn max_air_supply(self, host: &dyn Host) -> Option<i32>;
```

### `merge_nbt`

Side: server.
Merges `nbt` into the entity's data and loads the entity from it, as `/data merge
entity` does (`EntityDataAccessor.setData`): true when it changed. False for a player
(vanilla refuses them too), a kind Sunrise cannot reload yet (end crystals, the dragon
and its parts, cushions, ominous item spawners, fishing hooks, leash knots and general
entity rows), data nested too deep, or data that changes nothing. An
arrow, spectral arrow or trident reloads as `AbstractArrow.readAdditionalSaveData` reads
it (`life`, `inGround`, `pickup`, ...); other projectiles take only their position,
motion, rotation and flags. A resident area effect cloud reloads its saved fields in
place, keeping its id, UUID, victims and tick. API 386.

```rust
pub fn merge_nbt(self, host: &mut dyn ServerHost, nbt: Compound) -> bool;
```

### `move_by`

Side: both.
Moves the entity by `delta` blocks as `Entity.move(cause, delta)` does: the block,
entity and world-border collision scan stops it at obstacles, it steps up what its
step height allows, and its ground and fall state follow the move (for a server player only
the position changes, collision applied; ground, fall and velocity are untouched). Returns
the actual displacement made (`delta` less what collisions removed).

When `cause` is [`MoveCause::SelfMovement`], refuses with
[`MoveWriteError::NotSimulatedHere`] if this logical side cannot simulate movement for
the entity (`!Entity.canSimulateMovement()`): on a client, remote bodies it does not
simulate (remote players, mobs and boats other than the local player and a vehicle it
drives); on a server, a vehicle controlled by a player. Non-`SelfMovement` vanilla causes (`Player`,
`Piston`, `ShulkerBox`, `Shulker`) simulate on both sides.

On a server player, this moves only the server copy in place with collision and sends
no packet (unlike [`EntityRef::teleport_to`], it is not a teleport). On the player's
next movement packet, a survival player is corrected to the server position by the
"moved wrongly" check (with a warning in the log), whereas a creative or spectator
player's client position wins and this move is lost.

On a server, fires the `entity_move` hook once with `cause`; a cancelled move returns
`Ok([0.0; 3])`. Refuses non-finite deltas with [`MoveWriteError::NotFinite`], stale
handles with [`MoveWriteError::Stale`], and unsupported entities or hosts with
[`MoveWriteError::Unavailable`].

```rust
pub fn move_by(self, host: &mut (impl HostSideMut + ?Sized), delta: [f64;3], cause: MoveCause, ) -> Result<[f64;3], MoveWriteError>;
```

### `name`

Side: both.
The entity's name as plain text (`Entity.getName`): its custom name,
a player's name, else its type's name. On a client (API
@API:client_entity_refs@), from the custom name the server synced
(`Entity.DATA_CUSTOM_NAME`), for a general row as for a mob or an armor stand, and a
player's profile name. API 386.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn name(self, host: &dyn Host) -> Option<String>;
```

### `nbt`

Side: server.
The entity's data as `/data get entity` shows it
(`Entity.saveWithoutId`): its compound without `id`. An entity with no
UUID yet gets the one it will be saved with. API 386.

```rust
pub fn nbt(self, host: &mut dyn ServerHost) -> Option<Compound>;
```

### `no_gravity`

Side: server.
Returns the no-gravity flag (`Entity.isNoGravity`), for every kind of entity.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn no_gravity(self, host: &dyn Host) -> Option<bool>;
```

### `no_physics`

Side: server.
`Entity.noPhysics`: a player's is whether it spectates (`Player.tick`
sets it from `isSpectator`); a mob's or a general entity row's is false until written (a
vex sets it only for
the length of its own tick); an arrow's or a trident's is its
`AbstractArrow.noPhysics`, set once a loyal trident turns back. The
ender dragon, an area-effect cloud, an ominous item spawner and a
shulker bullet set it in their constructors and never clear it.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn no_physics(self, host: &dyn Host) -> Option<bool>;
```

### `on_block`

Side: server.
`Entity.getOnPos()`: the supporting block when available, otherwise the feet block with
vanilla's `1.0E-5F` subtracted from Y. Simulated bodies with retained support use
`Entity.mainSupportingBlockPos` from their last support check, not a new collision query.
A dragon part, which never stands, has the block under its feet. None for a stale handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn on_block(self, host: &dyn Host) -> Option<[i32;3]>;
```

### `on_ground`

Side: both.
Whether the entity stands on a block (`Entity.onGround`). API 379.
On a client, the local player's own predicted flag (the one it sends); for another
kept entity, including a tracked player, its client copy's flag. Neither is server
authority. None for a stale handle or an entity whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn on_ground(self, host: &dyn Host) -> Option<bool>;
```

### `owner`

Side: server.
The entity that fired it (`TraceableEntity.getOwner`), as a resolved
entity: a projectile's owner (`Projectile.getOwner`; a trident a player
threw belongs to that player) or a general row's, as
[`LevelRef::spawn_entity`] set it. None for an entity with no owner or
of a kind that has none, an owner that is gone or in another level, a
client, or a stale handle.

```rust
pub fn owner(self, host: &dyn Host) -> Option<EntityRef>;
```

### `permanently_invulnerable`

Side: server.
`Entity.isPermanentlyInvulnerable`: the `Invulnerable` flag, which
only damage that bypasses invulnerability (the void, `/kill`) or a
creative player gets past. Every kind of entity keeps it, saved as
`Invulnerable`; a player's is not saved (Sunrise's player save keeps no such
field).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn permanently_invulnerable(self, host: &dyn Host) -> Option<bool>;
```

### `pick`

Side: server.
A ray from the entity's eyes along its view vector, `distance` blocks
long, against block outlines with an empty collision context and either
`ClipFluid::Any` (`include_fluids = true`) or `ClipFluid::None` (`false`),
matching `Entity.pick(distance, 1.0F, includeFluids)`. `distance` is signed
and must be finite. A miss is the hit with `miss` set. This clips blocks
and fluids only; for entities, use [`LevelRef::ray_trace_nearest_entity`]
or [`LevelRef::ray_trace_entities`]. Returns `None` for a stale handle,
a non-finite `distance`, or when `LevelRef::clip` returns an error or
`ClipOutcome::Unloaded`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn pick(self, host: &dyn Host, distance: f64, include_fluids: bool) -> Option<ClipHit>;
```

### `pick_result`

Side: both.
The stack picking the entity gives (`Entity.getPickResult`), on the side that holds it:
a mob's spawn egg (none for a mob without one), a boat's or a minecart's own item, an
item frame's framed item (else the frame), a painting, an armor stand, an end crystal, a
leash knot's lead. An ender dragon part answers its dragon's egg. None for a player and
the other kinds vanilla gives nothing for (a projectile, a falling block, primed TNT,
an item), and for a stale handle. The block counterpart is
`PlayerRef::clone_item_stack`.

```rust
pub fn pick_result(self, host: &dyn Host) -> Option<ItemStack>;
```

### `piston_push_reaction`

Side: both.
How the entity reacts to a piston (`Entity.getPistonPushReaction`), including
the current marker flag of an armor stand. `Ok(None)` for a stale handle;
`Err(LevelReadError::Unavailable)` if the host does not support that read.

```rust
pub fn piston_push_reaction(self, host: &dyn Host) -> Result<Option<PushReaction>, LevelReadError>;
```

### `play_bound_sound`

Side: server.
`Level.playSound(null, entity, sound, source, volume, pitch)`: plays
sound event `sound` bound to the entity, so that it follows it, for
the players within range (16 blocks, times the volume above 1) of
where it is now, the entity's own player too. True means queued, not
heard; false for an unavailable entity or malformed sound key. Registered events go by ID
and other valid keys by name, with volume and pitch as supplied.
Inside an open transaction in the active level, `play_level_sound_at_entity` runs
synchronously at the call. The resolved sound waits for the owning level's outermost
commit, in journal order, and is discarded on abort. Outside a transaction, a queued sound
draws its seed at the call even if a later hook cancels it. Inside one, it draws a seed only
when the resolved sound is published.

```rust
pub fn play_bound_sound(self, host: &mut dyn ServerHost, sound: &str, source: SoundSource, volume: f32, pitch: f32) -> bool;
```

### `play_seeded_bound_sound`

Side: server.
`ServerLevel.playSeededSound(except, entity, sound, source, volume, pitch, seed)`: plays
sound event `sound` bound to the entity as [`EntityRef::play_bound_sound`](crate::EntityRef::play_bound_sound)
does, with the seed the caller gives (the level's sound-seed stream does not move), and
leaves out `except` as [`LevelRef::play_sound`](crate::LevelRef::play_sound) does: the
player whose own client already played it (a goat horn's player), or `None` for everyone.
Draw the seed with [`LevelRef::next_sound_seed`](crate::LevelRef::next_sound_seed) to
model `Level.playSound(except, entity, ...)`. The checks, the `play_level_sound_at_entity`
hook and the transaction rules are `play_bound_sound`'s; the seed is kept through them.
True means queued, not heard; false for an entity outside the level in place and for a
stale or client-side `except`.

```rust
pub fn play_seeded_bound_sound(self, host: &mut dyn ServerHost, sound: &str, source: SoundSource, volume: f32, pitch: f32, except: Option<PlayerRef>, seed: i64) -> bool;
```

### `play_sound`

Side: server.
`Entity.playSound(sound, volume, pitch)`: plays sound event `sound` at
the entity under its sound source, for the players within range. A
silent mob plays nothing, as vanilla's check is `isSilent`; a player
(`Player.playSound`) doesn't hear it themself, their own client plays
it. Registered events go by ID and other valid keys by name. True means queued, not heard.
Inside an open transaction in the active level, `play_level_sound_at_position` runs
synchronously at the call. The resolved sound waits for the owning level's outermost
commit, in journal order, and is discarded on abort. Outside a transaction, a queued sound
draws its seed at the call even if a later hook cancels it. Inside one, it draws a seed only
when the resolved sound is published.

```rust
pub fn play_sound(self, host: &mut dyn ServerHost, sound: &str, volume: f32, pitch: f32) -> bool;
```

### `portal_cooldown`

Side: server.
`Entity.getPortalCooldown`: a player's own portal state, the falling
block's, a pearl's End gateway state, or the level's for the other
kinds its portal walk carries (zero when it keeps no state for one).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn portal_cooldown(self, host: &dyn Host) -> Option<i32>;
```

### `pose`

Side: both.
The entity's pose (`Entity.getPose`) as `Pose` names it: `standing`,
`crouching`, `swimming`, `sleeping`, a warden's `roaring`... Kinds
with no pose stand. On a client, the local player's own predicted pose, or the synched
`DATA_POSE` the server last sent for a kept entity (a tracked player or mob). None for a
stale handle or an entity whose body the client doesn't keep.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn pose(self, host: &dyn Host) -> Option<&'static str>;
```

### `position`

Side: both.
The entity's position (`Entity.position`): its feet, the middle of
its box for a painting or an item frame. A client display uses its current tick
position after movement interpolation, not the packet destination or draw-frame
pose. Returns `None` for an unresolved handle. An experience orb visited in
a parked level can be read without putting its level in place.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn position(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `position_at`

Where the entity is `partial` of the way through its current tick
(`Entity.getPosition(float)`): on each axis `Mth.lerp(partial, xo, x)`, from
[`Self::previous_position`] to [`Self::position`], the position a renderer draws the
entity at with the frame's partial tick. NeoForge mods call the same vanilla method.
Side: both. None when either read is None.

```rust
pub fn position_at(self, host: &dyn Host, partial: f32) -> Option<[f64;3]>;
```

### `previous_position`

Side: both.
Where the entity was when its current tick began (`Entity.xo`, `yo`, `zo`): what
`Entity.setOldPosAndRot` stored in `Entity.commonTick`, which the level's entity pass
(`ServerLevel.tickNonPassenger`, `ClientLevel.tickNonPassenger`, and `tickPassenger` for
a rider) runs before the entity's own tick, and a teleport or a load also sets. Between
two ticks it is the position the last tick started from, so a move this tick made goes
from here to [`EntityRef::position`]; [`EntityRef::position_at`] eases between them as
`Entity.getPosition(float)` does. NeoForge mods read the same vanilla fields.

A server's player is snapped wherever the server moves it (`absSnapTo` for an accepted
move and after `ServerGamePacketListenerImpl.tickPlayer`), so it reads its position.
On a client, the local player's own (where the camera eases from), and the client's
copy of every entity it ticks; an entity the client tracks without a body of its own
answers from the copy [`EntityRef::position`] reads. None for a stale handle or an
entity whose body the client doesn't keep.

```rust
pub fn previous_position(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `previous_rotation`

Side: both.
The yaw and pitch in degrees when the entity's current tick began (`Entity.yRotO`,
`xRotO`), in the order of [`EntityRef::rotation`]: what `Entity.setOldPosAndRot` stored,
as for [`EntityRef::previous_position`]. `Entity.turn` moves them with the view, and a
projectile's `ProjectileUtil.rotateTowardsMovement` and `ProjectileDeflection.REVERSE`
shift them, as vanilla does. A renderer eases from here to the rotation
(`Entity.getViewYRot(float)`, `getViewXRot(float)`). NeoForge mods read the same vanilla
fields. On a client, the local player's and those of every entity the client keeps a
body for, as [`EntityRef::rotation`] answers. None for a stale handle or an entity
whose body the client doesn't keep.

```rust
pub fn previous_rotation(self, host: &dyn Host) -> Option<[f32;2]>;
```

### `push`

Side: both.
Adds `delta` to the entity's velocity (`Entity.push(double, double, double)`).

On a server, marks the entity `needsSync` so tracking players receive
`ClientboundSetEntityMotionPacket` (`ServerEntity.sendChanges`,
`sendToTrackingPlayers`). For a server player, this sends the motion packet to
players tracking that player and **not** to the pushed player's own client; call
[`EntityRef::sync_velocity`] when the player's own client must also feel the push.
On a client, this updates the local velocity copy for simulated or remote bodies
without sending packets.

Refuses non-finite inputs (or an addition that overflows to infinity) with
[`MoveWriteError::NotFinite`], stale handles with [`MoveWriteError::Stale`], and
unsimulated kinds or hosts without a live level with [`MoveWriteError::Unavailable`].

```rust
pub fn push(self, host: &mut (impl HostSideMut + ?Sized), delta: [f64;3], ) -> Result<(), MoveWriteError>;
```

### `remove`

Side: server.
Removes the entity for `reason` (`Entity.remove`): `Discarded`, as
`discard`, or `Killed`, which also runs a mob's effects that act on
removal (Oozing's slimes, Weaving's cobwebs, Wind Charged's burst),
still with no death and no loot. False for a player, a dragon part (it
leaves with its dragon), or a stale handle. Also returns `false` if this
entity's removal effects are already running, even if its handle still resolves.
Removing a general entity dismounts its passengers without removing them.
For dropped items, the same transaction rules apply as for
`entity_discard`, and an entity of a parked level is removed as it removes one.

```rust
pub fn remove(self, host: &mut dyn ServerHost, reason: RemovalReason) -> bool;
```

### `remove_tag`

Side: server.
Removes tag `tag` (`Entity.removeTag`): false when it didn't have it.
API 386.

```rust
pub fn remove_tag(self, host: &mut dyn ServerHost, tag: &str) -> bool;
```

### `reset_fall_distance`

Side: both.
Clears the entity's accumulated fall distance (`Entity.resetFallDistance`), sending
nothing on either side.

Accepted on both sides (including remote bodies on a client and kinds that keep no
fall distance, which have none to forget). Refuses stale handles with
[`MoveWriteError::Stale`] and hosts without a live level with
[`MoveWriteError::Unavailable`].

```rust
pub fn reset_fall_distance(self, host: &mut (impl HostSideMut + ?Sized), ) -> Result<(), MoveWriteError>;
```

### `residency`

Side: both.
Where this entity is now, as its Part state ([`EntityPartState`]) checks it:
resident in the level this host is in, out of its lists for its own tick, resident in
another level, or gone (removed or its removal pending, unloaded, moved under a new
id, or a handle of another world open). On a client, in place for an entity the
client has in the level it shows.

```rust
pub fn residency(self, host: &dyn Host) -> EntityResidency;
```

### `ride_player`

Side: server.
Seats the mob `entity` on the server player `player`
(`Entity.startRiding(player, force)`), as Tinkers' Construct's piggyback
pack does: the mob sits at the player's passenger point (the top of its
box for its pose, less the mob's own vehicle attachment), follows it
every tick, and leaves a vehicle it rode first. Every client is told:
those who track the player by the tracker, and the player's own client,
which no tracker tells of its own entity, as the pack sends it
`ClientboundSetPassengersPacket` itself. `force` bypasses `canRide` and
the player's one-passenger limit (`Entity.canAddPassenger`), as in
vanilla. `entity_mount` hears the mount, and the dismount from an old
vehicle, and may cancel either. `entity_stop_riding` and
`entity_eject_passengers` take it off again. It also gets off, with
`entity_mount` told, at every save of the level or its entities and when
the player logs out, dies or changes level, so it is saved standing where
it is: a player's save keeps no passengers.

```rust
pub fn ride_player(self, host: &mut dyn ServerHost, player: EntityRef, force: bool) -> Result<(), RidePlayerRefusal>;
```

### `roll_death_loot`

Side: server.
Roll this live entity's death loot table as `LivingEntity.dropFromLootTable`, but
return the stacks without killing the entity, dropping items or experience, or
taking its equipment. Only the entity's loot table is rolled, not its custom death
drops. `None` uses its own table, including a mob's `DeathLootTable` override.

The `ENTITY` context uses the entity's position as ORIGIN and `source`'s causing
and direct entities as ATTACKING_ENTITY and DIRECT_ATTACKING_ENTITY. The credited
player, if supplied, sets LAST_DAMAGE_PLAYER and luck; it need not be the attacker.
There is no TOOL. The living target must be in the server level in place; stale
references, unknown IDs and non-living targets are refused before drawing.

This uses a mob's nonzero death-table seed if set, otherwise the named random
sequence or the level random. The latter draws advance the live streams.

The roll asks `enchanted_entity_loot` for its enchantment levels, as a death does
(NeoForge's `EventHooks.getEntityLootEnchantmentLevel` fires for any entity loot
with a damage source). A listener of that hook that rolls from inside it rolls
again inside itself, so it must stop its own recursion.

```rust
pub fn roll_death_loot(self, host: &mut dyn ServerHost, table: Option<&Identifier>, source: LootDamageSource<'_>, last_damage_player: Option<PlayerRef>) -> Result<Vec<ItemStack>, DeathLootError>;
```

### `root_vehicle`

Side: both.
The lowest vehicle under the entity (`Entity.getRootVehicle`): the
entity itself when it rides nothing. Traverses retained off-level intermediaries,
but returns `None` if the actual root has no resident handle, the supplied handle
is stale, or the relationship contains a cycle. Never substitutes a descendant.
On a client, follows the server's passenger lists and returns the root only if
this window has a handle for it.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn root_vehicle(self, host: &dyn Host) -> Option<EntityRef>;
```

### `rotation`

Side: both.
The entity's yaw and pitch in degrees (`Entity.getYRot`, `getXRot`); 0
for the kinds that don't turn. API 373.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn rotation(self, host: &dyn Host) -> Option<[f32;2]>;
```

### `run_command`

Side: server.
Runs the command `line` (a leading slash allowed) with the entity as
its source, as vanilla runs a portal's or a sign's command:
`ServerPlayer.createCommandSourceStack` (another entity:
`Entity.createCommandSourceStackForNameResolution`), `.withPermission(level)`,
then `Commands.performPrefixedCommand`. `level` is the mod's choice, taken
as given whether it is above or below the entity's own: the line is parsed
and checked at it. `@s` is the entity, and the command runs from its
position and rotation in its level. With `suppress_output` false, a
player receives success and failure feedback in chat and the usual
operator notifications apply (`broadcastToAdmins`). Pass true to silence
the source (`CommandSourceStack.withSuppressedOutput`): it gives no
feedback to the player or to operators, but the command's effects (such
as `/say` broadcasting a message) still happen. Other entities already
have a silent source (`CommandSource.NULL`). A command a mod
registered hears a player as `CommandSource::Player` and another entity as
`CommandSource::Console`, both at `level`. A teleport to another level
happens at the next tick's start, as `Commands::run_command`'s. Whether
the command ran: false for a line that fails to parse or to run, and,
with nothing run, for a stale or removed entity, an entity outside the
level in place (a player in another level included: that level is
parked while the hook runs), and on a client.
During a guest's turn, live players (the acting one included) can run it
and are reachable; displaced outer players are neither, as on
`Commands::run_command`.

```rust
pub fn run_command(self, host: &mut dyn ServerHost, line: &str, level: PermissionLevel, suppress_output: bool) -> bool;
```

### `run_command_with_output`

Side: server.
Runs the command exactly as `EntityRef::run_command` does, at the supplied
`level`, returning whether it ran and the success and failure lines its
source received, in order, as plain text. The player's chat still receives
those lines and operators are notified under the same rules. Public `/say`
and `/me` announcements are not feedback; observe them with `chat_recipient`.
Use `CommandResult.success` to check execution. The feedback list is empty
with `suppress_output` true or an already silent source. A stale, removed
or unavailable entity returns unsuccessful with no lines. Cross-level teleports retain
the same next-tick handling. Pass the player's permission level to run
with their own authority; the supplied level is not capped to it.

```rust
pub fn run_command_with_output(self, host: &mut dyn ServerHost, line: &str, level: PermissionLevel, suppress_output: bool) -> CommandResult;
```

### `set_air_supply`

Side: server.
Sets the entity's air (`Entity.setAirSupply`).

```rust
pub fn set_air_supply(self, host: &mut dyn ServerHost, air: i32) -> bool;
```

### `set_body_yaw`

Side: server.
Sets the current body yaw in degrees (`LivingEntity.setYBodyRot`). It does not
wrap the angle, teleport the entity, or force a packet. Silverfish and endermites
also turn their view; armor stands change their previous body/view yaw and their
head yaw, leaving their current body yaw alone. False for stale handles or when the
server keeps no living body for this entity. Returns `Err(LevelWriteError::Unavailable)`
when the host cannot write living state.

```rust
pub fn set_body_yaw(self, host: &mut dyn ServerHost, yaw: f32) -> Result<bool, LevelWriteError>;
```

### `set_client_fire_immunity`

Side: client. Sets or clears the same additive grant on this client's own copy
of a player (including its local player), mob or armor stand. It affects local
prediction and drawing only, preserving remote entities' synced fire state so it
is visible again if the grant is revoked. The grant is not sent to the server and
ends when the client discards that entity copy. Returns `false` for unsupported entities,
stale handles and outside a client world.

```rust
pub fn set_client_fire_immunity(self, host: &mut dyn ClientHost, immune: bool) -> bool;
```

### `set_collider`

Side: server.
Gives the entity boxes that every other entity collides with, or removes them with None.
The boxes are in the entity's frame, positioned and turned by [`ColliderPose`]
(`entity_position + pivot + rotation * (local - pivot)`); see [`Collider`] for what
collides, who is exempt, the payload limit and that a vanilla client does not see them.
Contact effects (step sounds, sprint particles, friction, bounce) are not applied yet: a
box is solid ground and walls only (sunrise-org/sunrise#1909). The collider is saved with
the entity, sent to the Sunrise clients that track it when they start to (and then only
what changed), and dropped with the entity. Replacing a collider sends the boxes that were
added or removed by index. A body the boxes overlap is not pushed out: vanilla pushes a
player only out of suffocating blocks (`LocalPlayer.suffocatesAt`), never out of another
entity's box. Refused by name, with the old collider kept, when the handle is stale, a box
or pivot coordinate is not finite, the rotation is zero, NaN or infinite, or the collider's
wire encoding exceeds one clientbound custom payload
(`ClientboundCustomPayloadPacket.MAX_PAYLOAD_SIZE`, 1,048,576 bytes; see [`ColliderError`]).

```rust
pub fn set_collider(self, host: &mut dyn ServerHost, collider: Option<Collider>) -> Result<(), ColliderError>;
```

### `set_collider_pose`

Side: server.
Updates the entity's collider pose (rotation quaternion `[x, y, z, w]` normalized when set,
and local pivot `[x, y, z]` in blocks from the entity's position) without sending its boxes
again: only the pose reaches the clients that track it. Refused by name for a stale handle,
a non-finite pivot, a zero, NaN or infinite rotation, or an entity with no collider.

```rust
pub fn set_collider_pose(self, host: &mut dyn ServerHost, pose: ColliderPose) -> Result<(), ColliderError>;
```

### `set_collision_exclusions`

Side: server.
Sets the player's collision exclusions, boxes of its own level
(`[min_x, min_y, min_z, max_x, max_y, max_z]`) in which that level's blocks don't stop it:
the part of a block's collision shape inside a box doesn't collide, a block sharing volume
with one is no wall to suffocate in and doesn't act on the player inside it (cobwebs, powder
snow, damaging blocks), and the server's check of the player's moves reads
the same boxes. Entity colliders and the world border still stop it. Each call replaces
the last set; an empty slice clears it, and so do a change of level, a respawn and
leaving. Nothing is saved, and nothing reaches the player's client: its own half sets the
same boxes with `ClientHost::set_collision_exclusions`. Refused, keeping the set there
was: a value that isn't finite, a minimum above its maximum, an entity that isn't a
player, a stale handle.

```rust
pub fn set_collision_exclusions(self, host: &mut dyn ServerHost, boxes: &[[f64;6]]) -> Result<(), CollisionExclusionsError>;
```

### `set_custom_name`

Side: server.
Names the entity (`Entity.setCustomName`), or takes its name away
with `None`: its name, its saved `CustomName` and, for a mob, an
armor stand or a general row, what the players tracking it are sent. False for a
player, a kind whose name Sunrise does not retain (projectiles, the
dragon and crystals, primed TNT, falling blocks, experience orbs,
ominous item spawners), a stale handle or on a client.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn set_custom_name(self, host: &mut dyn ServerHost, name: Option<Text>) -> Result<bool, TextFormError>;
```

### `set_custom_name_visible`

Side: server.
Shows the entity's name at any distance, or only when looked at
(`Entity.setCustomNameVisible`): saved, and sent to the players
tracking a mob, an armor stand or a general row. False where `set_custom_name` is.

```rust
pub fn set_custom_name_visible(self, host: &mut dyn ServerHost, visible: bool) -> bool;
```

### `set_damage_cooldown_time`

Side: server.
Sets `LivingEntity.damageCooldownTime`, as mods do to let rapid hits
through (0). Mobs and players.

```rust
pub fn set_damage_cooldown_time(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_delta_movement`

Side: both.
Replaces the entity's velocity in blocks per tick (`Entity.setDeltaMovement`).

Sends nothing itself on either side. On a server player, this updates only the server's
velocity without notifying tracking players or the player's own client; call
[`EntityRef::sync_velocity`] afterwards when the player's client and trackers must
receive the new velocity (`Entity.syncVelocity`). On a client, this is accepted for
both simulated and remote bodies; the next server update overwrites remote bodies.

Refuses non-finite components with [`MoveWriteError::NotFinite`] (writing nothing and
drawing nothing from RNG), stale handles with [`MoveWriteError::Stale`], and
unsimulated kinds or hosts without a live level with [`MoveWriteError::Unavailable`].

```rust
pub fn set_delta_movement(self, host: &mut (impl HostSideMut + ?Sized), velocity: [f64;3], ) -> Result<(), MoveWriteError>;
```

### `set_fire_immunity`

Side: server. Grants a player, mob or armor stand fire immunity or clears its grant.
The last write wins; `false` cannot remove built-in immunity. Granting silently
clears any current burn. The grant belongs to this live body, is not saved, and
is lost when the body is replaced, including on respawn. It survives a level
transfer that carries the same body. Mods should recompute it from worn equipment.
Returns `false` for a stale or unsupported entity, or on a client.

```rust
pub fn set_fire_immunity(self, host: &mut dyn ServerHost, immune: bool) -> bool;
```

### `set_glowing`

Side: server.
Sets the persistent glowing tag (`Entity.setGlowingTag`), saved as `Glowing`, for
every kind of entity. False for a stale handle.

```rust
pub fn set_glowing(self, host: &mut dyn ServerHost, glowing: bool) -> bool;
```

### `set_hanging_direction`

Side: server.
Turns a painting, item frame or glow item frame in place to face `direction`
(`HangingEntity.setDirection`, `ItemFrame.setDirection`): its facing, the yaw and pitch
that follow from it and its bounds, nothing else. Like vanilla it doesn't check that the
entity can still hang there: the next survival check does. A painting takes only a
horizontal direction (vanilla's `Painting.setDirection` refuses up and down). Clients are
told through the entity's data. False for another kind, a vertical direction for a
painting, or a stale handle.

```rust
pub fn set_hanging_direction(self, host: &mut dyn ServerHost, direction: Direction) -> bool;
```

### `set_head_yaw`

Side: server.
Turns a mob's head to `yaw` (`Entity.setYHeadRot`); its body follows
as its AI turns it. Players' heads can turn too; false for other kinds
or an unavailable player.

```rust
pub fn set_head_yaw(self, host: &mut dyn ServerHost, yaw: f32) -> bool;
```

### `set_invisible`

Side: server.
Sets the entity's shared invisibility flag (`Entity.setInvisible`) on a mob, an armor
stand or an item frame. Returns false for players, guests and other kinds.

```rust
pub fn set_invisible(self, host: &mut dyn ServerHost, invisible: bool) -> bool;
```

### `set_invulnerable`

Side: server.
`Entity.setInvulnerable`: sets the `Invulnerable` flag, for every kind of entity.
False for a stale handle.

```rust
pub fn set_invulnerable(self, host: &mut dyn ServerHost, invulnerable: bool) -> bool;
```

### `set_invulnerable_time`

Side: server.
`Entity.setInvulnerableTime`: the write side of
`entity_invulnerable_time`. False where the entity is gone or keeps
no such field.

```rust
pub fn set_invulnerable_time(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_item_frame_rotation`

Side: server.
Turns the item in an item frame or glow item frame (`ItemFrame.setRotation`): `rotation`
in eighths of a turn, wrapped to 0..=7 as vanilla's `rotation % 8`; the comparators reading
the frame take its new signal. False for another kind or a stale handle.

```rust
pub fn set_item_frame_rotation(self, host: &mut dyn ServerHost, rotation: u8) -> bool;
```

### `set_no_gravity`

Side: server.
Sets the no-gravity flag (`Entity.setNoGravity`), saved as `NoGravity`, for every
kind of entity. False for a stale handle.

```rust
pub fn set_no_gravity(self, host: &mut dyn ServerHost, no_gravity: bool) -> bool;
```

### `set_no_physics`

Side: server.
Sets the entity's no-physics flag (`Entity.noPhysics`), the value
`entity_no_physics` reads: its moves pass through blocks. Refused, and
nothing written, for a player (`Player.tick` rewrites the flag from the
spectator state every tick), an item entity and a vex (`ItemEntity.tick`
and `Vex.tick` both rewrite it every tick). An arrow's or a trident's
write also updates the synced flag clients read. An armor stand
recomputes the flag on load (`ArmorStand.readAdditionalSaveData`:
`noPhysics = !hasPhysics()`), so its write is not persisted: it lasts
only until the stand is saved and loaded again. The ender dragon, an
area-effect cloud, an ominous item spawner and a shulker bullet take it
too, from the `true` their constructors set. An entity Sunrise keeps
unsimulated keeps the flag in its saved compound. False for those three
kinds, a kind with no writable flag, a stale handle, or on a client.

```rust
pub fn set_no_physics(self, host: &mut dyn ServerHost, no_physics: bool) -> bool;
```

### `set_on_ground`

Side: both.
Sets the entity's ground flag (`Entity.setOnGround`) and updates its retained
supporting block under its current footprint without moving it or changing velocity,
fall distance or collision flags. Sends nothing on either side.

Accepted on both sides for bodies that keep ground state (including remote bodies on
a client). Refuses stale handles with [`MoveWriteError::Stale`] and bodies without
ground state or hosts that cannot complete the support scan with
[`MoveWriteError::Unavailable`].

```rust
pub fn set_on_ground(self, host: &mut (impl HostSideMut + ?Sized), on_ground: bool, ) -> Result<(), MoveWriteError>;
```

### `set_persistent`

Side: server.
Sets whether this entity may be written as a root in future world saves,
including chunk unload and a player's saved vehicle. `false` skips the
whole passenger tree when set on its root; setting it on a rider does not
omit that rider from a saved vehicle. `true` restores normal save rules
(the default), not the ability to save types that never save.

An accepted write establishes the entity's save UUID and returns `Ok(true)`,
even if the flag was already set to the same value. It does not change
existing snapshots, despawn the entity, or keep it loaded. The flag lives
only as long as the entity, including through live dimension travel.

Returns `Ok(false)` for a player, a dragon part, a handle that does not
resolve in the current level, or a client-side call. Returns
`Err(LevelWriteError::Unavailable)` outside the world phase or without
a world backend.

```rust
pub fn set_persistent(self, host: &mut dyn ServerHost, persistent: bool) -> Result<bool, LevelWriteError>;
```

### `set_portal_cooldown`

Side: server.
Sets the entity's portal cooldown (`Entity.setPortalCooldown`), the
value `entity_portal_cooldown` reads, where that read keeps it: the
level's portal state for the kinds its portal walk carries (mobs,
items, experience orbs, boats, minecarts, primed TNT, fireworks,
tridents, arrows and the thrown items and fireballs a chunk saves).
Server-only; a negative value or a client-side write is refused. Takes
effect on the next tick: a positive value blocks portal entry (and is
refilled while the entity stands in a portal), and 0 lets it enter at
once. Not synced except in the spawn information at login, respawn and
dimension change. Refused by name for a player, an acting guest, a
falling block and an ender pearl, whose cooldown lives in a store of
its own that this write does not own. False for a kind the read
refuses, a stale handle, or on a client.

```rust
pub fn set_portal_cooldown(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_pos`

Side: both.
Places the entity at `pos` in place (`Entity.setPos`), without collision, teleport
packets, dismounting, rotation changes or velocity changes.

On a server player, this moves only the server copy in place and sends no packet.
On the player's next movement packet (`ServerGamePacketListenerImpl.handlePlayerPositionChange`),
a survival player fails the "moved wrongly" check and is teleported back to the server
position (with a warning in the log), whereas a creative or spectator player skips that
check so the client's position wins and this write is lost. Mods that need a player's
client to follow reliably use [`EntityRef::teleport_to`].

On a client, this is accepted for any tracked body (including remote bodies the client
does not simulate); the next server update overwrites remote bodies.

Refuses non-finite coordinates with [`MoveWriteError::NotFinite`], stale handles with
[`MoveWriteError::Stale`], and unsupported kinds or hosts without a live level with
[`MoveWriteError::Unavailable`].

```rust
pub fn set_pos(self, host: &mut (impl HostSideMut + ?Sized), pos: [f64;3], ) -> Result<(), MoveWriteError>;
```

### `set_remaining_fire_ticks`

Side: server.
Sets the remaining fire ticks (`Entity.setRemainingFireTicks`), for every kind of
entity. Kinds saved as entity data keep it as the short `Fire`, so a value beyond
16 bits does not survive a save. False for a stale handle, or a kind that keeps no
entity data.

```rust
pub fn set_remaining_fire_ticks(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_rotation`

Side: server.
Turns the entity to `yaw` and `pitch` in degrees (`Entity.setYRot`,
`setXRot`): the pitch wraps and is clamped to -90..90. False for kinds
whose rotation Sunrise does not fully store, or an unavailable player.
Works for general entities; the new angles are tracked to clients.
Does not teleport or dismount.

```rust
pub fn set_rotation(self, host: &mut dyn ServerHost, yaw: f32, pitch: f32) -> bool;
```

### `set_silent`

Side: server.
Silences the entity or lets it make sounds again (`Entity.setSilent`), for every
kind of entity. Saved as `Silent`. False for a stale handle.

```rust
pub fn set_silent(self, host: &mut dyn ServerHost, silent: bool) -> bool;
```

### `set_sprinting`

Side: server.
Sets whether the entity sprints (`Entity.setSprinting`): a player's flag with the
movement speed modifier `LivingEntity.setSprinting` adds or removes, or a mob's flag,
which the mob's movement speed reads as that same modifier (a mob's own AI, such as a
cat's, may set it again on its next step). It is not the player's sprint key: the
player's client sets its own flag again from its input. False for a stale handle, on a
client, and for kinds with no sprinting flag.

```rust
pub fn set_sprinting(self, host: &mut dyn ServerHost, sprinting: bool) -> bool;
```

### `set_ticks_frozen`

Side: server.
Sets the entity's frozen ticks (`Entity.setTicksFrozen`).

```rust
pub fn set_ticks_frozen(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `shows_vehicle_health`

Side: both.
Whether the HUD draws this entity's hearts in place of the food bar while the local
player rides it (`Entity.showVehicleHealth`): true for a living entity
(`LivingEntity`: a mob, a player, an armor stand or the dragon), false for anything
else, such as a boat or a minecart. On a client, any entity the server shows this
window answers from its type. `None` for a stale or untracked handle.

```rust
pub fn shows_vehicle_health(self, host: &dyn Host) -> Option<bool>;
```

### `sound_source`

Side: server.
`Entity.getSoundSource`: the group an entity's sounds play under.
Players are `Players`; `Monster`s, the dragon, hoglins, ghasts,
phantoms, shulkers, slimes and a killer bunny are `Hostile`; dropped
items and experience orbs `Ambient`; every other entity `Neutral`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn sound_source(self, host: &dyn Host) -> Option<SoundSource>;
```

### `spawn_at_location`

Side: server.
Drops `stack` at the entity's feet, `y_offset` above
(`Entity.spawnAtLocation`), or 0.15 out along a frame or painting's
horizontal facing (`HangingEntity.spawnAtLocation`), moving as a new item does, with the
default pickup delay: the item entity. None for an empty stack or an
unknown item, a stale handle, a player in another level, or an item a
mod kept out.
Inside a transaction its join waits for the root commit, so a mod keeping the item out is not
known at the call: the handle is returned and reads stale from the commit on.

```rust
pub fn spawn_at_location(self, host: &mut dyn ServerHost, stack: ItemStack, y_offset: f32) -> Result<Option<EntityRef>, StackWriteError>;
```

### `spectator`

Side: both.
`Entity.isSpectator`: true for a player in spectator mode, false for
every other entity. On a client, a player's game mode as its `PlayerInfo` says
(`AbstractClientPlayer.gameMode`), the local player's and every tracked player's;
false while that `PlayerInfo` is missing. None for a stale handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn spectator(self, host: &dyn Host) -> Option<bool>;
```

### `sprint_particles`

Side: client.
Spawn sprint particles when called explicitly by a client mod. A
valid entity returns true even if the block beneath it is invisible.
Returns false for stale, untracked, server-side, or unsupported entities.

```rust
pub fn sprint_particles(self, host: &mut dyn ClientHost) -> bool;
```

### `start_riding`

Side: server.
Attempts to board a vehicle through the shared server mount path, and names the cause of
a refusal (`StartRidingRefusal`).

Players, mobs and declared general entities can ride a mob, boat, minecart, declared
general vehicle or generic seat (such as an armor stand or display). A general type with
`NoSave` can ride but cannot carry a passenger, even when forced. A successful mob mount
drops its lead as an item without a sound and emits `entity_unleash`; a refused mount
leaves the lead alone. Mob capacity follows its species. Boats and minecarts keep their
vehicle limits even when forced; other seats admit one passenger unless forced.
Player boarding cooldown and the strider's
eye-in-lava admission check are not represented by the game.
A player vehicle is refused as `StartRidingRefusal::PlayerVehicle`, forced or not:
vanilla's `Entity.startRiding` refuses a vehicle whose entity type is not saved with the
level before it reads `force`, and the player type is one, as a player's save keeps no
passengers. `entity_mount` fires only after every other check passed, and its cancel is
`StartRidingRefusal::Canceled`. Only `entity_ride_player` seats a mob on a player.

```rust
pub fn start_riding(self, host: &mut dyn ServerHost, vehicle: EntityRef, force: bool) -> Result<(), StartRidingRefusal>;
```

### `stop_riding`

Side: server.
Gets the entity off its vehicle (`Entity.stopRiding`), where the
vehicle lets it out, as `/ride ... dismount` does. False when it rode
nothing, an `entity_mount` listener kept it on, or for a stale handle.

```rust
pub fn stop_riding(self, host: &mut dyn ServerHost) -> bool;
```

### `sync_velocity`

Side: server.
Marks the entity's velocity for synchronisation (`Entity.syncVelocity`, vanilla's
`hurtMarked` sync flag): on the next entity-tracking tick (`ServerEntity.sendChanges`),
the server sends `ClientboundSetEntityMotionPacket` to every player tracking the entity
**and** to the entity itself when it is a player. Call this after
[`EntityRef::set_delta_movement`] or [`EntityRef::push`] when a player's own client
must feel the velocity change.

Refuses stale handles with [`MoveWriteError::Stale`] and unavailable entities or hosts
without a live level with [`MoveWriteError::Unavailable`].

```rust
pub fn sync_velocity(self, host: &mut dyn ServerHost) -> Result<(), MoveWriteError>;
```

### `tags`

Side: server.
Borrow the entity's scoreboard tag set (`Entity.entityTags()`).
An entity without tags has an [`empty view`](EntityTags::is_empty). A stale handle
or unavailable context returns `None`. Use [`EntityTags::contains`] for an exact
match, or [`EntityTags::iter_utf16`] to read tags in saved order and choose how
to convert them to UTF-8.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn tags(self, host: &dyn Host) -> Option<EntityTags<'_>>;
```

### `teleport_to`

Side: server.
Moves the entity to `pos` in its level (`Entity.teleportTo`), as
`/tp` does: a player is placed there and told, a rider gets off, and a
vehicle (including a general entity) takes its riders with it. With
`rotation` (yaw, pitch in degrees) it also turns. False for a position
outside the world's bounds, for wall-mounted entities or dragon parts, or when the
requested rotation cannot be stored.

```rust
pub fn teleport_to(self, host: &mut dyn ServerHost, pos: [f64;3], rotation: Option<[f32;2]>) -> bool;
```
