# Métodos do host (parte 3/4): levels … services

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: estes são os métodos chamados direto no host do hook (`host.metodo(...)`), por área.
`*Host` vale nos dois lados (leitura), `*ServerHost` só com `&mut dyn ServerHost`, `*ClientHost` só no
cliente. Métodos de um objeto específico ficam nos handles (pasta `Handles/`).

Áreas neste arquivo: levels, living, math, menus, merchants, minecarts, mobs, mod_state, network, payload_drops, payload_tokens, payloads, players, projectiles, recipe_properties, recipes, resources, scoreboard, screens, services

## `LevelsHost` (levels)

The host's methods both sides share of the `levels` area, implemented by the game and reached through [`Host`].

### `chunk`

Side: both.
Find a loaded chunk in an open server level (`ServerChunkCache.getChunkNow`) or in a
logged-in client's loaded level. On a server, a FULL chunk found becomes one of the
level's recent FULL lookups, so a `level.load_chunk` of it before the end of the level's
next chunk tick places no ticket.

```rust
fn chunk(&self, level: LevelRef, pos: [i32;2]) -> Option<ChunkRef>;
```

### `is_loaded`

Side: both.
Whether a mod with the `sunrise-mod.toml` id `id` is installed: a
native or content-only package (Fabric's `FabricLoader.isModLoaded`,
NeoForge's `ModList.isLoaded`). The list is fixed at startup.

```rust
fn is_loaded(&self, id: &str) -> bool;
```

## `LivingHost` (living)

The host's methods both sides share of the `living` area, implemented by the game and reached through [`Host`].

### `living`

Side: both.
The entity as a living entity (vanilla's `LivingEntity`: a mob, a
player, an armor stand or the dragon), or None for another kind or a
stale handle.

On a client, only the local player is one: the client keeps the others'
equipment, effects and health only as far as it draws them. API 382.

```rust
fn living(&self, entity: EntityRef) -> Option<LivingRef>;
```

## `MathHost` (math)

Math selection reads available through [`Host`] on both sides.

### `math_profile`

Side: both.
The native engine's fixed selection for the seven platform-dependent
Java Math operations. This read allocates nothing on the native path.
It identifies behavior, not the machine. See [`MathProfile`] for the algorithms
selected by each profile.

```rust
fn math_profile(&self) -> MathProfile;
```

## `MenusClientHost` (menus)

The client host's methods of the `menus` area, implemented by the game and reached through [`crate::ClientHost`].

### `local_player`

Side: client.
The local player in a logged-in client world.

```rust
fn local_player(&self) -> Option<PlayerRef>;
```

## `MerchantsServerHost` (merchants)

The server host's methods of the `merchants` area, implemented by the game and reached through [`ServerHost`].

### `merchant`

Side: server.
Narrows an entity to a villager or wandering trader, or None for
another kind, a stale handle, or a client.

```rust
fn merchant(&self, entity: EntityRef) -> Option<MerchantRef>;
```

## `MinecartsServerHost` (minecarts)

The server host's methods of the `minecarts` area, implemented by the game and reached through [`ServerHost`].

### `minecart`

Side: server.
Narrows an entity to a minecart of any kind, or None for another kind of
entity, a stale handle, a client, or an entity held out of storage.

```rust
fn minecart(&self, entity: EntityRef) -> Option<MinecartRef>;
```

## `MobsHost` (mobs)

The host's methods both sides share of the `mobs` area, implemented by the game and reached through [`Host`].

### `mob`

Side: both.
The entity as a vanilla Mob: a mob or the ender dragon. Players, armor
stands, stale handles and clients are rejected. Mobs taken out for
ticking are unavailable.

```rust
fn mob(&self, entity: EntityRef) -> Option<MobRef>;
```

## `MobsServerHost` (mobs)

The server host's methods of the `mobs` area, implemented by the game and reached through [`ServerHost`].

### `dragon`

Side: server.
The entity as the ender dragon, or None for another kind, a stale
handle or a client.

```rust
fn dragon(&self, entity: EntityRef) -> Option<DragonRef>;
```

## `ModStateHost` (mod_state)

The host's methods both sides share of the `mod_state` area, implemented by the game and reached through [`Host`].

### `attachment_read_scope`

Side: both.
Borrow this host for an attachment snapshot read in its transaction. Pass the
result to `row.with_value` or `query.get`; it does not open a transaction.

```rust
fn attachment_read_scope(&self) -> Result<AttachmentReadScope<'_>, AttachmentRowError>;
```

### `attachments`

Side: both.
The server-owned holders' attachments; `key.get(host, holder, read)` reads
one through an issued [`AttachmentKey`]. On a client it is the copy of
what the server synced: `set` and `remove` change only the copy.

```rust
fn attachments(&mut self) -> &mut dyn AttachmentStore;
```

## `ModStateServerHost` (mod_state)

The server host's methods of the `mod_state` area, implemented by the game and reached through [`ServerHost`].

### `attachment_validate_write`

Side: server.
Validate the capture's transaction, if any, and residency in the current dimension
immediately before an ordinary journaled attachment write. The token comes from a
captured row, not from disk or the network. Returns `Unavailable` outside the
world phase. In the world phase, `OutsideTransaction` for an expired frame takes
precedence over `StaleHolder` for missing or mismatched residency. This does not
open a transaction.

```rust
fn attachment_validate_write(&self, token: AttachmentWriteToken, ) -> Result<(), AttachmentRowError>;
```

### `cancel_task`

Side: server.
Withdraws the waiting task identified by the opaque capability `id`: returns `true` if it
was still waiting. A panic while dropping an attributed task's captures is reported against
the scheduling mod, disables that mod's delayed callbacks and does not unwind through the
caller.

```rust
fn cancel_task(&mut self, id: TaskId) -> bool;
```

### `schedule_task`

Side: server.
Runs `task` once after `delay_ticks` server ticks, matching vanilla's
`MinecraftServer.schedule(TickTask)` / `BlockableEventLoop.runAllTasks`. Due tasks drain to
exhaustion after both the `server_tick` start hook and the `server_tick` end hook, so
`delay_ticks == 0` runs in the current tick (including `0`-delay tasks scheduled from inside
a running task). A paused server does not advance the delay. Tasks due together run in the
order they were scheduled.

Move owned data into the closure, not the current host or event. The task gets a fresh
server host on the same thread. When scheduled inside a mod call, it runs (and drops on
cancel or shutdown) under that mod's identity. A panic rolls back its journaled writes,
disables that mod's delayed callbacks for the session, and names the mod in the log and
in a system toast offered to `toast_add` in the integrated server owner's window.
The tick and other mods' tasks carry on. If a capture's destructor panics on cancellation
or world close, the same scheduling owner loses its delayed callbacks for the session and
is named in the log and in a system toast that bypasses `toast_add`. Cancellation and
world cleanup continue. A phase refusal rolls back the task and is logged each time
without disabling it.

Tasks whose mod is disabled, or whose delayed callbacks have been disabled, are discarded
when due. Reaching [`MAX_PENDING_TASKS`] logs a warning naming the mod and returns
[`ScheduleError::TooMany`]. Calls outside a mod call also succeed without a shared global
cap. Pending tasks are dropped with the world and are not saved.

```rust
fn schedule_task(&mut self, delay_ticks: u32, task: Box<dyn FnOnce(&mut dyn ServerHost)>, ) -> Result<TaskId, ScheduleError>;
```

### `transaction_lifecycle`

Side: server.
Where the transaction system is (`Transaction.getLifecycle`): none open, one open, a
nested one closing, or the outermost closing while the game tells the world of a commit.

```rust
fn transaction_lifecycle(&self) -> TransactionLifecycle;
```

## `NetworkClientHost` (network)

The client host's methods of the `network` area, implemented by the game and reached through [`crate::ClientHost`].

### `build_play_packet`

Side: client.
Encodes a typed serverbound play packet with the client's vanilla protocol encoder.
Available in client host contexts including setup, without reading a connection or
changing local state. Validates vanilla wire field bounds and applies no gameplay or
local effects; submit the result with `send_packet`.

```rust
fn build_play_packet(&self, request: &PlayPacketRequest, ) -> Result<ServerboundPlayPacket, PacketBuildError>;
```

### `chat_history_limit`

Side: client.
How many messages, wrapped lines and sent lines (`recentChat`) the chat keeps
(`ChatComponent.MAX_CHAT_HISTORY`): vanilla's 100 unless a mod set another cap.

```rust
fn chat_history_limit(&self) -> u32;
```

### `chat_line`

Side: client.
Adds `line` to this client's chat HUD and history (vanilla's
`ChatComponent.addClientSystemMessage`): it shows here only, so
nothing is sent to the server. The Chat option's server-message filter
doesn't hide it (`GuiMessageSource.SYSTEM_CLIENT`), and
`client_chat_received` is not told: vanilla fires that event from
`ChatListener` for lines the server sent, not for lines the client adds
itself. Returns an error if the text exceeds the boundary's size or
nesting limits; rejected text is not added.

```rust
fn chat_line(&mut self, line: Text) -> Result<(), TextFormError>;
```

### `chat_line_tagged`

Side: client.
`chat_line` for a status line the calling mod keeps current: lines are named by `tag`,
a key of the calling mod's own (another mod's equal `tag` is another line). When this
mod already has a line under `tag` in the chat, its text becomes `line` in place: the
line keeps its position among the messages, counts as new for the HUD's fade, and the
chat wraps its lines again (`ChatComponent.refreshTrimmedMessages`); a reader scrolled up
keeps their place, and the replacement is logged as `[CHAT]` and reaches the control
socket like a new message. Otherwise `line` is added as `chat_line` adds it. To move the line to the bottom, call
[`chat_remove_tagged`](Self::chat_remove_tagged) first. A line that left the history
(the cap, a clear) is no longer found, so the next call adds a new one. Outside a mod's
own call it is `chat_line`. Returns an error, adding or changing nothing, if the text
exceeds the boundary's size or nesting limits.

```rust
fn chat_line_tagged(&mut self, tag: &str, line: Text) -> Result<(), TextFormError>;
```

### `chat_remove_tagged`

