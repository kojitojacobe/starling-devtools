# Tipos: `PreparedBlockDrops` — a lista viva do hook `block_drops`

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). A parte "Referência" é extraída do código (comentários oficiais + assinaturas). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/block/prepared_drops.rs` (e `ItemDrop` em `item/types.rs`)

## Para que serve

`event.drops` no hook `block_drops` é uma lista **viva** dos itens que o bloco vai soltar (as
posições e velocidades já foram sorteadas). Dá para ler, editar no lugar, tirar e pôr itens.

```rust
fn block_drops(&self, _level: &dyn LevelHost, event: &mut BlockDropsEvent<'_>) -> Flow {
    // copiar as pilhas e esvaziar (juntar drops em outro ponto):
    let pilhas: Vec<ItemStack> = event.drops.iter().filter_map(|d| d.stack().and_then(|s| s.project())).collect();
    event.drops.clear();
    event.experience = 0;
    // ou: só tirar um item
    // event.drops.retain(|d| d.stack().is_some_and(|s| s.item() != semente));
    Flow::Continue
}
```

- `iter()` dá `PreparedDropView` (só leitura); `get_mut(i)` dá `PreparedDropMut` (editar posição,
  velocidade, dono, idade...). Editar no lugar mantém o sorteio do vanilla.
- `push`/`insert`/`replace` recebem um `ItemDrop` (pilha + posição + velocidade + atraso...);
  um `ItemDrop` vem de `view.to_item_drop()`.

### Armadilha: `destroy_block` com `collect`

`LevelRef::destroy_block(host, pos, drop, tool, breaker, collect)` com `collect = true` devolve as
pilhas em vez de soltá-las, **mas passa pelo hook `block_drops`**. Se o seu mod também absorve
drops nesse hook (juntar drops), pause a absorção durante a chamada, ou a lista volta vazia.
(Utilities 0.9.0: `drops::set_paused` em volta da colheita da enxada.)

## Referência (extraída do código)

### `new`

> **Oculta (`#[doc(hidden)]`): uso interno do jogo, não chame de um mod.**

Wrap the engine's prepared drop storage.

```rust
pub fn new(access: &'a mut dyn PreparedBlockDropsAccess) -> Self;
```

### `len`

Number of prepared drops currently in the list.

```rust
pub fn len(&self) -> usize;
```

### `is_empty`

Whether there are currently no prepared drops.

```rust
pub fn is_empty(&self) -> bool;
```

### `get`

Borrow the prepared drop at `index`, or `None` if `index` is out of bounds.

```rust
pub fn get(&self, index: usize) -> Option<PreparedDropView<'_>>;
```

### `get_mut`

Mutably borrow the prepared drop at `index`, or `None` if `index` is out of bounds.

```rust
pub fn get_mut(&mut self, index: usize) -> Option<PreparedDropMut<'_>>;
```

### `iter`

Iterate over every prepared drop in order without projecting component patches.

```rust
pub fn iter(&self) -> impl Iterator<Item = PreparedDropView<'_>> + '_;
```

### `push`

Append a drop to the end of the prepared drop list. Returns `Err(StackWriteError)` without mutating the list if `drop.stack` is invalid.

```rust
pub fn push(&mut self, drop: ItemDrop) -> Result<(), StackWriteError>;
```

### `insert`

Insert a drop at `index`. Returns `Ok(false)` without panicking if `index > self.len()`, or `Err(StackWriteError)` without mutating the list if `drop.stack` is invalid.

```rust
pub fn insert(&mut self, index: usize, drop: ItemDrop) -> Result<bool, StackWriteError>;
```

### `replace`

Replace the drop at `index`. Returns `Ok(false)` without panicking if `index >= self.len()`, or `Err(StackWriteError)` leaving the existing entry intact if `drop.stack` is invalid.

```rust
pub fn replace(&mut self, index: usize, drop: ItemDrop) -> Result<bool, StackWriteError>;
```

### `remove`

Remove the drop at `index`. Returns `false` if `index` is out of bounds.

```rust
pub fn remove(&mut self, index: usize) -> bool;
```

### `pop`

Remove the last prepared drop. Returns `false` if the list is empty.

```rust
pub fn pop(&mut self) -> bool;
```

### `clear`

Remove every prepared drop from the list.

```rust
pub fn clear(&mut self);
```

### `truncate`

Shorten the list to at most `len` prepared drops.

```rust
pub fn truncate(&mut self, len: usize);
```

### `swap`

Swap the drops at `a` and `b` in place. Returns `false` if either index is out of bounds.

```rust
pub fn swap(&mut self, a: usize, b: usize) -> bool;
```

### `retain`

Retain only the drops for which `keep` returns `true`, preserving order and existing entry identity without projecting stacks unless `keep` does.

```rust
pub fn retain(&mut self, mut keep: impl FnMut(PreparedDropView<'_>) -> bool);
```

### `stack`

