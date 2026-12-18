# `StorageBufferRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Generational handle to a retained GPU storage buffer, created via
[`crate::prelude::ClientRenderClientHost::create_storage_buffer`].

Handles are owner-checked. The buffer and its queued writes survive resource reloads on the
same device and world close. Release, mod unload, or GPU device replacement retires the
handle ([`BufferError::Stale`]). After device replacement the mod must allocate a new buffer
and repopulate it.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: release, request_readback, size, slice, write_range

### `release`

Immediately free this buffer and retire the handle ([`BufferError::Stale`] thereafter).
Writes queued for it and not yet applied are dropped.

```rust
pub fn release(self, host: &(impl StorageBufferContext + ?Sized)) -> Result<(), BufferError>;
```

### `request_readback`

Copy `len` bytes from `offset` of this buffer into a staging buffer, in the command order
of the call (vanilla's `CommandEncoder.copyToBuffer(source, target)`, which is an encoder
command at the caller's point), and return the [`ReadbackTicket`] that will hold them.
The buffer must have been created with [`StorageBufferDescriptor::copy_src`], `offset` and
`len` are multiples of 4 (`wgpu::COPY_BUFFER_ALIGNMENT`), `len` is not zero and the range
lies inside the buffer.

Allowed only where compute is recorded: inside a frame-graph compute node's `record`
callback ([`crate::FrameGraphContext::add_compute_pass`]). The copy sees the writes of the
dispatches recorded before this call in that node and none of those recorded after it.
Anywhere else it is refused with [`BufferError::NotInFrame`].

Nothing waits: the bytes come back through [`ReadbackTicket::poll_readback`] a frame or
more later. Running out of memory for the staging buffer is
[`BufferError::ExceedsDeviceLimit`]; there is no cap on tickets beyond the device's.

```rust
pub fn request_readback(self, host: &(impl StorageBufferContext + ?Sized), offset: u64, len: u64, ) -> Result<ReadbackTicket, BufferError>;
```

### `size`

The size in bytes this buffer was created with.

```rust
pub fn size(self, host: &(impl StorageBufferContext + ?Sized)) -> Result<u64, BufferError>;
```

### `slice`

The range `offset..offset + length` of this buffer, to bind with
[`crate::DrawBindings::storage_buffer`] (`GpuBuffer.slice`). The range is checked when
it is bound, not here.

```rust
pub const fn slice(self, offset: u64, length: u64) -> StorageBufferSlice;
```

### `write_range`

Queue `data` for `offset` of this buffer (`CommandEncoder.writeToBuffer` on a
`GpuBufferSlice`). `offset` and `data.len()` are multiples of 4 and the range lies inside
the buffer. Writes apply in call order before the next frame.

```rust
pub fn write_range(self, host: &(impl StorageBufferContext + ?Sized), offset: u64, data: &[u8], ) -> Result<(), BufferError>;
```
