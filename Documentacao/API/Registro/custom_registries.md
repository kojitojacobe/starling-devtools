# Registro: `custom_registries`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/custom_registries.rs`

#### Métodos de `dyn`

- Declare a new typed static custom registry owned by the calling mod
  ```rust
  pub fn declare_registry<T: Send + Sync + 'static>(&mut self, key: RegistryKey<T>, options: RegistryOptions, );
  ```
- Register a typed entry into a previously declared static custom registry
  ```rust
  pub fn register_entry<T: Send + Sync + 'static>(&mut self, key: RegistryKey<T>, id: &str, value: T, ) -> EntryKey<T>;
  ```
All frozen static custom registry directories in the current installed epoch
(`TEST_PARTS` first, then `INSTALLED`).

```rust
pub fn custom_registry_directories() -> &'static[Arc<dyn RegistryDirectory>];
```
