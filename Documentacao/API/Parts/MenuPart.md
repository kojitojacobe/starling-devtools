# `MenuPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `menu_button`

A player pressed a mod menu's button (`clickMenuButton`), on the
server. `subject` lends sequential access to the live resident block
entity (when present) and the server `Host`: `subject.with_view(...)`
returns `None` on a blockless menu or after the block entity is removed
or replaced, while `subject.host()` and `subject.transaction(...)` stay
usable on both. Mods may change the live block entity in place (each
write is validated at the boundary) and the clicking player's carried
stack. A panicking listener is contained and disabled for `menu_button`
for the rest of the session, discarding its carried-stack edit and
rolling back any open transaction. A panic in a different hook does not
discard the cursor edit of a button callback that returns normally.
Side: server.

```rust
fn menu_button(&self, event: &mut MenuButtonEvent<'_>);
```

### `menu_button_valid`

Whether this menu's owner accepts a button id before `menu_button` runs.
The owner chooses the ids for its own menu; there is no shared numeric
range. Leave `accepted` false for ids the active menu does not support.
Side: server.

Return `Flow::Cancel` to take it: this sets `accepted`, and later parts are skipped.

```rust
fn menu_button_valid(&self, host: &dyn Host, event: &mut MenuButtonValidEvent<'_>) -> Flow;
```

### `menu_clicked`