Side: client.
Removes the calling mod's lines under `tag` from the chat and its history, rewrapping what
is left (vanilla's `ChatComponent.deleteMessage` greys a signed message out; a mod's own
line just goes). Returns how many lines went: 0 when there were none. Another mod's lines
and lines added with `chat_line` are never removed.

```rust
fn chat_remove_tagged(&mut self, tag: &str) -> usize;
```

### `container_click`

Side: client.
Builds a vanilla container click; it needs the host because the packet carries hashed stacks.
Uses this connection's registries and component codecs, refusing components that
cannot be encoded or hashed, unrepresentable IDs/slots and more than 128 changed slots.
Applies no menu checks or local effects; submit the result with `send_packet`.

```rust
fn container_click(&self, request: &ContainerClickRequest, ) -> Result<ServerboundPlayPacket, PacketBuildError>;
```

### `disconnect`

Side: client.
Leaves the server or the single-player world (NeoForge's
`IClientCommonPacketListenerExtension.disconnect(Component)`), at the end of this frame,
not inside the calling hook. With a reason, the disconnect screen shows it (a
single-player world is saved first); with none, it leaves as the pause menu's Disconnect
does. The request belongs to the world it was made in: one made while that world closes
is dropped, never carried into the next. A second call in the same frame replaces the
reason. The retained reason renders in the active language at draw and narration time;
literal text stays unchanged. `DisconnectError::Unavailable` when no server or world is joined.
The reason is local to the client, not encoded into a packet.

```rust
fn disconnect(&mut self, reason: Option<Text>) -> Result<(), DisconnectError>;
```

### `drop_held`

Side: client. Ends only this mod's hold and discards packets it covered,
including overlapping packets. It publishes nothing and keeps the other holds active.

```rust
fn drop_held(&mut self, hold: HoldId) -> Result<(), HoldError>;
```

### `hold_packets`

Side: client. Starts a hold owned by the calling mod on the current joined
physical play connection. It covers subsequent uncancelled engine play sends
and mod packets committed while it is active. Holds can overlap. A pending
packet retains its ordinary writer credit; pressure never releases a hold.
Control replies (including keep-alives, chunk batch acknowledgements and cookies)
bypass holds. Disconnect, protocol changes and aborted travel invalidate the id.

```rust
fn hold_packets(&mut self) -> Result<HoldId, HoldError>;
```

### `open_chat`

Side: client.
Opens the chat screen with `text` typed in for the player to finish and
send; nothing is sent. It can replace an open screen, including another
chat screen or foreground prompt. A new chat instance fires normal opening,
closing and initialization hooks; a veto leaves the old screen untouched.
Returns an error when there is no local player.

```rust
fn open_chat(&mut self, text: &str) -> Result<(), String>;
```

### `release_held`

Side: client. Ends only this mod's hold. Publishes the newly unblocked prefix
in original send order and returns its count, which can be zero. Other holds
still block their packets. `Send` reports a published prefix on transport failure.

```rust
fn release_held(&mut self, hold: HoldId) -> Result<usize, HoldError>;
```

### `send_chat`

Side: client.
Sends directly through `ClientPacketListener.sendChat` or `sendCommand`
(a leading `/` selects the command path). Chat passes through `client_chat`
before signing; commands run the local dispatcher before being sent to the server.
This does not normalize input, check the client's Chat setting or add history.
`Ok(())` means queued, handled locally or intentionally canceled; `Err` means
the play listener was unavailable or local encoding or publication failed.
The server still checks signatures, permissions and chat policy. API 404.

```rust
fn send_chat(&mut self, message: &str) -> Result<(), String>;
```

### `send_packet`

Side: client.
Submits a vanilla play packet to any server, including unrelated plugin
payloads. The body is validated once and outgoing credit is reserved before
acceptance. At root commit the packet joins any active play holds without
releasing its credit, otherwise it publishes. Rollback, disconnect or a
protocol incarnation change cancels it.
Registered and engine-reserved channels are refused: use their payload or
service API. Unrelated plugin bodies retain vanilla's discard-codec limit.
No effects are applied locally. Typed packet builders validate wire fields;
sequence numbers and required client state remain the mod's responsibility.
Chat and commands use `send_chat`, which owns signing. API 409.

```rust
fn send_packet(&mut self, packet: ServerboundPlayPacket) -> Result<(), SendPacketError>;
```

### `set_chat_history_limit`

Side: client.
Sets the chat history cap for this session, as chat-history mods raise
`ChatComponent.MAX_CHAT_HISTORY`, clamped to 1 to 16384. A lower cap trims the oldest
messages, wrapped lines and sent lines now; a higher one lets later ones gather up to it.
The saved command history (`command_history.txt`, 50 commands) keeps its own cap.

```rust
fn set_chat_history_limit(&mut self, limit: u32);
```

## `PayloadDropsHost` (payload_drops)

How many `Droppable` sends the engine dropped, readable on either side through [`Host`].

### `payload_drop_counts`

Side: both.
The drops of `Droppable` channel `id` so far, by cause, over every connection of this
game (a server's clientbound drops, a client's serverbound ones, and the server's
refusals of a client over its byte budget). `None` for a channel that is not `Droppable`
or not declared by an enabled mod. `Err(Unavailable)` when the host has no backend.

```rust
fn payload_drop_counts(&self, id: &PayloadId, ) -> Result<Option<PayloadDropCounts>, LevelReadError>;
```

## `PayloadTokensHost` (payload_tokens)

The typed payload token check both sides share, reached through [`Host`]: what
[`ToServer::send`] and [`ToClient::send`] run before they encode.

### `check_payload_token`

Side: both.
Whether `token` is one this load's registrar handed out: the frozen declaration at its
slot has its id, protocol, direction and schema, and its owning mod is on. Anything
else (forged, from another load, of another type) is `StaleToken`, and nothing is sent.

```rust
fn check_payload_token(&self, token: &PayloadToken) -> Result<(), PayloadSendError>;
```

## `PayloadsServerHost` (payloads)

The group sends, methods of the server host: no one player is their receiver.

### `players_send_payload`

Side: server.
Queue the same application bytes on each of `players`' connections: one crossing and one
buffer for the whole group, where `player_send_payload` repeats both per player. Each
send follows `player_send_payload`'s rules; a player whose send is refused (offline or
stale, no channel, wrong phase, backpressure, framing) is skipped and not counted. Returns
how many sends were accepted, which is 0 for an empty list; a player listed twice is sent
to twice. Publication waits for root commit; abort publishes nothing.

```rust
fn players_send_payload(&mut self, players: &[PlayerRef], id: &PayloadId, bytes: PayloadBytes, ) -> u32;
```

### `send_bundled_payloads`

Side: server.
Queue `bundle` as one vanilla play bundle (`ClientboundBundlePacket`) on each of
`players`' connections, following [`PlayerRef::send_bundled_payloads`]'s per-connection
rules. Validates [`PAYLOAD_BUNDLE_LIMIT`], `Droppable` channel refusal, and all typed
tokens once at the engine boundary before queuing to any player: a refusal returns `Err`
without sending to anyone. Each player whose send fails any per-entry or per-connection
check is skipped for the whole bundle and not counted. Returns how many players accepted
the bundle, which is `Ok(0)` for an empty list after validation succeeds; a player listed
twice is sent to twice. Publication waits for root commit; abort publishes nothing.

```rust
fn send_bundled_payloads(&mut self, players: &[PlayerRef], bundle: &PayloadBundle, ) -> Result<u32, PayloadSendError>;
```

## `PayloadsClientHost` (payloads)

Client connection sends, available during configuration as well as play.

### `has_channel`

