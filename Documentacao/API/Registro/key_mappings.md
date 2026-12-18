# Registro: `key_mappings`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/key_mappings.rs`

Owner-bound declarations retained for client mod-list rebuilds.

```rust
pub fn key_mappings() -> &'static[(&'static str, crate::KeyRegistration)];
```

Registrar operations for key mappings.

```rust
pub trait KeyMappingsRegistrar {
    /// Register a Controls binding owned by the calling mod (`RegisterKeyMappingsEvent`).
    /// Called from `Hooks::register`; invalid or duplicate local ids refuse startup. The mapping
    /// appears in Options > Controls under the mod's title and, unless the mod registered its own
    /// config screen (`SettingsRegistrar::register_config_screen`), as a Key Binds row on its
    /// generated Config page; both places rebind and reset the same player-chosen key.
    fn register_key_mapping(&mut self, mapping: crate::KeyRegistration);
}
```
