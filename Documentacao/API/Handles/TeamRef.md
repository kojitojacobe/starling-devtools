# `TeamRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

One of the scoreboard's teams of an open server world (vanilla's `PlayerTeam`). It holds the
world's epoch and an identity the board gave the team when it was added, so a team that was
removed (even if its name was added again) or a handle from an earlier open reads as stale:
reads answer `None`, [`TeamError::Stale`] or [`TeamMembersReadError::Stale`], and writes
change nothing.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: collision_rule, color, death_message_visibility, display_name, friendly_fire, join, leave, name, name_tag_visibility, prefix, remove, see_friendly_invisibles, set_collision_rule, set_color, set_death_message_visibility, set_display_name, set_friendly_fire, set_name_tag_visibility, set_prefix, set_see_friendly_invisibles, set_suffix, suffix, visit_members

### `collision_rule`

Side: server.
`PlayerTeam.getCollisionRule`.

```rust
pub fn collision_rule(self, host: &dyn Host) -> Option<CollisionRule>;
```

### `color`

Side: server.
`PlayerTeam.getColor`: None inside the Ok when the team has none.

```rust
pub fn color(self, host: &dyn Host) -> Result<Option<TeamColor>, TeamError>;
```

### `death_message_visibility`

Side: server.
`PlayerTeam.getDeathMessageVisibility`.

```rust
pub fn death_message_visibility(self, host: &dyn Host) -> Option<TeamVisibility>;
```

### `display_name`

Side: server.
`PlayerTeam.getDisplayName`.

```rust
pub fn display_name(self, host: &dyn Host) -> Result<Text, TeamError>;
```

### `friendly_fire`

Side: server.
`PlayerTeam.isAllowFriendlyFire`.

```rust
pub fn friendly_fire(self, host: &dyn Host) -> Option<bool>;
```

### `join`

Side: server.
`Scoreboard.addPlayerToTeam`: the holder leaves the team it is on, if any (this one
included), then joins this one, so it is on exactly one team. Returns whether the
team's member set changed. Refused with [`TeamError::Stale`] for a stale handle and
[`TeamError::UnknownHolder`] for a holder that does not resolve.

```rust
pub fn join(self, host: &mut dyn ServerHost, holder: ScoreHolder) -> Result<bool, TeamError>;
```

### `leave`

Side: server.
`Scoreboard.removePlayerFromTeam(holder, team)`: false when the holder is not on this
team (vanilla throws), the handle is stale or the holder does not resolve.

```rust
pub fn leave(self, host: &mut dyn ServerHost, holder: ScoreHolder) -> bool;
```

### `name`

Side: server.
`PlayerTeam.getName`: the borrowed name, or None for a stale handle.

```rust
pub fn name(self, host: &dyn Host) -> Option<&str>;
```

### `name_tag_visibility`

Side: server.
`PlayerTeam.getNameTagVisibility`.

```rust
pub fn name_tag_visibility(self, host: &dyn Host) -> Option<TeamVisibility>;
```

### `prefix`

Side: server.
`PlayerTeam.getPlayerPrefix`.

```rust
pub fn prefix(self, host: &dyn Host) -> Result<Text, TeamError>;
```

### `remove`

Side: server.
`Scoreboard.removePlayerTeam`: its members are on no team and the handle (and any other
for it) is stale for good, even if the name is added again.

```rust
pub fn remove(self, host: &mut dyn ServerHost) -> bool;
```

### `see_friendly_invisibles`

Side: server.
`PlayerTeam.canSeeFriendlyInvisibles`.

```rust
pub fn see_friendly_invisibles(self, host: &dyn Host) -> Option<bool>;
```

### `set_collision_rule`

Side: server.
`PlayerTeam.setCollisionRule`. False for a stale handle.

```rust
pub fn set_collision_rule(self, host: &mut dyn ServerHost, rule: CollisionRule) -> bool;
```

### `set_color`

Side: server.
`PlayerTeam.setColor`: None clears it. False for a stale handle.

```rust
pub fn set_color(self, host: &mut dyn ServerHost, color: Option<TeamColor>) -> bool;
```

### `set_death_message_visibility`

Side: server.
`PlayerTeam.setDeathMessageVisibility`. False for a stale handle.

```rust
pub fn set_death_message_visibility(self, host: &mut dyn ServerHost, visibility: TeamVisibility) -> bool;
```

### `set_display_name`

Side: server.
`PlayerTeam.setDisplayName`: members' clients are sent the change.

`name` is bounded as every `Text` is: one deeper than 512 component nodes is refused with
[`TeamError::Text`] before any change.

```rust
pub fn set_display_name(self, host: &mut dyn ServerHost, name: Text) -> Result<(), TeamError>;
```

### `set_friendly_fire`

Side: server.
`PlayerTeam.setAllowFriendlyFire`. False for a stale handle.

```rust
pub fn set_friendly_fire(self, host: &mut dyn ServerHost, allowed: bool) -> bool;
```

### `set_name_tag_visibility`

Side: server.
`PlayerTeam.setNameTagVisibility`. False for a stale handle.

```rust
pub fn set_name_tag_visibility(self, host: &mut dyn ServerHost, visibility: TeamVisibility) -> bool;
```

### `set_prefix`

Side: server.
`PlayerTeam.setPlayerPrefix`, with the bound on `Text` of `set_display_name`.

```rust
pub fn set_prefix(self, host: &mut dyn ServerHost, prefix: Text) -> Result<(), TeamError>;
```

### `set_see_friendly_invisibles`

Side: server.
`PlayerTeam.setSeeFriendlyInvisibles`. False for a stale handle.

```rust
pub fn set_see_friendly_invisibles(self, host: &mut dyn ServerHost, allowed: bool) -> bool;
```

### `set_suffix`

Side: server.
`PlayerTeam.setPlayerSuffix`, with the bound on `Text` of `set_display_name`.

```rust
pub fn set_suffix(self, host: &mut dyn ServerHost, suffix: Text) -> Result<(), TeamError>;
```

### `suffix`

Side: server.
`PlayerTeam.getPlayerSuffix`.

```rust
pub fn suffix(self, host: &dyn Host) -> Result<Text, TeamError>;
```

### `visit_members`

Side: server.
Visit `PlayerTeam.getPlayers` in the team's native Java hash set order, which
vanilla leaves unspecified. The visitor gets each holder key as a borrowed
`&str`, valid only during that callback, including names that do not resolve
to an online player. No result list is built and no names are copied.

The visitor can make shared reads on the same host. Return `ControlFlow::Continue(())`
to keep visiting or `ControlFlow::Break(())` to stop. The visit returns
`Ok(ControlFlow::Break(()))` if stopped or `Ok(ControlFlow::Continue(()))` on
completion, including an empty team. [`TeamMembersReadError::Stale`] and
[`TeamMembersReadError::Unavailable`] are refusals: neither calls the visitor.

To retain a name, make an owned copy in the visitor. For a scoreboard write,
collect the names you need, then use `ScoreHolder::Name(name)` with the mutable
host after the visit.

```rust
pub fn visit_members(self, host: &dyn Host, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, TeamMembersReadError>;
```
