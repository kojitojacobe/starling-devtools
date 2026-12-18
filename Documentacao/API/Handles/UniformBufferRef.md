# `UniformBufferRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Generational handle to a retained GPU std140 uniform buffer, created via
[`crate::prelude::ClientRenderClientHost::create_uniform_buffer`].

Handles are owner-checked and retired automatically on mod disable, world close, resource
reload, renderer rebuild (even on the same device), or [`Self::release`]. A later allocation
by the same mod never makes a retired handle valid again.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: release, write

### `release`

Immediately free this uniform buffer and retire the handle ([`BufferError::Stale`]
thereafter).

```rust
pub fn release(self, host: &(impl UniformBufferContext + ?Sized)) -> Result<(), BufferError>;
```

### `write`

Partially or fully update this uniform buffer starting at `byte_offset` (both
`byte_offset` and `bytes.len()` must be 4-byte aligned and in bounds).

```rust
pub fn write(self, host: &(impl UniformBufferContext + ?Sized), byte_offset: u32, bytes: &[u8], ) -> Result<(), BufferError>;
```
