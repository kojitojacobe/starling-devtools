# `MobEffectPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `apply_effect_tick`

`MobEffect.applyEffectTick`: the content mod's resolved `EffectKey` `effect` acts on
`entity` in `dimension` (`minecraft:overworld`). Clear `keep` and the
effect ends now, before it counts down. `entity` is a mob's
`Entity.getId`, None for a player (`host.players().acting_player()` says who).
It runs inside the entity's tick: a mob's world borrows the game
there, so the game is read-only, and it does not hold the ticking
mobs, nor the player's effects. `holder` identifies the holder; Host
reads of a mob holder are unavailable while it is ticking. Queued
changes apply after the hook; clearing `keep` ends the effect.
`active_effects` is the holder's live active-effect snapshot at this point in the
pass; `has_effect(key)` reads it, reflecting removals earlier in the pass.
The current level's game rules remain readable through `host.level(dimension)`.
Called only when this Part's own cadence requests it. All Parts see
the same snapshots; their queued changes apply in Part order afterward
(with the declaring package's — or, for a `served_by` content package,
its serving native host's — Parts running first).
On mobs, each queued hurt finishes its damage, death or protection, and
`living_damage_post` before the next queued change or the effect countdown.
Clearing `keep` skips later Parts. Server-side.
Side: server.

```rust
fn apply_effect_tick(&self, host: &dyn Host, event: &mut ApplyEffectTickEvent<'_>);
```

### `on_effect_added`

`MobEffect.onEffectAdded`: called on the [`MobEffectPart`]s attached to the mod effect
`effect` after `LivingEntity.addEffect` inserts an instance of `effect` onto `entity`
that the entity did not already have (after attribute modifiers and the vanilla added
sound, before `onEffectStarted`). Does not fire on reapplications, `forceAddEffect`,
world load or client sync. The declaring package's parts run first, then dependent
packages in dispatch and registration order. Server-side.
Side: server.

```rust
fn on_effect_added(&self, host: &mut dyn ServerHost, event: &mut OnEffectAddedEvent);
```

### `should_apply_effect_tick_this_tick`

`MobEffect.shouldApplyEffectTickThisTick` for this Part's effect.
Each Part starts with `apply = false`; only that Part's answer decides
whether its `apply_effect_tick` runs. `tick_count` is the remaining
duration, or the holder's tick count for an infinite effect. For an
effect declared by a `served_by` content package, its serving native
host is the owning package (admitted without an extra dependency, and
its Parts run first). Server only.
Side: server.

```rust
fn should_apply_effect_tick_this_tick(&self, host: &dyn Host, event: &mut ShouldApplyEffectTickThisTickEvent);
```
