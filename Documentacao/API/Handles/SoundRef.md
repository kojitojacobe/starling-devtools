# `SoundRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A sound a client mod started with `play_local_sound`, to follow and control: `state`, `stop`,
`fade`, `move_to` and `set_pitch`. Each handle names one play and is never reused. Once the sound has ended, been
stopped or been cleared (leaving or changing levels stops every sound), the handle is stale: it
reads [`SoundState::Stopped`] and its writes do nothing. It stays valid across a change of
output device, which keeps the sounds playing.

Dropping or overwriting the handle doesn't stop the sound: keep a looping sound's handle while
it plays (stop it before starting another in its place), or nothing can stop it until the
player leaves the level.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: fade, move_to, set_pitch, state, stop

### `fade`

Side: client.
Fades the sound's volume to a finite target over unpaused ticks, or immediately for zero
ticks. A target of zero or less stops the sound at the end. While paused, the fade waits
and interface or music sounds keep playing. False for non-finite volume or a stale sound.

```rust
pub fn fade(self, host: &dyn ClientHost, volume: f32, ticks: u32) -> bool;
```

### `move_to`

Side: client.
Moves the playing sound to `position`, in blocks of the client's level, from the next
audio update, without restarting it. For a relative sound, this sets its offset from
the listener. False, changing nothing, if any coordinate would not be finite in the
mixer's float coordinates or if the sound is already over.

```rust
pub fn move_to(self, host: &dyn ClientHost, position: [f64;3]) -> bool;
```

### `set_pitch`

Side: client.
Sets the playing sound's base pitch from the next audio update, without restarting it.
The sound engine clamps the final pitch after sound-file scaling (`SoundEngine.calculatePitch`).
False, changing nothing, for a non-finite pitch or for a sound that is already over.

```rust
pub fn set_pitch(self, host: &dyn ClientHost, pitch: f32) -> bool;
```

### `state`

Side: client.
Where a sound `play_local_sound` started is: waiting to start, playing, or over.

```rust
pub fn state(self, host: &dyn ClientHost) -> Option<SoundState>;
```

### `stop`

Side: client.
Stops the sound for good: a waiting one never starts and a looping one never repeats.

```rust
pub fn stop(self, host: &dyn ClientHost) -> bool;
```
