# Registro: `dimensions`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/dimensions.rs`

#### Métodos de `dyn`

- Register dimension `name` (`pocket` or `mymod:pocket`) once at startup:
  ```rust
  pub fn register_dimension(&mut self, name: &str, settings: crate::DimensionSettings);
  ```
- Register world clock `name` (`dungeon` or `mymod:dungeon`) once at startup: a
  ```rust
  pub fn register_world_clock(&mut self, name: &str);
  ```
- Register chunk generator `name` (`void` or `mymod:void`) once at
  ```rust
  pub fn register_chunk_generator<T: crate::ChunkGenerator>(&mut self, name: &str, generator: T);
  ```
- Register biome source `name` (`chaos` or `mymod:chaos`) once at
  ```rust
  pub fn register_biome_source<T: crate::BiomeSource>(&mut self, name: &str, source: T);
  ```
Registrar operations for dimensions.

```rust
pub trait DimensionsRegistrar {
    /// Register dimension `name` with `settings`; mods reach it through
    /// `register_dimension`.
    fn add_dimension(&mut self, name: &str, settings: crate::DimensionSettings);
    /// Register world clock `name`; mods reach it through `register_world_clock`.
    fn add_world_clock(&mut self, name: &str);
    /// Register chunk generator `name` with `generator`; mods reach it through
    /// `register_chunk_generator`.
    fn add_chunk_generator(&mut self, name: &str, generator: Arc<dyn crate::ChunkGenerator>);
    /// Register biome source `name` with `source`; mods reach it through
    /// `register_biome_source`.
    fn add_biome_source(&mut self, name: &str, source: Arc<dyn crate::BiomeSource>);
}
```
