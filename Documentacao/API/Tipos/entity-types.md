# Tipos: `entity-types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/entity/types.rs`

Why an entity type's attribute declaration or addition was refused
([`Registrar::declare_entity_attributes`](EntityAttributesRegistrar::declare_entity_attributes),
[`Registrar::modify_entity_attributes`](EntityAttributesRegistrar::modify_entity_attributes)).

```rust
pub enum EntityAttributeError {
    /// The entity type's id is malformed or empty.
    InvalidId,
    /// The set names the same attribute twice.
    DuplicateAttribute,
    /// A base value is not finite.
    NotFinite,
    /// Another declaration already covers the entity type.
    Duplicate,
}
```

Why a mod's attribute type declaration was refused
([`Registrar::declare_attribute`](AttributesRegistrar::declare_attribute)).

```rust
pub enum AttributeRegistrationError {
    /// Only both-side packages may change the attribute registry.
    WrongSide,
    /// The attribute's id is malformed or empty.
    InvalidId,
    /// Another declaration or built-in entry already covers the attribute.
    Duplicate,
    /// The default or a bound is not finite.
    NotFinite,
    /// `min > max`, or the default is not inside `[min, max]`
    /// (`RangedAttribute`'s own checks).
    InvalidBounds,
}
```

An effect requested once through [`Registrar::effect_key`](EffectsRegistrar::effect_key). The registry is fixed until restart.

```rust
pub struct EffectKey(pub(crate) u32);
```

A damage type requested once through [`crate::Registrar::damage_type_key`].
The key names the same registry ID that [`crate::HurtSource::damage_type`]
reports; a level resolves that name in its current damage-type registry.

```rust
pub struct DamageTypeKey(pub(crate) u32);
```

An entity type (`minecraft:zombie`) in the built-in entity-type registry, in
registration order. Returned by `EntityRef::kind`; Copy/Eq comparisons do not
allocate. `key.id(host)` pins its namespaced name, if available, without
copying the text. A key stays valid until the game exits.

```rust
pub struct EntityTypeKey(pub(crate) u32);
```

#### Métodos de `EntityTypeKey`

- `EntityType.getCategory()` of this registered type, on either side and with no entity
  ```rust
  pub fn category(self, host: &dyn crate::Host) -> Option<crate::MobCategory>;
  ```
A playing sound's channel, for `play_sound_source` and
`play_streaming_source`: an id only, to tell sounds apart across the two
hooks. It gives no control over the channel: a sound's effects are set through
`play_sound` (`SoundPlay::effects`).

```rust
pub struct ChannelRef {
    /// The channel's id, unique among the live ones.
    pub id: u64,
}
```

The client-supplied login destination returned by [`PlayerRef::virtual_host`].
This is neither the peer address nor a verified server name.

```rust
pub struct VirtualHost {
    /// The host string from the handshake, before its first NUL character.
    pub host: String,
    /// The unsigned port from the same handshake.
    pub port: u16,
}
```

An armor stand's six pose rotations (`ArmorStand.DATA_HEAD_POSE` to `DATA_RIGHT_LEG_POSE`,
vanilla's `Rotations`): x, y and z in degrees, as `getHeadPose` ... `getRightLegPose` give them.

```rust
pub struct ArmorStandPose {
    /// `ArmorStand.headPose`: x, y and z rotation in degrees.
    pub head: [f32; 3],
    /// `ArmorStand.bodyPose`: x, y and z rotation in degrees.
    pub body: [f32; 3],
    /// `ArmorStand.leftArmPose`: x, y and z rotation in degrees.
    pub left_arm: [f32; 3],
    /// `ArmorStand.rightArmPose`: x, y and z rotation in degrees.
    pub right_arm: [f32; 3],
    /// `ArmorStand.leftLegPose`: x, y and z rotation in degrees.
    pub left_leg: [f32; 3],
    /// `ArmorStand.rightLegPose`: x, y and z rotation in degrees.
    pub right_leg: [f32; 3],
}
```

An armor stand's client flags (`ArmorStand.DATA_CLIENT_FLAGS`).
The default is vanilla's: no flag set.

```rust
pub struct ArmorStandFlags {
    /// `ArmorStand.isSmall`.
    pub small: bool,
    /// `ArmorStand.showArms`.
    pub show_arms: bool,
    /// `ArmorStand.showBasePlate`.
    pub show_base_plate: bool,
    /// `ArmorStand.isMarker`.
    pub marker: bool,
}
```

A persistent entity UUID in the same bit order as the value from `EntityRef::uuid`.

```rust
pub struct EntityUuid(pub u128);
```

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

```rust
pub struct EntityRef {
    pub(crate) epoch: WorldEpoch,
    pub(crate) id: u32,
}
```

#### Métodos de `EntityRef`

- The entity's id (the network id events carry).
  ```rust
  pub fn id(self) -> u32;
  ```
- The open of the world the handle belongs to.
  ```rust
  pub fn epoch(self) -> WorldEpoch;
  ```
- Where the entity is `partial` of the way through its current tick
  ```rust
  pub fn position_at(self, host: &dyn Host, partial: f32) -> Option<[f64;3]>;
  ```
- Use the entity's live `Entity.getRandom` stream for `draw`. The hit leaves the
  ```rust
  pub fn with_random<T>(self, hit: &mut dyn HitHost, draw: impl FnOnce(&mut dyn crate::RandomSource) -> T, ) -> Option<T>;
  ```
The resolved holder of a mob's or a boat's leash, or its absence.

```rust
pub enum LeashHolder {
    /// The entity is not leashed.
    Unleashed,
    /// A player, mob or boat holds the leash.
    Entity(EntityRef),
    /// A fence knot holds the leash at this block.
    Knot([i32; 3]),
}
```

