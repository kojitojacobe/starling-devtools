# Hooks: Seres Vivos

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `armor_hurt`, `can_eat`, `consume_effect`, `effect_particle_modification`, `living_breathe`, `living_change_target`, `living_conversion_post`, `living_conversion_pre`, `living_damage_post`, `living_damage_pre`, `living_death`, `living_death_message`, `living_death_post`, `living_death_protection`, `living_destroy_block`, `living_drops`, `living_drown`, `living_entity_use_item_finish`, `living_entity_use_item_start`, `living_entity_use_item_stop`, `living_entity_use_item_tick`, `living_equipment_change`, `living_experience_drop`, `living_fall`, `living_flying_speed`, `living_get_projectile`, `living_heal`, `living_incoming_damage`, `living_jump`, `living_jump_power`, `living_knockback`, `living_shield_block`, `living_speed`, `living_travel`, `living_travel_moved`, `living_use_totem`, `mob_effect_added`, `mob_effect_applicable`, `mob_effect_expired`, `mob_effect_remove`

### `armor_hurt`

Armor is about to take durability damage from a hit (NeoForge's
`ArmorHurtEvent`, vanilla's `LivingEntity.doHurtEquipment`): once per
hit, for the pieces that would wear, and first for the helmet alone when a
falling block hits a player (`hurtHelmet`). `entity` is the wearer's entity id,
`player` its UUID (None for a mob), `kind` its type and `source` the hit's
damage type (`causing` and `direct` are 0: the hit does not carry them here). Each entry has
its `slot`, the `stack`, the `damage` vanilla worked out and a
`new_damage` a mod may change (0 for none; Unbreaking is applied
after). Canceling means no armor damage. A server player's `feet`,
`legs`, `chest` and `head`; a mob's `body` (a horse's armor).
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn armor_hurt(&self, host: &mut dyn ServerHost, event: &mut ArmorHurtEvent<'_>) -> Flow;

pub struct ArmorHurtEvent {
    pub player: Option < u128 >,
    pub entity: u32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub entries: & 'a mut Vec < mod_api :: ArmorHurt >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `can_eat`

`Player.canEat`, from `Consumable.canConsume` when eating starts
and block interaction eligibility for cake and candle cake.
`player` is the eater: the acting server player (including a LAN guest)
or the local player whose use the client predicts. Read their effects
through `host.living(player.entity())`.
For food items, `stack` is the food being consumed. For cake and candle
cake, `stack` is `None` regardless of the held item. Vanilla computes
eligibility with always-eat false for cake, or the stack's food component
for food. `vanilla_can_eat` is that answer (creative, always-eat, or
hungry). Answer `Some(false)` to refuse the food,
`Some(true)` to let a full player eat; `can_eat` left `None` keeps
`vanilla_can_eat`. Both sides (the client starts eating as the
server does), so answer from the stack and the player alone.
Not asked without a resident eater or an open lifecycle epoch; vanilla's
answer stands during those world/login lifecycle gaps.
Side: both.

Return `Some` to set `can_eat`; the first mod returning `Some` wins.

```rust
fn can_eat(&self, host: &dyn Host, event: &mut CanEatEvent<'_>) -> Option<bool>;

pub struct CanEatEvent {
    pub player: PlayerRef,
    pub stack: Option < & 'a ItemStack >,
    pub vanilla_can_eat: bool,
}
```

### `consume_effect`

A custom entry of the stack's effective `consumable`, in list order,
interleaved with built-in effects. `stack` is the read-only snapshot
before consumption shrinks it, including components. `user` is the
player or mob consuming the stack. The kind's subscriber
is bound when the definition is decoded. Nested applications run in call
order, including another entry of the same kind. A panic in the callback
disables that callback for the session; later effects still run. An unwind
from delegated engine work propagates without disabling the calling
consume callback. Other listeners keep their own containment policy.
Register a custom kind's save codec and Wire value with
`Registrar::register_consume_effect_type` before placing it in a stack
that will be sent to a client. A registered kind's `data` holds the
canonical fields returned by its save codec, with their exact NBT types.
Side: server.

```rust
fn consume_effect(&self, host: &mut dyn ServerHost, event: &mut ConsumeEffectEvent<'_>);

pub struct ConsumeEffectEvent {
    pub kind: & 'a str,
    pub data: & 'a sunrise_core :: nbt :: Tag,
    pub stack: & 'a ItemStack,
    pub user: mod_api :: EntityRef,
}
```

### `effect_particle_modification`

NeoForge's `EffectParticleModificationEvent`, vanilla's `LivingEntity.updateSynchronizedMobEffectParticles`: asked for each active effect `effect` of the living entity `entity` (a [`LivingRef`], a mob or a player), the ones vanilla hides included, as the server is about to send their swirls in its synched data (`DATA_EFFECT_PARTICLES`, `DATA_EFFECT_AMBIENCE_ID`). `original_particle` is vanilla's for the effect: an `entity_effect` in its colour (alpha 38 of 255 when ambient), the omens' own particles. `particle` starts as it: replace it, or set it to `None` to go back to the original. `visible` starts as the effect's own: set it to show a hidden effect's swirl or hide a visible one. The visible effects' particles are sent in the order the effects are kept; particles that need a block state, and item, trail and vibration particles, can't be sent and are left out. A mod's own particle (`ParticleOptions::simple` with its registered `ParticleKey`) goes only to Sunrise clients: the others get the list without it. Whether the swirls are ambient (drawn fainter and rarer) follows from the answers as vanilla's `areAllEffectsAmbient` does: a visible effect that is not ambient makes it false, an effect a mod made visible counts as visible and one it hid doesn't, and it is true when none is visible. Asked when the entity's effects change (one is added, removed, or changes its amplifier, visibility or ambience), as vanilla recomputes them only then, and only while a mod listens; the answers are sent until the next change. The window's own player draws its swirls from its own effects, not from these answers. Server-side.
Side: server.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn effect_particle_modification(&self, host: &dyn Host, event: &mut EffectParticleModificationEvent<'_>);

pub struct EffectParticleModificationEvent {
    pub entity: LivingRef,
    pub effect: & 'a ActiveEffect,
    pub original_particle: & 'a ParticleOptions,
    pub particle: & 'a mut Option < ParticleOptions >,
    pub visible: bool,
}
```

### `living_breathe`

An entity's breathing this tick (`LivingBreatheEvent`, posted from
`LivingEntity.baseTick` every tick for a living entity with the generic
air logic): `entity` is the player or mob. `can_breathe`, `consume` and
`refill` come in as Sunrise does it (a mod-free game changes nothing); set
them to change this tick. With `can_breathe` the air rises by `refill`, up
to its maximum (`entity_max_air_supply`: 300 for every entity except
dolphins, which have 4800); a dolphin's vanilla `refill` is its maximum
minus its current air. Without breath, air falls by `consume`, and at -20
it is set to 0 and the entity takes 2 drowning damage. Negative amounts
count as 0. Asked on servers for players and mobs. A water animal,
axolotl or nautilus comes in with its own air logic's answer: where it
breathes (water, or rain for an axolotl) `can_breathe` and a `refill` to
its full air; elsewhere no breath and `consume` 1. Running out deals its
own damage (drowning, or drying out).

The listener has the entity's level and can read its air
(`entity_air_supply`), its equipment and the block it stands in, and
write items, attachments and criteria. What it writes before the air
update is committed with it. The game then applies the answer to the air
the entity had when the listener was called: if the entity has gone, died
or had its air changed in the meantime, it refuses (never recomputes),
the air is left as the listener left it, and the writes of the listener
that go through the transaction (inventory edits through `ItemPlace::edit`)
are rolled back. A criterion a listener granted stays granted: criteria are
granted at once, not through the transaction. Mod effects that this
tick's air update causes (drowning, drying out) are not part of the call.
Side: server.

```rust
fn living_breathe(&self, host: &mut dyn ServerHost, event: &mut LivingBreatheEvent);

pub struct LivingBreatheEvent {
    pub entity: mod_api :: LivingRef,
    pub can_breathe: bool,
    pub consume: i32,
    pub refill: i32,
}
```

### `living_change_target`

A mob is about to change its target. `original_target` is the target
requested by the game, or none when it is clearing the target.
`new_target` starts as that value; a listener can redirect or clear it.
Set `cancel` to retain the mob's existing target. `is_brain` identifies
a brain-driven target change; false identifies a goal or other mob target
setter. Handles may be read through the host. During the lifted mob tick
pass, the scoped view reads the ticking mob directly and peers from the
tick snapshot: an already-ticked peer exposes post-turn state, and a
not-yet-ticked peer pre-turn state. A mob spawned during that pass does
not resolve in the scoped view until the next pass. Removed mobs do not
resolve; dead-but-present mobs are distinct from removed mobs. Outside
this scoped tick path, dispatch reads the entities available in the game
host rather than this snapshot.
A stale or invalid replacement, including a fake player, is refused.
Authoritative server only. When piglins turn on a player who took guarded
gold, the game reads the end of its mob list again at each step and finds each
piglin again by its entity id after the hook; a piglin that is removed is
skipped.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_change_target(&self, host: &dyn Host, event: &mut LivingChangeTargetEvent<'_>) -> Flow;

pub struct LivingChangeTargetEvent {
    pub mob: MobRef,
    pub original_target: Option < LivingRef >,
    pub new_target: & 'a mut Option < LivingRef >,
    pub is_brain: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_conversion_post`

A mob converted into another type (NeoForge's
`LivingConversionEvent.Post`): `converted` replaces `entity`. Fires
after the finalized new mob joined the level and before the old mob
is removed, for the conversions `living_conversion_pre` tells.
Side: server.

```rust
fn living_conversion_post(&self, host: &mut dyn ServerHost, event: &mut LivingConversionPostEvent<'_>);

pub struct LivingConversionPostEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub converted: u32,
    pub converted_kind: & 'a str,
}
```

### `living_conversion_pre`

A mob is about to convert into another type (NeoForge's
`LivingConversionEvent.Pre`, vanilla's `Mob.convertTo`): a zombie
drowning, a piglin or hoglin in the Overworld, a tadpole growing, a
mooshroom sheared by a dispenser, a pig or villager struck by
lightning. `outcome` is the new type. Set `cancel` to keep the mob as
it is; a drowning zombie starts its timers again. Not told: a
mooshroom a player shears, a zombie villager's cure, a villager turned
by a zombie.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_conversion_pre(&self, host: &mut dyn ServerHost, event: &mut LivingConversionPreEvent<'_>) -> Flow;

pub struct LivingConversionPreEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub outcome: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_damage_post`

NeoForge's `LivingDamageEvent.Post`: entity `entity` of type `kind` has been hurt by the
hit `container` (a read-only live [`DamageContainerView`]) describes, with its final
values (health damage, the reductions, the post-attack invulnerability ticks). It fires
once for every hit that passed `living_incoming_damage` and the invulnerability cooldown,
at the end of `hurtServer`: after the hurt sounds and after that hit's death processing
(even if vetoed) or totem protection, before the hurt caller resumes. The next hazard,
poison application or rider's hit sees the preceding hit already completed. It is not
delayed to the next tick or the end of a player's turn. A queued mob effect's hurt
finishes before the next action; a dolphin's dry-out hurt finishes before the land hop.
A bee's drowning hurt finishes before it checks stinger expiry; an expiry hurt finishes
before nectar and anger bookkeeping and movement controls.
A server player's landing hurt finishes before the landing's `HIT_GROUND` and fall reset,
and before the next accepted move. A mob landing in its own tick finishes its hurt before
the fall reset, movement restitution, travel's collision hurt or a later goal. This
includes a `BreathAir` move from either selector and a dolphin following a rider.
A pufferfish sting on a mob finishes the hit before applying poison or starting the
next sting, and before the fish's own `entity_tick_post`.
A projectile hit finishes before its enchantment effects, levitation or a follow-up
explosion. Each mount or passenger's hurt finishes before the fall routine continues
to the next hit: a horse is hurt before its riders.
`container.inflicted()` is the amount before absorption;
`container.health_damage()` is the amount applied to health. A hit that took no
health (a shield, absorption, armor or a `living_damage_pre` listener took it all) fires
it too, with `container.health_damage()` 0. `container.should_cause_side_effects()`
carries `hurtServer`'s fresh-hit decision (`shouldCauseSideEffects`): false for a stronger
hit inside the cooldown unless its source bypasses it, independent of the final damage
or modded invulnerability ticks. It only listens. It can't write the
entity or the world's blocks: the host (`HitHost`) gives the hit's random and level
attachments, level sounds, and the own random of the entities the hit lends.
Side: server.

```rust
fn living_damage_post(&self, level: &mut dyn HitHost, event: &mut LivingDamagePostEvent<'_>);

pub struct LivingDamagePostEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub container: mod_api :: DamageContainerView < 'a >,
}
```

### `living_damage_pre`

NeoForge's `LivingDamageEvent.Pre`: `LivingEntity.actuallyHurt` of entity `entity` of
type `kind` (`minecraft:player`, `minecraft:zombie`) by `source` (named as
`native_living_incoming_damage` names it) has taken armor and magic, and the absorption
hearts are next: `container` is a live mutable borrow of the hit's damage container;
it holds the damage it started with, what it is now (`new_damage`, which may be 0) and
each reduction so far (armor, enchantments, mob effects). Change its
`new_damage` to change what is inflicted before absorption, not what `lastHurt` remembers
for the cooldown. Set its post-attack invulnerability ticks to change the cooldown itself,
or use `add_reduction_modifier` for subsequent stages (such as `Reduction::Absorption`).
The setters refuse negative damage, NaN damage and negative ticks without changing the hit.
Pre fires for players, mobs and the ender dragon; a wolf whose armor takes the hit and
armor stands do not fire it. The host is the hit's (`HitHost`): its blocks, random and own
attachments, level sounds, and the own random of the entities the hit lends; the hurt entity
is in the middle of its hit.
Side: server.

```rust
fn living_damage_pre(&self, level: &mut dyn HitHost, event: &mut LivingDamagePreEvent<'_>);

pub struct LivingDamagePreEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub container: mod_api :: DamageContainer < 'a >,
}
```

### `living_death`

A mob or server player is about to die (NeoForge's `LivingDeathEvent`,
vanilla's `LivingEntity.die`): its health has run out, and the loot,
experience and death message have not run. `entity` is its id and
`kind` its type (`minecraft:zombie`, `minecraft:player`). `source` and
`weapon` are the complete killing blow, as `living_incoming_damage` saw
it, including the causing player, direct projectile and weapon components.
A server player's lethal fall is heard on the landing body before its fall distance is reset.
A lethal pufferfish sting is heard before the fish applies that sting's poison or stings
the next mob. A projectile's killing blow is heard before on-hit follow-ups;
a mount or passenger's killing blow is heard before falling on to the next rider.
Cancellation skips death and loot without changing the listener's health:
heal it to keep it alive; at health <= 0 its body is removed after 20 ticks.
Armor stands, boats and other non-mob entities are not told.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_death(&self, host: &mut dyn ServerHost, event: &mut LivingDeathEvent<'_>) -> Flow;

pub struct LivingDeathEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub weapon: Option < & 'a mod_api :: ItemStack >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_death_message`

`living_death_message` is asked for the death message a tamed mob sends its owner (`TamableAnimal.die`), once the message is built and only when it would be sent (owner online, `show_death_messages` on). `message` holds the text: replace it, or set it to `None` to tell the owner nothing. Every mod is asked in order. Server and host.
Side: server.

Every mod gets `event.message` in order and may add, change or remove message.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn living_death_message(&self, host: &mut dyn ServerHost, event: &mut LivingDeathMessageEvent<'_>);

pub struct LivingDeathMessageEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub message: & 'a mut Option < Text >,
}
```

### `living_death_post`

A mob or server player's death has finished (Fabric's
`ServerLivingEntityEvents.AFTER_DEATH`, vanilla's `LivingEntity.die`
at its `broadcastEntityEvent`): the loot, equipment and experience
dropped (the ender dragon emits its experience orbs later during its
death tick) and the death message went out. `entity` and `kind` identify the
victim. `player` is the victim's UUID for a player death, and `message_key`
is present when the player death recorded a known translation key.
`damage_type` names the killing blow and `attacker` is the recorded
numeric attacker (0 when absent). `credited_player` is the UUID of the
player credited for a mob kill; it may differ from the source entity. It only
hears. The tail of `living_death`, a separate moment, and not fired
when that hook cancelled the death. On a server player's lethal landing this is
still inside the hurt, before `HIT_GROUND` and the fall reset. On a pufferfish sting it
is before that sting's poison and the next sting. Projectile and mounted-fall deaths
likewise finish before their on-hit or next-rider follow-ups. Server-side, once per death, for every
ordinary living entity, and for the ender dragon when its killing blow lands (it then
starts its dying flight). Armor stands, boats and other non-mob entities
are not told.
Side: server.

```rust
fn living_death_post(&self, host: &mut dyn ServerHost, event: &mut LivingDeathPostEvent<'_>);

pub struct LivingDeathPostEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub damage_type: & 'a str,
    pub attacker: u32,
    pub player: Option < u128 >,
    pub credited_player: Option < u128 >,
    pub message_key: Option < & 'a str >,
}
```

### `living_death_protection`

A death protection held somewhere other than the hands, asked in
`LivingEntity.checkTotemDeathProtection` once neither hand protected the dying entity:
no hand had a `death_protection` stack, or `living_use_totem` refused each. Answer by
setting `protector` to a stack carrying `minecraft:death_protection`, such as a totem worn
in an accessory slot, and the entity survives as a hand's totem would make it: 1 health,
that stack's `death_effects`, entity event 35 (the totem animation and sound), and for a
player the `used` statistic and the `used_totem` trigger with that stack.

The game takes nothing anywhere for an answer: the listener takes the item out of the
place it found it in itself. Listeners run in order and each sees the answer so far,
so answer only while `protector` is None. A stack without `death_protection` is no answer.
Damage that bypasses invulnerability never asks. Beyond NeoForge: `LivingUseTotemEvent`
only refuses a hand's stack; accessory mods inject into `checkTotemDeathProtection`.
Side: server.

Every mod gets `event.protector` in order and may add, change or remove protector.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn living_death_protection(&self, level: &mut dyn HitHost, event: &mut LivingDeathProtectionEvent<'_>);

pub struct LivingDeathProtectionEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub protector: & 'a mut Option < ItemStack >,
}
```

### `living_destroy_block`

A mob is about to destroy a block (NeoForge's `LivingDestroyBlockEvent`):
a wither breaking blocks around it, a ravager breaking leaves, the ender
dragon's wall check, an enderman picking a block up, a silverfish waking
its friends (the infested blocks break), a zombie breaking a door or a
turtle egg. `entity` is its entity id, `kind` its type (`minecraft:wither`),
`pos` the block and `state` its state. Canceling keeps the block (an
enderman then holds nothing). Asked once per block, only while a mod is
loaded. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_destroy_block(&self, host: &mut dyn ServerHost, event: &mut LivingDestroyBlockEvent<'_>) -> Flow;

pub struct LivingDestroyBlockEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub pos: [i32 ; 3],
    pub state: BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_drops`

Not `loot_drops`: that is the loot-modifier step, which edits
the stacks a table rolled (blocks, shearing, a mob's table). This hook
fires once after it, on the entity's whole collected drop list, and
nothing is spawned until it returns.
A dying mob, server player or armor stand `entity` of `kind` (`player`
is a player's UUID) is about to drop `drops`, the items
`LivingEntity.dropAllDeathLoot` collected (NeoForge's
`LivingDropsEvent`): the loot tables' stacks (after `loot_drops`),
the equipment that rolled to drop, a mob's own extras (an enderman's
carried block, a fox's mouth item, a piglin's inventory, a copper golem's
preserved equipment) and a player's inventory, each with the position,
motion and pickup delay its item entity will have. Edit the list (take
out, change or add drops) or set `cancel` for no drops at all; empty
stacks don't drop. `source` is the killing blow (`causing` and `direct`
entity ids, 0 when none or not known); a player who dies with no
recorded blow gets the source `living_death` heard (`generic_kill` for
`/kill`). `recently_hit` is whether a player hurt it within 100
ticks, which is what lets a mob drop its equipment. An armor stand fires it from `brokenByAnything` with an
empty list (its stand item and its equipment pop outside the list, as
in vanilla). Experience orbs are not in the list
(`living_experience_drop`, heard just before this hook, as in
NeoForge; the orbs join the level after the items); a spectator, who drops nothing,
doesn't call this. Each `ItemDrop` also sets the item entity's
`thrower`, `target` (the only player who may pick it up), `no_gravity`
and starting `age` (`ItemDrop::UNLIMITED_LIFETIME` never despawns); a
drop left as it was spawns as before. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_drops(&self, host: &mut dyn ServerHost, event: &mut LivingDropsEvent<'_>) -> Flow;

pub struct LivingDropsEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub player: Option < u128 >,
    pub source: & 'a HurtSource < 'a >,
    pub recently_hit: bool,
    pub drops: & 'a mut Vec < ItemDrop >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_drown`

An entity that can't breathe and has no air (`LivingDrownEvent`, posted
from `LivingEntity.baseTick`), with vanilla's answers as the defaults: it
drowns at -20 air, for 2 damage and 8 bubbles. Change `is_drowning`,
`damage_amount` or `bubble_count`, or cancel to skip drowning this tick.
Eight bubbles are the vanilla entity event; another positive count is
sent as that many bubble particles, and none sends nothing. Asked on
servers, for the entities `living_breathe` is; a water animal,
axolotl or nautilus shows no bubbles, as in vanilla.
It is given the loop `context` of the server that ticks the entity (its
registries, settings and mod list), because it fires inside the tick's
own air and damage update.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_drown(&self, context: &dyn LoopContext, event: &mut LivingDrownEvent<'_>) -> Flow;

pub struct LivingDrownEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub is_drowning: bool,
    pub damage_amount: f32,
    pub bubble_count: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_entity_use_item_finish`

NeoForge's `LivingEntityUseItemEvent.Finish`: `entity`'s use of
`stack` in `hand` ran its time (`LivingEntity.completeUsingItem`),
`duration` the ticks left, always 0. `entity` is as in
`living_entity_use_item_start`. `result` arrives with what
`finishUsingItem` left in the hand (the bowl of a stew, none for the
last apple; a mod's own item is kept) and may be replaced. Fired for
consumables, potions, spyglasses and mods' items. Both sides, as
vanilla's `completeUsingItem`: answer the same on both, and change the
world only on the server (`native_window` is false there), not on a
server's client. On the server it fires for every player of the world,
`entity` the acting one's id. On a server's client the result
arrives as vanilla's client `finishUsingItem` leaves it: an item that
is not a consumable unchanged (a spyglass), a consumable less one, and
its use remainder (the bowl of the last stew) once that empties the
hand; nothing is used up in creative mode. The hand holds the result,
a mod's replacement included, until the server's inventory update.
Side: both.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn living_entity_use_item_finish(&self, host: HostSide, event: &mut LivingEntityUseItemFinishEvent<'_>);

pub struct LivingEntityUseItemFinishEvent {
    pub stack: & 'a ItemStack,
    pub entity: Option < i32 >,
    pub hand: Hand,
    pub duration: i32,
    pub result: & 'a mut Option < ItemStack >,
}
```

### `living_entity_use_item_start`

NeoForge's `LivingEntityUseItemEvent.Start`: `entity` starts using
`stack` in `hand` (`LivingEntity.startUsingItem`), for `duration`
ticks (`use_duration`'s answer). `entity` is the user's
`Entity.getId`: a player's (the acting one, `host.players().acting_player()`,
on the server; the local player on a server's client) or a mob's; a mob fires it only for `LivingRef::start_using_item`. Change `duration` (consumables, potions,
spyglasses and mods' items count to it; below 0 refuses the use, and
0 runs it out on its first tick, as `living_entity_use_item_tick`
running it out, unless the item's own is 0 already), or set
`canceled` and the use doesn't start. Both sides, as
vanilla's: on the server for every player of the world, and on a
server's client for the uses it predicts. Answer the same on both,
and change the world only on the server (`native_window` is false
there), not on a server's client.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_entity_use_item_start(&self, host: HostSide, event: &mut LivingEntityUseItemStartEvent<'_>) -> Flow;

pub struct LivingEntityUseItemStartEvent {
    pub stack: & 'a ItemStack,
    pub entity: Option < i32 >,
    pub hand: Hand,
    pub duration: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_entity_use_item_stop`

NeoForge's `LivingEntityUseItemEvent.Stop`: `entity` lets go of
`stack` in `hand` before its use ran its time
(`LivingEntity.releaseUsingItem`: the use button let go, a screen
opened), `duration` the ticks left. Set `canceled` to skip the item's
release (a bow doesn't shoot, a spyglass makes no sound,
`release_using` isn't called); the use stops anyway. Not when
the hand changed item, which stops the use without a release. Both
sides, as `living_entity_use_item_tick`.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_entity_use_item_stop(&self, host: HostSide, event: &mut LivingEntityUseItemStopEvent<'_>) -> Flow;

pub struct LivingEntityUseItemStopEvent {
    pub stack: & 'a ItemStack,
    pub entity: Option < i32 >,
    pub hand: Hand,
    pub duration: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_entity_use_item_tick`

Each living tick that `entity` may still use `stack` in `hand`.
`entity` is as in `living_entity_use_item_start`; `duration`
replaces the remaining-ticks counter, not the original use duration.
The order is the may-still-use check, this event, the per-tick effects
only while the counter is above 0, then the decrement and server finish.

On the server, canceling (which leaves -1), or setting 0 or below,
finishes the use after the decrement: food is eaten, potions applied,
`living_entity_use_item_finish` fires, and the use is cleared.
Setting 1 runs the effects and finishes in this same tick. This path
never calls release-using: a bow fires nothing. A use-on-release item
(a crossbow) does not finish here; its counter goes negative until release.
On the client cancellation sets the counter to -1 before decrement and
skips effects; the negative countdown continues until server completion or release.

In contrast, canceling Start prevents the use beginning (duration 0
does begin it); canceling Stop skips only release-using. Finish is not
cancellable, but its result stack may be replaced. Both sides: change
the world only on the server, not on a server's client. Runs every tick
of every use; check the item first.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_entity_use_item_tick(&self, host: HostSide, event: &mut LivingEntityUseItemTickEvent<'_>) -> Flow;

pub struct LivingEntityUseItemTickEvent {
    pub stack: & 'a ItemStack,
    pub entity: Option < i32 >,
    pub hand: Hand,
    pub duration: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_equipment_change`

A mob's, an armor stand's or a player's equipment slot took a different
stack (NeoForge's `LivingEquipmentChangeEvent`, posted in
`LivingEntity.collectEquipmentChanges` / `detectEquipmentUpdates`):
`entity` is the [`LivingRef`] (call `entity.entity().kind(host)` for its
type or `entity.set_equipment(...)` to edit it), `slot` the
[`EquipmentSlot`] (`MainHand`, `OffHand`, `Feet`, `Legs`, `Chest`,
`Head`, `Body`, `Saddle`), `from` a lazy [`ItemStackView`] of what the
slot held at the previous equipment check (none for empty) and `to` a lazy
[`ItemStackView`] of what it holds now (call [`ItemStackView::project`]
on demand for components or an owned copy). Once for each slot that
changed, in `EquipmentSlot` order. A mob's check runs during its body
tick after despawn, base tick and item use, before `aiStep` and
`entity_tick_post`. A canceled tick or a mob discarded before that
check reports nothing. An entity that joins wearing something counts
from empty on its first body tick. It only hears: change the entity
with its own helpers.

Players are told the same way inside their server body tick
(`ServerPlayer.doTick` -> `LivingEntity.detectEquipmentUpdates`), after
per-tick item use and before equipment attribute updates, walking all
eight `EquipmentSlot`s as vanilla's `PlayerEquipment` and
`LivingEntity.collectEquipmentChanges` do: a player new to the level
counts from empty, a spectator touching an unloaded chunk skips its body
tick (and therefore this check), and `MainHand` is the selected hotbar
slot, so a hotbar selection, a pickup into the selected slot or a
finished item use is a `MainHand` change. Version 3 subscribes to this
event directly; enabling a subscriber does not replay changes already
detected. The integrated server's host player is a connected player and
uses the same check as a LAN or dedicated-server player. Server-side.
Side: server.

```rust
fn living_equipment_change(&self, host: &mut dyn ServerHost, event: &mut LivingEquipmentChangeEvent<'_>);

pub struct LivingEquipmentChangeEvent {
    pub entity: LivingRef,
    pub slot: EquipmentSlot,
    pub from: Option < ItemStackView < 'a > >,
    pub to: Option < ItemStackView < 'a > >,
}
```

### `living_experience_drop`

A dying mob or player `entity` of `kind` is about to drop `original`
points of experience; the vanilla conditions have been checked.
`attacking_player` is the player who last hurt it, if any. Change
`amount` (0 or less drops nothing), or set `cancel` to drop none. A
sculk catalyst that takes the experience does not call this. As in
NeoForge's `dropAllDeathLoot`, it fires after the loot rolls and just
before `living_drops` hears the item list. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_experience_drop(&self, host: &mut dyn ServerHost, event: &mut LivingExperienceDropEvent<'_>) -> Flow;

pub struct LivingExperienceDropEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub attacking_player: Option < u128 >,
    pub original: i32,
    pub amount: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_fall`

A living entity is about to handle a fall (`LivingFallEvent`). Mods may
change the distance and damage multiplier, or cancel fall handling. It is given the loop `context` of the side that ticks the entity (its registries, settings and mod list); it fires inside the tick's own landing, before its damage and block effects, so it takes no `Host`.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_fall(&self, context: &dyn LoopContext, event: &mut LivingFallEvent<'_>) -> Flow;

pub struct LivingFallEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub distance: f64,
    pub multiplier: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_flying_speed`

A living entity's airborne acceleration (`LivingEntity.getFlyingSpeed`) is about to be used by its travel. `entity` is its id and `kind` its type; a mod may change `speed`. `living` lends the entity read-only ([`LivingView`]): its effects, attributes and held stacks as they are at this call, read through the same functions as the [`LivingRef`](crate::LivingRef) reads, so an effect added or removed earlier in the same tick is what it reads; the game fires it only for an entity of an open world. Fires on both sides, on the client's replayed ticks too, with the loop `context` of the side that ticks the entity (its registries, settings and mod list): register the mod on both, and keep the listener a pure function of its inputs so prediction and the server agree. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: both.

```rust
fn living_flying_speed(&self, context: &dyn LoopContext, event: &mut LivingFlyingSpeedEvent<'_>);

pub struct LivingFlyingSpeedEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub living: & 'a LivingView < 'a >,
    pub speed: f32,
}
```

### `living_get_projectile`

`LivingEntity.getProjectile(weapon)` (NeoForge's
`LivingGetProjectileEvent`) for a player (`player` and `name`) or a
mob (`entity`, `kind`): a skeleton or illusioner's shot, or the crossbow
load of a pillager or piglin. `projectile` is the vanilla
ammunition; replace it to choose another. A replaced stack is not taken
from the inventory.
Side: both.

Every mod gets `event.projectile` in order and may add, change or remove projectile.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn living_get_projectile(&self, host: HostSide, event: &mut LivingGetProjectileEvent<'_>);

pub struct LivingGetProjectileEvent {
    pub player: Option < u128 >,
    pub name: & 'a str,
    pub entity: Option < u32 >,
    pub kind: & 'a str,
    pub weapon: & 'a ItemStack,
    pub projectile: & 'a mut Option < ItemStack >,
}
```

### `living_heal`

A living entity is about to heal (NeoForge's `LivingHealEvent`, posted at the start of
`LivingEntity.heal`, which in vanilla 26.3 adds the amount through `setHealth` when
`getHealth` is above 0). Mods may change the amount or cancel.
`entity` identifies the affected entity, and `healed` lends it read-only
([`LivingView`], `LivingHealEvent.getEntity`): its health before the heal, its effects,
attributes and held stacks as they are at this call, read through the same functions as
the [`LivingRef`](crate::LivingRef) reads. It is given the loop `context` of the side that ticks the entity (its registries, settings and mod list), because it fires inside the tick's own health update, where a deferred call would reorder vanilla's effects; there is no host, so `healed` reads no attachments. The game fires it only for an entity of an open world, which the view names.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_heal(&self, context: &dyn LoopContext, event: &mut LivingHealEvent<'_>) -> Flow;

pub struct LivingHealEvent {
    pub entity: u32,
    pub healed: & 'a LivingView < 'a >,
    pub amount: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_incoming_damage`

NeoForge's `LivingIncomingDamageEvent`: `LivingEntity.hurtServer`, past its guards (an
invulnerable or dead entity, fire on a fire-resistant one), is about to hurt entity
`entity` of type `kind` (`minecraft:zombie`, `minecraft:player`) by `source`: its damage
type (`minecraft:fall`), causing entity (`DamageSource.getEntity`: the shooter of an
arrow), direct entity (`getDirectEntity`: the projectile's entity id when the
damage type names one, on a player, mob or ender dragon; 0 for `magic()` and any
other source with no direct entity, even during that projectile's impact), and
where it comes from (`getSourcePosition`). `victim` is where the entity stands and
looks, and `weapon` the direct entity's weapon (`getWeaponItem`) when it is known.
`causing_weapon` is the causing living entity's current main-hand weapon
(`getEntity().getWeaponItem`), read at hit time, not a projectile's saved
weapon; None for an absent, unknown or non-living cause, or once the shooter
is gone. Both weapon views lend the hit-time state. A melee hit can lend the
same view for both fields; unavailable weapons do not suppress the event.
`causing_weapon` is an addition: NeoForge's `LivingIncomingDamageEvent` doesn't
carry it, and mods there read the source entity's main hand themselves.
`container` is a live mutable borrow of the hit's damage container before any
reduction; engine sequencing and normalization remain game-owned. Change its
`new_damage`, the invulnerability ticks a fresh hit leaves (vanilla's 20), or
install an owned reduction modifier closure with `add_reduction_modifier` (run in
registration order when that reduction stage executes, receiving a read-only view
of the live container and the preceding reduction value). Set `canceled` and nothing
of `hurtServer` happens (no damage, hurt sound, knockback, cooldown, statistics or
criteria); a canceled hit on the ender dragon still counts as landed (`EnderDragon.hurt`
returns true whatever `reallyHurt` did). It fires on every damage route, for players,
mobs and the ender dragon. The host is the hit's (`HitHost`): its blocks, random and own
attachments, level sounds, and the own random of the entities the hit lends; the hurt entity
is in the middle of its hit.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_incoming_damage(&self, level: &mut dyn HitHost, event: &mut LivingIncomingDamageEvent<'_>) -> Flow;

pub struct LivingIncomingDamageEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub victim: & 'a Victim,
    pub weapon: Option < & 'a ItemStackView < 'a > >,
    pub causing_weapon: Option < & 'a ItemStackView < 'a > >,
    pub container: mod_api :: DamageContainer < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_jump`

A living entity jumped (`LivingEvent.LivingJumpEvent`): `entity` of `kind` (`minecraft:player`, `minecraft:cow`...), and `velocity`, its motion in blocks per tick right after the jump. It is given the loop `context` of the side that ticks the entity (its registries, settings and mod list); it fires inside the tick's own jump, after the velocity write, so it takes no `Host`. It fires only when the jump power is above vanilla's 1.0E-5 threshold, as NeoForge's event does. Like NeoForge's event it cannot be cancelled; the velocity is read-only, and a write to `event.velocity` is not applied (change the jump's height with `living_jump_power`).
Side: both.

```rust
fn living_jump(&self, context: &dyn LoopContext, event: &mut LivingJumpEvent<'_>);

pub struct LivingJumpEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub velocity: [f64 ; 3],
}
```

### `living_jump_power`

A living entity's jump power (`LivingEntity.getJumpPower`: jump strength attribute, block jump factor and Jump Boost) is about to be used by `jumpFromGround`. `entity` is its id and `kind` its type; a mod may change `power`. `living` lends the entity read-only ([`LivingView`]): its effects, attributes and held stacks as they are at this call, read through the same functions as the [`LivingRef`](crate::LivingRef) reads, so an effect added or removed earlier in the same tick is what it reads; the game fires it only for an entity of an open world. The rabbit's own hop and the player, cube, panda and ordinary mob jumps all pass through it. Fires on both sides, on the client's replayed ticks too, with the loop `context` of the side that ticks the entity (its registries, settings and mod list): register the mod on both, and keep the listener a pure function of its inputs so prediction and the server agree. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: both.

```rust
fn living_jump_power(&self, context: &dyn LoopContext, event: &mut LivingJumpPowerEvent<'_>);

pub struct LivingJumpPowerEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub living: & 'a LivingView < 'a >,
    pub power: f32,
}
```

### `living_knockback`

NeoForge's `LivingKnockBackEvent`: `LivingEntity.knockback` is about to push entity
`entity` of type `kind` (`minecraft:zombie`, `minecraft:player`) `strength` away from the
direction (`x`, `z`), on the raw strength, before the entity's knockback resistance takes
its share and its motion changes. Vanilla's direction points at the source of a hit (the
attacker's side), and the entity is pushed the other way. `source` is the push's
`DamageSource`, named as `native_living_incoming_damage` names a hit's. `attacker` is the
attacking entity's network id, falling back to the victim's last hurt-by mob, or 0 when
unknown; `attacker_main` and `attacker_off` lazily borrow what it holds as
[`ItemStackView`] (a player's selected and off-hand stacks, a mob's main hand; none when
unknown, empty or unrepresentable). `LivingRef::knockback` has an unattributed
`minecraft:generic` source: this same attacker fallback and the victim's existing kill
credit still apply. The call deals no damage and creates no credit. Vanilla's short
`LivingEntity.knockback` overload delegates directly to the full overload, firing this
event once per knockback operation, matching NeoForge's `CommonHooks.onLivingKnockBack`,
which takes the strength as a float: `strength` is an `f32` (the engine's `f64` cast
down), widened again after the edit. Change `strength`, `x` or `z`, or set `canceled`,
and the push follows them: canceled, the entity's motion is left alone. A `strength` of 0
or less after the hook is no push, and a direction too short to tell draws a random one
after it, as in vanilla. A value a mod leaves that is not a finite number is put back as
it was. It fires for `LivingRef::knockback` and for the players, mobs and armor stands
the game knocks back: a hit's own push, a sprinting or Knockback hit, a sweep, a spear, a
shield's push on its holder, a goat's ram and a mob's melee push. The ender dragon can
also receive a default knockback when it is not sitting. The event does not fire when
`SulfurCube.knockback` launches a cube carrying a block and the source has a causing
entity, because it does not call the living implementation. Pushes that do not use
`LivingEntity.knockback` also do not fire it: the dragon's wing push, Punch arrows,
explosions, wind charges, a mace smash's area and a hoglin's throw. The level is the
victim's: its blocks, random and own attachments.
`kill_credit` is the pushed living entity's kill credit at this pre-motion moment:
a remembered player takes precedence over its last hurting mob, even when that player
cannot resolve (then 0, without falling back). `kill_credit_main` lazily borrows that
entity's current main-hand stack as [`ItemStackView`], or none when unknown, empty or
unrepresentable. Call [`ItemStackView::project`] only when components or an owned stack
are needed; unrelated component projection failure never suppresses the event. This is
not the immediate damage-source attacker. Accepted-hit memories, including a tame wolf's
owner, are committed before this read. Both are additions: NeoForge's
`LivingKnockBackEvent` doesn't carry them, and mods there read the pushed entity's kill
credit and its holder's main hand themselves.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_knockback(&self, level: &mut dyn LevelRandomHost, event: &mut LivingKnockbackEvent<'_>) -> Flow;

pub struct LivingKnockbackEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub attacker: i32,
    pub attacker_main: Option < ItemStackView < 'a > >,
    pub attacker_off: Option < ItemStackView < 'a > >,
    pub kill_credit: i32,
    pub kill_credit_main: Option < ItemStackView < 'a > >,
    pub strength: f32,
    pub x: f64,
    pub z: f64,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_shield_block`

NeoForge's `LivingShieldBlockEvent`: entity `entity` of type `kind`
(`minecraft:player`, `minecraft:zombie`) is hit for `damage` from `source` (its
type and entities, as `native_living_incoming_damage` names them), and
`LivingEntity.applyItemBlocking` is
about to resolve what a raised `blocks_attacks` item stops. Every hit with damage
asks, raised item or not: `original_blocked` is whether vanilla blocks (only a
player raises one). Change `block`: `blocked` makes the entity block or not (a block
forced on a hit vanilla lets through stops all of it), `blocked_damage` what is
stopped (kept within 0 and `damage`) and `shield_damage` the durability a raised
item loses (below 0: vanilla's `itemDamage` of what is stopped). Set `blocked` to false and nothing is blocked, as NeoForge's `setBlocked(false)`; the event has no cancel. The host is the hit's (`HitHost`): its blocks, random and own
attachments, level sounds, and the own random of the entities the hit lends.
Side: server.

```rust
fn living_shield_block(&self, level: &mut dyn HitHost, event: &mut LivingShieldBlockEvent<'_>);

pub struct LivingShieldBlockEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub damage: f32,
    pub original_blocked: bool,
    pub block: & 'a mut ShieldBlock,
}
```

### `living_speed`

A living entity's movement speed (`LivingEntity.getSpeed`) is about to drive its travel on the ground and through fluids. `entity` is its id and `kind` its type; a mod may change `speed`. `living` lends the entity read-only ([`LivingView`]): its effects, attributes and held stacks as they are at this call, read through the same functions as the [`LivingRef`](crate::LivingRef) reads, so an effect added or removed earlier in the same tick is what it reads; the game fires it only for an entity of an open world. Fires on both sides, on the client's replayed ticks too, with the loop `context` of the side that ticks the entity (its registries, settings and mod list): register the mod on both, and keep the listener a pure function of its inputs so prediction and the server agree. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: both.

```rust
fn living_speed(&self, context: &dyn LoopContext, event: &mut LivingSpeedEvent<'_>);

pub struct LivingSpeedEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub living: & 'a LivingView < 'a >,
    pub speed: f32,
}
```

### `living_travel`

Movement phase 2 (Travel start, `LivingEntity.travel` branch pick): before
the `Player.travel` branch (after swim steering) or a mob's
`LivingEntity.travel` branch. `entity`, `kind` and `mode` identify the
body and the branch it is about to run, including species overrides. A
body that doesn't travel, such as a shulker, fires no hook. Simulated
(replayed) player ticks fire the hook as real ticks do. A branch that
calls `entity_move` can still meet a move veto there.

Replace `input` or `velocity` to change the branch's starting values,
not the branch itself. Edits and cancellation are independent: there is
no per-listener output validator or synthetic magnitude cap. Velocity
writes follow vanilla `Entity.setDeltaMovement` (any finite vector is
applied; a non-finite vector leaves the previous velocity intact without
reverting valid input edits or cancellation). Input flows through
vanilla `LivingEntity.travel` (`Entity.moveRelative` and
`Entity.getInputVector`: vectors with squared length above `1.0` are
normalized, and a non-finite input produces no acceleration without
reverting valid velocity edits or cancellation).

Set `cancelled` or return `Flow::Cancel` to skip the branch, its nested
moves and flying vertical damping. Listeners registered with
`#[listener(receive_cancelled)]` still run and may set `cancelled` back
to `false`. Work before travel, such as swim steering, is not undone. If
a listener panics or incurs a phase refusal, only its own edits and
cancellation are discarded and later eligible listeners still run.
A panic disables the failed callback for this hook for the session.
The hook takes the loop context of the side that runs the travel, not a
`Host`.

It runs on both peers: the client's own movement fires it with the same
inputs the server has that tick, so a mod installed on both sides gets
the same edit or veto in the client's prediction as the server applies.
The server keeps vanilla's movement checks, and its position wins over
the client's prediction. A `side = "server"` mod's listener is not called
for a body a client controls (a player, or a vehicle a player is driving)
and runs normally for every other body.
Beyond NeoForge: there is no counterpart.

Version 5: the server no longer sends a position correction for a
listener's edit or clamps later movement reports on a veto (vanilla's
ordinary movement checks decide), simulated (replayed) player ticks fire
the hook, and a `side = "server"` mod's listener is skipped for a body a
client controls (a player or a vehicle a player is driving).

Version 4: fires on the client's own movement as well as the server's
(`side = "both"`); a client without the mod sees no change.

Version 3: removed the per-listener output validator, its synthetic
`[-1, 1]` input and `±64` velocity limits, and its cancellation latch.
Edits and cancellation apply independently through vanilla's travel and
velocity operations, and `#[listener(receive_cancelled)]` listeners may
clear `cancelled`.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_travel(&self, context: &dyn LoopContext, event: &mut LivingTravelEvent<'_>) -> Flow;

pub struct LivingTravelEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub mode: TravelMode,
    pub input: & 'a mut [f64 ; 3],
    pub velocity: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_travel_moved`

Movement phase 4 (after the branch's move, before drag and gravity): a
`LivingEntity.travel` branch has just made its own `Entity.move(SELF)`,
and its drag, gravity, the fluid-height jump-out rule and fall-flying's
wall damage have not run yet. Vanilla's `travelInAir`, `travelInFluid`,
`travelFlying` and `travelFallFlying` all read the velocity back after
the move, so a mod that changes how a body moves through a medium edits
it here, where the collision has happened and the drag has not.

Fires once per travel branch that moves, for every `TravelMode`
(`entity`, `kind` and `mode` identify the body and the branch, as for
`living_travel`). `velocity` is the post-collision velocity; `moved` is
the displacement the move made, `[0.0; 3]` when an `entity_move`
listener vetoed it, and the hook still fires then. `on_ground_before` is
the ground flag the body entered the move with, `on_ground` the flag
after it, and `jumping` the body's jump input this tick; a rule that
needs to remember the last tick's ground state reads `on_ground_before`
instead of writing mod state during movement. A travel that
`living_travel` cancelled makes no move and fires nothing.

Replace `velocity` with a finite vector and the branch's drag and
gravity then act on it as they would on the game's own. A non-finite
vector drops that listener's edit; later listeners see the last accepted
velocity. If a listener panics or incurs a phase refusal, its edit is
discarded and later listeners still run. A panic disables the failed
callback for this hook for the session. The hook takes the loop context
of the side that runs the travel, not a `Host`: read equipment, fluids
and other state from what the listener already knows and `context`, as
`living_travel` does.

Fires on every side that simulates the body: the server for each living
body it simulates, and a client for its own player and the living
vehicle it drives, replayed (simulated) ticks included. A listener is a
pure function of its inputs and what both sides know that tick; the
server keeps vanilla's movement checks and its position wins. A
`side = "server"` mod's listener is not called for a body a client
controls (a player, or a vehicle a player is driving) and runs normally
for every other body. With no listener no event is built.
Beyond NeoForge: there is no counterpart.
Side: both.

Every mod gets `event.velocity` in order and may add, change or remove velocity.

```rust
fn living_travel_moved(&self, context: &dyn LoopContext, event: &mut LivingTravelMovedEvent<'_>);

pub struct LivingTravelMovedEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub mode: TravelMode,
    pub moved: [f64 ; 3],
    pub on_ground_before: bool,
    pub on_ground: bool,
    pub jumping: bool,
    pub velocity: & 'a mut [f64 ; 3],
}
```

### `living_use_totem`

NeoForge's `LivingUseTotemEvent` at `LivingEntity.checkTotemDeathProtection`.
Fires for each eligible hand's actual `death_protection` stack in main-hand,
then off-hand order, until a candidate is accepted. Cancel to leave that
stack alone and try the next hand. Damage that bypasses invulnerability
never checks either hand. Accepted protection resolves before damage Post.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn living_use_totem(&self, level: &mut dyn HitHost, event: &mut LivingUseTotemEvent<'_>) -> Flow;

pub struct LivingUseTotemEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub source: & 'a HurtSource < 'a >,
    pub hand: Hand,
    pub stack: & 'a ItemStack,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `mob_effect_added`

NeoForge's `MobEffectEvent.Added`, vanilla's `LivingEntity.addEffect`: fired for every
eligible effect (vanilla and mod) after `canBeAffected` / `mob_effect_applicable` accepts
it and before `entity`'s active effects are mutated. `old_effect` is the existing active
instance of the same effect, if any; `new_effect` is the incoming instance being applied;
`source` is the entity that caused the effect, when known. Fires on first insertion,
reapplications and unchanged updates alike; does not fire on `forceAddEffect`, world load
or client sync, and is not cancellable. Server-side.
Side: server.

```rust
fn mob_effect_added(&self, host: &mut dyn ServerHost, event: &mut MobEffectAddedEvent<'_>);

pub struct MobEffectAddedEvent {
    pub entity: LivingRef,
    pub old_effect: Option < & 'a ActiveEffect >,
    pub new_effect: & 'a ActiveEffect,
    pub source: Option < EntityRef >,
}
```

### `mob_effect_applicable`

NeoForge's `MobEffectEvent.Applicable`, vanilla's `LivingEntity.canBeAffected`: asked wherever the game checks whether the resolved `EffectKey` `effect` (`minecraft:poison`) can land on the living entity `entity` (a [`LivingRef`], the player's own included), before `addEffect` accepts it. Unlike the effect hooks above this fires for every effect, vanilla's included, and only when an add is in flight. The first mod to answer decides: `Allow` or `Deny` overrides the vanilla tag check; an unanswered hook falls back to it. Server-side.
Side: server.

Return `Some` to set `applicable`; the first mod returning `Some` wins.

```rust
fn mob_effect_applicable(&self, host: &mut dyn ServerHost, event: &mut MobEffectApplicableEvent) -> Option<mod_api::EffectApplicable>;

pub struct MobEffectApplicableEvent {
    pub entity: LivingRef,
    pub effect: EffectKey,
}
```

### `mob_effect_expired`

NeoForge's `MobEffectEvent.Expired`, vanilla `LivingEntity.tickEffects`: the resolved `EffectKey` `effect` (`minecraft:speed`, amplifier `amplifier`) on the living entity `entity` (a [`LivingRef`], the player's own included) counted down to nothing and is about to leave. Cancel and the effect stays, kept at no ticks and asked again next tick; unanswered, the expiry runs. Fires only on the tick an effect actually expires, never per tick. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn mob_effect_expired(&self, host: &dyn Host, event: &mut MobEffectExpiredEvent) -> Flow;

pub struct MobEffectExpiredEvent {
    pub entity: LivingRef,
    pub effect: EffectKey,
    pub amplifier: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `mob_effect_remove`

NeoForge's `MobEffectEvent.Remove`, vanilla `LivingEntity.removeEffect`: the resolved `EffectKey` `effect` (`minecraft:speed`, amplifier `amplifier`) on the living entity `entity` (a [`LivingRef`], the player's own included) is about to be removed by any path that walks the vanilla funnel: a command or milk for the player, a cure for a zombie villager, a mod's removal helper. Cancel and the effect stays. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn mob_effect_remove(&self, host: &mut dyn ServerHost, event: &mut MobEffectRemoveEvent) -> Flow;

pub struct MobEffectRemoveEvent {
    pub entity: LivingRef,
    pub effect: EffectKey,
    pub amplifier: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```
