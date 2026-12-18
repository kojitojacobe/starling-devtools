# `PlacementModifierRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A decoded placement modifier of any type, vanilla's or a mod's: a handle
the game resolves with no lookup per call. Clone freely; clones share one
modifier.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: downcast_ref

### `downcast_ref`

The modifier as a mod's modifier of type `T`, when it is one. Vanilla's
modifiers and other mod types give `None`.

```rust
pub fn downcast_ref<T: PlacementModifier>(&self) -> Option<&T>;
```
