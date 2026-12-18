# Hooks: Jogador (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `player_shear_entity`, `player_shield_disable`, `player_spawn_phantoms`, `player_sprint`, `player_start_spectating_entity`, `player_start_tracking`, `player_stat_award`, `player_stays_on_ground_surface`, `player_stonecutter_recipe_select`, `player_stop_spectating_entity`, `player_stop_tracking`, `player_swap_hands`, `player_swap_with_equipment_slot`, `player_switch_hotbar_slot_post`, `player_switch_hotbar_slot_pre`, `player_tab_list_name_format`, `player_take_lectern_book`, `player_teleport_end_gateway`, `player_teleported`, `player_tick_post`, `player_tick_pre`, `player_toggle_entity_age_lock`, `player_toggle_flight`, `player_toggle_sneak`, `player_turn`, `player_unleash_entity`, `player_velocity`, `player_xp_change`, `player_xp_level_change`, `right_click_block`, `right_click_empty`, `right_click_item`, `server_chat`, `sleep_finished_time`, `sleep_skip_night`, `sleep_status_announce`, `sleepers_needed`, `spread_players_teleport`, `sweep_attack`, `tab_complete`, `teleport_command`, `trade_select`, `trade_with_villager`, `use_item_on_block`, `whitelist_state_update`

### `player_shear_entity`

A player shearing a mob is about to do so. Set `cancel` to leave the mob and shears unchanged.
The guest's state is swapped in. The listener may change the world: straight
after it returns without cancelling, the game finds the mob again by its
entity id and checks that it still exists, is not removed, and that the held
stack keeps its item and count; if not, the click is spent and nothing is
sheared.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_shear_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerShearEntityEvent<'_>) -> Flow;

