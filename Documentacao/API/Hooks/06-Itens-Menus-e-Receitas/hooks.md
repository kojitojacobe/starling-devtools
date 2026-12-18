# Hooks: Itens Menus e Receitas

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `anvil_craft_post`, `anvil_craft_pre`, `anvil_damaged`, `anvil_update`, `brewing_fuel`, `brewing_start`, `build_creative_mode_tab_contents`, `campfire_start`, `component_types`, `compost_item`, `container_loot_filled`, `container_opened`, `crafter_craft`, `data_maps_updated`, `default_components_bound`, `enchant_item`, `enchanted_block_loot`, `enchanted_entity_loot`, `enchantment_level_set`, `furnace_burn`, `furnace_smelt`, `furnace_start_smelt`, `get_enchantment_level`, `grindstone_place`, `grindstone_take`, `hopper_inventory_search`, `hopper_pickup_item`, `ingredient`, `inventory_block_start`, `inventory_move_item`, `item_attribute_modifier`, `item_consumption_teleport`, `item_model_property`, `item_stacked_on_other`, `item_tooltip`, `items`, `loot_drops`, `loot_table_load`, `menu_background`, `menu_extra_data`, `menu_links`, `modify_default_components`, `potion_brew_post`, `potion_brew_pre`, `prepare_hopper_transfer`, `prepare_item_craft`, `prepare_item_enchant`, `prepare_smithing`, `recipe_book_categories`, `recipe_property_sets`, `recipe_sources`

### `anvil_craft_post`

A player took an anvil's result at `pos` and the levels, inputs and anvil wear are done (`AnvilCraftEvent.Post`); a broken anvil is already air. `inputs` borrows the same pre-take input stacks, result and level cost as `anvil_craft_pre`. Not called when `anvil_craft_pre` cancelled.
Side: server.

```rust
fn anvil_craft_post(&self, host: &mut dyn ServerHost, event: &mut AnvilCraftPostEvent<'_>);

pub struct AnvilCraftPostEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub inputs: & 'a mod_api :: item :: menu :: AnvilCraftInputs < 'a >,
}
```

### `anvil_craft_pre`

A player took an anvil's result at `pos` (`AnvilCraftEvent.Pre`, matching NeoForge `AnvilMenu.onTake`), before the levels are charged, the inputs used up and the anvil worn. `inputs` borrows the input stacks, result and level cost (`xp_cost`) from before the take. Set `cancel` to return early before charging levels, consuming inputs, damaging the anvil or firing `anvil_craft_post`, without undoing the click's item move (the listener handles any post-processing itself).
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn anvil_craft_pre(&self, host: &mut dyn ServerHost, event: &mut AnvilCraftPreEvent<'_>) -> Flow;

pub struct AnvilCraftPreEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub inputs: & 'a mod_api :: item :: menu :: AnvilCraftInputs < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `anvil_damaged`

An anvil at `pos` took damage, changing its block from `from` to `to`.
`to` is air when the anvil broke. Server-side.
Side: server.

```rust
fn anvil_damaged(&self, host: &mut dyn ServerHost, event: &mut AnvilDamagedEvent<'_>);

pub struct AnvilDamagedEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub from: & 'a str,
    pub to: & 'a str,
}
```

### `anvil_update`

An anvil at `pos` made vanilla's result with a left input, for
`player` (UUID) and `player_entity_id` (`AnvilUpdateEvent`, matching
NeoForge `AnvilMenu.createResult` / `CommonHooks.onAnvilUpdate`), live
on every `createResult` with no answer cache: `inputs` lends the
stacks, rename text and vanilla result; `edits` starts with `Keep` and
vanilla's costs. Set an output or edit the costs without changing the
inputs. Cancellation clears the result and both costs. An invalid
replacement output is logged and ignored (keeping vanilla's output while
still applying the cost edits). `edits.xp_cost` stays signed during
listener dispatch and clamps to `0` when applied (`AnvilMenu.setCost`).
Both sides, including the update after material consumption with the
left slot still present. On the server that update observes the player
after `AnvilMenu.onTake` has charged the levels.
A mod's own anvil menu runs these listeners with `PlayerRef::anvil_update`; a call from inside a listener declines.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn anvil_update(&self, host: HostSide, event: &mut AnvilUpdateEvent<'_>) -> Flow;

pub struct AnvilUpdateEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub pos: [i32 ; 3],
    pub inputs: & 'a mod_api :: item :: menu :: AnvilUpdateInputs < 'a >,
    pub edits: & 'a mut mod_api :: item :: menu :: AnvilUpdateEdits,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `brewing_fuel`

A brewing stand at `pos` consumed `fuel` and gained brewing fuel. Server-side.
Side: server.

```rust
fn brewing_fuel(&self, host: &mut dyn ServerHost, event: &mut BrewingFuelEvent<'_>);

pub struct BrewingFuelEvent {
    pub pos: [i32 ; 3],
    pub fuel: & 'a str,
}
```

### `brewing_start`

A brewing stand at `pos` began brewing `ingredient`, after fuel and the timer were set. Server-side.
Side: server.

```rust
fn brewing_start(&self, host: &mut dyn ServerHost, event: &mut BrewingStartEvent<'_>);

pub struct BrewingStartEvent {
    pub pos: [i32 ; 3],
    pub ingredient: & 'a str,
}
```

### `build_creative_mode_tab_contents`

