# Registro: `attachment_codec`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/attachment_codec.rs`

Read-only registry lookup context passed to [`AttachmentCodec`] and [`AttachmentSyncCodec`]
encoders and decoders.

Carries read-only registry lookups and nothing else: codecs cannot access the world, holders,
or mutable host state.

# Execution thread and registry stability

- **Server thread only for encoding:** Persistence encoding runs on the owning server thread
  when a holder's attachments are snapshotted for saving (and during player clone/respawn),
  never on a region-writer I/O worker thread. Sync encoding likewise runs on the server thread
  before packets are handed to networking. Decoding runs lazily on the server (loading saved
  disk data) or on the client (decoding synced attachment replicas) using that side's live
  registries.
- **Fixed registries:** Registry keys are fixed for the lifetime of a server; `/reload`
  changes only tags and reloadable data, never built-in registry keys.
- **Do not cache name-to-index maps across restarts:** Process-local keys such as [`BlockKey`],
  [`ItemKey`], and [`BlockState`] hold process-local slots/ordinals that may differ across
  restarts or mod sets. Attachment values `T` should hold typed keys or canonical identifiers
  and serialize canonical names/properties through this context — never name-to-index maps
  cached across restarts.

```rust
pub struct CodecContext {
    backend: Option<Arc<dyn CodecRegistryBackend>>,
}
```

#### Métodos de `CodecContext`

- A context with no engine registry backend. Built-in key tables resolved in the current
  ```rust
  pub fn empty() -> Self;
  ```
- Resolve a block by its full canonical registry name (`minecraft:stone`).
  ```rust
  pub fn block_key(&self, id: &str) -> Option<BlockKey>;
  ```
- Borrow the canonical registry name of `key`.
  ```rust
  pub fn block_key_id(&self, key: BlockKey) -> Option<&str>;
  ```
- Every block key in registry order.
  ```rust
  pub fn block_keys(&self) -> Vec<BlockKey>;
  ```
