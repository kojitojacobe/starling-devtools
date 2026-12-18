# `AudioStreamRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

The controls for an open mod audio stream.

Keep the handle while the stream should play. Dropping it stops the stream, as [`stop`]
does. [`set_flat`], [`set_position`], [`set_volume`], [`state`] and [`stop`] work from any
thread, including a `Network`-thread payload handler, without a [`ClientHost`] and without
waiting on the mixer or a client tick. [`set_entity`] takes a [`ClientHost`] on the client
thread to resolve entity placement eagerly.

[`set_flat`]: AudioStreamRef::set_flat
[`set_position`]: AudioStreamRef::set_position
[`set_entity`]: AudioStreamRef::set_entity
[`set_volume`]: AudioStreamRef::set_volume
[`state`]: AudioStreamRef::state
[`stop`]: AudioStreamRef::stop

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: set_entity, set_flat, set_position, set_volume, state, stop

### `set_entity`

Moves the stream to follow `entity` on the client thread, resolving its position eagerly
through `host`. False, changing nothing, when the client does not currently track
`entity`, its position is not finite, or once the stream has stopped. Stereo streams
accept any tracked entity and play un-spatialized. A successful call publishes the
placement immediately, including in a client executor task.

In `client_setup`, use `if let Some(executor) = host.client_executor()` to obtain a
[`ClientExecutor`](crate::ClientExecutor), then clone it into a network-thread
producer holding an `EntityRef`.
The task runs after the packet phase, so even a removal or level change published
during packet handling can make the handle stale. Retarget without borrowing a host
or a live payload context:

```
# use mod_api::{AudioStreamRef, ClientExecutor, EntityRef};
# use std::sync::Arc;
# fn retarget(executor: &ClientExecutor, stream: Arc<AudioStreamRef>, entity: EntityRef) {
let executor = executor.clone();
executor.execute(Box::new(move |host| {
    if !stream.set_entity(host, entity) {
        eprintln!("Audio retarget refused: stream stopped or entity unavailable");
    }
}));
# }
```

```rust
pub fn set_entity(&self, host: &dyn ClientHost, entity: EntityRef) -> bool;
```

### `set_flat`

Moves the stream to [`StreamPlacement::Flat`] (at the listener, with no panning or
distance fade). Callable from any thread without a [`ClientHost`] and never waits on the
mixer. Publishes the placement immediately; false once the stream has stopped.

```rust
pub fn set_flat(&self) -> bool;
```

### `set_position`

Moves the stream to [`StreamPlacement::At(at)`]. Callable from any thread without a
[`ClientHost`] and never waits on the mixer. False, changing nothing, when any coordinate
is not finite or once the stream has stopped. Stereo streams accept any finite position
and play un-spatialized. A successful call publishes the placement immediately.

```rust
pub fn set_position(&self, at: [f64;3]) -> bool;
```

### `set_volume`

Sets the stream's own volume (clamped to `0.0..=1.0`), from the next output buffer. False,
changing nothing, for NaN and once the stream has stopped.

```rust
pub fn set_volume(&self, volume: f32) -> bool;
```

### `state`

Whether the stream is playing or stopped. A dry or muted stream is still
[`AudioStreamState::Playing`] while open.

```rust
pub fn state(&self) -> AudioStreamState;
```

### `stop`

Ends the stream for good. It happens on drop too.

```rust
pub fn stop(&self);
```
