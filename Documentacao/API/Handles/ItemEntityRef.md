# `ItemEntityRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A dropped item entity of the open world, narrowed with `host.item_entity`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: age, entity, owner, pickup_delay, set_default_pickup_delay, set_never_pickup, set_no_pickup_delay, set_pickup_delay, set_stack, set_target, target, with_stack

### `age`

Side: server.
`ItemEntity.getAge`, including negative lifetime sentinels.

```rust
pub fn age(self, host: &dyn Host) -> Option<i32>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `owner`

Side: server.
`ItemEntity.getOwner`: the thrower as a resolved entity, not the pickup
target. None for no thrower, an unloaded or different-level thrower,
an unavailable handle, or one Sunrise cannot resolve.

```rust
pub fn owner(self, host: &dyn Host) -> Option<EntityRef>;
```

### `pickup_delay`

Side: server.
The signed pickup delay (`ItemEntity.pickupDelay`). `32767` is vanilla's
infinite-delay sentinel (`set_never_pickup`). `None` when the handle is
unavailable or outside a server.

```rust
pub fn pickup_delay(self, host: &dyn Host) -> Option<i32>;
```

### `set_default_pickup_delay`

Side: server.
`ItemEntity.setDefaultPickUpDelay`: ten ticks.

```rust
pub fn set_default_pickup_delay(self, host: &mut dyn ServerHost) -> bool;
```

### `set_never_pickup`

Side: server.
`ItemEntity.setNeverPickUp`: the infinite-delay sentinel 32767.

```rust
pub fn set_never_pickup(self, host: &mut dyn ServerHost) -> bool;
```

### `set_no_pickup_delay`

Side: server.
`ItemEntity.setNoPickUpDelay`.

```rust
pub fn set_no_pickup_delay(self, host: &mut dyn ServerHost) -> bool;
```

### `set_pickup_delay`

Side: server.
`ItemEntity.setPickUpDelay`. An open transaction restores the previous delay on abort.

```rust
pub fn set_pickup_delay(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_stack`

Side: server.
Writes a stack using `ItemEntity.setItem`. Passing `None` or an air stack
stores an empty stack, which normal `ItemEntity.tick` discards on its next
tick (use the removal handle to discard immediately). `Ok(false)` for an
unavailable item or outside a server.

The new stack is visible immediately. This write joins the item's level's
innermost transaction, if any; abort restores the old stack for the same resident
item. A block-entity tick does not open a transaction automatically;
use the tick scope's `transaction` to commit this write and a subject
edit together.

```rust
pub fn set_stack(self, host: &mut dyn ServerHost, stack: Option<ItemStack>) -> Result<bool, StackWriteError>;
```

### `set_target`

Side: server.
`ItemEntity.setTarget`; None allows any player to pick it up.
An open transaction restores the previous target on abort.

```rust
pub fn set_target(self, host: &mut dyn ServerHost, target: Option<u128>) -> bool;
```

### `target`

Side: server.
The UUID set by `ItemEntity.setTarget`, limiting pickup to that player;
None also means an unavailable item. This is not the thrower.

```rust
pub fn target(self, host: &dyn Host) -> Option<u128>;
```

### `with_stack`

Read the live `ItemEntity.getItem` on the server, without copying the stack.
This sees earlier writes, including those in an open transaction. Aborting that
transaction rolls back its journaled writes.

Returns `Some` of `read`'s result, or `None` without calling it if the item was
removed, the handle is stale, or the stack is unavailable. Use
[`ItemStackView::project`] to read components or keep an owned stack past the callback.

```rust
pub fn with_stack<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
```
