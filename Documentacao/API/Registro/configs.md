# Registro: `configs`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/configs.rs`

Register native configuration files under the calling mod's identity
(NeoForge's `ModContainer.registerConfig`).

```rust
pub trait ConfigSpecsRegistrar {
    /// Register a config in startup declaration order (NeoForge's
    /// `ModContainer.registerConfig`). The optional listener hears only this
    /// config's lifecycle (`ConfigEvent`, NeoForge's `ModConfigEvent`). Use
    /// `None` if the file does not need a listener.
    ///
    /// A duplicate registered filename is reported and returned as an error without
    /// replacing the first declaration, even if its owner or kind is different.
    fn register_config(&mut self, spec: ConfigSpec, listener: Option<Arc<ConfigListener>>, ) -> Result<(), ConfigRegistrationError>;
}
```
