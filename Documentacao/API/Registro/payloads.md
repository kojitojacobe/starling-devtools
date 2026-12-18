# Registro: `payloads`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/payloads.rs`

Immutable payload registry for engine connection setup and dispatch.
It is absent entirely when no mod registers a payload.

```rust
pub struct Payloads {
    pub(crate) phases: [HashMap<String, Registered>; 2],
    /// Raw play channels by exact id, each with its declaring mods in load order.
    pub(crate) raw: HashMap<String, Vec<RawRegistered>>,
    /// Typed declarations by the slot their tokens carry, in registration order.
    pub(crate) typed: Vec<TypedSlot>,
    /// The load these declarations belong to, never 0 (a refused registration's); tokens of
    /// another load are stale.
    pub(crate) load: u64,
    /// The drop counters of each `Droppable` channel, shared by every copy of this table.
    pub(crate) drops: HashMap<String, Arc<DropCounters>>,
}
```

Why `Droppable` sends of one channel were dropped, counted by the engine's queues.

```rust
pub struct DropCounters {
    /// Waited past the stale limit.
    pub stale: std::sync::atomic::AtomicU64,
    /// Pushed out past the queue's byte watermark.
    pub watermark: std::sync::atomic::AtomicU64,
    /// Over the byte budget.
    pub budget: std::sync::atomic::AtomicU64,
    /// Still waiting at the switch to play or the end of the connection.
    pub switch: std::sync::atomic::AtomicU64,
}
```

#### Métodos de `DropCounters`

- The counts so far.
  ```rust
  pub fn read(&self) -> crate::PayloadDropCounts;
  ```
A receiving callback resolved once while a connection freezes its table.

```rust
pub struct PayloadReceiver {
    /// The sole registered receiver.
    handler: Arc<dyn IPayloadHandler>,
    owner: &'static str,
    /// Its chosen executor.
    pub thread: HandlerThread,
    owner_index: usize,
    /// Shared by every connection's receiver of this callback.
    panicked: Arc<std::sync::atomic::AtomicBool>,
}
```

#### Métodos de `PayloadReceiver`

- The receiving mod's id, for diagnostics.
  ```rust
  pub fn owner(&self) -> &'static str;
  ```
- Whether the mod itself is enabled. A poisoned receiver remains a declared
  ```rust
  pub fn owner_enabled(&self) -> bool;
  ```
- Whether a panic already disabled this callback, independently of its owner's state.
  ```rust
  pub fn poisoned(&self) -> bool;
  ```
- Whether the mod and this callback are both still enabled.
  ```rust
  pub fn enabled(&self) -> bool;
  ```
- Invoke only this owner. The caller owns the root transaction; the shared
  ```rust
  pub fn handle(&self, bytes: crate::PayloadBytes, context: &mut dyn crate::IPayloadContext, ) -> Result<(), crate::callback_owner::CallbackFailure>;
  ```
- Run and then dispose of call-owned work under its receiving owner's panic policy.
  ```rust
  pub fn run_work(&self, work: Arc<dyn crate::PayloadWork>, context: &mut dyn crate::IPayloadContext, ) -> Result<(), crate::callback_owner::CallbackFailure>;
  ```
- Dispose of call-owned work under the same registration even if it is quarantined.
  ```rust
  pub fn dispose_work(&self, work: Arc<dyn crate::PayloadWork>, ) -> Result<(), crate::callback_owner::CallbackFailure>;
  ```
#### Métodos de `Payloads`

- Iterate normalized single-protocol declarations for negotiation.
  ```rust
  pub fn declarations(&self) -> impl Iterator<Item =&PayloadDeclaration>;
  ```
- Resolve the sole receiving owner. A disabled owner or absent callback has
  ```rust
  pub fn handler(&self, id: &str, protocol: PayloadProtocol, direction: PayloadDirection, ) -> Option<PayloadReceiver>;
  ```
- Whether `token` is one this load's registrar handed out: the declaration at its slot
  ```rust
  pub fn check_token(&self, token: &PayloadToken) -> Result<(), PayloadSendError>;
  ```
- The drop counters of `Droppable` channel `id`, which the engine's queues increment.
  ```rust
  pub fn drop_counters(&self, id: &str) -> Option<&Arc<DropCounters>>;
  ```
- The raw play channels an enabled mod declared, by exact id.
  ```rust
  pub fn raw_channels(&self) -> impl Iterator<Item =&str>;
  ```
- The enabled mods receiving raw channel `id` from clients, in load order,
  ```rust
  pub fn raw_receivers(&self, id: &str) -> Vec<PayloadReceiver>;
  ```
- Validate the client-only handler requirement before a client starts its
  ```rust
  pub fn validate_client_handlers(&self) -> Result<(), Vec<String>>;
  ```
Load-only operations backing the public payload registration views.

```rust
pub trait PayloadsRegistrar {
    /// Register a declaration and its receiving callbacks. Invalid declarations
    /// join the registrar's startup refusal list, naming the owning mod.
    fn add_payload(&mut self, declaration: PayloadDeclaration, server: Option<Arc<dyn IPayloadHandler>>, client: Option<Arc<dyn IPayloadHandler>>, );
    /// Attach the client callback to this owner's already declared clientbound
    /// entries in every protocol. Duplicates and unknown ids refuse startup.
    fn add_client_payload_handler(&mut self, id: &PayloadId, thread: HandlerThread, handler: Arc<dyn IPayloadHandler>, );
    /// Register a typed declaration: `declaration` carries the mod's own version, to which
    /// the registrar appends `schema`. No schema means a form unavailable in typed payloads,
    /// refused like [`add_payload`](Self::add_payload). The token names the declaration's slot
    /// and this load; a refused one names load 0, so every
    /// send with it is stale.
    fn add_typed_payload(&mut self, declaration: PayloadDeclaration, schema: Option<u64>, server: Option<Arc<dyn IPayloadHandler>>, client: Option<Arc<dyn IPayloadHandler>>, ) -> PayloadToken;
    /// Declare a raw play channel by exact id, with an optional server receiver.
    /// The `minecraft` namespace, built-in engine `sunrise:` channels, a second
    /// declaration by the same mod and an id a typed payload uses refuse startup,
    /// naming the mods involved.
    fn add_raw_payload(&mut self, id: PayloadId, server: Option<Arc<dyn IPayloadHandler>>);
}
```