Borrow this drop's stack without encoding its components. Returns `None` if the backing stack cannot be represented as a nonempty mod-API stack.

```rust
pub fn stack(&self) -> Option<ItemStackView<'a>>;
```

### `position`

Where the item entity will appear, in blocks.

```rust
pub fn position(&self) -> [f64; 3];
```

### `velocity`

The item entity's motion in blocks per tick.

```rust
pub fn velocity(&self) -> [f64; 3];
```

### `pickup_delay`

Signed ticks before a player may pick up the item entity (`ItemEntity.pickupDelay`; 32767 is vanilla's infinite-delay sentinel).

```rust
pub fn pickup_delay(&self) -> i32;
```

### `thrower`

`ItemEntity.setThrower`: the UUID of the entity that threw it, if any.

```rust
pub fn thrower(&self) -> Option<u128>;
```

### `target`

`ItemEntity.setTarget`: the UUID of the only player who may pick it up, if any.

```rust
pub fn target(&self) -> Option<u128>;
```

### `no_gravity`

`Entity.setNoGravity`: whether the item entity ignores gravity.

```rust
pub fn no_gravity(&self) -> bool;
```

### `age`

The item entity's starting `age` in ticks ([`ItemDrop::UNLIMITED_LIFETIME`] never despawns).

```rust
pub fn age(&self) -> i32;
```

### `to_item_drop`

Copy this prepared drop into an owned [`ItemDrop`], projecting its stack's components on demand. Returns `None` if the stack cannot be projected.

```rust
pub fn to_item_drop(&self) -> Option<ItemDrop>;
```

### `as_view`

Borrow this drop as a read-only [`PreparedDropView`].

```rust
pub fn as_view(&self) -> PreparedDropView<'_>;
```

### `stack`

Borrow this drop's stack without encoding its components. Returns `None` if the backing stack cannot be represented as a nonempty mod-API stack.

```rust
pub fn stack(&self) -> Option<ItemStackView<'_>>;
```

### `position`

Where the item entity will appear, in blocks.

```rust
pub fn position(&self) -> [f64; 3];
```

### `velocity`

The item entity's motion in blocks per tick.

```rust
pub fn velocity(&self) -> [f64; 3];
```

### `pickup_delay`

Signed ticks before a player may pick up the item entity (`ItemEntity.pickupDelay`; 32767 is vanilla's infinite-delay sentinel).

```rust
pub fn pickup_delay(&self) -> i32;
```

### `thrower`

`ItemEntity.setThrower`: the UUID of the entity that threw it, if any.

```rust
pub fn thrower(&self) -> Option<u128>;
```

### `target`

`ItemEntity.setTarget`: the UUID of the only player who may pick it up, if any.

```rust
pub fn target(&self) -> Option<u128>;
```

### `no_gravity`

`Entity.setNoGravity`: whether the item entity ignores gravity.

```rust
pub fn no_gravity(&self) -> bool;
```

### `age`

The item entity's starting `age` in ticks ([`ItemDrop::UNLIMITED_LIFETIME`] never despawns).

```rust
pub fn age(&self) -> i32;
```

### `to_item_drop`

Copy this prepared drop into an owned [`ItemDrop`], projecting its stack's components on demand. Returns `None` if the stack cannot be projected.

```rust
pub fn to_item_drop(&self) -> Option<ItemDrop>;
```

### `set_stack`

Replace this drop's stack in place. Returns `Err(StackWriteError)` and leaves the existing stack intact if `stack` is invalid.

```rust
pub fn set_stack(&mut self, stack: ItemStack) -> Result<(), StackWriteError>;
```

### `set_position`

Set where the item entity will appear, in blocks.

```rust
pub fn set_position(&mut self, position: [f64; 3]);
```

### `set_velocity`

Set the item entity's motion in blocks per tick.

```rust
pub fn set_velocity(&mut self, velocity: [f64; 3]);
```

### `set_pickup_delay`

Set signed ticks before a player may pick up the item entity (`ItemEntity.setPickUpDelay`; 32767 is vanilla's infinite-delay sentinel).

```rust
pub fn set_pickup_delay(&mut self, pickup_delay: i32);
```

### `set_thrower`

Set `ItemEntity.setThrower`: the UUID of the entity that threw it.

```rust
pub fn set_thrower(&mut self, thrower: Option<u128>);
```

### `set_target`

Set `ItemEntity.setTarget`: the UUID of the only player who may pick it up.

```rust
pub fn set_target(&mut self, target: Option<u128>);
```

### `set_no_gravity`

Set `Entity.setNoGravity`: whether the item entity ignores gravity.

```rust
pub fn set_no_gravity(&mut self, no_gravity: bool);
```

### `set_age`

Set the item entity's starting `age` in ticks ([`ItemDrop::UNLIMITED_LIFETIME`] never despawns).

```rust
pub fn set_age(&mut self, age: i32);
```

