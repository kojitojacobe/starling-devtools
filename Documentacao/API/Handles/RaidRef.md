# `RaidRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A raid of a level (`Raid`), by the id `Raids` keeps it under, which the
raids file saves. `level.raid_at(host, pos)`, `level.visit_raids(host, visit)`,
`level.raid(host, id)` and `mob.raid(host)` supply handles. Each call resolves the handle
again. Collection visits distinguish a gone raid or a stale level ([`RaidReadError::Stale`])
from a phase or side that cannot read it ([`RaidReadError::Unavailable`]). Other calls
return `None` or `false` on refusal. Reads and writes reach parked server levels without
moving them into place.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: bar_progress, center, groups_spawned, has_bonus_wave, id, is_active, is_started, level, living_health, num_groups, omen_level, set_omen_level, status, stop, total_health, visit_heroes, visit_raiders, visit_wave_raiders

### `bar_progress`

Side: server.
The boss bar's progress, 0 to 1 (`Raid.raidEvent.getProgress`).

```rust
pub fn bar_progress(self, host: &dyn Host) -> Option<f32>;
```

### `center`

Side: server.
`Raid.getCenter`.

```rust
pub fn center(self, host: &dyn Host) -> Option<[i32;3]>;
```

### `groups_spawned`

Side: server.
`Raid.getGroupsSpawned`: the waves spawned so far.

```rust
pub fn groups_spawned(self, host: &dyn Host) -> Option<i32>;
```

### `has_bonus_wave`

Side: server.
Whether the omen level is above 1, which adds a wave after the last
(`Raid.hasBonusWave`).

```rust
pub fn has_bonus_wave(self, host: &dyn Host) -> Option<bool>;
```

### `id`

The raid's id in its level (the `raid` argument of the raid hooks).

```rust
pub fn id(self) -> i32;
```

### `is_active`

Side: server.
`Raid.isActive`: false once stopped.

```rust
pub fn is_active(self, host: &dyn Host) -> bool;
```

### `is_started`

Side: server.
`Raid.isStarted`.

```rust
pub fn is_started(self, host: &dyn Host) -> bool;
```

### `level`

The level the raid belongs to.

```rust
pub fn level(self) -> LevelRef;
```

### `living_health`

Side: server.
`Raid.getHealthOfLivingRaiders`.

```rust
pub fn living_health(self, host: &dyn Host) -> Option<f32>;
```

### `num_groups`

Side: server.
`Raid.numGroups`, set from `getNumGroups(difficulty)` when the raid
began: 0, 3, 5 or 7. A raid of omen level 2 or more adds a bonus wave
(`hasBonusWave`).

```rust
pub fn num_groups(self, host: &dyn Host) -> Option<i32>;
```

### `omen_level`

Side: server.
`Raid.getRaidOmenLevel`: 0 to 5 in play, any value a mod set.

```rust
pub fn omen_level(self, host: &dyn Host) -> Option<i32>;
```

### `set_omen_level`

Side: server.
`Raid.setRaidOmenLevel`: any value, as vanilla assigns it (only
`absorbRaidOmen` clamps, to 0 to 5). The raid is saved with it.

```rust
pub fn set_omen_level(self, host: &mut dyn ServerHost, level: i32) -> bool;
```

### `status`

Side: server.
`Raid.RaidStatus`.

```rust
pub fn status(self, host: &dyn Host) -> Option<RaidStatus>;
```

### `stop`

Side: server.
`Raid.stop`: the raid ends as `stopped` and its boss bar leaves the
players; the `raid_state_change` hook fires. False if the raid is
already stopped.

```rust
pub fn stop(self, host: &mut dyn ServerHost) -> bool;
```

### `total_health`

Side: server.
`Raid.getTotalHealth`: the health of every raider that joined, which
the boss bar divides by.

```rust
pub fn total_health(self, host: &dyn Host) -> Option<f32>;
```

### `visit_heroes`

Side: server.
`Raid.heroesOfTheVillage`: visits the UUIDs of the players who got Hero of the Village,
online or not, in the order vanilla's set iterates them. Return `ControlFlow::Break(())`
to stop. An empty set completes with `Ok(Continue(()))`; a refusal does not call the visitor.

```rust
pub fn visit_heroes(self, host: &dyn Host, visit: &mut dyn FnMut(u128) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, RaidReadError>;
```

### `visit_raiders`

Side: server.
`Raid.getAllRaiders`: visits the living raiders that joined, in mob-list order,
as entity handles. A stopped raid remains readable until the raid map removes it.
Return `ControlFlow::Break(())` to stop. An empty raid completes with
`Ok(Continue(()))`; a refusal does not call the visitor.

```rust
pub fn visit_raiders(self, host: &dyn Host, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, RaidReadError>;
```

### `visit_wave_raiders`

Side: server.
Visits the living raiders of one wave (`groupRaiderMap.get(wave)`), in mob-list order.
Return `ControlFlow::Break(())` to stop. A wave with no living raiders completes
with `Ok(Continue(()))`; a refusal does not call the visitor.

```rust
pub fn visit_wave_raiders(self, host: &dyn Host, wave: i32, visit: &mut dyn FnMut(EntityRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, RaidReadError>;
```
