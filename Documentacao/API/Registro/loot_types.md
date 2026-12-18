# Registro: `loot_types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/loot_types.rs`

Registration operations for the two unsynced loot map-codec registries.

```rust
pub trait LootTypesRegistrar {
    /// Register one function codec by its validated identifier.
    /// Built-in loot function types and duplicate ids refuse mod loading by name.
    fn add_loot_function_type(&mut self, id: &crate::Identifier, codec: Arc<dyn crate::ModLootFunctionCodec>, );
    /// Register one condition codec by its validated identifier.
    /// Built-in loot condition types and duplicate ids refuse mod loading by name.
    fn add_loot_condition_type(&mut self, id: &crate::Identifier, codec: Arc<dyn crate::ModLootConditionCodec>, );
}
```

#### Métodos de `dyn`

- Register a map codec in `Registries.LOOT_FUNCTION_TYPE` before data loads.
  ```rust
  pub fn register_loot_function_type(&mut self, id: &crate::Identifier, codec: impl crate::ModLootFunctionCodec, );
  ```
- Register a map codec in `Registries.LOOT_CONDITION_TYPE` before data loads.
  ```rust
  pub fn register_loot_condition_type(&mut self, id: &crate::Identifier, codec: impl crate::ModLootConditionCodec, );
  ```