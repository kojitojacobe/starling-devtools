# Registro: `attachment_types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/attachment_types.rs`

Builder for a typed attachment registered during [`Hooks::register`](crate::Hooks::register).

Mirrors NeoForge's `AttachmentType.Builder`: an attachment is declared once with its
namespaced ID (`"namespace:name"`) and default value constructor, then optionally configured
with a persistence codec ([`serialize`](Self::serialize)), a client-sync codec
([`sync`](Self::sync)), and [`copy_on_death`](Self::copy_on_death). Persistence and sync
codecs are independent.

```rust
pub struct AttachmentDescriptor<T: 'static> {
    id: &'static str,
    default: fn() -> T,
    codec: Option<AttachmentCodec<T>>,
    copy_on_death: bool,
    sync_codec: Option<AttachmentSyncCodec<T>>,
    refusal: Option<AttachmentError>,
}
```

Type-erased attachment descriptor accepted by [`AttachmentTypesRegistrar::submit_attachment`].

Built from a typed [`AttachmentDescriptor<T>`] via [`From`] / [`Into`].

```rust
pub struct ErasedAttachmentDescriptor {
    id: &'static str,
    has_codec: bool,
    policy: AttachmentPolicy,
    build: BuildAttachmentRecord,
    project_sync: ProjectAttachmentSync,
    match_key: MatchAttachmentKey,
}
```

#### Métodos de `ErasedAttachmentDescriptor`

- The full namespaced attachment ID (`"namespace:name"`).
  ```rust
  pub fn id(&self) -> &'static str;
  ```
- Whether this descriptor has a persistence codec.
  ```rust
  pub fn has_codec(&self) -> bool;
  ```
- Whether this descriptor synchronizes to clients.
  ```rust
  pub fn is_synced(&self) -> bool;
  ```
- Whether this descriptor copies on player death.
  ```rust
  pub fn copy_on_death_enabled(&self) -> bool;
  ```
An opaque handle to an attachment registered during startup.

```rust
pub struct RegisteredAttachment {
    id: &'static str,
    namespace: &'static str,
    name: &'static str,
    owner: &'static str,
    has_codec: bool,
    policy: AttachmentPolicy,
    record: Arc<dyn Any + Send + Sync>,
    project_sync: ProjectAttachmentSync,
    match_key: MatchAttachmentKey,
    sync_panicked: Arc<AtomicBool>,
}
```

#### Métodos de `RegisteredAttachment`

- The full namespaced attachment ID (`"namespace:name"`).
  ```rust
  pub fn id(&self) -> &'static str;
  ```
- The attachment ID's namespace part.
  ```rust
  pub fn namespace(&self) -> &'static str;
  ```
- The attachment ID's path/name part.
  ```rust
  pub fn name(&self) -> &'static str;
  ```
- The package ID that registered this attachment.
  ```rust
  pub fn owner(&self) -> &'static str;
  ```
- Whether this attachment has a persistence codec.
  ```rust
  pub fn has_codec(&self) -> bool;
  ```
- Whether this attachment synchronizes to clients.
  ```rust
  pub fn is_synced(&self) -> bool;
  ```
- The attachment's persistence and sync policy.
  ```rust
  pub fn policy(&self) -> AttachmentPolicy;
  ```
Typed handle to an attachment registered during [`Hooks::register`](crate::Hooks::register).

Cloning an `AttachmentKey` is cheap (it shares the underlying registration) and preserves its
identity. A key obtained from a previous installation is refused with
[`AttachmentError::StaleKey`] even when a later installation registers the same ID and Rust
type.

```rust
pub struct AttachmentKey<T: 'static>(Arc<AttachmentRegistration<T>>);
```

#### Métodos de `AttachmentKey`

- The full namespaced attachment ID (`"namespace:name"`).
  ```rust
  pub fn id(&self) -> &'static str;
  ```
- The attachment ID's namespace part.
  ```rust
  pub fn namespace(&self) -> &'static str;
  ```
- The attachment ID's path/name part.
  ```rust
  pub fn name(&self) -> &'static str;
  ```
- The package ID that registered this attachment.
  ```rust
  pub fn owner(&self) -> &'static str;
  ```
- Whether this attachment has a persistence codec.
  ```rust
  pub fn has_codec(&self) -> bool;
  ```
- Whether this attachment synchronizes to clients.
  ```rust
  pub fn is_synced(&self) -> bool;
  ```
- The attachment's persistence and sync policy.
  ```rust
  pub fn policy(&self) -> AttachmentPolicy;
  ```
- Whether this key belongs to the currently installed registration epoch.
  ```rust
  pub fn is_live(&self) -> bool;
  ```
