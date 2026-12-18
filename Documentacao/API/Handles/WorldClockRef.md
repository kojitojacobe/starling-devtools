# `WorldClockRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

The world clock a level follows (`WorldClock`, a `minecraft:world_clock` registry entry): the
one its dimension type names as `default_clock`, shared by every level of that dimension type
and saved with the world (`ServerClockManager`). `level.clock(host)` makes one; its writes are
`ServerClockManager`'s `setTotalTicks`, `setRate` and `setPaused`. A paused clock is a fixed
time. A handle resolves again on each call, through its level: `false` once the level is gone,
for a handle of an earlier open, and on a client.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: level, set_paused, set_rate, set_total_ticks

### `level`

The level whose default clock this is.

```rust
pub fn level(self) -> LevelRef;
```

### `set_paused`

Side: server.
`ServerClockManager.setPaused`: a paused clock keeps its time, a fixed time for the levels
that follow it, until it is resumed, as `/time pause` and `/time resume` do. False for a
stale handle and a client.

```rust
pub fn set_paused(self, host: &mut dyn ServerHost, paused: bool) -> bool;
```

### `set_rate`

Side: server.
`ServerClockManager.setRate`: the clock advances `rate` ticks a game tick from now on
(`ServerClockInstance.tick` adds it to the fraction it keeps), as `/time rate` sets it.
False for a rate that is not finite or below zero, a stale handle and a client.

```rust
pub fn set_rate(self, host: &mut dyn ServerHost, rate: f32) -> bool;
```

### `set_total_ticks`

Side: server.
`ServerClockManager.setTotalTicks`: the clock's time becomes `ticks` and its fraction of a
tick restarts, in every level that follows it. Unlike `level_set_clock_time`, no
`time_skip` is heard, as vanilla's own call tells nothing. Players see the new time with
the next time sync. False for a negative time, a stale handle and a client.

```rust
pub fn set_total_ticks(self, host: &mut dyn ServerHost, ticks: i64) -> bool;
```
