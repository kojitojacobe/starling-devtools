# Registro: `structures`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/structures.rs`

#### Métodos de `dyn`

- Register structure type `name` (`tower` or `mymod:tower`), the way
  ```rust
  pub fn register_structure_type<T: crate::StructureType>(&mut self, name: &str, ty: T);
  ```
- Register pool element type `name` (`corridor` or `mymod:corridor`),
  ```rust
  pub fn register_pool_element_type<T: crate::PoolElementType>(&mut self, name: &str, ty: T);
  ```
- Register structure processor type `name` (`weathering` or
  ```rust
  pub fn register_structure_processor_type<T: crate::StructureProcessorType>(&mut self, name: &str, ty: T, );
  ```
- Register rule test type `name` (`matter_phase` or
  ```rust
  pub fn register_rule_test_type<T: crate::RuleTestType>(&mut self, name: &str, ty: T);
  ```
- Register position rule test type `name` (`y_value` or
  ```rust
  pub fn register_pos_rule_test_type<T: crate::PosRuleTestType>(&mut self, name: &str, ty: T);
  ```
Registrar operations for structures.

```rust
pub trait StructuresRegistrar {
    /// Register structure type `name` with `ty`; mods reach it through
    /// `register_structure_type`.
    fn add_structure_type(&mut self, name: &str, ty: Arc<dyn crate::StructureType>);
    /// Register pool element type `name` with `ty`; mods reach it through
    /// `register_pool_element_type`.
    fn add_pool_element_type(&mut self, name: &str, ty: Arc<dyn crate::PoolElementType>);
    /// Register structure processor type `name` with `ty`; mods reach it
    /// through `register_structure_processor_type`.
    fn add_structure_processor_type(&mut self, name: &str, ty: Arc<dyn crate::StructureProcessorType>, );
    /// Register rule test type `name` with `ty`; mods reach it through
    /// `register_rule_test_type`.
    fn add_rule_test_type(&mut self, name: &str, ty: Arc<dyn crate::RuleTestType>);
    /// Register position rule test type `name` with `ty`; mods reach it
    /// through `register_pos_rule_test_type`.
    fn add_pos_rule_test_type(&mut self, name: &str, ty: Arc<dyn crate::PosRuleTestType>);
}
```
