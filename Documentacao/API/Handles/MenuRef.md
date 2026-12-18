# `MenuRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

One player's open menu, invalidated on close, replacement or reconnect.
Client menu handles are also invalidated on respawn.

Clicks require a mutable client host, not a server or a read-only hook:
```compile_fail
use mod_api::{MenuRef, ServerHost};
fn wrong(menu: MenuRef, host: &mut dyn ServerHost) {
    menu.click(host, &[]);
}
```
```compile_fail
use mod_api::{MenuRef, ClientHost};
fn wrong(menu: MenuRef, host: &dyn ClientHost) {
    menu.click(host, &[]);
}
```

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: back_slots, cancel_quick_craft, carried, click, click_button, close, close_container, container_id, creative_catalog, cursor, destroy_carried, kind, merchant_offers, opening, probe_slot_gives, probe_slot_holds, quick_craft_slot_count, set_data_slot, set_items, slot, slot_backing, slot_boxes, slot_count, slot_gives, slot_holds, slot_kinds, state_id, still_valid

### `back_slots`

Side: server.
Backs the container slots of this blockless mod menu with storage that is not a block
entity (#3385; NeoForge's `StackCopySlot` and `ResourceHandlerSlot`): `places[n]` is what
slot `n` shows. From then on a click or shift-click on those slots, and an
`ItemPlace::MenuSlot` write, go through that storage's own handler, journalled; the client
sees ordinary synced slots, mirrored after each click and each write through an
`ItemPlace` of that storage, never each tick. Right after the open is the place to call
it, the player's own item use included: backed inside a hook of that player's own action,
the slots are mirrored once the action is over. A slot past `places` stays the mods' own
(`menu_clicked`). The menu closes once a place stops resolving (the backpack left the
hand, the entity is gone) or a held stack is no longer the one bound when the slots were
backed, checked before each click and at each change notice. A `MenuSlotPlace::HeldItem`
locks the inventory slot holding that stack while the menu is open, so it can't go into
itself. Backing again replaces the places; a slot no longer backed (an empty list, a
shorter one) is emptied, never left holding the copy it showed. A [`MenuSlotBackRefusal`],
and nothing changes, for a stale menu or offline player, a menu that is not a blockless
mod menu, a menu that declares `owned_slots`, more places than its container slots, or a
place that doesn't resolve now.

```rust
pub fn back_slots(self, host: &mut dyn ServerHost, places: Vec<MenuSlotPlace>) -> Result<(), MenuSlotBackRefusal>;
```

### `cancel_quick_craft`

Side: client.
Abandons the local player's open container or creative screen's active quick-craft drag
(`AbstractContainerScreen.isQuickCrafting` / `quickCraftSlots`) without moving items or
sending a click, so the physical release reaches normal cleanup without committing the
abandoned drag or picking up another slot. Returns `true` when an active drag was
abandoned, or `false` (changing nothing) when no drag is active or the menu is stale or
unavailable.

```rust
pub fn cancel_quick_craft(self, host: &mut dyn ClientHost) -> bool;
```

### `carried`

Side: both.
Carried (cursor) stack; outer None means unavailable.

```rust
pub fn carried(self, host: &dyn Host) -> Option<Option<ItemStack>>;
```

### `click`

Side: client.
Submit clicks on the local player's live menu through normal prediction
and `ContainerClick`. Slots use the same menu order as `slot`; `None`
is outside (-999). All clicks are validated before any prediction or send.
A drag expands to one complete quick-craft gesture.
Refuses stale menus, invalid slots/hotbar indices, spectators, non-client hosts,
the creative inventory screen and empty batches without changing items.
True means submitted, not accepted by the server: its corrections win.

```rust
pub fn click(self, host: &mut dyn ClientHost, clicks: &[MenuClick]) -> bool;
```

### `click_button`

Side: client.
Press button `button` of the local player's open menu as a click on
one of its buttons does (`MultiPlayerGameMode.handleInventoryButtonClick`,
`ContainerButtonClick`): the server's menu decides what it does
(`clickMenuButton`, and `menu_button` for a mod's menu). For a client
mod's own input on a menu's screen other than a press, such as a key
or the wheel; no sound, that is the screen's. Refuses
stale menus, non-client hosts and the inventory menu, which no server
opened. True means sent, not that the menu took it.

```rust
pub fn click_button(self, host: &mut dyn ClientHost, button: i32) -> bool;
```

### `close`

Side: client.
Close the local player's open container screen as Escape does
(`AbstractContainerScreen.onClose`, `LocalPlayer.closeContainer`): the
server is told (`ContainerClose`) and the screen goes. Refuses stale
menus, non-client hosts and a menu whose screen is not open, such as
the inventory menu while playing. A server closes a menu with `close_container`.

Inside a client transaction, `true` accepts a close request for the current menu
instance. The packet and local close wait for the outermost commit; aborting or
replacing the menu discards the request. Canceling the packet does not cancel the
local close.

```rust
pub fn close(self, host: &mut dyn ClientHost) -> bool;
```

### `close_container`

Side: server.
Close a player's open menu as `ServerPlayer.closeContainer` does. The server queues
`ContainerClose`, then removes the menu, returns the carried stack to the inventory,
and fires `player_container_close`. In the player's own turn, uses their active
inventory and cursor (closing at the call inside a hook of their own item use, block use
or command, as vanilla's `ServerPlayer.openMenu` closes the open menu there before it opens
the next one). Refuses stale or already removed menus, clients, a player held out by
another player's active turn, a pending disconnect and the player's own inventory menu.
Outside a transaction the close is immediate. Inside one, true accepts a request to close
that same window at outermost commit; an abort leaves it open. A client closes its own
screen with `close`.

```rust
pub fn close_container(self, host: &mut dyn ServerHost) -> bool;
```

### `container_id`

Side: server.
Container id (0 for the player's inventory menu).

```rust
pub fn container_id(self, host: &dyn Host) -> Option<i32>;
```

### `creative_catalog`

Side: client.
The creative item or search tab's catalog cells (`ItemPickerMenu`'s 45
`CustomCreativeSlot`s, 9 by 5, left to right then top to bottom), which
[`MenuRef::slot_boxes`] leaves out because they are not `InventoryMenu`'s slots.
Each cell is its box (`[x, y, width, height]` in GUI pixels, as `slot_boxes` gives:
`leftPos`/`topPos` plus `9 + column * 18`, `18 + row * 18`, 16x16) and the stack it
shows from the tab's list scrolled to its first visible row (`scrollTo`: list index
`first_row * 9 + cell`), components included; `None` for a cell past the list's end.
`Some` of an empty list on the creative inventory tab, which shows no catalog.
Returns `None` for a stale menu, another screen, or no window.
Built per call; read it in the frame that draws over it.

```rust
pub fn creative_catalog(self, host: &dyn ClientHost) -> Option<Vec<([f32;4], Option<ItemStack>)>>;
```

### `cursor`

The stack on this menu's cursor, as a place (`ItemAccess.forPlayerCursor`): nothing once
the menu is gone.

```rust
pub fn cursor(self) -> ItemPlace;
```

### `destroy_carried`

Side: client.
Creative mode only: destroys the local player's carried (cursor) stack on the creative
inventory screen, as its destroy slot does (`CreativeModeInventoryScreen.slotClicked`,
`ItemPickerMenu.setCarried(EMPTY)`). With no active server container, that cursor is
the client's alone, so it is cleared locally and nothing is sent.

`Ok(true)` means destroyed, `Ok(false)` that nothing was carried. Refuses outside a ready
client world (`Unavailable`), for a stale menu (`Stale`), outside creative mode
(`NotCreative`), or if the creative inventory screen is not visible or a server
container is active (`ServerOwnedMenu`). Refusals are checked before the cursor is read,
change nothing and send nothing.

```rust
pub fn destroy_carried(self, host: &mut dyn ClientHost) -> Result<bool, CarriedDestroyError>;
```

### `kind`

Side: both.
Registry menu type (`AbstractContainerMenu.getType`): `Some(Some(id))` for a
supported registry-backed menu (such as `minecraft:furnace`, `minecraft:generic_9x3`, or
a mod's menu type); `Some(None)` for the player's inventory menu and, on a client, a mount's inventory,
which have no MenuType in vanilla. The outer None means a stale, foreign or unavailable
menu: a server's mount menu handles are unavailable, and on a client only the local
player's supported live menu is available.

```rust
pub fn kind(self, host: &dyn Host) -> Option<Option<String>>;
```

### `merchant_offers`

Side: client.
The local player's open merchant menu's synchronized offers, copied in display order
(`MerchantMenu.getOffers`). Includes both payments, the result with its components,
and the synchronized stock and price data. Use [`MerchantOffer::cost_a_count`] for
the adjusted first payment. Reading does not select or take a trade or send a packet.

`Ok(None)` means the menu is stale, foreign, closed, or not a merchant menu.
An open merchant menu without offers returns `Ok(Some(Vec::new()))`.
Returns [`LevelReadError::Unavailable`] when the phase or backend cannot supply the
read, or an offer cannot be converted to an API value.

```rust
pub fn merchant_offers(self, host: &dyn ClientHost) -> Result<Option<Vec<MerchantOffer>>, LevelReadError>;
```

### `opening`

Side: both.
The opening token for this live menu. Returns `None` for a stale or removed menu,
the player's inventory menu (window 0), or a peer without menu-extra revision 3.
Send it with a typed play payload and resolve it against the sending player,
not a player supplied in the payload.

```rust
pub fn opening(self, host: &dyn Host) -> Option<MenuOpening>;
```

### `probe_slot_gives`

Side: server.
Whether the live menu slot gives up what it holds (`Slot.mayPickup`), simulating one
extraction in a rolled-back transaction against the live [`ResourceHandler`] (NeoForge's
`ResourceHandlerSlot.mayPickup`) when the slot is backed by [`MenuSlotBacking::Place`], and
delegating to the same live slot evaluator as [`MenuRef::slot_gives`] for every other slot.

Returns `Ok(None)` when the menu is unavailable, the slot is out of range, or a bound held
container no longer resolves. Returns `Err(LevelReadError::Unavailable)` when called outside
a live world phase or without a server backend.

```rust
pub fn probe_slot_gives(self, host: &mut dyn ServerHost, slot: usize) -> Result<Option<bool>, LevelReadError>;
```

### `probe_slot_holds`

Side: server.
How many of `stack` the live menu slot holds (`Slot.mayPlace`, then `Slot.getMaxStackSize`),
probing the live [`ResourceHandler`] (`is_valid`, then `capacity_int` as in NeoForge's
`ResourceHandlerSlot.getMaxStackSize`) when the slot is backed by
[`MenuSlotBacking::Place`], and delegating to the same live slot evaluator as
[`MenuRef::slot_holds`] for every other slot.

Returns `Ok(None)` when the menu is unavailable, the slot is out of range, or a bound held
container no longer resolves. Returns `Err(LevelReadError::Unavailable)` when called outside
a live world phase or without a server backend.

```rust
pub fn probe_slot_holds(self, host: &mut dyn ServerHost, slot: usize, stack: &ItemStack) -> Result<Option<u32>, LevelReadError>;
```

### `quick_craft_slot_count`

Side: client.
The number of slots currently accepted into the local player's open container or creative
screen's active quick-craft drag (`AbstractContainerScreen.isQuickCrafting` and
`quickCraftSlots.size()`). `Some(0)` means a quick-craft drag is active with no accepted
slots yet; `None` means no quick-craft drag is active on that screen and menu, or the
menu is stale or unavailable.

```rust
pub fn quick_craft_slot_count(self, host: &dyn ClientHost) -> Option<usize>;
```

### `set_data_slot`

Side: server.
Set a data slot of a live blockless mod menu (`AbstractContainerMenu.setData`).
Returns true only if the value changed. Publishes the final signed `i32` at
root commit (immediately outside a transaction) if the index fits `u16`.
Larger declared indices remain in server storage. An abort restores the
value silently. Stale handles, unsupported menus and undeclared indices are
refused.

```rust
pub fn set_data_slot(self, host: &mut dyn ServerHost, index: usize, value: i32) -> Result<bool, MenuDataRefusal>;
```

### `set_items`

Side: server.
Replaces everything the open native menu `menu` shows with `items` (by slot, padded with
empty ones, extra ones dropped, as [`PlayerRef::open_chest_menu`] takes them) and sends
it at once as one `ClientboundContainerSetContentPacket`
(`AbstractContainerMenu.sendAllDataToRemote`), without reopening the menu: the title,
the cursor and the screen stay. Writing slots through `ItemPlace::MenuSlot` sends each
changed slot with the next tick's sync instead; this is the whole-contents form, for a
page turned or a list rebuilt. Each refusal sends nothing and changes nothing, and is
named by [`MenuItemsRefusal`]: `Client`, `NoPlayer`, `NotOpen` (stale or not an open
native menu), `Stack` (a stack the game's item conversion refuses), `OwnedSlots` (use
`ItemPlace::MenuSlot` for an owned window), or `Unavailable` (outside the world phase).
Inside a transaction, an abort puts the display contents back without sending a packet.

```rust
pub fn set_items(self, host: &mut dyn ServerHost, items: Vec<Option<ItemStack>>) -> Result<(), MenuItemsRefusal>;
```

### `slot`

Side: both.
Full stack at a menu index. Outer None means unavailable or out of
range; Some(None) means an empty slot. `slot` is the slot's position in the menu's slot
list, vanilla's `Slot.index`, the number container click packets carry; vanilla has no other
player-visible slot number. `menu_slot_backing` gives the index inside the backing container.

```rust
pub fn slot(self, host: &dyn Host, slot: usize) -> Option<Option<ItemStack>>;
```

### `slot_backing`

Side: server.
The storage menu slot `slot` shows (`Slot.container` and `getContainerSlot`): the
player's inventory by `ENTITY_ITEMS` index (`InventoryMenu`'s armour slots 5..9 go head
to feet), a block entity's or an entity's slot (following a mod menu's linked storage),
the ender chest's, the crafting grid's or a mod's chest or transient container slot.
Returns `None` for an unavailable menu, an out-of-range index, or an unbound linked slot.

```rust
pub fn slot_backing(self, host: &dyn Host, slot: usize) -> Option<MenuSlotBacking>;
```

### `slot_boxes`

Side: client.
The open inventory or creative screen's slot boxes in menu slot order
(`AbstractContainerScreen.leftPos`/`topPos` plus each `Slot.x`/`Slot.y`, 16x16). A box
is `[x, y, width, height]` in GUI pixels, with `None` for a hidden slot.
The creative screen gives the player's `InventoryMenu` (46 slots) where
`CreativeModeInventoryScreen.selectTab` places them: on the inventory tab,
armor `5..=8`, main `9..=35`, hotbar `36..=44` and offhand `45` have boxes and
the crafting slots `0..=4` are `None`; on an item or search tab only the
hotbar `36..=44` has boxes.
Returns `None` for a stale menu, another screen, or an inventory covered
by the recipe book. The boxes follow the actual layout, including GUI
scale and the recipe book's horizontal offset.

```rust
pub fn slot_boxes(self, host: &dyn ClientHost) -> Option<Vec<Option<[f32;4]>>>;
```

### `slot_count`

Side: both.
Number of slots in AbstractContainerMenu.slots.

```rust
pub fn slot_count(self, host: &dyn Host) -> Option<usize>;
```

### `slot_gives`

Side: both.
Whether the live menu slot gives up what it holds (`Slot.mayPickup`): bound armour stays
on outside creative, and excluded targets or unbound linked slots refuse pickup
(`Some(false)`).

On the server, returns `None` for an enabled handler-backed slot
([`MenuSlotBacking::Place`]), because simulating a pickup against a [`ResourceHandler`]
requires server-action authority. Read-only server callers can distinguish that refusal
from a stale menu or out-of-range index with [`MenuRef::slot_backing`]:
`Some(MenuSlotBacking::Place(_))` names a handler-backed slot, which can be probed from a
`&mut dyn ServerHost` through [`MenuRef::probe_slot_gives`].

On a client, the local player's live menu answers from its click prediction, with the
stack the predicted slot holds, as for [`MenuRef::slot_holds`]: a handler-backed slot
answers by its layout, and the server's own answer may differ.

```rust
pub fn slot_gives(self, host: &dyn Host, slot: usize) -> Option<bool>;
```

### `slot_holds`

Side: both.
How many of `stack` the live menu slot holds (`Slot.mayPlace`, then `Slot.getMaxStackSize`):
a furnace's fuel slot one bucket, an armour slot one piece that fits it (asking the item's
`can_equip` part for this menu's player), a crafting result none. An owned transient slot
uses its declared limit or the item's own limit, whichever is lower. Excluded targets
(such as a backpack's locked hotbar slot) and unbound linked slots hold nothing (`Some(0)`).

On the server, returns `None` for an enabled handler-backed slot
([`MenuSlotBacking::Place`]), because querying a [`ResourceHandler`] requires
server-action authority. Read-only server callers can distinguish that refusal from a
stale menu or out-of-range index with [`MenuRef::slot_backing`]:
`Some(MenuSlotBacking::Place(_))` names a handler-backed slot, which can be queried from a
`&mut dyn ServerHost` through [`MenuRef::probe_slot_holds`].

On a client, only the local player's live menu answers, and it answers as the client's
own click prediction asks its slots (vanilla runs `AbstractContainerMenu.clicked` on the
client too, with the same `Slot` subclasses): the menu's slot rules, `can_equip` Parts and
the mods' `menu_slot_rules`, over the client's predicted slots, which include its own
unconfirmed clicks until the server corrects them. The answer is the prediction's, not the
server's: a mod menu's handler-backed slot answers by its declared layout there (a client
holds no handler, and `slot_backing` is server-only), and the server may still refuse what
the client allowed. Slots are numbered as `ContainerClick` numbers them, the crafter's
result slot included. `None` for another player's menu, a stale one, or a menu the
client's prediction does not model.

```rust
pub fn slot_holds(self, host: &dyn Host, slot: usize, stack: &ItemStack) -> Option<u32>;
```

### `slot_kinds`

Side: client.
Slot roles from the client layout and content menu declaration, in menu order.
The length equals `slot_count`. Machine inputs (including fuel and brewing
bottle slots) are `Input`; unknown roles are `Other`. Roles describe neither
server backing nor rules for accepting items. Returns `None` outside
a world, without an open menu, for stale/foreign menus or missing content types.
Game types with no known slot count return `None`; workstations without
classified layouts give all `Other` when their count is known. Creative returns the underlying inventory menu, not tab wrappers:
read the screen type to distinguish them. Stable until the menu changes.
Built per call with one Vec allocation and a table lookup; cache for the menu.

```rust
pub fn slot_kinds(self, host: &dyn ClientHost) -> Option<Vec<MenuSlotKind>>;
```

### `state_id`

Side: both.
The menu's synchronized state id (`AbstractContainerMenu.getStateId`): the server counts
it up with every slot or content sync it sends for the menu, and a client holds the value
of the last `ContainerSetContent` or `ContainerSetSlot` it received for it, so a fresh
snapshot shows even when the stacks look the same. None for a stale, foreign or closed
menu, as for `menu_carried`.

```rust
pub fn state_id(self, host: &dyn Host) -> Option<i32>;
```

### `still_valid`

Side: server.
The authoritative `AbstractContainerMenu.stillValid` result for this menu's player.
Returns `None` for a stale, foreign, removed or unavailable menu. Evaluates the
same rules as the server's menu input handlers, without closing an invalid menu.

```rust
pub fn still_valid(self, host: &dyn Host) -> Option<bool>;
```
