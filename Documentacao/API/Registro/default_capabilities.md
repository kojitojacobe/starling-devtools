# Registro: `default_capabilities`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/default_capabilities.rs`

A registered item's dynamic slot count. The item type is bound at registration; this
callback runs only for an actual runtime lookup, never to infer whether it is registered.

```rust
pub trait ItemContainerProvider: Send + Sync {
    /// The item's slot count now, or none to let the next registration answer.
    fn slots(&self, host: &dyn Host) -> Option<u32>;
}
```

#### Métodos de `dyn`

- Register the dynamic default item-container provider for this item type.
  ```rust
  pub fn item_container(&mut self, item: &crate::ItemKey, provider: impl ItemContainerProvider + 'static, );
  ```
Explicit domains of the game's default item, fluid and energy providers.

```rust
pub trait DefaultCapabilitiesRegistrar {
    /// Declare this mod block's item slots and optional menu. Vanilla blocks must use
    /// `block_capability` instead of replacing the game's block entity ownership.
    /// `container.slots` must fit in a nonnegative `i32` (matching NeoForge `ResourceHandler.size`
    /// and `getResource(int)`), every slot index in `faces`, `inputs` and `outputs` must be
    /// `< container.slots`, and `insert_rules.len()` must be `<= container.slots` (omitted rules
    /// mean `Any`); malformed declarations are refused at registration. A supported `menu` whose
    /// slot count matches `container.slots` opens when the block is used; an unsupported or
    /// mismatched menu is ignored without changing `container.slots`. A provider with no slots is
    /// registered.
    fn block_container(&mut self, block: &crate::BlockKey, container: crate::ModContainer);
    /// Declare this block's fluid tanks. Every tank index in `faces`, `inputs` and `outputs` must
    /// be `< fluids.tanks.len()`; out-of-range indices are refused at registration. Capacities are
    /// kept as declared (matching NeoForge `FluidStacksResourceHandler`); a zero-capacity tank
    /// accepts no fluid.
    fn block_fluids(&mut self, block: &crate::BlockKey, fluids: crate::ModFluidTanks);
    /// Declare this block's energy buffer (matching NeoForge `SimpleEnergyHandler`). `capacity`,
    /// `max_insert` and `max_extract` must be nonnegative (`>= 0`); negative values are refused at
    /// registration. Zero capacity and transfer rates larger than `capacity` are kept as declared.
    fn block_energy(&mut self, block: &crate::BlockKey, energy: crate::ModEnergyBuffer);
    /// Register the type-bound callback used by `item_container`.
    fn register_item_container(&mut self, item: &crate::ItemKey, provider: Arc<dyn ItemContainerProvider>, );
}
```
