# Registro: `block_entities`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/block_entities.rs`

The read-only discovery callback behind `Registrar::block_capability`. Call
[`BlockCapabilityOffer::offer`] with a handler constructor to answer, or leave it untouched
to decline. Discovery inputs are the same during presence checks and handler acquisition.

```rust
pub trait BlockCapabilityProvider<T: ?Sized>: Send + Sync {
    /// Decide whether to offer a handler for this site's state, optional entity and side.
    fn provide(&self, level: &dyn LevelHost, at: BlockSide, state: BlockState, entity: Option<BlockEntityRef>, offer: &mut BlockCapabilityOffer<'_, T>, );
}
```

A block capability provider, as the registrar keeps it.

```rust
pub type BlockProvider<T> = dyn BlockCapabilityProvider<T>;
```

One retained structure callback, with its owner and session-wide panic state.

```rust
pub struct RegisteredBlockEntityTransform {
    /// The mod that registered this transform and its quarantine state.
    pub owner: crate::callback_owner::CallbackOwner,
    /// The placement-local block entity transform.
    pub step: Arc<dyn crate::BlockEntityTransform>,
}
```

Snapshot the callbacks once at registry preparation for worldgen workers.

```rust
pub fn block_entity_transforms() -> std::collections::HashMap<String, RegisteredBlockEntityTransform>;
```

Owned declarations of the block entity types mods registered.
The game converts these snapshots to its content model when registration freezes.

```rust
pub fn block_entity_types() -> &'static[(&'static str, BlockEntityTypeDecl)];
```

Whether this type has a Part subscribing to `hook`.

```rust
pub fn block_entity_type_listens(hook: HookId, id: &str) -> bool;
```

Whether this block has a block entity Part subscribing to `hook`.

```rust
pub fn block_entity_block_listens(hook: HookId, block: &str) -> bool;
```

The custom providers for this capability at a resident position. None if no mod registered
for its block or its block entity type. No provider callback is run until [`BlockProviders::ask`].

```rust
pub fn block_providers<T: ?Sized + 'static>(key: &CapabilityKey<T>, host: &dyn Host, at: BlockSide, ) -> Option<BlockProviders<T>>;
```

A position's providers of one capability ([`block_providers`]).

```rust
pub struct BlockProviders<T: ?Sized + 'static> {
    entity: &'static [CapabilityPart<NativeCapabilityProvider>],
    block: &'static [CapabilityPart<NativeCapabilityProvider>],
    site: BlockCapabilitySite,
    handler: PhantomData<fn() -> Box<T>>,
}
```

#### Métodos de `dyn`

- Declare a block entity type by key. A bare name uses this mod's namespace; an explicit
  ```rust
  pub fn block_entity_type(&mut self, id: &str) -> crate::BlockEntityTypeBuilder<'_>;
  ```
- Attach a Part to a registered native type, including one another mod declares later.
  ```rust
  pub fn block_entity_part<P: BlockEntityPart>(&mut self, kind: &crate::BlockEntityTypeKey, part: P, ) -> Result<(), crate::BlockEntityPartError>;
  ```
- [`Self::block_entity_part`] for a Part with typed state (`BlockEntityPartState`):
  ```rust
  pub fn block_entity_part_with_state<P: crate::BlockEntityPartState>(&mut self, kind: &crate::BlockEntityTypeKey, part: P, ) -> Result<(), crate::BlockEntityStateError>;
  ```
- Answer capability `key` for a resident block entity of type `kind` (NeoForge
  ```rust
  pub fn block_entity_capability<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, kind: &crate::BlockEntityTypeKey, provider: impl Fn(&dyn LevelHost, BlockSide, BlockState, BlockEntityRef, &mut BlockCapabilityOffer<'_, T>, )+ Send + Sync + 'static, );
  ```
- [`Self::block_entity_capability`], asked ahead of the game's own provider.
  ```rust
  pub fn block_entity_capability_before_game<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, kind: &crate::BlockEntityTypeKey, provider: impl Fn(&dyn LevelHost, BlockSide, BlockState, BlockEntityRef, &mut BlockCapabilityOffer<'_, T>, )+ Send + Sync + 'static, );
  ```
Registrar operations for block entities.

```rust
pub trait BlockEntitiesRegistrar {
    /// Set the transform of a type declared by this mod.
    fn set_block_entity_transform(&mut self, key: crate::BlockEntityTypeKey, step: Arc<dyn crate::BlockEntityTransform>, );
    /// Request a type by registry ID. A missing type in the complete registry refuses load.
    fn block_entity_type_key(&mut self, id: &str) -> crate::BlockEntityTypeKey;
    /// Declare a new block entity type held by `blocks`. A bare type or block name uses this mod's
    /// namespace. Explicit keys keep their namespace. Vanilla blocks cannot be reassigned here;
    /// mods usually reach this through `block_entity_type`.
    fn declare_block_entity_type(&mut self, path: &str, blocks: Vec<String>, ) -> crate::BlockEntityTypeKey;
    /// Attach `part`, of kind `kind`, to the native block entity type `key`.
    /// The type is resolved by registry ID; a foreign type requires a dependency on its owner.
    /// An absent optional dependency skips this Part; other missing types refuse loading.
    fn attach_block_entity_part(&mut self, key: &crate::BlockEntityTypeKey, kind: &'static str, part: Arc<dyn BlockEntityPart>, ) -> Result<(), crate::BlockEntityPartError>;
    /// Record the state declaration of Part `part`, or refuse it (as the mod's registration
    /// refusal too): see `PartStateDeclaration::check` and `PartStateRefusal::StaleKey`. Mods
    /// reach it through `block_entity_part_with_state`.
    fn declare_block_entity_part_state(&mut self, part: &'static str, declaration: crate::PartStateDeclaration, ) -> Result<(), crate::BlockEntityStateError>;
    /// Answer block entity capability `name` for type `kind` with `provider`, asked ahead of the
    /// game's own when `before_game`; mods reach it through `block_entity_capability`.
    fn provide_block_entity_capability(&mut self, name: &'static str, kind: &crate::BlockEntityTypeKey, before_game: bool, provider: NativeCapabilityProvider, );
}
```