A click in `menu`, before its default action (`ServerGamePacketListenerImpl.handleContainerClick`,
`AbstractContainerMenu.clicked`). Only parts registered for that menu type are asked.
The player's own `InventoryMenu` (window 0, while no other menu is open) is
`minecraft:inventory`: it has no owner, so every mod's Parts attached to it are asked, in
mod order, and the default runs only if none handles the click; a handled click resends
the inventory. The creative picker is never asked.
`slot` is in menu order (container slots, then any player inventory; -999 outside),
`button` and `mode` are the click input, and `uuid` identifies the clicking player.
Menu-button clicks, recipe placement and the creative set-slot packet do not call it.
Return [`Flow::Cancel`] after applying the click yourself to skip the default: for
example, copy an item into a filter slot without consuming the cursor.
A display-only menu has no default moves. Other menus keep their ordinary slot rules
when unhandled. The client predicts the ordinary click and the server corrects it.
No player's state is swapped in. Use their current `PlayerRef::container_menu` to reach
its slots and cursor, or [`MenuRef::set_items`] to replace a display menu's contents.
Runs directly on the receiving menu without a synthetic decided-action wrapper or
whole-inventory rollback: open a transaction explicitly with [`ServerHost::transaction`]
when a callback wants atomic multi-step edits, and prior unrelated writes stand even if
the default click is cancelled or refused. On [`Flow::Continue`], the server rechecks
receiver preconditions (live player, same menu generation and window, non-spectator,
the menu's `stillValid` answer and slot index) before running default click execution on
the live menu. Closing or replacing it prevents the default; inside a transaction, the
close or replacement takes effect only when the outermost transaction commits.
A panic aborts any transaction still open in that callback and disables only that mod's
`menu_clicked` callback for the session, with an error log and toast naming the mod.
Remaining parts continue, but the failed click's default never runs. The server resyncs
the still-live menu and keeps committed edits.
Side: server.

Return `Flow::Cancel` to take it: this sets `handled`, and later parts are skipped.

```rust
fn menu_clicked(&self, host: &mut dyn ServerHost, event: &mut MenuClickedEvent<'_>) -> Flow;
```

### `menu_pick_all`

Whether a double click's gather ("pick all", `PICKUP_ALL`) may take from a slot of a
registered mod menu type: vanilla's `AbstractContainerMenu.canTakeItemForPickAll(carried,
slot)`, which a Java menu overrides to keep a locked slot, a result slot or any slot its
rules name out of the gather. Asked for each slot the gather would take from, after the
game's own checks passed (the slot holds an item the cursor can take, the slot's pickup
rule allows it, and the menu's own `canTakeItemForPickAll` allows it), so `allowed`
arrives true. Set it false to skip that slot: the gather leaves its stack where it is and
goes on to the next slot. A Part's refusal stands; a later Part may not turn it back.

`menu` is the menu type, `slot` the backing index in `container` ([`MenuContainer`],
as `menu_slot_rules` names it: `Player` for the player's inventory slots shown in the
menu), `carried` the cursor's stack being gathered into and `stack` the slot's stack.
`context` lends the player, the menu's block position and the live slots.

Runs on the server and on the client's prediction with the read `Host`: a query, so it
can neither write nor cancel. Vanilla menu types keep their own answer and never ask. A
client without this mod predicts vanilla here; the server corrects it. A panicking
Part's answer is discarded and its callback disabled for the session; the other Parts
still answer. Answer quickly from the question and the read-only Host.
Side: both.

```rust
fn menu_pick_all(&self, host: &dyn Host, event: &mut MenuPickAllEvent<'_>);
```

### `menu_removed`

A menu's owner teardown (`AbstractContainerMenu.removed`): the player closed it,
walked out of reach, died, changed level, opened another menu, or left. Routed
to the `MenuPart` owning `menu` (or `block` for a stock menu opened by a mod
block). `player` is the live player handle when available, or `None` if the player
is already gone (for example when a deferred teardown runs after disconnect).
`uuid` always identifies the player whose menu closed, and `window` is the closed
container id. `opening_hand` is the hand the opener supplied, if any. `owned_slots`
contains the transient container's detached final values in slot order, or an empty
slice when there was no such container; those stacks are not returned or dropped as
entities by the game. The menu's transient storage is already detached before this
callback runs, and `player_container_close` follows once teardown finishes.
Server-side.
Side: server.

```rust
fn menu_removed(&self, host: &mut dyn ServerHost, event: &mut MenuRemovedEvent<'_>);
```

### `menu_slot_changed`

The non-result slots of an open mod menu of type `menu` changed on the server, so its
outputs can follow its inputs, as vanilla processing menus do in
`AbstractContainerMenu.slotsChanged`. Nothing is asked when no part listens for `menu`.

The contract is Sunrise's own design. Vanilla calls `slotsChanged` from the menu's own
transient container on each `setItem`, one slot at a time, and a block entity's container
never notifies an open menu. Here one call reports one batch: the slots of the menu's own
container that differ between two points, in `changed` in ascending menu slot order.

- A click reports each click step (a whole multi-slot drag, a swap, a throw or a
  pickup-all is one step; a take whose listener changes the inputs adds a step before the
  click continues), inside the click's transaction: default clicks on blockless owned or
  block-backed mod menus, `menu_quick_move` handlers and `menu_clicked` overrides returning
  `Flow::Cancel`.
- A committed host write (`ItemPlace::MenuSlot`, `ItemPlace::BlockEntity`,
  `BlockEntityRef::set_item_slot`, transactional `merge_data` / `replace_data`) is one batch
  per menu for each outermost committed transaction, never on abort: owned menus by menu
  generation, then block-backed menus by block position.
- A write outside any transaction to the block entity behind an open block-backed menu (a
  hopper, `/item replace block`, non-transactional `merge_data`) is one batch at the write.

It is batched so a listener sees a whole action and a consistent `context` rather than
the states in between, and block writes report so a menu a hopper fills shows the output a
click would have made. Result, hidden, linked and player inventory slots never count, and a
count-0 stack counts as empty. `context` carries the viewing player, the backing block
position (`None` for a blockless menu even if its opener passed a screen position hint) and
a read-only snapshot of the menu's own containers after the change.

Push [`MenuSlotWrite`] entries to `outputs` to set declared result slots (or any declared
non-hidden owned slot of a blockless owned menu), applied atomically and never reported
again; a later entry for the same slot wins. Viewers see a click's outputs in its reply and
any other write's at the next `broadcastChanges`. An invalid write (not `Main`, an
out-of-range, hidden, linked, or, on a block-backed menu, non-result slot, an invalid stack,
or a count past the slot's and item's limit), a listener panic, or a changed slot holding a
stack the mod API can't carry (an item with no API key, a component patch the API rejects)
undoes the whole click (cursor, inventory, transient slots or block entity, effects) and
resends the menu. Outside a click the write itself stands: the listener's own writes roll
back, and an unreportable change is logged and not reported.
Side: server.

```rust
fn menu_slot_changed(&self, host: &mut dyn ServerHost, event: &mut MenuSlotChangedEvent<'_>);
```

### `menu_slot_rules`

Slot placement, pickup and stack limits for registered vanilla and mod
menus; mounts use `sunrise:mount_inventory` and the player's own
`InventoryMenu` `minecraft:inventory` (vanilla gives it no `MenuType`),
while the creative picker has no registered type. The inventory has no
owner: every mod's Parts attached to it are asked, in mod order, and a
refusal from any of them stands. Its `container` is `Result` for menu
slot 0, `Grid` for the 2×2 grid (slots 1 to 4, row by row) and `Player`
for the rest. `slot` is the backing index,
including player inventory slots. The slot's own answers arrive first;
the maximum is bounded to 0–99 and the item limit (matching vanilla
`Slot.getMaxStackSize` and `Container.getMaxStackSize`). Refusal also
prevents quick-move top-ups. Runs on server and client prediction with
the read `Host`: it is a query, so it can neither write nor cancel. Each
live `may_place`, `may_pickup` and `getMaxStackSize` check during a click
asks the parts directly against the current menu slots (matching
vanilla `AbstractContainerMenu.doClick` and `Slot`). Permission and
capacity are separate checks. During shift-click a later destination
sees the source remainder and the earlier destinations' updates.
A nested `MenuRef::slot_holds` or `MenuRef::slot_gives` read uses the
slot's own rules without asking menu Parts again, even for another slot
or menu. `context.slot` still reads the slots of the ongoing click.
A panicking part's answers are discarded and its callback is disabled
for the session, with the mod named in the log and error toast. The
other parts still answer the check.
Answer quickly from the question and the read-only Host. On a LAN
host's own click the LAN host is not reachable through the `Host`
(it answers as if no LAN were open).
`container` is the container `slot` indexes ([`MenuContainer`]): a mod
crafting grid's slots are `Grid`'s and its result `Result`'s slot 0.
`context` lends the player, the menu's block position and the live
slots for this ask ([`MenuSlotContext`]). Read slots on demand with
`context.slot(container, index)`, covering both the menu's backing
containers (`Main`, `Grid`, `Result`) and the player's inventory
(`Player`: `0..36` inventory, `36..40` armor feet-to-head, `40` offhand,
matching vanilla `Inventory`). Bound linked slots read their actual storage; a
prepared crafting result belongs to the grid that was shown with it.
A client without this mod predicts vanilla here; the server corrects it.

A stack that cannot cross to the API (an item with no API key, count 0, damage out of
range) is never offered to the parts: placing it into a slot of a menu type a part
answers is refused, picking it up keeps the slot's own answer, and the game logs a
warning.

`may_pickup` is `Slot.mayPickup`, answered only for a registered mod
menu type (its own slots and the player's inventory slots in it) and
for the player's own inventory menu; another vanilla menu type keeps its
slots' own answer. It is asked for the
stack the slot holds, wherever the click would take from it: a pickup
click on a slot that holds an item (after `item_stacked_on_other`,
before any take, merge or exchange), quick move (once, on the clicked
slot, before the move; moving into a slot asks only `may_place`), a
hotbar or offhand swap that takes the slot's item (with both stacks
present `may_place` must hold too), throw (inside the take, so a refusal
drops nothing and stops the repeat), pick-all (it gathers when the
clicked slot is empty or refuses, and skips each source that refuses),
and every take the menu makes. A drag spread, a creative clone, an
insertion into an empty slot and a click outside the window never ask
it; a drag that ends on one slot is a pickup click on it. A refusal
leaves the slot and the cursor as they were (nothing is taken, swapped
or merged) and the server corrects the client's prediction. A slot that
refuses placement gives all of its stack or none. A display-only slot
answers `may_pickup` false and `may_place` false. `may_pickup` arrives
true: the slot's own rule comes first, and a slot it already refuses is
not asked. A shift-click a part answers with `menu_quick_move` is
asked the pickup rule before that hook.
Side: both.

```rust
fn menu_slot_rules(&self, host: &dyn Host, event: &mut MenuSlotRulesEvent<'_>);
```

### `menu_slot_take`

A player took a stack out of slot `slot` of the mod menu type `menu`
(`Slot.onTake`), on the server: a notice after the item left the
slot, which refuses nothing (the pickup rule, `menu_slot_rules`'
`may_pickup`, refuses). It reaches the parts registered for `menu`, on
a block-backed mod menu and on a blockless owned menu alike. `subject`
lends the server `Host` (`subject.host()`) and atomic transactions
(`subject.transaction(...)`) on both; on a block-backed menu it also
lends sequential access to the live resident block entity
(`subject.with_view(...)`), which returns `None` on a blockless menu or
once the block entity was removed or replaced during the call.
`player` is the player's UUID; `slot` is the menu's index, the menu's
own slots first (linked containers and the player's inventory are never
heard). `taken` is a copy of the stack that left the slot, components
included, and `left` what the slot holds afterwards (`None` when it was
emptied). Vanilla hands `onTake` the taken stack on a click but the
stack left in the slot on a quick move, so both are carried: for a
quick move `taken` is the amount moved (the slot's stack before, less
`left`).

Heard once per take, after it: a pickup to an empty cursor (all of the
slot with the left button, half rounded up with the right); a pickup
onto a matching cursor stack from a slot that refuses placement (a
result slot, all of it or nothing); a hotbar or offhand swap that takes
the slot's item (the whole stack, or the slot's former stack when both
held items; a stack that did not fit goes to the inventory or drops
after the notice); a throw (once per repeat of the control variant);
pick-all (once per slot taken from, with the part taken); and each
quick move that moved something. A shift-click on a crafting or
processing result repeats the move once per craft, so it is heard once
per craft, each with that craft's stack. When a part answered the
shift-click with `menu_quick_move`'s `handled`, it is heard after the
move that part applied, if it moved something, with the stack and the
count it moved. Not heard for an exchange of the cursor and slot stacks,
an insertion, a drag spread, a creative clone, dropping the cursor, a
take the pickup rule refused or a quick move that moved nothing; menu
buttons, recipe placement and creative slot sets are not clicks and
never reach it.

Writes through `subject.with_view(...)` are checked at the boundary
and apply to the live resident block entity in place, marking the
chunk dirty and firing container updates when items change (matching
vanilla `BlockEntity.setChanged`). On game-routed clicks an enclosing
click transaction is open, so a panicking listener is contained and
disabled for `menu_slot_take` for the rest of the session and the click
undoes its transaction (cursor, inventory, the block entity or the
blockless menu's transient slots, and deferred effects) before resending
the menu. A blockless menu's listener edits its transient slots through
`ItemPlace::MenuSlot` in `subject.transaction(...)`. When a listener
changes the menu's non-result slots, `menu_slot_changed` runs again
before the click continues, so the next result is ready. On a
shift-click handled by `menu_quick_move`, the remainder is applied and
published first with no enclosing click transaction: wrap writes that
must abort together in `subject.transaction(...)`, while live writes
made outside a transaction survive (and still publish container
updates) alongside the earlier quick-move settlement. Not
`item_crafted` or `item_smelted`, which keep their meaning: a result
slot that gives experience, unlocks a recipe or consumes inputs does it
here through the host. Nothing is asked when no part listens for `menu`.
Side: server.

```rust
fn menu_slot_take(&self, event: &mut MenuSlotTakeEvent<'_>);
```

### `menu_still_valid`

Whether a player's mod menu stays open (`AbstractContainerMenu.stillValid`).
Asked on the server each tick the menu is open and before processing a
matching non-spectator container click. If `menu_clicked` listeners run and leave the
menu open and the default unhandled, this check runs again before the default action.
`pos` is the backing block's position, or `None` for a blockless menu
even if its opener supplied a position for the client's screen. `opening_item` is
present when the opener supplied a hand; its `stack_matches` says whether that hand
holds the same item with the same components as at open (count ignored). Neither
affects the initial validity answer.
`valid` starts true without a backing block; for a block menu it is
whether `eye` is within the player's block interaction range plus 4 of
each backing block. Set it to keep the menu open or close it. Vanilla
menu types are never asked, and a menu whose block entity is gone
closes without asking. Answer from the event and loop context alone.
Side: server.

```rust
fn menu_still_valid(&self, context: &dyn LoopContext, event: &mut MenuStillValidEvent<'_>);
```

### `menu_transfer`

A recipe viewer's "+" on a mod menu (JEI's `IRecipeTransferHandler`):
move one set of `recipe`'s ingredients (as many as the items allow
with `max`) from `player`'s inventory into the open menu of a mod menu
type, or with `dry_run` only say what that would do. Asked on the
server before the game's own grid transfer, only for a mod menu type
whose part answers, with `menu` its type, `pos` its block (None for a
menu with no block) and `recipe` the recipe's id as the viewer sent
it. Return `Some(Moves)` once moved, or `Missing`, `NoRoom` or
`NotIntoMenu`; a part that returns None lets the game try its own
crafting-grid transfer. A dry run must move nothing. With `dry_run` a
part may also push the recipe's cells nothing fills to
`missing_cells`, and the cells it lacks but could craft to
`craftable_cells` (both empty by default), in `RecipeTransferCheck`'s
cell order; the game keeps the ones below the recipe's cell count
(its known layout: one for stonecutting, 256 for a recipe it can't
inspect), each once, in ascending order, and ignores both outside a
dry run.
Side: server.

Return `Some` to set `result`; the first part returning `Some` wins.

```rust
fn menu_transfer(&self, host: &mut dyn ServerHost, event: &mut MenuTransferEvent<'_>) -> Option<RecipeTransferResult>;
```

### `recipe_book_ghost`

The server answered a recipe click in a mod menu's recipe book with missing items, and the
client is about to draw the recipe's ghosts: the place vanilla calls the component's
`fillGhostRecipe(ghostSlots, display, context)`. `display` is the alternative the
player clicked, sent directly by the server for the current opening. `ghosts` arrives
holding the game's own ghosts for the menu's layout (a crafting, furnace, stonecutter or
smithing layout maps the display to its slots; a `Mod` layout arrives empty); add, change
or clear them. Following vanilla's `GhostSlots.setSlot`, each ghost's `display` resolves
to stacks as the book's own displays do against the screen's actual shown slots: a
nonempty resolved display replaces any prior ghost for the same physical slot in place
(preserving slot order), while an unresolved empty display is dropped without erasing a
prior ghost, and a slot the menu's screen hides or lacks is omitted. There is no separate
ghost-count cap beyond the screen's actual shown slots. A listener that pushes nothing
leaves what arrived. Asked for the open menu's book only, once per server ghost response,
by the part of the menu's type; a menu with none skips the hook.
Client-side, with the `ClientHost`.
Side: client.

```rust
fn recipe_book_ghost(&self, host: &dyn ClientHost, event: &mut RecipeBookGhostEvent<'_>);
```

### `recipe_book_place`

A player clicked a recipe in the recipe book of a mod menu whose
`RecipeBookLayout` is `Mod`, on the server
(`RecipeBookMenu.handlePlacement`, the method a Java menu overrides).
The part of the open menu's type answers by writing `placement` (which
arrives as [`RecipeBookPlacement::Nothing`]):

- Leave `RecipeBookPlacement::Nothing` to handle placement through
  normal `Host` operations or do nothing.
- Set `RecipeBookPlacement::Ghost` when a manual menu says ingredients
  are missing (vanilla's `PLACE_GHOST_RECIPE`): while the same opening
  remains current, the server sends the clicked display to the client
  to draw the recipe's ghosts (`recipe_book_ghost`).
- Set `RecipeBookPlacement::Grid { width, height, slots, clear }` to
  have the engine run vanilla's canonical placer
  (`ServerPlaceRecipe.placeRecipe`) once on the active menu and its
  live backing storage with the click's current `use_max_items` and
  `creative` flags, syncing normal slot changes and sending a ghost
  only when ingredients are missing.

`use_max_items` is the Shift click and `creative` the player's mode.
`player` is swapped in, so `host.players().acting_player()` names them.

The game has checked what vanilla checks before `handlePlacement`: the
player is not a spectator, the window is the open menu of this type,
the menu is still valid, the player's book holds `recipe`, and its
`PlacementInfo` is not `NOT_PLACEABLE`. The general `player_recipe_book_click`
hook has already run. Nothing is asked of a part for a menu with another
layout; the game places those itself.

After a mutating callback returns, the engine resolves the menu only to
verify the same opening and uses its current state. Refused `Grid`
inputs (a slot the menu lacks, hides or cannot store, a repeated slot,
an empty grid, or a recipe larger than the slots given) are reported on
each attempt without applying the grid. A panic rolls back
the callback's nested transaction and discards its `placement`. Only a panic
disables the callback for the session, naming the mod in logs and error
toasts. When no part listens, the click is refused.

On the player's own `InventoryMenu` (`minecraft:inventory`, vanilla's
`AbstractCraftingMenu.handlePlacement`) the game places a recipe itself unless a Part
attached to it listens here; the Parts then take the placement over, every mod's in mod
order. `Nothing` places nothing, which refuses the 2×2 grid; `Ghost` sends the ghost; and
`Grid` is accepted only as that grid (`width` and `height` 2, `slots` `[1, 2, 3, 4]`,
`clear` among them), which runs the game's own placement as a Java menu's
`super.handlePlacement` does. Any other `Grid` is refused with a warning and places
nothing.
Side: server.

```rust
fn recipe_book_place(&self, host: &mut dyn ServerHost, event: &mut RecipeBookPlaceEvent<'_>);
```
