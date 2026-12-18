# Registro: `damage_types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/damage_types.rs`

Registration requests for the level's damage-type registry.

```rust
pub trait DamageTypesRegistrar {
    /// Request a damage type by registry ID. Registration retains the name, not a
    /// world's registry index. A contact resolves it in the level where it runs;
    /// a world without that type does not apply the hurt.
    fn damage_type_key(&mut self, id: &str) -> crate::DamageTypeKey;
}
```
