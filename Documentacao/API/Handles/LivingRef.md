# `LivingRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A living entity of the open world: a mob, a player, an armor stand or the
dragon (vanilla's `LivingEntity`). `host.living(entity)` makes one from an
[`EntityRef`] of such an entity, and [`LivingRef::entity`] goes back, so the
entity's methods work on it too. Stale handles read as `None`, as an
`EntityRef`'s do.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: absorption, add_attribute_modifier, add_effect, alive, apply_consume_effect, arrow_count, attribute_base, attribute_value, baby, bed_orientation, can_breathe_underwater, can_freeze, can_use_portal, clear_sleeping_pos, dimensions_for_pose, drop, effect, effect_blend_factor, entity, equipment_drop_chance, gliding_ticks, has_line_of_sight, heal, health, hurt_and_break, id, in_melee_range, is_blocking, is_climbing, is_gliding, is_jumping, is_sleeping, is_tamed, item_use_remaining, kill_credit, knockback, last_attacker, last_hurt_mob, max_health, no_jump_delay, owner, player, potion_affected, random_teleport, release_using_item, remove_all_effects, remove_attribute_modifier, remove_effect, replace_attribute_modifier, set_absorption, set_arrow_count, set_arrow_removal_ticks, set_attribute_base, set_equipment, set_hand_item, set_health, set_is_jumping, set_item_use_remaining, set_riptiding, set_sleeping_pos, set_stinger_count, set_stinger_removal_ticks, set_waypoint_color, set_waypoint_style, sleeping_pos, start_gliding, start_sleeping, start_using_item, stinger_count, stop_gliding, stop_sleeping, swing, used_item_hand, visit_attribute_modifiers, visit_attributes, visit_effects, with_equipment, with_hand_item, with_weapon_item

### `absorption`

Side: both.
The entity's absorption amount (`LivingEntity.getAbsorptionAmount`; Paper's
`Damageable#getAbsorptionAmount`), the extra hearts that take a hit before
health does. Resolves as `living_health` does: during a player's turn only
that player. None for an armor stand and the dragon, which carry none.

```rust
pub fn absorption(self, host: &dyn Host) -> Option<f32>;
```

### `add_attribute_modifier`

Side: server.
Adds an attribute modifier (`AttributeInstance.addTransientModifier`
or `addPermanentModifier`). A permanent one is saved with the entity;
a transient one lasts until it unloads. It goes where `/attribute`
writes (`Game::write_attribute`), so gameplay and the entity's clients
see it. False when the entity already has a modifier with that id on
the attribute (vanilla throws), for an attribute the entity type does
not have, a non-finite amount, the dragon (whose attributes nothing
reads yet), a stale handle, or on a client.

```rust
pub fn add_attribute_modifier(self, host: &mut dyn ServerHost, attribute: &str, modifier: AttributeModifier, lifetime: ModifierLifetime) -> bool;
```

### `add_effect`

Side: server.
`LivingEntity.addEffect(instance)`: gives the living entity the
effect by the game's own path. A player's or a guest's goes through
`add_player_effect` and a mob's goes through `add_mob_effect`, so
`canBeAffected`, `mob_effect_applicable`, `mob_effect_added`,
`MobEffectInstance.update`, attribute modifiers, absorption and
`MobEffectPart::on_effect_added` all apply in vanilla/NeoForge order.
The amplifier is cut to 0..=255 and the duration is -1 (infinite) or
ticks. False before effect resolution, for a duration below -1, an armor
stand, the dragon, a wither, a stale handle or a client, or when the active
instance did not change, as in vanilla's `addEffect`.

```rust
pub fn add_effect(self, host: &mut dyn ServerHost, effect: &ActiveEffect) -> bool;
```

### `alive`

Side: server.
Whether the entity is alive (`LivingEntity.isAlive`; Paper's
`Entity#isDead` is its inverse). A dying mob, mid death
animation, is not.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn alive(self, host: &dyn Host) -> Option<bool>;
```

### `apply_consume_effect`

Side: server.
Apply one loaded consumable effect without consuming the item.
Mod-defined kinds enter the normal `consume_effect` hook: `Some(true)` means
the callback completed, not that it changed game state. A missing, disabled
or failing callback returns `Some(false)`. Nested effects of any kind run
normally. `None` means an unavailable
item/index/target or an unsupported vanilla effect for that target.

```rust
pub fn apply_consume_effect(self, host: &mut dyn ServerHost, stack: &ItemStack, index: usize) -> Result<Option<bool>, StackWriteError>;
```

### `arrow_count`

Side: server.
`LivingEntity.getArrowCount`: the arrows stuck in a player or a mob.
None for armor stands and the dragon, which Sunrise keeps no count
for, and for a stale handle.

```rust
pub fn arrow_count(self, host: &mut dyn ServerHost) -> Option<i32>;
```

### `attribute_base`

Side: both.
The base value of an attribute, before modifiers
(`AttributeMap.getBaseValue`), read as the effective value is.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn attribute_base(self, host: &dyn Host, id: &str) -> Option<f64>;
```

