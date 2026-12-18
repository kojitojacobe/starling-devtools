# `PlayerRef` (parte 1/2)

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

Métodos neste arquivo: abilities, ack_block_changes, action_bar, add_exhaustion, add_post_effect, address, advancement_progress, ambient_mood, announced_channels, anvil_update, attack, attack_strength_scale, attack_strength_ticker, award_advancement, award_recipes, award_stat, block_breaking, break_canceled, can_eat, can_harm, can_use_game_master_blocks, clear_post_effects, client_brand, clone_item_stack, collision_flags, connection_type, container_counter, container_menu, counts_for_sleep, current_item_attack_strength_delay, destroy_block, destroy_progress, dimension, disconnect, drop_stack, entity, exp_cooldown, experience, feed, food, game_mode, give_creative, give_experience_points, give_levels, give_stack, has_correct_tool_for_drops, has_discovered_recipe, has_enough_food, has_infinite_materials, has_item_cooldown, hidden, hide, is_creative, is_fake, is_secondary_use_active, is_singleplayer_owner, is_spectator, item_cooldown_percent, item_cooldowns, language, last_death_location, latency, level, may_build, may_fly, may_use_item_at, name, needs_food, next_container_counter, nickname, on_block, open_chest_menu, open_ender_chest, open_menu, open_mod_menu, perform_action, perform_action_scoped, permission_level, persistent_data, place_block, place_canceled, play_sound, post_effects, previous_game_mode, profile, recipe_book_settings, remove_fake, remove_item_cooldown, remove_post_effect, repair_items_with_xp, request_recipe_book_settings, reset_recipes, reset_stat, respawn, respawn_config, respawn_target, revoke_advancement, sees, selected_slot, send_bundled_payloads, send_map, send_payload, send_ping, set_abilities, set_attack_strength_ticker, set_body_yaw, set_chunk_areas, set_ender_chest_slot, set_exhaustion, set_exp_cooldown, set_experience_levels, set_experience_points, set_food_level, set_game_mode, set_inventory_slot, set_item_cooldown, set_last_death_location, set_nickname, set_persistent_data_key, set_recipe_book_settings, set_respawn_config, set_saturation, set_selected_slot, set_sidebar, set_sleep_ignored, set_sleep_timer, set_statistics, set_total_experience, set_warden_warning_cooldown, show_block, simulate_move, sleep_ignored, sleep_timer, stat, statistics, stop_sound, supporting_block, synced_recipe_book_settings, tab_list, tell, text_filtering, touch_item, touch_orb, trigger_block_use, trigger_consume_item, trigger_criterion

### `abilities`

Side: both.
`Player.getAbilities`; Paper `Player#getAllowFlight/isFlying/getFlySpeed/getWalkSpeed`.
On a client, reads `LocalPlayer.abilities` (flying is the local body's current prediction;
server ability/mode packets supply the other flags and speeds), independent of
`PlayerInfo`'s entity mode. None for any other player.

```rust
pub fn abilities(self, host: &dyn Host) -> Option<PlayerAbilities>;
```

### `ack_block_changes`

Side: server.
Acknowledges the player's block actions up to `sequence`
(`ServerGamePacketListenerImpl.ackBlockChangesUpTo`), for a mod that handled one itself,
such as an editor's own message: the client's predicted blocks settle on the server's
states once it gets `ClientboundBlockChangedAckPacket`, which goes after the next tick's
block changes. Pending acknowledgements take the maximum: a lower sequence after a
higher one has no effect. Any nonnegative sequence is accepted, so a value too high can
end pending client predictions early. Refuses, queueing nothing, with
`PlayerWorldRefusal`: `Client`, `Stale`, `NoConnection` and `NegativeSequence`.

```rust
pub fn ack_block_changes(self, host: &mut dyn ServerHost, sequence: i32) -> Result<(), PlayerWorldRefusal>;
```

### `action_bar`

