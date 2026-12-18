# `ChunkRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A chunk position in an open level. A handle may be kept after unloading;
reads resolve it again, returning `false` or `None` when it is no longer loaded.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: forced, is_slime_chunk, level, loaded, pos, resend, sections_with_block, set_forced, set_mod_forced, snapshot, status, visit_watchers

### `forced`

Side: server.
Whether `/forceload` holds the chunk (`ServerLevel.getForcedChunks`),
loaded or not; a mod's own ticket on it does not count. None for a stale handle or on a client.

```rust
pub fn forced(self, host: &dyn Host) -> Option<bool>;
```

### `is_slime_chunk`

Side: server.
Whether the chunk passes vanilla's seeded slime-chunk test, independent of
dimension, height, biome and other spawn conditions. Works for unloaded chunks
in active or parked open levels. None for a stale level, a client or a chunk
outside world bounds. Does not load chunks or advance the world's random stream.

```rust
pub fn is_slime_chunk(self, host: &dyn Host) -> Option<bool>;
```

### `level`

The level containing the chunk.

```rust
pub fn level(self) -> LevelRef;
```

### `loaded`

Side: server.
Whether this chunk is loaded; false on a client or for a stale handle.

```rust
pub fn loaded(self, host: &dyn Host) -> bool;
```

### `pos`

The chunk coordinates, `[x, z]`.

```rust
pub fn pos(self) -> [i32;2];
```

### `resend`

Side: server.
Queues the loaded chunk of any open server level (active or parked) to go whole again
with its light, block entities and biomes when that level broadcasts changes after the
column's light work pending at the call, including any whole-column jobs those edits need
(`ChunkMap.waitForLightBeforeSending`). Only current holders receive it, including in a viewed
level (`ChunkMap.getPlayers`, `PlayerChunkSender`). No holders at the time of the call means
`Ok(())` with nothing queued.
Each refusal queues nothing and is named by `ChunkRefusal`: `Stale` (stale handle or
unloaded level), `Client` and `NotLoaded`.

```rust
pub fn resend(self, host: &mut dyn ServerHost) -> Result<(), ChunkRefusal>;
```

### `sections_with_block`

Side: server.
The sections of a loaded chunk whose block palette may hold any state of `block`
(`PalettedContainer.maybeHas`), as section Y coordinates (`SectionPos.y`, block Y `>> 4`)
from the bottom up, without reading the 4096 blocks of any section. "May": a palette
keeps a state no block of the section uses any more, so read the blocks of each section
named to find the ones that are there, and a section of more distinct states than a
palette holds is named whenever the block exists. The way to find blocks that stand in a
chunk, such as on `chunk_load`. None for a stale handle, on a client, and for a chunk
that isn't loaded; it loads nothing.

```rust
pub fn sections_with_block(self, host: &dyn Host, block: BlockKey) -> Option<Vec<i32>>;
```

### `set_forced`

Side: server.
`/forceload add` or `remove` of one chunk (`ServerLevel.setChunkForced`):
true when the forced set changed. A forced chunk is kept loaded and
entity ticking, saved with the level, and the level keeps ticking
without a player. This is the world's own `/forceload` state, not a
ticket the mod owns: the chunk stays forced across restarts, and after
the mod is unloaded or removed, until `set_forced(false)` or
`/forceload remove` clears it. A successful add loads the chunk before
returning. If streaming is paused, the ticket is recorded and takes
effect when its level starts streaming. False for a stale handle, on a
client, outside the world, or when adding after generation has stopped.

```rust
pub fn set_forced(self, host: &mut dyn ServerHost, forced: bool) -> bool;
```

### `set_mod_forced`

Side: server.
The chunk ticket of `controller` for `owner` on `chunk`
(`TicketController.forceChunk`): true when the controller's tickets
changed. Authorized by the registry-issued `controller` handle itself,
without consulting the current caller.
A chunk stays forced, entity ticking and saved, and its level keeps
ticking, while any ticket or `/forceload` holds it. With
`natural_spawning` the chunk joins the spawning chunks (inhabited
time, thunder, a spawn attempt) while it lies in the spawning area of a
player (`ChunkMap.collectSpawningChunks`); the local mob cap still lets
mobs spawn only with a non-spectator within 128 blocks. One
owner holds a plain and a natural-spawning ticket on a chunk apart. Tickets are
scoped by (controller, owner, chunk), so two owners in one chunk, or
two controllers, release separately. They are saved in
`data/sunrise/mod_chunk_tickets.dat` under the controller's id; when
the world loads, those of a controller no loaded mod registers are
discarded. False for an invalid controller handle (such as one from a
refused registration or another registration table), on a client, for a
chunk outside the world and for a level the server has not opened.

```rust
pub fn set_mod_forced(self, host: &mut dyn ServerHost, controller: TicketController, owner: TicketOwner, forced: bool, natural_spawning: bool) -> bool;
```

### `snapshot`

Side: both.
Captures an immutable, thread-safe snapshot of this loaded chunk's sections (blocks, 3D
quart biomes, sky/block light) and heightmaps, usable off-thread without holding a `Host`.

Block entities and entities are not included in the snapshot. Capture shares the chunk's
copy-on-write section allocations with no array copies and no count cap; holding a snapshot
pins those sections in memory after unload and causes the live chunk's next block, biome,
or light edit to any still-shared section to copy that section before mutating it.

Returns `None` if the handle is stale or the chunk is not currently resident in its level
(works on open server levels, active or parked, and on a logged-in client's loaded level).

```rust
pub fn snapshot(self, host: &dyn Host) -> Option<ChunkSnapshot>;
```

### `status`

Side: server.
The status of a loaded chunk. Proto chunks are not exposed here.

```rust
pub fn status(self, host: &dyn Host) -> Option<ChunkStatus>;
```

### `visit_watchers`

Side: server.
`ChunkMap.getPlayers(pos, false)`: the players watching this chunk, those
it is inside the view of and was sent to, in the order the server keeps
its players. A player watches it from its `chunk_watch` until it leaves
the view. Fake players watch nothing. Loaded or not, a chunk nobody
watches completes without a call. A stale handle returns `Stale`; an unreadable side or
backend returns `Unavailable`. Return `Break(())` to stop and return it to the caller.

```rust
pub fn visit_watchers(self, host: &dyn Host, visit: &mut dyn FnMut(PlayerRef) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, LevelReadError>;
```
