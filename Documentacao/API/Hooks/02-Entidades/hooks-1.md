# Hooks: Entidades (parte 1/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `animal_tame`, `baby_entity_spawn`, `create_spawn_position`, `creeper_ignite`, `creeper_power`, `dragon_fight_tick`, `dragon_fight_won`, `dragon_respawn_stage`, `end_crystal_destroyed`, `ender_entity_teleport`, `ender_pearl_teleport`, `enderman_anger`, `entities_load`, `entities_unload`, `entity_break_door`, `entity_breed`, `entity_change_block`, `entity_change_block_pre`, `entity_constructing`, `entity_drop_item`, `entity_enter_block`, `entity_enter_love_mode`, `entity_entering_section`, `entity_invulnerability_check`, `entity_join_level`, `entity_leave_level`, `entity_mob_griefing`, `entity_mount`, `entity_move`, `entity_place`, `entity_portal`, `entity_pose_change`, `entity_size`, `entity_struck_by_lightning`, `entity_tame`, `entity_teleport`, `entity_tick_post`, `entity_tick_pre`, `entity_toggle_glide`, `entity_travel_to_dimension`, `entity_unleash`, `exp_bottle`, `experience_orb_can_merge`, `experience_orb_merge`, `explosion_detonate`, `explosion_knockback`, `explosion_prime`, `explosion_start`, `finalize_spawn`, `firework_explode`, `gaze_disguise`, `item_expire`, `item_spawn`, `lightning_strike`, `mob_despawn`, `mob_spawn_placement_check`, `mob_spawn_position_check`, `mob_split`, `potion_splash`, `projectile_impact`, `raid_spawn_wave`, `raid_state_change`, `spawn_change`, `target_hit`, `tnt_primed`, `vehicle_create`, `vehicle_damage`, `vehicle_destroy`, `vehicle_moved`

### `animal_tame`

