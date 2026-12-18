# `RenderTargetRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Generational handle to a mod-owned offscreen render target, created via
[`crate::prelude::ClientRenderClientHost::create_render_target`].

Handles are owner-checked. The target and its contents survive resource reloads on the same
device and world close. Resizing to a different size replaces the attachments. Release, mod
unload, or GPU device replacement retires the handle ([`RenderTargetError::Stale`]). After
device replacement the mod must allocate a new target and populate its attachments.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: release, resize, size

### `release`

Free this render target's GPU textures and retire the handle
([`RenderTargetError::Stale`] thereafter).

```rust
pub fn release(self, host: &(impl RenderTargetContext + ?Sized), ) -> Result<(), RenderTargetError>;
```

### `resize`

Resize this render target to `size` (`[width, height]`, each `>= 1` and
`<= device.limits().max_texture_dimension_2d`).

Calling `resize` with the target's current dimensions is a no-op that preserves existing
attachment contents.

```rust
pub fn resize(self, host: &(impl RenderTargetContext + ?Sized), size: [u32;2], ) -> Result<(), RenderTargetError>;
```

### `size`

Current `[width, height]` dimensions of this render target in pixels.

```rust
pub fn size(self, host: &(impl RenderTargetContext + ?Sized), ) -> Result<[u32;2], RenderTargetError>;
```
