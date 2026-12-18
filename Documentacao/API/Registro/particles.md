# Registro: `particles`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/particles.rs`

Load-owned particle key requests, resolved before any world can emit particles.

```rust
pub trait ParticlesRegistrar {
    /// Request a vanilla particle or a custom sprite provider by canonical registry ID.
    /// Unknown IDs are reported with the requesting mod when the content registry loads.
    fn particle_key(&mut self, id: &str) -> crate::ParticleKey;
}
```

#### Métodos de `dyn`

- Register a common `ParticleType` with its structured and play-stream codecs.
  ```rust
  pub fn register_particle_type<T: PartialEq + Send + Sync + 'static>(&mut self, id: &str, override_limiter: bool, codec: crate::ParticleMapCodec<T>, stream_codec: crate::ParticleStreamCodec<T>, ) -> crate::ParticleType<T>;
  ```