Side: client.
Whether the connected server has channel `id` for the connection's current phase
(NeoForge's `ICommonPacketListener.hasChannel`): the test `send_payload_to_server`
makes before it queues anything, so true means that send won't return
`UnsupportedPeer` (it may still refuse the bytes, for their size or under backpressure).
False with no connection, for a channel declared for the other phase or direction, and
for an optional channel the server did not negotiate.

```rust
fn has_channel(&self, id: &PayloadId) -> bool;
```

### `send_payload_to_server`

Side: client.
Queue exact application bytes to the connected server, using the frozen
declaration for its current protocol. Optional absent channels return
UnsupportedPeer. Frame refusal and Backpressure write no application bytes.
The root transaction owns publication and cancellation.

```rust
fn send_payload_to_server(&mut self, id: &PayloadId, bytes: PayloadBytes, ) -> Result<PayloadAccepted, PayloadSendError>;
```

### `server_connection_type`

Side: client.
Whether the connected server completed Sunrise's `sunrise:payloads` negotiation
(`ConnectionType::Sunrise`) or did not (`ConnectionType::Other`), mirroring NeoForge's
`ICommonPacketListener.getConnectionType()`.

`Sunrise` is returned only when Sunrise's negotiation ran and matched — never from the
server's brand string alone. Returns `None` with no connection or before the first
negotiation finishes. Kept across reconfiguration until a new negotiation completes,
and kept for disconnect callbacks (`client_player_logging_out`).

```rust
fn server_connection_type(&self) -> Option<ConnectionType>;
```

## `PlayersHost` (players)

The host's methods both sides share of the `players` area, implemented by the game and reached through [`Host`].

### `item_cooldown_group`

Side: both.
`ItemCooldowns.getCooldownGroup(stack)`: the group `stack`'s
cooldown is filed under, the group its `use_cooldown` component names
(its own, else its item's default), else its item id.

```rust
fn item_cooldown_group(&self, stack: &ItemStack) -> String;
```

### `player`

Side: both.
Resolve a real online player by UUID, never a fake. A fake is reached
through the handle returned by its factory. During a nested player swap,
outer players whose records are displaced return None.

```rust
fn player(&self, uuid: u128) -> Option<PlayerRef>;
```

## `PlayersServerHost` (players)

The server host's methods of the `players` area, implemented by the game and reached through [`ServerHost`].

### `fake_player`

Side: server.
Create or retrieve a connectionless player for the level currently in place.

```rust
fn fake_player(&mut self, level: LevelRef, uuid: u128, name: &str) -> Option<PlayerRef>;
```

### `server_max_players`

Side: server.
The most players who may be on at once (`PlayerList.getMaxPlayers`,
`max-players`), as the server list shows it. Logins at or above the limit
are refused unless they bypass it. None where no server is open to players
(a client, or a server nobody can join).

```rust
fn server_max_players(&self) -> Option<u32>;
```

### `server_set_max_players`

Side: server.
Sets the player limit from the next login and server list ping on
(Paper's `Server.setMaxPlayers`); players already on stay, even when
they are more than the new limit. The existing login bypass still applies
(dedicated operators flagged `bypassesPlayerLimit`). `server.properties`
is not changed, so a restart goes back to its `max-players`.
Writes nothing and refuses with `PlayerLimitRefusal::NotOpen` where no server is open to players,
and with `TooHigh { maximum }` for a limit above `i32::MAX`, as vanilla
keeps the limit in an `int` (Paper's `setMaxPlayers` takes one). Zero is
taken: it refuses all new logins that do not bypass the limit.

```rust
fn server_set_max_players(&mut self, max_players: u32) -> Result<(), PlayerLimitRefusal>;
```

## `PlayersClientHost` (players)

The client host's methods of the `players` area, implemented by the game and reached through [`crate::ClientHost`].

### `cross_passage`

Moves the window's player through `passage` (#3775), one its server told it of, as
Immersive Portals' client does: its feet, where it was a tick ago (so the frames
between two ticks do not jump), its velocity and its look come out at the far side,
turned with the passage, and the server is told the passage and where the feet were.
Nothing else of the player changes: on ground, fall distance, sprinting, what it
uses. The server checks the move to there as any move, then answers with a position
packet that changes nothing (all relative and zero), so the player keeps its velocity;
as any position packet does, it stops mining (a passage crossed while mining aborts
the dig). A refused crossing puts the player back where the server has it
([`Self::last_passage_refusal`] says why). One crossing at a time: the next waits
for the server's answer. Refused, with nothing moved or sent, when not connected to
a server, with no player, while riding, for a passage the window does not hold, when
the feet are more than 20 blocks from the opening, and when a mod's
`client_packet_send` cancels the crossing's payload.

```rust
fn cross_passage(&mut self, passage: PassageId) -> Result<(), PassageCrossError>;
```

### `last_passage_refusal`

Side: client.
The server's refusal of the window's last crossing ([`Self::cross_passage`]) and the
passage it named, until the next crossing; None when it was not refused or no answer
came yet.

```rust
fn last_passage_refusal(&self) -> Option<(PassageId, PassageCrossRefusal)>;
```

### `select_hotbar_slot`

Side: client.
For a client mod: chooses the local player's hotbar slot, `slot` (0 to 8), as
`Inventory.setSelectedSlot` does for a number key. It sends nothing itself: the game
sends the carried-item packet at the next tick's start at the latest, and before the
packets of an attack, a use, an interact, a release, a drop and a continued block break
(not before a block break start). Refused above 8 with `OutOfRange`, without a client
world with `NoWorld`, and for a spectator with `Refused` (its number keys open the
spectator menu), leaving the selection as it was.

```rust
fn select_hotbar_slot(&mut self, slot: u8) -> Result<(), HotbarSlotError>;
```

### `set_collision_exclusions`

Side: client.
For a client mod: the local player's collision exclusions, the client half of
`EntityRef::set_collision_exclusions`, with the same boxes, rules and refusals (a client
with no player of its own answers `Stale`). The client moves its player itself, so a mod
sets the same boxes on both sides: the engine sends neither set to the other.

```rust
fn set_collision_exclusions(&mut self, boxes: &[[f64;6]], ) -> Result<(), CollisionExclusionsError>;
```

### `start_local_player_gliding`

Side: client.
For a client mod: sets the local player's fall-flying flag (`LivingEntity.startFallFlying`)
from `player_tick_pre`, so the tick's own glide detection sends `START_FALL_FLYING` as a
jump-started glide does. This is the raw flag write, not `tryToStartFallFlying`: it does
not check the glider, the ground, levitation or a liquid. `false`, and nothing changes,
with no player of its own.

```rust
fn start_local_player_gliding(&mut self) -> bool;
```

## `ProjectilesServerHost` (projectiles)

The server host's methods of the `projectiles` area, implemented by the game and reached through [`ServerHost`].

### `fishing_hook`

Side: server.
Narrows an entity to a cast fishing hook. None for another kind, a
stale handle, a client, or a hook taken out for its tick.

```rust
fn fishing_hook(&self, entity: EntityRef) -> Option<FishingHookRef>;
```

### `projectile`

Side: server.
Narrows an entity to a projectile: one in the projectile list, a trident
a player threw or a firework rocket. None for another kind, a stale
handle or a client.

```rust
fn projectile(&self, entity: EntityRef) -> Option<ProjectileRef>;
```

### `spawn_projectile_from_rotation`

Side: server. `Projectile.spawnProjectileFromRotation` for a thrown item
projectile: snowball, egg, pearl, potion, experience bottle, wind charge,
or a registered mod thrown type. Constructs at the owner's eyes minus
0.1F blocks (wind charges use eye height directly), sets ownership before
shooting, inherits known movement
(vertical only while airborne), adds to the level and asks `entity_join_level` whether to admit it.
Spread draws x, y, z triangular noise from the new projectile's own random.
Once it is in the level, `stack`'s enchantments run their
`projectile_spawned` effects on it (`Projectile.applyOnProjectileSpawned`):
in the stack's order, each effect's requirements tested with the level
random just before it applies, its own draws from the projectile's random.
Does not consume the stack or apply item-use cooldowns or statistics.
None for an unavailable owner or one in another level, unsupported type,
invalid stack or non-finite shot parameter. Also refuses a stack with a
`projectile_spawned` effect the engine does not apply: `ignite`,
`apply_impulse`, `play_sound` and `all_of` of those apply
(`apply_mob_effect` and `apply_exhaustion` do nothing to a projectile,
as in vanilla); the block, damage, explosion, particle, summon,
function and item-damage effects are refused rather than skipped. No
random is drawn and nothing spawns on those refusals. Unsupported
requirement contexts (including entity flags) and invalid clamped
level-value ranges also refuse before insertion. Type predicates,
random chance and their boolean combinations are supported.
The original stack
is unchanged; carried count is one; the effects see the stack as given.

```rust
fn spawn_projectile_from_rotation(&mut self, owner: LivingRef, entity_type: &Identifier, stack: &ItemStack, offset: f32, power: f32, inaccuracy: f32, ) -> Option<ProjectileRef>;
```

## `RecipePropertiesHost` (recipe_properties)

The host's read-only mod recipe property membership service.

### `mod_recipe_property_contains`

Side: both.
Whether a mod-created recipe property set accepts an item ID. Unknown
sets/items and vanilla keys return false. The server uses its current
load, and clients use the server's last synchronized generation (local
preload before the first packet). The same read on `LoopContext` lets
`menu_slot_rules` filter a slot identically for server and prediction.
Membership reads allocate nothing and perform no registry scans.

```rust
fn mod_recipe_property_contains(&self, set: &str, item: ItemKey) -> bool;
```

## `RecipesHost` (recipes)

The host's methods both sides share of the `recipes` area, implemented by the game and reached through [`Host`].

### `known_recipes`

Side: both.
The `book_id`s of the recipes the player's recipe book holds now
(the server's book on a server); empty outside a world.

```rust
fn known_recipes(&mut self) -> Arc<[i32]>;
```

### `recipe_book_category`

Side: both.
Published asset/data read: available in Setup, Reloading and World.
The validated category and icon of a custom recipe type, or None for
an undeclared/invalid type, before resources load, or outside a world.
Returns the first category in category-id order when a type has several.
This local declaration may include placement predicates; it is not the category
data sent to a remote client. Any invalid declaration refuses the complete generation.
Rebuilt when the recipe table changes. Does not unlock any recipes.

```rust
fn recipe_book_category(&mut self, kind: &str) -> Option<RecipeBookCategory>;
```

### `recipe_ingredient`

Side: both.
Published asset/data read: available in Setup, Reloading and World.
An ingredient from recipe-file JSON text: an item, a `#tag`, or a list
of them, a bare id as `minecraft:` (as vanilla reads it); `test` says
whether a stack fits. Items the game doesn't know are left out; None
for missing tags, invalid ingredients or no known named items, and
outside a world. An existing-empty tag returns an empty ingredient. This helper
parses standalone JSON; it does not bind a mod's custom kind. To test a custom
ingredient already resolved at load, use [`Ingredient::test`]. Invalid JSON is
refused with `RecipeJsonError::InvalidJson`.

```rust
fn recipe_ingredient(&self, json: &str) -> Result<Option<Ingredient>, RecipeJsonError>;
```

### `recipe_result`

Side: both.
Published asset/data read: available in Setup, Reloading and World.
A stack from recipe-file `result` JSON text: `id` (a bare one as
`minecraft:`), `count` (1 by default, up to 99) and `components`. None
without an `id`, for an item the game doesn't know or a count outside
that, and outside a world.
Invalid JSON is refused with `RecipeJsonError::InvalidJson`.

```rust
fn recipe_result(&self, json: &str) -> Result<Option<ItemStack>, RecipeJsonError>;
```

### `recipes_of_type`

Side: both.
Published asset/data read: available in Setup, Reloading and World.
The recipes of registered recipe type `kind` (`minecraft:crafting`, `mymod:crusher`), vanilla's
types and mods' own alike, from `data/<namespace>/recipe/*.json` of vanilla,
the content mods (`.smod`) and the world's data packs, in file order: each
one typed (`Recipe`: its ingredients, results, group, cooking time and
experience, or its stonecutting, smithing or special crafting rule),
together with its JSON. Locally loaded recipes give the original recipe JSON;
synced vanilla serializers give the server's resolved item lists, and synced mod
serializers give the data written by that serializer. Bound native predicates
aren't written into the JSON or sent to clients. The `type` field names the
serializer; this can differ from the reported recipe kind. Dynamic rules are not fixed
outputs; use `LevelRef::recipe_for` for engine-matchable recipe types.
Registered crafting kinds match through LevelRef::recipe_for. Cache other mod-owned
types once per load/reload and match those in mod memory; those return
RecipeLookupError::NotMatchable. These are the
recipes in force (`RecipeManager.getAllRecipesFor`): data packs merged and
load conditions held, so a pack's override or removal shows. A loaded recipe the API
cannot represent is left out of this listing and logged at debug level with its id
and reason; the rest remain in order. This does not change recipe loading. A data pack
changes them on `/reload`, so look them up again when you need them. Empty
for a type nobody uses and outside a world. These are the server's table on
the server thread, a dedicated server or a LAN host; a client, the
single-player window included, sees vanilla's and the content mods' recipes,
not the world's data packs', unless a mod had the server send it the type
(`native_datapack_sync`).

```rust
fn recipes_of_type(&self, kind: &str) -> Arc<[Recipe]>;
```

## `RecipesClientHost` (recipes)

The client host's methods of the `recipes` area, implemented by the game and reached through [`crate::ClientHost`].

### `panel_items`

Side: client.
Shows the panel beside container screens with these items (at most
8192), as the game's own slots in pages, with a search box; the
player's clicks, searches and keys over items, and items dragged off
the panel onto the screen (`PanelEvent::Dropped`), come back as
`panel_event`. The panel is the last mod's to show one; empty
items and no recipe page take yours away.

```rust
fn panel_items(&mut self, mod_id: &str, items: Vec<Stack>);
```

### `panel_recipes`

Side: client.
Shows `page` in mod `mod_id`'s item panel instead of its items, drawn by
the game with its own slots (`RecipePage`, `RecipeView`): a title and a
back button, tabs, and the recipes paged to the panel's height. `None`,
or a page without recipes, shows the items again. The renderer's limits
are cut, never refused: 256 recipes and 16 tabs a page, 27 slots, 4
results and 8 fluids each way a recipe, 64 stacks a slot. The same title
and tab again keep the page the player turned to. Clicks on its slots,
actions, page turns, the back button and tabs come back as `panel_event`.

```rust
fn panel_recipes(&mut self, mod_id: &str, page: Option<RecipePage>);
```

### `panel_search`

Side: client.
Sets the text in mod `mod_id`'s item panel search box (`panel_items`),
called by the panel's owner itself: `mod_id` must be the mod whose hook
or part is making the call and whose panel is showing; any other call
changes nothing, so one mod can't rewrite another's search (another mod
asks the owner, through the owner's published integration). The text,
cut to the box's 50 characters counted in UTF-16 code units as vanilla's
box counts them, goes into the box the next time the owner's panel draws
its box, never during this call: the box's value is replaced, the cursor
goes to its end, the panel goes back to its first page, and the owner
hears `panel_event` `Search(text)`, the event the player's typing sends.
No keystrokes are simulated. A later call before that replaces an
earlier one; the player editing the box first, or another mod taking
the panel, drops it; text the box already holds changes nothing, its
cursor and selection included. Set while no container screen is open,
it waits for the panel to appear. A viewer `jei` clearing its own box
calls `host.panel_search("jei", "")` from one of its hooks. JEI's
`IIngredientFilter.setFilterText`.

```rust
fn panel_search(&mut self, mod_id: &str, text: &str);
```

### `panel_style`

Side: client.
How mod `mod_id`'s item panel (`panel_items`) looks from now on:
`PanelStyle::RecipeBook` (the default: the recipe book's page arrows
and a plain search box), `PanelStyle::Viewer` (square page buttons on
a bar over the items and the viewer's search box, as Sunrise's Recipes
panel draws them) or `PanelStyle::Classic` (JEI's list on Minecraft
1.12: flush right under page buttons that always show and wrap around,
the search box at the foot of the screen with a settings button that
opens the mod's page in Options > Mods). The viewer's look changes
only the drawing; the classic one also lays the panel out. Kept for
the session, whether or not the panel is showing.

```rust
fn panel_style(&mut self, mod_id: &str, style: PanelStyle);
```

### `place_recipe`

Side: client.
Places a recipe in the open screen's grid as a click in the recipe
book does (`ServerboundPlaceRecipePacket`): the inventory's grid or a
crafting table's. `all` places as many as the items allow, as with
Shift. Refused while no such screen is open and for a recipe the
player's book doesn't hold; one missing items shows as a ghost.

```rust
fn place_recipe(&mut self, book_id: i32, all: bool) -> Result<(), String>;
```

### `recipe_book`

Side: client.
The open screen's vanilla recipe book state (`RecipeBookComponent.isVisible`,
`RecipeBookPage.hoveredButton`, `RecipeButton.getCollection` / `getCurrentRecipe`).
`None` when the open screen has no recipe book.

```rust
fn recipe_book(&self) -> Option<RecipeBookView>;
```

### `recipe_book_ids`

Side: client.
The `book_id`s of the recipe `recipe_id` (`minecraft:stick`), the ids
`transfer_recipe`, `place_recipe` and `known_recipes` use: one for each
way the recipe book shows it, in the book's order. For a recipe viewer,
which has the recipe from `recipes_of_type`. A server numbers its
recipes itself and names none of them, so an id is given only when the
server sent the recipe book entry with that number and this client's
own numbering of the recipe agrees with it: the entry is the same
recipe (the same result, category and ingredients), so two different
recipes with identical displays cannot be told apart. Empty otherwise: a
recipe the server sent no entry for (the player's book does not hold
it, or it was removed), one the server numbers differently, one the
book doesn't show (campfire, stonecutting, smithing, a mod's own
type), an unknown id, and outside a world. The answer changes when
the server adds, replaces or removes entries and when recipes reload
or arrive, and no hook announces a recipe book change: query it when
you use it, rather than keeping an answer from `recipes_received`.

```rust
fn recipe_book_ids(&mut self, recipe_id: &str) -> Arc<[i32]>;
```

### `transfer_recipe`

Side: client.
Move available ingredients for a viewer recipe into the open crafting grid,
without requiring the recipe to be learned. The screen shows any refusal.

```rust
fn transfer_recipe(&mut self, book_id: i32);
```

### `transfer_recipe_check`

Side: client.
What `transfer_recipe_id(recipe, false)` would do now for the recipe
with id `recipe` (`minecraft:stick`), worked out by the server without
moving anything: the open mod menu's `menu_transfer` part asked first,
then the grid, with the player's inventory, the grid and every
container a mod lends the grid's recipes (a crafting station's chests,
which the client can't see) counted. Any recipe the server knows,
whether or not the player's recipe book holds it. For a viewer's "+",
to mark the inputs it lacks (`missing_cells`) and, for a mod menu whose
part names them, the ones it could craft (`craftable_cells`). The first
call for a recipe asks and returns None; the answer comes a moment later
and is kept for that recipe while the menu, the inventory and the grid
stay as they were. On a remote server, while the answer is wanted, the
client asks again once the cached answer is one second old. None outside
a screen that takes `transfer_recipe_id` and on a server that doesn't
answer it.

```rust
fn transfer_recipe_check(&mut self, recipe: &str) -> Option<RecipeTransferCheck>;
```

### `transfer_recipe_id`

Side: client.
A viewer's "+" for a recipe by its id, into the open menu: a machine's mod menu as
well as a crafting grid. The server asks the `menu_transfer` part of the open mod menu's
type first, then makes the game's own grid transfer; the screen shows the result as for
`transfer_recipe`. `max` moves as many sets as the items allow (Shift). Shown as
`NotIntoMenu` with no container screen open, in spectator mode, and on a server that
doesn't take viewer transfers. In a solo world or on a LAN host the game is the server:
its own player's transfer takes the same path, part first, then the grid.

```rust
fn transfer_recipe_id(&mut self, recipe: &str, max: bool);
```

## `ResourcesHost` (resources)

The host's methods both sides share of the `resources` area, implemented by the game and reached through [`Host`].

### `list_resources`

Side: both.
The resources of `pack_type`'s stack under folder `directory` of every namespace whose
path ends in `suffix`, one each, in identifier order, as `ResourceManager.listResources`
answers it: `list_resources(PackType::ClientResources, "textures/item", ".png")` gives
`minecraft:textures/item/apple.png` and the rest. An empty `directory` lists a whole
namespace. Metadata files (`.mcmeta`) are never listed, and a name that isn't a valid
identifier is skipped. A side without that stack, or a `directory` that leaves its
namespace, lists nothing. This read never reloads packs.

```rust
fn list_resources(&self, pack_type: PackType, directory: &str, suffix: &str) -> Vec<Identifier>;
```

### `open_resource`

Side: both.
Open the original file from the winning pack, as `ResourceManager.getResource`
and `Resource.open` do, not the bytes merged for a renderer or reload listener.
In priority order, each pack can supply its own file or block lower files
with `filter.block`. Client resources come from the selected asset packs
over the game's assets; server data comes from the selected world data packs
over the game's and mods' data, with `minecraft:vanilla` kept unless disabled.
`identifier` is the resource ID (e.g. `minecraft:models/block/stone.json`
or `mymod:machines/furnace.json`), without the pack's directory prefix.

`Ok(None)` means the resource or stack is absent, including a filtered-out
resource. Lookup or open errors are returned as [`ResourceOpenError`]; I/O
and archive decoding can also fail while reading. A failure never substitutes
a lower pack's bytes. The reader borrows this context's published generation.
It does not reload packs, impose a resource size limit, or read the whole
file on open. Use `std::io::Read::read_to_end` to explicitly keep owned bytes.

```rust
fn open_resource(&self, pack_type: PackType, identifier: &Identifier, ) -> Result<Option<Box<dyn std::io::Read + '_>>, ResourceOpenError>;
```

### `resource_stack`

Side: both.
Every selected pack's copy of resource `identifier` in `pack_type`'s stack, lowest first
and the highest pack's last, as `ResourceManager.getResourceStack` answers it; empty where
no pack supplies it. The stack and the names are those of the selected packs;
[`open_resource`](Self::open_resource) opens the highest pack's own file. A copy that
can't be read is left out, so the last entry can be a lower pack's copy than the one
`open_resource` opens. This read never reloads packs.

```rust
fn resource_stack(&self, pack_type: PackType, identifier: &Identifier) -> Vec<Vec<u8>>;
```

## `ScoreboardServerHost` (scoreboard)

The server host's methods of the `scoreboard` area, implemented by the game and reached through [`ServerHost`].

Every write is the one `/scoreboard` makes on the server's board, so clients, saves and selectors
cannot tell a mod's write from the command. Inside `Host::transaction` the writes apply at once
and an abort puts the board back as it was when the transaction first wrote it.

### `add_objective`

Side: server.
`Scoreboard.addObjective`: a new objective with no number format that does not update
scores' display names, shown nowhere. The name is any string, as the board takes it;
the `/scoreboard` command only reads a single word. Refused with
[`ObjectiveError::NameTaken`] or [`ObjectiveError::UnknownCriteria`].

`display_name` is bounded as every `Text` is: one deeper than 512 component nodes is
refused with [`ObjectiveError::Text`] before any change.

```rust
fn add_objective(&mut self, name: &str, criteria: &str, display_name: Text, render_type: ObjectiveRenderType, ) -> Result<ObjectiveRef, ObjectiveError>;
```

### `add_team`

Side: server.
`/team add`: a new team with its name as display name, no color, no members and
vanilla's default options. The name is any string, as the board takes it. Refused with
[`TeamError::NameTaken`] when a team has it.

```rust
fn add_team(&mut self, name: &str) -> Result<TeamRef, TeamError>;
```

### `display_slot_objective`

Side: server.
`Scoreboard.getDisplayObjective`: the objective shown in the slot, or None.

```rust
fn display_slot_objective(&self, slot: DisplaySlot) -> Option<ObjectiveRef>;
```

### `holder_team`

Side: server.
`Scoreboard.getPlayersTeam`: the team the holder is on, or None when it is on none or
does not resolve. Membership is by the holder's key, so an offline player's name works.

```rust
fn holder_team(&self, holder: ScoreHolder) -> Option<TeamRef>;
```

### `objective`

Side: server.
`Scoreboard.getObjective`: the objective with that name, or None. The name is any
string; saved objectives are there from the world's start.

```rust
fn objective(&self, name: &str) -> Option<ObjectiveRef>;
```

### `set_display_slot`

Side: server.
`Scoreboard.setDisplayObjective`: shows the objective in the slot, or clears the slot
with None. Clients are sent the change by the board's usual per-tick sync. False for a
stale objective.

```rust
fn set_display_slot(&mut self, slot: DisplaySlot, objective: Option<ObjectiveRef>) -> bool;
```

### `team`

Side: server.
`Scoreboard.getPlayerTeam`: the team with that name, or None.

```rust
fn team(&self, name: &str) -> Option<TeamRef>;
```

### `visit_objectives`

Side: server.
`Scoreboard.getObjectives`: visits every objective in the resident board's order.
Vanilla leaves that order unspecified. Return `ControlFlow::Break(())` to stop;
the result is `Ok(Break(()))` on a stop or `Ok(Continue(()))` on completion,
including an empty board. An unavailable board does not call the visitor.

```rust
fn visit_objectives(&self, visit: &mut dyn FnMut(ObjectiveRef) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, ServerReadError>;
```

### `visit_teams`

Side: server.
`Scoreboard.getPlayerTeams`: visits every team in the resident board's order.
Vanilla leaves that order unspecified. Return `ControlFlow::Break(())` to stop;
the result is `Ok(Break(()))` on a stop or `Ok(Continue(()))` on completion,
including an empty board. An unavailable board does not call the visitor.

```rust
fn visit_teams(&self, visit: &mut dyn FnMut(TeamRef) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, ServerReadError>;
```

## `ScoreboardClientHost` (scoreboard)

The client host's methods of the `scoreboard` area, implemented by the game and reached through [`ClientHost`].

### `client_scoreboard`

Side: client.
Borrows the live board sent to this client (`ClientLevel.getScoreboard`).
`Ok(None)` means no logged-in client world; a logged-in world with an empty
board still returns a view. An unavailable read returns [`ClientSessionReadError::Unavailable`].
Only an explicit text or format copy can fail to represent one of the board's fields.

```rust
fn client_scoreboard(&self) -> Result<Option<&dyn ClientScoreboard>, ClientSessionReadError>;
```

## `ScreensClientHost` (screens)

The client host's methods of the `screens` area, implemented by the game and reached through [`crate::ClientHost`].

### `add_toast`

Submit a notification to the window's toast manager. The next toast update offers
it to `toast_add` as `ToastKind::Mod` before inserting or replacing anything.
An accepted matching kind restarts the display time in place; a veto leaves any
existing toast untouched. Calls from `toast_add` itself wait for the following update.
Refuses the whole request if its text or item icon cannot be represented.

```rust
fn add_toast(&self, toast: ModToast) -> Result<(), AddToastError>;
```

### `apply_screen_blur`

Side: client.
Requests vanilla's menu background blur for this frame, with a per-frame guard
so blur is applied at most once per frame. Returns true if blur was newly
requested this frame, or false if it was already applied/requested this frame.
API @API:screen_transparent_background@.

```rust
fn apply_screen_blur(&self) -> bool;
```

### `close_context_menu`

Side: client.
Closes the open context menu without picking anything; false when none is open.

```rust
fn close_context_menu(&mut self) -> bool;
```

### `close_screen`

Side: client.
Closes the open screen as its Escape key does: a container screen
closes as the player's container close (`ServerboundContainerClosePacket`
with the menu's id, then the client menu closed), a pause menu closes
to the game, and another screen runs its own close. The sign editor
sends its sign update (`ServerboundSignUpdatePacket`), as Escape does.
A book closes with nothing sent; a lectern's book closes its menu
(`ServerboundContainerClosePacket`). A confirmation, a server's pack
prompt or a dialog open over another screen is the one that closes.
Declining a required pack disconnects rather than returning to the
screen underneath. The screen hooks fire as for Escape.
The death screen, the code of conduct and a dialog Escape cannot
close do not close this way. A mod's screen opened with
[`mod_screen_open_over_menu`](Self::mod_screen_open_over_menu) returns to its
container screen, the menu still open. False when no screen is open (or,
outside a world, when it cannot act).

```rust
fn close_screen(&mut self) -> bool;
```

### `debug_overlay_visible`

Side: client.
Whether the client draws its debug overlay this frame. Always-on debug entries can
make it visible with F3 off. F1 hides the overlay unless a screen is open.

```rust
fn debug_overlay_visible(&self) -> bool;
```

### `hud_layer_bounds`

Side: client.
Bounding rectangle `[x, y, width, height]` in GUI pixels of a HUD layer's
geometry after viewport and scissor clipping, before other layers can cover it.
Use a vanilla id such as `"minecraft:effects"` or a registered mod layer id.
Returns `Ok(None)` if the layer has not painted visible geometry, including
before it draws, if it is canceled, or outside the HUD pass (including screen render hooks).
Returns `Err(LevelReadError::Unavailable)` outside a client window.

```rust
fn hud_layer_bounds(&self, layer: &str) -> Result<Option<[f32;4]>, LevelReadError>;
```

### `is_input_captured`

Side: client.
Whether the open screen currently captures keyboard typing in a focused text field or
input-capturing widget (`Screen.isInputCaptured` / `EditBox.capturesInput`). False when no
screen is open or while a context menu is open.

```rust
fn is_input_captured(&self) -> bool;
```

### `is_key_down`

Side: client.
Whether a specific key is currently held down.
`key` is the vanilla physical key or mouse button name (`key.keyboard.left.shift`,
`key.mouse.left`, `key.mouse.4`, for example).
Unknown names are not down. Modifier combinations use `ClientHost::modifiers`.

```rust
fn is_key_down(&self, key: &str) -> bool;
```

### `menu_blur_radius`

Side: client.
The user's configured menu background blur radius (`menuBackgroundBlurriness` in options.txt,
usually 0.0 to 10.0; default 5.0). 0.0 means blur is turned off. API @API:screen_transparent_background@.

```rust
fn menu_blur_radius(&self) -> f32;
```

### `mod_screen`

Side: client.
The mod whose own screen is currently open, if one is (Escape, or
another screen replacing it, closes it). This is a live query for the
screen open right now; inside `screen_closing` or `screen_*_post` hooks,
read `event.screen.mod_screen` to identify the screen that received the
event even after a synchronous replacement or close.

```rust
fn mod_screen(&self) -> Option<&str>;
```

### `mod_screen_close`

Side: client.
Closes mod `mod_id`'s own screen, if it is open: to its actual parent screen when opened
as a child screen (including [`ConfigScreenFactory`](crate::ConfigScreenFactory) and
[`mod_screen_open_child`](Self::mod_screen_open_child)), else to the container screen it
was opened over with [`mod_screen_open_over_menu`](Self::mod_screen_open_over_menu) (the
menu stays open), otherwise as Escape closes a screen (back to the game, or to the title
screen with no world).

```rust
fn mod_screen_close(&mut self, mod_id: &str);
```

### `mod_screen_open`

Side: client.
Opens a screen of mod `mod_id`'s own through the normal screen-transition
path (`Gui.setScreen`): `screen_opening` and `screen_closing` fire for the
transition and `screen_init_post` runs once it opens, so the mod mounts
widgets in `screen_init_post`, draws in `screen_render_post`, and takes its
clicks, scroll, keys, and typing there; the mouse is freed, and Escape
closes it. Every mod's own screen has the `ScreenView.id` `mod` and sets
`ScreenView.mod_screen` to its owning mod id, so a mod's screen hooks
check `event.screen.mod_screen == Some("my_mod")` (or live `mod_screen()`
to query the currently open screen). It
doesn't pause a single-player game (as the inventory doesn't). Can replace
any open vanilla screen, title screen, overlay (book, sign editor, dialog,
or prompt), or another mod's screen, running the replaced screen's close
cleanup once hooks allow the transition. Replacing a server-pack prompt
leaves the server's request unanswered, as in vanilla `Gui.setScreen`.
Returns `true` when `mod_id`'s
screen is open, and `false` when cancelled or redirected by
`screen_opening`, while a world or connection is loading, or without a
client window (a headless/dedicated server, the server thread, or
guest-acting contexts). A gamepad can close it (B, Start) and activate
focused mounted controls. That activation does not dispatch screen mouse hooks.

```rust
fn mod_screen_open(&mut self, mod_id: &str) -> bool;
```

### `mod_screen_open_child`

Side: client.
Opens mod `mod_id`'s own screen as a child of the currently open screen (vanilla
`OptionsSubScreen` / `lastScreen` navigation): runs the normal `screen_opening` /
`screen_closing` / `screen_init_post` transition path, preserves the actual parent
screen, and returns directly to that parent when closed via [`mod_screen_close`](Self::mod_screen_close)
or Escape. Refusal or cancellation leaves the caller in place and returns `false`.

