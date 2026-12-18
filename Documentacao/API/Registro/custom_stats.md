# Registro: `custom_stats`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/custom_stats.rs`

Custom statistics declared during registration.

```rust
pub trait CustomStatsRegistrar {
    /// Declare `path` in the registering mod's namespace, or an explicit
    /// `namespace:path` in any valid namespace.
    /// Invalid, duplicate, built-in or frozen declarations refuse installation,
    /// even when the returned error is ignored. IDs freeze before worlds open.
    /// Servers with custom statistics require Sunrise clients with the same
    /// ordered registry; the configuration-phase content identity checks it.
    fn register_custom_stat(&mut self, id: &str) -> Result<(), crate::DeclarationError>;
}
```