### `attribute_value`

Side: both.
The effective value of an attribute on a living entity
(`AttributeMap.getValue`). None for an unknown or absent attribute, an
unavailable entity, a stale handle, or on a client for any entity but
the local player, whose copy of the synced instances it reads. A mob,
an armor stand and the dragon answer from their live attribute map: the
type's defaults, the saved `attributes`, and the modifiers of what they
wear or hold.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn attribute_value(self, host: &dyn Host, id: &str) -> Option<f64>;
```

### `baby`

Side: both.
Whether the entity is a baby (`LivingEntity.isBaby`): a mob answers
from its age, negative until it grows up. A player, an armor stand
and the dragon are never babies.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn baby(self, host: &dyn Host) -> Option<bool>;
```

### `bed_orientation`

Side: server.
The bed a sleeper lies in, as its block faces
(`LivingEntity.getBedOrientation` over `BedBlock.getBedOrientation`):
the block at the sleeping position, its `facing` where that block is
one of `#minecraft:beds` — one path for every sleeper. None where
the sleeper keeps no position, the block is not a bed, or the handle
is stale.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn bed_orientation(self, host: &dyn Host) -> Option<Direction>;
```

### `can_breathe_underwater`

Side: server.
Membership in the world's `#can_breathe_under_water` tag for a mob; a player
answers false. This is the tag read only, not the whole drown decision,
which also considers species overrides, effects and invulnerability.
None for a stale handle, an armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn can_breathe_underwater(self, host: &dyn Host) -> Option<bool>;
```

### `can_freeze`

Side: server.
`LivingEntity.canFreeze`: the decision the freeze tick itself runs —
a mob's (`ai::can_freeze`: not `#freeze_immune_entity_types`, no
`#freeze_immune_wearables` worn), a player's
(`PlayerMotion::can_freeze`: not a spectator, no immune armor).
None for a stale handle, an armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn can_freeze(self, host: &dyn Host) -> Option<bool>;
```

### `can_use_portal`

Side: server.
`Entity.canUsePortal`: the engine's one gate for a player,
`player_can_use_portal` (`Entity.canUsePortal(false)`: alive, nobody's
passenger — and not asleep, vanilla `LivingEntity.canUsePortal`'s
`isSleeping` half; a parity fix: the client's portal entry used to
skip it), a guest's the same rule over their body and vehicle, a
mob's walk gate (`mob_can_use_portal`, 's read: not a boss that
never travels, not a creaking bound to its heart, not asleep in its
bed, and riding nothing). None for
a stale handle, an armor stand or the dragon: the portal walk
carries neither as its own traveller.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn can_use_portal(self, host: &dyn Host) -> Option<bool>;
```

### `clear_sleeping_pos`

Side: server.
`LivingEntity.clearSleepingPos`: the player no longer names a bed, so
`is_sleeping` is false and the next entity sync stands them up.
Normal server guests in the level in place are supported; guests in
another level, fake players, mobs, armor stands and the dragon are
refused. This does not run the wake-up animation
or move the player; use `stop_sleeping` to stand beside the bed.

```rust
pub fn clear_sleeping_pos(self, host: &mut dyn ServerHost) -> bool;
```

### `dimensions_for_pose`

Side: both.
`LivingEntity.getDimensions(Pose)`: the box the living entity has in
`pose` — its width, height and eye height, `minecraft:scale`
included, the fixed 0.2 box of a sleeping pose included. The species'
own state still answers where its `getDefaultDimensions` reads it: a
digging sniffer or an emerging warden is low in every pose. None for
a stale or unavailable handle.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn dimensions_for_pose(self, host: &dyn Host, pose: Pose) -> Option<[f64;3]>;
```

### `drop`

Side: server.
Throws `stack`, which the mod holds, from the eyes (`LivingEntity.drop`,
`ServerPlayer.drop`), never through a slot: along the view with a
main-hand swing, or with `throw_randomly` scattered with none, as a
death's drops. `include_thrower_name` sets the thrower, and a player's
throw along the view then counts in its stats and fires `item_toss`.
None for an empty stack, a stand or the dragon, a stale handle, or an
item a mod kept out. Inside a transaction its join waits for the root commit, so a mod
keeping the item out is not known at the call. API @API:living_refs@.

```rust
pub fn drop(self, host: &mut dyn ServerHost, stack: ItemStack, throw_randomly: bool, include_thrower_name: bool) -> Result<Option<EntityRef>, StackWriteError>;
```

### `effect`

Side: both.
The entity's instance of `effect` (`LivingEntity.getEffect`): its id
namespaced as the registry has it, the ticks left (-1 infinite), the
amplifier and the flags. The effect is a registration-slot key resolved at load.
None when it has the effect not, before effect resolution, or for an armor
stand, the dragon or a stale handle; on a client, for any entity but the
local player, whose copy of what the server sent it is read.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn effect(self, host: &dyn Host, effect: EffectKey) -> Option<ActiveEffect>;
```