pub struct PlayerShearEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: i32,
    pub off_hand: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_shield_disable`

A server player's shield was disabled by a blocked melee hit. The shield cooldown is set
immediately after this call. Server-side.
Side: server.

```rust
fn player_shield_disable(&self, host: &mut dyn ServerHost, event: &mut PlayerShieldDisableEvent<'_>);

pub struct PlayerShieldDisableEvent {
    pub player: u128,
    pub name: & 'a str,
    pub ticks: u32,
}
```

### `player_spawn_phantoms`

`PlayerSpawnPhantomsEvent`: the phantom spawner is about to decide whether to try a
spawn near a non-spectator server player, before its difficulty and rest rolls.
`result` starts empty, meaning `Default` (skylight and sea level check); `Allow` skips
that check and `Deny` stops the attempt. `phantoms` starts with a randomly drawn
group size; set it to override the count. Without mods the original draw order is kept.
Side: server.

Return `Some` to set `result`; the first mod returning `Some` wins.

```rust
fn player_spawn_phantoms(&self, host: &mut dyn ServerHost, event: &mut PlayerSpawnPhantomsEvent<'_>) -> Option<PhantomSpawnResult>;

pub struct PlayerSpawnPhantomsEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub phantoms: & 'a mut Option < i32 >,
}
```

### `player_sprint`

A server player's sprint started or stopped: their client sent
`START_SPRINTING` or `STOP_SPRINTING` (the sprint key, a double tap
forward, or letting go) and the server's player is now `sprinting`
(vanilla's `setSprinting` in `handlePlayerCommand`). Heard only when it
changes. It cannot be stopped, and it hears what the client asks, not
what the server does: a sprint that ends by itself (a hit's knockback,
hunger, a wall) is not reported. The player's state is swapped in, so
the helpers and `PlayerRef::tell` work. Once for each change, on a server.
Side: server.

```rust
fn player_sprint(&self, host: &mut dyn ServerHost, event: &mut PlayerSprintEvent<'_>);

pub struct PlayerSprintEvent {
    pub player: u128,
    pub name: & 'a str,
    pub sprinting: bool,
}
```

### `player_start_spectating_entity`

A server player started spectating `entity_id`, after their camera moved to it
(`ServerPlayer.setCamera` with a new target: a spectator's click or `/spectate`) and their
client was told. Heard once per change of target, not again while the camera follows it.
The mirror of `player_stop_spectating_entity`.
Side: server.

```rust
fn player_start_spectating_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerStartSpectatingEntityEvent<'_>);

pub struct PlayerStartSpectatingEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: i32,
}
```

### `player_start_tracking`

A client started tracking an entity (NeoForge's
`PlayerEvent.StartTracking`, posted at the end of
`ServerEntity.addPairing`): `player` (`name`) has just been sent the
spawn bundle of `entity` (its ID, `uuid` its UUID, `kind` its type,
`minecraft:zombie`) and counts as tracking it. It came into range, its
client's chunks reached it, or it was put in the level; another player
is an entity too, and a player never tracks their own. The entity is
still in the level. What a listener sends the player
(`PlayerRef::send_payload`) reaches it right after that bundle, before
the entity's next changes. Heard in the tick's tracking pass, after the
pass has built every player's packets: the player already counts as
tracking the other entities the same pass paired. The engine is still
walking its tracker: read the game and send payloads, but don't spawn,
remove or teleport entities from here. No player's state is swapped in.
Server-side.
Side: server.

```rust
fn player_start_tracking(&self, host: &mut dyn ServerHost, event: &mut PlayerStartTrackingEvent<'_>);

pub struct PlayerStartTrackingEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity: u32,
    pub uuid: u128,
    pub kind: & 'a str,
}
```

### `player_stat_award`

A statistic is about to be awarded to a server player, before its count and scoreboard criteria
change. `stat_type` and `stat` are ids such as `minecraft:mined` and `minecraft:stone`, and
`value` the amount. All three may be rewritten; ids must use their canonical namespaced
spelling. Unknown types or entries, noncanonical ids and negative amounts are refused
together, warning once and keeping the entire original award.
Set `cancel` to award nothing. Server-side. Ordinary interactions
fire at vanilla's award point; inside a transaction, the award and this hook wait until
the outermost successful commit, after tentative world and inventory writes.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_stat_award(&self, host: &mut dyn ServerHost, event: &mut PlayerStatAwardEvent<'_>) -> Flow;

pub struct PlayerStatAwardEvent {
    pub player: u128,
    pub name: & 'a str,
    pub stat_type: & 'a mut String,
    pub stat: & 'a mut String,
    pub value: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_stays_on_ground_surface`

The player's crouch edge backoff (`Player.maybeBackOffFromEdge`) asks whether the player is staying on the ground surface (`Player.isStayingOnGroundSurface`, vanilla: the shift key is down). `entity` is the player's id; a mod may change `staying`, so a mod can make the player hold to an edge without crouching, or walk off while crouching. Fires on both sides, on the client's replayed ticks too, with the loop `context` of the side that ticks the player (its registries, settings and mod list): register the mod on both, and keep the listener a pure function of its inputs so prediction and the server agree. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: both.

```rust
fn player_stays_on_ground_surface(&self, context: &dyn LoopContext, event: &mut PlayerStaysOnGroundSurfaceEvent);

pub struct PlayerStaysOnGroundSurfaceEvent {
    pub entity: u32,
    pub staying: bool,
}
```

### `player_stonecutter_recipe_select`

A server player selected a stonecutter recipe, after the menu accepted
its button. `recipe` is the zero-based button index. Server-side.
Side: server.

```rust
fn player_stonecutter_recipe_select(&self, host: &mut dyn ServerHost, event: &mut PlayerStonecutterRecipeSelectEvent<'_>);

pub struct PlayerStonecutterRecipeSelectEvent {
    pub player: u128,
    pub name: & 'a str,
    pub recipe: i32,
}
```

### `player_stop_spectating_entity`

A server player stopped spectating `entity_id`, after their camera returned to the player.
Side: server.

```rust
fn player_stop_spectating_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerStopSpectatingEntityEvent<'_>);

pub struct PlayerStopSpectatingEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: i32,
}
```

### `player_stop_tracking`

A client stopped tracking an entity (NeoForge's
`PlayerEvent.StopTracking`, posted at the end of
`ServerEntity.removePairing`): `entity` went out of range, left the
level or died, or `player` (`name`) left, changed level or respawned,
which stops everything they tracked. `entity`, `uuid` and `kind` are as
`player_start_tracking` told, once for each start; the player no longer counts as tracking
it. A stop of the tracking pass is heard right after the removal
packet, and what a listener sends the player reaches it after that
removal. A leaving player's stops come after `player_logged_out`; those
of a respawn or a level change, which send their own removals, at the
next tracking pass. The entity is not necessarily still there, and a
player who left is gone. As in `player_start_tracking`, the engine is
walking its tracker: don't spawn, remove or teleport entities from
here. No player's state is swapped in. Server-side.
Side: server.

```rust
fn player_stop_tracking(&self, host: &mut dyn ServerHost, event: &mut PlayerStopTrackingEvent<'_>);

pub struct PlayerStopTrackingEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity: u32,
    pub uuid: u128,
    pub kind: & 'a str,
}
```

### `player_swap_hands`

Heard before a non-spectator player's swap-hands action.
The two mutable stacks start as the off-hand and main-hand stacks;
the hands receive the listener's outputs unless it cancels.
slots. Set `cancel` to keep the items where they are: the player's
client is sent both slots again. The player's
state is swapped in, so `host.players().acting_player()`,
`PlayerRef::tell` and the item helpers reach them. Once for each press,
on a server: a LAN or dedicated server's players, the single-player
owner and a LAN host. Not heard: the same swap made in an open inventory
(hovering a slot and pressing the key, a menu click).
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

A listener's two hand proposals are accepted together. A refused pair does not
discard a veto.

```rust
fn player_swap_hands(&self, host: &mut dyn ServerHost, event: &mut PlayerSwapHandsEvent<'_>) -> Flow;

pub struct PlayerSwapHandsEvent {
    pub player: u128,
    pub name: & 'a str,
    pub to_main_hand: & 'a mut Option < ItemStack >,
    pub to_off_hand: & 'a mut Option < ItemStack >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_swap_with_equipment_slot`

A server player swapped their main and off hands, after both inventory slots changed.
Server-side.
Side: server.

```rust
fn player_swap_with_equipment_slot(&self, host: &mut dyn ServerHost, event: &mut PlayerSwapWithEquipmentSlotEvent<'_>);

pub struct PlayerSwapWithEquipmentSlotEvent {
    pub player: u128,
    pub name: & 'a str,
    pub slot: & 'a str,
}
```

### `player_switch_hotbar_slot_post`

`PlayerSwitchHotbarSlotEvent.Post`: a server player switched from hotbar slot
`old_slot` to `new_slot` (0 to 8), after the selected slot changed and a main-hand
item use stopped. Fired only when the slot differs and
`player_switch_hotbar_slot_pre` didn't cancel it. The player's state is not swapped in.
Side: server.

```rust
fn player_switch_hotbar_slot_post(&self, host: &mut dyn ServerHost, event: &mut PlayerSwitchHotbarSlotPostEvent);

pub struct PlayerSwitchHotbarSlotPostEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub old_slot: i32,
    pub new_slot: i32,
}
```

### `player_switch_hotbar_slot_pre`

`PlayerSwitchHotbarSlotEvent.Pre`: a server player is switching from hotbar slot
`old_slot` to `new_slot` (0 to 8), after the slot range check and before the
selected slot changes. Fired only when the slot differs. The player's state is not
swapped in. Set `cancel` to keep the old slot; the client is sent that slot again,
and `player_switch_hotbar_slot_post` doesn't fire.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_switch_hotbar_slot_pre(&self, host: &mut dyn ServerHost, event: &mut PlayerSwitchHotbarSlotPreEvent) -> Flow;

pub struct PlayerSwitchHotbarSlotPreEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub old_slot: i32,
    pub new_slot: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_tab_list_name_format`

ServerPlayer.getTabListDisplayName: the name the Tab list shows for
`player`, None to let the client choose it. Replace `display_name` to
change it. It runs while the Tab list is built. Answer from the arguments and `context` alone, and fast: `context` holds the side, the registries and the settings of the resource generation, and a `/reload` builds the next one.
A name the API can't carry skips the listeners for that call; a `display_name` the engine
can't take back is dropped, and the name stays as it was.
Side: server.

Every mod gets `event.display_name` in order and may add, change or remove display_name.

```rust
fn player_tab_list_name_format(&self, context: &dyn LoopContext, event: &mut PlayerTabListNameFormatEvent<'_>);

pub struct PlayerTabListNameFormatEvent {
    pub player: u128,
    pub name: & 'a str,
    pub display_name: & 'a mut Option < Text >,
}
```

### `player_take_lectern_book`

A server player took the book from a lectern, after the menu and block entity changed. `book`
is the removed item id. Server-side.
Side: server.

```rust
fn player_take_lectern_book(&self, host: &mut dyn ServerHost, event: &mut PlayerTakeLecternBookEvent<'_>);

pub struct PlayerTakeLecternBookEvent {
    pub player: u128,
    pub name: & 'a str,
    pub pos: [i32 ; 3],
    pub book: & 'a str,
}
```

### `player_teleport_end_gateway`

A server player is about to travel through an End gateway at `gateway`. Set `cancel` to leave
them at the entrance; the gateway is not consumed and its cooldown does not start. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_teleport_end_gateway(&self, host: &mut dyn ServerHost, event: &mut PlayerTeleportEndGatewayEvent<'_>) -> Flow;

pub struct PlayerTeleportEndGatewayEvent {
    pub player: u128,
    pub name: & 'a str,
    pub gateway: [i32 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_teleported`

A server player a command teleported (NeoForge's
`EntityTeleportEvent`, for a player): `/tp` and `/teleport`, inside
their level or into another one. `from` and `to` are their feet before
and after, `dimension` the level they are in now. Heard after the move
has reached the player's state and their client (an inter-level
teleport: when the new level is entered, before it has loaded around
them), so it cannot stop it. The player's state is swapped in, so the
helpers that read the acting player and `PlayerRef::tell` work. Once for
each teleported player, on a server. Ender pearls and chorus fruit
have their own hooks; a spectator's teleport menu is not heard yet;
portals and respawns are not teleports here.
Side: server.

```rust
fn player_teleported(&self, host: &mut dyn ServerHost, event: &mut PlayerTeleportedEvent<'_>);

pub struct PlayerTeleportedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: [f64 ; 3],
    pub to: [f64 ; 3],
    pub dimension: & 'a str,
}
```

### `player_tick_post`

After a player's tick on both logical sides (NeoForge 26.3
`PlayerTickEvent.Post`). Non-cancellable. On the client, fires through death tick 20,
but not after the local player is removed.
`player` is the same identity as in `player_tick_pre`; on the server
their state is acting. Runs after body work and server-side item,
arrow and XP pickups, so reads see the completed tick. Client reads
see only the state available to that client, not future server updates.
On the server, neither player tick hook fires for a spectator whose
bounds touch an unloaded chunk; that player's body tick is skipped.
Side: both.

```rust
fn player_tick_post(&self, host: HostSide, event: &mut PlayerTickPostEvent);

pub struct PlayerTickPostEvent {
    pub player: PlayerRef,
}
```

### `player_tick_pre`

Before a player's tick on both logical sides (NeoForge 26.3
`PlayerTickEvent.Pre`). Non-cancellable. On the client, fires through death tick 20,
but not after the local player is removed.
`player` identifies the ticked player; on the server their state is
acting. Fires before sleep, cooldowns and body work. Players still tick
under `/tick freeze`, but not while the level is paused.
On the server, neither player tick hook fires for a spectator whose
bounds touch an unloaded chunk; that player's body tick is skipped.
Side: both.

