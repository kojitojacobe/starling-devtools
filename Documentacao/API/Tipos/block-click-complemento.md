# Tipos: `BlockClick`, `BlockHit`, `InteractionResult` e `BlockUpdateFlags`

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). Structs e enums transcritos do código com os comentários oficiais. Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/block/types.rs` (`BlockClick`, `BlockHit`, `BlockUpdateFlags`),
`src/item/types.rs` (`InteractionResult`).

## `BlockClick` — o clique dos hooks `right_click_block` e `use_item_on_block` (`event.click`)

```rust
/// A player's right click on a block, shared by the block's use behaviours
/// and `right_click_block` (`PlayerInteractEvent.RightClickBlock`). The
/// event hears it once per hand on the clicking client and on the server.
#[non_exhaustive]
pub struct BlockClick<'a> {
    /// The side running the click (`getSide`).
    pub side: LogicalSide,            // LogicalSide::Client | LogicalSide::Server
    /// The clicking player's level (`getLevel`).
    pub dimension: LevelDimension,
    /// The block clicked (`getPos`).
    pub pos: [i32; 3],
    /// Where it was clicked (`getHitVec`); `hit.face` is `getFace`.
    pub hit: BlockHit,
    /// The hand clicking (`getHand`) and what it holds (`getItemStack`).
    pub hand: Hand,                   // Hand::Main | Hand::Off
    /// The stack.
    pub stack: Option<&'a ItemStack>,
    /// The clicking player's UUID and entity id (`getEntity`).
    pub player: u128,
    /// The player entity id.
    pub player_entity_id: i32,
}

/// Where a block use clicked, as vanilla's `BlockHitResult` says it.
#[non_exhaustive]
pub struct BlockHit {
    /// The point clicked, in world coordinates (`getLocation`).
    pub point: [f64; 3],
    /// The face clicked, `[0, 1, 0]` for the top (`getDirection`).
    pub face: [i32; 3],
    /// The ray started inside the block's shape (`isInside`).
    pub inside: bool,
}
```

### Padrão: consumir o clique no servidor (com a mão balançando)

```rust
fn right_click_block(&self, host: HostSide<'_>, event: &mut RightClickBlockEvent<'_>) -> Flow {
    let HostSide::Server(host) = host else { return Flow::Continue };
    if event.click.hand != Hand::Main { return Flow::Continue; } // dispara uma vez por mão
    let Some(player) = host.player(event.click.player) else { return Flow::Continue };
    // ... decidir; para tomar o clique:
    *event.cancellation_result = InteractionResult::SuccessServer;
    Flow::Cancel
}
```

O cliente prevê o vanilla e o servidor corrige; com `SuccessServer` é o servidor que balança a mão.

## `InteractionResult`

```rust
pub enum InteractionResult {
    /// `SUCCESS`: the action is used and the hand swings on the clicking client.
    Success,
    /// `SUCCESS_SERVER`: the action is used and the server swings the hand.
    SuccessServer,
    /// `CONSUME`: the action is used, with no swing.
    Consume,
    /// `FAIL`: nothing happens and the click ends.
    Fail,
    /// `PASS`: nothing happens and the click goes on. (padrão)
    Pass,
    /// `TRY_WITH_EMPTY_HAND`: for a block's `use_item_on`, try its
    /// `use_without_item` next, on the main hand only.
    TryWithEmptyHand,
}
// consumes_action(): Success | SuccessServer | Consume
```

## `BlockUpdateFlags` — os `Block.UPDATE_*` de `LevelRef::set_block` / `set_block_property`

| Constante | Valor | Efeito (comentário oficial) |
|---|---|---|
| `NONE` | 0 | No update flags. |
| `NEIGHBORS` | 1 | Notify neighboring blocks. |
| `CLIENTS` | 2 | Send the block update to clients. |
| `INVISIBLE` | 4 | Suppress the client-side block update notification. |
| `KNOWN_SHAPE` | 16 | Skip neighbor shape updates. |
| `SUPPRESS_DROPS` | 32 | Suppress drops caused by neighbor shape updates. |
| `MOVE_BY_PISTON` | 64 | The replacement is caused by a piston. |
| `SKIP_SHAPE_UPDATE_ON_WIRE` | 128 | Skip wire shape updates. |
| `SKIP_BLOCK_ENTITY_SIDE_EFFECTS` | 256 | Skip the removed block entity's side effects, including container spills. |
| `SKIP_ON_PLACE` | 512 | Skip the new block's on-place behavior. |

Combinar com `|` (o tipo implementa `BitOr`); testar com `contains`:

```rust
let flags = BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS; // o UPDATE_ALL (3) do vanilla
level.set_block(host, pos, estado, flags)?;
level.set_block_property(host, pos, "age", "0", flags)?; // replantar: mesma planta, idade 0
```

> **Não use `BlockUpdateFlags::from_bits_retain(..)`.** Ele é `pub`, mas está marcado
> `#[doc(hidden)]` como "game-side conversion ..., not part of the mod surface": pode mudar ou
> sumir sem aviso. As docs oficiais (`how-to/world/fluid-interactions.md`,
> `cauldron-interactions.md`) usam `NEIGHBORS | CLIENTS`.