### `effect_blend_factor`

Side: client.
`LivingEntity.getEffectBlendFactor(effect, partialTick)` on a client:
how far the effect has faded in, from 0 to 1, between the last tick
and the next at `partial`. Darkness fades in and out over 22 ticks and
nausea in over 150 and out over 20 (`MobEffect.setBlendDuration`), the
fades the fog, lightmap and screen spin draw. Other effects start at
0 after a blended add and interpolate to their post-countdown target
during each client tick: 1 while active, 0 once expired. An unblended
add starts at its target immediately; an update preserves the old blend.
`partial` is not clamped. The registration-slot key is resolved at load.
0 when the entity lacks the effect. None before effect resolution, for a stale
handle, or an entity other than the local player: the client keeps no
other entity's effects.

```rust
pub fn effect_blend_factor(self, host: &dyn ClientHost, effect: EffectKey, partial: f32) -> Option<f32>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `equipment_drop_chance`

Side: server.
The mob's drop chance for `slot` (`Mob.getDropChances().byEquipment`): the chance its
death roll starts from, before enchantments and the `get_equipment_drop_chance` hook.
The recorded chance once the mob's equipment, a spawn or a save set one, else the one
the game's spawn and equip paths give (0.085, 2.0 for a saddle, a body-slot species'
body armour and a raid captain's banner, 0 for a vex's sword). Above 1.0 the slot is
preserved (`DropChances.isPreserved`). None for a player, an armor stand, the dragon, a
stale handle or on a client.

```rust
pub fn equipment_drop_chance(self, host: &dyn Host, slot: EquipmentSlot) -> Option<f32>;
```

### `gliding_ticks`

Side: both.
The ticks the entity has glided (`LivingEntity.getFallFlyingTicks`),
counted from 0 again the tick after the glide ends. Players (including
inactive guests) and mobs read their own stored body counter. None
for an armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn gliding_ticks(self, host: &dyn Host) -> Option<i32>;
```

### `has_line_of_sight`

Side: server.
`LivingEntity.hasLineOfSight(Entity)`: whether nothing that collides
(`ClipContext.Block.COLLIDER`, fluids ignored) lies between the
living entity's eyes and `target`'s eye height, within 128 blocks.
False for a target in another level. None for a stale or unavailable
living entity or target, one outside the level in place, or on a
client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn has_line_of_sight(self, host: &dyn Host, target: EntityRef) -> Option<bool>;
```

### `heal`

Side: server.
Heals the entity by `amount` (`LivingEntity.heal`), through the
`living_heal` hook, which may change or cancel it. A dead or dying
entity isn't healed, and health stops at the maximum. False for a stale
handle, a non-finite amount, a zero-health entity, an armor stand or the dragon.

```rust
pub fn heal(self, host: &mut dyn ServerHost, amount: f32) -> bool;
```

### `health`

Side: both.
The entity's health (`LivingEntity.getHealth`; Paper's
`Damageable#getHealth`). During a player's turn only that player
resolves: the hub is out for their action, and other players'
handles read `None` until it is back.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn health(self, host: &dyn Host) -> Option<f32>;
```

### `hurt_and_break`

Side: server.
Damage an equipped stack without an equip/unequip notification.

```rust
pub fn hurt_and_break(self, host: &mut dyn ServerHost, slot: EquipmentSlot, amount: i32) -> Option<ItemStack>;
```

### `id`

The entity's id (the network id events carry).

```rust
pub fn id(self) -> u32;
```

### `in_melee_range`

Side: server.
`Mob.isWithinMeleeAttackRange`: the melee goal's own reach check —
the mob's box inflated by sqrt(2.04) − 0.6 over the target's box, or
an active item's attack range for a mob (a spear's reach) — whether
this living entity's next melee strike reaches `target`. The check is
a mob's; a player's attack reach is another rule (the interaction
range attribute), so a player answers None — as does every living
entity that is no mob (a guest, an armor stand, the dragon), a
stale `living` handle, a mob already removed, or a `target` with no
box here (a stale or unavailable handle).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn in_melee_range(self, host: &dyn Host, target: EntityRef) -> Option<bool>;
```

### `is_blocking`

Side: both.
`LivingEntity.isBlocking`: whether a player or a mob holds up an item that blocks attacks
(a shield, or any item with `minecraft:blocks_attacks`): it is using that item, from either
hand, and has used it for the component's `block_delay_seconds` (5 ticks for a shield).
False while it uses nothing or another item. Intercepting input with
[`crate::ClientItemUseBehavior`] does not make the player block. On a client, the local
player's only. None for armor stands and the dragon, and for a stale handle.

