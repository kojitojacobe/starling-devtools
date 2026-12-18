# `BossBarRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A custom boss bar (vanilla's `CustomBossEvent`, the `/bossbar` ones) of an
open server world. It holds the world's epoch and the bar's UUID, so a bar
that was removed (even if its id was added again) or a handle from an
earlier open reads as `None` and changes nothing. Mob and raid bars are not
custom boss events and have no handle.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: add_player, color, create_world_fog, darken_screen, id, max, name, overlay, play_boss_music, players, remove, remove_player, set_color, set_create_world_fog, set_darken_screen, set_max, set_name, set_overlay, set_play_boss_music, set_value, set_visible, value, visible

### `add_player`

Side: server.
`CustomBossEvent.addPlayer`. False for a stale bar or an offline or
stale player. The bar is kept for the player across sessions.

```rust
pub fn add_player(self, host: &mut dyn ServerHost, player: PlayerRef) -> bool;
```

### `color`

Side: server.
`BossEvent.getColor`.

```rust
pub fn color(self, host: &dyn Host) -> Option<BossBarColor>;
```

### `create_world_fog`

Side: server.
`BossEvent.shouldCreateWorldFog`.

```rust
pub fn create_world_fog(self, host: &dyn Host) -> Option<bool>;
```

### `darken_screen`

Side: server.
`BossEvent.shouldDarkenScreen`.

```rust
pub fn darken_screen(self, host: &dyn Host) -> Option<bool>;
```

### `id`

Side: server.
The bar's id (`CustomBossEvent.customId`), or None for a stale handle.

```rust
pub fn id(self, host: &dyn Host) -> Option<String>;
```

### `max`

Side: server.
`CustomBossEvent.max`.

```rust
pub fn max(self, host: &dyn Host) -> Option<i32>;
```

### `name`

Side: server.
`BossEvent.getName`.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn name(self, host: &dyn Host) -> Result<Option<Text>, TextFormError>;
```

### `overlay`

Side: server.
`BossEvent.getOverlay`.

```rust
pub fn overlay(self, host: &dyn Host) -> Option<BossBarOverlay>;
```

### `play_boss_music`

Side: server.
`BossEvent.shouldPlayBossMusic`.

```rust
pub fn play_boss_music(self, host: &dyn Host) -> Option<bool>;
```

### `players`

Side: server.
`ServerBossEvent.getPlayers`: the bar's players who are online.

```rust
pub fn players(self, host: &dyn Host) -> Option<Vec<PlayerRef>>;
```

### `remove`

Side: server.
`/bossbar remove` (`CustomBossEvents.remove`): the bar's viewers lose it
and its handle goes stale.

```rust
pub fn remove(self, host: &mut dyn ServerHost) -> bool;
```

### `remove_player`

Side: server.
`CustomBossEvent.removePlayer`. False for a stale bar or an offline or
stale player.

```rust
pub fn remove_player(self, host: &mut dyn ServerHost, player: PlayerRef) -> bool;
```

### `set_color`

Side: server.
`ServerBossEvent.setColor`.

```rust
pub fn set_color(self, host: &mut dyn ServerHost, color: BossBarColor) -> bool;
```

### `set_create_world_fog`

Side: server.
`ServerBossEvent.setCreateWorldFog`.

```rust
pub fn set_create_world_fog(self, host: &mut dyn ServerHost, fog: bool) -> bool;
```

### `set_darken_screen`

Side: server.
`ServerBossEvent.setDarkenScreen`.

```rust
pub fn set_darken_screen(self, host: &mut dyn ServerHost, darken: bool) -> bool;
```

### `set_max`

Side: server.
`CustomBossEvent.setMax`: stored as given, and the value is kept. Only
`/bossbar set max` limits it to 1 or more.

```rust
pub fn set_max(self, host: &mut dyn ServerHost, max: i32) -> bool;
```

### `set_name`

Side: server.
`ServerBossEvent.setName`: viewers are sent the new name.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn set_name(self, host: &mut dyn ServerHost, name: Text) -> Result<bool, TextFormError>;
```

### `set_overlay`

Side: server.
`ServerBossEvent.setOverlay`.

```rust
pub fn set_overlay(self, host: &mut dyn ServerHost, overlay: BossBarOverlay) -> bool;
```

### `set_play_boss_music`

Side: server.
`ServerBossEvent.setPlayBossMusic`.

```rust
pub fn set_play_boss_music(self, host: &mut dyn ServerHost, music: bool) -> bool;
```

### `set_value`

Side: server.
`CustomBossEvent.setValue`: stored as given, as vanilla does; only the
progress shown is kept between empty and full.

```rust
pub fn set_value(self, host: &mut dyn ServerHost, value: i32) -> bool;
```

### `set_visible`

Side: server.
`ServerBossEvent.setVisible`: a hidden bar is taken off its players'
screens and keeps them.

```rust
pub fn set_visible(self, host: &mut dyn ServerHost, visible: bool) -> bool;
```

### `value`

Side: server.
`CustomBossEvent.value`.

```rust
pub fn value(self, host: &dyn Host) -> Option<i32>;
```

### `visible`

Side: server.
`ServerBossEvent.isVisible`.

```rust
pub fn visible(self, host: &dyn Host) -> Option<bool>;
```