- Parse a canonical block-state string (`minecraft:oak_stairs[facing=east]`, or `stone` for
  ```rust
  pub fn block_state_id(&self, name: &str) -> Option<BlockState>;
  ```
- Serialize `state` into its canonical block-state string (`BlockStateParser.serialize`).
  ```rust
  pub fn block_state_string(&self, state: BlockState) -> Option<String>;
  ```
- The default state of `block` (`Block.defaultBlockState`).
  ```rust
  pub fn block_state_default(&self, block: BlockKey) -> Option<BlockState>;
  ```
- Shared immutable block metadata for property inspection and state construction.
  ```rust
  pub fn block_metadata(&self) -> Option<Arc<dyn BlockMetadata + Send + Sync>>;
  ```
- Resolve an item by its canonical identifier.
  ```rust
  pub fn item_key(&self, id: &Identifier) -> Option<ItemKey>;
  ```
- Borrow the canonical registry name of `key`.
  ```rust
  pub fn item_key_id(&self, key: ItemKey) -> Option<&str>;
  ```
- Every item key in registry order.
  ```rust
  pub fn item_keys(&self) -> Vec<ItemKey>;
  ```
- Resolve a fluid by canonical identifier (a bare name defaults to `minecraft:`).
  ```rust
  pub fn fluid_key(&self, id: &str) -> Option<FluidKey>;
  ```
- Borrow the canonical registry name of `key`.
  ```rust
  pub fn fluid_key_id(&self, key: FluidKey) -> Option<&str>;
  ```
- Resolve an entity type by identifier (a bare name defaults to `minecraft:`).
  ```rust
  pub fn entity_type_key(&self, id: &str) -> Option<EntityTypeKey>;
  ```
- Pin the canonical registry name of `key`.
  ```rust
  pub fn entity_type_key_id(&self, key: EntityTypeKey) -> Option<RegistryName>;
  ```
- Every entity-type key in registry order.
  ```rust
  pub fn entity_type_keys(&self) -> Vec<EntityTypeKey>;
  ```
- Resolve a block entity type by its full canonical registry name.
  ```rust
  pub fn block_entity_type_key(&self, id: &str) -> Option<BlockEntityTypeKey>;
  ```
- Borrow the canonical registry name of `key`.
  ```rust
  pub fn block_entity_type_key_id(&self, key: BlockEntityTypeKey) -> Option<&str>;
  ```
- Resolve a mob effect by its full canonical registry name.
  ```rust
  pub fn effect_key(&self, id: &str) -> Option<EffectKey>;
  ```
- Borrow the canonical registry name of `key`.
  ```rust
  pub fn effect_key_id(&self, key: EffectKey) -> Option<&str>;
  ```
- Resolve a loaded enchantment by its full canonical registry name.
  ```rust
  pub fn enchantment_key(&self, id: &str) -> Option<EnchantmentKey>;
  ```
- Pin the canonical registry name of `key`.
  ```rust
  pub fn enchantment_key_id(&self, key: EnchantmentKey) -> Option<RegistryName>;
  ```
- Every loaded enchantment key in registry order.
  ```rust
  pub fn enchantment_keys(&self) -> Vec<EnchantmentKey>;
  ```
- Resolve a startup game event by its exact canonical registry name.
  ```rust
  pub fn game_event_key(&self, id: &str) -> Option<GameEventKey>;
  ```
- Pin the canonical registry name of `key`.
  ```rust
  pub fn game_event_key_id(&self, key: GameEventKey) -> Option<RegistryName>;
  ```
- Pin the canonical registry name of `key`.
  ```rust
  pub fn menu_key_id(&self, key: MenuKey) -> Option<RegistryName>;
  ```
- Every built-in menu key in registry order.
  ```rust
  pub fn menu_keys(&self) -> Vec<MenuKey>;
  ```
- Resolve a canonical entry in this side's live registry.
  ```rust
  pub fn registry_entry(&self, registry: &str, id: &str) -> Option<RegistryEntry>;
  ```
- Visit the canonical entry IDs in this side's live registry.
  ```rust
  pub fn visit_registry_entries(&self, registry: &str, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, RegistryReadError>;
  ```
- Visit borrowed entry IDs of a datapack registry in lexical order.
  ```rust
  pub fn visit_datapack_entries(&self, registry: &str, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, DatapackReadError>;
  ```
- Borrow a published entry of a datapack registry.
  ```rust
  pub fn datapack_read(&self, registry: &str, entry: &str, visit: &mut dyn FnMut(&DatapackEntry), ) -> Result<(), DatapackReadError>;
  ```
Persistence codec for a typed attachment ([`AttachmentDescriptor::serialize`](crate::AttachmentDescriptor::serialize)).

`encode` runs on the owning server thread when a holder's attachments are snapshotted for
saving (and when copying persistent attachments across player clone/respawn), never on
[`AttachmentKey::set`](crate::AttachmentKey::set) and never on a region-writer I/O worker
thread. Return `Ok(Some(tag))` to persist `tag`, `Ok(None)` to omit (and remove any previously
saved entry for) this attachment key, or `Err(error)` to report a save-time failure (logged at
`error` level with the mod, attachment, and holder; that key is skipped with no last-good
fallback while sibling keys and the holder still save).

`decode` runs lazily on the first typed read of a saved entry.

```rust
pub struct AttachmentCodec<T> {
    /// Serialize a live value into an NBT compound for disk storage, or return `Ok(None)` to
    /// omit the key from the saved compound.
    pub encode: fn(&T, &CodecContext) -> Result<Option<Compound>, AttachmentError>,
    /// Deserialize a saved NBT compound back into a live value.
    pub decode: fn(&Compound, &CodecContext) -> Result<T, AttachmentError>,
}
```

Client-synchronization codec for a typed attachment
([`AttachmentDescriptor::sync`](crate::AttachmentDescriptor::sync)).

`encode` receives `initial == true` when projecting a full tracking snapshot for a newly
tracking client, and `initial == false` for incremental updates after `set` or `sync_data`.
Return `Ok(Some(tag))` to send `tag` or `Ok(None)` to skip sending this entry.

`decode` runs lazily on the client on the first typed read of a synced entry.

```rust
pub struct AttachmentSyncCodec<T> {
    /// Serialize a live value into an NBT compound for client sync, or return `Ok(None)` to skip
    /// sending. `initial` is `true` for initial tracking snapshots and `false` for incremental
    /// updates.
    pub encode: fn(&T, &CodecContext, bool) -> Result<Option<Compound>, AttachmentError>,
    /// Deserialize a synced NBT compound on the client.
    pub decode: fn(&Compound, &CodecContext) -> Result<T, AttachmentError>,
}
```