```rust
pub fn is_blocking(self, host: &dyn Host) -> Option<bool>;
```

### `is_climbing`

Side: both.
Whether the entity is on a climbable block this tick
(`LivingEntity.onClimbable`; Paper's `LivingEntity#isClimbing`), by
the block at its feet: a ladder, a vine, a scaffold or an open
trapdoor above a ladder. A spectator never climbs; a gliding entity
ignores blocks tagged to glide through, such as vines. None for an
armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_climbing(self, host: &dyn Host) -> Option<bool>;
```

### `is_gliding`

Side: both.
Whether the entity glides on elytra (`LivingEntity.isFallFlying`;
Paper's `LivingEntity#isGliding`). The player in place and the guests
answer from their fall-flying flag, a mob from its own. None for an
armor stand or the dragon: the game keeps no glide for them.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_gliding(self, host: &dyn Host) -> Option<bool>;
```

### `is_jumping`

Side: both.
Whether the entity jumps (`LivingEntity.isJumping`; Paper's
`LivingEntity#isJumping`): the player in place answers from their
own jump state. The guests' jump is their client's, and a mob has no
jump controller in the game's own AI, so both read false. None for
an armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_jumping(self, host: &dyn Host) -> Option<bool>;
```

### `is_sleeping`

Side: both.
Whether the entity sleeps in a bed (`LivingEntity.isSleeping`): the
player in place, a guest, or a villager or wandering trader asleep in
its bed. Other mobs never sleep. None for an armor stand or the
dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_sleeping(self, host: &dyn Host) -> Option<bool>;
```

### `is_tamed`

Side: server.
`TamableAnimal.isTame`, `AbstractHorse.isTamed`: None for a kind that
can't be tamed or a stale handle. API @API:living_refs@.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn is_tamed(self, host: &dyn Host) -> Option<bool>;
```

### `item_use_remaining`

Side: server.
`LivingEntity.getUseItemRemainingTicks`: the ticks left of the item a
player or a mob uses, 0 when it uses none (a piglin admiring gold and
a drinking witch use none: their counter is their own timer). A mob's
is the item's use duration less the ticks its use counter has run.
None for armor stands and the dragon, and for a stale handle.

```rust
pub fn item_use_remaining(self, host: &dyn Host) -> Option<i32>;
```

### `kill_credit`

Side: server.
`LivingEntity.getKillCredit`: the remembered player takes precedence,
even if the player cannot be resolved; otherwise the last hurting mob,
as [`Self::living_last_attacker`] finds it. A mob's death does not clear
the player reference: it can still resolve during the death animation,
until the `LivingEntity.baseTick` timer expires or the mob is removed.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn kill_credit(self, host: &dyn Host) -> Option<EntityRef>;
```

### `knockback`

Side: server.
Pushes the living entity away from `direction` ([x, z]) using `LivingEntity.knockback`.
`living_knockback` can edit or cancel the push before knockback resistance is applied.
A successful push also sends the resulting motion to a player's own client.
False for an unavailable body, a non-finite input, a canceled push, or a strength
that is zero or less after resistance. This does not deal damage or assign credit.

```rust
pub fn knockback(self, host: &mut dyn ServerHost, strength: f64, direction: [f64;2]) -> bool;
```

### `last_attacker`

Side: server.
`LivingEntity.getLastHurtByMob`: the entity that last hurt this one,
within a hundred ticks of the hurt (the window of
`CombatTracker.getKiller`'s credit and a mob's hurt-by memory, as
`armadillo.rs` reads it), in whichever loaded level it is now: a mob
that changed dimension since is named by the id it arrived with, never
another entity holding its UUID. None for a stale handle, a window that
has passed, an attacker that is gone, an armor stand, the dragon or a
client.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn last_attacker(self, host: &dyn Host) -> Option<EntityRef>;
```

### `last_hurt_mob`

Side: server.
The last living target recorded by `LivingEntity.setLastHurtMob`, with
the holder's `tickCount` at that moment (the same clock as `EntityRef::tick_count`).
There is no age cutoff. None for a stale holder, no remembered target,
or a target that is dead or gone.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the tick's own view for every holder, and the entity it names resolves there too.

```rust
pub fn last_hurt_mob(self, host: &dyn Host) -> Option<(EntityRef, i32)>;
```

### `max_health`

Side: both.
The entity's maximum health (`LivingEntity.getMaxHealth`; Paper's
`Damageable#getMaxHealth`). Players and guests read their attribute
map; a mob, an armor stand and the dragon their own fields (the
armor stand the fixed 20 the game seeds it with, the dragon its
200) until live attribute maps cover them.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn max_health(self, host: &dyn Host) -> Option<f32>;
```

### `no_jump_delay`

Side: both.
The ticks before a held jump can jump again (`LivingEntity.noJumpDelay`: 10 after a
ground jump, counting down each tick): the player in place or a mob on a server, the
local player's own prediction on a client. None for a server's guests (their clients
keep their jump), other entities on a client, armor stands, the dragon and stale handles.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn no_jump_delay(self, host: &dyn Host) -> Option<i32>;
```

### `owner`

Side: server.
The owner's UUID (`OwnableEntity.getOwnerReference`): None for a wild
mob, a kind that can't be tamed, or a stale handle. API @API:living_refs@.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn owner(self, host: &dyn Host) -> Option<u128>;
```

### `player`

Side: server.
The living entity as a player (`instanceof Player`), with its UUID (`Entity.getUUID`):
the player in place or a guest. None for any other living entity, a stale handle or on
a client. A pure read of an id the player already has, so it answers under a read-only
host, as in `living_visibility`.

```rust
pub fn player(self, host: &dyn Host) -> Option<PlayerRef>;
```

### `potion_affected`

Side: both.
Whether the entity has `effect` (`LivingEntity.hasEffect`), using its resolved key.
False before effect resolution, for an armor stand, the dragon or a stale handle;
on a client, for any entity but the local player, whose copy of what the server
sent it is read.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn potion_affected(self, host: &dyn Host, effect: EffectKey) -> bool;
```

### `random_teleport`

Side: server.
`LivingEntity.randomTeleport(x, y, z, true, avoid)`: the point `at`
is clamped into the world border and drops to the first block in
`minecraft:entities_can_teleport_to` below it, losing a block of height
per step down. The entity lands there, keeping its motion, unless that
ground or a block in its box at the landing is in the `avoid` block
tag, the box collides or holds a liquid, or the species refuses the
spot (an enderman never lands on ground holding water). A landing
stops a mob's navigation and broadcasts entity event 46 (the portal
particles). Nothing else is played: a chorus fruit's sound and an
enderman's own teleport effects belong to their callers.

