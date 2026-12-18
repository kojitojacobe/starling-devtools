# `MeshRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Generational handle to retained GPU vertex and optional index buffers, created via
[`crate::prelude::ClientRenderClientHost::create_mesh`].

Drawing a [`MeshRef`] via [`crate::WorldDrawContext::draw_mesh`] records a small POD draw
command with zero CPU vertex copying per frame. Handles are owner-checked and retired
automatically on mod disable, world close, resource reload, renderer rebuild (even on
the same device), or [`Self::release`]. A later allocation by the same mod never makes
a retired handle valid again.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: release, replace, write_indices, write_vertices

### `release`

Immediately free this mesh's GPU buffers and retire the handle ([`MeshError::Stale`]
thereafter).

```rust
pub fn release(self, host: &(impl MeshContext + ?Sized)) -> Result<(), MeshError>;
```

### `replace`

Reallocate backing GPU buffer(s) in place without churning this handle. If `desc` is
refused, the previous buffers remain intact.

```rust
pub fn replace(self, host: &(impl MeshContext + ?Sized), desc: &MeshDescriptor<'_>, ) -> Result<(), MeshError>;
```

### `write_indices`

Partially or fully update this mesh's index buffer starting at `byte_offset` (both
`byte_offset` and `data.len()` must be 4-byte aligned and in bounds).

```rust
pub fn write_indices(self, host: &(impl MeshContext + ?Sized), byte_offset: u64, data: &[u8], ) -> Result<(), MeshError>;
```

### `write_vertices`

Partially or fully update vertex buffer `binding` starting at `byte_offset` (both
`byte_offset` and `data.len()` must be 4-byte aligned and in bounds).

```rust
pub fn write_vertices(self, host: &(impl MeshContext + ?Sized), binding: u8, byte_offset: u64, data: &[u8], ) -> Result<(), MeshError>;
```
