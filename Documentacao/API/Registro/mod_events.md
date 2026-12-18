# Registro: `mod_events`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/mod_events.rs`

#### Métodos de `dyn`

- Listen to another mod's event with one of this mod's methods, like NeoForge's
  ```rust
  pub fn add_listener<M: Hooks, E: Event, S>(&mut self, priority: i32, listener: impl IntoListener<M, E, S>, ) -> Result<(), crate::DeclarationError>;
  ```
- [`add_listener`](Self::add_listener), and still told once an earlier listener cancelled
  ```rust
  pub fn add_listener_receive_cancelled<M: Hooks, E: Event<Outcome = crate::Flow>, S>(&mut self, priority: i32, listener: impl IntoListener<M, E, S>, ) -> Result<(), crate::DeclarationError>;
  ```
Registrar operations for mod event listeners.

```rust
pub trait ModEventsRegistrar {

}
```