```rust
fn player_tick_pre(&self, host: HostSide, event: &mut PlayerTickPreEvent);

pub struct PlayerTickPreEvent {
    pub player: PlayerRef,
}
```

### `player_toggle_entity_age_lock`

A server player toggled an ageable mob's age lock with a golden
dandelion, after the lock and item use changed.
Side: server.

```rust
fn player_toggle_entity_age_lock(&self, host: &mut dyn ServerHost, event: &mut PlayerToggleEntityAgeLockEvent<'_>);

pub struct PlayerToggleEntityAgeLockEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: u32,
    pub locked: bool,
}
```

### `player_toggle_flight`

A player's client started (`flying`) or stopped flying (vanilla's
`handlePlayerAbilities`, which honours it only for a player who may
fly: creative or spectator), heard once for each change, on a server,
with the player's state swapped in, so `PlayerRef::tell` and the other
helpers reach them. The player is already flying or not as asked, as
vanilla leaves them; set `cancel` to refuse it: they keep the state
they had and the server sends their abilities back, as vanilla does
for what it refuses, so the client lands or flies again. Only what a
client asks for is heard: not the flight a game-mode change starts or
ends (`/gamemode`), and not a LAN host's own player.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_toggle_flight(&self, host: &mut dyn ServerHost, event: &mut PlayerToggleFlightEvent<'_>) -> Flow;

