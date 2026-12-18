# Hooks: Jogador (parte 1/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `arrow_loose`, `arrow_nock`, `attack_entity`, `bonemeal`, `broadcast_message`, `bucket_empty`, `can_player_sleep`, `chat_recipient`, `chat_suggestion_applied`, `creative_slot`, `critical_hit`, `entity_interact`, `entity_interact_specific`, `fill_bucket`, `item_crafted`, `item_fished`, `item_picked_up`, `item_picked_up_post`, `item_smelted`, `item_toss`, `left_click_block`, `left_click_empty`, `permissions_changed`, `pickup_xp`, `player_advancement_done`, `player_advancement_progress`, `player_arm_swing`, `player_attack_cooldown_reset`, `player_bed_enter`, `player_bed_leave`, `player_break_speed`, `player_brewed_potion`, `player_bucket_entity`, `player_bundle_item_select`, `player_change_beacon_effect`, `player_changed_dimension`, `player_client_loaded_world`, `player_clone`, `player_command`, `player_commands_sent`, `player_container_close`, `player_container_open`, `player_deep_sleep`, `player_destroy_item`, `player_destroyed_block`, `player_edit_book`, `player_egg_throw`, `player_elytra_boost`, `player_enchant_item`, `player_exp_cooldown_change`, `player_fish`, `player_flower_pot_manipulate`, `player_flyable_fall`, `player_game_mode_changed`, `player_handshake`, `player_harvest_check`, `player_heart_type`, `player_input`, `player_insert_lectern_book`, `player_inventory_changed`, `player_item_cooldown`, `player_item_frame_change`, `player_item_mend`, `player_item_smithed`, `player_kicked`, `player_lectern_page_change`, `player_level_change`, `player_load_from_file`, `player_logged_in`, `player_logged_out`, `player_login`, `player_login_profile`, `player_loom_pattern_select`, `player_map_filled`, `player_move`, `player_name_entity`, `player_name_format`, `player_open_sign`, `player_passage_cross`, `player_pick_item`, `player_pickup_arrow`, `player_pong`, `player_recipe_book_click`, `player_recipe_book_settings_change`, `player_recipe_discovered`, `player_respawn_position`, `player_respawned`, `player_riptide`, `player_save_to_file`, `player_set_spawn`

### `arrow_loose`

