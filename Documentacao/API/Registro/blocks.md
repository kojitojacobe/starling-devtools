# Registro: `blocks`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/blocks.rs`

Which block keys each scoped hook has a prepared subscriber for, and which keys' parts answer
`explosion_resistance` impurely: plain bits, read on any thread. It holds no part, no mod
handle and no callable, so a tick phase may hold an `Arc` of it for the phase's length while
the tick thread replaces the table between phases.

```rust
pub struct ListenIndex {
    /// A bit per block key, for each hook that has a subscriber.
    hooks: Vec<Option<Box<[u64]>>>,
    /// A bit per block key that has a part whose `explosion_resistance` answer is not pure.
    explosion_impure: Box<[u64]>,
}
```

#### Métodos de `ListenIndex`

- Whether `hook` has a prepared subscriber for the block key.
  ```rust
  pub fn listens(&self, hook: HookId, key: crate::BlockKey) -> bool;
  ```
- Whether every part on the block key that answers `explosion_resistance` declares the
  ```rust
  pub fn explosion_resistance_pure(&self, key: crate::BlockKey) -> bool;
  ```
The listen index of this thread's game parts, as they stand now: empty before the game
resolved its parts. A tick phase takes it once, when the phase starts.

```rust
pub fn game_listen_index() -> Arc<ListenIndex>;
```

What a tick phase's workers answer "who listens" from: the listen index and each block state's
block key, plain data held by `Arc` so the phase keeps the tables it started with. A worker
thread has no game parts and no state index of its own; inside [`enter`](Self::enter) the
engine's routing questions (`scoped_state_listens`) are answered from this instead of
answering "no listener".

```rust
pub struct ListenScope {
    listens: Arc<ListenIndex>,
    blocks: Arc<[crate::BlockKey]>,
}
```

#### Métodos de `ListenScope`

- The scope of `listens`, for the block states `blocks` names by state number.
  ```rust
  pub fn new(listens: Arc<ListenIndex>, blocks: Arc<[crate::BlockKey]>) -> Self;
  ```
- Whether `hook` has a subscriber for the block state (by number); false for a state with
  ```rust
  pub fn listens(&self, hook: HookId, state: u32) -> bool;
  ```
- Whether every part on the state's block that answers `explosion_resistance` declares the
  ```rust
  pub fn explosion_resistance_pure(&self, state: u32) -> bool;
  ```
- Run `f` on this thread with the scope in force, restoring the previous one after, even
  ```rust
  pub fn enter<R>(&self, f: impl FnOnce() -> R) -> R;
  ```
The scope's answer to [`ListenScope::listens`], or `None` outside a scope.

```rust
pub fn scoped_state_listens(hook: HookId, state: u32) -> Option<bool>;
```

The scope's answer to [`ListenScope::explosion_resistance_pure`], or `None` outside a scope.

```rust
pub fn scoped_explosion_resistance_pure(state: u32) -> Option<bool>;
```

Whether this hook has a prepared subscriber for an API block key.
The caller owns validation of the routing key.

```rust
pub fn block_key_listens(hook: HookId, key: crate::BlockKey) -> bool;
```

The ids of the mods whose parts on this API block key answer `hook`, in dispatch order: what a
diagnostic about the block's parts names.

```rust
pub fn block_key_owners(hook: HookId, key: crate::BlockKey) -> Vec<&'static str>;
```

Whether every part on this API block key that answers `explosion_resistance` declares the
answer pure (`BlockPart::explosion_resistance_is_pure`), so a batched read may ask once a state.

```rust
pub fn explosion_resistance_key_pure(key: crate::BlockKey) -> bool;
```

Whether the feature-pinned published table subscribes to this worldgen block key.

```rust
pub fn worldgen_block_key_listens(hook: HookId, key: crate::BlockKey) -> bool;
```

#### Métodos de `HookParts`

- Prepared subscribers for an API block key; missing keys have no subscribers.
  ```rust
  pub fn block_key(&self, key: Option<crate::BlockKey>) -> &[Attached<dyn BlockPart>];
  ```
- Parts for a checked API state. Key lookup does not depend on world state numbers.
  ```rust
  pub fn block_value(&self, state: crate::BlockState) -> &[Attached<dyn BlockPart>];
  ```
#### Métodos de `dyn`

- Attach `part` to block `block` (`mymod:shaft`, `minecraft:oak_log`).
  ```rust
  pub fn block_part<P: BlockPart>(&mut self, block: crate::BlockKey, part: P);
  ```
- Attach `part` to every block in tag `tag` (`minecraft:logs`, without `#`), as each game's
  ```rust
  pub fn block_part_tag<P: BlockPart>(&mut self, tag: &str, part: P);
  ```
- Answer capability `key` for block `block` with `provider`, whether or not a block entity
  ```rust
  pub fn block_capability<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, block: &crate::BlockKey, provider: impl Fn(&dyn crate::LevelHost, BlockSide, crate::BlockState, Option<crate::BlockEntityRef>, &mut crate::BlockCapabilityOffer<'_, T>, )+ Send + Sync + 'static, );
  ```
- `block_capability`, asked ahead of the game's own provider.
  ```rust
  pub fn block_capability_before_game<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, block: &crate::BlockKey, provider: impl Fn(&dyn crate::LevelHost, BlockSide, crate::BlockState, Option<crate::BlockEntityRef>, &mut crate::BlockCapabilityOffer<'_, T>, )+ Send + Sync + 'static, );
  ```
Registrar operations for blocks.

```rust
pub trait BlocksRegistrar {
    /// Request a block by canonical registry id. All mods' declarations are checked at load.
    fn block_key(&mut self, id: &str) -> crate::BlockKey;
    /// Attach `part`, of kind `kind` (its type's name), to block `block`.
    fn attach_block_part(&mut self, block: crate::BlockKey, kind: &'static str, part: Arc<dyn BlockPart>, );
    /// Attach `part`, of kind `kind`, to every block in tag `tag`.
    fn attach_block_part_tag(&mut self, tag: &str, kind: &'static str, part: Arc<dyn BlockPart>);
    /// Answer block capability `name` for block `block` with `provider`, asked ahead of the
    /// game's own when `before_game`; mods reach it through `block_capability`.
    fn provide_block_capability(&mut self, name: &'static str, block: &crate::BlockKey, before_game: bool, provider: NativeCapabilityProvider, );
}
```