#### Métodos de `AttachmentKey`

- Lend a value for `read`, inserting the owner's default if absent. The loan
  ```rust
  pub fn get<R>(&self, host: &mut dyn Host, holder: Holder, read: impl FnOnce(&T) -> R, ) -> Result<R, AttachmentError>;
  ```
- Whether `holder` currently carries a value; never inserts the default.
  ```rust
  pub fn has(&self, host: &mut dyn Host, holder: Holder) -> Result<bool, AttachmentError>;
  ```
- Lend the existing value or `None`. Decodes a saved or synced value once,
  ```rust
  pub fn get_existing<R>(&self, host: &mut dyn Host, holder: Holder, read: impl FnOnce(Option<&T>) -> R, ) -> Result<R, AttachmentError>;
  ```
- Borrow an already-decoded value without inserting or decoding it.
  ```rust
  pub fn with_decoded<R>(&self, host: &mut dyn Host, holder: Holder, read: impl FnOnce(Option<&T>) -> R, ) -> Result<R, AttachmentError>;
  ```
- Replace a value on `holder`.
  ```rust
  pub fn set(&self, host: &mut dyn Host, holder: Holder, value: T, ) -> Result<(), AttachmentError>;
  ```
- Remove a value from `holder`, returning the previous value if one was present.
  ```rust
  pub fn remove(&self, host: &mut dyn Host, holder: Holder) -> Result<Option<T>, AttachmentError>where T: Clone, ;
  ```
- Queue the current value on `holder` for synchronization to clients that see it, or a
  ```rust
  pub fn sync_data(&self, host: &mut dyn ServerHost, holder: Holder, ) -> Result<(), AttachmentError>;
  ```
- [`Self::get`] through a [`LevelRandomHost`].
  ```rust
  pub fn get_in<R>(&self, level: &mut dyn LevelRandomHost, holder: Holder, read: impl FnOnce(&T) -> R, ) -> Result<R, AttachmentError>;
  ```
- Whether `holder` currently carries a value in `level`; never inserts the default.
  ```rust
  pub fn has_in(&self, level: &mut dyn LevelRandomHost, holder: Holder, ) -> Result<bool, AttachmentError>;
  ```
- [`Self::get_existing`] through a [`LevelRandomHost`].
  ```rust
  pub fn get_existing_in<R>(&self, level: &mut dyn LevelRandomHost, holder: Holder, read: impl FnOnce(Option<&T>) -> R, ) -> Result<R, AttachmentError>;
  ```
- Replace a value on `holder` in `level`.
  ```rust
  pub fn set_in(&self, level: &mut dyn LevelRandomHost, holder: Holder, value: T, ) -> Result<(), AttachmentError>;
  ```
- [`Self::remove`] through a [`LevelRandomHost`].
  ```rust
  pub fn remove_in(&self, level: &mut dyn LevelRandomHost, holder: Holder, ) -> Result<Option<T>, AttachmentError>where T: Clone, ;
  ```
- [`Self::sync_data`] through a [`LevelRandomHost`].
  ```rust
  pub fn sync_data_in(&self, level: &mut dyn LevelRandomHost, holder: Holder, ) -> Result<(), AttachmentError>;
  ```
Object-safe attachment registration and lookup operations on [`Registrar`].

Prefer the typed inherent methods [`Registrar::register_attachment_type`] and
[`Registrar::attachment_key`] when the attachment value type `T` is known.

```rust
pub trait AttachmentTypesRegistrar {
    /// Register an erased attachment descriptor owned by the current package.
    ///
    /// The ID must belong to a namespace owned or served by the registering package.
    /// A refusal fails installation
    /// even when the caller ignores this result.
    fn submit_attachment(&mut self, descriptor: ErasedAttachmentDescriptor, ) -> Result<RegisteredAttachment, String>;
    /// Look up an attachment already registered earlier in this registration pass by full
    /// `"namespace:name"` ID.
    fn lookup_attachment(&self, id: &str) -> Result<RegisteredAttachment, AttachmentError>;
}
```

#### Métodos de `dyn`

- Register a typed attachment descriptor and return its issued [`AttachmentKey<T>`].
  ```rust
  pub fn register_attachment_type<T: Send + Sync + 'static>(&mut self, descriptor: AttachmentDescriptor<T>, ) -> Result<AttachmentKey<T>, String>;
  ```
- Look up a typed [`AttachmentKey<T>`] registered earlier in this pass (for example by a
  ```rust
  pub fn attachment_key<T: Send + Sync + 'static>(&self, id: &str, ) -> Result<AttachmentKey<T>, AttachmentError>;
  ```