The player `tamer` (UUID) and `tamer_entity_id` is about to tame the
mob `entity` of `kind` (`AnimalTameEvent`): its taming roll succeeded
(a wolf's bone, a cat's fish, a parrot's seeds or a nautilus's food;
a horse, donkey, mule or llama the player rides). Set `cancel` for the
attempt to fail instead, as a failed roll does: smoke for a pet, and
a horse bucks its rider off. Before `entity_tame`. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn animal_tame(&self, host: &mut dyn ServerHost, event: &mut AnimalTameEvent<'_>) -> Flow;

pub struct AnimalTameEvent {
    pub tamer: u128,
    pub tamer_entity_id: i32,
    pub entity: u32,
    pub kind: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `baby_entity_spawn`

Two animals bred and the baby they made (if any) is about to join the world
(NeoForge's `BabyEntitySpawnEvent`, vanilla's `Animal.spawnChildFromBreeding`
and `Fox.FoxBreedGoal.breed`): `dimension` is the level they are in
(a replacement baby's `PendingMobSpec` names it), `parent` and `partner` are entity
ids, `player` and `player_entity_id` the UUID and entity id of the
same player in this level who fed them into love (`getCausedByPlayer`): the
initiating parent's resolved feeder first, then the partner's, or both `None`.
When breeding constructed a baby (a mule for a horse and a donkey), it already
has its inheritance drawn, but is not finalized or in any level: it sits in
the single optional breeding slot `child` (`BabyEntitySpawnChild<'_>`). If
breeding produced no initial child, the hook still fires with an empty slot
that a listener may populate.
Inspect the slot (`event.child.get()`), edit the child in place
(`event.child.get_mut()`), construct a replacement
(`event.child.construct(host, spec)?`) and swap it in (`event.child.replace(child)?`),
or remove it (`event.child.take()` / `event.child.clear()`). Any detached
[`UnspawnedMob`] constructed by a listener fires `entity_constructing` immediately.
A detached child not left in the slot is cleanly discarded when dropped.
If a listener panics, the shared dispatcher restores its cancellation flag and
disables that listener for the session. Direct writes to the child and slot are
not journaled, so edits made before the panic remain visible to later listeners.
A replacement must be an `AgeableMob` (`minecraft:fox` for fox breeding), but need
not start as a baby. This hook runs inside the breeding goal or brain behavior, before
either parent's cooldown and before the initiating animal's movement and age/love tick.
On acceptance, ordinary animals set the child's baby age and snap it to the
initiating parent's live position with zero yaw and pitch before awarding credit.
Foxes grant breeder trust and award credit using the child's pre-snap age and position,
then reset the parents before setting baby age and snapping the child. Both paths
insert the selected child once; its state remains unpublished through the ordinary
breeding experience orb's earlier admission.
Set `cancel` (or return `Flow::Cancel`) to abort breeding: matching NeoForge's
`Animal.spawnChildFromBreeding` and `Fox.FoxBreedGoal.breed`, both parents are
reset to age 6000 and in-love 0, breeding credit is cleared, and there is no
baby, no experience, no `animals_bred` statistic, no advancement and no heart
particles. By contrast, returning `Flow::Continue` with an empty slot skips
spawning and finalization without resetting the parents or consuming credit.
The inheritance draws the construction made stay spent.
Not fired for turtles, frogs and sniffers (an egg, no baby), or their hatching;
armadillos take the ordinary animal path and are included. Villagers do not post
this animal-only event, matching NeoForge's documented `Animal.spawnChildFromBreeding`
posting site; a rejected villager join instead leaves the child's bed free. On the server.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn baby_entity_spawn(&self, host: &mut dyn ServerHost, event: &mut BabyEntitySpawnEvent<'_>) -> Flow;

pub struct BabyEntitySpawnEvent {
    pub dimension: & 'a str,
    pub parent: u32,
    pub partner: u32,
    pub player: Option < u128 >,
    pub player_entity_id: Option < i32 >,
    pub child: BabyEntitySpawnChild < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `create_spawn_position`

Before a new server level selects its initial world spawn
(NeoForge's `LevelEvent.CreateSpawnPosition`), after the Overworld's
`level_load` and before the remaining configured levels are opened.
The vanilla Debug preset uses its fixed spawn and skips this hook.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn create_spawn_position(&self, host: &mut dyn ServerHost, event: &mut CreateSpawnPositionEvent<'_>) -> Flow;

pub struct CreateSpawnPositionEvent {
    pub position: & 'a mut [i32 ; 3],
    pub rotation: & 'a mut [f32 ; 2],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `creeper_ignite`

A player ignited a creeper with an item.
Side: server.

```rust
fn creeper_ignite(&self, host: &mut dyn ServerHost, event: &mut CreeperIgniteEvent<'_>);

pub struct CreeperIgniteEvent {
    pub entity: u32,
    pub player: u128,
    pub item: & 'a str,
}
```

### `creeper_power`

Lightning charged a creeper.
Side: server.

```rust
fn creeper_power(&self, host: &mut dyn ServerHost, event: &mut CreeperPowerEvent);

pub struct CreeperPowerEvent {
    pub entity: u32,
    pub lightning: [f64 ; 3],
}
```

### `dragon_fight_tick`

The End's dragon fight is about to tick (`EnderDragonFight.tick`, which `ServerLevel.tick`
runs before the level's entities), on the server, on every running tick while the End's
`ServerLevel.emptyTime` is under 300: from the level's opening and up to 300 ticks after it
last held a player's or a forced ticket, with the End in place. In an End with no such
ticket only the fight's player scan follows. `level` is the End. Set `canceled` and the fight does nothing this tick: no player scan
for its boss bar, no arena ticket, no state scan, no respawn stage, no dragon found or
made, no crystal count. A mod that runs a fight of its own does it here, with
`LevelRef::dragon_fight_try_respawn`, `LevelRef::dragon_fight_reset_spike_crystals`
and the dragon's own handle. The dragon and the crystals still tick as entities, and
the pillars' crystals are still placed once with the arena, as world generation
places them in vanilla. NeoForge has no such event.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn dragon_fight_tick(&self, host: &mut dyn ServerHost, event: &mut DragonFightTickEvent) -> Flow;

pub struct DragonFightTickEvent {
    pub level: LevelRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `dragon_fight_won`

The End's dragon fight was won: its own dragon died, by its death animation or
`/kill` (`EnderDragonFight.setDragonKilled`), on the server. Asked on every win,
after the exit portal was activated and the next gateway placed, before the egg and
before the fight is marked won. `level` is the End, `egg_pos` the top of the
podium's column on the `MOTION_BLOCKING` heightmap (`LevelReader.getHeightmapPos`),
where vanilla puts the egg, and `previously_won` whether a dragon of this fight was
killed before. Vanilla places the egg on the first win only.

Answer `Some(true)` to place a dragon egg at `egg_pos` (`setBlockAndUpdate`),
`Some(false)` to place none, or `None` to leave it to the next listener and then to
vanilla. A refused block write is not retried, and the win is recorded either way.
The host is read-only. NeoForge has no such event.
Side: server.

Return `Some` to set `place_egg`; the first mod returning `Some` wins.

```rust
fn dragon_fight_won(&self, host: &dyn Host, event: &mut DragonFightWonEvent) -> Option<bool>;

pub struct DragonFightWonEvent {
    pub level: LevelRef,
    pub egg_pos: BlockPos,
    pub previously_won: bool,
}
```

### `dragon_respawn_stage`

The End's dragon respawn reached `stage` (`EnderDragonFight.setRespawnStage`, and
`respawnDragon`'s start), on the server. `level` is the End. Heard once per stage:
[`DragonRespawnStage::Start`] when the crystals on the exit portal start it,
each later stage as the sequence moves on, and [`DragonRespawnStage::End`] once the
new dragon flies. A respawn aborted by a destroyed portal crystal reaches no stage
(`end_crystal_destroyed` hears it). NeoForge has no such event.
Side: server.

```rust
fn dragon_respawn_stage(&self, host: &mut dyn ServerHost, event: &mut DragonRespawnStageEvent);

pub struct DragonRespawnStageEvent {
    pub level: LevelRef,
    pub stage: mod_api :: DragonRespawnStage,
}
```

### `end_crystal_destroyed`

An End crystal of the End's dragon fight was destroyed, by damage or `/kill`
(`EnderDragonFight.onCrystalDestroyed`), on the server, after the fight answered it.
`level` is the End and `pos` the crystal's block. `respawn_crystal` is true for one
of the crystals driving a respawn: the respawn was aborted, the pillars' crystals
lost their protection and the exit portal is active again. Otherwise the fight
counted the pillars' crystals again and its dragon, when it lives, reacted. NeoForge
has no such event.
Side: server.

```rust
fn end_crystal_destroyed(&self, host: &mut dyn ServerHost, event: &mut EndCrystalDestroyedEvent);

pub struct EndCrystalDestroyedEvent {
    pub level: LevelRef,
    pub pos: BlockPos,
    pub respawn_crystal: bool,
}
```

### `ender_entity_teleport`

An enderman or a shulker is about to teleport on its own
(`EntityTeleportEvent.EnderEntity`). A mod may move `target` or cancel. It is given the loop `context` of the side that ticks the entity (its registries, settings and mod list); it fires inside the tick's own AI step, before the teleport's own random draws, so it takes no `Host`.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn ender_entity_teleport(&self, context: &dyn LoopContext, event: &mut EnderEntityTeleportEvent<'_>) -> Flow;

pub struct EnderEntityTeleportEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub from: [f64 ; 3],
    pub target: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `ender_pearl_teleport`

A server player's or mob's ender pearl is about to teleport its `owner`
(`EntityTeleportEvent.EnderPearl`, `ThrownEnderpearl.onHit`). `owner` is
the live entity handle, `pearl` its projectile id, `from` the owner's feet
and `target` the pearl's previous position. A mod may move the target;
non-finite changes keep the original spot. Canceling leaves the owner
in place with no teleport sound, damage or endermite roll; the pearl is
used up. Player owners keep their acting-player context and mutable fall
`damage` (5; nonpositive causes no health loss, but zero remains a hit
attempt that asks the invulnerability predicate). Mob owners take no fall damage and
make no endermite draw; their `damage` starts at zero and is player-only.
An owner moved, removed, killed or put to sleep by a listener is not moved
again using the old decision. The impact hook still hears the hit.
What the pearl hit (`getHitResult`), in `projectile_impact`'s shape:
the entity `hit_entity` (a dragon part is the dragon), or, with it
None, the block `hit_block` on its `hit_face` (the face's normal); `hit_at`
is the hit point. For an entity, `hit_block` is the cell of `hit_at`
and `hit_face` is `[0, 0, 0]`.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn ender_pearl_teleport(&self, host: &mut dyn ServerHost, event: &mut EnderPearlTeleportEvent<'_>) -> Flow;

pub struct EnderPearlTeleportEvent {
    pub owner: EntityRef,
    pub pearl: u32,
    pub from: [f64 ; 3],
    pub target: & 'a mut [f64 ; 3],
    pub damage: f32,
    pub hit_entity: Option < u32 >,
    pub hit_block: [i32 ; 3],
    pub hit_face: [i32 ; 3],
    pub hit_at: [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `enderman_anger`

`player` stares at `enderman` (NeoForge's `EndermanAngerEvent`, at
the end of `Enderman.isBeingStaredBy`): the look is within the
enderman's cone, in line of sight, and no carved pumpkin hides the
face. Asked each time the enderman's goals check the stare: to get
angry, to freeze while looked at and to teleport away up close. Set
`cancel` and that stare doesn't count. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn enderman_anger(&self, host: &dyn Host, event: &mut EndermanAngerEvent) -> Flow;

pub struct EndermanAngerEvent {
    pub enderman: EntityRef,
    pub player: PlayerRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entities_load`

Entities from `chunk` finished loading into the server world. `count`
is the number of saved entity records read. This is an entity-storage
notice; the terrain need not be loaded for the same column.
Side: server.

```rust
fn entities_load(&self, host: &mut dyn ServerHost, event: &mut EntitiesLoadEvent<'_>);

pub struct EntitiesLoadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
    pub count: usize,
}
```

### `entities_unload`

Entities in `chunk` left the active server world and were queued for
saving. `count` is the number of entity records. An idle column sweep
waits for its writes: a refused record leaves the column and its entities
resident instead of sending their unload notices.
Side: server.

```rust
fn entities_unload(&self, host: &mut dyn ServerHost, event: &mut EntitiesUnloadEvent<'_>);

pub struct EntitiesUnloadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
    pub count: usize,
}
```

### `entity_break_door`

A mob broke the door at `pos`.
Side: server.

```rust
fn entity_break_door(&self, host: &mut dyn ServerHost, event: &mut EntityBreakDoorEvent<'_>);

pub struct EntityBreakDoorEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `entity_breed`

Two mobs completed a breeding action. `child` is absent when vanilla
lays an egg instead of creating a baby.
Side: server.

```rust
fn entity_breed(&self, host: &mut dyn ServerHost, event: &mut EntityBreedEvent);

pub struct EntityBreedEvent {
    pub parent: u32,
    pub partner: u32,
    pub child: Option < u32 >,
}
```

### `entity_change_block`

A mob changed a block at `pos`, after the new state was applied.
Side: server.

```rust
fn entity_change_block(&self, host: &mut dyn ServerHost, event: &mut EntityChangeBlockEvent<'_>);

pub struct EntityChangeBlockEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    pub from: & 'a str,
    pub to: & 'a str,
}
```

### `entity_change_block_pre`

An entity changes the block at `pos` from `from` to `to`, before its
neighbour updates. `player` is the player whose landing changed it;
`entity` and `kind` identify a mob for a mob's block-changing action.
Cancel to keep `from`. Farmland landings use `farmland_trample` instead;
`entity_change_block` observes a completed mob block change.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_change_block_pre(&self, host: &mut dyn ServerHost, event: &mut EntityChangeBlockPreEvent<'_>) -> Flow;

pub struct EntityChangeBlockPreEvent {
    pub player: Option < u128 >,
    pub entity: Option < u32 >,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    pub from: BlockState,
    pub to: BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_constructing`

A new entity is being made (NeoForge's `EntityEvent.EntityConstructing`, vanilla's
`Entity.<init>`): `kind` is its type (`minecraft:zombie`, `minecraft:player` for a
player) and `holder` holds its attachments. Set attachments here and the entity starts
with them: this runs before any mod reads them, and an entity read from disk or from a
summon's NBT reads its saved attachments over what you set. The entity may not be in
the level yet, so read nothing else of it. Nothing can be cancelled.

Told once per entity on each side that makes it, as vanilla's server and client each
construct their own: on the server (single player's included) for a spawned, summoned,
bred or loaded entity and for a guest's player when it joins and when it respawns; on
a client for each entity and player its server adds to its view, and for its own
player at login and at each respawn, a dimension change's included (vanilla makes a
new `LocalPlayer` there). A server player's constructor sees a fresh attachment map.
After this hook, a join reads saved entries over it before `player_load_from_file`,
and death or End credits respawn copies eligible entries over it before `player_clone`.
Constructor entries not replaced by the load or copy stay. An entity whose chunk
unloads and loads again is a new entity, told again, as in vanilla. An entity changing
dimension keeps its attachments and is not told again, where vanilla constructs the
copy it moves (`Entity.teleportCrossDimension`, then `restoreFrom`).
Side: both.

```rust
fn entity_constructing(&self, host: HostSide, event: &mut EntityConstructingEvent<'_>);

pub struct EntityConstructingEvent {
    pub holder: mod_api :: Holder,
    pub kind: & 'a str,
}
```

### `entity_drop_item`

A mob is about to drop `count` of `item` at `pos` (Bukkit's
`EntityDropItemEvent`).
Side: server.

```rust
fn entity_drop_item(&self, host: &mut dyn ServerHost, event: &mut EntityDropItemEvent<'_>);

pub struct EntityDropItemEvent {
    pub entity: u32,
    pub item: & 'a str,
    pub count: i32,
    pub pos: [f64 ; 3],
}
```

### `entity_enter_block`

A bee entered the hive at `pos` and was stored there.
Side: server.

```rust
fn entity_enter_block(&self, host: &mut dyn ServerHost, event: &mut EntityEnterBlockEvent<'_>);

pub struct EntityEnterBlockEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    pub block: & 'a str,
}
```

### `entity_enter_love_mode`

A mob entered love mode after player interaction. `player` is the
feeder when known.
Side: server.

```rust
fn entity_enter_love_mode(&self, host: &mut dyn ServerHost, event: &mut EntityEnterLoveModeEvent<'_>);

pub struct EntityEnterLoveModeEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub player: Option < u128 >,
}
```

### `entity_entering_section`

`entity` moved from the 16x16x16 section `old_section` into `new_section` (NeoForge's
`EntityEvent.EnteringSection`, vanilla's `EntitySectionStorage` callbacks on
`Entity.setPosRaw`). Both are section coordinates (`SectionPos`: each block coordinate
shifted right by 4), and `chunk_changed` is NeoForge's `didChunkChange`: the x or z
section differs, so the entity is in another chunk column. `host` is the side that saw
the move. Nothing can be cancelled: the entity is already in its new section.

Told on each side synchronously after the position write and section filing, once for
every section change, from the section the entity was in before that move: two moves told
apart are two events, and a move out and one back are two. The moves: an entity's own move in its tick (on the
server every kind in the level's lists, the fishing hooks and the dragon; on a client
each entity it shows, where its interpolation puts it), each move a server player sent,
a teleport (`/tp`, a mod's `teleport_to`), a piston or shulker push, and on a client
each packet that places an entity (its own player's teleport, a vehicle it drives). A
mob's teleport in its own tick (an enderman's, a pet's to its owner, a shulker's) is a
move of its own, before the walk that follows it, each one when it teleports twice; one
collision-resolved walk is one move. An entity joining a level, changing level, or a
player respawning starts in its section untold, as vanilla adds it to its section
without this event; one that moves before its first tick is told. A listener must defer
moving or removing the entity until the write completes, because the write is still in
progress while this hook runs.

Which Host a listener gets decides what it can read. A write told while the mob view is
borrowed (the write happened inside that mob's own tick) gets a position-only Host: the
crossing entity's position, and `entity_residency` answers `EntityResidency::Busy` for it
(its row is lent to the tick) and `Gone` for every other entity; a player move also
answers that player's ground flag and velocity before the move updates them, and
`local_player` on the client. Every other Host operation is refused with its typed
refusal while a view is borrowed. A write told with the owning Host (including a mob
write delivered after its row is restored) can read the resident entities. Crossings
queued while a listener runs, for example by a vehicle teleport, are told after that
callback returns, in the order they were filed, with the owning Host before the pass
resumes. Each keeps the placement of the move that filed it: a later move, or the entity's
removal, neither rewrites nor deletes it, and a read of that entity's position while it is
told answers that placement (the no-reentry rule rules out telling it at its own write).
Side: both.

```rust
fn entity_entering_section(&self, host: HostSide, event: &mut EntityEnteringSectionEvent);

pub struct EntityEnteringSectionEvent {
    pub entity: EntityRef,
    pub old_section: [i32 ; 3],
    pub new_section: [i32 ; 3],
    pub chunk_changed: bool,
}
```

### `entity_invulnerability_check`

Decide whether an entity is invulnerable to this specific damage source
(`Entity.isInvulnerableTo`). `original_invulnerability` is the vanilla
answer and `invulnerable` starts with that value. Listeners may change it
before the hit is applied. This fires once per player or mob hit that enters the invulnerability
predicate, including creative/PvP, death, fire-resistance, shield and
cooldown refusals. Nested player predicates and equipment continuations
reuse the same base decision; a new attempt asks again. Ghast and warden
overrides are observed too, including reflected fireballs and digging.
No amount is supplied: vanilla's predicate takes a source, not an amount.
Amount mutation remains on `living_incoming_damage`, before cooldown.
Zero-damage projectile collisions and player pearl teleport damage still
ask before the zero-damage refusal. Skull impact and its explosion are
separate attempts. Fireworks directly hurt their attached entity; their
splash query excludes spectators, not dead or unloaded residents.

Vanilla paths that do not enter the predicate do not synthesize a call:
poison at one health, spectator or team-filtered explosion targets, and
a sulfur cube's body-immune override. Dragon part/phase/source refusals
before `reallyHurt` likewise do not reach the living predicate. Creative
explosion, damaging-effect and starvation attempts do reach it. Falling
blocks exclude creative, spectator and dead targets in their query;
evoker fangs exclude dead targets, and pufferfish contact excludes dead
or spectator players before the damage call.
Armor stand, item, vehicle, experience orb, end crystal, item frame and
painting damage paths also fire this hook. Explicit queries ask it too:
`EntityRef::invulnerable_to_damage` and a mod goal's
`invulnerable_to_damage`, each with the vanilla answer as the original.
The supplied level is the one where the hit occurs, read only. Asked on
both sides: on a client, where it predicts the mount it rides; the
level says which side it is. The answer must stay a pure function of
the event, as replayed ticks ask again.
Side: both.

```rust
fn entity_invulnerability_check(&self, level: LevelSide, event: &mut EntityInvulnerabilityCheckEvent<'_>);

pub struct EntityInvulnerabilityCheckEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub original_invulnerability: bool,
    pub invulnerable: bool,
}
```

### `entity_join_level`

An entity joins the server level `dimension` (NeoForge's
`EntityJoinLevelEvent`): vanilla's `PersistentEntitySectionManager.addEntity`.
`loaded_from_disk` is true for an entity coming back from saved entity storage,
false for one added fresh (`addFreshEntity`: a drop, an orb, `/summon`,
an arrival through a portal). `subject` is the joining entity's own handle
(NeoForge's `getEntity`) and `kind` its type (`minecraft:item`). It is already in the
level's lists, but `Host::entity` finds it only in an accessible section: `subject`
reads it, and the listener may veto it, before it is admitted, even into a hidden
section; discovery through the host is unchanged. Set `canceled` to keep it out: it is taken
back out as if never added, and a `/summon` of it fails. Tells every
kind in the game's entity lists (items, orbs, mobs, boats, minecarts,
armor stands, primed TNT, falling blocks, projectiles, rockets,
tridents, end crystals, the dragon, cushions, paintings, item frames,
block/item/text displays, markers and interactions),
once each; check `kind`. A drop, an orb, a mob, a `/summon` and a chunk's
entities are told at once. Arrows and projectiles in the same spawn list
(including thrown potions and fireballs) are told at spawn with their owner
already set. Fresh falling blocks are also told at spawn, before
the next scheduled block tick or before `LevelRef::spawn_falling_block` returns. A natural fall's source block
replacement is not undone by a veto. Other spawns are batched in insertion
order between tick phases and a veto removes them before they tick again.
Inside a transaction (`Host::transaction`) opened
in the entity's own level the join is told at that transaction's root
commit, not at the spawn call (an entity spawned in another level, as by
a command run `in` it, is told at once): before the
commit the entity exists and `entity_constructing` has run, but no one
is told it joined, and a listener reads the entity when the commit
runs. An aborted transaction tells nothing, and the entity it spawned
is gone. A join cancelled at the commit leaves the spawn's handle
stale. Joins at one commit come in the order the entities were added,
before the removals the transaction asked for take effect. Join
notifications in the same level requested while a commit is announcing
its joins (from a direct spawn or a committed transaction in that level)
are delivered after that announcing batch, in request order.
Live fallback-store entities also notify: displays, markers, interactions,
and summoned or chunk-restored eyes of ender and explicit leash knots.
Gameplay-thrown eyes and naturally tied leash knots live in separate lists
and do not notify yet. Saved data kept for a missing mod is not an entity in the level
and does not notify. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_join_level(&self, host: &mut dyn ServerHost, event: &mut EntityJoinLevelEvent<'_>) -> Flow;

pub struct EntityJoinLevelEvent {
    pub dimension: & 'a str,
    pub kind: & 'a str,
    pub pos: [f64 ; 3],
    pub loaded_from_disk: bool,
    pub subject: EntityRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_leave_level`

An entity leaves a level `dimension` on either logical side (NeoForge's
`EntityLeaveLevelEvent`, vanilla's `EntityCallbacks.onTrackingEnd`):

- **Server (`HostSide::Server`)**: when an entity is removed for any reason (picked up,
  merged, despawned, burnt, blown up, killed, taken by a hopper or a mob, gone through a
  portal) or its chunk unloads, a level closing with nobody in it included. Not for the
  entities still loaded when the server stops, as in vanilla. Inside a transaction
  (`Host::transaction`) opened in the entity's own level an entity's removal takes effect,
  and this hook fires, at that transaction's root commit, not at the removal call (an
  entity in another level, as by a command run `in` it, leaves at once). An aborted
  transaction removes nothing and tells nothing. An entity the transaction spawned and
  removed is never told to join, so it never leaves.
- **Client (`HostSide::Client`)**: when the client level stops tracking an entity
  (`ClientboundRemoveEntitiesPacket` / `RemoveEntities`, or when the client level is
  replaced or closed on dimension change or disconnect), after the entity has been removed
  from the client level's lists.

`entity` is its ID and `kind` its type (`minecraft:item`, `minecraft:zombie`); it is no
longer in the level's lists. It only hears. Check `host` (`HostSide::Server` vs
`HostSide::Client`) and `kind`.
Side: both.

```rust
fn entity_leave_level(&self, host: HostSide, event: &mut EntityLeaveLevelEvent<'_>);

pub struct EntityLeaveLevelEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub kind: & 'a str,
}
```

### `entity_mob_griefing`

May `entity` change the world? (NeoForge's `EntityMobGriefingEvent`,
`EventHooks.canEntityGrief`.) `can_grief` starts as the `mob_griefing`
game rule; set it either way. Asked for a mob
explosion (`ExplosionInteraction.MOB`, for the creeper, wither, ghast
fireball or wither skull), a mob picking up items, an enderman taking
or placing a block, a sheep eating grass, a mob trampling
farmland or turtle eggs, a ravager breaking leaves or crops, a wither
breaking blocks or leaving a wither rose, a silverfish leaving or
entering stone, a snow golem's snow, a fox's berries, a rabbit's
carrots, a villager's farming, an evoker's sheep, a zombie trampling
eggs, an allay's pickup, and a mob's arrow or small fireball changing
a block (asked for its owner), a zombie breaking a door, the dragon
breaking blocks, a ravager breaking pitcher crops, a burning mob
melting powder snow, a weaving mob's cobwebs, and decorations and items
in explosions (asked for the exploding entity, and for the mob that
causes the blast). Asked often: answer fast. Server-side.
Side: server.

```rust
fn entity_mob_griefing(&self, host: &dyn Host, event: &mut EntityMobGriefingEvent);

pub struct EntityMobGriefingEvent {
    pub entity: EntityRef,
    pub can_grief: bool,
}
```

### `entity_mount`

An entity mounts or dismounts a vehicle (NeoForge's `EntityMountEvent`, posted from
`Entity.startRiding` and `removeVehicle`): `entity` of type `kind` (`minecraft:player`,
`minecraft:zombie`) in the server level `dimension`, getting on (`mounting`) or off the
`vehicle` of type `vehicle_kind` (`minecraft:oak_boat`, `minecraft:minecart`,
`minecraft:horse`, `minecraft:cushion`). Set `canceled` and it does not: a player stays
where they were, a mob does not board, a `/ride` fails, and a rider whose dismount is
canceled keeps riding. Players hear boarding and dismounts by input, `/ride`, hits,
bucking, teleport or spectator mode; mobs hear boarding and dismounts (jockeys,
ravager raiders, `/ride`, hits), including removal cleanup. The departing rider's own
dismount is asked first, then its direct passengers in passenger-list order. The
removed vehicle is no longer a valid handle or query result during these callbacks. A Mob's
canceled dismount keeps the relationship with a removed boat, cart or mob; each later
dismount asks again.
A resident Mob retries immediately before its next eligible entity tick:
its chunk must be entity-ticking and its tick must not have been canceled.
A server player retries on its next vehicle tick. Either can be later in the
same world tick. A rejected, nonresident passenger does not autonomously
tick or retry. A mob riding a player is compulsorily ejected on save, logout,
death or dimension change: the dismount notifies this hook, but cancellation
cannot keep the mob aboard. Loading a save does not notify. A mob that boards a boat
by touching it is checked again after the hook returns without canceling: the boat
is found again by id (gone: the contact pass for that boat ends), its passengers are
counted again, and the mob must still exist, not be removed and not already ride;
a full boat or an unfit mob skips that mob. A player who sits on a cushion has the cushion
found again by id after the board and dismount checks: gone, the click is spent and
the player is not seated. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_mount(&self, host: &mut dyn ServerHost, event: &mut EntityMountEvent<'_>) -> Flow;

pub struct EntityMountEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub kind: & 'a str,
    pub vehicle: u32,
    pub vehicle_kind: & 'a str,
    pub mounting: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_move`

Movement phase 3 (Move, `Entity.move`): one physical `Entity.move`
invocation (#2414, design #2308, the maintainer ruling of the same issue).
The entity `entity` of `kind` (`minecraft:zombie`) is about to move by
`delta` (blocks this tick) for `cause`'s sake - itself, the player behind
a position packet, a piston, a shulker box lid, a shulker mob's opening
lid, or a moving collider carrying or shoving the body. It fires before
the move's own handling, no-physics and the stuck multiplier included, in
the one gate every kind's physics resolves through, so a forgotten
family cannot move around it. Change `delta` to replace the movement
(still through every ordinary restriction) or set `event.cancelled` or
return `Flow::Cancel` to skip it: no position, velocity, collision-flag or
fall change, and no displacement notice. Replacement components must be
finite; there is no additional per-axis limit. A non-finite replacement
rejects that listener's delta and veto together and logs the mod and
field. An unchanged game delta is not revalidated. An earlier accepted
veto cannot be cleared. If a listener panics or incurs a phase refusal,
its edits and cancel flag are discarded; earlier results stand and later
eligible listeners still run. Only a panic disables this mod's callback
for the session. It takes no Host - the maintainer ruling, like the
enderman's teleport: the listener only decides the delta, and its
`context` is the loop `context` of the side that ticks the body.

Fires on every side that simulates the body (vanilla
`Entity.canSimulateMovement`), and also for piston, shulker and other
non-`SelfMovement` pushes (`MoverType.isServerAndClientSimulated`) on
bodies the client only observes. A listener is a pure function of its
inputs and what both sides know that tick; `context.side()` tells the
sides apart. The server keeps vanilla's movement checks and its position
wins. A `side = "server"` mod's listener is not called for a body a
client controls (a player, or a vehicle a player is driving) and runs
normally for every other body. Beyond NeoForge: there is no counterpart.

Since version 2: `MoveCause::Carried`, a moving collider carrying a body that stands on it
once a tick (`EntityRef::set_collider`), is a new cause under the same signature, so a
listener written for version 1 hears moves it never heard. `MoveCause` is
`#[non_exhaustive]`: match it with a wildcard arm.

Version 3 isolates each listener's proposals and veto; an accepted veto is sticky.

Version 4 allows every finite replacement delta without a per-axis limit.

Version 5: `MoveCause::Carried` also covers a translating or turning collider shoving a
body in its path, not just carrying one standing on it.

Version 6: fires on both sides (`side = "both"`) wherever a side simulates
the body or applies a non-`SelfMovement` push; a `side = "server"` mod's
listener is skipped for a body a client controls (a player or a vehicle a
player is driving).
Side: both.

Return `Flow::Cancel` to propose setting `canceled`. Once accepted, a cancellation cannot be
cleared; only mods registered with `#[listener(receive_cancelled)]` still run.

```rust
fn entity_move(&self, context: &dyn LoopContext, event: &mut EntityMoveEvent<'_>) -> Flow;

pub struct EntityMoveEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub cause: MoveCause,
    pub delta: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// An accepted cancellation cannot be cleared.
    pub cancelled: bool,
}
```

### `entity_place`

`BlockEvent.EntityPlaceEvent` (and `EntityMultiPlaceEvent`, which extends it): `placer` places `state` at `pos` against `placed_against`. For `BlockItem.place` and mob placement (an enderman's carried block or a snow golem's trail), the hook fires before the block write and before an item stack shrinks; `None` is reserved for a placement with no entity. `placement` is `Single`, or `Multi` with every block the placement writes (a bed's foot and head, a door's halves, a tall plant), where `state` and `pos` stay the primary block (the foot, the lower half). For players, `placed_against` is the state adjacent to the primary placement position opposite the clicked face, including when the clicked block is replaceable. For mobs it is the state below the placement. `PlayerRef::place_block` also fires this hook before commit: `placer` is that player, `placed_against` uses the supplied face, and the level already holds the tentative states and block entities, including every cell written by `Block.setPlacedBy`. Its `Multi` lists each written cell's staged state. Cancel stops the placement: no block is committed, the stack is kept and an enderman keeps carrying its block. Server-side. Diverges from upstream: replaces the listen-only `place_block`; a mod that stopped placements by claiming `native_use_on` cancels here.
A failed listener's journaled writes are discarded; a panic does not veto the placement or stop later listeners.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_place(&self, host: &mut dyn ServerHost, event: &mut EntityPlaceEvent) -> Flow;

pub struct EntityPlaceEvent {
    pub placer: Option < EntityRef >,
    pub pos: BlockPos,
    pub state: BlockState,
    pub placed_against: BlockState,
    pub placement: Placement,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_portal`

A server entity finished its portal wait and is beginning to leave
`dimension` through `pos`. The destination follows the portal rules.
Side: server.

```rust
fn entity_portal(&self, host: &mut dyn ServerHost, event: &mut EntityPortalEvent<'_>);

pub struct EntityPortalEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub pos: [i32 ; 3],
}
```

### `entity_pose_change`

A guest player's synchronized pose changed from `from` to `to`.
Side: server.

```rust
fn entity_pose_change(&self, host: &mut dyn ServerHost, event: &mut EntityPoseChangeEvent<'_>);

pub struct EntityPoseChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: & 'a str,
    pub to: & 'a str,
}
```

### `entity_size`

An entity's dimensions are being resolved for `pose` (NeoForge's `EntityEvent.Size`,
fired from vanilla's `Entity.refreshDimensions` and from the entity's constructor): it is
new, its pose changed to `pose`, it grew up, its `minecraft:scale` changed, or another value
its vanilla size follows changed; or as a player's pre-motion candidate (version 2, below).
`size` (width, height and eye height, in blocks) starts as vanilla's new size and
`old_size` is the size it had. Change `size` and the entity's box and eyes take it; later
mods see earlier mods' edits. The answer holds while the entity keeps that pose and
vanilla size; the next change asks again, starting from vanilla's. Changing the width or
height leaves the eye height as it is: set it too. Zero-size answers are valid. An answer
is ignored if any component is non-finite, negative or greater than 32 blocks. This bounds
collision and pathfinding work while allowing sizes larger than naturally occurring
vanilla entities. `host` reads the side that asks; the entity may be new, so read only
what you need of it. A client's constructor callback can read the type with
`EntityRef::kind` before the entity joins the level.

Every entity asks, of every kind, on whichever side runs that refresh: the server for its
own entities, and a client for its copies of the server's: when one is added, when the
server sends a new pose (even one with the same size), and when `minecraft:scale` or
another synched value the server sends changes its vanilla size (vanilla's
`Entity.onSyncedDataUpdated`). Each side asks for its own copy and
keeps its own answer: answer from the event, the same way on both, so that the server's
box and the client's agree. On the server, a mob is asked before and after its tick, and
every other entity (an item, a minecart, a boat, a projectile, an armor stand, TNT, a
falling block, an orb, a rocket, a trident, a display, a marker, an interaction, an end
crystal...) at the same points, standing, the first time from its constructor; its box
(collisions, block contacts, picking) takes the answer. A player is asked in two steps:
before the player's motion, for the candidate poses its fit tests use (on a client for
its own player, and once a tick for each LAN guest's player),
and after the motion, for the current pose's change (a client's own player after its
tick). A size changed within a tick takes the answer at the next of those. Not
cancellable.

Version 2: the player's standing, crouching and swimming pose fit tests also use
this answer, resolved before motion with live scale; an unchanged current-pose
answer is reused, while other candidates are asked once per player tick.
Selection and application share the answer, including cloned motion snapshots.
A scale change during movement, or a replay with a different vanilla-size key,
uses vanilla for that fit decision until the next pre-motion resolution.
Uncached fall-flying, sleeping and spin-attack candidates keep vanilla's box.
Candidate resolution dispatches 2–3 times per player tick with subscribers, never without.

Version 3: a client's copies of other entities ask too, and their box, picking and hitbox
outline take the answer; version 2 kept vanilla's size for them. Every kind of entity
asks, not only mobs and players.
Side: both.

Every mod gets `event.size` in order and may add, change or remove size.

```rust
fn entity_size(&self, host: &dyn Host, event: &mut EntitySizeEvent<'_>);

pub struct EntitySizeEvent {
    pub entity: EntityRef,
    pub pose: mod_api :: Pose,
    pub old_size: [f32 ; 3],
    pub size: & 'a mut [f32 ; 3],
}
```

### `entity_struck_by_lightning`

A lightning bolt is about to hit `entity` (NeoForge's
`EntityStruckByLightningEvent`, before `Entity.thunderHit`): once per
bolt strike for each entity whose box meets the strike box (3 blocks
around, 9 up), players included. `bolt` is the lightning bolt. Set
`cancel` to spare the entity: no fire or damage, and no conversion
(pig, villager, mooshroom, creeper, copper golem). It still counts
as struck for Channeling's advancement. Not asked for a visual-only
bolt, which hits nothing. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_struck_by_lightning(&self, host: &mut dyn ServerHost, event: &mut EntityStruckByLightningEvent) -> Flow;

pub struct EntityStruckByLightningEvent {
    pub entity: EntityRef,
    pub bolt: EntityRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_tame`

A mob became tamed after its owner and persistent state were set.
Side: server.

```rust
fn entity_tame(&self, host: &mut dyn ServerHost, event: &mut EntityTameEvent<'_>);

pub struct EntityTameEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub owner: Option < u128 >,
}
```

### `entity_teleport`

A server entity was moved by a same-level teleport command, after its
position changed. `entity` is its network id; `from` and `to` are
coordinates in `dimension`. This hook reports command teleports that
use Sunrise's same-level target path; it does not change vanilla's
movement.
Side: server.

```rust
fn entity_teleport(&self, host: &mut dyn ServerHost, event: &mut EntityTeleportEvent<'_>);

pub struct EntityTeleportEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub from: [f64 ; 3],
    pub to: [f64 ; 3],
}
```

### `entity_tick_post`

The entity `entity` of type `kind` ticked in the level `dimension` (NeoForge's
`EntityTickEvent.Post`): one `entity_tick_pre` was told and did not cancel, including one
that died or was removed in its tick. Every observed entity is bracketed individually right
after its own tick. Told where `entity_tick_pre` is, on the server and on a client (`host`
says which side). Version 4 fires whenever a mod subscribes to `entity_tick_post` directly
(removing the `entity_tick_listened` opt-in poll hook, the `entity_tick_each` /
`entity_tick_each_entity` registrar flags, and family batching) and carries one entity
(`entity`, `kind`). Version 5 adds the server's frames, paintings, armor stands and thrown
tridents.
Side: both.

```rust
fn entity_tick_post(&self, host: HostSide, event: &mut EntityTickPostEvent<'_>);

pub struct EntityTickPostEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub kind: & 'a str,
}
```

### `entity_tick_pre`

The entity `entity` of type `kind` (`minecraft:zombie`, `minecraft:item`) is about to tick
in the level `dimension` (NeoForge's `EntityTickEvent.Pre`, posted right before each
entity's tick in `tickNonPassenger`).
Told on the server for the mobs, players, item entities, minecarts, boats, item and glow
item frames, paintings, armor stands, thrown tridents, general entity
rows and projectiles that tick in an entity-ticking chunk, and the entities the server
keeps without simulating them (displays, markers, interactions), whose tick is only told
(not a player's own boat or cart, which ticks with the player); and on a client for the
mobs, other players, projectiles, tridents and displays it ticks; `host` says which side.
Every observed entity is bracketed individually (`Pre(A)`, tick `A`, `Post(A)`, `Pre(B)`,
...), matching NeoForge's `EntityTickEvent.Pre` / `.Post` timing. On the server, player
Pre runs before the observed parts of `ServerPlayer.tick`, not the connection body's
`player_tick_pre`. The local client player is not yet observed here.
Return [`Flow::Cancel`] to skip this entity's observed tick work and suppress its Post.
Removing a general entity during its own Pre skips its tick and Post and dismounts its
passengers unless dismount is vetoed. An eligible former passenger can still tick as a
root in this pass if it has not ticked and its join-order slot is still ahead. An
already-passed slot is not revisited.
Version 4 fires whenever a mod subscribes to `entity_tick_pre` directly (removing the
`entity_tick_listened` opt-in poll hook, the `entity_tick_each` / `entity_tick_each_entity`
registrar flags, and family batching) and carries one entity (`entity`, `kind`) returning
[`Flow`]. Version 5 adds the server's item and glow item frames, paintings, armor stands
and thrown tridents.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_tick_pre(&self, host: HostSide, event: &mut EntityTickPreEvent<'_>) -> Flow;

pub struct EntityTickPreEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub kind: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_toggle_glide`

A guest's fall flying state changed on the server. The change has
already been applied.
Side: server.

```rust
fn entity_toggle_glide(&self, host: &mut dyn ServerHost, event: &mut EntityToggleGlideEvent<'_>);

pub struct EntityToggleGlideEvent {
    pub player: u128,
    pub name: & 'a str,
    pub gliding: bool,
}
```

### `entity_travel_to_dimension`

`entity` is about to travel to the level `dimension` (NeoForge's
`EntityTravelToDimensionEvent`), before anything of it moves: the
entity is still where it is, in its own level. `cause` is why:
`nether_portal`, `end_portal` or `end_gateway` for a portal, or
`teleport` for a teleport that changes level (`/tp` and `/teleport`,
a spectator's teleport to a player in another level). Set `cancel` to
keep it where it is: a portal's wait is forgotten, a teleport is
dropped and `/tp` still reports success. An End gateway leads to
the level the entity is already in, so its `dimension` is the entity's
own.

Asked for server players, and for the other entities that cross a
portal or a command's teleport: items, mobs, boats, minecarts, arrows
and other projectiles, experience orbs, primed TNT, tridents,
fireworks and falling blocks. A vehicle and its passengers are asked
recursively. A refused passenger stays in the source level, dismounted,
with its own passengers; it does not veto the vehicle's travel. An entity
discarded during a callback never travels. A falling block is held out of the level while it
ticks, so its handle reads nothing yet. A respawn (including the
return after the End credits) and a world's join are not travel.
Later End portal exits are ordinary `end_portal` travel. For a player, `dimension`
is the level of the resolved destination, including the world spawn when the
saved respawn block is missing. The player still ticks in the source level while
the destination is being resolved. A veto stops the transition, not those ticks.
Server-side. Diverges
from upstream: replaces `player_portal`, which covered only server
players through portals.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_travel_to_dimension(&self, host: &mut dyn ServerHost, event: &mut EntityTravelToDimensionEvent<'_>) -> Flow;

pub struct EntityTravelToDimensionEvent {
    pub entity: EntityRef,
    pub dimension: & 'a str,
    pub cause: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `entity_unleash`

A leashed mob's leash was removed, before any lead drop is handled
(Bukkit's `EntityUnleashEvent`).
Side: server.

```rust
fn entity_unleash(&self, host: &mut dyn ServerHost, event: &mut EntityUnleashEvent<'_>);

pub struct EntityUnleashEvent {
    pub entity: u32,
    pub kind: & 'a str,
}
```

### `exp_bottle`

An experience bottle broke and its experience was awarded.
Side: server.

```rust
fn exp_bottle(&self, host: &mut dyn ServerHost, event: &mut ExpBottleEvent);

pub struct ExpBottleEvent {
    pub pos: [f64 ; 3],
    pub experience: u32,
}
```

### `experience_orb_can_merge`

Whether the experience orb `into` takes the orb `from` in (vanilla's
`ExperienceOrb.canMerge`): the same value, and ids a multiple of 40 apart. Asked
for each pair whose boxes meet, when an orb spawns (`tryMergeToExisting`: `from` is
0, the new orb isn't an entity yet, and only `from_value` is known) and every 20
ticks as an orb scans for neighbours (`scanForMerges`). `can_merge` holds vanilla's
answer; change it either way. A merged orb counts as `count` orbs of `into`'s
value, so forcing orbs of different values together drops points unless the mod
raises `into`'s value with `ExperienceOrbRef::set_value` in `experience_orb_merge`.
Server-side.
Side: server.

```rust
fn experience_orb_can_merge(&self, host: &mut dyn ServerHost, event: &mut ExperienceOrbCanMergeEvent<'_>);

pub struct ExperienceOrbCanMergeEvent {
    pub dimension: & 'a str,
    pub into: u32,
    pub from: u32,
    pub into_value: i32,
    pub from_value: i32,
    pub can_merge: bool,
}
```

### `experience_orb_merge`

The experience orb `into` (`into_value` points, `into_count` orbs) is about to
take `from` (`from_value` points, `from_count` orbs) in, after
`experience_orb_can_merge` said yes (`from` is 0 and `from_count` 1 for a new orb
that is spawning). Set `canceled` to stop it: both orbs stay, and a spawning orb
tries the next orb in reach, then spawns on its own. Left alone, `into` adds
`from`'s count, as vanilla does. A mod that narrows `into` via `host.entity(into)`
and `host.experience_orb(entity)` and writes its value or count with
`ExperienceOrbRef::set_value` / `set_count` here makes that write the merged orb:
`from` is taken in without adding its count, so `into_value = 11, into_count = 1`
pays 11 once. The merge is refused, and `into` put back as it was (value, count
and age), when `from` has changed or left reach by the time the merge applies. A
merge whose count would pass `i32::MAX` (`ExtraCodecs.POSITIVE_INT`) is refused
the same way. A write the listener made to `from` itself is not undone.
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn experience_orb_merge(&self, host: &mut dyn ServerHost, event: &mut ExperienceOrbMergeEvent<'_>) -> Flow;

pub struct ExperienceOrbMergeEvent {
    pub dimension: & 'a str,
    pub into: u32,
    pub from: u32,
    pub into_value: i32,
    pub into_count: u32,
    pub from_value: i32,
    pub from_count: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `explosion_detonate`

An explosion at `center` in `dimension` (`minecraft:overworld`) is
about to break `blocks` and reach `entities`: `ServerExplosion.explode`
with its `toBlow`, before any block or entity is hit. Listeners may
remove positions to spare them (they keep their block and get no fire),
add positions, or reorder the list (`ExplosionEvent.Detonate`). `entities`
is `getEntities(source, box)`: every entity in the box the centre
± (2 × radius + 1), in walk order, without the exploding source, those
that will ignore the blast included — the entity-list walk, then the
item frames, paintings, cushions and end crystals it misses. Take one
out and it is neither hurt nor pushed, and `explosion_knockback` is
not asked for it; one a mod adds is walked as any other, and the list
the listeners leave controls membership, subject to the usual distance,
exposure and per-kind immunity checks. Order controls the ordinary-storage
walk only, not global effect order: crystals/dragon and players run in
separate earlier passes, and decorations run last in storage order.
Block positions are shuffled before destruction, so their list order is
not destruction order either. Server-side.
Side: server.

Every mod gets `event.blocks` in order and may add, change or remove blocks.

```rust
fn explosion_detonate(&self, host: &mut dyn ServerHost, event: &mut ExplosionDetonateEvent<'_>);

pub struct ExplosionDetonateEvent {
    pub dimension: & 'a str,
    pub center: [f64 ; 3],
    pub entities: & 'a mut Vec < EntityRef >,
    pub blocks: & 'a mut Vec < [i32 ; 3] >,
}
```

### `explosion_knockback`

An explosion at `center` in `dimension`, about to break `blocks`, pushes
`entity` (None for a player, whom `host.players().acting_player()` names):
`ServerExplosion.hurtEntities`, after the knockback is calculated. Change `knockback_velocity` to change
what is added to the entity's velocity; a player's client is sent the
same. Wind bursts too, except dragons and end crystals. End crystals
are also omitted from ordinary blasts: Sunrise removes them without a
velocity to change. Server-side.
Side: server.

Every mod gets `event.knockback_velocity` in order and may add, change or remove knockback_velocity.

```rust
fn explosion_knockback(&self, host: &mut dyn ServerHost, event: &mut ExplosionKnockbackEvent<'_>);

pub struct ExplosionKnockbackEvent {
    pub dimension: & 'a str,
    pub center: [f64 ; 3],
    pub blocks: & 'a [[i32 ; 3]],
    pub entity: Option < u32 >,
    pub knockback_velocity: & 'a mut [f64 ; 3],
}
```

### `explosion_prime`

A server explosion is about to begin at `center`, with `radius` (Bukkit's
`ExplosionPrimeEvent`). This is listen-only: the explosion proceeds as
usual. Server-side, including the single-player server.
Side: server.

```rust
fn explosion_prime(&self, host: &mut dyn ServerHost, event: &mut ExplosionPrimeEvent);

pub struct ExplosionPrimeEvent {
    pub center: [f64 ; 3],
    pub radius: f32,
}
```

### `explosion_start`

A server explosion is about to happen (`ExplosionEvent.Start`, in
`ServerLevel.explode` before `ServerExplosion.explode`): every one,
TNT, creepers, beds and anchors, fireballs, withers, end crystals and
wind bursts. Set `cancel` and nothing of it happens: no blocks, no
damage or knockback, no sound, particles or game event. Before
`explosion_prime`, which a cancel skips. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn explosion_start(&self, host: &mut dyn ServerHost, event: &mut ExplosionStartEvent<'_>) -> Flow;

pub struct ExplosionStartEvent {
    pub explosion: & 'a ExplosionStart < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `finalize_spawn`

NeoForge's `FinalizeSpawnEvent`: the unspawned mob of type `kind` is at `pos`. Where vanilla calls `Mob.finalizeSpawn` (equipment, attributes, variants and class setup), this event precedes it. Monster spawner blocks, spawner minecarts and trial spawners also post this event for configured NBT; they lend the loaded mob and still skip vanilla finalization for those attempts. `spawner` is `Spawner::Block` for a monster spawner block (`SpawnerBlockEntity`), `Spawner::Trial` for a trial spawner block (`TrialSpawnerBlockEntity`), `Spawner::Minecart` for a spawner minecart (`MinecartSpawner`), or `None` otherwise (`FinalizeSpawnEvent.getSpawner`). A minecart handle reads the current cart state through the supplied read-only host. `difficulty` is the local difficulty finalization reads: change it to change what the mob gets. There are two cancels. Return `Flow::Cancel` to skip finalization: no finalizeSpawn runs, and the mob still spawns, without vanilla finalization (configured data and the spawner’s separate equipment table are not finalization). Set `spawn_cancelled` to stop the spawn: no mob is added; on spawners, vanilla finalization (when unconfigured and not skipped with `Flow::Cancel`), trial persistence and any configured equipment table roll still run before `spawn_cancelled` vetoes admission (matching NeoForge's `EventHooks.finalizeMobSpawnSpawner`, `BaseSpawner.serverTick`, `TrialSpawner.spawnMob` and `NeoForgeEventHandler.builtinMobSpawnBlocker`), while outside spawners finalization does not run. It draws nothing itself; skipped finalization skips its draws, and with no listener or an untouched event the draws are vanilla's. Outside spawners, fired only where vanilla 26.3 calls `finalizeSpawn` on a mob the game makes, with vanilla's `reason` at that call: natural spawning, chunk generation's animals, spawners, trial spawners, patrols, raids and sieges, zombie reinforcements, a cat spawner's cat, phantoms, jockeys, `/summon` and `/raid`, spawn eggs and dispensers, the nether portal's piglin (`Structure`), a skeleton trap's horse and riders, an evoker's vexes and wandering traders. A conversion fires with `Conversion`, and a cancel there leaves the converted mob as it is. Not fired where vanilla creates the mob without `finalizeSpawn`: breeding and a baby from a spawn egg, an infested block's or effect's silverfish, a thrown egg's chick, a thrown pearl's endermite, a hatching egg's turtle, sniffer or tadpole, a copper golem built from blocks, a slime from the oozing effect and a lightning trap's horse. Nor for entities loaded from disk or structure mobs placed by world generation. `mob` is a scoped [`UnspawnedMobEditor`] borrowing the mob itself, not yet in a level: read it directly (`event.mob.kind()`, `event.mob.equipment(slot)`, `event.mob.attribute_base(id)`) and change it directly (`event.mob.set_equipment(slot, item)`, `event.mob.set_attribute_base(id, base)`, tags and the custom name) without passing `host`. The loan lasts only for this hook call; the ender dragon (kept apart from mobs) answers its `kind` and `position` and `Unsupported` for the rest. Listeners run before finalization: finalization's own rolls (equipment, attribute bonuses, variants) still run after them and overwrite what a listener put in the same slot or attribute; `Flow::Cancel` keeps every edit, since no finalization follows. A mob finalization itself makes (a chicken jockey's chicken, a zombie horse's rider) gets its own stack loan. `group` is the pack's spawn group data (`SpawnGroupData`, `SpawnGroup`): what the listener leaves there is what finalization reads for this mob. Chunk generation threads it through the pack; live spawning does not yet thread group data through its packs. The host is the read-only one, and `event.mob` changes nothing but this mob: listeners run on replayed ticks, so they must be pure functions of their inputs and edit only `mob` and `group`. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn finalize_spawn(&self, host: &dyn Host, event: &mut FinalizeSpawnEvent<'_>) -> Flow;

pub struct FinalizeSpawnEvent {
    pub dimension: & 'a str,
    pub kind: & 'a str,
    pub reason: SpawnReason,
    pub pos: [f64 ; 3],
    pub spawner: Option < Spawner >,
    pub difficulty: & 'a mut Difficulty,
    pub spawn_cancelled: bool,
    pub mob: UnspawnedMobEditor < 'a >,
    pub group: & 'a mut Option < SpawnGroup >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `firework_explode`

A firework rocket completed its explosion effects.
Side: server.

```rust
fn firework_explode(&self, host: &mut dyn ServerHost, event: &mut FireworkExplodeEvent);

pub struct FireworkExplodeEvent {
    pub entity: u32,
    pub pos: [f64 ; 3],
    pub bursts: usize,
}
```

### `gaze_disguise`

Whether what `player` wears on their head disguises their gaze from
`observer` (NeoForge's `IItemExtension.isGazeDisguise`, vanilla's
`LivingEntity.PLAYER_NOT_WEARING_DISGUISE_ITEM`). `disguised` comes in
as vanilla's answer: true when the head item is in
`#minecraft:gaze_disguise_equipment`, as a carved pumpkin is. Set it
true and the gaze doesn't count; set it false and it counts even under
a carved pumpkin. Asked by an enderman each time its goals check a
stare (`Enderman.isBeingStaredBy`, before the look is measured and
before `enderman_anger`), and by an awake creaking each time it checks
whether it is looked at (`Creaking.checkCanMove`; a dormant creaking
wakes whatever the player wears, so it doesn't ask). Read the worn
stack with `host.living(player.entity())` and `with_equipment`.
Server-side: the mob AI asks through `MobWorld::mob_hooks`, set only on
an authoritative server while a mod listens, so with no listener the
check is the tag test alone.
Side: server.

```rust
fn gaze_disguise(&self, host: &dyn Host, event: &mut GazeDisguiseEvent);

pub struct GazeDisguiseEvent {
    pub observer: EntityRef,
    pub player: PlayerRef,
    pub disguised: bool,
}
```

### `item_expire`

A dropped item reaches its lifespan on the server (`ItemEntity.tick`,
NeoForge's `EventHooks.onItemExpire` / `ItemExpireEvent`), before
removal. Every mod may set or add to `extra_life`, in ticks, which
starts at zero, and may query or mutate the live item entity through
`event.item` (including lending its stack with
`event.item.with_stack(host, ...)` and reading entity state via
`event.item.entity()`). This is an expiry attempt, not a removal notice:
it runs even when a listener extends the item's life. The item's
`lifespan` (default 6000) gets `extra_life` by signed 32-bit wrapping
addition, then is clamped to `0..=32766` (`Short.MAX_VALUE - 1`)
without rewinding `age`. If `age >= lifespan`, the item is discarded
and `entity_leave_level` fires before the next drop ticks; otherwise
this hook fires again at the updated lifespan. Extensions through this
event cannot exceed a total lifespan of 32766 ticks; use unlimited or
extended lifetime (`ItemDrop::UNLIMITED_LIFETIME`) for longer lifetimes.
Side: server.

```rust
fn item_expire(&self, host: &mut dyn ServerHost, event: &mut ItemExpireEvent);

pub struct ItemExpireEvent {
    pub item: ItemEntityRef,
    pub extra_life: i32,
}
```

### `item_spawn`

A dropped item entity was successfully added to the server level.
Side: server.

```rust
fn item_spawn(&self, host: &mut dyn ServerHost, event: &mut ItemSpawnEvent<'_>);

pub struct ItemSpawnEvent {
    pub entity: u32,
    pub item: & 'a str,
    pub count: i32,
    pub pos: [f64 ; 3],
}
```

### `lightning_strike`

A server lightning bolt is about to be created. `cause` is `weather`,
`trident`, `command` or `mod` (a native mod's `strike_lightning`); `player` is the responsible player when known.
A bolt a monster spawner makes from its spawn data does not fire it.
Set `cancel` to prevent the bolt and its effects.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn lightning_strike(&self, host: &mut dyn ServerHost, event: &mut LightningStrikeEvent<'_>) -> Flow;

pub struct LightningStrikeEvent {
    pub player: Option < u128 >,
    pub pos: [i32 ; 3],
    pub cause: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `mob_despawn`

NeoForge's `MobDespawnEvent`: the mob `mob` (of type `kind`, at `pos`) is about to run `Mob.checkDespawn`, which fires once per tick for every mob on the entity tick list (its chunk is entity-ticking, which player tickets give across the whole view distance), persistent ones and peaceful-mode ones included. A listed mob beyond the simulation distance is checked without being ticked; a mob in a loaded chunk that is not entity-ticking is neither checked nor told. The hook is told while the game has lent its mob list to the tick, so `mob` resolves through the tick's own read view (#795): the ticking mob itself, and the other present mobs in its tick snapshot, are readable through the host. The ticking mob is read directly; an already-ticked peer exposes its post-turn state and a not-yet-ticked peer its pre-turn state. A mob spawned during the pass does not resolve in this scoped view until the next pass. Removed mobs do not resolve; a dead-but-present mob is not a removed mob. This is the scoped read-host first step for #795, not an in-place ownership redesign. `kind` and `pos` stay as plain data for listeners that only need them. Set `result`: `Allow` discards the mob now, `Deny` keeps it this tick, and `Default` (the starting value) leaves vanilla's rules to decide. Anything but `Default` skips vanilla's checks, including the `nextInt(800)` draw of the idle-despawn roll, so the hook fires before that draw: a mob a mod denies does not consume it. A listener is a pure function of its inputs, because the hook fires on replayed ticks. The wither and the ender dragon override `checkDespawn` without `super`, so the event is not fired for them. Server-side. Tick-time effect: one `listened` branch per mob per tick with no listeners.
Side: server.

```rust
fn mob_despawn(&self, host: &dyn Host, event: &mut MobDespawnEvent<'_>);

pub struct MobDespawnEvent {
    pub dimension: & 'a str,
    pub mob: MobRef,
    pub kind: & 'a str,
    pub pos: [f64 ; 3],
    pub result: & 'a mut Despawn,
}
```

### `mob_spawn_placement_check`

NeoForge's `MobSpawnEvent.SpawnPlacementCheck`: may the entity type `kind`
spawn at `pos` in `level` for `reason`? This server hook runs after
`SpawnPlacements.checkSpawnRules` evaluates the type's spawn predicate.
`default_result` is the effective predicate result, including predicates composed
or replaced through `Registrar::register_spawn_placement`. It can differ from
vanilla even for a vanilla entity type. `result` starts as `Default`, which keeps
that answer. Set `Succeed` or `Fail` to override it for this check. The predicates
have already drawn from `event.random`, the caller's stream (NeoForge's
`SpawnPlacementCheck.getRandom()`). Each listener borrows that same stream;
replacing its local reference cannot redirect later listeners. Draws advance
the stream even if the result stays `Default` or the spawn is later refused.

It runs at `SpawnPlacements.checkSpawnRules`: natural spawning, chunk-generation
packs, zombie reinforcements, spawners and trial spawners, and a mod's
`LevelRef::check_spawn_rules`. That query calls the hook after each light attempt's
predicate, unless it refuses the type in Peaceful before either callback. The query's
predicate sees the overridden sky and block light, including sky light used for sky
visibility, so `default_result` reflects that view. The hook's `level` still reads
the real level. All attempts share one copy of the level random, never written back.
A listener asking `check_spawn_rules` during that query or while the engine holds the
level random out of the level gets `Unavailable`. Spawners check the resolved
entity type before creation, including non-mobs. Patrols and village sieges call their
vanilla predicates directly, bypassing both registration and this hook. Ordinary spawners
with custom spawn rules skip it; trial spawners check their custom rules afterward.
`/summon` and spawn eggs do not check placements.
`level` (also named by `dimension`) is the level the entity would spawn in. Like NeoForge's
`SpawnPlacementCheck`, this hook carries no spawner identity — inspect `reason` instead.
The hook lends a read-only host. Listeners should be pure functions of their inputs
because the checks run again on replayed ticks.

Beyond NeoForge: one `SpawnCheck` answers this hook and `mob_spawn_position_check`;
NeoForge gives them separate enums with the same three constants.
Side: server.

```rust
fn mob_spawn_placement_check(&self, host: &dyn Host, event: &mut MobSpawnPlacementCheckEvent<'_>);

pub struct MobSpawnPlacementCheckEvent {
    pub dimension: & 'a str,
    pub kind: & 'a str,
    pub reason: SpawnReason,
    pub pos: BlockPos,
    pub default_result: bool,
    pub level: LevelRef,
    pub random: & 'a mut dyn RandomSource,
    pub result: & 'a mut SpawnCheck,
}
```

### `mob_spawn_position_check`

NeoForge's `MobSpawnEvent.PositionCheck`: may this mob stand at `pos` in `level`?
`Default` runs its own spawn rules and obstruction check. `Succeed` and `Fail`
answer instead, skipping those checks. An ordinary spawner with custom rules
checks only obstruction on `Default`. Natural mobs, chunk-generation packs and
`BaseSpawner` ticks (monster spawner blocks and spawner minecarts) fire this hook;
trial spawners check obstruction directly. `spawner` is `Spawner::Block` for a
monster spawner block, `Spawner::Minecart` for a spawner minecart, and `None`
otherwise. `mob` is a scoped read-only [`UnspawnedMobView`] of the actual new or
loaded candidate. A refusal drops it. Otherwise the same body goes to finalization
and admission. Creating it does not draw from the level's random. Server-side.
Side: server.

```rust
fn mob_spawn_position_check(&self, host: &dyn Host, event: &mut MobSpawnPositionCheckEvent<'_>);

pub struct MobSpawnPositionCheckEvent {
    pub dimension: & 'a str,
    pub kind: & 'a str,
    pub reason: SpawnReason,
    pub pos: [f64 ; 3],
    pub level: LevelRef,
    pub spawner: Option < Spawner >,
    pub mob: UnspawnedMobView < 'a >,
    pub result: & 'a mut SpawnCheck,
}
```

### `mob_split`

A slime, magma cube or sulfur cube is dying and about to split into
smaller ones (NeoForge's `MobSplitEvent`, vanilla's
`AbstractCubeMob.remove`): `dimension` is the level it dies in (a
`PendingMobSpec` for a new child names it), `parent` its entity id (still resolvable
with `host.entity(parent)`), `kind` its type,
`size` its size and `child_size` the size of the children (half of
it). The children vanilla made (2 to 4 for a slime or magma cube, 2
for an unprimed sulfur cube, or 0 for a primed sulfur cube above size 1)
are already constructed, in order, and wait in an unbounded mutable list
lent as `children` (`MobSplitChildren<'_>`, matching NeoForge's
`MobSplitEvent.getChildren()`): inspect a child (`event.children.get(i)`),
edit one in place (`event.children.get_mut(i)`), construct a detached
[`UnspawnedMob`] (`event.children.construct(host, spec)?`) and add or swap it in
(`event.children.push(child)?`, `event.children.insert(i, child)?`,
`event.children.replace(i, child)?`), or remove children
(`event.children.remove(i)`, `event.children.clear()`). Each child is a
complete mob that has not joined the level. All original proposals have already
fired `entity_constructing`; removed and canceled proposals discard their unpublished
state but do not undo other Host writes. Any detached [`UnspawnedMob`] not left in the
list is cleanly discarded when dropped.
If a listener panics, the shared dispatcher restores its cancellation flag and
disables that listener for the session. Direct writes to children and their list
are not journaled, so edits made before the panic remain visible to later listeners.
Set `cancel` (or return `Flow::Cancel`, or leave the list empty) to
spawn no children: the construction draws stay spent and the parent still dies.
If accepted, children join once each in list order. The parent's removal effects
still run when it is removed, even if the split was canceled. Only for a parent above
size 1, once its children are made. With no listener nothing is allocated for the list.
On the server.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn mob_split(&self, host: &mut dyn ServerHost, event: &mut MobSplitEvent<'_>) -> Flow;

pub struct MobSplitEvent {
    pub dimension: & 'a str,
    pub parent: u32,
    pub kind: & 'a str,
    pub size: i32,
    pub child_size: i32,
    pub children: MobSplitChildren < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `potion_splash`

A thrown splash or lingering potion applied its hit effects.
Side: server.

```rust
fn potion_splash(&self, host: &mut dyn ServerHost, event: &mut PotionSplashEvent<'_>);

pub struct PotionSplashEvent {
    pub item: & 'a str,
    pub pos: [f64 ; 3],
}
```

### `projectile_impact`

A projectile hit something (NeoForge's `ProjectileImpactEvent`, posted
where vanilla's projectile has found what it meets, before the hit
acts): `projectile` (its entity id) of type `kind` (`minecraft:arrow`),
shot by `owner` (a mob's or a player's entity id, 0 for none) in the level
`dimension`. It hit the entity `entity` of type `entity_kind` (a player is
`minecraft:player`; a dragon's part is `minecraft:ender_dragon`), or, with
`entity` None, the block at `block` on its `face` (the face's normal,
`[0, 1, 0]` for the top), at the point `at`. Set `canceled` and the impact
does not happen: no damage, no knockback, no sound, no block reaction, the
arrow does not stick, a pearl does not teleport, a potion or a fireball
does not burst. Cancellation alone leaves the projectile alive. Resolve
the live owner with `host.entity(event.projectile)` and call `EntityRef::discard`
to consume it instead. Removal suppresses the hit even if the event is not
canceled. A decision invalidated by listener writes is not recomputed.
A flying bobber
skips hooking and redirection to the hit point, but its ordinary move
still stops against solid blocks. Water is not an impact. Bobbers notify
before vanilla's entity deflection and world-border bounce; rockets notify
after deflection and cancellation skips their impact explosion only.
Covers arrows, tridents, thrown items, fireballs, wither skulls, wind
charges, llama spit, shulker bullets, bobbers and rockets. Other families
skip breeze deflections and hits on wind charges. A dragon part or End crystal is told by the id of the
dragon or crystal. Server-side. Version 3 fires whenever a mod subscribes to
`projectile_impact` directly (the separate `hears_projectile_impacts` opt-in
poll hook is removed); version 2 added bobbers and rockets.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn projectile_impact(&self, host: &mut dyn ServerHost, event: &mut ProjectileImpactEvent<'_>) -> Flow;

pub struct ProjectileImpactEvent {
    pub dimension: & 'a str,
    pub projectile: u32,
    pub kind: & 'a str,
    pub owner: u32,
    pub entity: Option < u32 >,
    pub entity_kind: & 'a str,
    pub block: [i32 ; 3],
    pub face: [i32 ; 3],
    pub at: [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `raid_spawn_wave`

A raid wave has been spawned at `pos`; `wave` is its one-based wave
number and `raiders` counts the raiders, not the mobs they ride.
Side: server.

```rust
fn raid_spawn_wave(&self, host: &mut dyn ServerHost, event: &mut RaidSpawnWaveEvent);

pub struct RaidSpawnWaveEvent {
    pub raid: i32,
    pub pos: [i32 ; 3],
    pub wave: i32,
    pub raiders: usize,
}
```

### `raid_state_change`

A server raid at `pos` changed to `state` (`triggered`, `victory`,
`loss` or `stopped`). `raid` identifies its owning level, including a
parked level. A terminal raid already removed from storage cannot be read.
Side: server.

```rust
fn raid_state_change(&self, host: &mut dyn ServerHost, event: &mut RaidStateChangeEvent<'_>);

pub struct RaidStateChangeEvent {
    pub raid: mod_api :: RaidRef,
    pub pos: [i32 ; 3],
    pub state: & 'a str,
}
```

### `spawn_change`

The world's spawn point changed to `pos` in level `dimension`, facing `angle`.
Side: server.

```rust
fn spawn_change(&self, host: &mut dyn ServerHost, event: &mut SpawnChangeEvent<'_>);

pub struct SpawnChangeEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub angle: [f32 ; 2],
}
```

### `target_hit`

A projectile hit the target block at `pos`, which now has `strength`
output power. Server-side.
Side: server.

```rust
fn target_hit(&self, host: &mut dyn ServerHost, event: &mut TargetHitEvent<'_>);

pub struct TargetHitEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub strength: i32,
}
```

### `tnt_primed`

TNT at `pos` is about to be lit (primed): a flint and steel or a fire
charge on it, fire burning it, a redstone signal, an arrow, or a
dispenser's flint and steel or TNT item. `player` is the server player
whose click lit it, with their state swapped in (so `PlayerRef::tell`
answers them), None when no player is behind it (fire, redstone, an
arrow, a dispenser). Set `cancel` and it is not primed: a TNT block
stays where it is (one that fire or a signal had already taken out is
put back, without a block update), a dispenser's TNT item stays in it.
Not asked: TNT set off by a blast (`explosion_detonate` spares
blocks), a TNT minecart and a sulfur cube. Server-side and in single
player.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn tnt_primed(&self, host: &mut dyn ServerHost, event: &mut TntPrimedEvent) -> Flow;

pub struct TntPrimedEvent {
    pub player: Option < u128 >,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `vehicle_create`

A boat or minecart was created at `pos`, after it joined the level.
`kind` is the vehicle type. Server-side.
Side: server.

```rust
fn vehicle_create(&self, host: &mut dyn ServerHost, event: &mut VehicleCreateEvent<'_>);

pub struct VehicleCreateEvent {
    pub kind: & 'a str,
    pub pos: [f64 ; 3],
}
```

### `vehicle_damage`

A vehicle is about to take damage from a player's attack. `kind` is
`boat` or the minecart type; mods may change `damage` or set `cancel`
to leave its damage and wobble unchanged. The attack itself still
completes. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn vehicle_damage(&self, host: &mut dyn ServerHost, event: &mut VehicleDamageEvent<'_>) -> Flow;

pub struct VehicleDamageEvent {
    pub kind: & 'a str,
    pub damage: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `vehicle_destroy`

A boat or minecart is about to be destroyed at `pos`. TNT minecarts
that prime instead of breaking are not heard. Server-side.
Side: server.

```rust
fn vehicle_destroy(&self, host: &mut dyn ServerHost, event: &mut VehicleDestroyEvent<'_>);

pub struct VehicleDestroyEvent {
    pub kind: & 'a str,
    pub pos: [f64 ; 3],
}
```

### `vehicle_moved`

A boat or minecart (`kind`, `minecraft:oak_boat`) moved since the last
tick (`VehicleMoveEvent`): `from` and `to` are its positions, heard
after the tick moved it. Once a tick for each vehicle that carries a
server player, whose state is then swapped in (`host.players().acting_player()`,
`PlayerRef::tell` and the item helpers reach them; `player` is their UUID), and for one a
server player rode and left, until it has stood still for ten
seconds (`player` is none, nobody is swapped in). It only hears.
Cheap when nothing moves: one position compare a tick for each watched
vehicle. Not heard: a vehicle moved before anyone rode it, a mount
(horse, pig...) or a vehicle carrying only a mob. Server-side, in the
level the vehicle is in.
Side: server.

```rust
fn vehicle_moved(&self, host: &mut dyn ServerHost, event: &mut VehicleMovedEvent<'_>);

pub struct VehicleMovedEvent {
    pub player: Option < u128 >,
    pub kind: & 'a str,
    pub from: [f64 ; 3],
    pub to: [f64 ; 3],
}
```
