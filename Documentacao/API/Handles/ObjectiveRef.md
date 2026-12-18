# `ObjectiveRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

One of the scoreboard's objectives of an open server world (vanilla's `Objective`). It holds
the world's epoch and an identity the board gave the objective when it was added, so an
objective that was removed (even if its name was added again) or a handle from an earlier
open reads as stale: reads answer `None`, [`ObjectiveError::Stale`] or
[`ObjectiveReadError::Stale`], and writes change nothing.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: add_score, criteria, display_auto_update, display_name, name, number_format, remove, render_type, reset_score, score, score_locked, set_display_auto_update, set_display_name, set_number_format, set_render_type, set_score, set_score_locked, visit_scores, visit_slots

### `add_score`

Side: server.
`ScoreAccess.add`: the new score, wrapping on overflow, with the refusals of `set_score`.

```rust
pub fn add_score(self, host: &mut dyn ServerHost, holder: ScoreHolder, delta: i32) -> Result<i32, ObjectiveError>;
```

### `criteria`

Side: server.
`Objective.getCriteria`: the borrowed criteria name (`dummy`, `trigger`, `deathCount`,
`minecraft.mined:minecraft.stone`...), or None for a stale handle.

```rust
pub fn criteria(self, host: &dyn Host) -> Option<&str>;
```

### `display_auto_update`

Side: server.
`Objective.displayAutoUpdate`: whether setting a score copies the holder's display name
into the score.

```rust
pub fn display_auto_update(self, host: &dyn Host) -> Option<bool>;
```

### `display_name`

Side: server.
`Objective.getDisplayName`.

```rust
pub fn display_name(self, host: &dyn Host) -> Result<Text, ObjectiveError>;
```

### `name`

Side: server.
`Objective.getName`: the borrowed name, or None for a stale handle.

```rust
pub fn name(self, host: &dyn Host) -> Option<&str>;
```

### `number_format`

Side: server.
`Objective.numberFormat`: None inside the Ok when the objective has none, so the slot's
default shows. A fixed text the API cannot hold is [`ObjectiveError::Text`].

```rust
pub fn number_format(self, host: &dyn Host) -> Result<Option<NumberFormat>, ObjectiveError>;
```

### `remove`

Side: server.
`Scoreboard.removeObjective`: its display slots clear, its scores go, and the handle (and
any other for it) is stale for good, even if the name is added again.

```rust
pub fn remove(self, host: &mut dyn ServerHost) -> bool;
```

### `render_type`

Side: server.
`Objective.getRenderType`.

```rust
pub fn render_type(self, host: &dyn Host) -> Option<ObjectiveRenderType>;
```

### `reset_score`

Side: server.
`Scoreboard.resetSinglePlayerScore`: removes the holder's score. False when it had none.

```rust
pub fn reset_score(self, host: &mut dyn ServerHost, holder: ScoreHolder) -> bool;
```

### `score`

Side: server.
`Scoreboard.getPlayerScoreInfo`: the holder's score, or None when it has none, a holder
that does not resolve (an offline player's entity) or a stale handle. It never creates a score.

```rust
pub fn score(self, host: &dyn Host, holder: ScoreHolder) -> Option<i32>;
```

### `score_locked`

Side: server.
`ScoreAccess.locked`, the lock `/trigger` uses: a score created at runtime starts locked,
one loaded from a save without the flag, unlocked. None when there is no score.

```rust
pub fn score_locked(self, host: &dyn Host, holder: ScoreHolder) -> Option<bool>;
```

### `set_display_auto_update`

Side: server.
`Objective.setDisplayAutoUpdate`. False for a stale handle.

```rust
pub fn set_display_auto_update(self, host: &mut dyn ServerHost, auto: bool) -> bool;
```

### `set_display_name`

Side: server.
`Objective.setDisplayName`: viewers are sent the new name.

`name` is bounded as every `Text` is: one deeper than 512 component nodes is refused with
[`ObjectiveError::Text`] before any change.

```rust
pub fn set_display_name(self, host: &mut dyn ServerHost, name: Text) -> Result<(), ObjectiveError>;
```

### `set_number_format`

Side: server.
`Objective.setNumberFormat`: None goes back to the slot's default.

```rust
pub fn set_number_format(self, host: &mut dyn ServerHost, format: Option<NumberFormat>) -> Result<(), ObjectiveError>;
```

### `set_render_type`

Side: server.
`Objective.setRenderType`. False for a stale handle.

```rust
pub fn set_render_type(self, host: &mut dyn ServerHost, render_type: ObjectiveRenderType) -> bool;
```

### `set_score`

Side: server.
`ScoreAccess.set`, creating the score at 0 first (locked). Clients are told only when
something changed. Refused with [`ObjectiveError::Stale`] for a stale handle,
[`ObjectiveError::ReadOnlyCriteria`] for a read-only criteria, and
[`ObjectiveError::UnknownHolder`] for a holder that does not resolve.

```rust
pub fn set_score(self, host: &mut dyn ServerHost, holder: ScoreHolder, value: i32) -> Result<(), ObjectiveError>;
```

### `set_score_locked`

Side: server.
`ScoreAccess.lock` and `unlock`. Clients are never sent the lock. False when the holder has no score.

```rust
pub fn set_score_locked(self, host: &mut dyn ServerHost, holder: ScoreHolder, locked: bool) -> bool;
```

### `visit_scores`

Side: server.
`Scoreboard.listPlayerScores`: visits each stored score, including zero, in the board's
holder order (which vanilla leaves unspecified). Lends the holder key only for the
callback; copy the key inside it to retain it. Return `ControlFlow::Break(())` to stop.
A complete visit, even for an empty objective, returns `Ok(Continue(()))`. Refusals
do not call the visitor.

```rust
pub fn visit_scores(self, host: &dyn Host, visit: &mut dyn for<'a>FnMut(ScoreEntry<'a>) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, ObjectiveReadError>;
```

### `visit_slots`

Side: server.
Visits the display slots that show the objective (`Scoreboard.getDisplayObjective`),
in display-ID order. Return `ControlFlow::Break(())` to stop. A complete visit, even
when there are no slots, returns `Ok(Continue(()))`. Refusals do not call the visitor.

```rust
pub fn visit_slots(self, host: &dyn Host, visit: &mut dyn FnMut(DisplaySlot) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, ObjectiveReadError>;
```
