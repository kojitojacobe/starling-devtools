# `MobRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A vanilla `Mob`, narrowed from an entity with `host.mob(entity)`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: add_goal, add_target_goal, ai_paused, can_float, can_open_doors, can_pass_doors, can_pick_up_loot, can_use_portal, clear_restriction, do_hurt_target, entity, goals, has_restriction, is_aggressive, is_done, is_in_sitting_pose, is_within_restriction, jump, left_handed, living, look_at, move_to, move_to_path, navigation_speed, no_action_time, no_ai, pathfinding_malus, persistence_required, raid, remove_goal, remove_target_goal, requires_custom_persistence, restrict_center, restrict_radius, restrict_to, set_aggressive, set_ai_paused, set_baby, set_brain_target, set_can_float, set_can_open_doors, set_can_pass_doors, set_can_pick_up_loot, set_in_sitting_pose, set_left_handed, set_navigation_speed, set_no_action_time, set_no_ai, set_pathfinding_malus, set_persistence_required, set_slime_direction, set_target, set_wanted_position, speed_modifier, stop, target, target_goals, wanted_position

### `add_goal`

Side: server.
`GoalSelector.addGoal(priority, goal)` on a mob's goal selector.
Refuses a stale or unavailable mob, a client, and the dragon (it
keeps no selector); a goal the mob's vanilla class does not hold (a
`PathfinderMob` goal for a bat, ghast or phantom, `BreedGoal` or
`FollowParentGoal` for a mob that is no animal); and non-finite
numbers, negative speeds and distances, a probability outside
0..=1, a negative interval, and an unknown species id (in `prey`,
`what` or `only`) or empty `items`. The target selector's kinds
(`nearest_target`, `hurt_by_target`) go in through
`add_target_goal`; both selectors take them, as vanilla's two
selectors do.

```rust
pub fn add_goal(self, host: &mut dyn ServerHost, priority: i32, goal: &GoalSpec) -> bool;
```

### `add_target_goal`

Side: server.
`GoalSelector.addGoal` on the mob's target selector. The same rules
as `add_goal`.

```rust
pub fn add_target_goal(self, host: &mut dyn ServerHost, priority: i32, goal: &GoalSpec) -> bool;
```

### `ai_paused`

Side: server.
Whether a mod paused the mob's AI step with `set_ai_paused`. False
for a mob no mod paused, whether or not it has `NoAI`. None for a
stale or held-out handle, anything but a mob, the dragon, or on a
client.

```rust
pub fn ai_paused(self, host: &dyn Host) -> Option<bool>;
```

### `can_float`

Side: server.
Whether this navigation may float.
None for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn can_float(self, host: &dyn Host) -> Option<bool>;
```

### `can_open_doors`

Side: server.
Whether this navigation may open doors.
None for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn can_open_doors(self, host: &dyn Host) -> Option<bool>;
```

### `can_pass_doors`

Side: server.
Whether this navigation may pass doors.
None for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn can_pass_doors(self, host: &dyn Host) -> Option<bool>;
```

### `can_pick_up_loot`

Side: server.
`Mob.canPickUpLoot`, with the overrides of an allay (holding
something) and a sulfur cube (with no block). None for anything but
a mob.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn can_pick_up_loot(self, host: &dyn Host) -> Option<bool>;
```

### `can_use_portal`

