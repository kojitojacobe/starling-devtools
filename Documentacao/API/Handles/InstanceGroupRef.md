# `InstanceGroupRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Persistent copies of one resolved model, retired on reload, world close, owner mod disable or destroy.
Retired handles never become valid again, even when their storage slot is reused.
Static groups cache CPU conversion; all visible GPU-routed copies still upload every frame.
Frequent group pose changes rebuild the live cache and can cost more than transient copies.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: destroy, set_group_transform, set_len, write

### `destroy`

Retire this handle and release its reserved copies and CPU caches immediately.
Already accepted copies remain in the current view. Later operations, including another
destroy, return [`GroupError::Stale`]; a new group cannot revive this handle.

```rust
pub fn destroy(self, host: &(impl InstanceGroupContext + ?Sized)) -> Result<(), GroupError>;
```

### `set_group_transform`

Atomically replace the row-major 3x4 group pose (identity by default).
World position = origin + group_transform * (copy_transform * local).
The origin stays in world space; transformed bounds are used for culling.
Non-finite components return [`GroupError::NonFinite`]. Rebuilds the drawn
copies' cached render records; it does not allocate or rewrite the API copies.

```rust
pub fn set_group_transform(self, host: &(impl InstanceGroupContext + ?Sized), transform: [f32;12], ) -> Result<(), GroupError>;
```

### `set_len`

Atomically change the drawn length. Unwritten slots contain identity, full-bright copies.
Zero draws nothing and does not release capacity. Shrinking preserves hidden copies;
growing exposes them again. A length above capacity returns [`GroupError::OutOfRange`].
Growth converts the newly exposed range using the current group pose.

```rust
pub fn set_len(self, host: &(impl InstanceGroupContext + ?Sized), len: u32, ) -> Result<(), GroupError>;
```

### `write`

Atomically overwrite a range, extending length up to reserved capacity.
Newly exposed unwritten slots are identity, white, full-bright copies at world origin.
Invalid coordinates/light or an out-of-capacity range change nothing; a retired
handle returns [`GroupError::Stale`] before inspecting the range or values.
That range and any newly exposed gap are converted again. Visible copies still
enter the shared per-view GPU upload on every frame.

```rust
pub fn write(self, host: &(impl InstanceGroupContext + ?Sized), first: u32, instances: &[ModelInstance], ) -> Result<(), GroupError>;
```
