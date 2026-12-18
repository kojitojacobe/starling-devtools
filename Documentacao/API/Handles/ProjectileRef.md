# `ProjectileRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A projectile of the open world (vanilla's `Projectile`), narrowed with
`host.projectile`: arrows, tridents (a player's too), firework rockets,
thrown items, fireballs, wind charges, skulls, shulker bullets and mods'
thrown types.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: base_damage, critical, deflect, entity, owner, pickup, pierce_level, set_base_damage, set_critical, set_owner, set_pickup, set_pierce_level

### `base_damage`

Side: server.
`AbstractArrow.getBaseDamage`, for an arrow (a trident's is fixed).

```rust
pub fn base_damage(self, host: &dyn Host) -> Option<f64>;
```

### `critical`

Side: server.
`AbstractArrow.isCritArrow`, for an arrow.

```rust
pub fn critical(self, host: &dyn Host) -> Option<bool>;
```

### `deflect`

Side: server.
`Projectile.deflect(deflection, by, newOwner, byAttack, power)`, with
`power` per axis, through `Projectile::deflect` for the projectile list
(the engine path gameplay uses). `REVERSE` draws one float from the
projectile's own random; `AIM_DEFLECT` uses `by`'s look and
`MOMENTUM_DEFLECT` its normalized known speed, and both change nothing
without `by`. The new owner is set, then `onDeflection`: a hurting
projectile's acceleration power is 0.1 by an attack, else halved. A
wind charge refuses for its first five ticks, with no change and no
draw. A trident a player threw and a rocket turn the same way (no
acceleration power). False, and nothing changed, for a stale projectile,
`by` or owner, a non-finite power or a refusal.

```rust
pub fn deflect(self, host: &mut dyn ServerHost, deflection: Deflection, by: Option<EntityRef>, new_owner: Option<EntityRef>, by_attack: bool, power: [f64;3]) -> bool;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `owner`

Side: server.
`Projectile.getOwner`: the owner as a resolved entity. None for no
owner, one that is gone or in another level, or a stale handle.

```rust
pub fn owner(self, host: &dyn Host) -> Option<EntityRef>;
```

### `pickup`

Side: server.
`AbstractArrow.pickup`, for an arrow or a mob's trident.

```rust
pub fn pickup(self, host: &dyn Host) -> Option<ArrowPickup>;
```

### `pierce_level`

Side: server.
`AbstractArrow.getPierceLevel`: the signed byte stored by vanilla.

```rust
pub fn pierce_level(self, host: &dyn Host) -> Result<i8, PierceLevelError>;
```

### `set_base_damage`

Side: server.
`AbstractArrow.setBaseDamage`: stores the given double as supplied. False for a stale
handle or a projectile without an arrow's base damage.

```rust
pub fn set_base_damage(self, host: &mut dyn ServerHost, damage: f64) -> bool;
```

### `set_critical`

Side: server.
`AbstractArrow.setCritArrow`; clients see the flag at once through the
entity data. False for a stale handle or a projectile that is not an arrow.

```rust
pub fn set_critical(self, host: &mut dyn ServerHost, critical: bool) -> bool;
```

### `set_owner`

Side: server.
`Projectile.setOwner`. False for a stale projectile or owner, or an
owner that is a fishing hook (a trident a player threw takes a player
only). Does not touch `leftOwner`.

```rust
pub fn set_owner(self, host: &mut dyn ServerHost, owner: Option<EntityRef>) -> bool;
```

### `set_pickup`

Side: server.
Sets `AbstractArrow.pickup`. False for a stale handle or a projectile
that is not an arrow or a mob's trident.

```rust
pub fn set_pickup(self, host: &mut dyn ServerHost, pickup: ArrowPickup) -> bool;
```

### `set_pierce_level`

Side: server.
`AbstractArrow.setPierceLevel`: stores the signed byte without clamping.

```rust
pub fn set_pierce_level(self, host: &mut dyn ServerHost, level: i8) -> Result<(), PierceLevelError>;
```
