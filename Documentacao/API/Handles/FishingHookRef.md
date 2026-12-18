# `FishingHookRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A cast fishing hook of the open world (vanilla's `FishingHook`), narrowed
from an entity with `host.fishing_hook(entity)`. It does not narrow to a
[`ProjectileRef`]: a hook's owner is always the player who cast it.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: entity, hooked_in, open_water, player_owner

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `hooked_in`

Side: server.
`FishingHook.getHookedIn`: what it holds. None when it holds nothing,
what it holds is gone, or for a stale handle.

```rust
pub fn hooked_in(self, host: &dyn Host) -> Option<EntityRef>;
```

### `open_water`

Side: server.
`FishingHook.isOpenWaterFishing`, which the `fishing` loot's
`in_open_water` predicate reads. None for a stale handle.

```rust
pub fn open_water(self, host: &dyn Host) -> Option<bool>;
```

### `player_owner`

Side: server.
`FishingHook.getPlayerOwner`: the player who cast it. None for a stale
handle.

```rust
pub fn player_owner(self, host: &dyn Host) -> Option<EntityRef>;
```
