# `MinecartRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A vanilla `AbstractMinecart`, narrowed from an entity with `host.minecart(entity)`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: command, custom_display_block, damage, display_offset, entity, flipped, fuel, fuse, hopper_enabled, hurt_time, is_on_rails, kind, max_speed, prime_fuse, push, set_command, set_custom_display_block, set_damage, set_display_offset, set_flipped, set_fuel, set_hopper_enabled, set_hurt_time, set_push

### `command`

Side: server.
A command block minecart's command (`MinecartCommandBlock.getCommandBlock().getCommand()`).
None for another kind of cart.

```rust
pub fn command(self, host: &dyn Host) -> Option<String>;
```

### `custom_display_block`

Side: server.
`AbstractMinecart.customDisplayBlockState`: the block the cart shows in
place of its kind's default, None (inner) when it has none.

```rust
pub fn custom_display_block(self, host: &dyn Host) -> Option<Option<BlockState>>;
```

### `damage`

Side: server.
`VehicleEntity.getDamage`, the wobble damage (`DATA_ID_DAMAGE`).

```rust
pub fn damage(self, host: &dyn Host) -> Option<f32>;
```

### `display_offset`

Side: server.
`AbstractMinecart.getDisplayOffset`, in sixteenths of a block: the set
offset, else the kind's default.

```rust
pub fn display_offset(self, host: &dyn Host) -> Option<i32>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `flipped`

Side: server.
`AbstractMinecart.isFlipped`.

```rust
pub fn flipped(self, host: &dyn Host) -> Option<bool>;
```

### `fuel`

Side: server.
`MinecartFurnace`'s fuel ticks; None for another kind of cart.

```rust
pub fn fuel(self, host: &dyn Host) -> Option<i32>;
```

### `fuse`

Side: server.
`MinecartTNT`'s fuse ticks, -1 when it is not primed; None for another
kind of cart.

```rust
pub fn fuse(self, host: &dyn Host) -> Option<i32>;
```

### `hopper_enabled`

Side: server.
`MinecartHopper.isEnabled`; None for another kind of cart.

```rust
pub fn hopper_enabled(self, host: &dyn Host) -> Option<bool>;
```

### `hurt_time`

Side: server.
`VehicleEntity.getHurtTime`, the wobble ticks (`DATA_ID_HURT`).

```rust
pub fn hurt_time(self, host: &dyn Host) -> Option<i32>;
```

### `is_on_rails`

Side: server.
`AbstractMinecart.isOnRails`.

```rust
pub fn is_on_rails(self, host: &dyn Host) -> Option<bool>;
```

### `kind`

Side: server.
Which `AbstractMinecart` subclass the cart is.

```rust
pub fn kind(self, host: &dyn Host) -> Option<MinecartKind>;
```

### `max_speed`

Side: server.
`AbstractMinecart.getMaxSpeed`, in blocks per tick: the old behaviour's
0.4 (0.2 in water), or with the `minecart_improvements` experiment the
`max_minecart_speed` rule over 20 (halved in water). A furnace minecart
takes half of that, three quarters in water (`MinecartFurnace`).

```rust
pub fn max_speed(self, host: &dyn Host) -> Option<f64>;
```

### `prime_fuse`

Side: server.
`MinecartTNT.primeFuse(null)`: an 80 tick fuse, the primed sound and
entity event 70 for clients. False for another kind of cart, or with
the `tnt_explodes` rule off.

```rust
pub fn prime_fuse(self, host: &mut dyn ServerHost) -> bool;
```

### `push`

Side: server.
A furnace minecart's push (`MinecartFurnace.push`): the way its fuel drives it on rails,
x and z; its y part stays between ticks and sets the push's length. None for another
kind of cart.

```rust
pub fn push(self, host: &dyn Host) -> Option<[f64;3]>;
```

### `set_command`

Side: server.
Sets a command block minecart's command (`BaseCommandBlock.setCommand`, which resets the
success count), then `MinecartCommandBase.onUpdated`, as the edit screen's save does: the
synced command and last output follow, so clients' editors show the new command. The
output and its tracking are kept, and no chat note is sent. An activator rail then runs
the new command. False for another kind of cart.

```rust
pub fn set_command(self, host: &mut dyn ServerHost, command: &str) -> bool;
```

### `set_custom_display_block`

Side: server.
Sets the block the cart shows, or with None its kind's default again:
saved as `DisplayState` and synced to clients. False for a state the
registry doesn't know, as the loader drops one that does not decode.

```rust
pub fn set_custom_display_block(self, host: &mut dyn ServerHost, state: Option<BlockState>) -> bool;
```

### `set_damage`

Side: server.
`VehicleEntity.setDamage`: synced to clients. The tick counts it down
only while positive.

```rust
pub fn set_damage(self, host: &mut dyn ServerHost, damage: f32) -> bool;
```

### `set_display_offset`

Side: server.
`AbstractMinecart.setDisplayOffset`, in sixteenths of a block: saved as
`DisplayOffset` (only off the kind's default) and synced to clients.

```rust
pub fn set_display_offset(self, host: &mut dyn ServerHost, offset: i32) -> bool;
```

### `set_flipped`

Side: server.
`AbstractMinecart.setFlipped`; saved as `FlippedRotation`, not synced.

```rust
pub fn set_flipped(self, host: &mut dyn ServerHost, flipped: bool) -> bool;
```

### `set_fuel`

Side: server.
Sets a furnace minecart's fuel ticks, any int as vanilla's field holds
it (saved as a short, the low 16 bits). False for another kind of cart.
The lit flag (`DATA_ID_FUEL`) follows with fuel above zero.

```rust
pub fn set_fuel(self, host: &mut dyn ServerHost, fuel: i32) -> bool;
```

### `set_hopper_enabled`

Side: server.
`MinecartHopper.setEnabled`: saved as `Enabled`, not synced.

```rust
pub fn set_hopper_enabled(self, host: &mut dyn ServerHost, enabled: bool) -> bool;
```

### `set_hurt_time`

Side: server.
`VehicleEntity.setHurtTime`: synced to clients.

```rust
pub fn set_hurt_time(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_push`

Side: server.
Sets a furnace minecart's push, as a player's click with fuel sets it toward them
(`MinecartFurnace.interact`): a cart a mod drives runs that way while it has fuel. False
for another kind of cart or a push that isn't finite.

```rust
pub fn set_push(self, host: &mut dyn ServerHost, push: [f64;3]) -> bool;
```
