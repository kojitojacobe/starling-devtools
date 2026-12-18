# Registro: `entity_selectors`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/entity_selectors.rs`

#### Métodos de `dyn`

- Register selector token `name` (`allies` gives `@allies`), once, from `Hooks::register`.
  ```rust
  pub fn register_entity_selector<T: crate::EntitySelectorType>(&mut self, name: &str, selector: T, ) -> Result<(), crate::EntitySelectorRegistrationError>;
  ```
Registrar operations for entity selector tokens.

```rust
pub trait EntitySelectorsRegistrar {
    /// Register selector token `name` with `selector`; mods reach it through
    /// `register_entity_selector`.
    fn add_entity_selector(&mut self, name: &str, selector: Arc<dyn crate::EntitySelectorType>, ) -> Result<(), crate::EntitySelectorRegistrationError>;
}
```
