# Registro: `tickets`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/tickets.rs`

Registrar operations for tickets.

```rust
pub trait TicketsRegistrar {
    /// Register ticket controller `name`, the way NeoForge's `RegisterTicketControllersEvent`
    /// does once at startup, and keep the returned [`TicketController`] handle for
    /// `chunk.set_mod_forced` and `level.mod_forced_chunks`. A bare name (`quarry`) uses
    /// the mod's namespace; a valid explicit `namespace:path` is used as-is. Registration
    /// and its validator are attributed to the caller, independently of the key. Malformed
    /// or duplicate IDs refuse registration. Pass `Some(Arc::new(...))` to bind a
    /// [`LoadingValidationCallback`] to this controller, or `None` to restore its saved
    /// tickets without validation. The returned handle itself authorizes active chunk-ticket
    /// operations and may be shared across callers. A world's tickets of a controller no loaded
    /// mod registers are dropped when it loads.
    fn register_ticket_controller(&mut self, name: &str, validator: Option<Arc<LoadingValidationCallback>>, ) -> TicketController;
}
```
