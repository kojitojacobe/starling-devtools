# `MicRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

An owning handle to a live microphone capture stream on this client.

Read captured PCM frames from any thread with [`read`](Self::read) without waiting for a tick
or running on the OS audio callback. Calling [`close`](Self::close) or dropping the handle
stops capture and releases the OS input device before returning. If the OS device disconnects
or errors, [`is_open`](Self::is_open) flips to `false` and the failed OS stream is released
promptly without waiting for `close`, drop, or a tick.

```compile_fail,E0277
fn requires_wire<T: mod_api::wire::Wire>() {}
requires_wire::<mod_api::MicRef>();
```

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: channels, close, dropped_frames, is_open, rate, read

### `channels`

Channel count of the captured PCM (`1` for mono or `2` for stereo).

```rust
pub fn channels(&self) -> u8;
```

### `close`

Stops capture and waits for the stream's teardown thread to release the OS input device
before returning. Idempotent, and also called automatically on drop.

```rust
pub fn close(&self);
```

### `dropped_frames`

Cumulative captured frames dropped from the bounded [`MIC_RING_MAX_MS`] ms ring because
the reader fell behind.

```rust
pub fn dropped_frames(&self) -> u64;
```

### `is_open`

Whether capture is still active; `false` after [`close`](Self::close) or if the OS input
device disconnects or errors (the failed OS stream is released promptly without waiting for
`close`, drop, or a tick).

```rust
pub fn is_open(&self) -> bool;
```

### `rate`

Sample rate of the captured PCM, in Hz.

```rust
pub fn rate(&self) -> u32;
```

### `read`

Reads whole interleaved signed 16-bit PCM frames into `pcm` without blocking or waiting on
a tick. Only validated whole frames are written: any suffix beyond `returned * channels`
(including any trailing incomplete frame) is left untouched. Returns `0` immediately without
blocking or modifying `pcm` when no frames are ready, after [`close`](Self::close), or if
another thread is concurrently inside `read` on the same handle.

```rust
pub fn read(&self, pcm: &mut [i16]) -> u32;
```