A living entity of the open world: a mob, a player, an armor stand or the
dragon (vanilla's `LivingEntity`). `host.living(entity)` makes one from an
[`EntityRef`] of such an entity, and [`LivingRef::entity`] goes back, so the
entity's methods work on it too. Stale handles read as `None`, as an
`EntityRef`'s do.

```rust
pub struct LivingRef(pub(crate) EntityRef);
```

#### Métodos de `LivingRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- The entity's id (the network id events carry).
  ```rust
  pub fn id(self) -> u32;
  ```
- Read the stack in `slot` (`LivingEntity.getItemBySlot`). Players, mobs, armor stands
  ```rust
  pub fn with_equipment<R>(self, host: &dyn Host, slot: EquipmentSlot, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
  ```
- Read `hand` (`LivingEntity.getItemInHand`): the selected main-hand slot or the off hand.
  ```rust
  pub fn with_hand_item<R>(self, host: &dyn Host, hand: Hand, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
  ```
- Read the living attacker's weapon (`DamageSource.getWeaponItem`): the stack kept for a
  ```rust
  pub fn with_weapon_item<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
  ```
How an attribute modifier changes its attribute
(`AttributeModifier.Operation`). The value is the base plus every
`AddValue`, then grows by that sum times each `AddMultipliedBase`, then is
multiplied by one plus each `AddMultipliedTotal`.

```rust
pub enum AttributeOperation {
    /// `add_value`: adds the amount.
    AddValue,
    /// `add_multiplied_base`: adds the amount times the base.
    AddMultipliedBase,
    /// `add_multiplied_total`: multiplies by one plus the amount.
    AddMultipliedTotal,
}
```

An owned attribute modifier (vanilla's `AttributeModifier`) used for writes: its id,
which is unique on one attribute of one entity, the amount and the operation.
Read modifiers through [`LivingRef::visit_attribute_modifiers`].

```rust
pub struct AttributeModifier {
    /// The modifier's id (`mymod:sprint_boost`).
    pub id: Identifier,
    /// The amount the operation applies.
    pub amount: f64,
    /// How it applies.
    pub operation: AttributeOperation,
}
```

#### Métodos de `AttributeModifier`

- A modifier with id `id`.
  ```rust
  pub fn new(id: Identifier, amount: f64, operation: AttributeOperation) -> Self;
  ```
A modifier lent by [`LivingRef::visit_attribute_modifiers`].

```rust
pub struct AttributeModifierView<'a> {
    /// The canonical modifier id (`mymod:sprint_boost`), borrowed for this visit.
    pub id: &'a str,
    /// The amount the operation applies.
    pub amount: f64,
    /// How it applies.
    pub operation: AttributeOperation,
}
```

Whether an attribute modifier is saved with its entity
(`AttributeInstance.addPermanentModifier`) or lasts until the entity
unloads (`addTransientModifier`), as the modifiers of worn items and
effects do.

```rust
pub enum ModifierLifetime {
    /// Not saved: gone when the entity is saved and loaded again.
    Transient,
    /// Saved with the entity.
    Permanent,
}
```

A living entity's active effect (vanilla's `MobEffectInstance`), as
[`LivingRef::visit_effects`] reads each effect and as `add_effect` gives one: the
effect's load-owned [`EffectKey`],
the ticks left (-1 is infinite), the amplifier from 0, and the flags a
beacon-style effect carries: `ambient` (an ambient one gives no
particles), `visible` (whether its particles show) and `show_icon`
(whether the HUD and inventory list it).

```rust
pub struct ActiveEffect {
    /// The effect's load-owned registry key; `id.id(host)` borrows its canonical name if available.
    pub id: EffectKey,
    /// The ticks left; -1 is infinite.
    pub duration: i32,
    /// The amplifier, from 0.
    pub amplifier: i32,
    /// `MobEffectInstance.isAmbient`: an ambient effect shows no particles.
    pub ambient: bool,
    /// `MobEffectInstance.isVisible`: whether its particles show.
    pub visible: bool,
    /// `MobEffectInstance.showIcon`: whether the HUD and the inventory list
    /// it. Vanilla keeps it apart from `visible`.
    pub show_icon: bool,
}
```

#### Métodos de `ActiveEffect`

- Construct an effect with its duration, amplifier and visual flags, as
  ```rust
  pub fn new(id: EffectKey, duration: i32, amplifier: i32, ambient: bool, visible: bool, show_icon: bool, ) -> Self;
  ```
The answer to `mob_effect_applicable`: whether an effect can land on an
entity. An unanswered hook defers to the vanilla tag check; `Allow` and
`Deny` override it, as NeoForge's `MobEffectEvent.Applicable.Result`
does.

```rust
pub enum EffectApplicable {
    /// The effect lands, whatever the tags say.
    Allow,
    /// The effect is refused, whatever the tags say.
    Deny,
}
```

A vanilla `Mob`, narrowed from an entity with `host.mob(entity)`.

```rust
pub struct MobRef(pub(crate) EntityRef);
```

#### Métodos de `MobRef`

- The same entity as an entity handle.
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- The same entity as a living handle.
  ```rust
  pub fn living(self) -> LivingRef;
  ```
The player, or mobs of the given species: the class filter of a
[`GoalSpec::NearestTarget`] and of a [`GoalSpec::AvoidEntity`]. The
species ids are namespaced (`minecraft:zombie`); a bare id reads as
`minecraft:`'s, like the effects' ids.

```rust
pub enum MobFilter {
    /// The nearest player.
    Player,
    /// Mobs of these species (`Vec` of namespaced ids).
    Species(Vec<String>),
}
```

A vanilla AI goal, as a mob's `add_goal` and `add_target_goal` give one:
only the kinds Sunrise's own species code runs, with the vanilla
constructor's parameters (`MeleeAttackGoal(speed, followUnseen)`). Goals
with behavior of their own (a `MoveToBlockGoal` subclass's block test)
stay out: they take code, not parameters.

```rust
pub enum GoalSpec {
    /// `FloatGoal`: swim up in water or lava. Vanilla parameters: none.
    Float,
    /// `ClimbOnTopOfPowderSnowGoal`: jump onto powder snow. Parameters: none.
    ClimbOnTopOfPowderSnow,
    /// `PanicGoal(speed)`, or `TurtlePanicGoal(speed)` with `water_range`
    /// set: always head for water this far away, not only when on fire.
    Panic {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
        /// Search distance for water in blocks, as `TurtlePanicGoal`'s.
        water_range: Option<i32>,
    },
    /// `RandomStrollGoal(speed, interval)`; `water_avoiding` set to its
    /// probability makes `WaterAvoidingRandomStrollGoal`, `swim`
    /// `RandomSwimmingGoal`, `flying` `WaterAvoidingRandomFlyingGoal`.
    Stroll {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
        /// Ticks between tries; the goal starts with chance 1 in `interval` each tick.
        interval: i32,
        /// Probability, 0 to 1, of preferring a spot away from water.
        water_avoiding: Option<f32>,
        /// Swim around in water instead of walking.
        swim: bool,
        /// Pick flying destinations.
        flying: bool,
    },
    /// `LookAtPlayerGoal(range, probability, onlyHorizontal)`: the nearest
    /// player, the nearest mob with `mobs`, or only mobs of `only`'s
    /// species.
    LookAtPlayer {
        /// Distance in blocks the goal looks for something to watch.
        range: f32,
        /// Chance, 0 to 1, each tick that the goal starts.
        probability: f32,
        /// Turn the head only sideways, never up or down.
        only_horizontal: bool,
        /// Also watch the nearest mob, not only the nearest player.
        mobs: bool,
        /// A mob type id (`minecraft:cow`) that restricts the mobs watched to that species.
        only: Option<String>,
    },
    /// `RandomLookAroundGoal`. Vanilla parameters: none.
    RandomLookAround,
    /// `MeleeAttackGoal(speed, followUnseen)`.
    MeleeAttack {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
        /// Keep chasing a target the mob can no longer see.
        follow_unseen: bool,
    },
    /// `LeapAtTargetGoal(leapMotion)`.
    LeapAtTarget {
        /// The upward speed of the leap, in blocks per tick.
        yd: f32,
    },
    /// `AvoidEntityGoal(what, maxDist, walk, sprint)`: sprint away from
    /// `what` once it is closer than `max_dist`.
    AvoidEntity {
        /// Which entities the mob avoids.
        what: MobFilter,
        /// Distance in blocks within which the mob flees.
        max_dist: f32,
        /// Speed multiplier while fleeing at a distance.
        walk: f64,
        /// Speed multiplier while fleeing close by.
        sprint: f64,
    },
    /// `TemptGoal(speed, items, canScare)`: `items` are item ids
    /// (`minecraft:wheat`; a bare id reads as `minecraft:`'s).
    Tempt {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
        /// Item ids that tempt the mob.
        items: Vec<String>,
        /// Whether a moving player holding the item scares the mob off.
        can_scare: bool,
    },
    /// `BreedGoal(speed)`. An animal keeps it; other mobs refuse it.
    Breed {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
    },
    /// `FollowParentGoal(speed)`. An animal keeps it; other mobs refuse it.
    FollowParent {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
    },
    /// `FollowMobGoal(speed, stopDistance, areaSize)`.
    FollowMob {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
        /// Distance in blocks at which the mob stops following.
        stop: f32,
        /// Radius in blocks searched for a mob to follow.
        area: f32,
    },
    /// `RestrictSunGoal`. Vanilla parameters: none.
    RestrictSun,
    /// `FleeSunGoal(speed)`.
    FleeSun {
        /// Movement speed multiplier while the goal runs; 1.0 is the mob's normal speed.
        speed: f64,
    },
    /// `EatBlockGoal`. Vanilla parameters: none.
    EatBlock,
    /// `BreathAirGoal`. Vanilla parameters: none.
    BreathAir,
    /// `TryFindWaterGoal`. Vanilla parameters: none.
    TryFindWater,
    /// `NearestAttackableTargetGoal` (the target selector): hunt `prey`,
    /// checking every `interval` ticks, `must_see` (`mustSee`) and
    /// `must_reach` (`mustReach`).
    NearestTarget {
        /// Which entities the mob hunts.
        prey: MobFilter,
        /// Only pick a target the mob can see.
        must_see: bool,
        /// Only pick a target the mob can path to.
        must_reach: bool,
        /// Ticks between tries; the goal starts with chance 1 in `interval` each tick.
        interval: i32,
    },
    /// `HurtByTargetGoal`, `alert` as its `setAlert()`.
    HurtByTarget {
        /// Also alert nearby mobs of the same kind, as `setAlert()`.
        alert: bool,
    },
}
```

#### Métodos de `GoalSpec`

- The goal's kind id: the same snake_case spelling `goals` and
  ```rust
  pub fn id(&self) -> &'static str;
  ```
One goal of a mob's selector, as `goals` and `target_goals` read it.

This is a process-local observation and does not implement `Wire`.

```rust
pub struct MobGoalEntry {
    /// The goal's priority: a lower number preempts a higher one.
    pub priority: i32,
    /// The goal's kind id (see [`GoalSpec::id`]).
    pub id: &'static str,
    /// Whether the goal is running now.
    pub running: bool,
}
```

The ender dragon of the open world, narrowed with `host.dragon(entity)`.
It is also a [`MobRef`] and a [`LivingRef`].

```rust
pub struct DragonRef(pub(crate) EntityRef);
```

#### Métodos de `DragonRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- The same entity as a mob handle.
  ```rust
  pub fn mob(self) -> MobRef;
  ```
An ender dragon phase (`EnderDragonPhase`), in vanilla's order.

```rust
pub enum DragonPhase {
    /// Circling the end island (`DragonPhaseHoldingPattern`).
    HoldingPattern,
    /// Flying at a player and shooting fireballs.
    StrafePlayer,
    /// Flying toward the fountain to land.
    LandingApproach,
    /// Descending onto the fountain.
    Landing,
    /// Lifting off the fountain.
    Takeoff,
    /// Perched, breathing fire.
    SittingFlaming,
    /// Perched, looking for a target.
    SittingScanning,
    /// Perched, about to breathe.
    SittingAttacking,
    /// Charging a player in melee.
    ChargingPlayer,
    /// Dying, flying to the fountain.
    Dying,
    /// Hovering in place.
    Hover,
}
```

#### Métodos de `DragonPhase`

- The phase's vanilla id, as the `DragonPhase` tag and the synced data
  ```rust
  pub fn id(self) -> i32;
  ```
- The phase with a vanilla id (`EnderDragonPhase.getById`).
  ```rust
  pub fn from_id(id: i32) -> Option<Self>;
  ```
A dropped item entity of the open world, narrowed with `host.item_entity`.

```rust
pub struct ItemEntityRef(pub(crate) EntityRef);
```

#### Métodos de `ItemEntityRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- Read the live `ItemEntity.getItem` on the server, without copying the stack.
  ```rust
  pub fn with_stack<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
  ```
An experience orb of the open world (vanilla's `ExperienceOrb`), narrowed with
`host.experience_orb`.

```rust
pub struct ExperienceOrbRef(pub(crate) EntityRef);
```

#### Métodos de `ExperienceOrbRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
Why a write to an [`ExperienceOrbRef`] was refused.

```rust
pub enum ExperienceOrbWriteError {
    /// The handle is stale, removed, or temporarily held out of lookup.
    Stale,
    /// World access is unavailable, or the call ran on a client.
    Unavailable,
    /// The count is 0 or exceeds `i32::MAX` (vanilla `ExperienceOrb.count`, `ExtraCodecs.POSITIVE_INT`).
    InvalidCount,
}
```

Why a player's pickup of an item entity or orb was refused.

```rust
pub enum PickupError {
    /// The player or the item or orb handle is stale, removed, or temporarily held out of lookup,
    /// or the player is dead.
    Stale,
    /// World access is unavailable, or the call ran on a client.
    Unavailable,
    /// A transaction is open: the pickup cannot join one, as an abort could not undo it.
    InTransaction,
}
```

A display entity of the open world (`block_display`, `item_display` or
`text_display`), narrowed with `host.display`.

```rust
pub struct DisplayRef(pub(crate) EntityRef);
```

#### Métodos de `DisplayRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- Lends the current `ItemDisplay.getItemStack` without copying its components.
  ```rust
  pub fn with_item<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
  ```
A projectile of the open world (vanilla's `Projectile`), narrowed with
`host.projectile`: arrows, tridents (a player's too), firework rockets,
thrown items, fireballs, wind charges, skulls, shulker bullets and mods'
thrown types.

```rust
pub struct ProjectileRef(pub(crate) EntityRef);
```

#### Métodos de `ProjectileRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
A cast fishing hook of the open world (vanilla's `FishingHook`), narrowed
from an entity with `host.fishing_hook(entity)`. It does not narrow to a
[`ProjectileRef`]: a hook's owner is always the player who cast it.

```rust
pub struct FishingHookRef(pub(crate) EntityRef);
```

#### Métodos de `FishingHookRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
Where a fishing bobber outside water floats and fishes, as a mod answers
`fishing_medium`: lava, the void under an island, a cloud. In the block of
`surface` or below (its y under `floor(surface) + 1`) the bobber floats and
fishes as in still water; above it, it falls as anywhere else.

```rust
pub struct FishingMedium {
    /// The height the bobber floats at (world Y), as water's surface is. A value that is
    /// not finite is no medium.
    pub surface: f64,
    /// The loot table a catch from here rolls (`mymod:gameplay/void_fishing`); None rolls
    /// vanilla's `minecraft:gameplay/fishing`, and so does an id that is malformed or names
    /// no table the server has (with one warning naming the mod and the id). Read on the
    /// server; a client ignores it.
    pub loot_table: Option<String>,
    /// The ticks a fish takes to come, `[min, max]`: the wait is `min + nextInt(max - min +
    /// 1)` less the rod's Lure, with `min` raised to at least 1 and `max` to at least `min`.
    /// None keeps vanilla's 100 to 600. Read on the server; a client ignores it.
    pub lure_ticks: Option<[i32; 2]>,
}
```

A villager or wandering trader (vanilla's `AbstractVillager`, a `Merchant`),
narrowed from an entity with `host.merchant(entity)`. If a villager's saved
profession is unresolved, offers read empty and merchant mutations are
refused until its profession is available again; saved offers are retained.

```rust
pub struct MerchantRef(pub(crate) EntityRef);
```

#### Métodos de `MerchantRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
Which `Display` subclass an entity is.

```rust
pub enum DisplayKind {
    /// Block.
    Block,
    /// Item.
    Item,
    /// Text.
    Text,
}
```

#### Métodos de `DisplayKind`

- The entity type id: `minecraft:block_display`, `minecraft:item_display` or `minecraft:text_display`.
  ```rust
  pub fn entity_type(self) -> &'static str;
  ```
- The kind of an entity type id, or None for another entity type.
  ```rust
  pub fn from_entity_type(id: &str) -> Option<Self>;
  ```
`Display.BillboardConstraints`.

```rust
pub enum Billboard {
    /// Fixed.
    Fixed,
    /// Vertical.
    Vertical,
    /// Horizontal.
    Horizontal,
    /// Center.
    Center,
}
```

#### Métodos de `Billboard`

- `getSerializedName`: `fixed`, `vertical`, `horizontal` or `center`.
  ```rust
  pub fn name(self) -> &'static str;
  ```
- The constraint with that name, or None for one vanilla doesn't have.
  ```rust
  pub fn from_name(name: &str) -> Option<Self>;
  ```
`Display.TextDisplay.Align`.

```rust
pub enum TextAlignment {
    /// Center.
    Center,
    /// Left.
    Left,
    /// Right.
    Right,
}
```

#### Métodos de `TextAlignment`

- `getSerializedName`: `center`, `left` or `right`.
  ```rust
  pub fn name(self) -> &'static str;
  ```
A display's `Transformation`: a translation, a left rotation, a scale and a
right rotation. Quaternions are `[x, y, z, w]`.

```rust
pub struct Transformation {
    /// The offset in blocks.
    pub translation: [f32; 3],
    /// The rotation applied after the scale, as a quaternion (x, y, z, w).
    pub left_rotation: [f32; 4],
    /// The scale on each axis.
    pub scale: [f32; 3],
    /// The rotation applied before the scale, as a quaternion (x, y, z, w).
    pub right_rotation: [f32; 4],
}
```

`ProjectileDeflection`: how `ProjectileRef::deflect` turns a projectile.

```rust
pub enum Deflection {
    /// `REVERSE`: backwards at `-power / 2` of the speed, turned about 180
    /// degrees by a random amount.
    Reverse,
    /// `AIM_DEFLECT`: along the deflecting entity's look.
    AimDeflect,
    /// `MOMENTUM_DEFLECT`: along the deflecting entity's movement.
    MomentumDeflect,
}
```

Why a projectile's pierce level is unavailable.

```rust
pub enum PierceLevelError {
    /// The host is not a logical server.
    WrongSide,
    /// The projectile handle is stale or unavailable.
    Stale,
    /// The projectile has no arrow state.
    NotArrow,
}
```

Why a player's collision exclusions were not set (`EntityRef::set_collision_exclusions`,
`ClientHost::set_collision_exclusions`). The boxes the player had stay.

```rust
pub enum CollisionExclusionsError {
    /// The handle is stale, or a client has no player of its own.
    Stale,
    /// The entity is not a player: only players keep collision exclusions.
    NotAPlayer,
    /// A coordinate that is NaN or infinite.
    NotFinite,
    /// A box whose minimum is above its maximum on an axis.
    Inverted,
}
```

Why a client's hotbar selection was not made (`ClientHost::select_hotbar_slot`). The
selection the player had stays.

```rust
pub enum HotbarSlotError {
    /// The client shows no world, or has no player of its own.
    NoWorld,
    /// A slot above 8: vanilla's range is 0 to 8, and the server ignores others.
    OutOfRange {
        /// The slot the caller asked for.
        slot: u8,
    },
    /// The number keys do nothing for the local player, as for a spectator (its keys open
    /// the spectator menu instead).
    Refused,
}
```

A vanilla `AbstractMinecart`, narrowed from an entity with `host.minecart(entity)`.

```rust
pub struct MinecartRef(pub(crate) EntityRef);
```

#### Métodos de `MinecartRef`

- The same entity as an [`EntityRef`].
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
Which minecart an entity is: one per vanilla `AbstractMinecart` subclass.

```rust
pub enum MinecartKind {
    /// `Minecart`.
    Rideable,
    /// `MinecartChest`.
    Chest,
    /// `MinecartFurnace`.
    Furnace,
    /// `MinecartTNT`.
    Tnt,
    /// `MinecartHopper`.
    Hopper,
    /// `MinecartCommandBlock`.
    CommandBlock,
    /// `MinecartSpawner`.
    Spawner,
}
```

`ChatVisiblity`: which chat a client shows.

```rust
pub enum ChatVisibility {
    /// All chat.
    Full,
    /// Only system messages and commands.
    System,
    /// No chat.
    Hidden,
}
```

`HumanoidArm`: a player's main hand.

```rust
pub enum MainHand {
    /// The left hand.
    Left,
    /// The right hand.
    Right,
}
```

A player's client options, as `ServerboundClientInformationPacket` carries them
(vanilla's `ClientInformation`). Raw ids map as vanilla's `ByIdMap` does: chat
visibility and particle status wrap (`floorMod(id, 3)`), the main hand reads an
unknown id as left.

```rust
pub struct ClientInfo {
    /// The client's language code, such as `en_us`.
    pub language: String,
    /// The client's view distance in chunks.
    pub view_distance: i8,
    /// Which chat the client shows.
    pub chat_visibility: ChatVisibility,
    /// Whether the client shows chat colours.
    pub chat_colors: bool,
    /// Skin layer bits (`PlayerModelPart`).
    pub model_customisation: u8,
    /// The player's main hand.
    pub main_hand: MainHand,
    /// Whether the client asked for filtered text.
    pub text_filtering: bool,
    /// Whether the player shows in the server list sample.
    pub allows_listing: bool,
    /// How many particles the client draws.
    pub particle_status: ParticleStatus,
}
```

Why a mod removes an entity (`Entity.RemovalReason`): the two reasons
that destroy it. The unloading and dimension-change reasons belong to the
game.

```rust
pub enum RemovalReason {
    /// `KILLED`: a mob's effects that act on removal run.
    Killed,
    /// `DISCARDED`, as `Entity.discard`.
    Discarded,
}
```

An online player in one open server world, keyed by UUID.
This is the player's identity, not a particular body: handles for the same
player stay equal across respawn. Respawning does not invalidate a handle.
A nested guest turn cannot re-enter a player active in an outer turn;
operations requiring that player's swapped state report them unavailable.

```rust
pub struct PlayerRef {
    pub(crate) entity: EntityRef,
    pub(crate) uuid: u128,
}
```

#### Métodos de `PlayerRef`

- The same player as an entity handle.
  ```rust
  pub fn entity(self) -> EntityRef;
  ```
- The player's UUID.
  ```rust
  pub fn uuid(self) -> u128;
  ```
- Read the player's current inventory by vanilla `Inventory.getItem` numbers: 0 to 35
  ```rust
  pub fn with_inventory<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(InventoryView<'a>) -> R, ) -> Option<R>;
  ```
- Read the player's ender chest by vanilla slot number, 0 to 26, the `Slot` numbers
  ```rust
  pub fn with_ender_chest<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(InventoryView<'a>) -> R, ) -> Option<R>;
  ```
The collision flags left by a player's last `Entity.move`.

```rust
pub struct CollisionFlags {
    /// Movement hit a wall or another horizontal obstruction.
    pub horizontal: bool,
    /// The horizontal collision only slightly changed the movement direction.
    pub minor_horizontal: bool,
    /// Movement was stopped vertically, by a floor or a ceiling.
    pub vertical: bool,
    /// The vertical collision stopped downward movement.
    pub vertical_below: bool,
}
```

#### Métodos de `CollisionFlags`

- Build a snapshot of the collision flags retained by a move.
  ```rust
  pub const fn new(horizontal: bool, minor_horizontal: bool, vertical: bool, vertical_below: bool, ) -> Self;
  ```
A player's food data.

```rust
pub struct PlayerFood {
    /// The food level, 0 to 20.
    pub level: i32,
    /// The saturation, up to the food level.
    pub saturation: f32,
    /// The exhaustion; the game takes a saturation or food point at 4.
    pub exhaustion: f32,
}
```

A player's borrowed game profile (authlib's `GameProfile`): UUID, name and login
properties, such as `textures` (the skin) when available. A custom test host can lend one using
`mod_api::testing::GameProfileFixture` with the `testing` feature enabled.

```rust
pub struct GameProfile<'a> {
    /// The player's UUID.
    pub uuid: u128,
    /// The player's name, borrowed from the host.
    pub name: &'a str,
    properties: &'a [AccountProperty],
}
```

#### Métodos de `GameProfile`

- Read the profile's properties in login order without copying the text.
  ```rust
  pub fn properties(&self) -> impl ExactSizeIterator<Item = ProfileProperty<'a>>+ use<'a>;
  ```
One borrowed property of a [`GameProfile`] (authlib's `Property`).

```rust
pub struct ProfileProperty<'a> {
    /// The property's name, such as `textures`.
    pub name: &'a str,
    /// Its value, as the session server sent it (base64 for `textures`).
    pub value: &'a str,
    /// The session server's signature, when the value is signed.
    pub signature: Option<&'a str>,
}
```

Why [`PlayerRef::open_mod_menu`], [`PlayerRef::open_chest_menu`], or
[`PlayerRef::open_ender_chest`] opened nothing.

```rust
pub enum OpenMenuError {
    /// The menu type is not a content mod's (`data/<id>/sunrise/menu/`).
    NotModMenu,
    /// A menu with `owned_slots` also declares a crafting grid.
    OwnedSlotsWithCrafting,
    /// The menu type declares `player_equipment`, whose slots only a block's menu shows.
    PlayerEquipmentWithoutBlock,
    /// A speculative quick move or merchant action still owns a window.
    /// An ordinary `menu_clicked` callback does not cause this refusal.
    ClickInProgress,
    /// The player is stale, dead, disconnecting, has no supported client, or their turn
    /// is unavailable for the open veto. Also returned by a host without a game.
    PlayerUnavailable,
    /// The extra data exceeds the negotiated budget (vanilla's 1 MiB clientbound
    /// custom payload limit minus the revision-specific envelope header).
    TooLarge,
    /// The title could not cross to the game.
    Title(crate::text::TextFormError),
    /// The initial data must contain exactly the menu type's `data_slots` values.
    DataCountMismatch,
    /// The title cannot be encoded as vanilla network NBT.
    TitleNotEncodable,
    /// One of the stacks was refused at the game's item conversion boundary.
    Stack(StackWriteError),
}
```

Why [`PlayerRef::send_ping`] did not queue a play ping.

```rust
pub enum PlayerPingRefusal {
    /// The handle no longer identifies a player on this server.
    Stale,
    /// The player has no open play connection of their own.
    NoConnection,
    /// The ping could not be encoded or admitted to the outbound queue or transaction batch.
    SendFailed,
}
```

Why [`PlayerRef::respawn`] respawned nobody. Nothing changed when one comes back; the checks
run in the order the variants are listed.

```rust
pub enum RespawnRefusal {
    /// The call was made on a client; the respawn is the server's.
    Client,
    /// A player's state is swapped in (the call came from inside a player's hook, such as a
    /// command or a packet handler); call it from `server_tick`.
    InPlayerHook,
    /// The handle no longer identifies a player on this server: it is stale, or they left.
    Stale,
    /// The player has no connection of their own to press Respawn on: a fake player, or the
    /// world's own player in a single-player world.
    NoConnection,
    /// The player has health above 0 and has not won the game: the case the Respawn button
    /// ignores. A player who has won the game (the End poem is showing) is respawned even
    /// alive, as the button does.
    Alive,
}
```

Where a player would respawn now, as [`PlayerRef::respawn_target`] finds it: the transition
`ServerPlayer.findRespawnPositionAndUseSpawnBlock(false, DO_NOTHING)` gives.

```rust
pub struct RespawnTarget {
    /// The level: the respawn point's, or the world spawn's (`MinecraftServer.findRespawnDimension`).
    pub level: LevelRef,
    /// The feet position in that level.
    pub position: [f64; 3],
    /// The yaw the player faces: toward the bed or anchor, else the world spawn's.
    pub yaw: f32,
    /// The pitch the player faces: level at a bed or anchor, else the world spawn's.
    pub pitch: f32,
    /// The player had a respawn point whose bed or anchor no longer gives a position
    /// (`TeleportTransition.missingRespawnBlock`): the target is the world spawn, and a respawn
    /// there would tell them `block.minecraft.spawn.not_valid`.
    pub missing_respawn_block: bool,
}
```

Why [`PlayerRef::respawn_target`] found no target now. The checks run in the order the
variants are listed.

```rust
pub enum RespawnTargetUnavailable {
    /// The handle no longer identifies a player on this server: it is stale, or they left.
    Stale,
    /// A player's state is swapped in (the call came from inside a player's hook, such as a
    /// command or a packet handler) and the target is in a level not in place, which the call
    /// would have to put in place to read; call it from `server_tick`.
    InPlayerHook,
    /// The world spawn's column search (`PlayerSpawnFinder`) waits for a chunk to load, as the
    /// End exit's search does; the call asked for it. Ask again on a later tick.
    Loading,
}
```

Why [`MenuRef::set_items`] replaced nothing. Nothing is sent when one comes back.

```rust
pub enum MenuItemsRefusal {
    /// The call was made on a client; menus are the server's.
    Client,
    /// The menu's player is not online and placed.
    NoPlayer,
    /// The handle does not name the player's open [`PlayerRef::open_chest_menu`] or
    /// [`PlayerRef::open_mod_menu`] window: a stale handle, a menu the game opened (a chest, a
    /// trade), or the inventory menu.
    NotOpen,
    /// One of the stacks was refused at the game's item conversion boundary: an item the world
    /// lacks, a count or damage the item does not allow.
    Stack(StackWriteError),
    /// The window owns its slots. Write them through [`ItemPlace::MenuSlot`](crate::ItemPlace::MenuSlot).
    OwnedSlots,
    /// The call is not available in this phase or host state.
    Unavailable,
}
```

A player's experience (`Player.experienceLevel`, `experienceProgress`,
`totalExperience`).

```rust
pub struct PlayerExperience {
    /// The experience level.
    pub level: i32,
    /// Progress toward the next level, from 0 to 1.
    pub progress: f32,
    /// The total experience points.
    pub total: i32,
}
```

#### Métodos de `ApplyEffectTickEvent`

- `LivingEntity.hasEffect`: whether the holder currently has `effect`.
  ```rust
  pub fn has_effect(&self, effect: crate::EffectKey) -> bool;
  ```
- Queue `LivingEntity.heal` on the holder.
  ```rust
  pub fn heal(&mut self, amount: f32);
  ```
- Queue damage of a registered damage type on the holder: a vanilla
  ```rust
  pub fn hurt(&mut self, damage_type: &str, amount: f32);
  ```
- Queue food exhaustion; a non-player holder ignores it.
  ```rust
  pub fn add_exhaustion(&mut self, amount: f32);
  ```
- Queue `FoodData.eat`; a non-player holder ignores it.
  ```rust
  pub fn eat(&mut self, nutrition: i32, saturation_modifier: f32);
  ```
A player's server-side abilities (`Abilities`).

```rust
pub struct PlayerAbilities {
    /// Takes no damage.
    pub invulnerable: bool,
    /// Is flying now.
    pub flying: bool,
    /// May start flying.
    pub may_fly: bool,
    /// Breaks blocks at once and uses no items (creative).
    pub instabuild: bool,
    /// May break and place blocks.
    pub may_build: bool,
    /// The flying speed.
    pub fly_speed: f32,
    /// Walking speed (`Abilities.walkingSpeed`, vanilla's 0.1).
    pub walk_speed: f32,
}
```

What a fake player does in `PlayerRef::perform_action`: a player's own action, run through
the game's path for it, as a client's packet is. Its answer is an [`ActionOutcome`], or an
[`ActionRefused`] when none of it ran.

```rust
pub enum PlayerAction {
    /// Use the item in `hand` on the block at `pos`, clicked at `hit`
    /// (`ServerPlayerGameMode.useItemOn`): the block's use, then the item's `useOn`, which
    /// places a block item.
    UseOn {
        /// The hand whose item is used.
        hand: Hand,
        /// The block clicked (`BlockHitResult.getBlockPos`).
        pos: [i32; 3],
        /// Where on it.
        hit: BlockHit,
    },
    /// Use the item in `hand` in the air (`ServerPlayerGameMode.useItem`).
    UseItem {
        /// The hand whose item is used.
        hand: Hand,
    },
    /// Interact with `target` using one hand (`Player.interactOn`), without falling back to
    /// using the item in the air when the entity passes the click.
    InteractOn {
        /// The hand whose item is used.
        hand: Hand,
        /// The entity clicked, in the fake's level.
        target: EntityRef,
        /// The hit relative to the entity's origin, as in an entity interaction packet.
        location: [f64; 3],
    },
    /// Attack `target` with the main hand (`ServerGamePacketListenerImpl.handleInteract`'s
    /// ATTACK, then `Player.attack`): a player, a mob or another entity, or a fireball, a wind
    /// charge or a shulker bullet turned back. Mobs don't take the fake as the player to answer.
    Attack {
        /// What is hit, in the fake's level.
        target: EntityRef,
    },
    /// Break the block at `pos` at once (`ServerPlayerGameMode.destroyBlock`), with the game
    /// mode's and the held tool's rules, the tool's wear and the drops, and no digging time:
    /// a mod that digs over time counts the progress itself. Outside creative, a block no
    /// digging breaks (destroy time -1, such as bedrock) stays.
    BreakBlock {
        /// The block broken.
        pos: [i32; 3],
    },
}
```

Temporary state for [`PlayerRef::perform_action_scoped`]. The existing fake acts in
survival with a fresh standing body, holding only `stack` in its main hand; its persistent
body, items, look, secondary-use state and action timers are restored afterwards.

```rust
pub struct PlayerActionSetup {
    /// The main-hand stack, or `None` for an empty hand.
    pub stack: Option<ItemStack>,
    /// Eye position in world coordinates, using the standing eye height (1.62).
    pub eye: [f64; 3],
    /// Vanilla yaw in degrees.
    pub yaw: f32,
    /// Vanilla pitch in degrees.
    pub pitch: f32,
    /// Secondary use, as when holding sneak; this does not change the standing eye height.
    pub secondary_use: bool,
    /// Start with a full attack charge: with the stack in hand, the attack-strength ticker is
    /// set so that `getAttackStrengthScale(0.5)` is 1.0, and the fake's own ticker comes back
    /// afterwards with its other action timers. Only [`PlayerAction::Attack`] reads it. A stack
    /// that leaves no attack speed never charges, as in vanilla.
    /// `false` by default; set it by assignment: `setup.full_attack_charge = true;`.
    pub full_attack_charge: bool,
}
```

#### Métodos de `PlayerActionSetup`

- A scoped survival setup with the supplied main-hand stack and viewpoint.
  ```rust
  pub fn new(stack: Option<ItemStack>, eye: [f64;3], yaw: f32, pitch: f32, secondary_use: bool, ) -> Self;
  ```
Tooltip color semantics for an attribute change.

```rust
pub enum Sentiment {
    /// Increasing values are beneficial.
    #[default]
    Positive,
    /// Increasing values are harmful.
    Negative,
    /// Changes are neutral.
    Neutral,
}
```

Why an entity physically moves (`Entity.move`'s `MoverType`, the
`entity_move` hook of #2308/#2414): itself, the player behind a position
packet, a piston, a shulker box lid, a shulker mob's opening lid. Boats
and minecarts pass `SelfMovement`, as vanilla's own kinds do; `Player` is
the server packet sites only.

```rust
pub enum MoveCause {
    /// `MoverType.SELF`: the body's own tick, travel or packet follow-up.
    SelfMovement,
    /// `MoverType.PLAYER`: the server applying a player's position or vehicle
    /// packet.
    Player,
    /// `MoverType.PISTON`: a moving piston block pushes the body.
    Piston,
    /// `MoverType.SHULKER_BOX`: a shulker box's opening lid pushes it away.
    ShulkerBox,
    /// `MoverType.SHULKER`: a shulker mob's opening lid pushes it away.
    Shulker,
    /// Sunrise's own: a moving collider (an entity's `set_collider`) carries a body standing on
    /// it or shoves a body in the swept path of its translation and rotation, after the level's
    /// entities tick. Vanilla has no such mover.
    Carried,
}
```

The `LivingEntity.travel` branch a living body is about to run. Replacing
the travel input or velocity does not change the branch.

```rust
pub enum TravelMode {
    /// `LivingEntity.travelInAir`: the ordinary ground-and-air branch.
    Air,
    /// `LivingEntity.travelInFluid` with water: swimming.
    Water,
    /// `LivingEntity.travelInFluid` with lava.
    Lava,
    /// `LivingEntity.travelFallFlying`: gliding.
    Glide,
    /// The flying branch (`Player` abilities flying or a mob's flight).
    Flying,
    /// Move using the existing velocity alone, as squid do in and out of water.
    VelocityOnly,
}
```

How a declared attribute's modifier lines read on item tooltips: NeoForge's
`RangedAttribute`, `PercentageAttribute` and `BooleanAttribute`.

```rust
pub enum AttributeDisplay {
    /// Added values as numbers, multiplied ones as percentages: vanilla's.
    #[default]
    Ranged,
    /// Added values as percentages too: `+0.05` reads `+5%`.
    Percentage,
    /// On or off: an added value above zero reads enabled, any other disabled.
    Boolean,
}
```

How a declared attribute's tooltip lines read beyond their colour (NeoForge's
`IAttributeExtension`). The default reads as vanilla's attributes do.

```rust
pub struct AttributeTooltip {
    /// How its modifier amounts read.
    pub display: AttributeDisplay,
    /// The namespaced id of the attribute's base modifier (`getBaseId`): a modifier with this
    /// id reads as the green total of the player's base value and its amount, as
    /// `minecraft:base_attack_damage` does for attack damage. Without a player (recipe search)
    /// it reads as a plain line.
    pub base_modifier: Option<String>,
}
```

Why a move-control wish was refused. The previous wish stays unchanged.

```rust
pub enum WantedPositionError {
    /// The host has no game backend (for example, a mod test double).
    Unavailable,
    /// A coordinate is NaN or infinite.
    NonFinitePosition,
    /// The speed is NaN or infinite. Finite negative speeds are accepted.
    NonFiniteSpeed,
}
```

`InteractionHand`.

```rust
pub enum Hand {
    /// The entity's primary hand (`InteractionHand.MAIN_HAND`).
    Main,
    /// The entity's secondary hand (`InteractionHand.OFF_HAND`).
    Off,
}
```
