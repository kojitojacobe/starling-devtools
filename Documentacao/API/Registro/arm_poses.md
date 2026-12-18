# Registro: `arm_poses`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/arm_poses.rs`

Client humanoid pose registrations.

```rust
pub trait ArmPosesRegistrar {
    /// Register a pose once in `Hooks::register`, keeping the returned token for
    /// `get_arm_pose`. `name` must be an explicit valid `namespace:path` identifier;
    /// ownership is attributed to the registering mod separately from the key's
    /// namespace. Duplicate or malformed names refuse registration. The flags
    /// independently select two-arm ordering and whether the opposite hand's pose
    /// gives way.
    fn register_arm_pose(&mut self, name: &str, uses_both_arms: bool, affects_offhand: bool, ) -> crate::CustomArmPose;
}
```
