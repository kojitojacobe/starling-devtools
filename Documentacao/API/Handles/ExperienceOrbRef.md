# `ExperienceOrbRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

An experience orb of the open world (vanilla's `ExperienceOrb`), narrowed with
`host.experience_orb`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: age, count, entity, set_age, set_count, set_value, value

### `age`

Side: server.
Ticks this orb has lived (`ExperienceOrb.age`, signed int; despawns at 6000).
Works across active and parked server levels. Returns
`Err(LevelReadError::Stale)` for a stale, removed, or held-out orb, and
`Err(LevelReadError::Unavailable)` on a client or outside the world phase.

```rust
pub fn age(self, host: &dyn Host) -> Result<i32, LevelReadError>;
```

### `count`

Side: server.
How many orbs are merged into this one (`ExperienceOrb.count`), each worth
its value. Works across active and parked server levels. Returns
`Err(LevelReadError::Stale)` for a stale, removed, or held-out orb, and
`Err(LevelReadError::Unavailable)` on a client or outside the world phase.

```rust
pub fn count(self, host: &dyn Host) -> Result<u32, LevelReadError>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `set_age`

Side: server.
Writes the ticks this orb has lived (`ExperienceOrb.age`, full signed `i32`;
despawns at 6000). Saving truncates `Age` to `(short)` as vanilla
`ExperienceOrb.addAdditionalSaveData` does. Works across active and parked
server levels.

```rust
pub fn set_age(self, host: &mut dyn ServerHost, age: i32) -> Result<(), ExperienceOrbWriteError>;
```

### `set_count`

Side: server.
Writes how many orbs are merged into this one (`ExperienceOrb.count`).
Rejects `0` or values above `i32::MAX` (`ExtraCodecs.POSITIVE_INT`) with
`Err(ExperienceOrbWriteError::InvalidCount)` without mutating the orb. In
`experience_orb_merge`, writing `into`'s count makes that write the merged orb.
Works across active and parked server levels.

```rust
pub fn set_count(self, host: &mut dyn ServerHost, count: u32) -> Result<(), ExperienceOrbWriteError>;
```

### `set_value`

Side: server.
Writes the orb's signed points value (`ExperienceOrb.DATA_VALUE`, full `i32`).
Saving truncates `Value` to `(short)` as vanilla `ExperienceOrb.addAdditionalSaveData`
does. In `experience_orb_merge`, writing `into`'s value makes that write the
merged orb. Works across active and parked server levels.

```rust
pub fn set_value(self, host: &mut dyn ServerHost, value: i32) -> Result<(), ExperienceOrbWriteError>;
```

### `value`

Side: server.
The orb's signed points value (`ExperienceOrb.getValue()`, `DATA_VALUE` int).
Works across active and parked server levels. Returns
`Err(LevelReadError::Stale)` for a stale, removed, or held-out orb, and
`Err(LevelReadError::Unavailable)` on a client or outside the world phase.

```rust
pub fn value(self, host: &dyn Host) -> Result<i32, LevelReadError>;
```
