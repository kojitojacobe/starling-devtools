# Registro: `registration_refusal`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/registration_refusal.rs`

Why a native declaration was not accepted. An explicit namespace is part of the key,
not a claim to package ownership.

```rust
pub enum DeclarationError {
    /// The thread is no longer in the registration phase.
    RegistrationClosed {
        /// Identifier supplied by the caller.
        id: String,
    },
    /// The identifier is not a valid resource location.
    InvalidId {
        /// Rejected identifier, including any inferred namespace.
        id: String,
    },
    /// A declaration failed another registry-specific check.
    Rejected {
        /// Rejected identifier.
        id: String,
        /// Registry-specific explanation.
        reason: String,
    },
}
```

#### Métodos de `DeclarationError`

- The identifier of the rejected declaration.
  ```rust
  pub fn id(&self) -> &str;
  ```
#### Métodos de `DeclarationRefusal`

- Attribute a refused declaration to the package that submitted it.
  ```rust
  pub fn new(mod_id: impl Into<String>, kind: DeclarationKind, error: DeclarationError) -> Self;
  ```
A loading message as a translation key and its arguments, resolved against the
selected language when the game shows it (NeoForge's `ModLoadingIssue`).

```rust
pub struct LoadingMessage {
    pub(crate) key: String,
    pub(crate) args: Vec<String>,
}
```

#### Métodos de `LoadingMessage`

- A message from `key` and its `%s` arguments, stored verbatim.
  ```rust
  pub fn new(key: &str, args: &[&str]) -> Self;
  ```
- The translation key; also the text shown when no language has it.
  ```rust
  pub fn key(&self) -> &str;
  ```
- The arguments, in `%s` order.
  ```rust
  pub fn args(&self) -> &[String];
  ```
Registration diagnostics for the mod currently running
[`Hooks::register`](crate::Hooks::register).

```rust
pub trait DiagnosticsRegistrar {
    /// Refuse this mod's registration without panicking.
    ///
    /// Every refusal reason recorded during the callback is preserved verbatim and reported,
    /// including an empty reason. If the callback later panics, the reasons are logged with
    /// the mod's ID before the pending batch is discarded. All of this mod's pending declarations
    /// from the callback are discarded, including declarations made before or after the call,
    /// without adding secondary validation errors. Other mods' declarations are unchanged.
    /// Return from the callback after refusing registration.
    fn refuse(&mut self, reason: &str);
    /// Record a loading problem without refusing this mod (NeoForge's
    /// `ModLoader.addLoadingIssue` with `ModLoadingIssue.withAffectedMod`).
    ///
    /// `key` is a translation key in the mod's own `lang/` files and `args` its `%s`
    /// arguments, stored verbatim in call order with no per-mod limit. The log names the
    /// mod, key, and arguments; the Mods screen shows the first warning in the player's
    /// language.
    fn warn(&mut self, key: &str, args: &[&str]);
}
```
