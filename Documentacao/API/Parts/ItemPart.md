# `ItemPart`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Part = comportamento de UM tipo de objeto registrado pelo mod (só os objetos a que o mod ligou a Part). Implemente os métodos que precisar; os outros mantêm o comportamento padrão.

### `apply_enchantments`

NeoForge's `IItemExtension.applyEnchantments`: the enchanting table applies
`enchantments`, the list it chose for the clicked row as (id, level), to `stack`, the
item in its input slot (`EnchantmentMenu.clickMenuButton`). `result` arrives with
vanilla's result: a book becomes an enchanted book with the same count and components,
then each level is added as `ItemStack.enchant` adds it, keeping the higher one.
Replace or change it, and the input slot holds it; `player_enchant_item`, the
`enchanted_item` trigger and `enchant_item` then see it. The levels and lapis paid stay
as without the part. The result goes through the stack boundary: an unknown item,
invalid damage or an oversized count is refused, and so is a count other than the
input's, since the table holds one input; a refused result keeps vanilla's. Only the
`ItemPart`s attached to `stack`'s item are asked, on the server, with a read-only
`Host`. Loot, trades and spawn gear (`EnchantmentHelper.enchantItem`) don't ask. The
contract beyond the method's name and parameters is Sunrise's reading, not checked
against NeoForge's.
Side: server.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn apply_enchantments(&self, host: &dyn Host, event: &mut ApplyEnchantmentsEvent<'_>);
```

### `can_continue_using`

NeoForge's `IItemExtension.canContinueUsing`: does the use of `stack`,
the stack it began with (vanilla's `useItem`), go on now that the used
`hand` holds `held`? `entity` is the user's id, as in
`living_entity_use_item_start`. `can_continue`
arrives with vanilla's answer (`ItemStack.isSameItem(held, stack)`).
`true` goes on with `held` as the use's stack; `false` stops the use
without a release. Asked each tick of a use, where
`LivingEntity.updatingUsingItem` starts and before
`living_entity_use_item_tick`, on the server and on a server's client.
Not asked for an emptied hand, which stops the use, nor for a hotbar
switch, which stops a main-hand use before any item check. Only the
`ItemPart`s attached to `stack`'s item are asked.
Side: both.

```rust
fn can_continue_using(&self, host: &dyn Host, event: &mut CanContinueUsingEvent<'_>);
```

### `can_equip`

NeoForge's `IItemExtension.canEquip`: may `stack` go into the equipment
slot `slot` of the living entity `entity`, of type `kind`
(`minecraft:player`)? `slot` is an `EquipmentSlot` name: `head`,
`chest`, `legs`, `feet`, `mainhand` or `offhand`, and `body` or
`saddle` from a dispenser. `can_equip` arrives holding the data answer,
as `LivingEntity.isEquippableInSlot` and `Equippable.canBeEquippedBy`
read the stack's own `equippable` component (a stack's override
replaces the item's): yes when it names that slot and its
`allowed_entities` is absent or lists the entity type (an empty list
allows none); with no component, removed or never there, yes for
`mainhand` only. Set it either way. Asked where vanilla asks: the
armour slots of a player's inventory menu (`ArmorSlot.mayPlace`, which a
shift-click into one reaches too), a dispenser equipping what stands in
front of it (`EquipmentDispenseItemBehavior`, one entity at a time) and
a mob picking an item up off the ground (`Mob.equipItemIfPossible`). It
decides whether the stack fits the slot, not what the slot holds,
whether the entity may wear one at all (`canUseSlot`) or the dispenser's
own rules for the entity. Only the `ItemPart`s attached to `stack`'s
item are asked, on both sides, as the client's menu predicts the slot.
`host` is read-only and reads live entity and world state directly,
for example `entity.entity().position(host)`. A missing or despawned
target refuses wherever a part is asked; the no-listener data path
performs no conversion or entity lookup. A client without this mod
predicts vanilla here; the server corrects it. Inside a part,
`can_equip` is not asked again on the same thread: a nested
`MenuRef::slot_holds` on an armour slot, or any other equip question
reached through `host`, keeps the stack's data answer, so a part can
read the slot it is asked about without recursing.
Side: both.

```rust
fn can_equip(&self, host: &dyn Host, event: &mut CanEquipEvent<'_>);
```

### `can_fit_inside_container_items`

NeoForge's `IItemExtension.canFitInsideContainerItems`: may `stack` go inside an item
that holds items? `fits` arrives with vanilla's answer
(`Item.canFitInsideContainerItems`): every stack fits except a shulker box. Set it
`true` or `false`. It is asked, on both sides, wherever that rule is:
- a shulker box's slots (`ShulkerBoxSlot.mayPlace`), in its menu and a guest's;
- a bundle (`BundleContents.canItemBeInBundle`): a click that puts the stack in a
  bundle, and the `/item` bundle contents;
- the item slots a mod gives an item (`item_container`) and its bundle slots.

A hopper filling a shulker box doesn't ask: vanilla tests the block there, not this.
A `true` for a shulker box lets shulker boxes nest. That is the mod's choice, and the
NBT readers' depth limit still bounds it. Only the `ItemPart`s attached to `stack`'s
item are asked. It is given the loop `context` of the side that runs the menu or the
insert and takes no `Host`, so answer from the stack and `context` alone, and fast:
a click may ask it for each slot it checks. With no part on the stack's item the cost
is one table lookup, and the stack isn't converted. The contract beyond the method's
name and parameters is Sunrise's reading, not checked against NeoForge's. Diverges
from upstream: new hook.
A client without this mod predicts vanilla here; the server corrects it.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

```rust
fn can_fit_inside_container_items(&self, context: &dyn LoopContext, event: &mut CanFitInsideContainerItemsEvent<'_>);
```

### `can_grindstone_repair`

NeoForge's `IItemExtension.canGrindstoneRepair`: does the grindstone repair `stack` as
it repairs a damageable item? `can_repair` arrives with vanilla's answer, whether the
stack is damageable (`ItemStack.isDamageableItem`); set it `true` or `false`. It is
asked at two places, on both sides (the server's menus and the client's own result):
- `GrindstoneMenu.mergeItems`, for the top stack when both inputs are single stacks of
  the same item. `true` takes the repair branch: one item, the enchantments of both
  merged, then all but the curses removed. Durability is merged only when the result
  has durability, as vanilla checks it again on the copy. `false` takes the other
  branch: two matching stacks of an item that stacks give two, and anything else
  gives nothing.
- The input slots' `mayPlace` (damageable or enchanted): a granted stack can be placed.
  This site is Sunrise's reading.

A single enchanted input is never asked: that branch merges nothing. Only the
`ItemPart`s attached to `stack`'s item are asked. It is given the loop `context` of the
side that runs the menu and takes no `Host`, so answer from the stack and `context`
alone, and fast. With no part on the stack's item the cost is one table lookup, and
the stack isn't converted. The contract beyond the method's name and parameters is
Sunrise's reading, not checked against NeoForge's. Diverges from upstream: new hook.
A client without this mod predicts vanilla here; the server corrects it.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

```rust
fn can_grindstone_repair(&self, context: &dyn LoopContext, event: &mut CanGrindstoneRepairEvent<'_>);
```

### `can_perform_action`

NeoForge's `IItemExtension.canPerformAction`: can `stack` perform the item
ability `ability`, a plain, case-sensitive name such as `shield_block` or
`sword_sweep` (a mod's own abilities also use plain names, such as
`my_mod_chop`; `host.item_abilities()` lists the game's)?
`can_perform` arrives with vanilla's answer for that ability: the item kind's
(shears shear), its tag's (`#minecraft:swords` sweep) or the stack's component
(`blocks_attacks`, a shield's, blocks); set it either way and the stack grants or
loses the ability. `stack` is a borrowed [`ItemStackView`] (call
[`ItemStackView::project`] only when you need components or an owned copy). The
answer depends only on the stack and the ability: the hook is asked from gameplay
and from loot predicates (`neoforge:can_item_perform_ability`) and must give the
same answer in both. So it has no host or level, by design, as NeoForge's has
none; the [`ItemAbilityContext`] lends only the merged tags (`context.tags()`).
Behaviour that depends on the world belongs in the hook for that moment (block
breaking, item use). Loot conditions use the shared item defaults. Asked where
vanilla checks the item for an action: a raised item blocking attacks
(`shield_block`: a granted stack blocks as a bare
`blocks_attacks` component does, a denied one never blocks nor is raised);
shearing a sheep, mooshroom, snow golem, copper golem or bogged, cutting a
mob's, boat's or knot's leads, a dispenser's shears and a bee nest's
honeycombs (`shears_harvest`); carving a pumpkin (`shears_carve`); shearing a
mob's saddle, carpet, harness, body block or wolf armor off
(`shears_remove_armor`); cropping a growing plant's tip (`shears_trim`);
disarming a broken tripwire (`shears_disarm`); a mined block's wear as shears
wear (`shears_dig`); brushing an armadillo (`brush_brush`); priming TNT and
lighting a campfire, candle or candle cake, by hand or from a dispenser
(`firestarter_light`); putting out a campfire (`shovel_douse`); a cast line
staying out and drawn from the hand, and which hand another player's cast rod
shows in (`fishing_rod_cast`); a trident's throw
(`trident_throw`, a trident's own use, so only a denial counts); a charged
grounded hit sweeping (`sword_sweep`); and the spyglass's zoom, overlay, view
and held-to-the-eye pose (`spyglass_scope`, of the item in use). It decides
whether the stack may do the action, not what the action does to the world or the
tool (`block_tool_modification` is the block's side of a tool action; item wear
is its own). Only the `ItemPart`s attached to `stack`'s item are asked, on both
sides, so the client's prediction agrees with the server: answer from the stack
and `ability` alone, and fast. An item with no such part costs one table lookup
and does not project the stack.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

```rust
fn can_perform_action(&self, context: &ItemAbilityContext<'_>, event: &mut CanPerformActionEvent<'_>);
```

### `contained_fluid`

The fluid a stack of a mod's own container item holds, as its
`neoforge:fluid_container` item model draws it
(`FluidUtil.getFirstStackContained`): `fluid` arrives `None` (holds
none); set it to the fluid's key, taken once at registration with
`r.fluid_key`. Asked on the client each time a stack of an item outside
`minecraft:` is drawn through a fluid container model; vanilla's items
keep their own answer and never ask. A fluid with no look in an item
draws the missing texture; a key no fluid is registered under draws the
stack as holding none, and the game logs it once per item.
Answer from the stack alone, and fast.
Side: client.

```rust
fn contained_fluid(&self, host: &dyn ClientHost, event: &mut ContainedFluidEvent<'_>);
```

### `crafting_remainder`

NeoForge's `IItemExtension.getCraftingRemainder(ItemStack)`: what `stack`
leaves when consumed by crafting, furnace fuel or brewing. `remainder` arrives
holding the item's data remainder. Replace it, or set it to `None` to
leave nothing. A part that leaves it alone preserves the data remainder.
Recipe-specific book and banner copies are handled by the recipe.
Asked for each consumption on the authoritative server, with a read-only
`Host`. Oversized counts, unknown items and invalid damage are refused by
the stack boundary, retaining the original data remainder. API stacks
cannot have count zero; use `None` to leave nothing. Native panics follow
the normal Part crash path, attributed to the owning mod and Part.
Side: server.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn crafting_remainder(&self, host: &dyn Host, event: &mut CraftingRemainderEvent<'_>);
```

### `creator_mod_id`

`IItemExtension.getCreatorModId`: the mod that made `stack`, which a
recipe viewer or tooltip names, instead of the mod that registered its
item. `mod_id` arrives as the item id's namespace; set it to another
mod (a universal bucket holding that mod's fluid, a facade of its
block) or `None` for no mod. Asked by `ItemResource::creator_mod_id`,
from client tooltips and viewers as well as the server: answer from
the stack alone. Only the `ItemPart`s attached to `stack`'s item are
asked: an item with none costs one table lookup.
Side: both.

Every part gets `event.mod_id` in order and may add, change or remove mod_id.

```rust
fn creator_mod_id(&self, host: &dyn Host, event: &mut CreatorModIdEvent<'_>);
```

### `damage_item`

`IItemExtension.damageItem`: the wear `stack` is about to take
(`ItemStack.hurtAndBreak`: a tool that mines or hits, armour that takes
a hit, a shield, a rod, an elytra, a tool a dispenser uses, a mob's
armour), after Unbreaking has had its say, as NeoForge passes it.
`entity` is who wears or uses it: the acting player on a player's
paths, the mob, armour stand or dragon wearing it, `None` for a
dispenser's tool. `amount` is the points about to be lost; change it
(0 or less leaves the item whole) or set `canceled` for no wear at
all. Set `break_now` and the item breaks whatever durability it has
left, through the vanilla break (the sound and particles, the stack
emptied, `player_destroy_item` for a player): NeoForge's `onBroken`.
It wins over `canceled`. Not asked when
Unbreaking already saved the item, nor for a creative player's tools
(they take no wear). Only the `ItemPart`s attached to `stack`'s item
hear it: an item with none costs one table lookup, and a game with no
such part none at all. On the paths of a player the player's state is
swapped in, so `host.players().acting_player()` answers them. Once for
each wear, on a server.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn damage_item(&self, host: &mut dyn ServerHost, event: &mut DamageItemEvent<'_>) -> Flow;
```

### `dispense_item`

`DispenserBlock.getDispenseMethod`: choose a behaviour for any item,
including vanilla items, on the authoritative server (not droppers).
The block the dispenser faces is asked first (`dispense_method`), and
its answer keeps this part from being asked. Leave answer None for
vanilla. Otherwise answer `(remainder, event)`:
a remainder of None empties the slot, `Some(stack)` replaces it (the hook
owns consumption: no extra item is removed afterwards). `event` is the
level event the dispenser plays with its smoke: 1000 the click, 1001 the
fail sound (`OptionalDispenseItemBehavior` without success), or 0 for no sound or smoke.
In an open transaction in the dispenser's level, sound and smoke follow the behaviour's
published effects at the outermost commit and are discarded on abort.
The remainder is detached until the dispenser writes its slot. An invalid remainder is
reported without writing or notifying the slot, and no other behaviour runs. To drop one
normally, resolve `host.level(dimension)`, call `level.dispense_default(host, pos, facing, stack)`,
and answer `(remainder, 1000)` on `Ok(remainder)`.
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn dispense_item(&self, host: &mut dyn ServerHost, event: &mut DispenseItemEvent<'_>) -> Option<mod_api::Dispensed>;
```

### `empty_contents`

`IDispensibleContainerItemExtension.emptyContents`: `stack` (a bucket
of a mod fluid, a jar, a canister) is about to be emptied at `pos`, by
`player` (the acting player) who clicked `hit` (the block and face),
or by a dispenser (`player` and `hit` are `None`). Leave
`answer` `None` for vanilla's emptying. Answer `Some(true)` when the
part placed the contents itself through the host: the stack becomes
an empty `minecraft:bucket` (a creative player keeps it), no vanilla
sound plays and the use counts as a success. Answer `Some(false)` for
a failure: nothing is placed, a player keeps the full stack and a
dispenser drops it, as vanilla's does when emptying fails. Asked for
a player once `bucket_empty` let the pour go on, and for a dispenser
before its own placement; an item with this part reaches the
dispenser's bucket behaviour even when it is no bucket of a mod
fluid, and a `dispense_item` answer still comes first. A server's
client does not predict the pour of an item with this part. The part
is asked in a transaction with the game's apply: a part that changes
the player's hand or the dispenser's slots while answering
`Some(true)` is refused and its journaled writes are undone, as a failed
use (the player keeps the stack, the dispenser fails). A player's
successful pour counts for the `placed_block` criterion. Only the
`ItemPart`s attached to `stack`'s item are asked. Server-side.
Side: server.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn empty_contents(&self, host: &mut dyn ServerHost, event: &mut EmptyContentsEvent<'_>) -> Option<bool>;
```

### `held_item_tint`

Tint one third-person held-item submission in the world, for a player, mob or armor
stand. `entity_id` is the holder's current client-level entity id, `hand` is the
logical main or off hand (independent of the dominant arm), `stack` is the rendered
stack, and `partial_tick` is the frame's tick fraction.

Only Parts attached to the stack's item are asked, once per submitted nonempty stack.
Each Part gets the original draw inputs; only its return value is used.
The first `Some(0xRRGGBB)` multiplies the resolved model's RGB before lighting,
including special models such as a shield's base and patterns. The high byte is ignored;
alpha, foil, outline color and pose are unchanged. `None` leaves the answer to the
next Part, then to the model's own colors. First-person hands, GUI previews, worn
equipment, item frames and dropped items are not asked. Client-side.
Side: client.

Return `Some` to set `tint`; the first part returning `Some` wins.

```rust
fn held_item_tint(&self, host: &dyn ClientHost, event: &mut HeldItemTintEvent<'_>) -> Option<u32>;
```

### `highlight_tip`

NeoForge's `IItemExtension.getHighlightTip`: the name drawn above the
hotbar when `stack` is selected. `name` arrives with what
`Hud.extractSelectedItemName` draws (the hover name in its rarity
colour, italic when the stack has a `custom_name`); the text the part
leaves is drawn in its place, centred at the same height and fade, cut
at the screen edge as a long custom name is. Asked once each client
tick while the name shows. The display timer still restarts only when
the selected item or its hover name changes, so a tip that changes
every tick doesn't keep the name up. Only the `ItemPart`s attached to
`stack`'s item are asked. Client-side.
Side: client.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn highlight_tip(&self, host: &dyn ClientHost, event: &mut HighlightTipEvent<'_>);
```

### `hurt_enemy`

A player's hit landed on the mob `entity` of type `kind`
(`minecraft:zombie`), holding `stack`: where `Item.hurtEnemy` is called,
before the post-attack enchantments and the weapon's wear. It only
hears. Another player as the target is not told. Server-side, for
every player of the world (the helpers read the acting one).
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: server.

```rust
fn hurt_enemy(&self, host: &mut dyn ServerHost, event: &mut HurtEnemyEvent<'_>);
```

### `inventory_tick`

A server tick of the stack a player carries in `slot`, where `Inventory.tick`
calls `Item.inventoryTick`. `slot` uses the saved inventory numbers (0 to 35;
armor 100 feet to 103 head; -106 off hand), and `selected` marks the held slot.
`place` addresses that live slot: `ItemPlace::with_stack` lends its current
stack, `ItemPlace::edit` edits its components within a transaction, and the
ordinary slot operations can empty it. Later reads see earlier writes, but
only Parts of the original `item` are called for this tick. Server-side,
including player ticks while the world is frozen.
Side: server.

```rust
fn inventory_tick(&self, host: &mut dyn ServerHost, event: &mut InventoryTickEvent<'_>);
```

### `is_combine_repairable`

NeoForge's `IItemExtension.isCombineRepairable`: may two of `stack`'s item be combined
in a crafting grid to repair it (`RepairItemRecipe.canCombine`)? `repairable` arrives
with vanilla's answer, whether the stack has durability (`minecraft:max_damage` and
`minecraft:damage`); set it `true` or `false`. It is asked for each of the two stacks,
once they are found to be single stacks of the same item, and both must answer `true`.
A `true` for a stack with no durability (a maximum damage of 0) is refused with a
warning, and vanilla's `false` is kept, because the result needs a positive maximum.
The anvil's combining of two of the same item keeps vanilla's test and doesn't ask.
It is asked on both sides, wherever the grid's result is matched: a crafting table, the
inventory grid, a crafter and the client's own result. Only the `ItemPart`s attached to
`stack`'s item are asked. It is given the loop `context` of the side that runs the
match and takes no `Host`, so answer from the stack and `context` alone, and fast: a
match may ask it many times. With no part on the stack's item the cost is one table
lookup, and the stack isn't converted. The contract beyond the method's name and
parameters is Sunrise's reading, not checked against NeoForge's. Diverges from
upstream: new hook.
A client without this mod predicts vanilla here; the server corrects it.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

```rust
fn is_combine_repairable(&self, context: &dyn LoopContext, event: &mut IsCombineRepairableEvent<'_>);
```

### `is_not_replaceable_by_pick_action`

NeoForge's `IItemExtension.isNotReplaceableByPickAction`: must a pick (the pick-block
key) leave `stack`, in hotbar `slot` (0 to 8), where it is? `player` is the player
picking. `not_replaceable` arrives with vanilla's answer, whether the stack is
enchanted; set it `true` to keep the stack in place or `false` to let the pick swap it
out. Asked in `Inventory.getSuitableHotbarSlot`'s second pass, when a pick moves an item
into the hotbar and no hotbar slot is empty: from the selected slot on, for each hotbar
stack, until one answers `false`, which is the slot the pick uses; when all answer
`true`, the selected slot is used. A pick that selects a matching hotbar stack, or
finds an empty slot, doesn't ask, nor one `player_pick_item` cancelled. Only the
`ItemPart`s attached to `stack`'s item are asked, on the server (the host's own player
and its guests), with a read-only `Host`. The contract beyond the method's name and
parameters is Sunrise's reading, not checked against NeoForge's.
Side: server.

```rust
fn is_not_replaceable_by_pick_action(&self, host: &dyn Host, event: &mut IsNotReplaceableByPickActionEvent<'_>);
```

### `is_piglin_currency`

NeoForge's `IItemExtension.isPiglinCurrency`: is `stack` barter currency to a piglin
(`PiglinAi.isBarterCurrency`)? `currency` arrives with vanilla's answer, whether the
stack is a `minecraft:gold_ingot`; set it `true` to make the stack currency, `false` to
refuse it (a gold ingot included), or leave it to keep vanilla's answer. Asked where
vanilla asks: whether a piglin wants a stack on the ground (currency is wanted whenever
its off hand holds no `#minecraft:piglin_loved` item, with no inventory-space check);
whether an adult piglin that isn't admiring takes the stack from a player's hand, on the
server and in the client's prediction of that click; and when a piglin stops holding the
item it admired, where an adult barters currency (`minecraft:gameplay/piglin_bartering`,
thrown toward the nearest player) after admiring it, loses it when hit, and equips or
keeps anything else. A currency stack picked up from the ground is admired, and so
bartered, only when it is also in `#minecraft:piglin_loved`, as vanilla admires loved
items only; otherwise the piglin equips or keeps it. Only the `ItemPart`s attached to
`stack`'s item are asked, on both sides, so register the part on both for the client's
prediction to agree with the server: answer from the stack alone, and fast. An item with
no such part costs one table lookup. The contract beyond the method's name and
parameters is Sunrise's reading, not checked against NeoForge's.
Side: both.

```rust
fn is_piglin_currency(&self, host: &dyn Host, event: &mut IsPiglinCurrencyEvent<'_>);
```

### `is_primary_item_for`

NeoForge's `IItemExtension.isPrimaryItemFor`: is `stack`'s item primary
for `enchantment` (an id such as `minecraft:sharpness`), so enchantment
selection may offer it? Selection chooses the enchanting table's offers
and clues, loot `enchant_with_levels`, trades and spawn gear.
`primary` arrives true for a plain book; otherwise it is the resolved
`supports_enchantment` answer and membership in `primary_items` when that
set is present. Set it true to offer the pair or false to withhold it,
including for a plain book.

The answer is per item and enchantment: each item's parts are asked once
per registered enchantment after the world's tags and support answers are installed,
with `stack` the item's default stack, and the engines read the answers
stored on that side's enchantment registry until its next install or its
world closes. This is an
install-time snapshot, not a query of the held stack's components.
Only the `ItemPart`s attached to `stack`'s item are asked, on the logical
server with a read-only `Host`. The snapshot limit is Sunrise's contract;
a component-dependent answer is not supported by this hook or its
`supports_enchantment` pair.
Side: server.

```rust
fn is_primary_item_for(&self, host: &dyn Host, event: &mut IsPrimaryItemForEvent<'_>);
```

### `item_bar`

The small bar `GuiGraphicsExtractor.itemDecorations` draws under an
item, wherever the game shows one: `bar` arrives holding vanilla's value
(the damage bar, or a bundle's fullness already applied) and may be
replaced (signed pixel width and RGB colour) or set to `None` to hide it.
Vanilla's bar is 13 pixels wide when full; the foreground endpoint uses
wrapping integer addition, as in `GuiGraphicsExtractor.itemBar`.
Asked each frame a stack is drawn. Client-side.
Side: client.

```rust
fn item_bar(&self, host: &dyn ClientHost, event: &mut ItemBarEvent<'_>);
```

### `item_decorations`

Append an item's custom decorations after its default bar, cooldown and count.
`draw` lends a [`GuiCanvas`](crate::GuiCanvas), not a full drawing context. The icon's
top-left `(x, y)` is in the caller's local GUI pixels, outside the model-only squeeze.
Inventory, hotbar and tooltip draws lend an identity pose. Appended draws belong to
the enclosing group; use `draw.scope` to make just your decoration draws all-or-nothing.
`draw.item_decorations` on this canvas or its children paints only the standard suffix,
including the `item_bar` override. It does not invoke item decorators again.
Use ordinary HUD or screen hooks for widgets, scenes, focus and narration.
The NeoForge counterpart is `IItemDecorator.render`; registration through
`RegisterItemDecorationsEvent` is a separate moment.
Side: client.

```rust
fn item_decorations(&self, host: &dyn ClientHost, event: &mut ItemDecorationsEvent<'_>);
```

### `item_destroyed`

`IItemExtension.onDestroyed` (vanilla `ItemStack.onDestroyed`): a dropped item entity
holding `stack` has reached zero health from `damage_type` (fire, lava, cactus, explosion,
`/damage`, or block-contact damage) and is about to be discarded.

Runs on the server inside a transaction, before built-in container components are cleared
and before the entity is removed (`stack` and `item.with_stack(host, ...)` both still carry the
original intact stack, matching vanilla `ItemEntity.hurtServer` -> `ItemStack.onDestroyed`
-> `discard()`). `drops` arrives holding any vanilla container contents that will spill
from `stack` (`minecraft:bundle_contents` or `minecraft:container`); push or edit stacks in
`drops` to spawn them at the entity's position (`ItemUtils.onContainerDestroyed`) when the
entity is discarded. Each part's drop list is validated before continuing (an invalid stack
rolls that part's edit back), and a panic or a refused commit rolls back the transaction's
host writes and keeps the vanilla drop baseline while still discarding the destroyed item
entity.
Only the `ItemPart`s attached to `stack`'s item hear it: an item with none costs one
table lookup, and a game with no such part none at all.
Side: server.

Every part gets `event.drops` in order and may add, change or remove drops.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn item_destroyed(&self, host: &mut dyn ServerHost, event: &mut ItemDestroyedEvent<'_, '_>);
```

### `item_interact_mob`

`ItemStack.interactLivingEntity`: after ordinary entity interactions
pass, for an alive native Mob and a nonempty stack in `hand`.
Both logical sides answer independently. A consuming client result
ends the hand loop; only Success swings there. SuccessServer and
Consume consume without a client swing; Fail, Pass and TryWithEmptyHand
fall through. A server-only answer leaves client off-hand prediction
unchanged. ClientHost permits reads and local effects, not authoritative
writes. Armor stands, other players and dragon parts are not covered.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Some` to set `result`; the first part returning `Some` wins.

```rust
fn item_interact_mob(&self, host: HostSide, event: &mut ItemInteractMobEvent<'_>) -> Option<mod_api::InteractionResult>;
```

### `item_name`

Vanilla's `Item.getName(ItemStack)`: the name of `stack` from its
components, so one mod item has many names (a data model named after
the mob in it, a filled container after its contents). `name` arrives
as `None`, which keeps the default: the stack's `minecraft:item_name`
component, else the item's translated name. Set it to `Some(text)` to
name the stack; a translatable `Text` (`Text::translate`) renders in
each viewer's own language. It replaces the default rather than
filling in for a missing `item_name`, as the vanilla items that
override `getName` do. A `minecraft:custom_name`, or a written book's
title, still wins over it (`ItemStack.getHoverName`), and the part
isn't asked then.

Read wherever the game names a stack, once per naming: tooltips, the
selected item's name above the hotbar, command feedback such as
`/give`'s, the anvil's rename box and its comparison on both sides,
stats, the recipe book's and the creative inventory's search, recipe
screens and `Host::hover_name`. It is given the loop `context` of the
side naming the stack and takes no `Host`, so it can't name a stack
again: answer from the stack and `context` alone, and fast. Only the
`ItemPart`s attached to `stack`'s item are asked, and the last to set
`name` wins; an item with none costs one table lookup and the stack
isn't converted.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

Every part gets `event.name` in order and may add, change or remove name.

```rust
fn item_name(&self, context: &dyn LoopContext, event: &mut ItemNameEvent<'_>);
```

### `item_stacked_on_other`

NeoForge's `ItemStackedOnOtherEvent` and vanilla's `Item.overrideStackedOnOther` /
`Item.overrideOtherStackedOnMe`, fired inside a resolved pickup click (a direct left/right
`Pickup` when no drag is active, or a one-slot left/right `QuickCraft` drag release; never
on multi-slot or middle-button drags, active-drag resets, or creative catalogue slots).
`click` lends the cursor and the clicked slot for this call: read them with `carried` and
`clicked`, change them with `set_carried`, `set_clicked` and `take_clicked`. Reads see
what earlier phases and this call changed.

The phases run in vanilla `AbstractContainerMenu.tryItemClickBehaviourOverride` order:
1. Global `Hooks::item_stacked_on_other` listeners (`click.direction == Event`),
   authoritative server side only.
2. The carried stack's `ItemPart::item_stacked_on_other` (`CarriedOnOther`), both sides
   (server clicks, client prediction, and creative inventory-tab/hotbar pickups).
3. Vanilla's carried override (`BundleItem.overrideStackedOnOther`) on the stacks as the
   earlier phases left them (skipping step 4 when it takes the click).
4. The clicked stack's `ItemPart::item_stacked_on_other` (`OtherStackedOnMe`), both sides.
5. Vanilla's clicked override (`BundleItem.overrideOtherStackedOnMe`), then plain pickup.

Global listeners: `canceled` skips both item overrides and vanilla's bundle overrides.
A cancelled click with `click.handled` (the start value, as in NeoForge) is done with
the edits made; one without runs plain pickup. Edits on any other answer, a take, or a
write to a result slot or a filled brewing potion slot refuse the click.

`ItemPart` overrides answer as vanilla's `boolean` does: `Flow::Cancel` stops the click
(nothing later runs), `Flow::Continue` goes on to the later phases and plain pickup, which
see the edits made. `click.handled` is read only from global listeners.

The edits are applied to the menu in the order they were made once every phase has
answered. `set_clicked` writes the slot directly (`Slot.set`, without the slot's take
side effects), and `take_clicked` takes through `Slot.safeTake`, running furnace
experience, `recipes_used`, crafting remainders and take hooks for each take in turn.

The click is refused, and every write rolled back, for:
- an invalid stack, or a slot rule that refuses an edit;
- a write through `Host` to what the click read;
- a panic.

On the server, this includes the mount's saddle, body equipment and chest slots as well as
the player's inventory and cursor. An enclosing abort restores them together; the mount menu
is reconciled from settled storage. During client prediction, server reconciliation remains
authoritative.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn item_stacked_on_other(&self, host: HostSide, event: &mut ItemStackedOnOtherEvent<'_, '_>) -> Flow;
```

### `makes_piglins_neutral`

NeoForge's `IItemExtension.makesPiglinsNeutral`: does `stack`, worn by `wearer`, keep
calm piglins from targeting it, as gold armour does (`PiglinAi.isWearingSafeArmor`)?
`neutral` arrives with vanilla's answer, whether the stack is in
`#minecraft:piglin_safe_armor`; set it `true` to make the piece count as gold, `false`
to make it not count though the tag lists it, or leave it to keep the tag's answer. Asked
for each stack in a player's armour slots, in the order feet, legs, chest, head, until one
counts. A player wearing a piece that counts is not the target a calm piglin picks
(`NEAREST_TARGETABLE_PLAYER_NOT_WEARING_GOLD`); an angry piglin attacks anyway. Only the
`ItemPart`s attached to `stack`'s item are asked. It is asked whenever the server builds
a player's view for the mobs, several times a tick, so the answer must be a pure, fast
function of `stack` and `wearer`. An item with no such part costs one table lookup.
Server-side. The contract beyond the method's name and parameters is Sunrise's reading,
not checked against NeoForge's.
Side: server.

```rust
fn makes_piglins_neutral(&self, host: &dyn Host, event: &mut MakesPiglinsNeutralEvent<'_>);
```

### `must_survive`

`BlockItem.mustSurvive`: whether placing this item must pass the block's
`can_survive` predicate in the final `BlockItem.canPlace` check. Asked
on both sides after placement state selection, with a read-only level
host. Standing/wall items select candidates using unconditional survival
checks and their own placement-state override; this hook does not skip them.
`Some(false)` skips survival only, not replaceability, bounds or entity
obstruction. `Some(true)` requires survival. `None` keeps vanilla's
requirement (false for scaffolding, true for other block items).
Dispatch is by `item` id; this event has no held-stack components.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn must_survive(&self, level: LevelSide, event: &mut MustSurviveEvent<'_>) -> Option<bool>;
```

### `on_block_placed_by`

`BlockItemExtension.onBlockPlacedBy`: the selected block has been placed,
its final block state and the original item's block-entity data applied, and
`Block.setPlacedBy` completed (including companion blocks). Runs once,
at the primary position, before the item's placement sound, game event,
placement trigger and stack consumption. `state` is the live block state
after the callback, which can have changed the block or run its own effects.
`stack` is the pre-shrink stack; `placer` is the placing player, or None
for a dispenser. `level` is the level the block was placed in. `face` and `click` are the placement context's clicked
face and world-space hit point. Failed, refused and canceled placements
never notify, nor do successful writes that leave a different block at the
primary position. Only Parts attached to the original item hear this server notice.
Side: server.

```rust
fn on_block_placed_by(&self, host: &mut dyn ServerHost, event: &mut OnBlockPlacedByEvent<'_>);
```

### `on_dropped_by_player`

`IItemExtension.onDroppedByPlayer`: `player` (the acting player's
handle) pressed the drop key on `stack`, the whole selected stack
before anything leaves it; `all` is true when the whole stack goes,
false for one item (`ServerPlayer.drop(boolean)`). Set `canceled` and
the stack stays in the slot: nothing is taken out, no item entity is
made, no drop statistic is awarded and `item_toss` does not fire; a
server's player is sent the slot back, undoing their predicted drop.
Not asked for a menu's throw, nor for a spectator (who drops nothing).
Only the `ItemPart`s attached to `stack`'s item are asked: an item
with none costs one table lookup. Server-side, with a read-only `Host`.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn on_dropped_by_player(&self, host: &dyn Host, event: &mut OnDroppedByPlayerEvent<'_>) -> Flow;
```

### `on_entity_item_update`

`IItemExtension.onEntityItemUpdate`: each tick of a dropped item
entity, before the entity's own tick (`ItemEntity.tick`:
its fluids, movement, pickup delay, merging and lifetime), and after
`entity_tick_pre`. `event.subject` is an
[`ItemEntityServerScope`](mod_api::ItemEntityServerScope): `with_view`
lends a live [`ItemEntitySubjectView`](mod_api::ItemEntitySubjectView)
for the dropped item's handle, position, velocity, stack, pickup delay,
age, target, owner and checked writes, and `host()` borrows
`&mut dyn ServerHost` sequentially for attachments and world operations.
Return [`Flow::Cancel`](mod_api::Flow::Cancel) to skip that tick's vanilla
work, as NeoForge's `true` return does. The item skips movement and its
own merge pass, but another item can still merge into it.
`entity_tick_post` still hears it.
Only the `ItemPart`s attached to the item ID held at dispatch entry hear it.
Read the live stack via `event.subject.with_view` and `view.with_stack`;
component conversion is deferred until that stack view is projected.
Server-side, for every dropped item that ticks.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn on_entity_item_update(&self, event: &mut OnEntityItemUpdateEvent<'_>) -> Flow;
```

### `on_entity_swing`

`IItemExtension.onEntitySwing`: the player in place (`entity`, its
`Entity.getId` when known) is about to swing `stack` in `hand`:
where `LivingEntity.swing` starts, for an attack, a use or a swing the
server asked for. Set `canceled` and no swing starts: no animation and
no swing packet. Only the `ItemPart`s attached to `stack`'s item are
asked. Both sides, as vanilla's: answer the same on both, and change
the world only where this `Game` runs the world, not on a server's
client.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn on_entity_swing(&self, host: HostSide, event: &mut OnEntitySwingEvent<'_>) -> Flow;
```

### `on_item_use_first`

`IItemExtension.onItemUseFirst`: the held item's first say on a
click on a block, on both logical sides, after
`use_item_on_block` (`ItemBeforeBlock`) let it through and before the
block's own `useItemOn`. `None` defers; `Pass` goes on to the block.
Any other result skips the block and the item's `useOn`. Only
`Success` swings on the client. A client answer changes prediction,
not the authoritative request; its host allows reads and local effects.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn on_item_use_first(&self, host: HostSide, event: &mut OnItemUseFirstEvent<'_>) -> Option<mod_api::InteractionResult>;
```

### `on_left_click_entity`

`IItemExtension.onLeftClickEntity`: `player` (the acting player's
UUID), holding `stack` in the main hand, is about to attack the entity
`entity` (`Entity.getId`) of type `kind` (`minecraft:cow`,
`minecraft:player`, `minecraft:item_frame`): where `Player.attack`
starts, once the global `attack_entity` let the blow through and
before any damage, knockback, enchantment effect, `hurt_enemy` or the
weapon's wear. Set `canceled` and the attack ends there: the target
is not hurt, `hurt_enemy` does not fire and the stack takes no wear.
Only the `ItemPart`s attached to `stack`'s item are asked. Server-side,
for every player of the world (the helpers read the acting one).
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later parts are skipped.

```rust
fn on_left_click_entity(&self, host: &mut dyn ServerHost, event: &mut OnLeftClickEntityEvent<'_>) -> Flow;
```

### `on_stop_using`

NeoForge's `IItemExtension.onStopUsing`: the use of `stack` by
`entity` (a player's id or a mob's) in `hand` is over, with `time_left`
ticks of it left (0 for a finished use). Where
`LivingEntity.stopUsingItem` runs, once, after the use is cleared: a
listener that releases again finds no use. It comes after
`release_using`, `living_entity_use_item_finish` and the item's own
release, whatever stopped the use: a release (even one
`living_entity_use_item_stop` canceled), a finish, a hand that
changed item, a brush, a mob's release, and the server's other stops
(a hotbar switch, swapped hands, a disabled shield, spectator mode,
a dimension trip). An emptied hand is a used-up stack and isn't a
stop. On a server's client it comes where the client ends its use
(a finish, a release, a hand that changed item), not where the
synced flags clear it: the server heard that stop. Both sides, as
`release_using`: change the world only where this `Game` runs the
world, not on a server's client. Only the `ItemPart`s attached to
`stack`'s item are told.
Side: both.

```rust
fn on_stop_using(&self, host: HostSide, event: &mut OnStopUsingEvent<'_>);
```

### `on_use_tick`

`Item.onUseTick` of `stack`, used by `entity` with `remaining` ticks
left, always above 0: what a mod's own item does each tick it is used
(cook, charge, drain). It comes where `ItemStack.onUseTick` calls the
item, once `living_entity_use_item_tick` let the use go on:
after a consumable's crumbs, for consumables, shields and mods' items
(vanilla's other items do their own, and a kinetic weapon has none on
the server). Both sides, as `living_entity_use_item_tick`:
change the world only where this `Game` runs the world, not on a
server's client. Runs every tick of every use: check the item first.
Side: both.

```rust
fn on_use_tick(&self, host: HostSide, event: &mut OnUseTickEvent<'_>);
```

### `placement_context`

`BlockItem.updatePlacementContext`: replace `context` before selecting
the block's placement state, on both sides with a read-only level host.
`Some(Some(context))` rewrites the target and click, `Some(None)` refuses
placement, and `None` keeps the item's vanilla rewrite (including
scaffolding's column walk). The placing item cannot be changed.
The actual pre-use `stack` supplies the item key and components. `context.source`
distinguishes a player placement
(`PlacementSource::Player { yaw, pitch, sneaking, rotation }`) from a directional
non-player placement (`PlacementSource::Directional { direction }`):
the effective placement rules, which a rewrite can change independently of `placer`.
`rotation` overrides `getRotation` alone, for a fake player whose placement rotation
differs from its yaw (`PlaneDirectionalPlaceContext.getRotation`); the horizontal and
nearest-looking directions still come from `yaw` and `pitch`.
`placer` supplies the actual player's handle and eyes on this side, or is absent for a
dispenser. A player's original destination may be occupied: a part can
redirect the placement even when vanilla would refuse it there. A
dispenser still needs a replaceable front cell before asking the part.
With no answer, vanilla checks the original destination before its own
rewrite. A part's rewritten destination must be loaded, in bounds, and
replaceable with the supplied context. Non-finite click or player view
values, or a non-finite `rotation` override, are refused. A rewritten directional
context's `replace_clicked` is
read from the block at `hit_pos`, not from the answer, and a directional
question vanilla throws on (`PlacementStateError::NoVerticalLook` or
`ReplacingClickedCycle`) refuses the placement. Survival and obstruction
still apply at the final position.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn placement_context(&self, level: LevelSide, event: &mut PlacementContextEvent<'_>) -> Option<Option<mod_api::PlacementContext>>;
```

### `release_using`

`Item.releaseUsing` of `stack`: `entity` let it go with `time_left`
ticks of its `use_duration` left, so it was held for
`duration - time_left` (a bow-like item shoots by that charge). Set
`used` as vanilla's return, and the stack's use cooldown starts
(`ItemStack.releaseUsing`). After the vanilla item's own release, once
`living_entity_use_item_stop` let it through. Both sides, as
vanilla's: change the world only where this `Game` runs the world,
not on a server's client. Vanilla's, with no NeoForge counterpart
(`LivingEntityUseItemEvent.Stop` is `living_entity_use_item_stop`);
`on_stop_using` hears every stop, this one included.
Side: both.

```rust
fn release_using(&self, host: HostSide, event: &mut ReleaseUsingEvent<'_>);
```

### `should_cause_block_break_reset`

NeoForge's `IItemExtension.shouldCauseBlockBreakReset`: does a break
restart because the main hand changed? `stack` is the stack the break
began with (vanilla's `destroyingItem`), `held` the main hand now
(`None` for an empty hand). `reset` arrives with vanilla's answer: not
`ItemStack.isSameItemSameComponents(held, stack)` (count left out,
damage compared). `false` keeps the break and its progress going; `true`
aborts it and starts it again from 0. A `true` for an unchanged stack
restarts the break every tick, so it never finishes. Asked on each
`continueDestroyBlock` and `startDestroyBlock` of the block the break
targets, on the local player's client (single player and a server's
client alike). Only the `ItemPart`s attached to `stack`'s item are
asked. Client-side.
Side: client.

```rust
fn should_cause_block_break_reset(&self, host: &dyn ClientHost, event: &mut ShouldCauseBlockBreakResetEvent<'_>);
```

### `should_cause_reequip_animation`

NeoForge's `IItemExtension.shouldCauseReequipAnimation`: does the
first-person hand lower and raise again to show `stack`, the stack the
hand holds now? `old` is the stack the hand shows (`None` for an empty
hand), `slot_changed` whether `stack` came from another slot (always
false for the off hand). `reequip` arrives with vanilla's answer
(`!FirstPersonHandsAndItems.shouldInstantlyReplaceVisibleItem`: the
same stack changed in place, or an equal one but for its damage, is
shown at once). `true` lowers the hand and raises it with `stack`;
`false` shows `stack` at once. Asked each client tick, for each hand,
while the shown stack differs from the held one by slot or by value;
an unchanged hand and an empty hand aren't asked. Only the `ItemPart`s
attached to `stack`'s item are asked. Client-side.
Side: client.

```rust
fn should_cause_reequip_animation(&self, host: &dyn ClientHost, event: &mut ShouldCauseReequipAnimationEvent<'_>);
```

### `supports_enchantment`

NeoForge's `IItemExtension.supportsEnchantment`: may this item's stack
receive `enchantment` (an id such as `minecraft:sharpness`)? The first
`Some(bool)` replaces support; `None` tries the next part and then
keeps the caller's vanilla rule. Anvils accept enchanted books; `/enchant`
and compatibility-filtered loot use `supported_items`. Creative anvil use
still bypasses support, and enchantment conflicts remain separate.
Both anvil calculations, `/enchant` and compatibility-filtered
`enchant_randomly` read the answer. The default for `is_primary_item_for`
reads it before testing the enchantment's `primary_items`.

The answer is per item and enchantment: each item's parts are asked once
per registered enchantment after the current tags are installed (server
world open or `/reload`, or client tag packets), with `stack` the item's
default stack. The engines read the answers stored on that side's enchantment
registry until the next install or world close. This is an
install-time snapshot, not a query of the held stack's components.
Only the `ItemPart`s attached to `stack`'s item are asked, on both sides
with a read-only `Host`. The snapshot limit is Sunrise's contract;
a component-dependent answer is not supported by this hook or its
`is_primary_item_for` pair.
Side: both.

Return `Some` to set `answer`; the first part returning `Some` wins.

```rust
fn supports_enchantment(&self, host: &dyn Host, event: &mut SupportsEnchantmentEvent<'_>) -> Option<bool>;
```

### `tooltip`

`Item.appendHoverText`: an item's own lines in its tooltip, after its
name and before its components' (enchantments, lore, attributes). Add
lines to `lines`, which arrives empty, each with a colour as `rgba` packs
it (`u32::MAX` keeps the text's own); `Text::legacy` reads `§` codes.
`context` is the same [`TooltipAppendContext`] passed to component appenders:
player, advanced/creative/nested flags and vanilla `Item.TooltipContext.tickRate()`
(the client level's rate, or 20 without a level).
The stack has its components (`stack.data()`). Asked when lines are built for
display or `ItemResource::tooltip`, except during reentrant line queries, when
the stack hides its tooltip or for a crossbow's loaded projectile. NeoForge's
`ItemTooltipEvent` is the corresponding line-building event; this scoped hook adds
attached parts' lines before component lines are assembled.
Afterwards [`Hooks::item_tooltip`]
sees the finished list, including these parts' lines.
Side: client.

Every part gets `event.lines` in order and may add, change or remove lines.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn tooltip(&self, host: &dyn ClientHost, event: &mut TooltipEvent<'_, '_>);
```

### `tooltip_image`

Optional tooltip component data for this item stack (`Item.getTooltipImage`).
Answer `Some(TooltipComponent::custom(data))` (or `Some(TooltipComponent::bundle(stack))`)
to insert a component after the item's name line before
`render_tooltip_gather_components` runs. Register a client factory for custom data types
in `register_client_tooltip_component_factories`. Answer `None` to leave the vanilla
tooltip component unchanged. A callback or retained payload destructor panic
disables only this item-part registration for this hook. Client-side.
Side: client.

Return `Some` to set `component`; the first part returning `Some` wins.

```rust
fn tooltip_image(&self, host: &dyn ClientHost, event: &mut TooltipImageEvent<'_>) -> Option<mod_api::TooltipComponent>;
```

### `use_animation`

`Item.getUseAnimation` of `stack`: the animation the renderer draws while the stack is in
use, which `ItemStack::use_animation` also reads. `animation` arrives with the item's
vanilla answer; the item's Part may change it. A `Spear` override on an item without
kinetic data is refused as `None`. Asked on the client when each render consumer
updates, and on either side when a mod reads `ItemStack::use_animation`, with `host`
read-only: answer from the stack alone, the same on both sides. From inside this
callback, a read of `ItemStack::use_animation` for any stack of the same item (a copy
with another count or components included) does not ask its Part again: it gets the
item's own answer. Another item's read asks that item's Parts.
Contract version 3: version 2 asked no Part again for any read from inside the callback;
version 1 was asked on the client only, with a `ClientHost`.
Side: both.

```rust
fn use_animation(&self, host: &dyn Host, event: &mut UseAnimationEvent<'_>);
```

### `use_duration`

`Item.getUseDuration` of `stack`, in ticks: `duration` arrives with
vanilla's (a consumable's time, 72000 for a shield, a spear, a bow,
0 for an item with no use over time). A mod's own item with no
`consumable`, `blocks_attacks` or kinetic weapon that answers above 0 is
used over time on a right click, as an `Item.use` that calls
`startUsingItem`, until it is let go or the time runs out
(`living_entity_use_item_finish`). A consumable's time changes too,
potions and the other vanilla items keep their own.
Asked when a use starts, each tick a mod's item is in use, and each
frame the hand draws one in use, on both sides. It has no user, as
it is asked so often: answer from the stack alone.
Side: both.

```rust
fn use_duration(&self, host: &dyn Host, event: &mut UseDurationEvent<'_>);
```

### `use_item`

A player uses `stack` (right click) with `self.hand`: in the air, or
on a block once `native_use_on` let it through, where `Item.use`
starts. Runs on both logical sides after the global right-click event.
Return an interaction result: Success swings on the client, SuccessServer
swings on the server, Consume handles without swinging. Fail skips this
item's use without swinging, then the off hand may be tried.
None lets later Parts answer; if none answers, the item's own use runs.
Some(Pass) skips later Parts and continues to the item's own use.
TryWithEmptyHand is block-phase-only and is treated as Pass here.
Cooldown items are skipped.
A server-only answer does not stop the client's off-hand prediction.
ClientHost permits reads and local effects, not authoritative writes.
`hand` is the interaction hand of THIS click, including an instantaneous
air use. Unlike this field, `living_used_item_hand` answers only during
active item use. This is `PlayerInteractEvent.RightClickItem.getHand`.
`player` is the clicking player's UUID and `player_entity_id` that
player's entity id on this logical side: the acting player's on a server
(a guest's own, never the host's), this client's own player on a client.
They name who clicked from the event alone, unlike `players().acting_player()`,
which only answers while the host has set the acting player.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Some` to set `result`; the first part returning `Some` wins.

```rust
fn use_item(&self, host: HostSide, event: &mut UseItemEvent<'_>) -> Option<InteractionResult>;
```

### `use_on`

A player uses `stack` (right click) with `self.hand` on the block at
`pos`, `face` the face clicked (`[0, 1, 0]` is the top), once the
block itself let the click through (a chest still opens): where
`ItemStack.useOn` starts. Both logical sides answer independently:
a consuming client result ends the hand loop; only Success swings
there. SuccessServer and Consume consume without a client swing.
Fail ends the block path; Pass and TryWithEmptyHand fall through.
A server-only answer does not stop the client's off-hand prediction.
ClientHost permits reads and local effects, not authoritative writes.
Cooldown items are skipped. `hand` and `hit` describe this click;
`player` and `player_entity_id` identify its player on this side.

Client prediction cannot invoke server services:
```compile_fail
use mod_api::{ClientHost, prelude::*};
fn predict(host: &mut dyn ClientHost) {
    host.commands().run_command("say not a client prediction");
}
```
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Some` to set `result`; the first part returning `Some` wins.

```rust
fn use_on(&self, host: HostSide, event: &mut UseOnEvent<'_>) -> Option<InteractionResult>;
```

### `xp_repair_ratio`

`IItemExtension.getXpRepairRatio`: the durability points Mending
restores to `stack` per point of experience, where
`ExperienceOrb.repairPlayerItems` repairs the damaged Mending item it
picked, once per item it repairs. `experience` is the points being
spent (never 0) and `player` the player they go to. `ratio` arrives
holding vanilla's: the stack's `minecraft:repair_with_xp` repair
divided by `experience`, 2.0 for vanilla Mending. The repair becomes
`floor(experience × ratio)`, capped at the stack's damage; a ratio left
as it arrived keeps vanilla's repair exactly. A ratio that isn't finite
is refused and vanilla's repair is used; a negative one counts as 0.
A ratio that takes a positive repair to 0 leaves the experience
unspent, for the player. Only the parts attached to `stack`'s item are
asked: to change Mending for every item, change the enchantment's
`minecraft:repair_with_xp` effect in a data pack. Server-side at orb pickup; direct
experience writes do not ask this part.
Side: server.

```rust
fn xp_repair_ratio(&self, host: &dyn Host, event: &mut XpRepairRatioEvent<'_>);
```