True when the entity moved. False when no spot was found, for a
non-finite point, a fake player, a player in another level, an armor
stand or the dragon, a stale handle, or on a client.

```rust
pub fn random_teleport(self, host: &mut dyn ServerHost, at: [f64;3], avoid: Option<&str>) -> bool;
```

### `release_using_item`

Side: server.
`LivingEntity.releaseUsingItem`: lets go of the item in use as the use
button does: the use-item Stop hook, the item's own release (a player's
bow or trident shoots by how long it was held) and a mod's
`release_using`, then the use is over. True when a use was released:
false when none runs, for armor stands and the dragon, and for a player
other than the acting one while another player acts. A mob's bow or
trident has no release of its own, as in vanilla.

```rust
pub fn release_using_item(self, host: &mut dyn ServerHost) -> bool;
```

### `remove_all_effects`

Side: server.
`LivingEntity.removeAllEffects()` the way their running out goes:
every effect's attribute modifiers and absorption hearts leave with
them. False when the entity has none, or for an armor stand, the
dragon, a stale handle or a client.

```rust
pub fn remove_all_effects(self, host: &mut dyn ServerHost) -> bool;
```

### `remove_attribute_modifier`

Side: server.
Removes the modifier with id `id` from the attribute
(`AttributeInstance.removeModifier`), whatever its lifetime. False when
there was none, and in the cases `add_attribute_modifier` is.

```rust
pub fn remove_attribute_modifier(self, host: &mut dyn ServerHost, attribute: &str, id: &Identifier) -> bool;
```

### `remove_effect`

Side: server.
`LivingEntity.removeEffect(effect)` the way its running out goes
(`LivingEntity.tickEffects` drops it): what the effect gave the
player goes with it — the attribute modifiers recompute
(`apply_effect_status`) and absorption's hearts leave — and a mob's
hidden and ambient lists drop it too, with absorption's hearts
leaving the same way its expiry takes them. False (and nothing
changes) when the entity has the effect not, before effect resolution, or for
an armor stand, the dragon, a stale handle or a client.

```rust
pub fn remove_effect(self, host: &mut dyn ServerHost, effect: EffectKey) -> bool;
```

### `replace_attribute_modifier`

Side: server.
Adds an attribute modifier in place of the one with the same id, if
any (`addOrUpdateTransientModifier`, `addOrReplacePermanentModifier`):
the new one's lifetime wins. False as `add_attribute_modifier` is,
except that a taken id is replaced.

```rust
pub fn replace_attribute_modifier(self, host: &mut dyn ServerHost, attribute: &str, modifier: AttributeModifier, lifetime: ModifierLifetime) -> bool;
```

### `set_absorption`

Side: server.
Sets the entity's absorption amount (`LivingEntity.setAbsorptionAmount`;
Paper's `Damageable#setAbsorptionAmount`), cut to `0..=max_absorption`
(the `minecraft:max_absorption` attribute). A player's new amount reaches
their client and the trackers through the synced data the same tick. No
heal or damage hook runs. False for a stale handle, a non-finite amount, an
armor stand or the dragon.

