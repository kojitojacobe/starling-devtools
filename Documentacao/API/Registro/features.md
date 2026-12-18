# Registro: `features`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/features.rs`

#### Métodos de `dyn`

- Register feature type `name` (`slime_tree` or `mymod:slime_tree`), the way NeoForge's
  ```rust
  pub fn register_feature_type<T: crate::FeatureType>(&mut self, name: &str, config: Vec<crate::DatapackField>, ty: T, );
  ```
- Register placement modifier type `name` (`below_sea_level` or
  ```rust
  pub fn register_placement_modifier_type<T: crate::PlacementModifierType>(&mut self, name: &str, ty: T, );
  ```
Registrar operations for features.

```rust
pub trait FeaturesRegistrar {
    /// Register feature type `name` with its config schema and `ty`; mods reach it through
    /// `register_feature_type`. Feature calls run on the worldgen workers.
    fn add_feature_type(&mut self, name: &str, config: Vec<crate::DatapackField>, ty: Arc<dyn crate::FeatureType>, );
    /// Register placement modifier type `name` with `ty`; mods reach it through
    /// `register_placement_modifier_type`.
    fn add_placement_modifier_type(&mut self, name: &str, ty: Arc<dyn crate::PlacementModifierType>, );
}
```
