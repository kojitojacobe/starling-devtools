# `PreparedItemRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A prepared item render state resolved through
[`ClientRenderClientHost::prepare_item`](crate::prelude::ClientRenderClientHost::prepare_item)
(vanilla's `ItemStackRenderState`).

Retain it between frames and draw it under a pose with
[`BlockEntityDrawContext::prepared_item`](crate::BlockEntityDrawContext::prepared_item).
Retired on a successful resource reload, world close, owner mod disable, or [`Self::destroy`];
a stale handle draws nothing and returns [`ModelError::StaleModel`](crate::ModelError::StaleModel).

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: destroy

### `destroy`

Retire this handle and release its cached item render state immediately.
Later draws or another destroy return [`ModelError::StaleModel`](crate::ModelError::StaleModel);
slot reuse never revives a retired handle.

```rust
pub fn destroy(self, host: &(impl InstanceGroupContext + ?Sized), ) -> Result<(), crate::ModelError>;
```