```rust
pub fn set_absorption(self, host: &mut dyn ServerHost, amount: f32) -> bool;
```

### `set_arrow_count`

Side: server.
`LivingEntity.setArrowCount`: players around see the arrows on a
player or a mob (vanilla does not limit the count). False for armor
stands and the dragon, and for a stale handle.

```rust
pub fn set_arrow_count(self, host: &mut dyn ServerHost, count: i32) -> bool;
```

### `set_arrow_removal_ticks`

Side: server.
`LivingEntity.removeArrowTime`: the ticks until the next arrow falls
out of a player or a mob; at 0 or less it restarts at
`20 * (30 - arrows)`. False for armor stands and the dragon, and for a
stale handle.

```rust
pub fn set_arrow_removal_ticks(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_attribute_base`

Side: server.
Sets the attribute's base value (`AttributeInstance.setBaseValue`);
the value stays within the attribute's range. False for a non-finite
base, and in the cases `add_attribute_modifier` is.

```rust
pub fn set_attribute_base(self, host: &mut dyn ServerHost, attribute: &str, base: f64) -> bool;
```

### `set_equipment`

Side: server.
Puts `stack` in `slot` (`LivingEntity.setItemSlot`); None, air or a
zero count empties it. Players, guests, mobs, armor stands and the
dragon store all eight slots. An armor stand stores body and saddle
too: `ArmorStand.canUseSlot` only stops interaction, and
`LivingEntity.setItemSlot` keeps whatever it is given. False means
unsupported or stale.
This is a direct write: it takes effect and is final immediately, even
inside `host.transaction`. A mob's write makes any equip/unequip event
and equip sound immediately; a stand's or the dragon's makes neither. API 382.

```rust
pub fn set_equipment(self, host: &mut dyn ServerHost, slot: EquipmentSlot, stack: Option<ItemStack>) -> Result<bool, StackWriteError>;
```

### `set_hand_item`

Side: server.
Puts `stack` in hand `hand` (`LivingEntity.setItemInHand`): the main
hand's slot or the off hand's, written as `set_equipment`
writes them, with its equip events and sound. None, air or a zero count
empties the hand. A resident dead player can still be edited. False means
unsupported or unavailable.

```rust
pub fn set_hand_item(self, host: &mut dyn ServerHost, hand: Hand, stack: Option<ItemStack>) -> Result<bool, StackWriteError>;
```

### `set_health`

Side: server.
Sets the entity's health (`LivingEntity.setHealth`; Paper's
`Damageable#setHealth`), cut to its maximum health. No heal or damage
hook runs. False for a stale handle, a non-finite value, an armor stand
or the dragon.

```rust
pub fn set_health(self, host: &mut dyn ServerHost, health: f32) -> bool;
```

### `set_is_jumping`

Side: server.
`LivingEntity.setJumping`: whether the player in place's next step
jumps, as their own key does. False for a guest outside its turn,
whose client holds its own jump, a mob, an armor stand or the
dragon.

```rust
pub fn set_is_jumping(self, host: &mut dyn ServerHost, jumping: bool) -> bool;
```

### `set_item_use_remaining`