pub struct PlayerToggleFlightEvent {
    pub player: u128,
    pub name: & 'a str,
    pub flying: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_toggle_sneak`

A guest's client changed sneaking in its player input packet, after the hub applied the new state.
The guest's state is swapped in. Server-side.
Side: server.

```rust
fn player_toggle_sneak(&self, host: &mut dyn ServerHost, event: &mut PlayerToggleSneakEvent<'_>);

pub struct PlayerToggleSneakEvent {
    pub player: u128,
    pub name: & 'a str,
    pub sneaking: bool,
}
```

### `player_turn`

Relative turn delta about to be applied to the local player (`Entity.turn`), in
`Entity.turn` units where `1.0` equals `0.15` degrees (`x` is yaw, `y` is pitch).
Fires on the client for every relative look source that turns the player (mouse after
`calculate_player_turn`, controller stick, arrow keys and control-socket `turn`),
skipping direct `ClientHost::set_local_rotation`. Edit `x` and `y` to
scale or adjust the turn; an axis whose `(delta as f32) * 0.15` is not finite logs a
warning and keeps its original delta.
Side: client.

```rust
fn player_turn(&self, host: &dyn ClientHost, event: &mut PlayerTurnEvent);

pub struct PlayerTurnEvent {
    pub player_entity_id: i32,
    pub player_uuid: u128,
    pub x: f64,
    pub y: f64,
}
```

### `player_unleash_entity`

A server player removed an entity's leash, after it was cleared.
Side: server.

```rust
fn player_unleash_entity(&self, host: &mut dyn ServerHost, event: &mut PlayerUnleashEntityEvent<'_>);

pub struct PlayerUnleashEntityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub entity_id: u32,
}
```

### `player_velocity`

A server applied `velocity` to a player, when syncing changed motion to that player's client.
Side: server.

```rust
fn player_velocity(&self, host: &mut dyn ServerHost, event: &mut PlayerVelocityEvent<'_>);

pub struct PlayerVelocityEvent {
    pub player: u128,
    pub name: & 'a str,
    pub velocity: [f64 ; 3],
}
```

### `player_xp_change`

A server player's experience points are about to change through
`Player.giveExperiencePoints` (NeoForge's `PlayerXpEvent.XpChange`): an
orb pickup after mending, an advancement reward, or `/xp add ... points`.
Change the signed `amount` (in points) or set `cancel` to give nothing.
Experience bottles and furnaces make orbs, so they come through the orb
path. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_xp_change(&self, host: &mut dyn ServerHost, event: &mut PlayerXpChangeEvent<'_>) -> Flow;

pub struct PlayerXpChangeEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub amount: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `player_xp_level_change`

A server player's level is about to change through
`Player.giveExperienceLevels`: once per level gained or lost by points,
and for the anvil, the enchanting table's debit, `/experience add ... levels`
and `PlayerRef::give_levels`. Absolute `setExperienceLevels` writes do not ask.
Change `levels`, or set `cancel` to leave the level unchanged. The
player's state is swapped in, so `host.players().acting_player()`, `PlayerRef::tell`
and the item helpers reach them. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn player_xp_level_change(&self, host: &mut dyn ServerHost, event: &mut PlayerXpLevelChangeEvent<'_>) -> Flow;

pub struct PlayerXpLevelChangeEvent {
    pub player: u128,
    pub name: & 'a str,
    pub levels: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `right_click_block`

A player right clicks a block (NeoForge's
`PlayerInteractEvent.RightClickBlock`): once per hand, where
`useItemOn` starts, on the clicking client and on the server (`click`
says which, with the block, the hit, the hand and its stack, and the
player), for a spectator too (the server then only lets one open a
menu). Before the block's own use (a chest, a door, a lever) and the
item's (`Item.useOn`, `native_use_on`).

`use_block`: False skips; True overrides sneak; Default skips when sneaking with either hand full
(sneaking still blocks use when both stacks bypass sneak use). `use_item`: False skips; True forces
even an empty hand or cooldown; Default requires a held stack off cooldown. Empty hands reach
ItemAfterBlock with no stack, but no item Part. Adventure restrictions still apply; block consumption ends the click. Cancelling
skips both and answers `cancellation_result` in their place:
`Pass` (the default) goes on to the item's own use (`Item.use`) and
then the other hand, `Fail` ends the click, and `Success`,
`SuccessServer` or `Consume` end it as used, with the swing they name.
A spectator never reaches item use after a `Pass`; the client goes
straight to the other hand instead.
A mod that keeps players out of land cancels with `Fail`.
On the server, a consuming result fires `any_block_use` once, including
a consuming cancel. The inner criteria are skipped by cancellation unless
the mod explicitly triggers them; the helpers fire only their named criterion.
A consuming item phase fires `item_used_on_block` with the pre-block
snapshot (including an empty hand) before the outer criterion.
The outer criterion sees the stack held when block use started, with the
action's own in-place changes: consumption, damage, component edits, and
the creative-mode count restore. It sees an empty stack if the action
used it up. Neither a listener's hand replacement nor the action's whole
replacement (such as a bucket becoming a water bucket) changes this original.
This matches vanilla, which passes the same stack object it read before
the action. Single player uses this same server contract.
Item-internal triggers (such as shears) can legitimately
fire `item_used_on_block` in addition to the game mode's trigger.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn right_click_block(&self, host: HostSide, event: &mut RightClickBlockEvent<'_>) -> Flow;

pub struct RightClickBlockEvent {
    pub click: & 'a BlockClick < 'a >,
    pub use_block: & 'a mut TriState,
    pub use_item: & 'a mut TriState,
    pub cancellation_result: & 'a mut mod_api :: InteractionResult,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `right_click_empty`

The local player right-clicks empty space with an empty `hand`.
Client-side only; the server does not receive this event.
Side: client.

```rust
fn right_click_empty(&self, host: &mut dyn ClientHost, event: &mut RightClickEmptyEvent);

pub struct RightClickEmptyEvent {
    pub hand: Hand,
}
```

### `right_click_item`

`PlayerInteractEvent.RightClickItem`, immediately before `Item.use`.
Cancel skips its Part and vanilla behaviour; its result defaults to
`Pass`. `Success`, `SuccessServer` and `Consume` end the client's
hand loop. `Success` swings on the client, `SuccessServer` on the
server, and `Consume` has no swing.
A client without this mod predicts vanilla here; the server corrects it.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn right_click_item(&self, host: HostSide, event: &mut RightClickItemEvent<'_>) -> Flow;

pub struct RightClickItemEvent {
    pub click: & 'a ItemClick < 'a >,
    pub cancellation_result: & 'a mut mod_api :: InteractionResult,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `server_chat`

NeoForge's `ServerChatEvent`: a player's chat message, through their
chain, is about to be broadcast.
`player_id` is the server's entity id for the player, `player` their
UUID, `username` their name and `raw_text` what they typed. `message`
starts as that text; replace it and players see the new message
(`withUnsignedContent`: a signed message keeps its signature), and
the log shows it. Set `cancel` and nobody sees it, and it doesn't
count toward the chat spam limit. Commands (`/say`, `/msg`...) are
not chat here. Server-side, with no player's state swapped in.
A component deeper than 512 nodes refuses capture or the whole writeback;
no event field is applied if any Text field fails conversion.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn server_chat(&self, host: &mut dyn ServerHost, event: &mut ServerChatEvent<'_>) -> Flow;

pub struct ServerChatEvent {
    pub player_id: i32,
    pub player: u128,
    pub username: & 'a str,
    pub raw_text: & 'a str,
    pub message: & 'a mut Text,
    pub replies: & 'a mut Vec < Text >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sleep_finished_time`

Enough players have slept through the night in level `dimension`
and the clock is about to move to the morning (NeoForge's
`SleepFinishedTimeEvent`, vanilla's `ServerLevel.tick` when it moves
the clock to `wake_up_from_sleep`). `adjustment` says where the clock
goes and may be changed: it comes in as
`Marker(minecraft:wake_up_from_sleep)`, vanilla's own, and a mod may
set `Absolute`, `Relative` (from `current`, the day time now) or
another `Marker`; a later mod reads what an earlier one left.
`new_time` is the morning vanilla resolved, read only, for a mod that
computes from it. Contract version `2`: in version `1`, `new_time`
was the value a mod wrote; a time is now written as `Absolute`.
`current` and the result are times of the level's own clock (its
dimension type's default clock, else the Overworld's). The game
resolves `adjustment` once after every mod: a time before `current`,
a time past `i64::MAX`, or a marker the level's clock does not define
is refused, as `setTimeAddition` refuses one, and the clock moves to
the morning. Only the Overworld's clock defines markers today, so on
any other clock every `Marker`, vanilla's included, falls back to the
morning. When even the morning is past `i64::MAX`, `new_time` is
`current` and the clock stays. On the server, only when the `advance_time`
rule is on. Set `canceled` to leave the clock where it is; the players wake
and weather resets as usual either way. This is the only wake-up clock event.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn sleep_finished_time(&self, host: &mut dyn ServerHost, event: &mut SleepFinishedTimeEvent<'_>) -> Flow;

pub struct SleepFinishedTimeEvent {
    pub dimension: & 'a str,
    pub current: i64,
    pub new_time: i64,
    pub adjustment: & 'a mut ClockAdjustment,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sleep_skip_night`

Enough players sleep in level `dimension` to skip the night (vanilla's `ServerLevel.tick`,
once `SleepStatus.areEnoughSleeping` and `areEnoughDeepSleeping` both pass): the game is
about to move the clock to the morning when `advance_time` is on (`sleep_finished_time`),
wake every sleeping player, and end the rain when `advance_weather` is on. `percentage` is
the `players_sleeping_percentage` game rule, `active` the players that count toward
sleeping (not spectators) and `sleeping` those in bed. Asked once per tick while this
holds, on the server, before the clock moves.

Set `canceled` and none of it happens this tick: the clock stays, nobody is woken, the
weather is kept, and `sleep_finished_time` and `time_skip` are not asked. The players stay
in bed; vanilla's own checks still wake each one, such as at daytime
(`can_continue_sleeping`). The night is not skipped either when the listeners' own writes
leave too few players asleep, such as a sleeper's timer set back with
`PlayerRef::set_sleep_timer`. NeoForge has no such event: its `SleepFinishedTimeEvent`
cancels only the clock move.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn sleep_skip_night(&self, host: &mut dyn ServerHost, event: &mut SleepSkipNightEvent<'_>) -> Flow;

pub struct SleepSkipNightEvent {
    pub dimension: & 'a str,
    pub percentage: i32,
    pub sleeping: i64,
    pub active: i64,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sleep_status_announce`

The players or the sleepers of level `dimension` changed, and the game is about to show
everyone the action-bar line "n/m players sleeping", or "Sleeping through this night" once
enough are in bed (vanilla's `ServerLevel.announceSleepStatus`, reached from
`updateSleepingPlayerList`). Asked after vanilla's own checks passed: the
`players_sleeping_percentage` rule allows sleeping through nights (`canSleepThroughNights`)
and the world is not a single-player one that is not published. It is not asked when
nothing changed or the line would not be sent.

`sleeping` is how many players are in bed, `active` how many count toward sleeping (not
spectators), `percentage` the `players_sleeping_percentage` game rule and `needed`
vanilla's `SleepStatus.sleepersNeeded` for it. `skipping_night` is true when the line is
"Sleeping through this night" (`areEnoughSleeping`), false for the count. `line` starts as
vanilla's component and is what every player receives, so a listener may replace it; a
later mod reads what an earlier one set. Server-side.

Set `canceled` and nobody gets the line. Only the line is dropped: who sleeps and when the
night skips are unchanged (`sleep_skip_night`). NeoForge has no such event.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn sleep_status_announce(&self, host: &mut dyn ServerHost, event: &mut SleepStatusAnnounceEvent<'_>) -> Flow;

pub struct SleepStatusAnnounceEvent {
    pub dimension: & 'a str,
    pub sleeping: i64,
    pub active: i64,
    pub percentage: i32,
    pub needed: i64,
    pub skipping_night: bool,
    pub line: & 'a mut Text,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sleepers_needed`

How many players must sleep in level `dimension` to skip the night: vanilla's
`SleepStatus.sleepersNeeded`. `needed` arrives with vanilla's answer, `percentage`
(the `players_sleeping_percentage` game rule) of the `active` players that count toward
sleeping (not spectators), rounded up and at least 1; set it to your own count for this
level and tick. An answer below 1 counts as 1.
Asked on the server wherever vanilla reads the count: the night-skip check of
`ServerLevel.tick` (`areEnoughSleeping` and `areEnoughDeepSleeping`, before
`sleep_skip_night`) and the "n/m players sleeping" announcement, which shows the answered
count. Not asked when `percentage` is over 100, where vanilla never skips the night. Asked
each tick, so answer from what you already hold; don't change the world here.
Side: server.

```rust
fn sleepers_needed(&self, host: &dyn Host, event: &mut SleepersNeededEvent<'_>);

pub struct SleepersNeededEvent {
    pub dimension: & 'a str,
    pub percentage: i32,
    pub active: i64,
    pub needed: i64,
}
```

### `spread_players_teleport`

A server entity is about to be placed by `/spreadplayers` (NeoForge's
`EntityTeleportEvent.SpreadPlayersCommand`, vanilla's
`SpreadPlayersCommand.setPlayerPositions`): once per entity, after the
spread worked out its spot. `entity` is its network id, `player` its UUID (None for a
non-player), `from` where
it stands and `target` the spot. A mod may move `target` (a value that
is not a number is ignored). Canceling leaves the entity where it is;
the spread's other entities, its random draws and its feedback are
unchanged.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn spread_players_teleport(&self, host: &mut dyn ServerHost, event: &mut SpreadPlayersTeleportEvent<'_>) -> Flow;

pub struct SpreadPlayersTeleportEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub player: Option < u128 >,
    pub from: [f64 ; 3],
    pub target: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sweep_attack`

NeoForge's `SweepAttackEvent`: a player's damaging melee hit on a
`target` (`minecraft:zombie`, `minecraft:oak_boat`) is about to sweep or
not, after `critical_hit`. `vanilla_sweep` is `Player.isSweepAttack`
(a charged, grounded, not critical sword hit below the speed limit);
`sweeping` starts as it and may force or stop the sweep; `canceled` skips
the later mods and keeps `sweeping` as it is (a mod doing its own sweep
cancels with `sweeping` false). A critical hit that sweeps has both
sounds. Fires on the Game that runs the attack, and on the attacking
client, which only asks.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn sweep_attack(&self, host: HostSide, event: &mut SweepAttackEvent<'_>) -> Flow;

pub struct SweepAttackEvent {
    pub target: & 'a str,
    pub vanilla_sweep: bool,
    pub sweeping: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `tab_complete`

A guest asked to complete `command`; owned API `Suggestion` records may be
added to or filtered from `suggestions`. `range` is the replaced byte range.
The game snapshots completions only when a listener subscribes.
Side: server.

Every mod gets `event.suggestions` in order and may add, change or remove suggestions.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn tab_complete(&self, host: &mut dyn ServerHost, event: &mut TabCompleteEvent<'_, '_>);

pub struct TabCompleteEvent {
    pub player: u128,
    pub name: & 'a str,
    pub command: & 'a str,
    pub range: [usize ; 2],
    pub suggestions: & 'a mut HookList < 'b , Suggestion , StackWriteError >,
}
```

### `teleport_command`

A server entity is about to be teleported by `/tp` or `/teleport` (NeoForge's
`EntityTeleportEvent.TeleportCommand`, in `TeleportCommand.performTeleport`, once per
teleported entity): `dimension` is the level it arrives in, `entity` its network id,
`from` its feet now and `to` where the command sends it. A mod may move `to` (a value
that is not a number is ignored). Canceling leaves the entity where it is; the command
still reports success. `entity_teleport` and `player_teleported` hear it after.
Server-side. Diverges from upstream: new hook.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn teleport_command(&self, host: &mut dyn ServerHost, event: &mut TeleportCommandEvent<'_>) -> Flow;

pub struct TeleportCommandEvent {
    pub dimension: & 'a str,
    pub entity: u32,
    pub from: [f64 ; 3],
    pub to: & 'a mut [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `trade_select`

A server player selected trade `index` from `villager` in the trading menu.
Side: server.

```rust
fn trade_select(&self, host: &mut dyn ServerHost, event: &mut TradeSelectEvent<'_>);

pub struct TradeSelectEvent {
    pub player: u128,
    pub name: & 'a str,
    pub villager: Option < u32 >,
    pub index: usize,
}
```

### `trade_with_villager`

A server player's take from a villager or wandering trader, once per trade, after its
statistic and `villager_trade` criterion. `merchant` is the trader's entity id, `kind`
its type, and `offer` the post-take snapshot: the use is counted and the result is what
that iteration took. `host.players().acting_player()` names the player.

This non-cancellable collect can edit the live offer for subsequent takes, including
later iterations of the same shift-click or throw-all. It cannot change what the current
iteration paid or received. The guest's whole result click and the listeners' transaction
writes commit together. A listener unwind, an invalid offer answer, changed take
preconditions, or an enclosing abort leaves no partial trade. A write through the `Host`
to any player's inventory, cursor or menu storage makes the take stale.
Side: server.

Every mod gets `event.offer` in order and may add, change or remove offer.

```rust
fn trade_with_villager(&self, host: &mut dyn ServerHost, event: &mut TradeWithVillagerEvent<'_>);

pub struct TradeWithVillagerEvent {
    pub merchant: u32,
    pub kind: & 'a str,
    pub offer: & 'a mut MerchantOffer,
}
```

### `use_item_on_block`

`UseItemOnBlockEvent`: after a phase was chosen, before its Part or
vanilla behaviour. Cancel skips that behaviour and returns
`cancellation_result` (initially `TryWithEmptyHand`). In `ItemBeforeBlock`,
`Pass` continues to the block, skipping the item's `on_item_use_first`
Part; any result other than `Pass` ends the block interaction.
A block-phase `TryWithEmptyHand` can still try the empty-hand behaviour.
On a server-registered cauldron click, the client waits for block fallthrough before
`ItemAfterBlock`; a consuming server item result doesn't skip this local phase.
Other clicks can predict vanilla on a client without the mod; the server corrects it.
Side: both.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn use_item_on_block(&self, host: HostSide, event: &mut UseItemOnBlockEvent<'_>) -> Flow;

pub struct UseItemOnBlockEvent {
    pub click: & 'a BlockClick < 'a >,
    pub phase: UsePhase,
    pub cancellation_result: & 'a mut mod_api :: InteractionResult,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `whitelist_state_update`

The dedicated server's whitelist changed to `enabled`.
Side: server.

```rust
fn whitelist_state_update(&self, host: &mut dyn ServerHost, event: &mut WhitelistStateUpdateEvent);

pub struct WhitelistStateUpdateEvent {
    pub enabled: bool,
}
```
