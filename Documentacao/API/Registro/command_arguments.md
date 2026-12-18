# Registro: `command_arguments`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/command_arguments.rs`

#### Métodos de `dyn`

- Register command argument type `name` (`machine` or `mymod:machine`), once, from
  ```rust
  pub fn register_command_argument<T: crate::CommandArgumentType>(&mut self, name: &str, argument: T, );
  ```
Registrar operations for command argument types.

```rust
pub trait CommandArgumentsRegistrar {
    /// Register command argument type `name` with `argument`; mods reach it through
    /// `register_command_argument`.
    fn add_command_argument(&mut self, name: &str, argument: Arc<dyn crate::CommandArgumentType>);
}
```
