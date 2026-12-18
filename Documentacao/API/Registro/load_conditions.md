# Registro: `load_conditions`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/load_conditions.rs`

#### Métodos de `dyn`

- Register a custom load condition handler under canonical namespaced `id`
  ```rust
  pub fn register_load_condition<C: LoadCondition + 'static>(&mut self, id: &str, condition: C);
  ```
Built-in `neoforge:*` condition paths (`sunrise_world::conditions::BuiltinCondition`).

```rust
pub const BUILTIN_NEOFORGE_CONDITIONS: &[&str] = &[
    "mod_loaded",
    "always",
    "never",
    "feature_flags_enabled",
    "registered",
    "tag_empty",
    "not",
    "and",
    "or",
];
```

Built-in `fabric:*` condition paths (`DefaultResourceConditionTypes`).

```rust
pub const BUILTIN_FABRIC_CONDITIONS: &[&str] = &[
    "true",
    "false",
    "not",
    "and",
    "or",
    "all_mods_loaded",
    "any_mods_loaded",
    "tags_populated",
    "features_enabled",
    "registry_contains",
];
```

Whether `id` is a built-in NeoForge or Fabric load condition (single source of truth
shared by startup registration validation and the world condition evaluator).

```rust
pub fn is_builtin_condition(id: &crate::Identifier) -> bool;
```

All startup-frozen custom load conditions in the current installed epoch (`TEST_PARTS`
first, then the process-wide `INSTALLED`).

```rust
pub fn installed_load_conditions() -> &'static[RegisteredLoadCondition];
```
