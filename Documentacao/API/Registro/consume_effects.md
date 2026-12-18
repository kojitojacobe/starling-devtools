# Registro: `consume_effects`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/consume_effects.rs`

A consume-effect type's save codec and its typed `Wire` stream form.

```rust
pub struct ConsumeEffectType {
    install: Box<InstallCodec>,
}
```

#### Métodos de `ConsumeEffectType`

- Construct a type from its persistent map codec. Implement the stream
  ```rust
  pub fn new<T: wire::Wire + 'static>(load: fn(&Compound) -> Result<T, String>, save: fn(&T) -> Result<Compound, String>, ) -> Self;
  ```
Consume-effect type registration.

```rust
pub trait ConsumeEffectsRegistrar {
    /// Register a custom kind during `Hooks::register`. The registry and stream
    /// schema are synchronized before play. Both peers install the same type;
    /// the identifier's namespace must be the registering package's ID, which
    /// is also the runtime dispatch owner.
    /// Duplicate IDs and server-only packages are refused.
    fn register_consume_effect_type(&mut self, id: Identifier, ty: ConsumeEffectType, ) -> Result<(), String>;
}
```

#### Métodos de `RegisteredConsumeEffect`

- Form the registry row for an already validated and attributed declaration.
  ```rust
  pub fn new(owner: &'static str, id: Identifier, ty: ConsumeEffectType) -> Self;
  ```