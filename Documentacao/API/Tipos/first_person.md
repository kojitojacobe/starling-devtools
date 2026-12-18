# Tipos: `first_person`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/client/first_person.rs`

The posed first-person draw context passed to [`crate::RenderHandEvent`].

```rust
pub trait HandDrawContext: BlockEntityDrawContext {
    /// Appends the local avatar's physical left or right arm in its rest pose with the vanilla
    /// outward roll, using the frame's skin, model width and that side's sleeve setting. The
    /// current draw pose and fixed light apply, not the default hand's item, swing or equip pose.
    /// Either arm can be submitted on either hand callback. This does not fire `render_arm`,
    /// change draw state or cancel the default. If the avatar arm is unavailable, draws nothing.
    fn render_arm(&mut self, arm: MainHand);
}
```