NeoForge's `ArrowLooseEvent`: an armed bow is released or a player fires
a loaded crossbow. Cancel or set `charge` negative to prevent the shot;
a crossbow starts at `1` and other non-negative values do not change its
shot. A bow uses the edited held-tick charge. `has_ammo` is always true.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn arrow_loose(&self, host: &mut dyn ServerHost, event: &mut ArrowLooseEvent<'_>) -> Flow;

pub struct ArrowLooseEvent {
    pub stack: & 'a ItemStack,
    pub has_ammo: bool,
    pub charge: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `arrow_nock`

A player is about to nock `bow` with `hand` (`BowItem.use`, NeoForge's
`ArrowNockEvent`): `has_ammo` is whether `getProjectile` found ammunition
or the player is in creative. Set `cancel` to fail the use.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn arrow_nock(&self, host: &mut dyn ServerHost, event: &mut ArrowNockEvent<'_>) -> Flow;

pub struct ArrowNockEvent {
    pub player: u128,
    pub name: & 'a str,
    pub bow: & 'a ItemStack,
    pub hand: Hand,
    pub has_ammo: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `attack_entity`

A player attacks the entity `entity` (`Entity.getId`) of type `kind`
(`minecraft:item_frame`, `minecraft:cow`, `minecraft:player`) standing
at `pos`: `ServerGamePacketListenerImpl.handleInteract`'s attack, once
in reach, where `Player.attack` starts. The swing has not begun, so the
attacking player's attack strength is still the charge the blow uses
(vanilla reads it at the start of `Player.attack`; the swing resets it
afterwards). Set `canceled` and the blow does nothing (no damage, no
knockback, the frame keeps its item). Server-side, for every player of
the world (`host.players().acting_player()` says who).
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn attack_entity(&self, host: &mut dyn ServerHost, event: &mut AttackEntityEvent<'_>) -> Flow;

pub struct AttackEntityEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub pos: [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `bonemeal`

`BonemealEvent`: bone meal from `stack` used on the block `state` at
`pos` (`BoneMealItem.growCrop`), by `player` or, when it is `None`, by
a dispenser or a villager. `valid_bonemeal_target` is the block's
`isValidBonemealTarget`. Cancel skips vanilla's growth, the block's
own bone meal Parts and the meal's use: `growCrop` then answers
`successful` (`setSuccessful`), which is `false` unless a mod sets it.
Fired on both sides; changes to `stack` stay. Set it to None to consume
the whole stack. If a submitted stack is refused, the previous stack stays;
that refusal does not change `successful` or cancellation.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn bonemeal(&self, host: HostSide, event: &mut BonemealEvent<'_>) -> Flow;

pub struct BonemealEvent {
    pub dimension: LevelDimension,
    pub player: Option < u128 >,
    pub player_entity_id: Option < i32 >,
    pub pos: BlockPos,
    pub state: BlockState,
    pub source: BonemealSource,
    pub stack: & 'a mut Option < ItemStack >,
    pub valid_bonemeal_target: bool,
    pub successful: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `broadcast_message`

A server broadcast line is about to be logged and sent. Change `line`
or set `cancel` to drop it.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn broadcast_message(&self, host: &dyn Host, event: &mut BroadcastMessageEvent<'_>) -> Flow;

pub struct BroadcastMessageEvent {
    pub line: & 'a mut Text,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `bucket_empty`

A server player empties a bucket at `pos` (`fluid`: `minecraft:water`,
`minecraft:lava`, `minecraft:powder_snow`; a fish or axolotl bucket
empties `minecraft:water`): where `BucketItem.use` has found the block
the fluid goes into and the player may build there, right before it is
placed. Set `cancel` and nothing is poured and the bucket stays full.
The player's state is swapped in, so `PlayerRef::tell` answers them. Only
for guests of a server. Not heard: a dispenser, a cauldron, and a fluid
a block places itself.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn bucket_empty(&self, host: &mut dyn ServerHost, event: &mut BucketEmptyEvent<'_>) -> Flow;

pub struct BucketEmptyEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub fluid: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `can_player_sleep`

A server player tries to sleep in the bed whose head is at `pos`
(NeoForge's `CanPlayerSleepEvent`, vanilla's `ServerPlayer.startSleepInBed`).
`problem` is what vanilla found, first problem only: `too_far_away`,
`obstructed`, `not_possible_now` (not night or thunder, the bed rule),
`not_safe` (monsters near), or `None`. A mod may set `None` to let the
player sleep anyway, or one of those names (`other_problem` refuses
without a message) to refuse. The spawn point is set before it fires,
as in vanilla, only when vanilla found no problem. After it,
`player_bed_enter` still fires and may cancel. Server-side.
Side: server.

```rust
fn can_player_sleep(&self, host: &mut dyn ServerHost, event: &mut CanPlayerSleepEvent<'_>);

pub struct CanPlayerSleepEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub problem: & 'a mut Option < String >,
}
```

### `chat_recipient`

Filters one public delivery: a player's line after `server_chat` let it through,
or `/say` or `/me` (signed or not). The hook asks once per placed network player who
accepts player chat, including the sender if eligible, in join order. For a non-player
command source, `sender` is zero and `sender_name` is the source's display name.
`message` is the text after decoration or command expansion, without the chat-type prefix.
Return [`Flow::Cancel`](crate::Flow::Cancel) to omit just this delivery. Other recipients
still have the line, which was logged before the first recipient was asked. A player who
disconnects before their turn is not asked. The veto does not alter the signed body, or add
an index or pending acknowledgement for the omitted copy. Whispers (`/msg`) are not public.
A command run from this hook that sends public chat goes through the same delivery checks,
including this hook, once the running line has been offered to every recipient. A line
that repeats one that led to it (a relay answering its own answer) is not delivered. A panicking listener is reported and is disabled for the session;
the other listeners' decisions still apply.
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `hidden`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn chat_recipient(&self, host: &mut dyn ServerHost, event: &mut ChatRecipientEvent<'_>) -> Flow;

pub struct ChatRecipientEvent {
    pub sender: u128,
    pub sender_name: & 'a str,
    pub message: & 'a str,
    pub recipient: u128,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `chat_suggestion_applied`

`chat_suggestion_applied(original, start, end, suggestion, input)` reports a chat completion after Tab or a click. The range is in UTF-16 units of the list's original input, including when cycling; input is the resulting length-limited field value. Client-only, read-only. Bundles need "hooks": @API:chat_suggestion_applied@.
Side: client.

```rust
fn chat_suggestion_applied(&self, host: &dyn ClientHost, event: &mut ChatSuggestionAppliedEvent<'_>);

pub struct ChatSuggestionAppliedEvent {
    pub original: & 'a str,
    pub start: usize,
    pub end: usize,
    pub suggestion: & 'a str,
    pub input: & 'a str,
}
```

### `creative_slot`

A creative-mode player sets a slot of their inventory from the
creative screen (`ServerGamePacketListenerImpl.handleSetCreativeModeSlot`):
`slot` is the inventory menu's slot (5 to 8 armour, 9 to 35 the
inventory, 36 to 44 the hotbar, 45 the off hand; below 0 is a stack
thrown out of the screen, which is dropped) and `item` (`minecraft:air`
for an emptied slot) and `count` what is put there. Heard once the
packet passed vanilla's checks (a creative player, a real slot, a valid
stack) and before the slot changes or the stack drops. Set `cancel`
and the packet is ignored. The player's state is swapped in for the
call, so `host.players().acting_player()`, `PlayerRef::tell` and the item
helpers reach them. Not heard: stacks a
creative player gets other ways (middle-click pick block, `/give`).
Server-side, for every player of the world.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn creative_slot(&self, host: &mut dyn ServerHost, event: &mut CreativeSlotEvent<'_>) -> Flow;

pub struct CreativeSlotEvent {
    pub player: u128,
    pub name: & 'a str,
    pub slot: i32,
    pub item: & 'a str,
    pub count: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `critical_hit`

NeoForge's `CriticalHitEvent`: a player's melee hit on a living
`target_kind` (`minecraft:zombie`, `minecraft:armor_stand`) that deals
damage, where `Player.attack` decides whether it is critical.
`vanilla_critical` is vanilla's answer; `critical` starts as it and may
be forced or denied (as in vanilla a critical hit prevents the sweep, so
a forced crit loses it; a denied crit loses the crit sound and
particles); `damage_multiplier` starts at 1.5 for vanilla's critical and
1.0 otherwise, and scales the damage only while `critical` ends true. Not fired for a
target that is no living entity (a dragon part) or when the hit does
no damage. Fires on the Game that runs the attack, and on the attacking
client, which only asks: once for each melee attack the local player
sends on a living entity, with `vanilla_critical` from what the client
knows; what a listener writes there changes no packet, no server
decision and nothing drawn.
Side: both.

```rust
fn critical_hit(&self, host: HostSide, event: &mut CriticalHitEvent<'_>);

pub struct CriticalHitEvent {
    pub target_kind: & 'a str,
    pub vanilla_critical: bool,
    pub critical: bool,
    pub damage_multiplier: f32,
}
```

### `entity_interact`

A player right-clicks the entity `entity` (`Entity.getId`) of type
`kind` (`minecraft:cow`) with `hand` (`Hand::Main` or `Hand::Off`), holding `stack` (none in an
empty hand): where `Player.interactOn` starts, before the entity's own
`interact` and the item's `interactLivingEntity`. Both logical sides
answer independently, once per hand, main hand before off hand.
A consuming client result ends the loop; only Success swings there.
SuccessServer and Consume consume without a client swing. Fail,
Pass and TryWithEmptyHand fall through on this entity path.
A server-only answer leaves the client's off-hand prediction unchanged.
ClientHost permits reads and local effects, not authoritative writes.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Some` to set `result`; the first mod returning `Some` wins.

```rust
fn entity_interact(&self, host: HostSide, event: &mut EntityInteractEvent<'_>) -> Option<mod_api::InteractionResult>;

pub struct EntityInteractEvent {
    pub hand: Hand,
    pub entity: i32,
    pub kind: & 'a str,
    pub stack: Option < & 'a ItemStack >,
}
```

### `entity_interact_specific`

a right-click on an entity with the point clicked: `entity_interact_specific` hears the entity, its type, the held stack and the point clicked, measured from the entity's position, before `native_interact_entity` (NeoForge's `PlayerInteractEvent.EntityInteractSpecific` counterpart); a claim swings the hand and ends the click. Server-side. Bundles need "hooks": @API:entity_interact_specific@.
Side: server.

Return `Flow::Cancel` to take it: this sets `claimed`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn entity_interact_specific(&self, host: &mut dyn ServerHost, event: &mut EntityInteractSpecificEvent<'_>) -> Flow;

pub struct EntityInteractSpecificEvent {
    pub entity: i32,
    pub kind: & 'a str,
    pub stack: Option < & 'a ItemStack >,
    pub location: [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `fill_bucket`

A player fills an empty bucket (`stack`) at `pos`: `BucketItem.use`'s
pickup branch, once `Level.mayInteract` allows it and before
`BucketPickup.pickupBlock`. Set `canceled` and the bucket does nothing.
Emptying a bucket is `bucket_empty`'s moment, not this one. Server-side,
for every player of the world (`host.players().acting_player()` says who).
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn fill_bucket(&self, host: &mut dyn ServerHost, event: &mut FillBucketEvent<'_>) -> Flow;

pub struct FillBucketEvent {
    pub stack: & 'a ItemStack,
    pub pos: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `item_crafted`

A player took a crafting grid's result (`ResultSlot.onTake`, NeoForge's
`PlayerEvent.ItemCraftedEvent`): `player` is the player's uuid, `recipe`
the recipe the grid matched (`minecraft:oak_planks`) and `stack` the
result it took, with its components. `inputs` is the grid row by row
as it was before this take used it (4 cells for an inventory's grid,
9 for a crafting table's; `None` for an empty cell): a shift-click
that crafts several times is heard once per craft, each with the grid
before that craft. It only hears: the take has
already happened. It fires for the crafting grid of an inventory or a
crafting table, on the integrated server and a dedicated server, guests
included, and not for a stonecutter's, a smithing table's or a
furnace's result. Server-side.
Side: server.

```rust
fn item_crafted(&self, host: &mut dyn ServerHost, event: &mut ItemCraftedEvent<'_>);

pub struct ItemCraftedEvent {
    pub player: u128,
    pub recipe: & 'a str,
    pub stack: & 'a ItemStack,
    pub inputs: & 'a [Option < ItemStack >],
}
```

### `item_fished`

A server player `player` (UUID) and `player_entity_id` reels in a catch:
`ItemFishedEvent` in `FishingHook.retrieve`, after fishing loot and its modifiers roll.
`fished` holds the bobber's id and position; listeners may change `drops` and set
absolute non-negative `rod_damage` (`damageRodBy`): vanilla uses 1, or 2 with the
bobber on the ground. After `player_fish`'s reel-in, before rewards. Server-side.
The final list reaches `fishing_rod_hooked`, then each stack spawns its item,
one experience orb, and its fish statistic if it belongs to `#minecraft:fishes`.
Empty stacks are removed. A cancel removes the bobber and skips the trigger,
items, experience and statistic; the rod still takes `rod_damage` last.
An emptied list without cancel gives no items, experience or statistic; the trigger
still fires with an empty list and the rod is still damaged.
An invalid `drops` write (a stack the game refuses, such as a count over the item's
maximum) discards the whole event's write-back, every listener's `cancel` and
`rod_damage` included, and logs a warning naming the hook and the conversion error.
Diverges: Sunrise lets a listener change the drop list itself; the reference lets a
listener change the stacks but not the list.
Side: server.

Every mod gets `event.drops` in order and may add, change or remove drops.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn item_fished(&self, host: &mut dyn ServerHost, event: &mut ItemFishedEvent<'_, '_>) -> Flow;

pub struct ItemFishedEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub fished: & 'a ItemFished,
    pub rod_damage: i32,
    pub drops: & 'a mut HookList < 'b , ItemStack , StackWriteError >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `item_picked_up`

`player` touches the ground item entity `item`
(`ItemEntity.playerTouch`), before its pickup delay and target are
checked: it is asked on every tick the two touch, even while the item
can't be taken. `Default` requires a live delay of exactly zero and
no target or this player as the target. Set `True` to take it despite
its delay or another player's target (a full inventory still leaves it),
or `False` to veto this pickup
attempt without changing the item's pickup delay (matching NeoForge
`ItemEntityPickupEvent.Pre`). The last mod to set it decides. The
handle reads and mutates the live ground item entity on both the host
player and guest paths. Pickup inserts from the stack captured before
Pre, without overwriting a replacement installed by the listener. Server-side.
Side: server.

```rust
fn item_picked_up(&self, host: &mut dyn ServerHost, event: &mut ItemPickedUpEvent<'_>);

pub struct ItemPickedUpEvent {
    pub player: u128,
    pub item: ItemEntityRef,
    pub can_pickup: & 'a mut TriState,
}
```

### `item_picked_up_post`

`player` picked up all or part of the stack of the ground item entity
`item` (`ItemEntity.playerTouch`, right after `Inventory.add` took some
of it), the entity `item_picked_up` named. `original` is a copy of the
stack as it lay before the pickup: changing it does nothing.
`remaining` is the part of the captured `original` that did not fit,
or `None` if it all fit. If Pre replaced the live stack, that replacement
remains on `item` unless a Post listener changes `remaining`. The amount
taken is `original`'s count less `remaining`'s. A mod that removes the
item entity meanwhile keeps it removed: no take animation, the stat and
criteria still run. Not called when `item_picked_up` refused the
pickup or the inventory took nothing; a forced `True` from
`item_picked_up` changes none of this. A creative player always takes
the whole stack. Server-side.
Side: server.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn item_picked_up_post(&self, host: &mut dyn ServerHost, event: &mut ItemPickedUpPostEvent<'_>);

pub struct ItemPickedUpPostEvent {
    pub player: u128,
    pub item: ItemEntityRef,
    pub original: & 'a ItemStack,
    pub remaining: & 'a mut Option < ItemStack >,
}
```

### `item_smelted`

`FurnaceResultSlot.checkTakeAchievements` ran at a furnace, blast
furnace or smoker's result slot with a nonzero `removeCount` (NeoForge
`PlayerEvent.ItemSmeltedEvent`): `player` is the live player handle,
`stack` lends the stack vanilla passed there (`getSmelting`), and
`amount_removed` is `removeCount` (`getAmountRemoved`). On the server it
fires with `HostSide::Server` after the furnace awards its used recipes
and pops experience (`AbstractFurnaceBlockEntity.awardUsedRecipesAndPopExperience`);
on the client it fires with `HostSide::Client` during predicted menu
clicks without awarding experience. A pickup or throw passes the taken
stack and its count; a shift-click fires once with the pre-move stack
and the count moved (`onQuickCraft`); a hotbar swap has
`removeCount == 0` so the server awards experience without firing
`item_smelted`. Both logical sides.
Side: both.

```rust
fn item_smelted(&self, host: HostSide, event: &mut ItemSmeltedEvent<'_>);

pub struct ItemSmeltedEvent {
    pub player: PlayerRef,
    pub stack: ItemStackView < 'a >,
    pub amount_removed: u32,
}
```

### `item_toss`

`ItemTossEvent`: `player` tosses the item entity `item` (`Player.drop`: the drop key, a menu's throw, what no longer fits in the inventory), not what scatters when they die. The entity is made, with its thrower, but has not joined the level yet: its handle reads and changes the whole stack, the pickup delay and the target, and those changes stay. Set `canceled` and it never joins the level; the items are already out of the inventory and are lost. A canceled toss awards no drop statistic, as vanilla awards one only when an item entity came of it. Server-side. Diverges from upstream: replaces the listen-only `item_dropped`, which fired for the drop key and menu throws only.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn item_toss(&self, host: &mut dyn ServerHost, event: &mut ItemTossEvent) -> Flow;

pub struct ItemTossEvent {
    pub player: u128,
    pub item: ItemEntityRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `left_click_block`

A player left-clicks the block `state` at `pos`, `face` the face hit
(`[0, 1, 0]` is the top): where `ServerPlayerGameMode.handleBlockBreakAction`
takes a dig's start, after its reach, spawn protection and world border
checks, before `Block.attack` (a note block plays) or a creative break.
Set `canceled` to ignore the click: the block isn't attacked, dug or
broken on the server, and the player's client gets it back (its own
predicted crack still shows to the clicking player). Server-side, for
every player of the world (the helpers read the acting one).
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn left_click_block(&self, host: &mut dyn ServerHost, event: &mut LeftClickBlockEvent) -> Flow;

pub struct LeftClickBlockEvent {
    pub pos: [i32 ; 3],
    pub face: [i32 ; 3],
    pub state: BlockState,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `left_click_empty`

The local player left-clicks empty space, with any main-hand stack.
Client-side only; the server does not receive this event.
Side: client.

```rust
fn left_click_empty(&self, host: &mut dyn ClientHost, event: &mut LeftClickEmptyEvent);

pub struct LeftClickEmptyEvent {
}
```

### `permissions_changed`

NeoForge's `PermissionsChangedEvent`: the operator list is about to give player
`player` (`name`) the permission level `new` in place of `old`, through `PlayerList.op`
(`/op`, the console's `op`, the management API's `operators/add` and `operators/set`)
or `PlayerList.deop` (`/deop` and the same on the console and the management API;
`new` is then `All`). Set `cancel` and the list keeps the old level. The player need
not be online: `player_entity_id` is their server entity id when they are. Clearing
the list (`operators/clear`) is not a call to either, as in vanilla. Dedicated
servers only; a single-player world has no operator list. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn permissions_changed(&self, host: &mut dyn ServerHost, event: &mut PermissionsChangedEvent<'_>) -> Flow;

pub struct PermissionsChangedEvent {
    pub player: u128,
    pub player_entity_id: Option < i32 >,
    pub name: & 'a str,
    pub old: PermissionLevel,
    pub new: PermissionLevel,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `pickup_xp`

Before `player` picks up `orb` in `dimension` (`ExperienceOrb.playerTouch`,
NeoForge's `PlayerXpEvent.PickupXp`). Fires only when `takeXpDelay` is 0.
`orb` is the live [`ExperienceOrbRef`] handle—there is no separate snapshot
copy, so reads (`value`, `count`, `age`) and writes (`set_value`, `set_count`,
`set_age`, or `orb.entity().kill(host)`) act on the live orb immediately and
later listeners observe earlier edits. `set_value` keeps vanilla's signed
`int` (`DATA_VALUE`) semantics (zero and negative values repair nothing and
award no XP; a surviving orb persists `Value` as a signed short); `set_count`
enforces vanilla's `ExtraCodecs.POSITIVE_INT` (`1..=i32::MAX`) and returns
`Err(ExperienceOrbWriteError::InvalidCount)` without mutating the orb otherwise.
Canceling (`Flow::Cancel`) skips the pickup continuation (`takeXpDelay` stays
0, no take/sound, no Mending/XP award, and no count decrement), leaving any
writes already made through `orb` in place. Otherwise, if `orb` is still
resident, pickup runs in vanilla `ExperienceOrb.playerTouch` order: sets
`takeXpDelay` to 2, takes the orb, repairs Mending and awards remaining
positive XP, then decrements `count` and discards at 0.
Server-side. Diverges from upstream: renamed from `experience_orb_pickup`, to
NeoForge's `PlayerXpEvent.PickupXp`.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn pickup_xp(&self, host: &mut dyn ServerHost, event: &mut PickupXpEvent<'_>) -> Flow;

pub struct PickupXpEvent {
    pub player: u128,
    pub dimension: & 'a str,
    pub orb: ExperienceOrbRef,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_advancement_done`

A server player completed an advancement, after progress was recorded.
Side: server.

```rust
fn player_advancement_done(&self, host: &mut dyn ServerHost, event: &mut PlayerAdvancementDoneEvent<'_>);

pub struct PlayerAdvancementDoneEvent {
    pub player: u128,
    pub name: & 'a str,
    pub advancement: & 'a str,
}
```

### `player_advancement_progress`

A criterion of a server player's advancement was granted or revoked, after its progress changed
and before any completion rewards. A grant or revoke that changes nothing is not heard.
`progress` is an owned snapshot of every criterion (including its stored grant date),
the requirement groups and their completion at this exact mutation. It belongs to
the mutated progress, including first-tick and reload grants queued by the server hub.
During a nested player turn, a suspended player's hub record may contain displaced
progress. A listener may retain a clone; later mutations do not change the snapshot.
Side: server.

```rust
fn player_advancement_progress(&self, host: &mut dyn ServerHost, event: &mut PlayerAdvancementProgressEvent<'_>);

pub struct PlayerAdvancementProgressEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub advancement: & 'a str,
    pub criterion: & 'a str,
    pub progress_type: ProgressType,
    pub progress: & 'a AdvancementProgress,
}
```

### `player_arm_swing`

A guest's arm swing was handled by the server. `hand` is `mainhand`. Server-side.
Side: server.

```rust
fn player_arm_swing(&self, host: &mut dyn ServerHost, event: &mut PlayerArmSwingEvent<'_>);

pub struct PlayerArmSwingEvent {
    pub player: u128,
    pub name: & 'a str,
    pub hand: & 'a str,
}
```

### `player_attack_cooldown_reset`

A server player reset their attack strength by swinging (`handlePunch`). The swing and reset
have already happened. The player's state is not swapped in. Server-side.
Side: server.

```rust
fn player_attack_cooldown_reset(&self, host: &mut dyn ServerHost, event: &mut PlayerAttackCooldownResetEvent<'_>);

pub struct PlayerAttackCooldownResetEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_bed_enter`

A server player is about to enter a bed after the sleep checks pass. Set `cancel` to keep them
out. The player's state is swapped in.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_bed_enter(&self, host: &mut dyn ServerHost, event: &mut PlayerBedEnterEvent<'_>) -> Flow;

pub struct PlayerBedEnterEvent {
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

### `player_bed_leave`

`PlayerWakeUpEvent`: a server player is getting out of the bed at
`pos` (`Player.stopSleepInBed`), heard first, while they still read
as sleeping there. `wake_immediately` is vanilla's flag for skipping
the wake-up fade: generic stop-sleeping, death and bed-missing wakes
pass true; morning, explicit leave and bed-rule refusal pass false.
`update_level` is false for morning, true for those individual wakes.
Side: server.

```rust
fn player_bed_leave(&self, host: &mut dyn ServerHost, event: &mut PlayerBedLeaveEvent<'_>);

pub struct PlayerBedLeaveEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub wake_immediately: bool,
    pub update_level: bool,
}
```

### `player_break_speed`

A player's destroy speed for the block at `pos` may be changed or canceled.
A client without this mod predicts vanilla destroy speed; the server remains authoritative
and corrects the resulting block-breaking progress.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_break_speed(&self, host: HostSide, event: &mut PlayerBreakSpeedEvent) -> Flow;

pub struct PlayerBreakSpeedEvent {
    pub player: u32,
    pub pos: [i32 ; 3],
    pub state: u32,
    pub original_speed: f32,
    pub new_speed: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_brewed_potion`

A server player took `stack` from a brewing stand bottle slot
(`BrewingStandMenu.PotionSlot.onTake`): `player` is their UUID and
`player_entity_id` their network id.
Side: server.

```rust
fn player_brewed_potion(&self, host: &mut dyn ServerHost, event: &mut PlayerBrewedPotionEvent<'_>);

pub struct PlayerBrewedPotionEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub stack: & 'a ItemStack,
}
```

### `player_bucket_entity`

A server player caught a mob in a bucket, after it was removed and the filled bucket was given.
Server-side.
Side: server.

```rust
fn player_bucket_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerBucketEntityEvent<'_>);

pub struct PlayerBucketEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: i32,
    pub entity: & 'a str,
}
```

### `player_bundle_item_select`

A server player selected a bundle item in `slot` at `index`. The guest's
state is not swapped in during packet handling.
Side: server.

```rust
fn player_bundle_item_select(&self, host: &mut dyn ServerHost, event: &mut PlayerBundleItemSelectEvent<'_>);

pub struct PlayerBundleItemSelectEvent {
    pub player: u128,
    pub name: & 'a str,
    pub slot: i32,
    pub index: i32,
}
```

### `player_change_beacon_effect`

A server player changed a beacon's selected effects, after they were stored. Each selected
effect is an `Option<EffectKey>`; None means no effect. Server-side.
Side: server.

```rust
fn player_change_beacon_effect(&self, host: &mut dyn ServerHost, event: &mut PlayerChangeBeaconEffectEvent<'_>);

pub struct PlayerChangeBeaconEffectEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub primary: Option < EffectKey >,
    pub secondary: Option < EffectKey >,
}
```

### `player_changed_dimension`

`player` (`name`) changed dimension (NeoForge's
`PlayerChangedDimensionEvent`): `from` and `to` are dimension ids
(`minecraft:overworld`, `minecraft:the_nether`, `minecraft:the_end`).
Fires once a cross-dimension teleport lands: a Nether or End portal
(including travel on a vehicle and later End portal exits), or a
command such as `/execute in ... run tp`. The destination level is in
place and the player's state is swapped in, so `host.players().acting_player()`
and `PlayerRef::tell` reach them. Runs on the logical server, not the client.
Does not fire for a move within a level, a player who leaves before
arrival, or a replacement created by respawn, even in another level.
Use `player_respawned` for respawns after death or after the End credits.
Side: server.

```rust
fn player_changed_dimension(&self, host: &mut dyn ServerHost, event: &mut PlayerChangedDimensionEvent<'_>);

pub struct PlayerChangedDimensionEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: & 'a str,
    pub to: & 'a str,
}
```

### `player_client_loaded_world`

A server player finished loading the world around them after joining, respawning or changing
dimension. The guest's state is not swapped in. Server-side.
Side: server.

```rust
fn player_client_loaded_world(&self, host: &mut dyn ServerHost, event: &mut PlayerClientLoadedWorldEvent<'_>);

pub struct PlayerClientLoadedWorldEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_clone`

A player's data was copied to their new player (NeoForge's
`PlayerEvent.Clone`, from `ServerPlayer.restoreFrom`): `was_death` is
true after a death, false when they left the End after the credits
(`respawn` with `keepAllPlayerData`). `original` is a direct,
callback-scoped loan ([`OriginalPlayer`]) of the retained original
player, enforced at compile time so it cannot outlive the hook. It
supports attachment reads on the old player without default insertion.
Saved values decode once, and cache writes, explicit writes and removals
are journaled to `host.transaction` without touching the replacement.
It also provides `with_inventory` over the 43-slot
vanilla inventory, `persistent_data`, health, experience, active
effects, position, source dimension and source level. `player` is the
replacement's UUID, already assigned its final level, including any
`player_respawn_position` redirect. Heard after removal of the old
player's menus and after the data copy, before placement or bulk
attachment publication. On both routes an installed descriptor must have
a persistence codec to copy; on death it must also opt in. Saved data for
absent packages remains opaque and uses its stored flag on death.
Old bulk tokens are stale. Not cancellable.
Side: server.

```rust
fn player_clone(&self, host: &mut dyn ServerHost, event: &mut PlayerCloneEvent<'_>);

pub struct PlayerCloneEvent {
    pub player: u128,
    pub name: & 'a str,
    pub was_death: bool,
    pub original: mod_api :: OriginalPlayer < 'a >,
}
```

### `player_command`

A command a player typed (NeoForge's `CommandEvent`, before
`Commands.performCommand` runs it), without its slash: any command,
vanilla's and the mods' own, also one the player may not run. Set
`canceled` to stop it: nothing runs and nothing is answered but the
lines pushed to `replies`, which go to the player as system chat.
No player's state is swapped in and the server's player list is busy
with this one, so `PlayerRef::tell` and the other player helpers
reach nobody here: answer through `replies`. Once for each command a
player sends, on a server, and for each line of a quiet command batch
(`sunrise:quiet_commands`, whose replies are dropped). A command the
server refuses before reading it (unsigned chat arguments, the chat
rate limit) never reaches it.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn player_command(&self, host: &mut dyn ServerHost, event: &mut PlayerCommandEvent<'_, '_>) -> Flow;

pub struct PlayerCommandEvent {
    pub player: u128,
    pub name: & 'a str,
    pub command: & 'a str,
    pub replies: & 'a mut HookList < 'b , Text , TextFormError >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_commands_sent`

Filter the command tree just before it is sent to a live server player,
including on join, on respawn, on dimension changes and on command refresh.
Use `player` with the host to read the recipient and `tree.hide_where(...)`
to select roots to omit from the permission-filtered tree. Aliases that
redirect to removed commands are omitted too. This only changes command
highlighting and completion on that client; it does not prevent execution. A client
parses the tree it receives to find the arguments it must sign (NeoForge's
`ClientPacketListener.sendCommand` does the same with the client command tree), so
hiding a root that has signable arguments (`msg`, `say`, `me`, `teammsg`) leaves the
player's client unable to sign them: it sends the command unsigned, and a server that
enforces secure chat refuses it. Hide such a root only where that is acceptable; the
server's signature enforcement is not relaxed.
At join the handle has connection data before appearing in online player lists.
A permission update exposes the new level; cross-dimension travel exposes the
source dimension and position until the command tree has been sent.
Side: server.

Return `Some` to give one answer, or `None` to abstain. The game collects each mod's answer in order.

```rust
fn player_commands_sent(&self, host: &dyn Host, event: &mut PlayerCommandsSentEvent<'_>) -> Option<CommandTreeSelection>;

pub struct PlayerCommandsSentEvent {
    pub player: PlayerRef,
    pub tree: CommandTreeFilter < 'a >,
}
```

### `player_container_close`

`player` closed the `menu_type` that `player_container_open` told
of (NeoForge's `PlayerContainerEvent.Close`, posted in
`ServerPlayer.doCloseContainer` after the menu's `removed` and state
transfer, before `containerMenu` resets to the player's inventory menu):
they closed it, walked out of reach, died, changed level, or another menu
opened. On disconnect, `PlayerList.remove` posts `player_logged_out`
before `Player.remove` closes the menu. Once for each open; also told
when the server stops, as each remaining player's menu closes before the player is saved,
and a menu a listener opens during that close or save is not published. `menu`
is the closing menu handle, still valid during this call with the same
support boundary as `player_container_open` (`None` for crafting tables,
merchants, workstations, lecterns and mount inventories), and stale once
the hook returns. The menu's `removed` cleanup has already run: the
cursor stack was returned to inventory or dropped, block/vehicle
containers have closed, and any menu-owned transient slots have been
detached. State swapped in, when the player has a body. Server-side.
Side: server.

```rust
fn player_container_close(&self, host: &mut dyn ServerHost, event: &mut PlayerContainerCloseEvent<'_>);

pub struct PlayerContainerCloseEvent {
    pub player: PlayerRef,
    pub menu_type: & 'a str,
    pub pos: Option < [i32 ; 3] >,
    pub menu: Option < mod_api :: MenuRef >,
}
```

### `player_container_open`

`player` (`name`) opened a menu (NeoForge's `PlayerContainerEvent.Open`,
posted when `ServerPlayer.openMenu` sets the new `containerMenu`): any
menu, vanilla or a mod's. `menu_type` is the menu type's name
(`minecraft:generic_9x3`, `minecraft:furnace`, `minecraft:merchant`,
`minecraft:crafting`, `minecraft:lectern`, a mod's own), `pos` the
block it is of in `dimension` (none for a trade, a vehicle's, a mod's
native menu or a mount's inventory, which has no menu type in vanilla
and is told as `sunrise:mount_inventory`). The player's own inventory
is not one, nor is failed construction. Heard synchronously after construction, the open packet
is queued and full contents sent, with the new menu already current.
Replacing a menu follows its close; even inside one tick, open precedes
`player_container_close`. `menu` is the current menu handle, valid during this call,
as returned by `PlayerRef::container_menu`. It is `None` for unsupported menus such
as crafting tables, merchants, workstations, lecterns and mount inventories.
A supported menu keeps its handle when backing indices are permanently excluded;
its slot methods still refuse those indices.
The player's state is swapped in. Server-side.
Side: server.

```rust
fn player_container_open(&self, host: &mut dyn ServerHost, event: &mut PlayerContainerOpenEvent<'_>);

pub struct PlayerContainerOpenEvent {
    pub player: u128,
    pub name: & 'a str,
    pub dimension: & 'a str,
    pub menu_type: & 'a str,
    pub pos: Option < [i32 ; 3] >,
    pub menu: Option < mod_api :: MenuRef >,
}
```

### `player_deep_sleep`

A server player has slept for 100 ticks in a bed and now counts as deeply asleep for the
night-skip check.
Side: server.

```rust
fn player_deep_sleep(&self, host: &mut dyn ServerHost, event: &mut PlayerDeepSleepEvent<'_>);

pub struct PlayerDeepSleepEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_destroy_item`

The player's item was used up or broke. `original` is the complete
stack before the use or durability loss, including count, damage and
components. `hand` is the hand it was in, or None for worn equipment
and ammunition consumed from the inventory. `player` and
`player_entity_id` identify the acting player, including the local host.
Listen only, after consumption or the break has applied and before a
use remainder is installed. A mining break notifies after block drops.
Both sides hear their own actions; the client does not report a break
inferred from an equipment status packet. Partial consumption, refused
actions and creative use that preserves the stack do not fire.
Side: both.

```rust
fn player_destroy_item(&self, host: HostSide, event: &mut PlayerDestroyItemEvent<'_>);

pub struct PlayerDestroyItemEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub original: & 'a ItemStack,
    pub hand: Option < Hand >,
}
```

### `player_destroyed_block`

A player's break removed the block `state` from `pos`: the
`Block.destroy(level, pos, state)` call `ServerPlayerGameMode.destroyBlock` makes only
after `Level.removeBlock` succeeded, before a creative player's return and `playerDestroy`'s
drops. `state` is the block the removal took out, read just before it: what
`playerWillDestroy` left there (a cracked decorated pot; a disarmed tripwire, where vanilla
passes `Block.destroy` the armed one) or what a `break_block` listener put there.
`block_entity` is the saved data of the block entity that stood at `pos`
(`BlockEntity.saveWithoutMetadata`, read with `state`), none for a block without one;
the entity itself is gone from the level by now, so a live handle would be stale. The
level is writable. On the server, for every player of the world: the helpers read the
acting one. Not heard for a break `break_block` canceled, nor for a break the level
makes (a piston, water, an explosion).

Also heard on the breaking client, as a `HostSide::Client`: the
`Block.destroy` call `MultiPlayerGameMode.destroyBlock` makes right after the local
player's predicted removal succeeded, for local effects only (particles, sounds), with no
authoritative writes. There `state` is vanilla's `oldState`, the block read before
`playerWillDestroy`, where the server's is what `playerWillDestroy` left, and
`block_entity` is always none: the client holds no saved data of the server's. It is not
heard on the client for another player's break, nor for a prediction that was refused.
A listener that must stay server-only matches `HostSide::Server`.
Side: both.

```rust
fn player_destroyed_block(&self, host: HostSide, event: &mut PlayerDestroyedBlockEvent);

pub struct PlayerDestroyedBlockEvent {
    pub pos: [i32 ; 3],
    pub state: BlockState,
    pub block_entity: Option < Compound >,
}
```

### `player_edit_book`

A server player's book edit or signing packet is about to be applied. `pages` is its page
count; `signing` means the packet has a title. Set `cancel` to drop the edit.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_edit_book(&self, host: &mut dyn ServerHost, event: &mut PlayerEditBookEvent<'_>) -> Flow;

pub struct PlayerEditBookEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pages: i32,
    pub signing: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_egg_throw`

A server player threw an egg, after its projectile was launched and the use was applied.
Server-side.
Side: server.

```rust
fn player_egg_throw(&self, host: &mut dyn ServerHost, event: &mut PlayerEggThrowEvent<'_>);

pub struct PlayerEggThrowEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_elytra_boost`

A server player used a firework rocket to boost while gliding, after the rocket was launched
and consumed. Server-side.
Side: server.

```rust
fn player_elytra_boost(&self, host: &mut dyn ServerHost, event: &mut PlayerElytraBoostEvent<'_>);

pub struct PlayerElytraBoostEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_enchant_item`

A server player enchanted `item` at an enchanting table
(`EnchantmentMenu.clickMenuButton`): `enchantments` are the ones it was
given, in order, as (id, level). `item` is the enchanted stack (an
enchanted book for a book). Fires after the levels are paid, before
`enchant_item`. Server-side.
Side: server.

```rust
fn player_enchant_item(&self, host: &mut dyn ServerHost, event: &mut PlayerEnchantItemEvent<'_>);

pub struct PlayerEnchantItemEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub item: & 'a ItemStack,
    pub enchantments: & 'a [(std :: sync :: Arc < str > , u32)],
}
```

### `player_exp_cooldown_change`

A server player's XP orb pickup cooldown changed to `ticks`. It is
reported after the value changes. Server-side.
Side: server.

```rust
fn player_exp_cooldown_change(&self, host: &mut dyn ServerHost, event: &mut PlayerExpCooldownChangeEvent<'_>);

pub struct PlayerExpCooldownChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub ticks: u32,
}
```

### `player_fish`

A server player's fishing rod, with `state`: 0 the cast
(`FishingRodItem.use` throwing the bobber), 1 a fish biting
(`FishingHook.catchingFish`), 2 the reel-in of a bite, which gives the
catch, 3 the reel-in with nothing on the line, 4 the reel-in of a
bobber hooked to an entity or item (like Bukkit's `PlayerFishEvent`;
NeoForge's `ItemFishedEvent` is later, in `FishingHook.retrieve`). Set `cancel` on the cast and nothing
is thrown; on a bite the fish gets away and the wait starts over; on
a reel-in (2 to 4) nothing happens, the bobber stays out and the rod
takes no wear. The bobber ending by itself (too far, the rod put
away, the owner dying), nor the host of a LAN world's rod. The
player's state is swapped in, so `host.players().acting_player()`, `PlayerRef::tell`
and the item helpers reach them. Once for each cast, bite and reel-in,
on a server.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_fish(&self, host: &mut dyn ServerHost, event: &mut PlayerFishEvent<'_>) -> Flow;

pub struct PlayerFishEvent {
    pub player: u128,
    pub name: & 'a str,
    pub state: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_flower_pot_manipulate`

A server player put a plant into a flower pot, after the potted block state was stored and the
item consumed. `plant` is the item id and `pos` the pot position. Server-side.
Side: server.

```rust
fn player_flower_pot_manipulate(&self, host: &mut dyn ServerHost, event: &mut PlayerFlowerPotManipulateEvent<'_>);

pub struct PlayerFlowerPotManipulateEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub plant: & 'a str,
}
```

### `player_flyable_fall`

NeoForge's `PlayerFlyableFallEvent`: server player `player` (`name`) landed after
falling `distance` blocks at damage multiplier `multiplier` while allowed to fly (a
creative or spectator player walking), so `Player.causeFallDamage` returned early
and nothing was hurt. Listen only. Once for each landing, after the fall's
block reaction. The player's state is swapped in. Server-side.
Side: server.

```rust
fn player_flyable_fall(&self, host: &mut dyn ServerHost, event: &mut PlayerFlyableFallEvent<'_>);

pub struct PlayerFlyableFallEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub distance: f64,
    pub multiplier: f32,
}
```

### `player_game_mode_changed`

A server player's game mode is about to change (NeoForge's
`PlayerChangeGameModeEvent`): from `from` to `to`, both the shared
`GameMode` used by commands and `PlayerRef`. `player` is the UUID and
`name` the name. Heard for
the `/gamemode` command, the F3+F4 switcher's packet and a hardcore
world's respawn into spectator, once for each change to a different
mode; not for the world's default mode a player joins with. Set `to`
to send the player to another mode instead: listeners run in order and
each sees the mode the one before left. Return `Flow::Cancel`, or
leave `to` at the player's current mode, and the player keeps their
mode (nothing is sent, the command counts it as no change); the
command's message names the mode it asked for, as vanilla's does. For a change the game makes inside
a player's turn their state is swapped in; for the hardcore respawn
it is not.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_game_mode_changed(&self, host: &mut dyn ServerHost, event: &mut PlayerGameModeChangedEvent<'_>) -> Flow;

pub struct PlayerGameModeChangedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: GameMode,
    pub to: & 'a mut GameMode,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_handshake`

A login or allowed transfer reached the server, after the transfer and network
protocol checks and before the login hello, authentication, or admission.
Runs once on the server thread. There is no player or profile yet.

`requested_host` is untrusted text, including any suffix after a NUL. Each listener
sees the previous accepted rewrite; an allowed login keeps the final text verbatim,
and `PlayerRef::virtual_host` reports it up to its first NUL.
The 255 UTF-16 code-unit limit from `ClientIntentionPacket` and
`Utf8String.read` applies only to decoding, not to a listener's rewrite.
`requested_port`, `protocol_version` and `peer_ip` are the handshake's own values: each
listener gets its own event with them, so no listener changes what the next one reads.
`peer_ip` is the numeric transport address without a port, or `None` for an
integrated server's memory connection. Rewriting the host does not change the
peer address or bypass the normal login checks.

Set `cancelled` to refuse login. The connection receives a login disconnect with
`reason`, or the standard localized "Disconnected" text if the reason is unset,
fails Text serialization validation, or is too long for the login disconnect's
reason string (`ClientboundLoginDisconnectPacket`).
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_handshake(&self, host: &mut dyn ServerHost, event: &mut PlayerHandshakeEvent<'_>) -> Flow;

pub struct PlayerHandshakeEvent {
    pub requested_host: & 'a mut String,
    pub requested_port: u16,
    pub protocol_version: i32,
    pub peer_ip: Option < & 'a str >,
    pub reason: & 'a mut Option < Text >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_harvest_check`

A player's ability to harvest the block at `pos` may be changed.
Side: both.

Every mod gets `event.can_harvest` in order and may add, change or remove can_harvest.

```rust
fn player_harvest_check(&self, host: HostSide, event: &mut PlayerHarvestCheckEvent);

pub struct PlayerHarvestCheckEvent {
    pub player: u32,
    pub pos: [i32 ; 3],
    pub state: u32,
    pub can_harvest: bool,
}
```

### `player_heart_type`

Which hearts the local player's health bar draws this frame (NeoForge's
`PlayerHeartTypeEvent`, from `Hud.HeartType.forPlayer`): `kind` comes in as vanilla's pick
(poisoned, else withered, else frozen when fully frozen, else normal); set it to draw
another kind. This runs inside the vanilla `minecraft:player_health` body, after
`gui_layer_pre`. A canceled or replaced layer does not fire this hook, and a wrapper
fires it only by drawing the vanilla body. Only the heart sprites change, not the
layout or the separate armour, food, vehicle-health or air layers. Client-side.
Side: client.

```rust
fn player_heart_type(&self, host: &mut dyn ClientHost, event: &mut PlayerHeartTypeEvent<'_>);

pub struct PlayerHeartTypeEvent {
    pub kind: & 'a mut mod_api :: client :: hud_layout :: HeartKind,
}
```

### `player_input`

A guest sent the server's current `PlayerInput` flags, after they were applied to the hub. The guest's state is swapped in. Server-side.
Side: server.

```rust
fn player_input(&self, host: &mut dyn ServerHost, event: &mut PlayerInputEvent<'_>);

pub struct PlayerInputEvent {
    pub player: u128,
    pub name: & 'a str,
    pub flags: i32,
}
```

### `player_insert_lectern_book`

A server player inserted a book into a lectern, after the block entity and inventory changed.
`book` is the item id. Server-side.
Side: server.

```rust
fn player_insert_lectern_book(&self, host: &mut dyn ServerHost, event: &mut PlayerInsertLecternBookEvent<'_>);

pub struct PlayerInsertLecternBookEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub book: & 'a str,
}
```

### `player_inventory_changed`

`player_inventory_changed(player, stacks)`: a server player's inventory changed, at the moment vanilla's `InventoryChangeTrigger` is checked (the per-tick check found another item or count in a slot), heard before any criterion and whether or not the tree has `inventory_changed` advancements. `stacks` are the 41 slots in `Inventory` numbering: 0..36 the main inventory (0..9 the hotbar), 36..40 the armour (feet, legs, chest, head), 40 the off hand. It also fires at a player's first check after joining, so a mod sees what they log in with. The player's state is swapped in, so the helpers read that player. Single player, LAN guests and a dedicated server's players; never on a client of a remote server. Quest, collection and 'obtain an item' mods need it instead of polling every inventory. Bundles need "hooks": @API:player_inventory_changed@.
Side: server.

```rust
fn player_inventory_changed(&self, host: &mut dyn ServerHost, event: &mut PlayerInventoryChangedEvent<'_>);

pub struct PlayerInventoryChangedEvent {
    pub player: u128,
    pub stacks: & 'a [Option < ItemStack >],
}
```

### `player_item_cooldown`

An item cooldown is about to start for a server player. `item` is the item id and `ticks` its
duration. The player's state is not swapped in. Set `cancel` to skip starting the cooldown.
Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_item_cooldown(&self, host: &mut dyn ServerHost, event: &mut PlayerItemCooldownEvent<'_>) -> Flow;

pub struct PlayerItemCooldownEvent {
    pub player: u128,
    pub name: & 'a str,
    pub item: & 'a str,
    pub ticks: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_item_frame_change`

A server player changed an item frame after its contents or rotation changed. `action` is
`put`, `rotate`, `remove_item` or `break`; `item` is empty when no item remains, and `rotation`
is the resulting step. Server-side.
Side: server.

```rust
fn player_item_frame_change(&self, host: &mut dyn ServerHost, event: &mut PlayerItemFrameChangeEvent<'_>);

pub struct PlayerItemFrameChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: u32,
    pub action: & 'a str,
    pub item: & 'a str,
    pub rotation: u8,
}
```

### `player_item_mend`

Mending repaired a server player's item with experience from an orb. `repair` is durability
restored and `experience` is the orb's value. Server-side.
Side: server.

```rust
fn player_item_mend(&self, host: &mut dyn ServerHost, event: &mut PlayerItemMendEvent<'_>);

pub struct PlayerItemMendEvent {
    pub player: u128,
    pub name: & 'a str,
    pub item: & 'a str,
    pub repair: u32,
    pub experience: u32,
}
```

### `player_item_smithed`

`PlayerEvent.ItemSmithedEvent`: a server player took `result` from a
smithing table (`SmithingMenu.onTake`, or `onQuickCraft` for a
shift-click): `player` is their UUID and `player_entity_id` their
network id, `inputs` the template, base and addition as they were
before the take used them (`None` for an empty slot). It comes once the click is done, so the
menu already holds the used inputs, but before the table sounds.
Server-side.
Side: server.

```rust
fn player_item_smithed(&self, host: &mut dyn ServerHost, event: &mut PlayerItemSmithedEvent<'_>);

pub struct PlayerItemSmithedEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub inputs: & 'a [Option < ItemStack > ; 3],
    pub result: & 'a ItemStack,
}
```

### `player_kicked`

A network or fake guest was kicked, after the hub recorded the rendered `reason`. The guest's state is
swapped in unless they were already removed in the same poll.
Side: server.

```rust
fn player_kicked(&self, host: &mut dyn ServerHost, event: &mut PlayerKickedEvent<'_>);

pub struct PlayerKickedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub reason: & 'a str,
}
```

### `player_lectern_page_change`

A server player changed the page of a lectern, after its page and redstone pulse changed.
`page` is the zero-based new page. Server-side.
Side: server.

```rust
fn player_lectern_page_change(&self, host: &mut dyn ServerHost, event: &mut PlayerLecternPageChangeEvent<'_>);

pub struct PlayerLecternPageChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub page: i32,
}
```

### `player_level_change`

A server player's experience level actually changed. A signed point grant
reports once after it finishes, not once per level; level grants/debits and
`ServerPlayer.setExperienceLevels` report their applied changes too. A
canceled grant or a write of the same value is not reported.
Side: server.

```rust
fn player_level_change(&self, host: &mut dyn ServerHost, event: &mut PlayerLevelChangeEvent<'_>);

pub struct PlayerLevelChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: i32,
    pub to: i32,
}
```

### `player_load_from_file`

A player was loaded from the world's save (NeoForge's
`PlayerEvent.LoadFromFile`, `PlayerList.loadPlayerData`): their `.dat`
has been read and applied, and they are not placed in a level yet.
`directory` is the world's player directory (`players/data`): a mod
reads its own file there, named `<uuid>.<suffix>` as
`getPlayerFile(suffix)` names it. Heard once for each join, for the
owner of an integrated server as for anyone else, on a server, with no
player's state swapped in. Not cancellable.
Side: server.

```rust
fn player_load_from_file(&self, host: &mut dyn ServerHost, event: &mut PlayerLoadFromFileEvent<'_>);

pub struct PlayerLoadFromFileEvent {
    pub player: u128,
    pub name: & 'a str,
    pub directory: & 'a std :: path :: Path,
}
```

### `player_logged_in`

`player` (`name`) joined the game (NeoForge's
`PlayerLoggedInEvent`): placed in the world and listed in
`host.players().server_players()`, so `PlayerRef::send_payload` reaches them.
Once a join, with no player's state swapped in. Server-side.
Side: server.

```rust
fn player_logged_in(&self, host: &mut dyn ServerHost, event: &mut PlayerLoggedInEvent<'_>);

pub struct PlayerLoggedInEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_logged_out`

`player` (`name`) left the game (NeoForge's `PlayerLoggedOutEvent`), by
any path: a lost connection, a kick, the server stopping or failing.
Once for each player `player_logged_in` told of, and also for a kicked
fake player without a preceding login. Silent `remove_fake` sends no logout.
A real player is still in `host.players().server_players()` at `PlayerList.remove`
entry, before their menu closes. A listener's edits persist only on leaves this server
saves; a completed proxy hand-over or a crash writes no logout save. Only when the
server stops can a player still get a last message. A kicked fake has already left the
list and is not saved.
Server-side.
Side: server.

```rust
fn player_logged_out(&self, host: &mut dyn ServerHost, event: &mut PlayerLoggedOutEvent<'_>);

pub struct PlayerLoggedOutEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_login`

A player whose login the server has accepted (NeoForge's
`PlayerNegotiationEvent` stage): the name, whitelist, ban and
server-full checks have passed and the player holds a place, but their
saved state is not loaded and they are not placed in a level yet. Set
`cancel` to refuse them: they are disconnected with `reason` (a plain
"Disconnected" if it is left unset) and nothing else of the join (the
join message, `player_logged_in`) happens. Once for each player
who joins, on a server. The player is not placed yet and their client
has no world to show a message in, so no player's state is swapped in
and `PlayerRef::tell` reaches nobody: the refusal `reason` is the answer.
The checks that need no mod (name, whitelist, bans, a full server,
the proxy's forwarding) refuse earlier, on the connection, and this
hook does not hear those players.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn player_login(&self, host: &mut dyn ServerHost, event: &mut PlayerLoginEvent<'_>) -> Flow;

pub struct PlayerLoginEvent {
    pub player: u128,
    pub name: & 'a str,
    pub reason: & 'a mut Option < Text >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_login_profile`

The properties of an admitted login's profile, before `LoginFinished` sends them
(`ServerLoginPacketListenerImpl.finishLoginAndWaitForClient`): the name, ban,
whitelist, capacity and duplicate-player checks have passed; configuration and
`player_login` come after. `properties` starts with the login's own, signed `textures`
included when there are some, and none for an ordinary offline login; each mod gets
the list the mods before it left, and the final list goes to login success and to the
player's profile in the player list. The UUID and name are read-only, the login can't be
refused here, and the hook can't wait for a profile lookup.

The final list must fit the packet (`ByteBufCodecs.GAME_PROFILE_PROPERTIES`): at most 16
properties, names of at most 64 UTF-16 units, values of at most 32767 and signatures of
at most 1024. A list that doesn't is refused whole, with a warning, and the login keeps
its own properties. On an integrated server, the owner's empty list is still filled from
the owner's own profile when that fetch answers later. Once for each login, on a server
opened to players.
Side: server.

Every mod gets `event.properties` in order and may add, change or remove properties.

```rust
fn player_login_profile(&self, host: &mut dyn ServerHost, event: &mut PlayerLoginProfileEvent<'_>);

pub struct PlayerLoginProfileEvent {
    pub player: u128,
    pub name: & 'a str,
    pub properties: & 'a mut Vec < mod_api :: AccountProfileProperty >,
}
```

### `player_loom_pattern_select`

A server player selected a loom pattern, after the loom menu accepted the button. `pattern` is
the zero-based button index. Server-side.
Side: server.

```rust
fn player_loom_pattern_select(&self, host: &mut dyn ServerHost, event: &mut PlayerLoomPatternSelectEvent<'_>);

pub struct PlayerLoomPatternSelectEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pattern: i32,
}
```

### `player_map_filled`

A server player filled an empty map, after the filled map and its saved data were created.
Server-side.
Side: server.

```rust
fn player_map_filled(&self, host: &mut dyn ServerHost, event: &mut PlayerMapFilledEvent<'_>);

pub struct PlayerMapFilledEvent {
    pub player: u128,
    pub name: & 'a str,
    pub map_id: i32,
}
```

### `player_move`

A player's movement report is about to be applied: they would move from
`from` to `to`, or turn from `from_rotation` to `to_rotation` (`[yaw,
pitch]`). Heard once for each validated report whose position or
rotation differs from the player's last reported location, after the
server's own validation and before the report is committed. That
location is kept on the player's connection, apart from the accepted
position: it is the position given to the listener before it runs, and
the destination of every server-side teleport (a join, a teleport in the
level, a level change, a respawn, the resend of an unconfirmed teleport,
and the correction after a veto). `from` is that location. Set `cancel`
for a real veto and not a rollback: the report is not applied and its
bookkeeping is skipped, and the client is corrected to the accepted
position and rotation through the existing teleport correction. The report
was already seen by the server's own checks before the hook, and what a
violation of those would have done still happens. The values are the exact ones: there is no once-per-tick
accumulation and no threshold in the engine, so the mod filters
(`if (to - from).length() < 1.0 / 16.0 { return; }` skips anything under
1/16 of a block). Their state is swapped in
(`host.players().acting_player()`, `PlayerRef::tell`).

A held report is ruled on in the same tick, and the player's later
packets (further reports, the end of the client tick, pongs) wait in
order behind it, then go on in that tick, so each later report is heard
from the one before. A report is out of
time at its 21st tick, counting the tick it was held at as the first: it
is dropped with the correction and never committed, even when a ruling
arrives after that. A player's disconnect, teleport or level change
drops a pending report cleanly. Not heard: the first tick in a level (the
tick after a join or a level change; the second is heard), a player riding
something (`vehicle_moved` hears the vehicle), any teleport (its
confirmation's own position is validated from the teleport's target and
committed without the hook, and so is the veto's own correction; a report that arrives while a teleport is
unconfirmed is not heard either), and a passage crossing (its caller
reads the position at once, so the report is committed in place). The
first report after a teleport that passed validation is heard, with the
teleport's destination as its `from`. With no listener the report is
committed in place with no extra work: nothing is held, copied or
allocated. With one, the cost is one held report for each moving player
a tick.

The 20-tick deadline covers only a report held pending across ticks.
A listener that never returns blocks the game thread. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_move(&self, host: &mut dyn ServerHost, event: &mut PlayerMoveEvent) -> Flow;

pub struct PlayerMoveEvent {
    pub player: u128,
    pub from: [f64 ; 3],
    pub from_rotation: [f32 ; 2],
    pub to: [f64 ; 3],
    pub to_rotation: [f32 ; 2],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_name_entity`

A server player named a mob with a name tag, after its name and persistence changed and the tag
was consumed. Server-side.
Side: server.

```rust
fn player_name_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerNameEntityEvent<'_>);

pub struct PlayerNameEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: u32,
    pub entity_name: & 'a str,
}
```

### `player_name_format`

A player's display name was formatted. Replace `displayname` to change it.
Both sides: `context.side()` says which. It runs wherever vanilla asks `Player.getDisplayName()`: when a chat line, a join or leave line, a command's feedback, a death message or an advancement message is built, and for the name tag over a player (every frame it shows, so it is not asked when no mod listens). Answer from the arguments and `context` alone, and fast: `context` holds the side, the registries and the settings of the resource generation, and a `/reload` builds the next one.
A name the API can't carry (a component tree deeper than the text limit) skips the
listeners for that call; a `displayname` the engine can't take back is dropped, and the
name stays as it was.
Side: both.

Every mod gets `event.displayname` in order and may add, change or remove displayname.

```rust
fn player_name_format(&self, context: &dyn LoopContext, event: &mut PlayerNameFormatEvent<'_>);

pub struct PlayerNameFormatEvent {
    pub username: & 'a Text,
    pub displayname: & 'a mut Text,
}
```

### `player_open_sign`

A server player opened a sign for editing, after the editor state was made. `front` selects the
front or back side. Server-side.
Side: server.

```rust
fn player_open_sign(&self, host: &mut dyn ServerHost, event: &mut PlayerOpenSignEvent<'_>);

pub struct PlayerOpenSignEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub front: bool,
}
```

### `player_passage_cross`

`player`'s client crossed `passage` (#3775), one of the player's level's, from `from`
(its feet before), and the server is about to follow: the move to `from` passed the
move checks and both ends are tracked for the player, and the server has not yet
worked out where the player comes out. Set `cancel` and the server refuses the
crossing (`PassageCrossRefusal::Vetoed`) and puts the player back at `from`, as a
portal Immersive Portals' `canTeleportEntity` turns down does. A listener that
removes the passage or teleports the player refuses it too. Server-side. Diverges
from upstream: new hook.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_passage_cross(&self, host: &mut dyn ServerHost, event: &mut PlayerPassageCrossEvent) -> Flow;

pub struct PlayerPassageCrossEvent {
    pub player: PlayerRef,
    pub passage: mod_api :: PassageId,
    pub from: mod_api :: Vec3,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_pick_item`

A server player picked an item from a block or entity, before it enters the hotbar. `pos` is
zero for an entity; `entity_id` is zero for a block. The player's state is swapped in. Set
`cancel` to leave the inventory and client unchanged.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_pick_item(&self, host: &mut dyn ServerHost, event: &mut PlayerPickItemEvent<'_>) -> Flow;

pub struct PlayerPickItemEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from_entity: bool,
    pub pos: [i32 ; 3],
    pub entity_id: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_pickup_arrow`

A server player picked up an arrow after it was removed and its pickup was applied. `item` is
the arrow's pickup item id. Server-side.
Side: server.

```rust
fn player_pickup_arrow(&self, host: &mut dyn ServerHost, event: &mut PlayerPickupArrowEvent<'_>);

pub struct PlayerPickupArrowEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: u32,
    pub item: & 'a str,
}
```

### `player_pong`

A connected `player` sent a play-phase pong (`ServerCommonPacketListenerImpl.handlePong`).
Runs on the server thread at the packet's turn in that connection's inbox. `name` is
the player's profile name; `id` is the signed 32-bit value the client sent.
Unsolicited and repeated IDs are reported as-is: an ID does not prove the client
answered a particular `PlayerRef::send_ping`. This notice is not cancellable and
does not affect keep-alive latency. Configuration and status traffic do not fire it.
Each listener gets its own event.
Side: server.

```rust
fn player_pong(&self, host: &mut dyn ServerHost, event: &mut PlayerPongEvent<'_>);

pub struct PlayerPongEvent {
    pub player: PlayerRef,
    pub name: & 'a str,
    pub id: i32,
}
```

### `player_recipe_book_click`

A server player clicked a known, placeable recipe in their current recipe book.
Runs after display, recipe knowledge and live menu checks, for vanilla and mod books.
Runs before applying placement, including before a mod menu's `recipe_book_place`
decision. `recipe` is its ID and `all` is the Shift-click form. The player is not
swapped in. Server-side.
Side: server.

```rust
fn player_recipe_book_click(&self, host: &mut dyn ServerHost, event: &mut PlayerRecipeBookClickEvent<'_>);

pub struct PlayerRecipeBookClickEvent {
    pub player: u128,
    pub name: & 'a str,
    pub recipe: & 'a str,
    pub all: bool,
}
```

### `player_recipe_book_settings_change`

A server player's authoritative recipe book pair changed. `book` is a
typed RecipeBookIdentity, never a custom vanilla ordinal. Rejected and
unchanged custom requests do not notify. Delivery happens at the outermost
commit of a transaction, once per final changed pair, so a set followed by
a restore inside one transaction notifies nothing. The guest is not swapped in.
Side: server.

```rust
fn player_recipe_book_settings_change(&self, host: &mut dyn ServerHost, event: &mut PlayerRecipeBookSettingsChangeEvent<'_>);

pub struct PlayerRecipeBookSettingsChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub book: mod_api :: RecipeBookIdentity,
    pub open: bool,
    pub filtering: bool,
}
```

### `player_recipe_discovered`

A recipe is about to be unlocked for a server player. Set `cancel` to keep it locked. The
player's state is not swapped in. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_recipe_discovered(&self, host: &mut dyn ServerHost, event: &mut PlayerRecipeDiscoveredEvent<'_>) -> Flow;

pub struct PlayerRecipeDiscoveredEvent {
    pub player: u128,
    pub name: & 'a str,
    pub recipe: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_respawn_position`

`PlayerRespawnPositionEvent`: where `player` respawns, once the server has
found it: the bed or anchor they stand up at (facing it), or the world
spawn's free column. `original_level` and `original_position` are that
point; `missing_respawn_block` says the bed or anchor was gone, so the
player came back at the world spawn. Change `level`, `position`, `yaw`
and `pitch` to choose their final destination; no preliminary placement is made.
`copy_original_spawn_position` (default: the block wasn't missing) says whether
they keep their respawn point. Runs on the removed original player, before
`player_clone` and placement. To change the point copied for future respawns,
call `event.player.set_respawn_config(host, ...)` here, even on death, and set
`copy_original_spawn_position` to true. This does not change the current destination.
`from_end_fight` is true for the respawn after the End credits,
false for death. An ordinary End portal teleport does not run this hook. Server-side.
Side: server.

```rust
fn player_respawn_position(&self, host: &mut dyn ServerHost, event: &mut PlayerRespawnPositionEvent<'_>);

pub struct PlayerRespawnPositionEvent {
    pub player: PlayerRef,
    pub original_level: LevelDimension,
    pub original_position: [f64 ; 3],
    pub missing_respawn_block: bool,
    pub from_end_fight: bool,
    pub level: & 'a mut LevelDimension,
    pub position: & 'a mut [f64 ; 3],
    pub yaw: f32,
    pub pitch: f32,
    pub copy_original_spawn_position: bool,
}
```

### `player_respawned`

`player` (`name`) respawned (NeoForge's `PlayerRespawnEvent`): at the
end of `PlayerList.respawn`, after placement and initial synchronization,
with the replacement in scope. `end_conquered` is true after the End credits
(the player keeps health, food and experience), false after death. An ordinary
End portal teleport does not fire this hook. Server-side.
Side: server.

```rust
fn player_respawned(&self, host: &mut dyn ServerHost, event: &mut PlayerRespawnedEvent<'_>);

pub struct PlayerRespawnedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub end_conquered: bool,
}
```

### `player_riptide`

A server player launched with a riptide trident, after the velocity,
spin attack and grounded lift have been applied. The player's state is
swapped in. No reply is needed.
Side: server.

```rust
fn player_riptide(&self, host: &mut dyn ServerHost, event: &mut PlayerRiptideEvent<'_>);

pub struct PlayerRiptideEvent {
    pub player: u128,
    pub name: & 'a str,
}
```

### `player_save_to_file`

A player was saved to the world's store (NeoForge's
`PlayerEvent.SaveToFile`, `PlayerList.save`): when they leave or the
world closes, when a dedicated or integrated server saves its guests,
and for an integrated server's owner when the world saves them.
Fires only after successful replacement of the player file, independently
of world metadata. `directory` is the world's player directory
(`players/data`): write your own file
there, named `<uuid>.<suffix>`, never the player's `.dat`. The player
may be leaving, so no player's state is swapped in. Not cancellable.
On a full world save, including an autosave, successful player writes and
these notifications finish before the first `level_save`; placed players
stay online. A world save before any player joins has no player to save.
Side: server.

```rust
fn player_save_to_file(&self, host: &mut dyn ServerHost, event: &mut PlayerSaveToFileEvent<'_>);

pub struct PlayerSaveToFileEvent {
    pub player: u128,
    pub name: & 'a str,
    pub directory: & 'a std :: path :: Path,
}
```

### `player_set_spawn`

NeoForge's `PlayerSetSpawnEvent`: a server player's respawn point is about to be
set (`ServerPlayer.setRespawnPosition`), once for each call vanilla makes: every sleep
in a bed (the same bed too, which refreshes its angle), an anchor that is a new
point, `/spawnpoint`, and the copy to the replacement after `player_clone` when
`player_respawn_position` allows copying (by default unless the saved block was
missing). `pos` is the block position and `dimension` its level; `pos` is none
when no point is set. `forced` is `/spawnpoint`'s flag. Cancel to keep the
current point, including a point already set on the replacement by a clone
listener. `player_entity_id` is the server's entity id for the player. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_set_spawn(&self, host: &mut dyn ServerHost, event: &mut PlayerSetSpawnEvent<'_>) -> Flow;

pub struct PlayerSetSpawnEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub dimension: & 'a str,
    pub pos: Option < [i32 ; 3] >,
    pub forced: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```