```rust
fn mod_screen_open_child(&mut self, mod_id: &str) -> bool;
```

### `mod_screen_open_over_menu`

Side: client.
Opens mod `mod_id`'s own screen over the open menu's container screen and keeps the
menu open under it: vanilla's `Minecraft.setScreen(new Screen(..))` with
`player.containerMenu` untouched, as AE2's sub-screens (`AESubScreen`, the priority and
amount dialogs) open over a terminal. The screen is a mod screen as
[`mod_screen_open`](Self::mod_screen_open) opens one (`ScreenView.id` `mod`,
`ScreenView.mod_screen` its mod; widgets in `screen_init_post`, drawing in
`screen_render_post`, input in the screen hooks), and recipe viewers and other overlays
see it as the open screen. The container screen isn't drawn under it.

The menu keeps syncing, its slots, data and the carried stack stay as they are, and its
buttons and the mod's payloads still reach the server. Escape,
[`close_screen`](Self::close_screen) and [`mod_screen_close`](Self::mod_screen_close)
return to the same container screen with nothing sent (`Minecraft.setScreen(parent)`),
and the mouse stays where it was. When the server closes the menu (its container close,
the player's death) the screen closes to the game; when the server opens another menu,
its screen replaces this one. Any other screen replacing it (the death screen, a
respawn's or level change's, [`mod_screen_open`](Self::mod_screen_open)) ends the menu as
it ends a container screen it replaces: `mod_screen_open` closes it as Escape closes a
container screen.

The container screen is covered, not closed, as NeoForge's `pushScreenLayer` covers a
screen (not as `Gui.setScreen` replaces one): it gets no `screen_closing`, its
`removed()` does not run, and its own state (the recipe book's page and search) stays.
Its mounted widgets and the gamepad's focus belong to it and go while it is covered;
the focus of the sub-screen never carries over to it.

Hooks: `screen_opening` fires from the container screen to `mod` (the vetoable
`ScreenEvent.Opening` of the new screen), then `screen_init_post`. On return,
`screen_opening` (from `mod` to the container screen), `screen_closing` for this screen,
then the container screen's `screen_init_post` again, which mounts its widgets as after
a resize. A `screen_opening` `ModScreen` answer opens that mod's screen over the menu
instead. One level: called while such a screen shows, it replaces it (`screen_closing`
fires for the replaced one) and Escape still returns to the container screen; `true`
with nothing fired when `mod_id`'s is already the one shown.

While the container screen is covered, host queries about the shown container screen
(`screen_slot`, `screen_pos`, `screen_hovered_stack`) answer as with none open, and the
sub-screen's `ScreenView.slots` is 0: its slots stay in the menu, not on this screen.

Returns `true` when `mod_id`'s screen shows over the menu. `false`, with nothing
changed, where `mod_screen_open` refuses (no window, a world loading, a guest's
context), with no container screen of a menu the server opened shown (the world, the
player's own inventory, the creative screen), with a book, sign editor, dialog or prompt
over it, or when `screen_opening` cancels the opening. A `Vanilla` answer returns `false`
too, but changes what shows: that screen opens in place of the container screen, which
hears `screen_closing`, and the menu closes with it (a container close goes to the
server), as when `mod_screen_open` is redirected.

```rust
fn mod_screen_open_over_menu(&mut self, mod_id: &str) -> bool;
```

### `observed_screen_id`

Side: client.
The same screen identifier provided to screen hooks.

```rust
fn observed_screen_id(&self) -> Option<ScreenId>;
```

### `open_context_menu`

Side: client.
Opens a context menu of `entries` with its top left at `at` (GUI pixels, usually the
pointer of the right-click that asked for it), over the open screen: drawn above every
widget, tooltip and clip, moved left or up to stay inside the window, and taking all
mouse and keyboard input until it closes. A click on a row picks it, a click elsewhere
or Escape closes it; the arrow keys move between rows, Right or Enter opens a nested
menu, Left closes one. Picking an action closes the menu, then runs it. Replaces a menu
already open. Returns false, with nothing opened, when no screen is open, for an empty
list, while a pointer grab is active or pending ([`set_pointer_grab`](Self::set_pointer_grab)),
or outside a mod's call; while a menu is open, `set_pointer_grab(true)` returns false
until the menu closes. Closes with the screen. Vanilla and NeoForge have no such widget;
this is Sunrise's.

```rust
fn open_context_menu(&mut self, at: [f32;2], entries: Vec<ContextMenuEntry>) -> bool;
```

### `open_inventory`

Side: client.
Opens the player's inventory as the inventory key does: locally, with
no packet (the player menu is always open on the server). Riding a
vehicle with its own inventory sends the open-inventory player command
(`ServerboundPlayerCommandPacket`), as the key does. False with a
screen already open, for a spectator, in a portal transition, or with
no world.

```rust
fn open_inventory(&mut self) -> bool;
```

### `open_vanilla_screen_child`

Side: client.
Opens vanilla screen `target` as a child of the currently open screen through the normal
`screen_opening` / `screen_closing` / `screen_init_post` transition path, returning to
the actual parent when the child screen closes via Done or Escape. Targets that cannot
open in the current context (for example, [`ScreenTarget::HdrCalibration`] while HDR
output is inactive) or transitions cancelled by `screen_opening` leave the caller in
place and return `false`.

```rust
fn open_vanilla_screen_child(&mut self, target: ScreenTarget) -> bool;
```

### `pointer_grabbed`

Side: client.
Whether the calling mod's own open screen holds the pointer grab
([`set_pointer_grab`](Self::set_pointer_grab)). `false` once the grab has ended by
itself, and `false` for a mod whose screen is not the open one.

```rust
fn pointer_grabbed(&self) -> bool;
```

### `preset_editor_dimensions`

A copy of the open `world_preset_editor` screen's working dimension stems.
Stays available to screen hooks while `world_preset_editor` is open alongside the bound
[`PresetEditor`].

```rust
fn preset_editor_dimensions(&self) -> Option<Compound>;
```

### `reload_overlay_visible`

Side: client.
Whether the resource reload overlay (vanilla's `LoadingOverlay`) is up: from a resource
pack reload's start, whether the player's own selection or a server's packs, until the
overlay has faded out after the reload (`Gui.overlay()`). While it
covers the whole window, between its fade-in and its fade-out, the game draws the
overlay alone and renders no world or screen behind it.

```rust
fn reload_overlay_visible(&self) -> bool;
```

### `screen_exclusion`

Side: client.
Where the open screen draws outside its `rect`, and where mods draw
over it: the recipe book's panel, the creative tab rows, the active
effects beside the inventory, then whatever `screen_exclusion_areas`
adds. Each is `[x, y, width, height]` in GUI pixels; an empty or
non-finite one is dropped. A mod that lays out its own panels
(a recipe viewer) keeps them clear of these. Client-side; empty with
no screen up.

```rust
fn screen_exclusion(&self) -> Vec<[f32;4]>;
```

### `screen_focus`

Side: client.
The currently focused widget rectangle and slider-edit state on the open screen
(`ContainerEventHandler.getCurrentFocusPath` + `AbstractSliderButton.canChangeValue`), or
`None` when no screen widget has focus.

```rust
fn screen_focus(&self) -> Option<ScreenFocus>;
```

### `screen_hovered_stack`

Side: client.
The full stack in the slot under the pointer on the open container or creative screen
(`AbstractContainerScreen.getHoveredSlot().getItem()`), including creative catalog
display slots; `None` over no slot, an empty slot, or with no container or creative
screen open.

```rust
fn screen_hovered_stack(&self) -> Option<ItemStack>;
```

### `screen_pos`

Side: client.
The position of the currently shown mod menu opening. Use
[`crate::MenuScreenOpen::pos`] while constructing its screen instead.
An explicit absent position from the server stays `None`.

```rust
fn screen_pos(&self) -> Option<[i32;3]>;
```

### `screen_slot`

Side: client.
Where the shown mod menu screen for `menu` puts menu slot `slot` from the next
frame (`Slot.x`, `Slot.y` in GUI pixels from the screen's top left, the item's top left
corner): where `set_screen_slot` last put it, else where the screen declared it. `slot`
ranges over the menu's slots as `set_screen_slot` documents. None
for an inactive/hidden slot, a slot the menu does not have, another menu type's screen,
or no shown mod screen.

```rust
fn screen_slot(&self, menu: &str, slot: usize) -> Option<[f32;2]>;
```

### `screen_targets`

Side: client.
Container slot rectangles and scrollable regions drawn on the open screen
(`AbstractContainerMenu.slots`, `AbstractScrollArea`). Empty when no screen is open or
before the current screen has drawn its first frame.

```rust
fn screen_targets(&self) -> ScreenTargets;
```

### `screen_title`

Side: client.
The open menu's title (the block's name, or the one it was given),
as plain text.

```rust
fn screen_title(&self) -> Option<String>;
```

### `screen_widgets`

Side: client.
Live access to the open screen's widgets (both the game's own controls and mounted mod
widgets), exposing the same [`ScreenWidgets`] surface handed to `Hooks::screen_init_pre`
and `Hooks::screen_init_post`. Returns `None` while playing with no screen or overlay open,
or outside a client window.

Mutations take effect on the next frame and on subsequent input; stale widget identifiers
from a closed or rebuilt screen return `false` without panicking. Call from a tick, input,
or widget callback (render hooks hold a read-only `&dyn ClientHost` while drawing reads
the widget override table).

```rust
fn screen_widgets(&mut self) -> Option<&mut dyn ScreenWidgets>;
```

### `set_debug_fps_text`

Side: client.
Adds the calling mod's `text` to the end of F3's frame rate line (vanilla's
`DebugEntryFps`, the line that reads `60 fps T: 120 ...`), after a space, where a mod
shows a state of its own (Dynamic FPS's reduced frame rate) without an entry of its own
that starts off. It stays until the mod sets another text, or `None` or an empty text,
which takes it away; set it when the state changes, not every frame. Several mods' texts follow in mod
load order, and a disabled mod's is left out. Legacy colour codes (§) work; line breaks
become spaces. False, setting nothing, outside a mod's call.

```rust
fn set_debug_fps_text(&self, text: Option<&str>) -> bool;
```

### `set_pointer_grab`

Side: client.
Takes (`grab` true) or gives back (`grab` false) the pointer for the calling mod's own
open screen: the cursor is hidden and held, and the screen hears the device's relative
motion only as `screen_pointer_motion`, unscaled (not as `screen_mouse_moved_pre`, and
never as camera turns), while it stays a screen that draws, takes keys (Escape
included) and has widgets. Vanilla's own screens never hold a grabbed pointer
(`MouseHandler.grabMouse` closes the screen), so this is a Sunrise capability with no
vanilla limit. A mod that wants click-to-capture grabs from its click hook and releases
with `false`.

Returns `true` when the pointer is (or, for `false`, is no longer) held by this mod's
screen. Returns `false` and changes nothing when the open screen belongs to another
mod, when no screen is open, or, for a grab, when the window does not have focus
(`MouseHandler.grabMouse` never grabs an inactive window) or while a context menu is
open ([`open_context_menu`](Self::open_context_menu)). A grab the system then
refuses shows as `pointer_grabbed` false. Releasing a screen that holds no grab returns `true`.

The grab ends by itself when the screen closes by any route, when the window loses
focus, and when the mod unloads. Refocusing does not take it back: call again. The
grab takes effect at the start of the next input event or frame, and
[`pointer_grabbed`](Self::pointer_grabbed) already reports it.

```rust
fn set_pointer_grab(&self, grab: bool) -> bool;
```

### `set_preset_editor_dimensions`

Replace the open `world_preset_editor` screen's working dimension stems. Requires an
overworld, valid dimension ids and type/generator declarations. Returns false outside
`world_preset_editor` or for malformed data; Done commits, Cancel and Escape discard the
copy. Stays available to screen hooks alongside [`PresetEditorDraft::set_dimensions`].

```rust
fn set_preset_editor_dimensions(&self, dimensions: Compound) -> bool;
```

### `set_screen_slot`

Side: client.
Moves menu slot `slot` of the open screen of mod menu type `menu` to `pos`, or
deactivates/hides it with None, as a Java screen that lays its slots out again sets
`Slot.x`/`Slot.y` or toggles `Slot.isActive()` (Tinkers' station layouts). `slot`
ranges over `0..(container_len + player_slots + equipment)`, in menu order
(`AbstractContainerMenu.addStandardInventorySlots`): `0..container_len` indexes
`MenuScreenLayout::slots` (including slots declared `None` at open, which start
inactive and may be activated later with `Some([x, y])`), and the `player_slots` the
menu declared (`MenuScreenOpen::player_slots`) follow: the main inventory's three rows,
then the hotbar. A player slot starts at the screen's `inventory_x`/`inventory_y` grid.
A menu type declaring `player_equipment` adds 5 more (`equipment`; 0 otherwise): the
armour from head to feet, from `armor_x`/`armor_y`, then the off hand at
`offhand_x`/`offhand_y`.
From the next frame the slot is a vanilla slot at that position: the hovered slot (the
18 by 18 box around it), its highlight, its contents, its empty-slot icon and the
recipe book's ghost items; a hidden one is none of these, and is neither a drag target
nor swapped by a number key. A position outside the image is allowed. The change lasts for this
opening: closing the screen and opening it again (or a replacement, even one that reuses
the same window id) starts every container and player slot from its declared place,
shown. Any mod may read, move, activate or hide slots of the open screen for `menu`.
This is client-only and the server never consults it: a locally hidden slot keeps its
item and a shift-click from another slot may still fill it, which is the menu's own
quick-move answer; nothing on the client filters that. It takes `&self`, so a screen
callback may call it every frame; repeating a slot's current place changes nothing and
costs no layout work. Each [`ScreenSlotRefusal`] leaves the layout unchanged.

```rust
fn set_screen_slot(&self, menu: &str, slot: usize, pos: Option<[f32;2]>, ) -> Result<(), ScreenSlotRefusal>;
```

### `set_toasts_held`

Side: client.
Holds new toasts back while `held`, or lets them go: they wait in the toast queue, as
vanilla's do while no slot is free (`ToastManager.freeSlotCount`), and show once no
enabled mod holds them, instead of being dropped as a canceled `toast_add` drops them.
Toasts already on screen go on and leave as usual. Dynamic FPS holds them while the
window is in the background. Each mod's hold is its own; a disabled mod's holds
nothing. False, changing nothing, outside a mod's call.

```rust
fn set_toasts_held(&self, held: bool) -> bool;
```

### `sign_editor`

Side: client.
The sign the sign editor is on, its block position and side; None when
no sign editor is open or outside a world.

```rust
fn sign_editor(&self) -> Option<SignEditView>;
```

### `visible_toasts`

Side: client.
Where the visible toasts are (`ToastManager.visibleToasts`): one `[x, y, width, height]`
in GUI pixels per toast, in vanilla's draw order, as the last frame drew it, slide-in
included, so a toast still sliding in is partly or wholly off the right edge. A recipe
viewer reflows its top-right panel around them. Empty with no toast shown, and while F1
hides the GUI (and so ordinary toasts); the now-playing music toast at the top left is not
one of them.

```rust
fn visible_toasts(&self) -> Vec<[f32;4]>;
```

### `window_focused`

Side: client.
The last window focus state reported by the window system.

```rust
fn window_focused(&self) -> bool;
```

### `window_hovered`

Side: client.
Whether the pointer is over the game window, focused or not, as the window system last
reported its enter and leave. Vanilla 26.3 has a cursor-enter event only; the leave
comes from the window system. With [`Self::window_focused`] false, true means the window
is hovered in the background. False before the pointer has entered the window.

```rust
fn window_hovered(&self) -> bool;
```

### `window_occluded`

Side: client.
Whether the window is fully hidden (occluded): covered by other windows, on another
desktop, or minimized, where the window system reports it (some report only minimizing,
and some nothing). A hidden window's frames are not seen, so a mod may draw less.

```rust
fn window_occluded(&self) -> bool;
```

## `ServicesServerHost` (services)

The server host's methods of the `services` area, implemented by the game and reached through [`ServerHost`].

### `commands`

The commands service.

```rust
fn commands(&mut self) -> &mut dyn Commands;
```

### `levels`

The levels service.

```rust
fn levels(&self) -> &dyn Levels;
```

### `messages`

The messages service.

```rust
fn messages(&self) -> &dyn Messages;
```

### `players`

The players service.

```rust
fn players(&self) -> &dyn Players;
```

### `profiles`

The profiles service.

```rust
fn profiles(&self) -> &dyn Profiles;
```

### `runtime_levels`

The runtime_levels service.

```rust
fn runtime_levels(&mut self) -> &mut dyn RuntimeLevels;
```

## `ServicesClientHost` (services)

The client host's methods of the `services` area, implemented by the game and reached through [`crate::ClientHost`].

### `client_executor`

The calling mod's handle for submitting work to the client thread from any thread.
Obtain it in `client_setup` and clone it into workers that cannot borrow a host.
Returns `None` when the client loop is unavailable or closing, on restricted hosts
such as the client-side `entity_entering_section` callback, or after a task from
the calling mod panicked in this client session.

```rust
fn client_executor(&self) -> Option<ClientExecutor>;
```

### `client_session`

The client_session service.

```rust
fn client_session(&self) -> &dyn ClientSession;
```

### `instance_groups`

Persistent model groups.

```rust
fn instance_groups(&self) -> &dyn InstanceGroups;
```

### `render_assets`

The render_assets service.

```rust
fn render_assets(&self) -> &dyn RenderAssets;
```

### `request_client_quit`

Ask the local client to quit, even from the title screen without a world open.
The client uses the normal Quit Game path after the calling hook returns,
disconnecting from any server and waiting for an integrated server to save
and release its world lock before exiting. This is not a server operation.
Returns `true` if the request was recorded, not if shutdown succeeded;
returns `false` if there is no live client or a quit is pending or underway.

```rust
fn request_client_quit(&self) -> bool;
```

## `ClientSession` (services)

The client_session service, reached through its host.

### `client_boss_bars`

Side: client.
Every boss bar the client holds, in server order: each bar's name and
progress (0 to 1, as drawn). The HUD draws only those that fit within
`guiHeight / 3`. What this client has been sent; `Ok(None)` outside a
logged-in client world. A text conversion error is returned for the failing read.
No plaintext is substituted. Sends nothing.

```rust
fn client_boss_bars(&self) -> Result<Option<Vec<ClientBossBarEntry>>, ClientSessionReadError>;
```

### `client_fishing_hook`

The local player's fishing hook: its position and whether a fish is biting. What
this client tracks; None outside a logged-in client world or when no hook is out.
Sends nothing.

```rust
fn client_fishing_hook(&self) -> Option<ClientFishingHook>;
```

### `client_frame_stats`

Side: client.
Existing local frame counters; None outside a logged-in client world.
This read collects no history and sends nothing anywhere.

```rust
fn client_frame_stats(&self) -> Option<ClientFrameStats>;
```

### `client_language`

Side: client.
A shared snapshot of the applied language code, not a pending options selection.
None outside a logged-in client world. The snapshot can outlive the host borrow
and does not change when a different language is applied. Read `ClientHost::is_paused`
for the applied pause state.

```rust
fn client_language(&self) -> Option<Arc<str>>;
```

### `client_latency`

Side: client.
The local player's latency in milliseconds as the tab list draws it
(`PlayerInfo.getLatency`): the server's smoothed keep-alive average, refreshed by its own
broadcast. 0 before the server's first measurement, as vanilla; None outside a logged-in
client world or before the server lists this player. Sends nothing.

```rust
fn client_latency(&self) -> Option<u32>;
```

### `client_player_skins`

Side: client.
The listed players' skins as the Tab overlay draws them: each player's skin texture path
and whether it uses the slim model. What this client has been sent; None outside a
logged-in client world. Sends nothing.

```rust
fn client_player_skins(&self) -> Option<ClientPlayerSkins>;
```

### `client_server`

Side: client.
The connected server's borrowed text, not a stale reconnect target. None outside
a logged-in client world. External display names are not retained; memory
connections have no address. Friend-invite secrets are redacted.

```rust
fn client_server(&self) -> Option<ClientServer<'_>>;
```

### `client_tab_list`

Side: client.
Borrow the live Tab overlay view, without copying rows or text. `Ok(None)` means
no logged-in client world; an empty list in a logged-in world still has a view.
An unavailable session service returns [`ClientSessionReadError::Unavailable`].
Sends nothing.

```rust
fn client_tab_list(&self) -> Result<Option<&dyn ClientTabList>, ClientSessionReadError>;
```

### `client_titles`

Side: client.
The title, subtitle and action bar on screen now. Each is None once its timer has run
out; the subtitle shows only with a title. What this client has been sent; `Ok(None)`
outside a logged-in client world. A text conversion error is returned for the failing
read. No plaintext is substituted. Sends nothing.

```rust
fn client_titles(&self) -> Result<Option<ClientTitles>, ClientSessionReadError>;
```

### `client_waypoints`

Side: client.
The locator bar's tracked waypoints: each waypoint's identifier, target, icon style and
icon colour, farthest first by squared distance from the camera entity when one
exists (ties in no promised order; no promised order without one). What this client
has been sent; None outside a logged-in client world. Sends nothing.

```rust
fn client_waypoints(&self) -> Option<ClientWaypoints>;
```

## `Commands` (services)

The commands service, reached through its host.

### `failure`

Side: server.
An executor can send a failure line to the command's originating source, as vanilla's
`CommandSourceStack.sendFailure` (the same call a NeoForge command registered in
`RegisterCommandsEvent` makes on its source): the line in red, shown unless the source is
silent or does not accept failures (a command block or minecart with track output off),
and independent of `sendCommandFeedback`. A command block or minecart keeps it as its last
output. It changes nothing else: the executor still returns the command's result, so
Java's `source.sendFailure(text); return 0;` is `failure(text)` then `Ok(0)`: `execute
store result` reads 0, without the `Err` path of a failed command (`execute store success`
reads 1 and a command block counts a success, as for any vanilla command that returns 0).
Refuses text deeper than 512 component nodes before
applying any changes; a line whose red formatting no longer fits a packet or a saved
command block is replaced by `command.failed`, as a returned failure is.

```rust
fn failure(&mut self, line: Text) -> Result<(), TextFormError>;
```

### `feedback`

Side: server.
An executor's success line, as vanilla's `CommandSourceStack.sendSuccess(line,
broadcast_to_admins)`. A silent source (`execute` run quietly, a function, a mod's
suppressed run) sends nothing at all. Otherwise the line goes to the originating
source when it takes success feedback: a player while `send_command_feedback` is on,
the console and RCON always, a command block or minecart that tracks output while
`send_command_feedback` is on; never to the `execute as` entity.

With `broadcast_to_admins`, and when the origin informs operators (a player always,
a block or minecart that tracks output while `command_block_output` is on, the
console and RCON per `broadcast-console-to-ops` / `broadcast-rcon-to-ops`), the line
is also wrapped as `[name: line]` (`chat.type.admin`, gray and italic, with the
display name of the `execute as` entity, else the block's, minecart's or server's).
That line goes to every operator (`PlayerList.isOp`, a level-0 operator too) but
the source player while `send_command_feedback` is on, and to the server log while
`log_admin_commands` is on unless the console is the source; neither rule gates
the other. Pass `false` for a query or list, as vanilla does.

The text is converted once. Delivering to no one is still `Ok(())`, and the
executor's return value alone determines the command result.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
fn feedback(&mut self, line: Text, broadcast_to_admins: bool) -> Result<(), TextFormError>;
```

### `refresh_commands`

Side: server.
A mod changed the commands it registers (`register_commands`):
at the start of the next server tick every mod is asked again, the
server dispatcher and its executors are replaced, and every player on the server
is sent their command tree again, after `player_commands_sent`. The tree contains
no executors, and parses from the previous dispatcher are no longer executable. Nothing
happens where no world is open to players, and nothing for a server
whose mods never call it. API @API:refresh_commands@.

```rust
fn refresh_commands(&mut self);
```

### `run_command`

Side: server.
Runs `line` (no slash) as the server's console does: permission
level 4, from the world spawn in its level, with no output. A teleport to
another level (`execute in minecraft:the_nether run tp Alex 0 70 0`)
happens at the next tick's start, as the console's. Whether it ran
without failing. During a guest's turn, live players (including the
acting player) are reachable; displaced outer players are excluded
from name, UUID and selector resolution on this path only.

```rust
fn run_command(&mut self, line: &str) -> bool;
```

### `run_command_with_feedback`

Side: server.
Runs `line` as the server console from the world spawn level
(`MinecraftServer.createCommandSourceStack`), dropping one leading slash, and sends the
command source's structured messages to `output` in order as they occur. Logs, public
chat, chat to other recipients and operator broadcasts are not source feedback.
Outgoing confirmations addressed to a non-player command source (such as `/msg`) are delivered as
[`CommandFeedback::System`]. Nested calls have their own output. Output is not truncated;
the receiver decides what to keep or display. A component that cannot be represented is
sent as a `TextFormError` in its place. Dropping the receiver stops delivery but does not
interrupt the command.

The channel closes once the command returns and every delayed listener bound to that
command source (such as a `/test` runner's summary displayer or `/fetchprofile`) finishes
and drops its source. On the server thread, drain with `try_iter()` or `try_recv()` rather
than blocking iteration so delayed commands can keep ticking; a background reader thread
may block until disconnection.

Returns whether the command ran without failing. A blank line or no open server runs
nothing and returns `false` without sending a message. Commands handled only by the
dedicated console (`stop`, `op`, `whitelist`, `ban`...) are unknown to this dispatcher.

```rust
fn run_command_with_feedback(&mut self, line: &str, output: Sender<Result<CommandFeedback, TextFormError>>, ) -> bool;
```

### `run_command_with_output`

Side: server.
Runs a console command from the world spawn level (`MinecraftServer.createCommandSourceStack`)
and returns a synchronous snapshot of every source message emitted before the call returns,
as plain text in order and without truncation. Messages sent by delayed command listeners
after dispatch returns (such as `/test` completion summaries) are not waited for or
included; use [`Self::run_command_with_feedback`] to receive structured messages including
delayed ones, and to tell success, failure and direct system messages apart. Both methods
have the same execution result and source routing. A command can fail after already sending
success feedback. Public `/say` and `/me` announcements are chat, not source feedback.

```rust
fn run_command_with_output(&mut self, line: &str) -> CommandResult;
```

## `Levels` (services)

The levels service, reached through its host.

### `visit_levels`

Side: server.
Visit loaded server levels in creation order: the Overworld first, then the other
configured levels in registry traversal, then later opens. Return `Break(())` to stop.
Without an open world, the visit completes without a call. An unavailable service returns
`Unavailable`.

```rust
fn visit_levels(&self, visit: &mut dyn FnMut(LevelRef) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, ServerReadError>;
```

## `Messages` (services)

The messages service, reached through its host.

### `broadcast`

Side: server.
A system line in every player's chat and the server's log.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
fn broadcast(&self, line: Text) -> Result<(), TextFormError>;
```

## `Players` (services)

The players service, reached through its host.

### `acting_player`

Side: server.
The player whose action or command a hook hears, as their state is
swapped in (a command executor, `right_click_block`,
`native_use_on`, `break_block`...): None outside such a
hook.

```rust
fn acting_player(&self) -> Option<PlayerRef>;
```

### `player_by_name`

Side: server.
Find a connected player by their account name, case-insensitively,
including an integrated server's own player.

```rust
fn player_by_name(&self, name: &str) -> Option<PlayerRef>;
```

### `profile_by_name`

Side: server.
An online player's profile by account name (case-insensitive), else an unexpired
user-cache entry without login properties. Does not contact the profile service or
synthesize an offline identity.

```rust
fn profile_by_name(&self, name: &str) -> Option<GameProfile<'_>>;
```

### `profile_by_uuid`

Side: server.
An online player's profile by UUID, else an unexpired user-cache entry without login
properties. Does not contact the profile service or synthesize an offline identity.

```rust
fn profile_by_uuid(&self, uuid: u128) -> Option<GameProfile<'_>>;
```

### `profile_permission_level`

Side: server.
The permission set for a profile (`MinecraftServer.getProfilePermissions`), even before
the player joins. Dedicated servers look up the UUID in the op list. Integrated servers
check the owner's name case-insensitively and account for world and guest command access.
An ordinary player has [`PermissionLevel::All`] (level 0).

```rust
fn profile_permission_level(&self, uuid: u128, name: &str) -> PermissionLevel;
```

### `server_players`

Side: server.
The real players on this server, in join order, including an integrated
server's own player even when the world is not open to LAN. Empty on a client.

```rust
fn server_players(&self) -> Vec<PlayerRef>;
```

### `singleplayer_profile`

Side: server.
`MinecraftServer.getSingleplayerProfile`: the profile an integrated server was created
with, its owner's name, UUID and login properties, borrowed from the host. Fixed when
the server is created, so every read returns the same profile, from the
`server_about_to_start` and `server_starting` hooks on, before the owner joins and
after they leave. None on a dedicated server and on a client.
[`PlayerRef::is_singleplayer_owner`] matches a player to it by name.

```rust
fn singleplayer_profile(&self) -> Option<GameProfile<'_>>;
```

## `Profiles` (services)

The profiles service, reached through its host: account profiles by name or UUID through
the server's `ProfileResolver.Cached`, the one `/fetchprofile` and dynamic player heads use,
also on an offline-mode server. Each name and each UUID is kept 10 minutes after its last
lookup, at most 256 of each, so polling a lookup keeps its answer. A lookup that failed
or found no account is kept the same way, as `Done(None)`; a new request is sent only
once it has expired.

### `resolve_id`

Side: server.
The session service's signed profile of the account `uuid`
(`ProfileResolver.fetchById`). `Done(None)` off a server.

```rust
fn resolve_id(&self, uuid: u128) -> ProfileResolution;
```

### `resolve_name`

Side: server.
The profile of the account named `name`, any case (`ProfileResolver.fetchByName`):
its UUID from the name lookup, then the session service's signed profile. A name
`StringUtil.isValidPlayerName` refuses (over 16 UTF-16 units, or anything but printable
ASCII other than a space) answers `Done(None)` without a request. `Done(None)` off a
server.

```rust
fn resolve_name(&self, name: &str) -> ProfileResolution;
```
