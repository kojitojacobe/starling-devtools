# `PoolElementRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

An element of a template pool, of any type: a handle the game resolves.
Clone it freely, since clones share one element.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: downcast_ref, ground_level_delta, is_empty, projection, template_location

### `downcast_ref`

The element as a mod's element of type `T`, when it is one. Vanilla's
elements, and other types' elements, give `None`.

```rust
pub fn downcast_ref<T: PoolElement>(&self) -> Option<&T>;
```

### `ground_level_delta`

`getGroundLevelDelta`.

```rust
pub fn ground_level_delta(&self) -> i32;
```

### `is_empty`

Whether this is `minecraft:empty_pool_element`, which places nothing
and ends a jigsaw's attempts.

```rust
pub fn is_empty(&self) -> bool;
```

### `projection`

`getProjection`.

```rust
pub fn projection(&self) -> Projection;
```

### `template_location`

`SinglePoolElement.getTemplateLocation`: the template a single or
legacy single element places, the name a layout rule such as a cap per
piece goes by. `None` for other element types.

```rust
pub fn template_location(&self) -> Option<&Identifier>;
```