Side: both.
The existing portal decision for an available mob in the current level.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn can_use_portal(self, host: &dyn Host) -> Option<bool>;
```

### `clear_restriction`

Side: server.
`Mob.clearRestriction`: the restriction goes, the center stays (its
own goals read no restriction, as vanilla's `-1` radius). False for
a stale or unavailable mob, a client, and the dragon.

```rust
pub fn clear_restriction(self, host: &mut dyn ServerHost) -> bool;
```

### `do_hurt_target`

Side: server.
`Mob.doHurtTarget(level, target)`, the strike a melee goal ends with, on a target the mod
chooses, as a NeoForge or Fabric mod calls it: the attack damage of the mob and its
weapon (`EnchantmentHelper.modifyDamage`), the hurt with a `mob_attack` source and every
damage hook it fires, the `attack_knockback` push and the mob's slow-down after it, the
weapon's enchantment effects (fire aspect...), `setLastHurtMob` and the attack sound,
with each species' override (`Zombie`'s fire, `IronGolem`'s toss, `Bee`'s sting,
`Hoglin`'s throw, `Warden`'s sonic boom cooldown, `Creeper`'s, which does nothing and
answers true...). Nothing else of the goal runs: no swing (the goal's
`swingForAttack`), reach, sight or cooldown check.

Answers vanilla's `wasHurt`: whether the target took the hit. The target is a player
or a mob of the mob's level. Refused with [`AttackRefused`] before anything runs:
`Stale` (also for the dragon and on a client), `OtherLevel`, `Busy` (a player's turn,
a transaction or another such call is running, or the mob is held out of the level for
its own tick) and `Unsupported` (the mob itself, or a target that is neither a player
nor a mob: an armor stand, a boat, an item frame...).

```rust
pub fn do_hurt_target(self, host: &mut dyn ServerHost, target: EntityRef) -> Result<bool, AttackRefused>;
```

### `entity`

The same entity as an entity handle.

```rust
pub fn entity(self) -> EntityRef;
```

### `goals`

Side: server.
`GoalSelector.getRunningGoals` read wider: every goal of the goal
selector as a `MobGoalEntry` (the priority, the kind id and
whether it runs), in registration order. None for a stale or
unavailable mob, a client, and the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn goals(self, host: &dyn Host) -> Option<Vec<MobGoalEntry>>;
```

### `has_restriction`

Side: server.
`Mob.hasRestriction`. None for a stale or unavailable mob, a client,
and the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn has_restriction(self, host: &dyn Host) -> Option<bool>;
```

### `is_aggressive`

Side: server.
`Mob.isAggressive`, the synced mob flag (the dragon's reaches its
clients as `DATA_MOB_FLAGS_ID`).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_aggressive(self, host: &dyn Host) -> Option<bool>;
```

### `is_done`

Side: server.
`PathNavigation.isDone`; None for a stale or unavailable mob, or on a
client, and for the dragon (no navigation).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_done(self, host: &dyn Host) -> Option<bool>;
```

### `is_in_sitting_pose`

Side: server.
`TamableAnimal.isInSittingPose`: the synced sitting pose, apart from
`TamableAnimal.isOrderedToSit` (the order the AI keeps and the save
stores). None for a horse, another mob kind, the dragon, a stale or
removed handle, or a client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_in_sitting_pose(self, host: &dyn Host) -> Option<bool>;
```

### `is_within_restriction`

Side: server.
`Mob.isWithinRestriction(pos)`: whether the block position is inside
the home area; a mob without a restriction is within everywhere, as
in vanilla. None for a stale or unavailable mob, a client, and the
dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_within_restriction(self, host: &dyn Host, at: [i32;3]) -> Option<bool>;
```

### `jump`

Side: server.
`JumpControl.jump`: the mob jumps on its next own tick by its own
jump path — no velocity is written, and the control consumes the
wish on that tick (a rabbit's jump control reads it too). The mob's
own wishes (a slime's hop, a swimming brain's) are the same flag; no
species refuses. A creaking being looked at holds its jump control,
as in vanilla: the wish waits until it runs again. False for a stale
or unavailable mob, a client, and the dragon.

```rust
pub fn jump(self, host: &mut dyn ServerHost) -> bool;
```

### `left_handed`

Side: server.
`Mob.isLeftHanded`: whether the mob holds things in its left hand
(the mob flags in its entity data). None for anything but a mob.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn left_handed(self, host: &dyn Host) -> Option<bool>;
```

### `living`

The same entity as a living handle.

```rust
pub fn living(self) -> LivingRef;
```

### `look_at`

Side: server.
`LookControl.setLookAt`, by the mob's `lookAt` path: the wanted
position its look control rotates the head toward over the next
ticks. As `move_to`'s path, the mob's own AI — a goal's look, or a
brain species' `LookAtTargetSink`, which writes through this same
control — may issue its own and replace this one; no species refuses.
A creaking being looked at, an angry bee and an axolotl playing dead
hold their look control, as in vanilla: the wanted position waits
until it runs again. False for non-finite coordinates, a stale or
unavailable mob, a client, and the dragon.

```rust
pub fn look_at(self, host: &mut dyn ServerHost, at: [f64;3]) -> bool;
```

### `move_to`

