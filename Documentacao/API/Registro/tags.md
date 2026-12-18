# Registro: `tags`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/tags.rs`

Name tags for use by Parts and other values constructed during registration.

```rust
pub trait TagsRegistrar {
    /// Resolves a tag name as [`Tags::key`](crate::Tags::key) does. A bare name uses the
    /// `minecraft` namespace. Item, block and fluid tags share name keys; the membership
    /// method selects the registry. The tag need not exist or have any members yet.
    ///
    /// Retain the key across data reloads. An invalid name or unavailable name slot
    /// refuses the mod at load.
    fn tag_key(&mut self, id: &str) -> TagKey;
}
```
