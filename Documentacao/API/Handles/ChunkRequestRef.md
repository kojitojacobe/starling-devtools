# `ChunkRequestRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Handle to a non-blocking chunk load or generation request queued on a server level
(`LevelRef::request_chunk`).

The handle identifies one request made by the calling mod; pass it to
[`ChunkRequestRef::cancel`] to cancel the request and release its level-33
(`ChunkLevel.FULL_CHUNK_LEVEL`) ticket before completion, or match it against
[`CompletedChunkRequest::request`] returned by `LevelRef::drain_chunk_requests`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: cancel, level

### `cancel`

Side: server.
Cancels a pending (or undrained) request owned by the calling mod and releases its
level-33 (`ChunkLevel.FULL_CHUNK_LEVEL`) ticket immediately. Returns `true` if the
request was still active.

```rust
pub fn cancel(self, host: &mut dyn crate::ServerHost) -> bool;
```

### `level`

The server level this request targets.

```rust
pub fn level(self) -> LevelRef;
```