Side: server.
Sets `LivingEntity.useItemRemaining` of the item a player uses (the
way a mod's tick moves the end of the use): at 1 the use completes on
the next tick, at 0 or less it runs until the player lets go, as in
vanilla. It moves the deadline the use-item Tick hook moves, so only
the uses that count it (food, drink, mod items) follow it: shield, bow,
trident, spear, instrument and bundle uses ignore it, and a call from
inside the Tick hook itself is overwritten by that hook's result.

A mob's use never runs out, so the write moves its use counter to
where `ticks` are left: a spear's stabs, a bow's draw and the use
reads follow it on the next ticks, and a time past the item's use
duration is as long as it. False when the entity uses nothing (a
piglin admiring gold and a drinking witch use none), for armor stands
and the dragon, and for a stale handle.

```rust
pub fn set_item_use_remaining(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_riptiding`

Side: server.
`Player.startAutoSpinAttack(ticks, damage, stack)`: the player spins
like a Riptide launch for `ticks` ticks, hitting the first mob its box
touches for `damage` (the damage Riptide uses is 8), and the players
around see the spin. It moves the player not at all: a Riptide launch
adds its own velocity. `stack` is the item that started the spin, as a
trident's release passes its own: a copy is recorded, and a kill made
during the spin is the death loot's weapon, as a trident's is. With
`None` nothing is recorded, and death loot reads the main hand. A
`ticks` of 0 or less ends a spin under way and clears its damage and
stack. False for a mob, an armor stand and the dragon (Sunrise runs no
spin for them), a dead player, a non-finite `damage`, a stack the game
cannot hold, a stale handle and a client.

```rust
pub fn set_riptiding(self, host: &mut dyn ServerHost, ticks: i32, damage: f32, stack: Option<&ItemStack>) -> bool;
```

### `set_sleeping_pos`

Side: server.
`LivingEntity.setSleepingPos`: the bed `pos` names becomes the one
the player sleeps in, without moving them; the next entity sync
tells the players around they sleep there, as it tells them the
game's own sleep. The villagers' beds belong to the evening's bed
path (`start_sleeping`). Normal server guests in the level in place
are supported; guests in another level, fake players, mobs, armor
stands and the dragon are refused. This only
changes the sleeping position/pose, not bed occupancy.

```rust
pub fn set_sleeping_pos(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `set_stinger_count`

Side: server.
`LivingEntity.setStingerCount`: players around see the stingers on a
player or a mob. False for armor stands and the dragon, and for a
stale handle.

```rust
pub fn set_stinger_count(self, host: &mut dyn ServerHost, count: i32) -> bool;
```

### `set_stinger_removal_ticks`

Side: server.
`LivingEntity.removeStingerTime`, as `set_arrow_removal_ticks` for the
stingers.

```rust
pub fn set_stinger_removal_ticks(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_waypoint_color`

Side: server.
Sets the colour of the entity's locator bar waypoint
(`Waypoint.Icon.color`) to `rgb` (`0xRRGGBB`; the bits above are
dropped), or back to none, which shows a player in their team's
colour. Reaches players as `set_waypoint_style` does. False for the
dragon, a stale handle and a client.

```rust
pub fn set_waypoint_color(self, host: &mut dyn ServerHost, rgb: Option<u32>) -> bool;
```

### `set_waypoint_style`

Side: server.
Sets the style of the entity's locator bar waypoint
(`Waypoint.Icon.style`, a `waypoint_style` asset id such as
`minecraft:default`), as `/waypoint modify <entity> style` does: the
waypoint is untracked, changed and tracked again, so the players it
reaches get the new icon. Only a player's waypoint reaches other
players (`waypoint_transmit_range` is 0 for every other entity); a
mob's or an armor stand's style is kept for its waypoint. False for
the dragon, a stale handle and a client.

```rust
pub fn set_waypoint_style(self, host: &mut dyn ServerHost, style: &Identifier) -> bool;
```

### `sleeping_pos`

Side: both.
The head of the bed the entity sleeps in (`LivingEntity.getSleepingPos`),
as the block position it lies at. A guest keeps the bed it last slept
in while it sleeps, a villager or wandering trader its own. None for
an awake entity, another mob, an armor stand or the dragon.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn sleeping_pos(self, host: &dyn Host) -> Option<[i32;3]>;
```

### `start_gliding`

Side: server.
`LivingEntity.startFallFlying`: sets the glide flag, so the next tick glides,
wears the glider and the players around learn it with the entity's next flag
sync. This is the raw flag write, not `tryToStartFallFlying`: it does not check
the glider, the ground, levitation, a liquid or a vehicle. True for a player, a
guest or a mob; false for an armor stand, the dragon, a stale handle or a client.

```rust
pub fn start_gliding(self, host: &mut dyn ServerHost) -> bool;
```

### `start_sleeping`

Side: server.
`LivingEntity.startSleeping`: the entity lies in the bed whose head
`pos` names, with the effect the game's own sleep has. The player in
place is moved onto the bed, put to sleep and occupies it; a
villager or wandering trader takes a valid, unoccupied bed. Normal
integrated-owner, LAN and dedicated guests use their server body,
inside or outside their own turn, in the level in place. False for
a guest in another level, a fake player, another
mob, an armor stand or the dragon, or a bed without a sleep shape.

```rust
pub fn start_sleeping(self, host: &mut dyn ServerHost, pos: [i32;3]) -> bool;
```

### `start_using_item`

Side: server.
`LivingEntity.startUsingItem`: starts using the item in `hand`, for its
`getUseDuration` as a mod's use-item Start hook left it, without the
item's own `use` (no ammo check, no sound). True when the use started:
false for an empty hand, a use under way, a refused Start, armor stands
and the dragon, and a player other than the acting one while another
player acts.

A player's client lets go of a use whose button isn't down, as in
vanilla (`Minecraft.handleKeybinds`), so that use lasts until its next
tick, which releases it; an item with no use of its own ends then too.
A mob's use shows and its goals see it, but it never runs out: only
`release_using_item` or a goal ends it. False for a piglin with
something in its off hand and a drinking witch, whose counter is their
own timer.

```rust
pub fn start_using_item(self, host: &mut dyn ServerHost, hand: Hand) -> bool;
```

### `stinger_count`

Side: server.
`LivingEntity.getStingerCount`: the bee stingers stuck in a player or
a mob. None for armor stands and the dragon, and for a stale handle.

```rust
pub fn stinger_count(self, host: &mut dyn ServerHost) -> Option<i32>;
```

### `stop_gliding`

Side: server.
`LivingEntity.stopFallFlying`: clears the glide flag, so the glide's
wear and sound stop and the next fall is a fall. The players around
learn it with the entity's next flag sync, as they do when a glide
ends on its own. True for a player, a guest or a mob; false for an
armor stand or the dragon.

```rust
pub fn stop_gliding(self, host: &mut dyn ServerHost) -> bool;
```

### `stop_sleeping`

Side: server.
`LivingEntity.stopSleeping`: the sleeper stands up beside the bed, as
the game's own waking does, with its pose and packets. True when the
entity slept; false for a fake player, another mob, an armor stand
or the dragon. Normal server guests in the level in place use the
same wake-up path; guests in another level are refused.

```rust
pub fn stop_sleeping(self, host: &mut dyn ServerHost) -> bool;
```

### `swing`

Side: server.
`LivingEntity.swing(hand, DEFAULT, sendToSwingingEntity)`: starts the
arm swing (shortened by haste, lengthened by mining fatigue) unless
one is under way and past its first half, and tells the players
around at the end of the tick, and the swinger too when
`send_to_self`. True when a swing started. Mobs and players; false
for armor stands and the dragon, and for a player other than the
acting one while another player acts.

```rust
pub fn swing(self, host: &mut dyn ServerHost, hand: Hand, send_to_self: bool) -> bool;
```

### `used_item_hand`

Side: both.
`LivingEntity.getUsedItemHand` while `isUsingItem`: the hand of the item
a player or a mob is ordinarily using, None when it uses none. On a client,
the local player's only. [`crate::ClientItemUseBehavior`] intercepts input
without entering this state.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn used_item_hand(self, host: &dyn Host) -> Option<Hand>;
```

### `visit_attribute_modifiers`

Side: both.
Lends the modifiers on the entity's attribute `id` (`AttributeInstance.getModifiers`)
in the order they were added, including transient, permanent, saved and equipment
modifiers. Copy any borrowed id needed after the visit. `Break(())` stops the visit
and is returned; `Continue(())` means it completed, with no calls for an attribute
that has no modifiers. An unknown or unsupported attribute or an unreadable entity
returns [`EntityReadError::Unavailable`]; a stale handle returns [`EntityReadError::Stale`].
On a client, only the local player's server-synced instances can be read.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_attribute_modifiers(self, host: &dyn Host, id: &str, visit: &mut dyn for<'a>FnMut(AttributeModifierView<'a>) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_attributes`

Side: both.
Lends the ids of the attributes the entity's type has (`LivingEntity.getAttributes`),
one per call in registry order. These are the same attributes the value and base reads
answer for. Copy an id in the visitor if it must outlive the call.
`Break(())` stops the visit and is returned; `Continue(())` means it completed.
A stale handle returns [`EntityReadError::Stale`]; an unreadable entity returns
[`EntityReadError::Unavailable`]. On a client, only the local player is readable.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_attributes(self, host: &dyn Host, visit: &mut dyn for<'a>FnMut(&'a str) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `visit_effects`

Side: both.
Visits the entity's active effects (`LivingEntity.getActiveEffects`) in their store's
order, passing one owned effect value at a time. `Break(())` stops the visit and is
returned; `Continue(())` means it completed, with no calls when there are no effects.
A stale handle returns [`EntityReadError::Stale`]. Armor stands, the dragon and other
bodies without readable effects return [`EntityReadError::Unavailable`]. On a client,
only the local player's server-synced effects can be read.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn visit_effects(self, host: &dyn Host, visit: &mut dyn FnMut(ActiveEffect) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `with_equipment`

Read the stack in `slot` (`LivingEntity.getItemBySlot`). Players, mobs, armor stands
and the dragon store all eight slots. An armor stand's body and saddle slots are storage
only: vanilla's `canUseSlot` refuses them for interaction. On the client only the local
player's copy is available.

Returns `Some` of `read`'s result, or `None` without calling it if the slot is empty or
unavailable or the handle is stale. This does not load chunks or change equipment.
The view is valid only during `read`; use [`ItemStackView::project`] to get an owned
copy with components.

```rust
pub fn with_equipment<R>(self, host: &dyn Host, slot: EquipmentSlot, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
```

### `with_hand_item`

Read `hand` (`LivingEntity.getItemInHand`): the selected main-hand slot or the off hand.
The view, return value and availability follow [`Self::with_equipment`].

```rust
pub fn with_hand_item<R>(self, host: &dyn Host, hand: Hand, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
```

### `with_weapon_item`

Read the living attacker's weapon (`DamageSource.getWeaponItem`): the stack kept for a
player's active Riptide spin if present, otherwise the live main hand. Server-side only.
The view and return value follow [`Self::with_equipment`]. For the recorded projectile
weapon of a death, use [`LootDrops::weapon_item`] instead.

```rust
pub fn with_weapon_item<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
```
