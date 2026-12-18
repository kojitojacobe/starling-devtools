# Registro: `holder_set_types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/holder_set_types.rs`

#### Métodos de `dyn`

- Register a custom holder set kind in `neoforge:holder_set_type` before data loads.
  ```rust
  pub fn register_holder_set_type<K: HolderSetKind>(&mut self, id: &crate::Identifier, kind: K);
  ```
All startup-frozen custom holder set kinds in the current installed epoch (`TEST_PARTS`
first, then the process-wide `INSTALLED`).

```rust
pub fn installed_holder_set_types() -> &'static[RegisteredHolderSetKind];
```

Frozen `neoforge:holder_set_type` registry directory for the current installed epoch
(always includes the 4 built-in `neoforge:*` kinds followed by any mod-registered kinds).

```rust
pub fn holder_set_type_directory() -> Arc<dyn RegistryDirectory>;
```
