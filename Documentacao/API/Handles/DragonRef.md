# `DragonRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

The ender dragon of the open world, narrowed with `host.dragon(entity)`.
It is also a [`MobRef`] and a [`LivingRef`].

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: alive_crystals, entity, mob, phase, previously_killed, set_phase

### `alive_crystals`

Side: server.
`EnderDragonFight.aliveCrystals`: the crystals the last scan found
(every 100 ticks). None for a stale handle, a client, or a dragon
outside the End or whose fight is not loaded.

```rust
pub fn alive_crystals(self, host: &dyn Host) -> Option<i32>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `mob`

The same entity as a mob handle.

```rust
pub fn mob(self) -> MobRef;
```

### `phase`

Side: server.
`EnderDragonPhaseManager.getCurrentPhase`.

```rust
pub fn phase(self, host: &dyn Host) -> Option<DragonPhase>;
```

### `previously_killed`

Side: server.
`EnderDragonFight.hasPreviouslyKilledDragon`. None as
`alive_crystals` is.

```rust
pub fn previously_killed(self, host: &dyn Host) -> Option<bool>;
```

### `set_phase`

Side: server.
`EnderDragonPhaseManager.setPhase`: the dragon ends its phase and
begins the new one fresh (targets and counters cleared), and the
clients get the synced `DATA_PHASE`. Setting the phase it holds does
nothing, as in vanilla (a strafing dragon keeps its player). No
random draw. False for a stale handle or a client. The new phase
runs from the dragon's next tick.

```rust
pub fn set_phase(self, host: &mut dyn ServerHost, phase: DragonPhase) -> bool;
```
