# Registro: `loot_modifiers`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/loot_modifiers.rs`

Registrar operations for the unsynced global loot modifier serializer registry.

```rust
pub trait GlobalLootModifiersRegistrar {
    /// Register one serializer. Bare names use the calling mod's namespace;
    /// explicit valid `namespace:path` keys keep their namespace. The built-in
    /// `neoforge:add_table` serializer and duplicates refuse registration,
    /// naming both owners.
    fn add_global_loot_modifier_serializer(&mut self, name: &str, serializer: Arc<dyn crate::GlobalLootModifierSerializer>, );
}
```

#### Métodos de `dyn`

- Register a type in `neoforge:global_loot_modifier_serializers` once at
  ```rust
  pub fn register_global_loot_modifier_serializer<T: crate::GlobalLootModifierSerializer>(&mut self, name: &str, serializer: T, );
  ```