Side: server.
`PathNavigation.moveTo(x, y, z, speed)`: true if a path was started.
Refuses a stale or unavailable mob, a client, non-finite arguments,
and coordinates too large for safe block arithmetic. As in vanilla,
the mob's own goals may replace the path next tick. False for the
dragon, which flies by its phase and keeps no navigation.

```rust
pub fn move_to(self, host: &mut dyn ServerHost, at: [f64;3], speed: f64) -> bool;
```

### `move_to_path`

`PathNavigation.moveTo(Path, speed)`: follow a path the mod computed.
Each [`PathNode`] is floored to its block, and the engine classifies
the node's [`PathType`] on submit (the mod gives no types); the
classification is information for the follower, never a filter: a node
it calls blocked is not refused, moved or dropped, so the path is
followed as given. As every `moveTo`, this trims the path: a node in a
cauldron is raised onto its rim, and with avoid-sun a ground navigation
cuts at the first node that can see the sky. The path is finished once
its next-node index reaches the node count; [`mob_is_done`](MobsBackend::mob_is_done)
is true when there is no path or it is finished. As in vanilla, taking
the path leaves the navigation's recompute target (the target it last
searched for) as it was: a block change on the path re-searches to that
target, and with none the path is kept. The stuck check and the per-node
timeout drop it, as they drop any path. Only non-finite coordinates and
speeds are refused; there is no cap on the node count, and unloaded or
out-of-world nodes are neither refused nor clamped: a finite coordinate
at the edge of the `i32` range saturates when it is floored to its
block, and every block step after it (the classifier's neighbours, the
floor under a node, the follower's waypoint) saturates too, so no mod
input panics the engine. As in vanilla, the mob's own goals may replace
the path next tick. Refuses
with a [`MoveToPathError`]: `NotFinite` for such a coordinate or speed,
`Unavailable` for a stale or unavailable mob, a client, and the dragon
(which flies by its phase and keeps no navigation), and `Empty` when
the path has no node left to follow after the trim.

```rust
pub fn move_to_path(self, host: &mut dyn ServerHost, nodes: Vec<PathNode>, speed: f64) -> Result<(), MoveToPathError>;
```

### `navigation_speed`

Side: server.
`PathNavigation.getSpeedModifier`: the multiplier the current path
is followed at (1.0 is the mob's normal speed; 0 until a path sets
one). This is not the mob's movement-speed attribute. None for a
stale or unavailable mob, or on a client, and for the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn navigation_speed(self, host: &dyn Host) -> Option<f64>;
```

### `no_action_time`

Side: server.
`LivingEntity.getNoActionTime`: the ticks since the mob last had a
reason to stay (a player near, a hit). Despawning and a raid's
recruiting read it. None for a stale or unavailable mob, the dragon,
or on a client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn no_action_time(self, host: &dyn Host) -> Option<i32>;
```

### `no_ai`

Side: server.
`Mob.isNoAi`: the mob skips its goals and normal self-travel. Mobs in
`minecraft:burn_in_daylight` can still burn in daylight, and horses
still swish their tails. Saved with it as `NoAI`. None for anything
but a mob.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn no_ai(self, host: &dyn Host) -> Option<bool>;
```

### `pathfinding_malus`

Side: server.
`Mob.getPathfindingMalus`: what a node of `kind` costs this mob's
pathfinder — its own override, else the kind's default (a negative
malus closes the kind). None for a stale or unavailable mob, the
dragon, or on a client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn pathfinding_malus(self, host: &dyn Host, kind: PathType) -> Option<f32>;
```

### `persistence_required`

Side: server.
`Mob.isPersistenceRequired`. The dragon never despawns
(`EnderDragon.checkDespawn` is empty), but keeps and saves the flag
(`PersistenceRequired`).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn persistence_required(self, host: &dyn Host) -> Option<bool>;
```

### `raid`

Side: server.
`Raider.getCurrentRaid`: the raid a raider belongs to, even a stopped
one. None for a mob that is no raider or in no raid.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn raid(self, host: &dyn Host) -> Option<RaidRef>;
```

### `remove_goal`

Side: server.
`GoalSelector.removeGoal` on the goal selector, by kind: every goal
whose id, as `goals` reads it, is `id` goes (`removeAllGoals`), a
running one stopped first. How many went; None for a stale or
unavailable mob, a client, and the dragon. Nothing in a mob's tick
resolves, as its copy is held out there: add what a mod needs in
`entity_join`, which fires for a loaded chunk's mobs too.

```rust
pub fn remove_goal(self, host: &mut dyn ServerHost, id: &str) -> Option<usize>;
```

### `remove_target_goal`

Side: server.
`GoalSelector.removeGoal` on the target selector, by kind, as
`remove_goal` does on the goal selector.

```rust
pub fn remove_target_goal(self, host: &mut dyn ServerHost, id: &str) -> Option<usize>;
```

### `requires_custom_persistence`

Side: server.
`Mob.requiresCustomPersistence` and its species overrides: passengers,
leashed mobs and species-specific reasons to stay, such as an enderman
carrying a block. Independent of `PersistenceRequired` and `NoAI`.
None for an unavailable mob or the separately modeled dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn requires_custom_persistence(self, host: &dyn Host) -> Option<bool>;
```

### `restrict_center`

Side: server.
`Mob.getRestrictCenter`: the restriction's block position, kept
after `clear_restriction` and after a load (`[0, 0, 0]` for a mob
that never had one, vanilla's `ZERO`). None for a stale or
unavailable mob, a client, and the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn restrict_center(self, host: &dyn Host) -> Option<[i32;3]>;
```

### `restrict_radius`

Side: server.
`Mob.getRestrictRadius`: `-1` while the mob has no restriction.
None for a stale or unavailable mob, a client, and the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn restrict_radius(self, host: &dyn Host) -> Option<i32>;
```

### `restrict_to`

Side: server.
`Mob.restrictTo(pos, radius)`: the home area the mob keeps to — its
own stroll and wander goals pick their positions inside it, as a
lead's and a guardian's home do. Radius `-1` clears the restriction
while keeping `pos` as the center, `clear_restriction`'s shape. The
area is saved with the mob (`home_pos`, `home_radius`). False for a
stale or unavailable mob, a client, and the dragon.

```rust
pub fn restrict_to(self, host: &mut dyn ServerHost, at: [i32;3], radius: i32) -> bool;
```

### `set_aggressive`

Side: server.
`Mob.setAggressive`. False for an unavailable mob.

```rust
pub fn set_aggressive(self, host: &mut dyn ServerHost, value: bool) -> bool;
```

### `set_ai_paused`

Side: server.
Pauses (`true`) or resumes the mob's AI step while its physics runs
on, as vanilla's `isImmobile` does (a dying mob, a stunned ravager).
A paused mob skips `Mob.serverAiStep` whole: its Brain or its goal and
target selectors, its navigation and its move, look and jump
controls, for brain and goal mobs alike. `LivingEntity.aiStep` still
runs with every move input (`xxa`, `yya`, `zza`) and the jump flag
zeroed, so it travels with gravity, through fluids, and is pushed,
knocked back, hurt and killed. Its path, move target, target, running
goals and brain memories are kept and resume on the next AI step; the
navigation timeout does not count the pause. `NoAI` is neither read nor
written, and the per-species `isNoAi` checks outside the AI step still
read only `NoAI`. Saved with the entity as an attachment-style value
(`sunrise:attachments`, `sunrise` / `ai_paused`), never a vanilla key,
and read back on load. Refused, with nothing changed, as
`MobAiPauseRefusal` names.

```rust
pub fn set_ai_paused(self, host: &mut dyn ServerHost, paused: bool) -> Result<(), MobAiPauseRefusal>;
```

### `set_baby`

Side: server.
`Mob.setBaby` through the species' setter: ageable mobs use their
baby start age (`-48000` for sniffers, otherwise `-24000`) or `0`,
including age-boundary attribute and AI setup changes. Non-ageable
babies, such as zombies, keep their non-growing baby state instead.
Leaves `NoAI` and `PersistenceRequired` unchanged. False, with no
changes, for an unavailable mob or a species with no baby form.

```rust
pub fn set_baby(self, host: &mut dyn ServerHost, baby: bool) -> bool;
```

### `set_brain_target`

Side: server.
`Brain.setMemory(ATTACK_TARGET, target)`, or `eraseMemory` for None:
the target a brain-driven mob — an axolotl, a breeze, a creaking, a
hoglin, a piglin or piglin brute, a warden or a zoglin — reads instead
of `Mob.setTarget`'s. A plain, non-expiring memory write: the
brain's own behaviours act on it from the next tick (a target the
species may not attack is dropped there, as vanilla's
`StopAttackingIfTargetInvalid` drops it), and none of a species' own
setter effects run — a warden's `setAttackTarget` roar, reach and
sonic-boom bookkeeping stays with its own sensing. A frog refuses: its
target belongs to the running tongue attack, which starts from the
nearest attackable, so a written one would not be pursued.
False for a fake player, a player in another level, a mob without an
attack-target brain (`MobRef::set_target` writes those), a stale or
unavailable mob, the dragon, or on a client.

```rust
pub fn set_brain_target(self, host: &mut dyn ServerHost, target: Option<LivingRef>) -> bool;
```

### `set_can_float`

Side: server.
`PathNavigation.setCanFloat`: sets the navigation can_float flag.
Changes only this flag, leaving the current path intact. The mob's
own setup may set it again. Write from `entity_join`.
False for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn set_can_float(self, host: &mut dyn ServerHost, value: bool) -> bool;
```

### `set_can_open_doors`

Side: server.
`PathNavigation.setCanOpenDoors`: sets the navigation can_open_doors flag.
Changes only this flag, leaving the current path intact. The mob's
own setup may set it again. Write from `entity_join`.
False for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn set_can_open_doors(self, host: &mut dyn ServerHost, value: bool) -> bool;
```

### `set_can_pass_doors`

Side: server.
`PathNavigation.setCanPassDoors`: sets the navigation can_pass_doors flag.
Changes only this flag, leaving the current path intact. The mob's
own setup may set it again. Write from `entity_join`.
False for a stale handle, a client, a mob held out of the level,
or a mob with no ground or flying navigation (water and amphibious refuse).

```rust
pub fn set_can_pass_doors(self, host: &mut dyn ServerHost, value: bool) -> bool;
```

### `set_can_pick_up_loot`

Side: server.
`Mob.setCanPickUpLoot`: whether the mob picks up the items it sees
(saved with it as `CanPickUpLoot`; clients are not told, as in
vanilla). An allay and a sulfur cube decide for themselves. False
for anything but a mob.

```rust
pub fn set_can_pick_up_loot(self, host: &mut dyn ServerHost, can_pick_up: bool) -> bool;
```

### `set_in_sitting_pose`

Side: server.
`TamableAnimal.setInSittingPose`: writes the synced sitting pose and
marks the mob for sync. The saved order is left alone, so the pet's
own sit goal may write the pose again on its next tick, as vanilla.
False for a horse, another mob kind, the dragon, a stale or removed
handle, or a client.

```rust
pub fn set_in_sitting_pose(self, host: &mut dyn ServerHost, sitting: bool) -> bool;
```

### `set_left_handed`

Side: server.
`Mob.setLeftHanded`: sets the mob flag the players around get with
the mob's next entity data and see in its swing and held items.
Saved with the mob as `LeftHanded`. False for anything but a mob.

```rust
pub fn set_left_handed(self, host: &mut dyn ServerHost, left_handed: bool) -> bool;
```

### `set_navigation_speed`

Side: server.
`PathNavigation.setSpeedModifier`: sets the multiplier the current
path is followed at, as `move_to`'s speed argument does. The mob's
own AI — a goal's or a brain species' next `moveTo` — sets its own
again, as in vanilla. False for a non-finite speed, a stale or
unavailable mob, or on a client, and for the dragon.

```rust
pub fn set_navigation_speed(self, host: &mut dyn ServerHost, speed: f64) -> bool;
```

### `set_no_action_time`

Side: server.
`LivingEntity.setNoActionTime`: the count the mob's own tick carries
on from (a far-away mob's despawn chance starts past 600). Not saved,
as in vanilla. False for a stale or unavailable mob, the dragon, or
on a client.

```rust
pub fn set_no_action_time(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_no_ai`

Side: server.
`Mob.setNoAi`: whether the mob's own AI runs. With no AI the mob
stands (what NoAI keeps in vanilla still runs), and the flag is
saved with it as `NoAI`. False for anything but a mob.

```rust
pub fn set_no_ai(self, host: &mut dyn ServerHost, no_ai: bool) -> bool;
```

### `set_pathfinding_malus`

Side: server.
`Mob.setPathfindingMalus`: what the mob's next paths cost through
`kind` (negative closes it, as the species' own overrides do); not
saved, as in vanilla, so a reload or conversion keeps the species'
own. False for a malus that is not finite, a stale or unavailable mob,
the dragon, or on a client.

```rust
pub fn set_pathfinding_malus(self, host: &mut dyn ServerHost, kind: PathType, malus: f32) -> bool;
```

### `set_persistence_required`

Side: server.
`Mob.setPersistenceRequired`, which sets the flag and cannot clear it.
False for an unavailable mob.

```rust
pub fn set_persistence_required(self, host: &mut dyn ServerHost) -> bool;
```

### `set_slime_direction`

Side: server.
`Slime.SlimeMoveControl.setDirection(yRot, isAggressive)` followed by
`setWantedMovement(speed)`, the pair `SlimeAttackGoal`,
`SlimeRandomDirectionGoal` and `SlimeKeepOnJumpingGoal` steer with:
the yaw (degrees) the slime turns to and hops toward, whether it hops
often (the aggressive jump delay, a third as long), and the speed
modifier it hops at. A slime ignores `mob_set_wanted_position` because
its move control reads only these. The mob's own goals may replace the
wish on their next tick. Applies to a slime, a magma cube, a sulfur
cube and mod mobs on those templates. False, with nothing changed,
for any other mob, a non-finite yaw or speed, a stale or unavailable
mob, a client, and the dragon.

```rust
pub fn set_slime_direction(self, host: &mut dyn ServerHost, yaw: f32, aggressive: bool, speed: f64) -> bool;
```

### `set_target`

Side: server.
`Mob.setTarget`; None clears it. Only mobs and players whose binding
can be stored in the current level are supported; armor stands are
refused. The dragon stores a mob or a player, which its flight ignores
and its save does not keep (vanilla keeps no target either). Brain-backed mobs refuse writes: vanilla's setter
does not update their brain memory. A fox, an enderman or a
zombified piglin stores the target with its own `setTarget` side
effects (`Mob::set_target`).
Invalid targets are refused (false, mob unchanged); vanilla instead
stores `asValidTarget(target)`, clearing the target when it is invalid.
False also means a stale handle, client, or an unavailable mob/player.

```rust
pub fn set_target(self, host: &mut dyn ServerHost, target: Option<LivingRef>) -> bool;
```

### `set_wanted_position`

Side: server.
`MoveControl.setWantedPosition`: a momentary wish consumed by the mob's
own movement. Its AI may replace it next tick. Unloaded positions and
finite negative speeds are accepted. Non-finite inputs return named
errors without changing the wish. Ok(false) for a stale mob, a client,
the dragon or a mob held out of the level.

```rust
pub fn set_wanted_position(self, host: &mut dyn ServerHost, at: [f64;3], speed: f64) -> Result<bool, WantedPositionError>;
```

### `speed_modifier`

Side: server.
`MoveControl.getSpeedModifier`: the stored move-control speed.
None for a stale mob, a client, the dragon or a mob held out of the level.

```rust
pub fn speed_modifier(self, host: &dyn Host) -> Option<f64>;
```

### `stop`

Side: server.
`PathNavigation.stop`. False for a stale or unavailable mob, or on a
client, and for the dragon (no navigation).

```rust
pub fn stop(self, host: &mut dyn ServerHost) -> bool;
```

### `target`

Side: server.
`Mob.getTarget`. Brain-backed mobs read their attack memory; piglins
and hoglins use Sunrise's `ai.target` stand-in. Invalid targets, an
unavailable mob or player binding, or a target without a living handle
read as None. The dragon reads what a mod set, while it stays a valid
target (`EnderDragon.canAttack`); its flight never sets one.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn target(self, host: &dyn Host) -> Option<LivingRef>;
```

### `target_goals`

Side: server.
Every goal of the target selector, as `goals` reads the goal
selector's.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn target_goals(self, host: &dyn Host) -> Option<Vec<MobGoalEntry>>;
```

### `wanted_position`

Side: server.
`MoveControl.getWantedX/Y/Z`: the stored wish, even after consumption.
None for a stale mob, a client, the dragon or a mob held out of the level.

```rust
pub fn wanted_position(self, host: &dyn Host) -> Option<[f64;3]>;
```