Side: server.
A line over that player's hotbar (the action bar), also inside a
player's hook for the acting player; false when they aren't on.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn action_bar(self, host: &mut dyn ServerHost, line: Text) -> Result<bool, TextFormError>;
```

### `add_exhaustion`

Side: server.
`Player.causeFoodExhaustion`: adds exhaustion (at most 40), as
sprinting or jumping does. An invulnerable player (creative) or a
spectator gets none, and the call still returns true.

```rust
pub fn add_exhaustion(self, host: &mut dyn ServerHost, amount: f32) -> bool;
```

### `add_post_effect`

Side: server.
`ServerPlayer.addPostEffect`: appends `effect` to the player's active post-effect list
if not already present, marks the list dirty so the server sends
`ClientboundPostEffectsPacket` at the end of the player's tick, and returns `Ok(true)`.
Returns `Ok(false)` without marking dirty when `effect` is already active. Works for
parked, acting, displaced and fake players; shares state with `/posteffect`. Refuses
with `PlayerWorldRefusal`: `Client` on a client, and `Stale` for a stale or offline
player.

```rust
pub fn add_post_effect(self, host: &mut dyn ServerHost, effect: &Identifier) -> Result<bool, PlayerWorldRefusal>;
```

### `address`

Side: server.
The IP address the player connects from, without the port. Displaced connected
players keep their address; an acting player with no known connection
has an empty address. None for a stale or unavailable player. The text
borrows the host; copy it only to keep it beyond that borrow.

```rust
pub fn address(self, host: &dyn Host) -> Option<&str>;
```

### `advancement_progress`

Side: server.
An owned snapshot of the player's live progress on advancement `id`, mirroring
`ServerPlayer.getAdvancements().getOrStartProgress(holder)`.

A loaded advancement the player has never touched answers with every criterion
unobtained (`obtained_at: None`), `completed_requirements == 0`, and `done == false`.
Reads live state rather than the save file, including inside
`player_advancement_progress` and `player_advancement_done` (after the criterion
change) and when a nested player turn has displaced the player.

Returns `None` for an unknown advancement id, a stale, offline or unavailable
player, or a client host, and until the engine has loaded the player's
advancements, which happens by the player's first tick.

```rust
pub fn advancement_progress(self, host: &dyn Host, id: &Identifier) -> Option<AdvancementProgress>;
```

### `ambient_mood`

Side: client.
The local player's existing cave ambience mood, normally 0 through 1.
None for stale, nonlocal or fake handles and outside a client world.

```rust
pub fn ambient_mood(self, host: &dyn ClientHost) -> Option<f32>;
```

### `announced_channels`

Side: server.
A shared snapshot, in announcement order, of the plugin channels the client announced
with `minecraft:register` and has not withdrawn with `minecraft:unregister`, during
configuration and play (Bukkit's `Player.getListeningPluginChannels`). Malformed
entries are skipped and at most 128 channels of up to 64 bytes are kept. Empty for a
client that announced none and for an acting player with no known connection; None
for a stale or unavailable player. A snapshot can outlive the host borrow and does
not change when the client registers or unregisters channels later.

```rust
pub fn announced_channels(self, host: &dyn Host) -> Option<Arc<[String]>>;
```

### `anvil_update`

Side: both.
Runs every mod's `anvil_update` listeners for a mod's own anvil menu, as NeoForge's
`CommonHooks.onAnvilUpdate` does for a menu that is not vanilla's `AnvilMenu`: an
upgraded or portable anvil computes its own result, then asks this so the other mods'
anvil recipes, cost changes and repair rules work in it too. `pos` is the anvil's block
(any position for one with no block) and `inputs` lends the stacks, the rename text and
the menu's own result and costs, which the listeners see as vanilla's. The listeners run
in their usual order, on this side, for `player`, starting from `Keep` and those costs.
Returns the edits they left (apply the output, the level cost, clamped at 0 as
`AnvilMenu.setCost` does, and the material cost to your menu), or None when a listener
canceled, which clears your result and both costs as it does vanilla's. Also None, with
no listener asked, for a stale player, a client's player other than its local one, and a
call from inside an `anvil_update` listener, which would run them again without bound.
Pass the active server or client hook host, or borrow its `HostSide`.

```rust
pub fn anvil_update(self, host: &mut (impl HostSideMut + ?Sized), pos: [i32;3], inputs: &AnvilUpdateInputs<'_>, ) -> Option<AnvilUpdateEdits>;
```

### `attack`

Side: server.
`Player.attack(target)`, run from its start for a connected or fake player on a target
the mod chooses, as a NeoForge or Fabric mod calls it: the global `attack_entity` hook
(NeoForge's `AttackEntityEvent`, which `CommonHooks.onPlayerAttackTarget` fires where
`Player.attack` starts) and the held item's `on_left_click_entity` Part, then
`cannotAttack` (`Entity.isAttackable`, `skipAttackInteraction`), then `onAttack`, which
resets the attack strength ticker, a redirectable projectile's deflection, the held
weapon's damage with `getEnchantedDamage` and the charge the ticker held, the critical
hit, the sprint knockback, the sweep, `causeExtraKnockback`, `setLastHurtMob`,
`itemAttackInteraction` (durability and `postHurtEnemy`) and the food exhaustion, with
every damage hook the hit fires.

Only `Player.attack` runs: none of `ServerGamePacketListenerImpl.handleAttack`'s checks
(spectator, reach, the world border, the targets it disconnects a player for), and no
swing, which is the packet's (`LivingRef::swing` swings). A target Sunrise strikes
along the player's aim (an item frame, a painting, an armor stand, a minecart, the
ender dragon...) is struck by a ray from the player's eyes turned toward it, so out of
the player's range or behind a block it isn't hit, though the ticker is reset.

`Ok(true)` once the attack ran past `cannotAttack`, hurt or not; `Ok(false)` when a hook
canceled it or the target can't be attacked (an item, an experience orb, a falling
block, an eye of ender, a firework rocket, an arrow outside
`#minecraft:redirectable_projectile`). Refused with [`AttackRefused`] before anything
runs: `Stale`, `OtherLevel`, `Busy` (as a fake player's `perform_action` is) and
`Unsupported` (the player itself, or an entity Sunrise keeps no attack for).

```rust
pub fn attack(self, host: &mut dyn ServerHost, target: EntityRef) -> Result<bool, AttackRefused>;
```

### `attack_strength_scale`

Side: both.
`Player.getAttackStrengthScale(partial)`: the charge the player's next
`Player.attack` reads, from 0 (just swung) to 1 (full), where `partial`
(vanilla reads 0.5) is how far between ticks the read is. It is
`(attackStrengthTicker + partial) / getCurrentItemAttackStrengthDelay()`,
the delay from the attack speed attribute and the main-hand item.
Inside `attack_entity` it reads the charge that blow uses: the hook
runs before `Player.attack` resets the ticker. None for a stale or unavailable player.
Non-finite partial ticks return `None`; finite partials are not restricted.
On a client it answers for the local player alone (vanilla's `minecraft.player`, not the
camera entity), from the client's own ticker, as `Hud.extractCrosshair`'s attack
indicator reads it; None for any other player.

```rust
pub fn attack_strength_scale(self, host: &dyn Host, partial: f32) -> Option<f32>;
```

### `attack_strength_ticker`

Side: server.
`LivingEntity.attackStrengthTicker`: the ticks since the player's last attack, swing or
change of main-hand item, which [`player_attack_strength_scale`](Self::player_attack_strength_scale)
divides by the full charge's delay; `Player.tick` counts it up. A Java mod reads it
through an accessor. A connected or fake player answers, dead or alive; None for a
stale handle, a player who isn't here and a client.

```rust
pub fn attack_strength_ticker(self, host: &dyn Host) -> Option<i32>;
```

### `award_advancement`

Side: server.
Awards an advancement or one of its criteria to `player`, mirroring
`PlayerAdvancements.award(holder, criterion)` (and `AdvancementCommands.Action.GRANT`
when `criterion` is `None`).

With `Some(name)`, grants that criterion. With `None`, grants every remaining
criterion if the advancement is not yet done. Routes through the same engine path
as triggers and `/advancement grant`, so completion grants rewards, announces in chat
according to the advancement's display and `show_advancement_messages`, shows the
toast, fires `player_advancement_progress` and `player_advancement_done`, and queues
the client's progress update.

Inside a transaction, validation runs immediately and the returned `bool` reports
whether the change would alter current progress, while the change itself—along with
its rewards, messages, hooks and client updates—happens when the outermost
transaction commits and is dropped if it aborts; until then reads see the old
progress.

Returns `Ok(true)` when progress changed (or would change inside a transaction) and
`Ok(false)` when nothing changed (such as an already-obtained criterion or an
already-done advancement with `None`). Refuses clients (`NotServer`), stale, offline,
dead, displaced or unreachable players (`PlayerUnavailable`), unknown advancements
(`UnknownAdvancement`), and unknown criterion names (`UnknownCriterion`).

```rust
pub fn award_advancement(self, host: &mut dyn ServerHost, id: &Identifier, criterion: Option<&str>) -> Result<bool, AdvancementError>;
```

### `award_recipes`

Side: server.
`ServerPlayer.awardRecipes`, as `/recipe give` does: the recipes
unlock in the player's book, with their toasts and the
`player_recipe_discovered` hook, and the client hears of them.
Unknown ids are skipped. The number of recipe displays added, None
for a player it can't reach.

```rust
pub fn award_recipes(self, host: &mut dyn ServerHost, recipes: &[&str]) -> Option<i32>;
```

### `award_stat`

Side: server.
`Player.awardStat(stat, amount)`: adds `amount`, as the game does
for its own counts, so `player_stat_award` hears it and may rewrite or cancel
it, and scoreboard criteria follow. False for a player it can't
reach.

```rust
pub fn award_stat(self, host: &mut dyn ServerHost, stat_type: StatType, key: &str, amount: i32) -> bool;
```

### `block_breaking`

Side: client.
The local player's predicted breaking state, including Idle. None for
stale, nonlocal or fake handles and outside a logged-in client world.

```rust
pub fn block_breaking(self, host: &dyn ClientHost) -> Option<BlockBreakingState>;
```

### `break_canceled`

Side: server.
`CommonHooks.fireBlockBreak`: whether the player's break of the block at `pos` in their
level would be refused or canceled, asked as `ServerPlayerGameMode.destroyBlock` asks it,
without breaking anything, for a mod that breaks the block itself afterwards. True when
the player's checks refuse it (a spectator, an adventure player whose tool can't break it,
a held item that can't break blocks, a game master block without the permission) or a
`break_block` listener cancels it; those listeners hear it as a break. As in vanilla, a
held debug stick takes the break as a click and selects its next property. Asked from
inside eight other breaks or asks, it is refused, as `player_destroy_block` is. None for
a stale handle, a player who isn't here, is dead or is in another level than the one in
place, an unloaded block, a refused nesting and a client.

```rust
pub fn break_canceled(self, host: &mut dyn ServerHost, pos: [i32;3]) -> Option<bool>;
```

### `can_eat`

Side: both.
`Player.canEat(always)`: an invulnerable player (creative), `always`
(food that can always be eaten) or a food level below 20.

```rust
pub fn can_eat(self, host: &dyn Host, always: bool) -> Option<bool>;
```

### `can_harm`

Side: server.
`ServerPlayer.canHarmPlayer(other)`: whether `player` may hurt `other`: the `pvp` game
rule is on, and their teams allow it (allies on a team without friendly fire cannot,
`Player.canHarmPlayer`). Attacks, arrows and tridents ask the same. None when either
handle is stale or unavailable.

```rust
pub fn can_harm(self, host: &dyn Host, other: PlayerRef) -> Option<bool>;
```

### `can_use_game_master_blocks`

Side: server.
`Player.canUseGameMasterBlocks`: `abilities.instabuild` and a permission level of
at least 2, as command blocks, structure blocks and jigsaws ask.

```rust
pub fn can_use_game_master_blocks(self, host: &dyn Host) -> Option<bool>;
```

### `clear_post_effects`

Side: server.
`ServerPlayer.clearPostEffects`: clears every active post effect on the player, marks
the list dirty for `ClientboundPostEffectsPacket` at the end of the player's tick, and
returns `Ok(true)`. Returns `Ok(false)` without marking dirty when the list was already
empty. Works for parked, acting, displaced and fake players. Refuses with
`PlayerWorldRefusal`: `Client` on a client, and `Stale` for a stale or offline player.

```rust
pub fn clear_post_effects(self, host: &mut dyn ServerHost) -> Result<bool, PlayerWorldRefusal>;
```

### `client_brand`

Side: both.
The brand the player's client announced when it connected (`ServerPlayer.clientBrand`),
empty when it sent none. Displaced connected players keep theirs; an acting player with
no known connection has an empty one. None for a stale or unavailable player.
The brand borrows the host.

```rust
pub fn client_brand(self, host: &dyn Host) -> Option<&str>;
```

### `clone_item_stack`

Side: both.
`BlockState.getCloneItemStack(level, pos, include_data)` for `player`: the stack Pick
Block gives for the block at `pos`, before block-entity data is copied onto it
(`addBlockDataToItem`). On a server it is the block's own item (a crop's seed, a piston
head's piston...) unless a block Part's `clone_item_stack` answers in its place, so it
**runs that hook** with this player. On a client it returns the pure vanilla/common
`getCloneItemStack` answer for the local player without firing the server-only
`clone_item_stack` block Part hook. `include_data` is what the block is told, true for a
creative pick with Ctrl. Neither reach nor game mode is checked, and nothing is given.
None for an empty stack (air), a stale handle or player, a dead server player, a non-local
client player, a level other than the one in place, or an unloaded position.

```rust
pub fn clone_item_stack(self, host: &dyn Host, level: LevelRef, pos: [i32;3], include_data: bool) -> Option<ItemStack>;
```

### `collision_flags`

Side: both.
The collision flags the player's last move left (`Entity.horizontalCollision`,
`minorHorizontalCollision`, `verticalCollision`, `verticalCollisionBelow`).
On the client, reads the local player's prediction. `Ok(None)` for a stale
or untracked handle and for a connected server guest: the server does not
yet retain collision flags from its position reports.
`Err(LevelReadError::Unavailable)` if the host cannot read player motion.

```rust
pub fn collision_flags(self, host: &dyn Host) -> Result<Option<CollisionFlags>, LevelReadError>;
```

### `connection_type`

Side: server.
Whether the player's connection completed Sunrise's `sunrise:payloads` negotiation
(`ConnectionType::Sunrise`) or did not (`ConnectionType::Other`), mirroring NeoForge's
`ICommonPacketListener.getConnectionType()`.

`Sunrise` is returned only when Sunrise's negotiation ran and matched — never from the
self-declared `minecraft:brand` string ([`PlayerRef::client_brand`]). Kept across
reconfiguration until a new negotiation completes, kept for disconnect callbacks
(`player_logged_out`), and displaced online players keep theirs. Returns `None` on a
client, before the first negotiation finishes, for a stale or offline player, or for a
connectionless fake player.

```rust
pub fn connection_type(self, host: &dyn Host) -> Option<ConnectionType>;
```

### `container_counter`

Side: server.
The player's container counter (`ServerPlayer.containerCounter`): the window id the
last menu opened for them took, 0 until one opens. Every menu the server opens for
them advances it first, as vanilla's `nextContainerCounter` does, to `counter % 100 + 1`
and takes that id: a block's or an entity's container, a mount's inventory, a merchant,
[`PlayerRef::open_mod_menu`](crate::PlayerRef::open_mod_menu), and
[`PlayerRef::next_container_counter`](crate::PlayerRef::next_container_counter). So the
next open takes `container_counter % 100 + 1`, the id a Java `MenuProvider.createMenu`
is handed. None for a player not online here (a stale handle) and on a client.

```rust
pub fn container_counter(self, host: &dyn Host) -> Option<i32>;
```

### `container_menu`

Side: both.
A player's current supported menu, or the inventory menu when none is open.
On a client, only the local player's menu is available: its slots and carried stack
are the client's view (server updates plus local prediction), not server authority.
On a server, refuses crafting tables, merchants, workstations, lecterns, mounts,
stale players and players held out by another active turn. Client screen visibility
does not change the menu's backing indices.
Reads for the acting player use their current inventory, equipment, cursor and ender
contents. On a client, refuses stale players and unsupported menu layouts.

```rust
pub fn container_menu(self, host: &dyn Host) -> Option<MenuRef>;
```

### `counts_for_sleep`

Side: server.
Whether the player counts in the night's sleep count (`SleepStatus.update`): not a
spectator, not a fake player, and not left out through `player_set_sleep_ignored` while
out of bed. None for a stale or unavailable player.

```rust
pub fn counts_for_sleep(self, host: &dyn Host) -> Option<bool>;
```

### `current_item_attack_strength_delay`

Side: both.
`Player.getCurrentItemAttackStrengthDelay()`: the ticks a full charge takes, `20 / attack
speed` from the attack speed attribute with the main-hand item's modifiers.
`Hud.extractCrosshair` draws the full-charge icon when it is above 5 and the target is in
reach. On a client it answers for the local player alone, as
[`player_attack_strength_scale`](Self::player_attack_strength_scale) does. None for a
stale or unavailable player.

```rust
pub fn current_item_attack_strength_delay(self, host: &dyn Host) -> Option<f32>;
```

### `destroy_block`

Side: server.
`ServerPlayerGameMode.destroyBlock`: breaks the block at `pos` in the player's level as
this player breaks it, as FTB Ultimine does for each block of a vein. On a live block,
`break_block` posts in NeoForge `CommonHooks.fireBlockBreak` order: pre-canceled when
the main-hand item, game mode, or game-master permissions refuse the break, and hard
game-mode and game-master restrictions still prevent removal even if a
`#[listener(receive_cancelled)]` listener clears the cancel. Unlike a dig packet
(`handleBlockBreakAction`), this does not check spawn protection, reach, or whether
normal mining could finish the block.
The break runs the block's effects, `player_destroyed_block`, the loot rolled for the
main-hand item and its enchantments, `block_drops` with this player as the breaker, item
wear, the mined statistic and exhaustion. A vein miner can take the drops and experience
in `block_drops` and place them with `LevelRef::pop_resource` and
`LevelRef::award_experience`. Indirect drops (such as a chest's contents) still spawn in
the world. With `into_inventory`, the block's remaining item drops go to the player's
inventory; overflow drops from them as in `Inventory.placeItemBackInInventory`.
Chained calls fire the break hooks without a fixed nesting limit. A break of the same
block from inside its own `break_block` callback does not call it again: it removes the
block as a nested break and the outer call then does nothing more. The position is read
from the level (a column that is not resident is loaded to read it), and `break_block`
fires for what it holds, air included.
True only if this call removed a block. False off the server, for a stale, dead or
out-of-level player, for air, on a restriction or veto, or
if a listener already removed the block or completed a nested player break at that
position in that level (even if a non-air block or fluid remains).

```rust
pub fn destroy_block(self, host: &mut dyn ServerHost, pos: [i32;3], into_inventory: bool) -> bool;
```

### `destroy_progress`

Side: both.
`BlockBehaviour.getDestroyProgress(state, player, level, pos)`: the share of `state`
one tick of mining removes at `pos`, using the tool in `player`'s selected hotbar
slot (never the offhand), the block's hardness, efficiency, effects, block-break
speed, submerged mining and the on-ground penalty, then the `can_harvest_block`,
`player_harvest_check` and `player_break_speed` hooks; or, in place of all that, a block
Part's `destroy_progress` answer for `state`, except from inside such an answer, where it
is that math. `0.0` for an unbreakable state. Nothing requires `pos` to hold `state`. A
server asks a connected or fake player (their state swapped in); a client only its local
player.
None for a stale handle or player, an unknown block state, a dead server player, a
level other than the one in place, and a call from inside one of those hooks, which
would run it again without bound.

```rust
pub fn destroy_progress(self, host: &mut dyn ServerHost, level: LevelRef, pos: [i32;3], state: BlockState) -> Option<f32>;
```

### `dimension`

Side: both.
The dimension the online player is in (`ServerPlayer.level().dimension()`):
`minecraft:overworld`, `minecraft:the_nether`, ... None for a stale
or unavailable player.

```rust
pub fn dimension(self, host: &dyn Host) -> Option<Identifier>;
```

### `disconnect`

Side: server.
Disconnects that player with `reason`, as `/kick` does
(`ServerGamePacketListenerImpl.disconnect`): their client shows it, the log's "lost
connection" line names it, `player_kicked` hears it and a dedicated server records a
`kick` event. The connection closes when the server next polls it, so the calling hook
finishes first; works for the acting player inside their own hook, and without the
world published. A fake (client-less) player leaves through the same removal path:
the leave line is broadcast once and `player_logged_out` fires once at the next poll.
False for a stale or unavailable player, the single-player owner (`/kick` refuses the
owner) and a player whose disconnect is already pending (a second call, also from
`player_kicked`: the first reason stands).
A second disconnect on a guest already leaving is a no-op and keeps the first reason.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn disconnect(self, host: &mut dyn ServerHost, reason: Text) -> Result<bool, TextFormError>;
```

### `drop_stack`

Side: server.
`Player.drop(stack, false, thrown_by_player)`: `stack` is thrown from the player's eyes
along their view as an item entity, with the main hand swinging and `item_toss` asked
first. Nothing is taken from an inventory: the stack is the caller's, taken out through
the item places first, which is what separates it from giving or dropping into the
inventory. `thrown_by_player` names the player as the item's thrower, as the drop key
does. `Ok(None)` when the stack is in the world; otherwise `Ok(Some(stack))` comes back, untouched, for
the caller to put back: an empty stack, a stale or dead player, a player in another level
than the hook's, or a toss a mod canceled (`item_toss`), so a refused drop never loses
items. Invalid API stack conversion returns
`StackWriteError`, as other checked stack writes do.

```rust
pub fn drop_stack(self, host: &mut dyn ServerHost, stack: ItemStack, thrown_by_player: bool) -> Result<Option<ItemStack>, StackWriteError>;
```

### `entity`

The same player as an entity handle.

```rust
pub fn entity(self) -> EntityRef;
```

### `exp_cooldown`

Side: server.
`Player.takeXpDelay`: the ticks before the player can take the next
experience orb.

```rust
pub fn exp_cooldown(self, host: &dyn Host) -> Option<u32>;
```

### `experience`

Side: both.
`Player.experienceLevel`, `experienceProgress` and `totalExperience`.

```rust
pub fn experience(self, host: &dyn Host) -> Option<PlayerExperience>;
```

### `feed`

Side: server.
`FoodData.eat(nutrition, saturationModifier)`: adds `nutrition` to
the food level (0 to 20) and `nutrition * modifier * 2` to the
saturation, which stays at most the food level.

```rust
pub fn feed(self, host: &mut dyn ServerHost, nutrition: i32, saturation_modifier: f32) -> bool;
```

### `food`

Side: both.
`FoodData.getFoodLevel/getSaturationLevel/getExhaustionLevel`; Paper
`HumanEntity#getFoodLevel/getSaturation/getExhaustion`. None until the
guest's body exists, as well as for stale or unavailable players.

```rust
pub fn food(self, host: &dyn Host) -> Option<PlayerFood>;
```

### `game_mode`

Side: both.
`ServerPlayerGameMode.getGameModeForPlayer` on a server; `AbstractClientPlayer.gameMode`
(the entity's resolved `PlayerInfo`) on a client. Paper `HumanEntity#getGameMode`.
None for stale, offline or unavailable players (including displaced outer players), and on
a client before `ADD_PLAYER` resolves the entity's `PlayerInfo`. Distinct from
`player_abilities`, which reads `LocalPlayer.abilities`.

```rust
pub fn game_mode(self, host: &dyn Host) -> Option<GameMode>;
```

### `give_creative`

Side: client.
Creative mode only: puts `stack`, components and all, into the local player's
inventory as `Inventory.add` does: onto matching stacks (the selected slot, the off
hand, the hotbar, then the main inventory), then into empty slots, up to the stack's
effective maximum (`minecraft:max_stack_size` included). Every slot it changed goes to
the server at once as `MultiPlayerGameMode.handleCreativeModeItemAdd` does
(`ServerboundSetCreativeModeSlotPacket`; the off hand is slot 45), even while a
container menu is open. `Ok(Some(remainder))` is what did not fit; nothing is dropped.
Refuses outside a client world (`Unavailable`), for a stale or non-local handle
(`Stale`), outside creative mode (`NotCreative`), or for a stack the item boundary
refuses (`Stack`). A [`CreativeGiveError`] gives nothing (including `FeatureDisabled` when
the connected server does not enable the item's required feature flags).

```rust
pub fn give_creative(self, host: &mut dyn ClientHost, stack: &ItemStack) -> Result<Option<ItemStack>, CreativeGiveError>;
```

### `give_experience_points`

Side: server.
`ServerPlayer.giveExperiencePoints`: adds signed points, or takes them when negative.
The signed, hook-adjusted amount also changes the player's score; a level-up sound plays
in the player's own level. Mending runs only at orb pickup. Returns false for a stale or
unavailable player.

```rust
pub fn give_experience_points(self, host: &mut dyn ServerHost, points: i32) -> bool;
```

### `give_levels`

Side: server.
`Player.giveExperienceLevels`: adds `levels`, or takes them off when
negative, as the anvil and the enchanting table charge with. Below 0
the level, the total and the progress toward the next level are all 0. A level-up sound
plays in the player's own level; the player's score is unchanged.

```rust
pub fn give_levels(self, host: &mut dyn ServerHost, levels: i32) -> bool;
```

### `give_stack`

Side: server.
Gives `stack` as `/give` does, components and all: `Inventory.add` fills matching
stacks, then empty slots (the selected one first); what does not fit is thrown from
the player's eyes with no pickup delay and only they may pick it up. A stack that fits
instead spawns the short-lived, non-pickable `/give` visual and plays the pickup sound.
Refuses, with nothing given, with `Stale`, `Client`,
`Dead` or `Stack`, with no inventory or world changes.
This happens in the player's own level, even when the hook runs in another one.
`Ok(None)` means every item was accepted. The ordinary entity-join hook can still
cancel the overflow drop. If the player's level is unavailable, returns the overflow
as `Ok(Some(rest))` rather than throwing it elsewhere.
An open transaction journals this write; an abort restores the previous value.
Overflow drops, the pickup visual and the sound wait for the outermost commit.

```rust
pub fn give_stack(self, host: &mut dyn ServerHost, stack: ItemStack) -> Result<Option<ItemStack>, PlayerDataRefusal>;
```

### `has_correct_tool_for_drops`

Side: both.
`Player.hasCorrectToolForDrops(state, level, pos)` and `IBlockExtension.canHarvestBlock`
in one answer: whether the tool in `player`'s selected hotbar slot (never the offhand)
harvests `state` at `pos` in `level`, the answer the game itself uses for the dig's
progress, the break's drops and a door's break. It is vanilla's rule (true when the block
needs no tool, else the held stack's `minecraft:tool` rules), then the block's
`can_harvest_block` parts, then the global `player_harvest_check`, so it **runs those
hooks** with this player. Sunrise's sites all share this one answer, unlike NeoForge's
break progress, which skips the block override. Nothing requires `pos` to hold `state`. On
a server a connected or fake player can be asked; on a client only the local player. None
for a stale handle or player, an unknown block state, a dead server player, a level other than the one in place,
a player the client has no state for, and a call from inside either harvest hook
(`can_harvest_block`, `player_harvest_check`), even when asking about a different state.

```rust
pub fn has_correct_tool_for_drops(self, host: &mut dyn ServerHost, level: LevelRef, pos: [i32;3], state: BlockState) -> Option<bool>;
```

### `has_discovered_recipe`

Side: server.
Whether the player's recipe book knows `recipe`
(`ServerRecipeBook.contains`).

```rust
pub fn has_discovered_recipe(self, host: &dyn Host, recipe: &str) -> Option<bool>;
```

### `has_enough_food`

Side: both.
`FoodData.hasEnoughFood`: the food level is above 6, enough to
sprint.

```rust
pub fn has_enough_food(self, host: &dyn Host) -> Option<bool>;
```

### `has_infinite_materials`

Side: server.
`Player.hasInfiniteMaterials`: the `instabuild` ability, which
creative mode gives.

```rust
pub fn has_infinite_materials(self, host: &dyn Host) -> Option<bool>;
```

### `has_item_cooldown`

Side: both.
`ItemCooldowns.isOnCooldown`: whether `group` still has time to run.
On a client, answers for the local player alone from its synced cooldowns;
None for any other player or a stale handle.

```rust
pub fn has_item_cooldown(self, host: &dyn Host, group: &str) -> Option<bool>;
```

### `hidden`

Side: server.
The permission level `player_hide` set for that player, `None` when they are shown. Kept
by UUID, so a player who rejoined hidden reads it too, and read as stored in a world
nobody else can join yet (it applies once the world is opened to others). Refuses with
`PlayerWorldRefusal`: `Client`, and `Stale` for a handle of an earlier open of the world.

```rust
pub fn hidden(self, host: &dyn Host) -> Result<Option<u8>, PlayerWorldRefusal>;
```

### `hide`

Side: server.
Hides that player (a vanish) from the players below permission
`level`, or shows them again (None): from the next tick those players
lose them from the Tab list and the world (their client stops
tracking the player, as it does a spectator), and don't read their
joining or leaving; players of `level` or more still see them, and
a player made an operator meanwhile sees them again. Kept by UUID, even
after this handle disconnects (the player rejoins hidden), until a mod sets it again
or the server stops. Works inside a player's hook too; false for a stale
world epoch and on a client.

```rust
pub fn hide(self, host: &mut dyn ServerHost, level: Option<u8>) -> bool;
```

### `is_creative`

Side: both.
`Player.isCreative`: `gameMode() == GameType.CREATIVE` (authoritative on a server;
resolved `PlayerInfo` on a client, false before `ADD_PLAYER`, distinct from
`player_abilities`' `instabuild`). Paper `HumanEntity#getGameMode`.

```rust
pub fn is_creative(self, host: &dyn Host) -> Option<bool>;
```

### `is_fake`

Side: server.
Whether a live player handle names a connectionless actor.

```rust
pub fn is_fake(self, host: &dyn Host) -> Option<bool>;
```

### `is_secondary_use_active`

Side: both.
`Player.isSecondaryUseActive`: whether the player uses items and
blocks as with sneak held, as vanilla reads it from the shift-key
flag (the same read as `EntityRef::is_shift_key_down`). None for a
stale or unavailable player.

```rust
pub fn is_secondary_use_active(self, host: &dyn Host) -> Option<bool>;
```

### `is_singleplayer_owner`

Side: server.
`MinecraftServer.isSingleplayerOwner`: whether the player is the integrated server's
owner, as `IntegratedServer.isSingleplayerOwner` decides it: by the **name** of the
profile the server launched with ([`Players::singleplayer_profile`]), ignoring case,
not by UUID. Cheats, opening to LAN, join order and permission level don't change it;
whether the player is an operator is [`permission_level`](PlayerRef::permission_level).
An identity read that grants nothing. False on a dedicated server
(`DedicatedServer.isSingleplayerOwner`) and for a stale or unavailable player.

```rust
pub fn is_singleplayer_owner(self, host: &dyn Host) -> bool;
```

### `is_spectator`

Side: both.
`Player.isSpectator`: `gameMode() == GameType.SPECTATOR` (authoritative on a server;
resolved `PlayerInfo` on a client, false before `ADD_PLAYER`, distinct from
`MultiPlayerGameMode` controller state and `player_abilities`). Paper `HumanEntity#getGameMode`.

```rust
pub fn is_spectator(self, host: &dyn Host) -> Option<bool>;
```

### `item_cooldown_percent`

Side: server.
`ItemCooldowns.getCooldownPercent(group, 0)`: what is left of the
group's cooldown, from 1 (just started) to 0 (none).

```rust
pub fn item_cooldown_percent(self, host: &dyn Host, group: &str) -> Option<f32>;
```

### `item_cooldowns`

Side: server.
Every group the player waits on and its ticks left, ordered by
group.

```rust
pub fn item_cooldowns(self, host: &dyn Host) -> Option<Vec<ItemCooldown>>;
```

### `language`

Side: server.
`ServerPlayer.clientInformation().language()`: the language the player's client
announced (`ClientInformation.language`, for example `"en_us"` or `"ja_jp"`).
Returns `"en_us"` (the `ClientInformation` default) for the player running the
server and for an acting player with no connection, as for a client that sent none.
None on a client or for a stale or unavailable player. The text borrows the host;
copy it only to keep it beyond that borrow.

```rust
pub fn language(self, host: &dyn Host) -> Option<&str>;
```

### `last_death_location`

Side: both.
The dimension and block of the player's last death
(`Player.getLastDeathLocation`).

```rust
pub fn last_death_location(self, host: &dyn Host) -> Option<GlobalPos>;
```

### `latency`

Side: server.
The ping the Tab list shows, in milliseconds (`ServerCommonPacketListenerImpl.latency`:
keep-alive round trips averaged three parts old to one part new). 0 until the first
keep-alive answer, for a fake player and for an acting player with no known connection.
Refuses with `PlayerWorldRefusal`: `Client`, and `Stale` for a handle that no longer
identifies a player.

```rust
pub fn latency(self, host: &dyn Host) -> Result<i32, PlayerWorldRefusal>;
```

### `level`

Side: both.
The level the online player is in (`ServerPlayer.level`): on an integrated
server or dedicated server, the player's current dimension; on a client,
the client's level. None for a stale or unavailable player.

```rust
pub fn level(self, host: &dyn Host) -> Option<LevelRef>;
```

### `may_build`

Side: both.
`Player.mayBuild`; Paper `HumanEntity#getGameMode`.

```rust
pub fn may_build(self, host: &dyn Host) -> Option<bool>;
```

### `may_fly`

Side: both.
`IPlayerExtension.mayFly` (NeoForge): whether the player may start flying, by game mode
or ability. Read this rather than `player_abilities`' `may_fly`, which a creative-flight
attribute would not show; Sunrise has no such attribute yet, so today the two agree.
None for a stale or unavailable player.

```rust
pub fn may_fly(self, host: &dyn Host) -> Option<bool>;
```

### `may_use_item_at`

Side: both.
`Player.mayUseItemAt(pos, face, stack)`: whether the player may use `stack` at `pos`, the
block it would be placed in when clicked on its `face`. A player who may build (survival,
creative) always may; an adventure or spectator player only with a stack whose
`can_place_on` component matches the clicked block, the one `pos` lies against. The game's
own use runs the same check (`ItemStack.useOn`, buckets). On a client, answers for the
local player alone against the loaded local level. None for a stale or unavailable
player, and for one in another level than the one in place.

```rust
pub fn may_use_item_at(self, host: &dyn Host, pos: [i32;3], face: BlockFace, stack: &ItemStack) -> Option<bool>;
```

### `name`

Side: server.
The stable name of a connected or acting player, borrowed from the host.
None for a stale or unavailable player; displaced online players retain their identity.

```rust
pub fn name(self, host: &dyn Host) -> Option<&str>;
```

### `needs_food`

Side: both.
`FoodData.needsFood`: the food level is below 20.

```rust
pub fn needs_food(self, host: &dyn Host) -> Option<bool>;
```

### `next_container_counter`

Side: server.
Advances the player's container counter as an open does (`ServerPlayer.nextContainerCounter`:
`counter % 100 + 1`) and returns the new value, opening and closing nothing: the open
menu keeps its own window id. For a mod that models `ServerPlayer.openMenu` when no
window follows the advance, as when `MenuProvider.createMenu` answers `null`: vanilla
advances the counter before it asks, and the next menu opened takes the id after this
one. An aborted transaction does not undo the advance, as it does not undo a menu's open,
except a merchant's window replaced in that same transaction, whose abort puts back the
window and counter it replaced. None for a player not online here and on a client.

```rust
pub fn next_container_counter(self, host: &mut dyn ServerHost) -> Option<i32>;
```

### `nickname`

Side: server.
The name `player_set_nickname` set for that player, borrowed from the host,
`None` when there is none. Refuses with `PlayerWorldRefusal`: `Client`,
and `Stale` for a stale or offline player.

```rust
pub fn nickname(self, host: &dyn Host) -> Result<Option<&str>, PlayerWorldRefusal>;
```

### `on_block`

Side: both.
`Entity.getOnPos()` for this player: the support retained from its last move, otherwise
the block at its feet with vanilla's `1.0E-5F` subtracted from Y. A server guest's feet
come from the authoritative position even before the first motion is stored.
`Ok(None)` for a stale handle or a player with no readable position on this side.
`Err(LevelReadError::Unavailable)` if the host cannot read player motion.

```rust
pub fn on_block(self, host: &dyn Host) -> Result<Option<BlockPos>, LevelReadError>;
```

### `open_chest_menu`

Side: server.
Opens a chest menu of `rows` rows (1 to 6) titled `title` for a connected player, showing
`items` (by slot, padded with empty ones), in place of the menu they had open
(`ServerPlayer.openMenu`): returns the opened [`MenuRef`]. The old menu closes as a close
does, its cursor stack going back to the player's inventory; `replace` says whether the
client is first sent a close for it
(`MenuProvider.shouldTriggerClientSideContainerClosingOnOpen`). `MenuReplace::InPlace`
changes the title and rows without the client centring the mouse again. Packets for the
old window are ignored. Update an open menu's contents through its slots or
[`MenuRef::set_items`], not by opening it again. In a transaction or during a close,
the returned handle names only a staged request and cannot read or change any live menu.
The wire id is allocated when the menu installs, at outermost commit or after the close
and earlier requests. Get the live handle in `player_container_open` or with
`PlayerRef::container_menu`. An abort keeps the current menu and window counter. Errors:
`ClickInProgress` (an active speculative quick move or trade refuses the open),
`PlayerUnavailable`, `Title`, `TitleNotEncodable`, or `Stack`.

```rust
pub fn open_chest_menu(self, host: &mut dyn ServerHost, rows: u8, title: Text, items: Vec<Option<ItemStack>>, replace: MenuReplace) -> Result<MenuRef, OpenMenuError>;
```

### `open_ender_chest`

Side: server.
Opens the player's own ender chest for them with no block, titled `title`: a three-row
`ChestMenu` over their `PlayerEnderChestContainer`, as `EnderChestBlock.useWithoutItem`
opens it (`ChestMenu.threeRows`) but with no active chest, so it stays valid wherever
they go. An item's use, a command or a tick can open it. Its slots are the player's
ender chest itself: clicks, shift-clicks, drags and the close move stacks as an ender
chest block's menu does, and the game writes and saves them. The menu replaces the one
they had open, as `ServerPlayer.openMenu` does, and the mods may cancel it with
`container_opened` (`player_container_open` is the notice after it opened, and cannot
cancel). Inside a hook of the player's own action (`use_item`, `right_click_item`,
`right_click_block`, their command), the menu opens when that action ends, as a block's
menu the same action opens does. Ok(true) inside an action means queued: the menu is
still subject to cancellation when the queue runs; outside one it opened. In a
transaction, `Ok(true)` also means queued, until the outermost commit; an abort drops
the request. `Ok(false)` is an immediate cancellation by a mod or a refusal during an
active speculative quick move or trade action. Errors:
`PlayerUnavailable` (stale, dead, fake, or on a client), or `Title` for a title that
could not cross; nothing opens then.
A request during menu removal also waits until Close returns.

```rust
pub fn open_ender_chest(self, host: &mut dyn ServerHost, title: Text) -> Result<bool, OpenMenuError>;
```

### `open_menu`

Side: server.
Opens a block entity's menu for a connected player (`ServerPlayer.openMenu`).
Returns Stale for an invalidated entity; Ok(false) for a wrong-level player,
non-provider, cancelled open, active speculative quick move or trade action, or an
unconnected player such as a fake player. Inside a transaction, `Ok(true)` means queued;
the provider runs at outermost commit and can still refuse. An abort does not open the menu.
A request during menu removal likewise waits until Close returns.

```rust
pub fn open_menu(self, host: &mut dyn ServerHost, entity: BlockEntityRef) -> Result<bool, BlockEntityError>;
```

### `open_mod_menu`

Side: server.
Opens content mod menu type `menu` for a connected player from anywhere, with no
block (`ServerPlayer.openMenu(provider, extraDataWriter)`): an item's use, an entity,
a command. The menu replaces the one they had open. Its container slots show empty
and their clicks reach `menu_clicked`. `extra` fits within vanilla's 1 MiB
clientbound custom payload limit after the negotiated envelope (at most 29 bytes)
and is available only during construction in
[`crate::MenuScreenOpen::extra`]. `pos`, when given, is offered to the factory and
available later through `screen_pos`. `data` has exactly the menu type's `data_slots`
signed `i32` values. The negotiated blockless payload sends indices `0..=u16::MAX` after
opening; read the received values through [`crate::MenuScreenFrame::data`]. Server code
with the live [`MenuRef`] can change the stored values with [`MenuRef::set_data_slot`]. Pass
`opening_hand` for an item opener regardless of slot backing, or `None` for another opener.
The server remembers that hand's stack for `menu_still_valid`. A type declaring
`owned_slots` uses ordinary clicks and accepts writes through `ItemPlace::MenuSlot`; it may
declare take-only `results` but not a `crafting` grid. The old menu closes on the server as
a close does (its
`removed`, `player_container_close`, the cursor stack and crafting grids back to the
inventory) before the new one is built; `replace` says whether the client is first sent
a close for it, as for [`PlayerRef::open_chest_menu`]. `MenuReplace::InPlace` sends none:
the client keeps its screen and mouse until the new screen replaces it. Returns
`Ok(Some(MenuRef))` for the opened menu, or `Ok(None)` when a mod cancelled the open or a
registered exclusion is out of range. Errors: `NotModMenu`, `OwnedSlotsWithCrafting`,
`PlayerEquipmentWithoutBlock` (a type declaring `player_equipment` opens only from its
block), `ClickInProgress` (an active speculative quick move or trade action cannot open a new screen),
`PlayerUnavailable` (including a client that does not support the blockless layout, a
disconnect in progress or a turn unavailable for the veto), `TooLarge`,
`DataCountMismatch`, `Title` or `TitleNotEncodable`. A cancelled or refused open
does not close the old menu. In a transaction, the returned handle names only the staged
open and cannot read or change any live menu. At outermost commit, after the transaction's
block changes have replayed, the veto runs in the player's level outside the transaction.
The next vanilla window id (`1..=100`) is allocated when the open installs. Get the live
handle with `PlayerRef::container_menu`; an abort keeps the old menu.
An open requested during menu removal also returns a staged handle and waits for Close and
earlier requests for that player. Transfer items into the live menu from
`player_container_open`, after installation.

```rust
pub fn open_mod_menu(self, host: &mut dyn ServerHost, request: ModMenuOpen) -> Result<Option<MenuRef>, OpenMenuError>;
```

### `perform_action`

Side: server.
A fake player acts as a player does, through the game's own path for the action
(`ServerGamePacketListenerImpl.handleUseItemOn` / `handleUseItem` / `handleInteract`'s
ATTACK, and `ServerPlayerGameMode.destroyBlock`), as its packet would run it: reach,
protection and the border, then the action. Once it runs, an effect a fake can't take
part in (a menu, sleep, a ride, another dimension) is stopped where it would start, and
the answer says which; the action's own side effects (the swing, the hooks before it,
vanilla's result) have still happened then. The fake is found once, and its turn
starts at that place in the list. The acting fake's body can obstruct its
own block placement, just as a connected player's can.

```rust
pub fn perform_action(self, host: &mut dyn ServerHost, action: PlayerAction) -> Result<ActionOutcome, ActionRefused>;
```

### `perform_action_scoped`

Side: server.
A machine's one use on the persistent actor, with its private state put back even
when the action refuses. Only the existing guest turn runs gameplay and its hooks.
For placement, choose an eye position that keeps the temporary standing body
clear of the block's collision shape.

```rust
pub fn perform_action_scoped(self, host: &mut dyn ServerHost, action: PlayerAction, setup: PlayerActionSetup) -> Result<ScopedActionResult, ActionRefused>;
```

### `permission_level`

Side: both.
The player's permission level, 0 to 4 (`Player.permissions()`,
`PlayerList.getProfilePermissions`): an op's level, the
single-player owner's 4 with commands allowed. A displaced connected
player keeps their permission level even while their body is unavailable.
On a client, the local player's level as the server last sent it (entity events 24 to
28, `LocalPlayer.setPermissions`), so a mod can tell whether a command it would send
is allowed; None there for any other player. None for a stale or unavailable player.

```rust
pub fn permission_level(self, host: &dyn Host) -> Option<u8>;
```

### `persistent_data`

Side: server.
Borrows the compound mods keep on a server player (NeoForge's `Entity.getPersistentData`),
saved as `NeoForgeData`. An explicitly empty compound is still present. Returns `None`
if no compound is stored, the player is stale or unavailable, or this is a client.
The borrow lasts only as long as the shared Host borrow; clone explicitly for a snapshot.

```rust
pub fn persistent_data(self, host: &dyn Host) -> Option<&Compound>;
```

### `place_block`

Side: server.
Writes `state` at `pos` in `level` for the player, for a state the mod already chose
(an editor's or a schematic's). It is `level_set_block` with a placement's flags
(`NEIGHBORS | CLIENTS`, plus `KNOWN_SHAPE` when `update_neighbour_shapes` is false; without
it the neighbours' shapes update, so fences, walls and stairs connect), so the block entity
follows that write's rules, and then `Block.setPlacedBy` (a bed places its head, a
door its upper half). Before commit, `entity_place` sees the tentative placement,
including block entities and every cell written by `Block.setPlacedBy`, this player
as `placer`, and the staged state adjacent to `pos` opposite `face`. A change to that against state
alone does not invalidate the chosen placement. Cancel discards the tentative placement
and journalled listener writes. If a listener panics, only that listener's tentative writes
are discarded; it does not veto the placement. An enclosing transaction owns the accepted writes and
publishes their updates and placement effects at its root commit.
Nothing else of vanilla's `BlockItem.place`
or `useOn` runs: no check that the block may be placed there (survival, entity
obstruction, build permission, spawn protection), no `placed_block` advancement trigger or
statistic, generic item placement sound or game event, or item use or consumption.
The block callback may produce its own effects.
`setPlacedBy` is not given the player as placer. The state is written as given. Refuses, writing
nothing, with `PlayerWorldRefusal`: `Client`, `Stale`, `Dead`, `StaleLevel`, `OtherLevel`
(that `level` is not the level in place: both placement steps, the write
and `setPlacedBy`, use the supplied level), `UnknownState`, `OutOfWorld`, `NotLoaded`,
`Fenced` (the origin or a direct companion or callback write is held by a carrier transfer),
`InTransaction` (a completed wither pattern in an open Host transaction), `Unchanged`
(that state already stands there, or `level_set_block` returns false), `Canceled` (a
placement veto) or `PlacementChanged` (a written cell no longer holds its tentative
state, is unloaded or is fenced). Neighbour updates follow the level's normal rules.

```rust
pub fn place_block(self, host: &mut dyn ServerHost, level: LevelRef, pos: [i32;3], state: BlockState, face: BlockFace, update_neighbour_shapes: bool) -> Result<(), PlayerWorldRefusal>;
```

### `place_canceled`

Side: server.
`EventHooks.onBlockPlace`: whether a mod cancels the player placing `state` at `pos`, where
the block goes, having clicked the `face` of the block `pos` lies against (the block one
step from `pos` opposite `face`), without placing anything, for a mod that sets the block
itself afterwards. `entity_place` hears it as a single placement by this player against
the block at the clicked position. Nothing else is checked: ask `player_may_use_item_at`
for the game's own rule. Asked from inside eight other breaks or asks, it is refused. None
for a stale handle, a player who isn't here, is dead or is in another level than the one
in place, an unknown state, an unloaded block, a refused nesting and a client.

```rust
pub fn place_canceled(self, host: &mut dyn ServerHost, pos: [i32;3], face: BlockFace, state: BlockState) -> Option<bool>;
```

### `play_sound`

Side: server.
`PlaySoundCommand` for one player: plays sound event `sound` at the
player, for them only, under `source`'s volume slider. The seed is the
request level's random `nextLong`, drawn at the call outside a transaction or when
published at the owning level's outermost commit. `true` means the request was accepted,
not that a client received or played it. A deferred request is discarded on abort or if
the player no longer resolves at commit, without drawing a seed.
Registered events go by ID; other valid keys go by name, with volume and pitch as supplied.

```rust
pub fn play_sound(self, host: &mut dyn ServerHost, sound: &str, source: SoundSource, volume: f32, pitch: f32) -> bool;
```

### `post_effects`

Side: server.
`ServerPlayer.getPostEffects`: the ordered list of post-effect identifiers currently
active on this player (shared with `/posteffect`, persisted with playerdata, and synced
to their client via `ClientboundPostEffectsPacket`). Works for parked, acting, displaced
and fake players. Refuses with `PlayerWorldRefusal`: `Client` on a client, and `Stale`
for a stale or offline player.

```rust
pub fn post_effects(self, host: &dyn Host) -> Result<Vec<Identifier>, PlayerWorldRefusal>;
```

### `previous_game_mode`

Side: server.
`ServerPlayerGameMode.getPreviousGameModeForPlayer`: the mode the
player last left (`previousPlayerGameType`, saved with the player), or
`Some(None)` when they never changed mode. None for a stale or
unavailable player.

```rust
pub fn previous_game_mode(self, host: &dyn Host) -> Option<Option<GameMode>>;
```

### `profile`

Side: server.
`Player.getGameProfile()`: the UUID, name and login properties (skin
`textures` included) of a connected or acting player, borrowed from the host.
Displaced online players keep their profile. An offline-mode player has no
properties. None for a stale or unavailable player.

```rust
pub fn profile(self, host: &dyn Host) -> Option<GameProfile<'_>>;
```

### `recipe_book_settings`

Side: server.
Read one registered custom book's authoritative flags. A fresh book
returns the default pair; an unavailable player or unregistered key
returns None. This never reads a vanilla ordinal or pending client intent.

```rust
pub fn recipe_book_settings(self, host: &dyn Host, book: &RecipeBookTypeKey) -> Option<RecipeBookSettings>;
```

### `remove_fake`

Side: server.
Remove a fake without treating it as a disconnect or saving it.

```rust
pub fn remove_fake(self, host: &mut dyn ServerHost) -> bool;
```

### `remove_item_cooldown`

Side: server.
`ItemCooldowns.removeCooldown(group)`: ends the group's cooldown now,
on the client too (`ServerItemCooldowns.onCooldownEnded`), even while the resident
player is dead.

```rust
pub fn remove_item_cooldown(self, host: &mut dyn ServerHost, group: &str) -> bool;
```

### `remove_post_effect`

Side: server.
`ServerPlayer.removePostEffect`: removes `effect` from the player's active post-effect
list, marks the list dirty for `ClientboundPostEffectsPacket` at the end of the player's
tick, and returns `Ok(true)`. Returns `Ok(false)` without marking dirty when `effect`
was not active. Works for parked, acting, displaced and fake players. Refuses with
`PlayerWorldRefusal`: `Client` on a client, and `Stale` for a stale or offline player.

```rust
pub fn remove_post_effect(self, host: &mut dyn ServerHost, effect: &Identifier) -> Result<bool, PlayerWorldRefusal>;
```

### `repair_items_with_xp`

Side: server.
`ExperienceOrb.repairPlayerItems`: spends `points` on the player's damaged equipment
enchanted with `minecraft:repair_with_xp` (Mending), as an orb's pickup does before it
gives the rest. A piece is drawn at random, repaired by its enchantments' xp rate and the
`xp_repair_ratio` hook, `player_item_mend` fires for it, and what is left repairs again
until no damaged piece is left. Returns the points left over, which a mod that took over
the pickup passes to `PlayerRef::give_experience_points`; the player's experience itself
is not changed. A value of zero or below repairs nothing. None for a stale or unavailable
player.

```rust
pub fn repair_items_with_xp(self, host: &mut dyn ServerHost, points: i32) -> Option<i32>;
```

### `request_recipe_book_settings`

Side: client.
Request a new pair for the local player's negotiated book. True means
queued, not accepted; only an authoritative reply changes saved state.

```rust
pub fn request_recipe_book_settings(self, host: &mut dyn ClientHost, book: &RecipeBookTypeKey, settings: RecipeBookSettings) -> bool;
```

### `reset_recipes`

Side: server.
`ServerPlayer.resetRecipes`, as `/recipe take` does. The number of
recipe displays taken out, None for a player it can't reach.

```rust
pub fn reset_recipes(self, host: &mut dyn ServerHost, recipes: &[&str]) -> Option<i32>;
```

### `reset_stat`

Side: server.
`Player.resetStat`: sets the statistic back to 0, which scoreboard
criteria follow. False for a player it can't reach.

```rust
pub fn reset_stat(self, host: &mut dyn ServerHost, stat_type: StatType, key: &str) -> bool;
```

### `respawn`

Side: server.
Respawns a dead player as their client's Respawn button does
(`ServerGamePacketListenerImpl.handleClientCommand`'s `PERFORM_RESPAWN`, then
`PlayerList.respawn`): at their respawn point, else the world spawn, with
`player_respawned` heard. Call outside any player's hook. A request takes effect only on root transaction commit and may
wait for the destination chunks before the player is alive again. Each refusal is named by
`RespawnRefusal`, checked in this order: `Client`, `InPlayerHook` (a player's state is
swapped in; call it from `server_tick`), `Stale` (no player on this server behind the
handle), `NoConnection` (a fake player, or the world's own player in a single-player
world) and `Alive` (health above 0 and the game not won: the Respawn button
ignores exactly that player; one who has won the game and is watching the End poem is
respawned even alive, as the button does).

```rust
pub fn respawn(self, host: &mut dyn ServerHost) -> Result<(), RespawnRefusal>;
```

### `respawn_config`

Side: server.
`ServerPlayer.getRespawnConfig`: where the player comes back after dying: a bed, a
respawn anchor or a `/spawnpoint`, with the yaw they face and whether it is forced.
`Some(None)` when they have none and respawn at the world spawn. None for a stale or
unavailable player.

```rust
pub fn respawn_config(self, host: &dyn Host) -> Option<Option<PlayerRespawnConfig>>;
```

### `respawn_target`

Side: server.
Where the player would respawn now, without respawning them, as vanilla's own
`EndPortalBlock` asks it (`ServerPlayer.findRespawnPositionAndUseSpawnBlock(false,
DO_NOTHING)`): at their respawn point's bed or charged anchor, standing beside it and
facing it (`ServerPlayer.findRespawnAndUseSpawnBlock`, with a block's
`respawn_position` answer, a forced point where it is free); else, when the point no
longer gives a position, at the world spawn with `missing_respawn_block`
(`TeleportTransition.missingRespawnBlock`); else, with no point or one in a level the
world lacks, at the world spawn (`TeleportTransition.createDefault`): the free column
the spawn search finds around it (`PlayerSpawnFinder`), facing the world spawn's angle.
It has no side effect on the world: an anchor keeps its charge, nothing is told
(`player_respawn_position` is the respawn's), and the player stays where they are. Like
vanilla's read, it loads the respawn point's chunk to FULL, blocking the tick, and the
spawn search asks for the chunk it waits for (`TicketType.SPAWN_SEARCH`). It may put
another level in place for the read, and puts the caller's back before it returns. The
refusals are named by `RespawnTargetUnavailable`, checked in this order: `Stale` (no
player on this server behind the handle), `InPlayerHook` and `Loading`.

```rust
pub fn respawn_target(self, host: &mut dyn ServerHost) -> Result<RespawnTarget, RespawnTargetUnavailable>;
```

### `revoke_advancement`

Side: server.
Revokes an advancement or one of its criteria from `player`, mirroring
`PlayerAdvancements.revoke(holder, criterion)` (and `AdvancementCommands.Action.REVOKE`
when `criterion` is `None`).

With `Some(name)`, revokes that criterion. With `None`, revokes every obtained
criterion. Routes through the same engine path as `/advancement revoke`, firing
`player_advancement_progress` for each revoked criterion and queueing the client's
progress update.

Inside a transaction, validation runs immediately and the returned `bool` reports
whether the change would alter current progress, while the change itself—along with
its messages, hooks and client updates—happens when the outermost transaction
commits and is dropped if it aborts; until then reads see the old progress.

Returns `Ok(true)` when progress changed (or would change inside a transaction) and
`Ok(false)` when nothing was obtained. Refuses clients (`NotServer`), stale, offline,
dead, displaced or unreachable players (`PlayerUnavailable`), unknown advancements
(`UnknownAdvancement`), and unknown criterion names (`UnknownCriterion`).

```rust
pub fn revoke_advancement(self, host: &mut dyn ServerHost, id: &Identifier, criterion: Option<&str>) -> Result<bool, AdvancementError>;
```

### `sees`

Side: server.
Whether `viewer`'s client is shown the player `target` by the rules players are tracked
with (`ServerPlayer.broadcastToPlayer`; Paper's `Player.canSee`): a spectator is seen
only by spectators, and by them only while it watches through its own camera, and a
player hidden with `player_hide` is seen only by players of at least that level.
Distance and chunks are not part of it, so a player out of range is still seen. A player
sees themselves. Refuses with `PlayerWorldRefusal`: `Client`, `Stale` (a handle of the
two no longer identifies a player in the server's list) and `NoConnection` (a fake
player is no one's viewer or target).

```rust
pub fn sees(self, host: &dyn Host, target: PlayerRef) -> Result<bool, PlayerWorldRefusal>;
```

### `selected_slot`

Side: both.
`Inventory.getSelectedSlot`: the hotbar slot the player holds, 0..9. On a client,
[`crate::ClientHost::select_hotbar_slot`] chooses it.

```rust
pub fn selected_slot(self, host: &dyn Host) -> Option<usize>;
```

### `send_bundled_payloads`

Side: server.
Queue `bundle` as one vanilla play bundle (`ClientboundBundlePacket`) for this live
player's connection. Vanilla delivers the entries in order inside one bundle.

Each entry receives the same checks as [`PlayerRef::send_payload`] (token, declaration,
negotiation, direction, raw-channel size and whole-packet framing). Empty bundles are
allowed and sent as an empty vanilla bundle. Bundles with more than
[`PAYLOAD_BUNDLE_LIMIT`] entries return [`PayloadSendError::BundleTooLarge`]; sends
outside play return [`PayloadSendError::WrongProtocol`]; `Droppable` channels return
[`PayloadSendError::DroppableInBundle`]. A bundle is never sent in part. Publication
waits for root commit; abort publishes nothing.

```rust
pub fn send_bundled_payloads(self, host: &mut dyn ServerHost, bundle: &PayloadBundle) -> Result<PayloadAccepted, PayloadSendError>;
```

### `send_map`

Side: server.
Sends the player `uuid` the whole picture of map `map_id`: 128 x 128
colours (`MapColor` ids times 4 plus the shade, row by row), scale 0,
locked, no decorations, as `ClientboundMapItemDataPacket`. A filled
map the mod gives with that `minecraft:map_id` then shows it in hand
and in item frames; the server keeps nothing (a map id with no saved
map is never sent again by the game), so send it again after the
player joins. Use ids far from the world's own (they count up from 0).
False for a player not here, or `colors` not 16384 long.

```rust
pub fn send_map(self, host: &mut dyn ServerHost, map_id: i32, colors: &[u8]) -> bool;
```

### `send_payload`

Side: server.
Queue exact application bytes for this live player's connection. The channel
must be declared locally and negotiated for the current phase and direction.
Publication waits for root commit; abort publishes nothing. Queued is not a
delivery acknowledgement. No generic registered-body or per-tick count cap applies.

```rust
pub fn send_payload(self, host: &mut dyn ServerHost, id: &PayloadId, bytes: PayloadBytes) -> Result<PayloadAccepted, PayloadSendError>;
```

### `send_ping`

Side: server.
Queues a play ping with the signed 32-bit `id` for this player's current connection.
Success means the packet was admitted to the outbound queue (or the current transaction's
batch), not that it was delivered or answered. An unmodded client echoes the ID in a play
pong, observable in `player_pong`. This is separate from keep-alive and does not measure
or change the player's latency.
Refuses with [`PlayerPingRefusal`] if the handle is stale, the player has no open play
connection, or the send cannot be queued.

```rust
pub fn send_ping(self, host: &mut dyn ServerHost, id: i32) -> Result<(), PlayerPingRefusal>;
```

### `set_abilities`

Side: server.
Stores a server player's `Abilities` and tells their client
(`ServerPlayer.onUpdateAbilities`). They stay as written until the
player's game mode changes (`GameType.updatePlayerAbilities`), and are
saved with the player. The two speed values are stored as supplied, like
`Abilities.setFlyingSpeed` and `setWalkingSpeed`. Returns false for a stale,
unavailable or displaced outer player.

```rust
pub fn set_abilities(self, host: &mut dyn ServerHost, abilities: PlayerAbilities) -> bool;
```

### `set_attack_strength_ticker`

Side: server.
Sets `LivingEntity.attackStrengthTicker`, which a Java mod writes through an accessor:
a mod that strikes several targets in one gesture sets the swing's value back before
each [`player_attack`](Self::player_attack), since each one resets it. Any value is
kept as given, as vanilla's field takes it: `Player.getAttackStrengthScale` clamps the
charge it gives to 0..=1. The player's client is not told, as vanilla doesn't sync the
field. False for a stale handle, a player who isn't here and a client.

```rust
pub fn set_attack_strength_ticker(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_body_yaw`

Side: client.
Sets the local player's current body yaw in degrees (`LivingEntity.setYBodyRot`).
The view, head, previous body angle and packets are unchanged. `Ok(false)` for a stale,
nonlocal, or unavailable player. Returns `Err(LevelWriteError::Unavailable)` when the
host cannot write living state. Does not change frame extraction order.

```rust
pub fn set_body_yaw(self, host: &mut dyn ClientHost, yaw: f32) -> Result<bool, LevelWriteError>;
```

### `set_chunk_areas`

Side: server.
The calling mod's chunk areas for this player, in place of the ones it asked before; an
empty slice withdraws them, and other mods' areas stay. The engine keeps each area's
chunks loaded with a ticket of its own (`Loaded`, or `Ticking` as a player's simulation
ticket), generates what is missing, and sends a level besides the player's own to a client
that can view it. In the player's own level, a Sunrise client of this build is sent an
area's chunks past its view too, and they count as tracked (their block changes, entities
and passages go with them, and a passage may lead into them); to vanilla's, nothing past
its view is sent. A chunk no area covers any more is forgotten 52 ticks later. An area
counts as no player for spawning, sleeping, raids or any other rule. Areas are never saved
and end when the player leaves. A call that breaks a limit changes nothing and names it.

```rust
pub fn set_chunk_areas(self, host: &mut dyn ServerHost, areas: &[ChunkArea]) -> Result<(), ChunkAreaRefusal>;
```

### `set_ender_chest_slot`

Side: server.
`PlayerEnderChestContainer.setItem(slot, stack)`: `stack` (None empties it) in ender
chest slot `slot` (0 to 26). A player looking into their ender chest is sent the slot
with the open menu's sync. Refuses as `player_set_inventory_slot` does, with
`SlotOutOfRange { last: 26 }` for a slot past 26 (never a panic). The chest is
editable while the player is dead and carries over on respawn.
An open transaction journals this write; an abort restores the previous value.

```rust
pub fn set_ender_chest_slot(self, host: &mut dyn ServerHost, slot: u32, stack: Option<ItemStack>) -> Result<(), PlayerDataRefusal>;
```

### `set_exhaustion`

Side: server.
Sets the exhaustion as it is (Paper's `HumanEntity#setExhaustion`;
vanilla's `FoodData` only adds to it).

```rust
pub fn set_exhaustion(self, host: &mut dyn ServerHost, exhaustion: f32) -> bool;
```

### `set_exp_cooldown`

Side: server.
Sets `Player.takeXpDelay`: no orb is taken for `ticks` ticks. The
change is not reported to `player_exp_cooldown_change`.

```rust
pub fn set_exp_cooldown(self, host: &mut dyn ServerHost, ticks: u32) -> bool;
```

### `set_experience_levels`

Side: server.
`ServerPlayer.setExperienceLevels`: sets the level, keeping the
progress and the total. An actual change fires `player_level_change`;
this absolute write does not ask `player_xp_level_change`.

```rust
pub fn set_experience_levels(self, host: &mut dyn ServerHost, levels: i32) -> bool;
```

### `set_experience_points`

Side: server.
`ServerPlayer.setExperiencePoints`: sets the progress toward the next
level to `points` of the points it needs, kept below a full bar. The
level and the total are kept.

```rust
pub fn set_experience_points(self, host: &mut dyn ServerHost, points: i32) -> bool;
```

### `set_food_level`

Side: server.
`FoodData.setFoodLevel`: sets the food level as it is, unclamped,
as vanilla does.

```rust
pub fn set_food_level(self, host: &mut dyn ServerHost, level: i32) -> bool;
```

### `set_game_mode`

Side: server.
Changes a player's game mode as `ServerPlayer.setGameMode` and
`/gamemode` do, including the cancellable change hook and ability
updates. Returns false for a stale or unavailable player, an active
outer guest, no change, or a canceled change.

```rust
pub fn set_game_mode(self, host: &mut dyn ServerHost, mode: GameMode) -> bool;
```

### `set_inventory_slot`

Numbers: 0..35 main (0..8 hotbar), 36..39 feet to head, 40 offhand,
41 body, 42 saddle. ItemPlace uses 100..103 for armour and -106 for offhand;
InventoryMenu has no 41 or 42.
`Inventory.setItem(slot, stack)` by [`PlayerRef::with_inventory`]'s numbers: `stack` (None
empties it) goes into that slot as `/item replace entity <player> <slot>` puts it,
without the slot's item check, so a worn slot takes any item; the equip sound and
equipment changes follow for 36 to 42. The client is sent the slot with the tick's
inventory sync (`ContainerSetSlot`), as vanilla's `broadcastChanges`. Each refusal
writes nothing and is named by `PlayerDataRefusal`: `Stale` (no online player behind
the handle or the player's state is unavailable), `Client`, `SlotOutOfRange` (a slot
past 42, never a panic) and `Stack` (an item the world lacks, a count or damage the
item does not allow). A resident dead player can still be edited.
An open transaction journals this write; an abort restores the previous value.
Equipment effects wait for the outermost commit.

```rust
pub fn set_inventory_slot(self, host: &mut dyn ServerHost, slot: u32, stack: Option<ItemStack>) -> Result<(), PlayerDataRefusal>;
```

### `set_item_cooldown`

Side: server.
`ItemCooldowns.addCooldown(group, ticks)`: starts (or restarts) the
group's cooldown, and the player's client draws it on every item of the
group (`ServerItemCooldowns.onCooldownStarted`). A resident dead player can still be edited.

```rust
pub fn set_item_cooldown(self, host: &mut dyn ServerHost, group: &str, ticks: i32) -> bool;
```

### `set_last_death_location`

Side: server.
`Player.setLastDeathLocation`: stores where the player died, or
forgets it for None. The client hears of it with the player's next
respawn, as in vanilla. A resident dead player can still be edited.
False if the server player's state is unavailable.

```rust
pub fn set_last_death_location(self, host: &mut dyn ServerHost, location: Option<GlobalPos>) -> bool;
```

### `set_nickname`

Side: server.
Shows `nickname` in place of that player's name in chat (their
messages, `/me`, `/msg`) and in the Tab list; None shows their name
again. Hovering the shown name gives the real one, which stays in the
log, commands, selectors and the server's events. Kept until a mod
sets it again or the server stops (also if they leave and come back).
Plain text: the mod checks it (its length, other players' names). False when the server list is unavailable,
the handle is stale or the player isn't online.

```rust
pub fn set_nickname(self, host: &mut dyn ServerHost, nickname: Option<&str>) -> bool;
```

### `set_persistent_data_key`

Side: server.
Sets one literal NBT `key` in the server player's `NeoForgeData`; `None` removes only
that key. Setting a value creates the compound if absent; removing a missing key does
nothing, and removing the last key leaves a present, empty compound. Other keys are
unchanged. Data is saved with the player, never sent to clients, and raises no notice.

A death respawn or the first exit from the End carries only `PlayerPersisted`, whatever
its type, as in NeoForge; dimension changes, later exits and teleports keep all keys.
This is for ports; new mods should use attachments.

Refuses with [`PlayerPersistentDataError`] and writes nothing if the player cannot be
written or the entry cannot be saved. Both living and dead online players on the server
accept edits, matching NeoForge's `Entity.getPersistentData()` and
`ServerPlayer.restoreFrom()`. An open transaction journals the edit; aborting restores
the previous value, including absence of the compound.

```rust
pub fn set_persistent_data_key(self, host: &mut dyn ServerHost, key: &JavaString, value: Option<&Tag>) -> Result<(), PlayerPersistentDataError>;
```

### `set_recipe_book_settings`

Side: server.
Set a registered custom book's authoritative pair. Inside a transaction the write is
rolled back on abort; the outermost commit synchronizes and notifies only the final
changed pair for each player and book. Returns false for an unavailable player or
unknown key. An unchanged pair succeeds without notification.

```rust
pub fn set_recipe_book_settings(self, host: &mut dyn ServerHost, book: &RecipeBookTypeKey, settings: RecipeBookSettings) -> bool;
```

### `set_respawn_config`

Side: server.
`ServerPlayer.setRespawnPosition`, as `/spawnpoint` sets it: the player's respawn point
becomes `config`, or is forgotten for None (they then respawn at the world spawn). The
yaw wraps to -180..180 (`RespawnData.of`) and the `player_set_spawn` hook may cancel the
change, which refuses it. Kept with the player's record. False for a stale or unavailable
player, a dead one, a dimension the game doesn't have, a yaw that is not finite and a
canceled change. During `player_respawn_position` only, the removed original may set
this point even after death, so it can be copied to the replacement for future respawns.

```rust
pub fn set_respawn_config(self, host: &mut dyn ServerHost, config: Option<PlayerRespawnConfig>) -> bool;
```

### `set_saturation`

Side: server.
`FoodData.setSaturation`: sets the saturation as it is, unclamped.

```rust
pub fn set_saturation(self, host: &mut dyn ServerHost, saturation: f32) -> bool;
```

### `set_selected_slot`

Side: server.
`Inventory.setSelectedSlot`: makes `slot` (0 to 8) the hotbar slot the player holds and
tells their client (`ClientboundSetHeldSlot`), as `/clear`-style server code does. A new
slot ends a main-hand use in progress, as the client's own switch does, and asks no
`player_switch_hotbar_slot_pre`: that hook is for the player's own input. Returns false for
a slot past 8 or a stale or unavailable player; true when the player already held `slot`.
A resident dead player can still be edited.

```rust
pub fn set_selected_slot(self, host: &mut dyn ServerHost, slot: usize) -> bool;
```

### `set_sidebar`

Side: server.
Replaces this player's personal sidebar, or clears it with `None`. Only their client
holds it, until cleared or disconnected. It takes the ordinary sidebar slot and the
slot for their current team color, if any. Later world display packets take back the
slots they write; a score update does not. On clear, the world display returns in the
team slots and, if still held by the personal sidebar, the ordinary slot.

Returns `Ok(false)` for a stale or offline player without checking the texts. The title
and both fields of the first 15 lines must fit the trusted scoreboard text codec. If
any is refused, the previous sidebar stays unchanged. Clearing an online player's
already-empty personal sidebar returns `Ok(true)` without sending anything. In a
transaction, an accepted change is sent only on commit, if the connection is still live.

```rust
pub fn set_sidebar(self, host: &mut dyn ServerHost, sidebar: Option<Sidebar>) -> Result<bool, TextFormError>;
```

### `set_sleep_ignored`

Side: server.
Whether that player counts for `players_sleeping_percentage`: an
ignored player who isn't in bed is left out of the players the night
needs asleep, as a spectator is (an away-from-keyboard mod). Kept
until a mod sets it back or the server stops, also if they leave and
come back. False when the server list is unavailable, the handle is
stale or the player isn't online.

```rust
pub fn set_sleep_ignored(self, host: &mut dyn ServerHost, ignored: bool) -> bool;
```

### `set_sleep_timer`

Side: server.
Writes the signed `Player.sleepCounter` without lying down or waking up. The next
`Player.tick` handles the counter as usual. False for a stale or unavailable player.

```rust
pub fn set_sleep_timer(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_statistics`

Side: server.
Replaces the player's live counters with borrowed save JSON, upgrading it as
`ServerStatsCounter.parse` does. An absent `stats` map means empty; decode errors
are logged and recoverable registered entries are retained. Returns `false`
without changing the player if the document is malformed, no map can be decoded,
or the player is stale or unavailable for writes (including dead or displaced).

Omitted counters read as zero. Changed statistic scores follow the replacement,
and changed counts, including zero for removals, go out on the next statistics
request. The normal player save persists the replacement. No `player_stat_award`
hook fires. Inside a transaction the replacement, with its scores, happens when the
outermost transaction commits and is dropped if it aborts; until then reads see the
old counters.

```rust
pub fn set_statistics(self, host: &mut dyn ServerHost, snapshot: &str) -> bool;
```

### `set_total_experience`

Side: server.
Sets `Player.totalExperience`, the `total` that `PlayerRef::experience`
reports, keeping the level, the progress toward the next level, and the player's score.
Generated as `PlayerRef::set_total_experience`. A mod that moves
experience between a player and a block sets the level and progress
with `PlayerRef::set_experience_levels` and
`PlayerRef::set_experience_points`, and the signed total with this.
False, and nothing written, for a stale or unavailable player.

```rust
pub fn set_total_experience(self, host: &mut dyn ServerHost, total: i32) -> bool;
```

### `set_warden_warning_cooldown`

Side: server.
Sets the player's `WardenSpawnTracker.cooldownTicks`: sculk shriekers
they set off don't warn for `ticks` ticks. The level's players share
one tracker here, the integrated server owner's (the shriekers read it
for whoever sets them off), so this is every player's.
False, changing nothing, for anyone but the tracker's owner until each player has their own.

```rust
pub fn set_warden_warning_cooldown(self, host: &mut dyn ServerHost, ticks: u32) -> bool;
```

### `show_block`

Side: server.
Shows that player alone `state` at `pos` in their level (`ClientboundBlockUpdatePacket`
to their client; Paper's `Player.sendBlockChange`), at once. The world is not changed:
the real block comes back when it or its chunk is next sent, as in vanilla, so a mod
sends it again while it still wants it shown. The visual override is not remembered;
it does not itself acknowledge or clear pending client predictions.
Refuses, sending nothing, with `PlayerWorldRefusal`: `Client`, `Stale`, `NoConnection`, `UnknownState` and
`PositionNotSendable` (y outside -2048..=2047, x or z outside -33554432..33554432).

```rust
pub fn show_block(self, host: &mut dyn ServerHost, pos: [i32;3], state: BlockState) -> Result<(), PlayerWorldRefusal>;
```

### `simulate_move`

Side: both.
Simulate one client movement tick for this server player without changing the player.
Refuses stale, absent, dead, spectator or riding players and invalid input.

```rust
pub fn simulate_move(self, host: &mut dyn ServerHost, input: PlayerInput) -> Option<SimulatedMove>;
```

### `sleep_ignored`

Side: server.
Whether `player_set_sleep_ignored` left the player out of the night's sleep count. False
for a player never ignored. None for a stale handle or a player who isn't online.

```rust
pub fn sleep_ignored(self, host: &dyn Host) -> Option<bool>;
```

### `sleep_timer`

Side: server.
`Player.getSleepTimer` (`sleepCounter`): the ticks the player has been in bed, 100 once
asleep long enough (`isSleepingLongEnough`, what the night skip waits for), then
counting up 101 to 109 and back to 0 once they are up. None for a stale or unavailable
player.

```rust
pub fn sleep_timer(self, host: &dyn Host) -> Option<i32>;
```

### `stat`

Side: server.
The value of statistic `stat_type` for `key` (`minecraft:stone`,
`minecraft:jump`...), as `ServerStatsCounter.getValue`: 0 when never
counted. Reads the player's own counter even during a nested turn that
displaces them. In `player_stat_award` the award has not been applied yet.

```rust
pub fn stat(self, host: &dyn Host, stat_type: StatType, key: &str) -> Option<i32>;
```

### `statistics`

Side: server.
An owned snapshot of the player's live counters in the `ServerStatsCounter.toJson`
save format: namespaced keys grouped by statistic type and the current `DataVersion`.
A reachable player without counters has an empty `stats` map. Returns `None` on
a client or for a stale or unavailable player.

```rust
pub fn statistics(self, host: &dyn Host) -> Option<String>;
```

### `stop_sound`

Side: server.
`StopSoundCommand` for one player: their client stops the playing
sounds that match `sound` (an event id) and `source`; `None` matches
any. `true` means the request was accepted, not that a client received or played it.
Inside an open transaction, delivery waits for the owning level's outermost commit in
journal order. A deferred request is discarded on abort or if the player no longer
resolves at commit.

```rust
pub fn stop_sound(self, host: &mut dyn ServerHost, sound: Option<&str>, source: Option<SoundSource>) -> bool;
```

### `supporting_block`

Side: both.
The support block retained from the player's last move (`Entity.mainSupportingBlockPos`),
not a new collision query or a read of the current ground flag. `Ok(None)` if no support
was retained, the handle is stale, or this side does not keep the player's motion.
On the client, reads the local player's prediction.
`Err(LevelReadError::Unavailable)` if the host cannot read player motion.

```rust
pub fn supporting_block(self, host: &dyn Host) -> Result<Option<BlockPos>, LevelReadError>;
```

### `synced_recipe_book_settings`

Side: client.
The local player's last authoritative custom-book pair. None before
negotiation, while resynchronizing, or for a nonlocal/stale handle.

```rust
pub fn synced_recipe_book_settings(self, host: &dyn ClientHost, book: &RecipeBookTypeKey) -> Option<RecipeBookSettings>;
```

### `tab_list`

Side: server.
The lines over and under that player's list of players (Tab):
`ClientboundTabListPacket`, an empty text for none. False when they
aren't on.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn tab_list(self, host: &mut dyn ServerHost, header: &Text, footer: &Text) -> Result<bool, TextFormError>;
```

### `tell`

Side: server.
A system line in that player's chat, also inside a player's hook for
the acting player; false when they aren't on.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn tell(self, host: &mut dyn ServerHost, line: Text) -> Result<bool, TextFormError>;
```

### `text_filtering`

Side: server.
`ServerPlayer.isTextFilteringEnabled`: the text-filtering option the player's client
announced (`ClientInformation.textFilteringEnabled`). False for the player running the
server and for an acting player with no connection, as for a client that sent none. None
for a stale or unavailable player.

```rust
pub fn text_filtering(self, host: &dyn Host) -> Option<bool>;
```

### `touch_item`

Side: server.
`ItemEntity.playerTouch(player)` now: the pickup the game's own pass runs when the item
meets the player, with its pickup-delay and target checks, `item_picked_up` and
`item_picked_up_post`, `Inventory.add` (what does not fit stays on the ground), the
statistic, the advancement criterion, and the take animation and sound. `Ok` of the count
the inventory took: 0 when the delay, the target, a mod or a full inventory refused it.
`Err(Stale)` for a stale player or item handle or a dead player (the game's pickup skips
the dead), and `Err(Unavailable)` on a client.

Not transactional: the pickup commits at once, its take packet and sound included.
Inside an open transaction it is refused with `Err(InTransaction)` and nothing is done.

```rust
pub fn touch_item(self, host: &mut dyn ServerHost, item: ItemEntityRef) -> Result<u32, PickupError>;
```

### `touch_orb`

Side: server.
`ExperienceOrb.playerTouch(player)` now, wherever the orb is: refused while the player's
`takeXpDelay` runs (`Ok(false)`); else `pickup_xp` fires first and a veto, or a listener
that removes the orb, refuses it (`Ok(false)`). Otherwise the delay is set to 2, one of
the orb's count is taken with the take animation and sound, its value goes through
Mending and the rest to the player's experience, and a one-count orb is discarded.
`Ok(true)` when taken. The same for the host's own player and for a LAN guest. `Err` as
for `player_touch_item`, including `Err(InTransaction)`: the orb's take, Mending and the
experience commit at once and are refused inside an open transaction.

```rust
pub fn touch_orb(self, host: &mut dyn ServerHost, orb: ExperienceOrbRef) -> Result<bool, PickupError>;
```

### `trigger_block_use`

Side: server. Fires only `default_block_use`, without a tool.
The engine fires `any_block_use` once when the enclosing block use consumes.
It sees the hand after the use; a replacement stack is visible, unlike vanilla's original object.
Evaluates vanilla predicates and rewards in the player's own level; never reads inventory.
`Ok(())` means reached, even if no criterion matched. Refuses clients (`NotServer`) and
unreachable players or levels (`PlayerUnavailable`). The game resolves the event block
as vanilla does (`BlockUnavailable` on read failure); separate location predicates
check the chunks they need themselves.

```rust
pub fn trigger_block_use(self, host: &mut dyn ServerHost, pos: [i32;3]) -> Result<(), TriggerCriterionError>;
```

### `trigger_consume_item`

Side: server.
Vanilla `CriteriaTriggers.CONSUME_ITEM.trigger(serverPlayer, stack)`, also public
to NeoForge mods. Fires only `minecraft:consume_item` through the food-eating
criterion path, without consuming a stack, awarding a used statistic or reading inventory.
Predicates and rewards run in the player's own level. `Ok(())` means reached,
even if nothing matched. Refuses clients (`NotServer`), unreachable players or levels
(`PlayerUnavailable`) and invalid stacks (`Stack(StackWriteError)`)
before firing.

```rust
pub fn trigger_consume_item(self, host: &mut dyn ServerHost, stack: &ItemStack) -> Result<(), TriggerCriterionError>;
```

### `trigger_criterion`

Side: server.
Fires the mod's criteria trigger `trigger` (`mymod:pipe_connected`)
for `player`: vanilla's
`SimpleCriterionTrigger.trigger`. Each criterion of theirs with that
trigger, not yet granted, of an advancement not yet done, is tested
by `test` and then by its `player` predicate; those that pass are
granted, and an advancement they complete is awarded with its toast,
chat line and rewards, as the game's own triggers award.

The acting player is reached inside their hook; another live player
is reached in their own level. An outer player displaced by a nested turn or a player
whose level could not be entered is unavailable. `Ok(())` means the player was reached,
whether or not anything was granted. A malformed
id is refused, as is an exact built-in trigger key (which uses its own event matcher).
A namespace by itself does not reserve a key.

`test` and the parsed conditions are borrowed for this call only. A failed test stops
further tests in this invocation; earlier matching criteria may already be granted.
A panic is logged and shown in an error toast; later invocations may lend another test.

```rust
pub fn trigger_criterion(self, host: &mut dyn ServerHost, trigger: &Identifier, test: &mut dyn CriterionTest) -> Result<(), TriggerCriterionError>;
```
