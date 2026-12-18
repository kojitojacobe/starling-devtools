# Registro: `capability_registration`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/capability_registration.rs`

#### Métodos de `dyn`

- Whether the game or an earlier/current registration covers this block type.
  ```rust
  pub fn is_block_capability_registered<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, block: &crate::BlockKey, ) -> bool;
  ```
- Whether the game or an earlier/current registration covers this entity type.
  ```rust
  pub fn is_entity_capability_registered<T: ?Sized + 'static, C: 'static>(&mut self, key: &EntityCapabilityKey<T, C>, kind: &crate::EntityTypeKey, ) -> bool;
  ```
- Whether the game or an earlier/current registration covers this item type.
  ```rust
  pub fn is_item_capability_registered<T: ?Sized + 'static>(&mut self, key: &ItemCapabilityKey<T>, item: &crate::ItemKey, ) -> bool;
  ```
- Mark whether forwarding this capability to another block is safe. Unmarked keys are
  ```rust
  pub fn set_capability_proxyable<T: ?Sized + 'static>(&mut self, key: &CapabilityKey<T>, proxyable: bool, );
  ```
Registrar operations for capability type coverage and forwarding metadata.

```rust
pub trait CapabilityRegistrationRegistrar {
    /// Request an entity type by canonical registry id; unknown names are refused at resolution.
    fn entity_type_key(&mut self, id: &str) -> crate::EntityTypeKey;
    /// Type-only block coverage, including the game's default provider and registrations so far.
    /// `binding` is the native provider's type identity and displayed handler name.
    fn block_capability_registered(&mut self, name: &'static str, binding: (TypeId, &'static str), block: &crate::BlockKey, ) -> bool;
    /// Type-only entity coverage, including the game's default provider and registrations so far.
    /// `binding` identifies both handler and context types.
    fn entity_capability_registered(&mut self, name: &'static str, binding: (TypeId, &'static str), kind: &crate::EntityTypeKey, ) -> bool;
    /// Type-only item coverage, including the game's default provider and registrations so far.
    /// `binding` is the native provider's type identity and displayed handler name.
    fn item_capability_registered(&mut self, name: &'static str, binding: (TypeId, &'static str), item: &crate::ItemKey, ) -> bool;
    /// Mark a named block capability with its native provider binding; contradictory explicit
    /// marks refuse registration.
    fn set_block_capability_proxyable(&mut self, name: &'static str, binding: (TypeId, &'static str), proxyable: bool, );
    /// Known block capabilities in discovery order: built-ins, then registrations so far.
    fn block_capability_names(&self) -> Vec<String>;
    /// Whether a known block capability has explicitly been marked proxyable.
    fn block_capability_proxyable(&self, name: &str) -> bool;
}
```

Known published block capability names, in discovery order. The returned snapshot is owned.

```rust
pub fn block_capability_names(host: &dyn Host) -> Vec<String>;
```

Whether a published capability is safe to forward to another block. Unknown and unmarked
capabilities are not proxyable. This metadata never changes provider dispatch.

```rust
pub fn block_capability_proxyable(host: &dyn Host, name: &str) -> bool;
```

An owned snapshot of the known published capabilities safe to forward to another block.

```rust
pub fn block_capability_proxyable_names(host: &dyn Host) -> Vec<String>;
```