Edit a creative mode tab's ordered parent and search lists after its generator and before
feature-flag filtering (NeoForge's `BuildCreativeModeTabContentsEvent`). Runs once for
every registered tab, including Search, Hotbar and Inventory, on the logical side that
requests the build. The event gives the tab id, enabled feature flags, permission profile
and lends [`CreativeTabOutput`] for this tab's build. Entries borrow the output and
edits are visible to later listeners in dispatch order.

Sunrise keeps one last-build cache per logical side and world; opening the screen or
reading through `ItemsHost::creative_tabs` may build it. Within a build, a same-parameter
Host read sees completed tabs and the prior contents of tabs yet to be built, including
the current tab. Different parameters are refused. Tag-only reloads do not rebuild.
Invalid edits return typed errors and are logged. Both-list edits check and change parent
before search without undoing parent on a search error. A panicking listener is reported
and disabled for this session; completed edits stand, the next listener still runs, and
the action that requested the catalog is not aborted.
Side: both.

```rust
fn build_creative_mode_tab_contents(&self, host: HostSide, event: &mut BuildCreativeModeTabContentsEvent<'_>);

pub struct BuildCreativeModeTabContentsEvent {
    pub tab: & 'a str,
    pub features: & 'a [String],
    pub permissions: mod_api :: CreativeTabPermissions,
    pub output: & 'a mut dyn mod_api :: CreativeTabOutput,
}
```

### `campfire_start`

An item was placed on a campfire at `pos` and began cooking.
Side: server.

```rust
fn campfire_start(&self, host: &mut dyn ServerHost, event: &mut CampfireStartEvent<'_>);

pub struct CampfireStartEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
}
```

### `component_types`

Register namespaced NBT component types before content loads. Call
[`ComponentTypesEvent::register`] with each [`crate::ComponentType`] (or explicit
`namespace:path` via `.into()`, such as `"mymod:charge".into()`). Call
[`crate::ComponentType::per_stack_instance_identity`] on a component type whose value is
a per-stack instance identifier (ignored for stack merging, stripped from the new stack on
partial split and slot clone, still synced to clients). Invalid and duplicate IDs,
including IDs already used by built-in components, are refused before the component
registry freezes.
Side: both.

```rust
fn component_types(&self, context: &RegistrationContext, event: &mut ComponentTypesEvent<'_>);

pub struct ComponentTypesEvent {
     types: & 'a mut Vec < ComponentType >,
}
```

### `compost_item`

A player added a compostable item to the composter at `pos`.
Side: server.

```rust
fn compost_item(&self, host: &mut dyn ServerHost, event: &mut CompostItemEvent<'_>);

pub struct CompostItemEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
}
```

### `container_loot_filled`

Sunrise addition: no NeoForge counterpart. Fired once per container fill,
each half of a double chest separately, on the rolled list in roll order
before shuffle, splitting and slot placement. Add, replace or remove drops;
empty stacks are dropped. Stacks over their item's maximum are trimmed at
placement, after the hook; overflow that cannot fit is discarded.
The opener is named only when a player's open starts the fill. Other
accesses (including an `ItemPlace::EntitySlot` read, even during a player
action) give None. The origin is the block's centre or the container entity's
position. Already filled containers and block or mob drops do not fire this
hook. Listeners run in dispatch order, each seeing the previous list, after
loot_table_load's changes.
The level Host provides reads only; only the drop list is writable.
Non-negative damage within the signed integer range is accepted even above
an item's maximum. The drop list checks each edit that supplies a stack. A refusal
returns an error and warns without undoing other edits. A panic undoes only the
panicking listener's edits. Listeners use their own randomness.
With no listener, the roll and placement random draws remain unchanged.
Side: server.

Every mod gets `event.drops` in order and may add, change or remove drops.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn container_loot_filled(&self, level: &dyn LevelHost, event: &mut ContainerLootFilledEvent<'_, '_>);

pub struct ContainerLootFilledEvent {
    pub context: & 'a ContainerLootFilled < 'a >,
    pub drops: & 'a mut HookList < 'b , ItemStack , StackWriteError >,
}
```

### `container_opened`

A player opens one of the game's own menus (`ServerPlayer.openMenu`; the
job of NeoForge's `PlayerContainerEvent.Open`, which comes after the
menu is open and cannot stop it): `kind` is the menu type
(`minecraft:generic_9x3`, `minecraft:furnace`, `minecraft:crafting`,
`minecraft:merchant`, `minecraft:anvil`, `minecraft:lectern`...; a
horse's inventory is `minecraft:horse_inventory`) and `pos` the block
it belongs to, none for a villager, a mount or a vehicle's chest.
Heard after the checks that refuse the menu (a locked container, a
spectator) and before the menu that was open closes. Set `cancel` and
nothing opens: the open menu stays as it was and the click is spent.
The player's state is swapped in for the call, so `host.players().acting_player()`,
`PlayerRef::tell` and the item helpers reach them. Not heard: a menu a mod opens
(`PlayerRef::open_chest_menu`, `PlayerRef::open_mod_menu`), the inventory screen, and the editors (sign,
book, command block). Server-side, for every player of the world.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn container_opened(&self, host: &mut dyn ServerHost, event: &mut ContainerOpenedEvent<'_>) -> Flow;

pub struct ContainerOpenedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub kind: & 'a str,
    pub pos: Option < [i32 ; 3] >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `crafter_craft`

A crafter at `pos` completed recipe `recipe`.
Side: server.

```rust
fn crafter_craft(&self, host: &mut dyn ServerHost, event: &mut CrafterCraftEvent<'_>);

pub struct CrafterCraftEvent {
    pub pos: [i32 ; 3],
    pub recipe: & 'a str,
}
```

### `data_maps_updated`

The data maps of a registry were reloaded on the server or synced to the
client (NeoForge's `DataMapsUpdatedEvent`): the place to build caches
from the new values or post-process them. `registry` is the registry's id
(`minecraft:item`, `minecraft:block`) and `cause` says how they arrived.
A listener cannot cancel or change anything.

`ServerReload`: the server merged the values of the data maps registered
during startup (`Registrar::register_data_map` /
`Registrar::register_data_map_by_name`) from the world's data packs and
mods' files. Fires once for each registry that has a map, right after
`tags_updated`'s `ServerDataLoad` (tags are bound), on a world's first open
and after every `/reload`. `context.data_map(...)`, `context.data_map_value(...)`
and `context.data_map_entries(...)` read the new values.

`ClientSync`: the client received and installed a synced data-map snapshot
for `registry` from the server (on initial join and after every server
`/reload`). `context.data_map(...)`, `context.data_map_value(...)` and
`context.data_map_entries(...)` read the newly synced values.

Receives a [`ReloadContext`] for published data queries; world handles and
transactions are not present on this context.
Side: both.

```rust
fn data_maps_updated(&self, context: &dyn ReloadContext, event: &mut DataMapsUpdatedEvent<'_>);

pub struct DataMapsUpdatedEvent {
    pub registry: & 'a str,
    pub cause: mod_api :: DataMapsUpdateCause,
}
```

### `default_components_bound`

Items' default components are bound and readable (NeoForge's
`DefaultDataComponentsBoundEvent`); `cause` says how, as `tags_updated`'s does. The
place to build or rebuild caches derived from item defaults (stack sizes, food,
tool rules): from now on the default-component reads return the published
defaults, `modify_default_components`' edits included.

`ServerDataLoad`: on the server once its data tables are built, on a world's first
open and after `/reload`. `ClientPacketReceived`: on a client once it applied the
tags its server sent, at login and for each update in play. Each fires right before
`tags_updated` with the same cause; `cause.should_update_static_data()` is false
for an integrated server's client, so data the two threads share is updated once.

Receives a [`ReloadContext`] for published data queries; world handles and
transactions are not present on this context.
Side: both.

```rust
fn default_components_bound(&self, context: &dyn ReloadContext, event: &mut DefaultComponentsBoundEvent);

pub struct DefaultComponentsBoundEvent {
    pub cause: mod_api :: TagsUpdateCause,
}
```

### `enchant_item`

A server player applied an enchantment at `pos`; `item` is the finished item and `levels` the levels charged. The player's state is not swapped in.
Side: server.

```rust
fn enchant_item(&self, host: &mut dyn ServerHost, event: &mut EnchantItemEvent<'_>);

pub struct EnchantItemEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub item: & 'a ItemStack,
    pub levels: i32,
}
```

### `enchanted_block_loot`

NeoForge's `EnchantedBlockLootEvent`: a block's loot table is reading the level of `enchantment` on `tool` to decide what `state` at `pos` drops, in `ApplyBonusCount.run` or `BonusLevelTableCondition.test`. `level` starts as the tool's level, after `get_enchantment_level`; what is left in it is what that one count or condition uses, and the tool keeps its own. A `u32` can't be negative, the case `setEnchantmentLevel` refuses; one above 1024 counts as 1024, as vanilla's levels stop at 255 and a level sizes a formula's loop. `tool` is none for an empty hand or a break with no tool, and the read is still asked, at level 0. `entity` is `LootContextParams.THIS_ENTITY`: the player mining, the mob breaking the block, the blast's direct source (primed TNT, TNT cart, exploding mob, fireball, wither skull, end crystal), the enderman whose carried block drops, the source of `/loot ... mine`, the projectile that broke a chorus flower or a decorated pot, the villager harvesting, the ravager walking through a crop, or none for a break with no entity (a neighbour update, a piston, water, a trident through a speleothem). A boat through a lily pad also gives none, though vanilla names it. Asked once per read, so a table may ask several times per break, or not at all, and the table's draws stay in vanilla's order. It runs inside the roll, so it gets the read-only level host: no writes, no draws, and `entity` is a handle a listener can keep and compare but not read until it has a `Host`. Authoritative servers only. Use `get_enchantment_level` when the block doesn't matter. Tick-time effect: one `listened` test per roll when no mod listens.
Side: server.

```rust
fn enchanted_block_loot(&self, level_: &dyn LevelHost, event: &mut EnchantedBlockLootEvent<'_>);

pub struct EnchantedBlockLootEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub state: BlockState,
    pub tool: Option < & 'a ItemStack >,
    pub enchantment: & 'a Identifier,
    pub level: u32,
    pub entity: Option < EntityRef >,
}
```

### `enchanted_entity_loot`

An entity's loot table reads an enchantment's level (NeoForge's
`EnchantedEntityLootEvent`): asked in the middle of the roll, each
time an `enchanted_count_increase` function or a
`random_chance_with_enchanted_bonus` condition is evaluated, for a
death, for `/loot ... kill` and for `EntityRef::roll_death_loot`.
`entity` is the living entity dropping the loot, `source` the killing
blow (`minecraft:magic` for the command, the mod's source for a roll)
and `attacker` the attacking entity (`getAttacker`): the one that
caused the blow, or the command's source, even when `source` names
nobody. It is None without one, and it need not be living: such a read
is asked too, from a level of 0. `level` comes in as the living
attacker's level of `enchantment`; what a mod leaves in it is what the
table uses, so a level raised from 0 counts even with no attacker. A
level can't be negative, and one above 1024 counts as 1024: vanilla's
levels stop at 255, and a table's count grows with the level. Mods that don't need the entities prefer
`get_enchantment_level`; a mob's equipment drop chance isn't this
hook's (`get_equipment_drop_chance`). Not asked for a `/loot ... kill`
of an entity that isn't living, nor for a table rolled any other way.
The draws a mod makes from the level's random stay in order with the
roll's. Server-side.
Side: server.

```rust
fn enchanted_entity_loot(&self, host: &mut dyn ServerHost, event: &mut EnchantedEntityLootEvent<'_>);

pub struct EnchantedEntityLootEvent {
    pub entity: LivingRef,
    pub source: & 'a HurtSource < 'a >,
    pub attacker: Option < EntityRef >,
    pub enchantment: & 'a Identifier,
    pub level: u32,
}
```

### `enchantment_level_set`

An enchanting table at `pos` drew the level of one offer
(`EnchantmentMenu.slotsChanged`, after `getEnchantmentCost`): `offer`
holds the server player whose table it is, the row (0 to 2), the
power (bookshelves counted), the item and the level the row keeps. A
draw below `row + 1` is already cleared to 0 (no offer) when the hook is
asked, as NeoForge clears it before `EnchantmentLevelSetEvent`. Change
`level` to change the offer: the row's cost is `level` as left, and 0 or
less offers nothing. Asked for each row in order, before
`prepare_item_enchant`. Server-side.
Side: server.

```rust
fn enchantment_level_set(&self, host: &mut dyn ServerHost, event: &mut EnchantmentLevelSetEvent<'_>);

pub struct EnchantmentLevelSetEvent {
    pub pos: [i32 ; 3],
    pub offer: & 'a mod_api :: item :: stations :: EnchantmentRow < 'a >,
    pub level: i32,
}
```

### `furnace_burn`

A furnace at `pos` consumed fuel and began or resumed burning it.
`fuel` is the item consumed from its fuel slot. Server-side.
Side: server.

```rust
fn furnace_burn(&self, host: &mut dyn ServerHost, event: &mut FurnaceBurnEvent<'_>);

pub struct FurnaceBurnEvent {
    pub pos: [i32 ; 3],
    pub fuel: & 'a str,
}
```

### `furnace_smelt`

A furnace finished smelting `item` into `result` at `pos`. Server-side.
Side: server.

```rust
fn furnace_smelt(&self, host: &mut dyn ServerHost, event: &mut FurnaceSmeltEvent<'_>);

pub struct FurnaceSmeltEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
    pub result: & 'a str,
}
```

### `furnace_start_smelt`

A furnace at `pos` began cooking `item` (its cooking timer advanced
from zero). Server-side.
Side: server.

```rust
fn furnace_start_smelt(&self, host: &mut dyn ServerHost, event: &mut FurnaceStartSmeltEvent<'_>);

pub struct FurnaceStartSmeltEvent {
    pub pos: [i32 ; 3],
    pub item: & 'a str,
}
```

### `get_enchantment_level`

`GetEnchantmentLevelEvent`: the enchantments gameplay sees on `stack`,
starting from its own `minecraft:enchantments`. `target` is the one
enchantment a read asks for (`ItemStack.getEnchantmentLevel`), and then
only its level counts; `None` when every one is read
(`ItemStack.getAllEnchantments`). Set, upgrade or remove levels in
`enchantments`: what is left is what fights, mining, fishing, tridents,
crossbows, armor, loot and every other enchantment effect use. Tooltips,
the anvil, the grindstone, the enchanting table, saves and the network
keep the stack's own component. Asked on every such read, often many
times a tick, on the server and on a client (its tooltip modifiers).
A client without this mod keeps its vanilla tooltip; server gameplay uses the modded levels.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

```rust
fn get_enchantment_level(&self, event: &mut GetEnchantmentLevelEvent<'_>);

pub struct GetEnchantmentLevelEvent {
    pub stack: ItemStackView < 'a >,
    pub target: Option < & 'a Identifier >,
    pub enchantments: & 'a mut ItemEnchantments,
}
```

### `grindstone_place`

A grindstone at `pos` made its result after its inputs changed, for
the server player `player` (UUID) and `player_entity_id`
(`GrindstoneEvent.OnPlaceItem`, matching NeoForge `CommonHooks.onGrindstoneChange`
in `GrindstoneMenu.createResult`), including the three input notifications of an accepted take: `inputs` lends the input stacks and vanilla
result. Runs inline without a decided-action transaction or rollback on cancel.
Cancellation is checked before converting `edits.output` and clears slot 2
without rolling back listener writes. Otherwise leave `edits.output` at `None`
to keep vanilla's result and experience, or set a replacement stack and its
`edits.xp` (any negative value falls through to vanilla's experience roll;
nonnegative values set the award). An invalid replacement stack is logged and
ignored, keeping vanilla's result. A panicking listener is caught and leaves
vanilla's result. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn grindstone_place(&self, host: &mut dyn ServerHost, event: &mut GrindstonePlaceEvent<'_>) -> Flow;

pub struct GrindstonePlaceEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub pos: [i32 ; 3],
    pub inputs: & 'a mod_api :: item :: menu :: GrindstonePlaceInputs < 'a >,
    pub edits: & 'a mut mod_api :: item :: menu :: GrindstonePlaceEdits,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `grindstone_take`

The server player `player` (UUID) and `player_entity_id` took a
grindstone's result at `pos` (`GrindstoneEvent.OnTakeItem`, matching NeoForge
`CommonHooks.onGrindstoneTake` in `GrindstoneMenu.java.patch`): `inputs` lends
the pre-take stacks. Runs inline after the click has taken the result, without a
decided-action transaction or click rollback. `edits.xp` starts at the resolved
experience (`>= 0`, from `grindstone_place` or vanilla's pre-rolled award);
non-positive values (`<= 0`) spawn 0 orbs while still firing level event 1042 and
replacing the inputs. Replacing each slot and finally notifying the
input container each run `grindstone_place`. This completes before
the click drops its taken stack or checks for another result. Use `edits.new_top` and `edits.new_bottom` to leave items
in the input slots (invalid stacks are logged and ignored as empty slots).
Set `cancelled` to skip experience, level event 1042 and input replacement;
cancel is checked before converting remainders and does not undo the click or
listener writes. A panicking listener is caught and completes the take with the
initial experience and cleared inputs. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn grindstone_take(&self, host: &mut dyn ServerHost, event: &mut GrindstoneTakeEvent<'_>) -> Flow;

pub struct GrindstoneTakeEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub pos: [i32 ; 3],
    pub inputs: & 'a mod_api :: item :: menu :: GrindstoneTakeInputs < 'a >,
    pub edits: & 'a mut mod_api :: item :: menu :: GrindstoneTakeEdits,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `hopper_inventory_search`

A hopper selected a container while searching for items to push or
pull. Exactly one of `container` and `entity` identifies the target.
Side: server.

```rust
fn hopper_inventory_search(&self, host: &mut dyn ServerHost, event: &mut HopperInventorySearchEvent);

pub struct HopperInventorySearchEvent {
    pub hopper: [i32 ; 3],
    pub container: Option < [i32 ; 3] >,
    pub entity: Option < u32 >,
}
```

### `hopper_pickup_item`

A hopper at `pos` is about to pick up `count` of `item`. Set `cancel` to leave the dropped stack in the world. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn hopper_pickup_item(&self, level: &dyn LevelHost, event: &mut HopperPickupItemEvent<'_>) -> Flow;

pub struct HopperPickupItemEvent {
    pub dimension: LevelDimension,
    pub pos: BlockPos,
    pub item: & 'a str,
    pub count: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `ingredient`

Define one occurrence of a custom ingredient named by a non-`minecraft:` recipe entry.
Return `None` for a kind you do not handle, or an [`IngredientDefinition`] with the
ordered candidate IDs and a predicate that can capture the parsed metadata. The first
enabled mod to answer, in dispatch order, owns the predicate. Returning `None` lets the
next listener answer. If nobody answers, the recipe is refused with its file and kind.

`data` is the entry's JSON converted to an NBT compound. Booleans become `Byte` 1/0;
exact signed 64-bit integers (including `1.0`, `1e3` and `-0.0`) take the smallest of
`Byte`, `Short`, `Int` and `Long`. Other numbers become `Float` when exact in `f32`,
otherwise `Double`. Read numeric tags by value across variants. Malformed data is refused
before calling any listener.

Called once per occurrence, including nested ingredients, in the load owning the recipes:
`ClientPreload` on the client's own load or `ServerDataLoad` on the server. A reload asks
again; tables and network projections reuse the same answer. No field in the recipe JSON
supplies an answer, and only data, not the predicate, is sent to clients. A client joining
a remote server is not told `ServerDataLoad`.

Duplicates are removed in first-seen order. A nonempty list filters out other items before
the predicate runs. An empty answer keeps manual matching without an item filter but has
no placement candidates for recipe-book placement, property sets or stonecutter selection.
The predicate runs as its defining mod on the matching side, with the side's read-only
loop context and a stack borrowed for the call. If that mod is disabled after load,
the predicate rejects without invoking it.
Side: both.

Return `Some` to set `definition`; the first mod returning `Some` wins.

```rust
fn ingredient(&self, context: &dyn DataLoadContext, event: &mut IngredientEvent<'_>) -> Option<IngredientDefinition>;

pub struct IngredientEvent {
    pub kind: & 'a str,
    pub data: & 'a sunrise_core :: nbt :: Compound,
}
```

### `inventory_block_start`

A server player is about to open an inventory supplied by a block at
`pos`. Set `cancel` to leave the inventory closed. The player's state
is not swapped in.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn inventory_block_start(&self, host: &mut dyn ServerHost, event: &mut InventoryBlockStartEvent<'_>) -> Flow;

pub struct InventoryBlockStartEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `inventory_move_item`

A hopper is about to move one item between containers, a composter's
bone meal included. Set `cancel` to leave it in its source slot. A chest
boat or minecart is reported at the block it is in.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn inventory_move_item(&self, host: &dyn Host, event: &mut InventoryMoveItemEvent<'_>) -> Flow;

pub struct InventoryMoveItemEvent {
    pub source: [i32 ; 3],
    pub destination: [i32 ; 3],
    pub item: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `item_attribute_modifier`

`ItemAttributeModifierEvent`: the attribute modifiers `stack` grants
(`ItemStack.getAttributeModifiers`), starting from its own
`minecraft:attribute_modifiers` or its item's. Add, replace or remove
entries in `modifiers`; what is left is what every reader of the stack's
modifiers uses: the equipment of players, mobs, armor stands and the
dragon when it changes, mobs' gear knockback and pickup choices, the
attribute sync and the tooltip. A worn stack is asked again only when it
changes (`ItemStack.matches`), so the answer must be the same for the
same stack. Asked on the server and on a client (its tooltips).
A client without this mod keeps vanilla modifiers in its tooltips; the server applies the mod's answer to attribute sync.
Read the borrowed stack with `get`; call `project` only to keep an owned copy.
Side: both.

```rust
fn item_attribute_modifier(&self, event: &mut ItemAttributeModifierEvent<'_>);

pub struct ItemAttributeModifierEvent {
    pub stack: ItemStackView < 'a >,
    pub modifiers: & 'a mut ItemAttributeModifiers,
}
```

### `item_consumption_teleport`

A server player or fox that ate chorus fruit (or another item with the
`teleport_randomly` consume effect) is about to try a random spot
(NeoForge's `EntityTeleportEvent.ItemConsumption`, vanilla's
`TeleportRandomlyConsumeEffect.apply`): once per attempt (up to 16),
after they stopped riding. `from` is their feet, `target` the spot
drawn; a mod may move it (its y kept inside the level's height, a
value that is not a number ignored), and the game still looks down
from it for ground it may land on. Canceling ends the effect: no teleport and no
more attempts. `consumer` names the living actor through its handle.
`consumed` is the stack captured before consumption, including
its count and components; it is not reread from the hand after listener writes.
A player's state is swapped in (`host.players().acting_player()`). A fox's
callback has the full server host before its living AI/movement step and
before the next mob ticks. Listener writes survive; changing the consumer's
item, position or eligibility refuses the captured effect instead of
overwriting that write. Cancellation still finishes consumption.
A consumed stack the API can't carry (a saved item whose id isn't registered) isn't
heard: the listeners aren't called for that consumption and the teleport goes on as
vanilla's.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn item_consumption_teleport(&self, host: &mut dyn ServerHost, event: &mut ItemConsumptionTeleportEvent<'_>) -> Flow;

pub struct ItemConsumptionTeleportEvent {
    pub consumer: mod_api :: LivingRef,
    pub consumed: & 'a mod_api :: ItemStack,
    pub from: [f64 ; 3],
    pub target: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `item_model_property`

Client-side evaluation of a mod's namespaced conditional item model property.
Set value only for a property your mod owns; unhandled properties stay false.
The owned stack snapshot is the one being resolved, including nested bundle items.
`bundle_selected` is the runtime bundle selection index; -1 means none.
Side: client.

```rust
fn item_model_property(&self, host: &dyn ClientHost, event: &mut ItemModelPropertyEvent<'_>);

pub struct ItemModelPropertyEvent {
    pub property: & 'a str,
    pub stack: & 'a mod_api :: ItemStack,
    pub bundle_selected: i32,
    pub value: bool,
}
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

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn item_stacked_on_other(&self, host: HostSide, event: &mut ItemStackedOnOtherEvent<'_, '_>) -> Flow;

pub struct ItemStackedOnOtherEvent {
    pub click: & 'a mut mod_api :: item :: menu :: StackedOnOther < 'b >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `item_tooltip`

`ItemTooltipEvent`: the whole tooltip of `stack` (`ItemStack.getTooltipLines`),
once its name, the item's own lines, the components' lines, the
advanced lines and the operator warning are in `lines`, each with a
colour as `rgba` packs it (`u32::MAX` keeps the text's own). Add,
change, reorder or remove lines. `player` and `player_entity_id` are
the local player's, `stack` borrows the stack lazily (`ItemStackView::project`
copies components on demand), `display` borrows the stack's
`minecraft:tooltip_display`, `advanced` (F3+H) and `creative` (a creative
tab's own slot) are its `TooltipFlag`, and `lines` mutates the live tooltip
directly with per-edit `TextFormError` validation so one invalid edit leaves
all other lines intact. Asked when item tooltip lines are built, for the
game's display or `ItemResource::tooltip`. Never asked for a hidden tooltip,
a crossbow's loaded projectile or a query made during item tooltip line
construction. Queries outside line construction can dispatch this event, but
never gather images or draw. Client-side.
This global event is distinct from [`ItemPart::tooltip`], which runs at
the earlier `Item.appendHoverText` position, before component lines.
Parts' lines therefore come first; this event sees the finished list
including them, for any item, even one with no attached parts.
Replacements are used in memory; they are not subject to serialized component limits.
Side: client.

```rust
fn item_tooltip(&self, host: &dyn ClientHost, event: &mut ItemTooltipEvent<'_>);

pub struct ItemTooltipEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub stack: ItemStackView < 'a >,
    pub display: & 'a TooltipDisplay < 'a >,
    pub advanced: bool,
    pub creative: bool,
    pub lines: TooltipLines < 'a >,
}
```

### `items`

Declare items in code once at startup on each side, before resources load.
Pass each `mod_api::Item` to `event.register`. The declaration belongs to the
submitting package — in its own namespaces or in a content package it serves
(`served_by`) — and works like `data/<id>/sunrise/item/<path>.json` in a
content mod. A block's item is declared with its block, not here.
`crafting_remainder` may reference items across the host and its served
packages; duplicates across layers and declarations into a `side = "server"`
package's namespace are refused.
`register` returns a typed `DeclarationError` for invalid IDs or fields.
The game records the refusal and stops startup even if a returning listener ignores it.
A panic discards this listener's declarations and diagnostics without rejecting startup.
Bare item IDs use the submitting mod ID; valid explicit names retain their namespace.
Side: both.

```rust
fn items(&self, context: &RegistrationContext, event: &mut ItemsEvent<'_>);

pub struct ItemsEvent {
    mod_id: &'static str,
    refusals: &'a mut Vec<super::parts::DeclarationRefusal>,
    items: &'a mut super::parts::DeclarationSink<'a, mod_api :: Item>,
}
```

### `loot_drops`

A block broke or a mob died, and `drops` are the items about to drop, in
the order they drop: what the loot tables rolled (after
`loot_table_load`'s changes), and for a mob what it wore, held or
carried (a fox's mouth item, an allay's, piglin's or horse's inventory),
but not an enderman's carried block or a copper golem's preserved
equipment, which drop after. A charged creeper's head and a fox's mouth
item come before the mob's own table. A block's stacks get its block
entity's data (a shulker box's items) after this. Add, change or take out
stacks; empty ones don't drop (NeoForge's global loot modifiers, Fabric's
`LootTableEvents.MODIFY_DROPS`); `context` says what dropped them and
how, and it is called even when `drops` is empty. A player's use drops
through it too (`LootDrops::used`: shears, a brush, an item
frame), with that player named. Lead drops from untying or cutting a
leash, and from a mob a player killed while leashed, pass through here
too, with that player named. It hears blocks that a
player, an explosion or a mob breaks, not other breaks (leaves decaying,
a torch losing its wall, a piston, `/setblock ... destroy`), nor a
creative break or a tool that can't harvest the block, nor experience.
For deaths, `context.damage_source` carries the death invocation's
damage type and causing/direct IDs (not remembered player credit), and
`context.tool` is None (the entity context has no TOOL). Resolve the causing
ID through `host.entity` and `host.living` to read its main hand live with
`living.with_hand_item(host, Hand::Main, |stack| stack.item())`, including earlier
listeners' changes. Use `stack.project()` inside the callback if you need components or
an owned hand stack; projection may refuse. `context.weapon_item(host)` returns an
owned snapshot of the recorded projectile weapon or the live melee weapon, including
a player's active auto-spin stack.
Block and use drops retain their tool meaning. A changed drop keeps any
non-negative signed-int damage, even above its maximum durability.
Server-side, for every player.
Side: server.

Every mod gets `event.drops` in order and may add, change or remove drops.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn loot_drops(&self, host: &mut dyn ServerHost, event: &mut LootDropsEvent<'_, '_>);

pub struct LootDropsEvent {
    pub context: & 'a LootDrops < 'a >,
    pub drops: & 'a mut HookList < 'b , ItemStack , StackWriteError >,
}
```

### `loot_table_load`

A native mod's hook point (docs/modding/src/how-to/native-mods.md), declared in `hooks/*.rs` with the game's:
the loot table `id` (`minecraft:chests/simple_dungeon`, `minecraft:blocks/stone`,
`minecraft:entities/zombie`) as it loads, its JSON after the data packs', before anything
rolls it (NeoForge's `LootTableLoadEvent`, Fabric's `LootTableEvents.MODIFY`). Add pools to
`table["pools"]` or entries to a pool's `entries`, change or replace it (no pools: it drops
nothing; keep its `random_sequence` when replacing it, as a mob's table without one drops
nothing). Called once per table in id order when the server loads or reloads its data, with the
`DataLoadContext` of that owning load (`origin()` is always `ServerDataLoad`: the client never loads
loot tables, so the hook never fires there).
Side: server.

Every mod gets `event.table` in order and may add, change or remove table.

```rust
fn loot_table_load(&self, context: &dyn DataLoadContext, event: &mut LootTableLoadEvent<'_>);

pub struct LootTableLoadEvent {
    pub id: & 'a str,
    pub table: & 'a mut Value,
}
```

### `menu_background`

The normal menu blur request, before finite/range validation. None disables it.
Side: client.

```rust
fn menu_background(&self, host: &dyn ClientHost, event: &mut MenuBackgroundEvent<'_>);

pub struct MenuBackgroundEvent {
    pub radius: & 'a mut Option < f32 >,
}
```

### `menu_extra_data`

Block `block` at `pos` opens its mod menu type `menu` for server
player `player`: set `data` to hand the menu's screen bytes of your
own (a machine's tier, mode or recipes), up to the negotiated envelope
budget (vanilla's 1 MiB clientbound custom payload limit minus up to
29 bytes), which the client reads only from
`MenuScreenOpen::extra` during construction (NeoForge's `openMenu`
with an extra-data writer). Oversize data is logged and refuses the
menu open. For live values use the menu's data slots
(`MenuScreenFrame::data` on the client). The first mod to set `data`
wins, so answer only for your blocks. The player's state is not
swapped in.
Side: server.

Return `Some` to set `data`; the first mod returning `Some` wins.

```rust
fn menu_extra_data(&self, host: &mut dyn ServerHost, event: &mut MenuExtraDataEvent<'_>) -> Option<Vec<u8>>;

pub struct MenuExtraDataEvent {
    pub player: u128,
    pub menu: & 'a str,
    pub block: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `menu_links`

Containers exposed by linked slots of server player `player`'s open mod menu
`menu` (`namespace:path`) at `pos`. The player's state is not swapped in.
Push container positions to `links`, in order. The engine resolves distinct live
lendable containers and refreshes their linked slots in the same tick. Asked each
server tick only for open mod menu types declaring links, and dispatched only to
subscribers. With no subscribers the linked-container tick does no work and
allocates nothing. Silently skips `pos`, duplicate positions, and missing or
non-lendable containers. First accepted occurrence wins, preserving answer order,
with no separate container-count cap.
Side: server.

Every mod gets `event.links` in order and may add, change or remove links.

```rust
fn menu_links(&self, host: &mut dyn ServerHost, event: &mut MenuLinksEvent<'_>);

pub struct MenuLinksEvent {
    pub player: u128,
    pub menu: & 'a str,
    pub pos: [i32 ; 3],
    pub links: & 'a mut Vec < [i32 ; 3] >,
}
```

### `modify_default_components`

NeoForge 26.3's ModifyDefaultComponentsEvent: set or remove entries in
`components`, the default component map for `item`, including vanilla items.
Asked once per item after registries freeze, before the owning load
publishes immutable defaults. Receives a read-only DataLoadContext with
the actual ServerDataLoad or ClientPreload origin, frozen registry names,
settings captured once for loaded packages at this load boundary, and
the shared LoadedMods view. Readers and datapack reloads do not replay
this event. No runtime Host, world handles or transaction access.
Side: both.

Every mod gets `event.components` in order and may add, change or remove components.

```rust
fn modify_default_components(&self, context: &dyn DataLoadContext, event: &mut ModifyDefaultComponentsEvent<'_>);

pub struct ModifyDefaultComponentsEvent {
    pub item: & 'a str,
    pub components: & 'a mut Map < String , Value >,
}
```

### `potion_brew_post`

NeoForge's `PotionBrewEvent.Post` in `BrewingStandBlockEntity.doBrew`.
`stacks` contains the renewed bottles and the as-yet unconsumed ingredient.
The stand takes the edited slots before consuming the original ingredient
and producing its remainder and brew sound. If Pre cancels and at least
one slot matches its prior value, Post sees the replacement slots; a
canceled Pre never consumes the ingredient. Server-side.
Side: server.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn potion_brew_post(&self, host: &mut dyn ServerHost, event: &mut PotionBrewPostEvent<'_, '_>);

pub struct PotionBrewPostEvent {
    pub pos: [i32 ; 3],
    pub stacks: & 'a mut HookList < 'b , Option < ItemStack > , StackWriteError , true >,
}
```

### `potion_brew_pre`

A brewing stand at `pos` is about to brew (`PotionBrewEvent.Pre`,
in `BrewingStandBlockEntity.doBrew`): `stacks` is a copy of its five
slots (three bottles, the ingredient, the fuel). Set `cancel` to skip
vanilla's brew: the stand then takes `stacks` as the mods left them,
uses no ingredient and plays no brew sound, and `potion_brew_post`
sees those slots if at least one slot still matches its prior value.
Uncanceled, changes to `stacks` are dropped. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn potion_brew_pre(&self, host: &mut dyn ServerHost, event: &mut PotionBrewPreEvent<'_, '_>) -> Flow;

pub struct PotionBrewPreEvent {
    pub pos: [i32 ; 3],
    pub stacks: & 'a mut HookList < 'b , Option < ItemStack > , StackWriteError , true >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `prepare_hopper_transfer`

A hopper at `pos` began an item transfer attempt. This runs after its
cooldown and enabled checks, before pushing or pulling any items.
Server-side, including the single-player server.
Side: server.

```rust
fn prepare_hopper_transfer(&self, host: &mut dyn ServerHost, event: &mut PrepareHopperTransferEvent);

pub struct PrepareHopperTransferEvent {
    pub pos: [i32 ; 3],
}
```

### `prepare_item_craft`

A crafting-grid result was prepared for a server player; `pos` is the crafting table,
or None for the inventory grid. Change `result` before it is sent. An accepted result
retains valid damage even when it exceeds that stack's maximum durability.
Side: server.

Return `Some` to propose `result`; the first accepted answer wins.

```rust
fn prepare_item_craft(&self, host: &mut dyn ServerHost, event: &mut PrepareItemCraftEvent<'_>) -> Option<ItemStack>;

pub struct PrepareItemCraftEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: Option < [i32 ; 3] >,
}
```

### `prepare_item_enchant`

Enchanting offers were calculated for a server player at `pos`. Change `costs` before they are sent to the menu.
Side: server.

```rust
fn prepare_item_enchant(&self, host: &mut dyn ServerHost, event: &mut PrepareItemEnchantEvent<'_>);

pub struct PrepareItemEnchantEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub costs: & 'a mut [i32 ; 3],
}
```

### `prepare_smithing`

A smithing result was prepared for a server player at `pos`. Change it before it is sent.
Side: server.

Return `Some` to propose `result`; the first accepted answer wins.

```rust
fn prepare_smithing(&self, host: &mut dyn ServerHost, event: &mut PrepareSmithingEvent<'_>) -> Option<ItemStack>;

pub struct PrepareSmithingEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
}
```

### `recipe_book_categories`

Supply categories and vanilla-shaped displays for custom recipe types.
Asked lazily once per recipe table. Use the Host's recipe table to build
`RecipeBookCategory::displays` from the type's own opaque recipe JSON.
Each category names its menu, book identity and per-book search group.
The display/index load boundary returns typed errors; screen integration
is separate. This declaration does not register a settings book.
Side: both.

```rust
fn recipe_book_categories(&self, host: HostSide, event: &mut RecipeBookCategoriesEvent<'_>);

pub struct RecipeBookCategoriesEvent {
    pub categories: & 'a mut Vec < RecipeBookCategory >,
}
```

### `recipe_property_sets`

Items a mod's own recipe type takes in a station slot, added to the
recipe property sets (`RecipeManager.RECIPE_PROPERTY_SETS`): what a
furnace, blast furnace, smoker, campfire, smithing table slot or brewing
stand slot accepts, and what a client predicts it accepts. Call
[`RecipePropertySetsEvent::register`] once per set to add to; the vanilla
recipes' own items stay in. Called once per load, after the recipes are
resolved, with the `DataLoadContext` of the load that owns them (`origin()`
`ServerDataLoad` on a server, `ClientPreload` on a client's own load),
and again after `/reload`. Any valid namespaced key creates or extends a
custom set (including non-vanilla `minecraft:` keys); bare keys name
vanilla sets. Invalid keys, unknown bare vanilla keys, and air are logged
and skipped, naming the contributor; unknown items are ignored. Later additions
do not change the first contributor. Custom sets are synced to clients
alongside vanilla sets. The answer must be the same every time.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

```rust
fn recipe_property_sets(&self, context: &dyn DataLoadContext, event: &mut RecipePropertySetsEvent<'_>);

pub struct RecipePropertySetsEvent {
    pub(super) mod_id: &'static str,
    pub(super) additions: & 'a mut Vec < Answered < RecipePropertyAddition > >,
}
```

### `recipe_sources`

Additional ingredient containers for server player `player` placing or checking a
recipe in the mod crafting menu `menu` (`namespace:path`) at `pos`. The player's
state is not swapped in. Push block positions to `sources`; containers are used
after the player's inventory, in mod order and then push order. The engine silently
skips `pos`, duplicates (first wins), and unavailable or non-lendable containers.
No separate container-count cap applies.
Chest-like block entities and mod containers with declared slots are lendable.
No answer preserves vanilla placement. The engine takes ingredients and writes
changed containers back, firing `container_changed`; this hook only names sources.
Asked once per recipe-book placement/apply or server transfer check, not per tick.
Side: server.

Every mod gets `event.sources` in order and may add, change or remove sources.

```rust
fn recipe_sources(&self, host: &mut dyn ServerHost, event: &mut RecipeSourcesEvent<'_>);

pub struct RecipeSourcesEvent {
    pub player: u128,
    pub menu: & 'a str,
    pub pos: [i32 ; 3],
    pub sources: & 'a mut Vec < [i32 ; 3] >,
}
```
