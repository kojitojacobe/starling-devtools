# `PlayerRef` (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

An online player in one open server world, keyed by UUID.
This is the player's identity, not a particular body: handles for the same
player stay equal across respawn. Respawning does not invalidate a handle.
A nested guest turn cannot re-enter a player active in an outer turn;
operations requiring that player's swapped state report them unavailable.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: trigger_item_used_on_block, uuid, virtual_host, visit_discovered_recipes, with_ender_chest, with_inventory, within_entity_reach, xp_needed_for_next_level

### `trigger_item_used_on_block`

Side: server. Fires only `item_used_on_block` with `original`.
`original` is copied after a before-block PASS and before block/item effects.
The stack is not read from inventory. The engine fires `any_block_use`
once when the enclosing block use consumes, including a consuming cancel.
Call this helper only when the mod also intends the inner criterion.
An invalid stack returns `Stack(StackWriteError)` before the trigger fires.
Evaluates vanilla predicates and rewards in the player's own level.
`Ok(())` means reached, even if nothing matched. Refuses clients (`NotServer`) and
unreachable players or levels (`PlayerUnavailable`). The event carries the actual block
state and optional block entity (`BlockUnavailable` on state read failure). The position
need not already be resident; predicates that read other locations check them themselves.

```rust
pub fn trigger_item_used_on_block(self, host: &mut dyn ServerHost, pos: [i32;3], original: &ItemStack) -> Result<(), TriggerCriterionError>;
```

### `uuid`

The player's UUID.

```rust
pub fn uuid(self) -> u128;
```

### `virtual_host`

Side: server.
The client-supplied host and port from this connection's login handshake,
distinct from the peer IP, after any `player_handshake` rewrite. Only the host text
before the first NUL is kept.
A transfer uses the new connection's handshake. Displaced online players
keep this value. It borrows the host; clone it if it must outlive that
borrow. This is not a verified destination or necessarily the name the
player originally entered.

The host may be empty, as `ClientIntentionPacket` allows. The window's own player on an
integrated server reports its memory connection's handshake: port 0, as in vanilla's
`Minecraft.doWorldLoad`, and the host `local`, which stands for the local address
(vanilla sends `LocalAddress.toString()`, `local:` plus a channel id; Sunrise has no such id).

`None` on a client, for a stale or unavailable player, or for a fake player.

```rust
pub fn virtual_host(self, host: &dyn Host) -> Option<&VirtualHost>;
```

### `visit_discovered_recipes`

Side: server.
Visits the player's known recipes (`ServerRecipeBook.known`) in the resident book's
order. Each qualified id (`minecraft:oak_planks`) is borrowed for the callback; copy it
there to retain it. Return `ControlFlow::Break(())` to stop. A completed visit, including
an empty book, returns `Ok(Continue(()))`; a refusal does not call the visitor.

```rust
pub fn visit_discovered_recipes(self, host: &dyn Host, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>) -> Result<core::ops::ControlFlow<()>, EntityReadError>;
```

### `with_ender_chest`

Read the player's ender chest by vanilla slot number, 0 to 26, the `Slot` numbers
in the player's saved `EnderItems`. If the chest is open, this reads the live slots.
The view is read-only and valid only in `read`.

Returns `Some` of the callback's result even when the chest is empty. Returns
`None` without calling it on a client or if the player is stale or unavailable.

```rust
pub fn with_ender_chest<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(InventoryView<'a>) -> R, ) -> Option<R>;
```

### `with_inventory`

Read the player's current inventory by vanilla `Inventory.getItem` numbers: 0 to 35
main (0 to 8 hotbar), 36 feet, 37 legs, 38 chest, 39 head, 40 offhand, 41 body, 42 saddle.
The view is read-only and valid only in `read`. Use [`InventoryView::get`] for one slot
or [`InventoryView::iter`] for nonempty slots in ascending order. For just the main
inventory, use `view.iter().take_while(|(slot, _)| *slot < 36)`. Read scalars in `read`;
use [`ItemStackView::project`] to get components or retain an owned stack, and handle
refusal separately from an empty slot.

Returns `Some` of the callback's result even when the inventory is empty. Returns
`None` without calling it if the player is stale or unavailable. On the client only
the local player's inventory is available, including its local predictions.

```rust
pub fn with_inventory<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(InventoryView<'a>) -> R, ) -> Option<R>;
```

### `within_entity_reach`

Side: both.
Whether `entity` is within the player's reach by the server's rule
`reach` ([`EntityReach`]): from the player's eyes to the closest point
of the entity's box, with the rule's own buffer, the range from the
player's `minecraft:entity_interaction_range` (3.0, 5.0 in creative)
and, for an attack, the main hand's `attack_range` component. With the
eyes inside the box the distance is 0; there is no ray and no other
fallback. This is the server's check, not the client's pick. None for a
stale player or entity, one whose box Sunrise doesn't keep, or one in
another level. On a client, `player` must be the local player: the range and main hand
are its synced copy, its eye position is predicted, and the target's box is its client copy.

```rust
pub fn within_entity_reach(self, host: &dyn Host, entity: EntityRef, reach: EntityReach) -> Option<bool>;
```

### `xp_needed_for_next_level`

Side: both.
`Player.getXpNeededForNextLevel`: the points the current level needs
to fill.

```rust
pub fn xp_needed_for_next_level(self, host: &dyn Host) -> Option<i32>;
```
