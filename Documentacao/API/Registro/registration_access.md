# Registro: `registration_access`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/registration_access.rs`

Ask the installed authoring implementation to validate and freeze declarations.

```rust
pub fn install_parts(mods: &[ModEntry], schema: &crate::__private::RuleSchema<'_>, dimension_shape: fn(&crate::DimensionSettings) -> bool, ) -> Result<(), Vec<String>>;
```

Consume owned declarations and derive the lookup indexes here, never from caller bits.

```rust
pub fn install_input(input: super::installation::InstalledInput);
```

Whether the lookup epoch is already frozen (including during a later registration attempt).

```rust
pub fn parts_installed() -> bool;
```
