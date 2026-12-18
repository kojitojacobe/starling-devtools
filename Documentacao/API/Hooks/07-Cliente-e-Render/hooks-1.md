# Hooks: Cliente e Render (parte 1/3)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `add_client_reload_listeners`, `add_section_geometry`, `arm_pose_transform`, `biome_colors`, `block_highlight`, `calculate_player_turn`, `camera_distance`, `camera_position`, `camera_submersion`, `camera_type_cycle`, `client_attack_target`, `client_block_changed`, `client_break_progress`, `client_chat`, `client_chat_received`, `client_chunk_load`, `client_chunk_unload`, `client_identity`, `client_information_updated`, `client_level_load`, `client_level_unload`, `client_mining_predict`, `client_packet`, `client_packet_send`, `client_particle_add`, `client_pause_change_post`, `client_pause_change_pre`, `client_pick`, `client_player_change_game_type`, `client_player_clone`, `client_player_logging_in`, `client_player_logging_out`, `client_resources_reloaded`, `client_setup`, `client_stopped`, `client_stopping`, `client_take_item_entity`, `client_tick_post`, `client_tick_pre`, `compute_camera_angles`, `compute_fog_color`, `compute_fov`, `compute_fov_modifier`, `create_skull_models`, `customize_boss_event_progress`, `customize_chat_overlay`, `emissive`, `entity_outline`, `extract_block_screen_effect`, `flip_frame`, `frame_graph_setup`, `framerate_limit`, `gather_effect_screen_tooltips`, `get_arm_pose`, `gui_layer_post`, `gui_layer_pre`, `hotbar_attack_indicator_progress`, `humanoid_setup_anim`, `input_key`, `interaction_key_mapping_triggered`, `key_mapping_pre`, `living_model_posed`, `living_visibility`, `map_decorations`, `model_baking_completed`, `mouse_button_post`, `mouse_button_pre`, `mouse_scrolling`, `movement_input_update`, `music`, `music_layers`, `panel_event`, `play_level_sound_at_entity`, `play_level_sound_at_position`, `play_sound`, `play_sound_source`, `play_streaming_source`, `prepare_render_buffers`, `recipes_received`, `register_block_state_models`, `register_block_tint_sources`, `register_client_commands`

### `add_client_reload_listeners`

Register client asset reload listeners before a reload stages its
assets (NeoForge's `AddClientReloadListenersEvent`, the client's
counterpart of `add_server_reload_listeners`): the first load
on the loader thread, then every later reload — the player
changed resource packs, F3+T was pressed, or a server sent its packs.
The listener's `prepare` then reads the merged asset view with
resource-pack overrides resolved, and its returned apply publishes the
parsed state, all applies after all prepares, before
`client_resources_reloaded`. Dependencies on the model manager order
both its real model build and its publication. Atlas upload precedes the
model manager. A listener prepare or engine preflight that refuses the
candidate aborts the load before any listener applies.
Client-side, taking a [`ClientReloadListenerContext`]. Later
registration is on the render thread, prepare on the loader, and apply
on the owning game thread. On initial startup before any resources are
published, `context.published()` is `None`; on later reloads it returns
`Some(&dyn ClientReloadHost)`.
Registration errors are returned and logged at the call, without stopping
the reload. A panicking registration callback contributes no listeners or
dependencies; unrelated callbacks still run.
Side: client.

```rust
fn add_client_reload_listeners(&self, context: &dyn ClientReloadListenerContext, event: &mut AddClientReloadListenersEvent<'_>);

pub struct AddClientReloadListenersEvent {
    pub listeners: & 'a mut dyn ClientReloadListeners,
}
```

### `add_section_geometry`

Extra geometry in chunk section meshes (NeoForge's `AddSectionGeometryEvent`):
`register(renderer)` adds the mod's own `SectionGeometry`, which the mesher asks to add its
quads every time it meshes a section, on its worker threads. The quads are part of that
section's mesh: they follow its rebuilds, are never drawn twice, and go when it unloads.
Asked once at start on the client, before resources load. A registration
callback that panics or incurs a phase refusal contributes no renderers.
Side: client.

```rust
fn add_section_geometry(&self, context: &RegistrationContext, event: &mut AddSectionGeometryEvent<'_>);

pub struct AddSectionGeometryEvent {
    pub renderers: & 'a mut dyn mod_api :: SectionGeometryRenderers,
}
```

### `arm_pose_transform`

Apply a registered pose (`HumanoidModel.ArmPose`'s transformer).
Asked only for a selected registered pose, once per model and arm during
humanoid extraction, in vanilla's physical-arm application order. Suppressed
poses do not call the transformer. `humanoid` contains the selected poses
after `get_arm_pose` answers. `right_arm` identifies the physical arm, not the hand.
Write absolute pitch, yaw and roll in radians into `angles`; initially all
components are non-finite, meaning preserve the base model angle. Each
non-finite component is ignored. The ordinary swing and species animations
still run afterward.
Side: client.

```rust
fn arm_pose_transform(&self, host: &dyn ClientHost, event: &mut ArmPoseTransformEvent<'_>);

pub struct ArmPoseTransformEvent {
    pub pose: mod_api :: CustomArmPose,
    pub humanoid: & 'a mod_api :: HumanoidRenderState < 'a >,
    pub right_arm: bool,
    pub angles: & 'a mut mod_api :: ArmAngles,
}
```

### `biome_colors`

Change the colours of `biome` (`minecraft:plains`) on this client: the
grass, foliage (leaves, vines), dry foliage (leaf litter) and water
tints, 0xRRGGBB, as its biome file and the colormaps set them. Asked
for every biome when a mod calls `native_refresh_biome_colors`, which
rebuilds the terrain with them; a season mod answers from its season
and calls that when the season turns. The dark forest's modifier
still applies to the grass set here; the swamp's noise colours
replace it.
Side: client.

```rust
fn biome_colors(&self, host: &dyn ClientHost, event: &mut BiomeColorsEvent<'_>);

pub struct BiomeColorsEvent {
    pub biome: & 'a str,
    pub colors: & 'a mut BiomeColors,
}
```

### `block_highlight`

Before an eligible targeted block's selection outline is built.
Cancel skips only the default block highlight, after normal HUD and game-mode gates.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn block_highlight(&self, host: &dyn ClientHost, event: &mut BlockHighlightEvent) -> Flow;

pub struct BlockHighlightEvent {
    pub pos: [i32 ; 3],
    pub state: BlockState,
    pub partial: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `calculate_player_turn`

The mouse sensitivity and cinematic camera option a grabbed player's
mouse turn reads this frame (`MouseHandler.turnPlayer`). Change either
for this turn only; the options are unchanged. Client-side. This shapes how far the
mouse turns the view; `player_turn` adjusts the relative `Entity.turn` delta across all
look devices (mouse, controller and keyboard), and `ClientHost::set_local_rotation`
sets the view directly. All three meet in the same angles the tick's move packet sends.
Side: client.

```rust
fn calculate_player_turn(&self, host: &dyn ClientHost, event: &mut CalculatePlayerTurnEvent);

pub struct CalculatePlayerTurnEvent {
    pub player_entity_id: i32,
    pub player_uuid: u128,
    pub mouse_sensitivity: f64,
    pub cinematic_camera_enabled: bool,
}
```

### `camera_distance`

Final scaled third-person camera distance, before visual-shape collision clipping.
`entity` includes its living scale/distance and optional mount scale/distance.
Only finite requests in 0..=1024 blocks replace the vanilla distance.
Side: client.

```rust
fn camera_distance(&self, host: &dyn ClientHost, event: &mut CameraDistanceEvent<'_>);

pub struct CameraDistanceEvent {
    pub partial: f32,
    pub mirrored: bool,
    pub entity: & 'a mod_api :: client :: camera :: CameraEntity,
    pub distance: f32,
}
```

### `camera_position`

Render-only world-space camera position after `Camera.alignWithEntity` places the camera
(`Camera.setPosition`).

Starts from the frame's placed world position in blocks: after vanilla entity alignment
(including an interpolating minecart rider).
Read the previous listener's accepted position with `position.coordinates()`.
Pin individual axes with `position.set([Some(x), None, None])`; a non-finite edit
returns `false` and leaves the last accepted position intact.

The render camera and its audio listener move; the player's position, eye and aim do not.
A perspective request during this callback re-aligns an entity-bound camera, keeping only
the explicitly pinned coordinates, even if unchanged. It does not reposition a custom camera.
Side: client.

```rust
fn camera_position(&self, host: &dyn ClientHost, event: &mut CameraPositionEvent<'_>);

pub struct CameraPositionEvent {
    pub partial: f32,
    pub position: & 'a mut mod_api :: CameraPosition,
}
```

### `camera_submersion`

Override the client view's submersion. Camera fluid reads (`Camera.getFluidInCamera`)
start with the game's fog type after `state_at_viewpoint`. The first-person water overlay
instead asks at the local player's eye with `Water` if the player's tick sampled water
there, or `Atmospheric` otherwise. The sample comes from death tick 20 once the local
player is removed, until respawn. Setting `Water` enables the overlay; any other value
suppresses it. Set `Atmospheric` to clear submersion or a fluid to force it. Later listeners
see the last successful value. A panic disables only that mod's listener for the session
and is reported in the log and the client error toast.

The fluid field of view, the frame's fog, the sky pass and its dark disc, water and conduit
vision, and a shader pack's `isEyeInWater` also read the result. The hook fires once per
reader, at that reader's position; the input can differ between readers, even at the same
point. The position can't be changed. Server and gameplay fluid checks do not read it.
Client-side. Beyond NeoForge: there is no counterpart.
Diverges from upstream: new hook.
Side: client.

```rust
fn camera_submersion(&self, host: &dyn ClientHost, event: &mut CameraSubmersionEvent<'_>);

pub struct CameraSubmersionEvent {
    pub camera: [f64 ; 3],
    pub fog_type: & 'a mut mod_api :: client :: fog :: FogType,
}
```

### `camera_type_cycle`

`key.togglePerspective` (F5) is cycling the window's camera type (`Minecraft.handleKeybinds`
calling `Options.setCameraType(getCameraType().cycle())`): `previous` is the type it leaves,
and `next` comes in as vanilla's next one (first person, third person behind, third person
in front, then first person again); set `next` to another, to skip a type or keep one.
Once a press, before the type changes; the post effect of the camera entity follows the
answer as it follows vanilla's. `camera_type` and `set_camera_type` read and set the type
at any other moment. Client-side. Beyond NeoForge: there is no counterpart. Diverges from
upstream: new hook.
Side: client.

```rust
fn camera_type_cycle(&self, host: &mut dyn ClientHost, event: &mut CameraTypeCycleEvent<'_>);

pub struct CameraTypeCycleEvent {
    pub previous: mod_api :: CameraType,
    pub next: & 'a mut mod_api :: CameraType,
}
```

### `client_attack_target`

Before a client's ordinary melee click attacks entities (not a spear jab), after the
interaction-key cancellation hook. `targets` starts with the crosshair entity, if any.
Replace, clear or append targets for redirected or multi-target hits. There is no batch
cap. Duplicates are sent once, in first-occurrence order. The committed crosshair entry keeps its tick-pick point and client
occlusion policy; the tick's selection is not re-hit. Additional targets are rechecked for
the current client epoch, attackability, reach, held-item range and occlusion. Clearing an entity hit does not mine the block behind
it; an untouched empty list keeps vanilla's block/miss path. Server checks and cooldowns
still apply to every attack. Returning `Flow::Cancel` cancels the whole batch.
NeoForge's `AttackEntityEvent` is the corresponding attack notice; this hook is client-side only.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_attack_target(&self, host: &mut dyn ClientHost, event: &mut ClientAttackTargetEvent<'_>) -> Flow;

pub struct ClientAttackTargetEvent {
    pub targets: & 'a mut Vec < EntityRef >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_block_changed`

The block at `pos` in `dimension` went from `old` to `new` in this client's level
(vanilla's `Level.setBlock` on a `ClientLevel`), after the write: the level already reads
`new`. Told once per block whose state changed, on every route a client writes a block by:
the server's block update, each block of its batched section update, the client's own
predictions (a break, a placement, a use; `predicted` is true) and their reconciliation
when the server acknowledges them (a refused prediction comes back, `predicted` false).
A write that keeps the state is not told, and neither is a server update held under a
pending prediction until the acknowledgement applies it. Whole columns arriving and leaving
are `client_chunk_load` and `client_chunk_unload`. Only on a client of a server, a LAN
guest included, and without a server-side mod; an integrated world's own blocks are the
server's `block_changed`. A level a server opens for viewing (`sunrise:levels`) is not
told. Client-side; with no listener a write costs one flag check. Beyond NeoForge: there is
no counterpart. Diverges from upstream: new hook.
Side: client.

```rust
fn client_block_changed(&self, host: &dyn ClientHost, event: &mut ClientBlockChangedEvent<'_>);

pub struct ClientBlockChangedEvent {
    pub dimension: & 'a str,
    pub pos: BlockPos,
    pub old: BlockState,
    pub new: BlockState,
    pub predicted: bool,
}
```

### `client_break_progress`

The client level of `dimension` was told that `breaker` (an entity id) cracked the block at
`pos` to `progress` (vanilla's `ClientLevel.destroyBlockProgress`): 0 to 9 shows that crack
stage, any other value takes the breaker's crack away. Told on both routes the game tells
the client level by: the server's block destruction packet, and the local player's own dig
(its stage when it starts and on every tick after, -1 when it stops or the block breaks).
A repeated stage is told again, as vanilla tells its level every tick of a dig. A mod's own
`set_client_break_progress` is not told, so a listener may call it. Only on a client of a
server, single player's window included. Client-side; with no listener a crack costs one
flag check. Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: client.

```rust
fn client_break_progress(&self, host: &dyn ClientHost, event: &mut ClientBreakProgressEvent<'_>);

pub struct ClientBreakProgressEvent {
    pub dimension: & 'a str,
    pub breaker: i32,
    pub pos: BlockPos,
    pub progress: i32,
}
```

### `client_chat`

NeoForge's `ClientChatEvent`: the play listener is about to send a chat
message, from the chat box or `NetworkClientHost::send_chat`. Edits are
applied before signing. Return `Flow::Cancel` or clear `message` to send
nothing. `original_message` stays unchanged. Does not run for commands. A message a
listener sends with `send_chat` is submitted on the next event-loop wave, so it reaches
this hook after the running one returns; use `message` to replace the running one.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_chat(&self, host: &mut dyn ClientHost, event: &mut ClientChatEvent<'_>) -> Flow;

pub struct ClientChatEvent {
    pub player_id: i32,
    pub player_uuid: u128,
    pub original_message: & 'a str,
    pub message: & 'a mut String,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_chat_received`

NeoForge's `ClientChatReceivedEvent`: a chat line from the server is
about to show, once Chat Delay lets it through. `system` is a system
message (`ClientChatReceivedEvent.System`), shown in the action bar
when `overlay` is set; otherwise a player or disguised message in its
chat type `chat_type` (`getBoundChatType`, its registry name; `None`
for a system message or an inline chat type). `sender` is the player's
UUID, 0 (`Util.NIL_UUID`) for system and disguised messages.
`player_message` is the message as the player signed it
(`ClientChatReceivedEvent.Player.getPlayerChatMessage`): its body,
whether a signature validated, timestamp, salt, the server's unsigned
replacement and the filter mask; `None` for system and disguised
messages. `message`
starts as the decorated line; replace it and the chat shows the new
one, while the narrator still says the original. Set `cancel` and it
doesn't show: a delayed message lets the next one through. Lines the
client adds itself and validation errors are not told. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_chat_received(&self, host: &mut dyn ClientHost, event: &mut ClientChatReceivedEvent<'_>) -> Flow;

pub struct ClientChatReceivedEvent {
    pub system: bool,
    pub overlay: bool,
    pub sender: u128,
    pub chat_type: Option < & 'a str >,
    pub player_message: Option < & 'a PlayerChatInfo >,
    pub message: & 'a mut Text,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_chunk_load`

Chunk `chunk` (`[x, z]`, in chunks) of `dimension` came into this
client's level from the server (NeoForge's `ChunkEvent.Load` on the
client, whose `isNewChunk` is always false there): once per chunk
packet the client adopts, after the column and its block entities are
in the level, so a listener reads its blocks through `ClientHost`. A
column the server sends again while it is resident is told again.
Only on a client of a server, a LAN guest included; an integrated
world's own chunks have the server's `chunk_load`. Client-side.
Side: client.

```rust
fn client_chunk_load(&self, host: &mut dyn ClientHost, event: &mut ClientChunkLoadEvent<'_>);

pub struct ClientChunkLoadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
}
```

### `client_chunk_unload`

Chunk `chunk` (`[x, z]`, in chunks) of `dimension` is leaving this
client's level (NeoForge's `ChunkEvent.Unload` on the client): once
per column whose data is freed, with its blocks still there, just
before they are freed. Told on every route that frees a column: the
server's forget packet, a newer column taking the slot of one out of
view, the view radius shrinking, and the client level going (a
dimension change, a respawn into another level, leaving the server).
The view centre moving away tells nothing: `ClientChunkCache` keeps
those columns in their slots, out of view, and shows one again
untold when it is back in view, with no `client_chunk_load`. That is
wider than NeoForge, which tells only the forget packet, so a
listener never keeps state for a column that is gone. Only on a
client of a server, a LAN guest included; an integrated world's own
chunks have the server's `chunk_unload`. Client-side.
Side: client.

```rust
fn client_chunk_unload(&self, host: &mut dyn ClientHost, event: &mut ClientChunkUnloadEvent<'_>);

pub struct ClientChunkUnloadEvent {
    pub dimension: & 'a str,
    pub chunk: [i32 ; 2],
}
```

### `client_identity`

Choose what the client reports to the server at initial configuration
(`ClientHandshakePacketListenerImpl.handleLoginFinished`,
`ClientBrandRetriever.getClientModName`). Runs on the network thread once
per join that reaches configuration. A transfer joins a new destination;
play-to-configuration transitions and the integrated server do not fire it.

[`ClientIdentityHost::server_address`] gives the original target, not the
resolved host or port. This Host has no game state or packet sending.
Return `None` to abstain. The first `Some` (by listener priority, then
dependency order) replaces the whole default identity, including any extra
payloads. With no answer the layer's identity is used, or `vanilla` with no
extras if the layer has none.

The brand goes first, then the returned payloads in order, then client
information. The vanilla packet codec's limits apply. Reserved or
transport-owned channels and encoding errors fail the join.
Side: client.

Return `Some` to set `identity`; the first mod returning `Some` wins.

```rust
fn client_identity(&self, context: &dyn ClientIdentityHost, event: &mut ClientIdentityEvent) -> Option<ClientIdentity>;

pub struct ClientIdentityEvent {
}
```

### `client_information_updated`

NeoForge's `ClientInformationUpdatedEvent`: a server player's client sent new
client information (language, view distance, chat, skin parts, main hand,
filtering, listing, particles) in play. `old` and `new` are the values before and
after this packet, one call per packet; they can be equal. The join's own
information is reported too, once, just before `player_logged_in`, with
`old` the defaults (`ClientInformation.createDefault`) and `new` what the
client joined with, as NeoForge fires it when `ServerPlayer` first sets
it. The player is not swapped in. Server-side.
Side: server.

```rust
fn client_information_updated(&self, host: &mut dyn ServerHost, event: &mut ClientInformationUpdatedEvent<'_>);

pub struct ClientInformationUpdatedEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub old: & 'a mod_api :: ClientInfo,
    pub new: & 'a mod_api :: ClientInfo,
}
```

### `client_level_load`

The client made a new level for `dimension` (NeoForge's
`LevelEvent.Load` from the `ClientLevel` constructor): on joining a
server, single player's own included, and on changing dimension.
`host.level(event.dimension)` resolves the new level before it is installed.
The new level can read datapack registries already synchronized by the
server; its chunks arrive later. On replacement, `client_level_unload` follows
while the retiring level and its own handles still resolve. Client-side,
on the window; the server's levels have `level_load`.
Side: client.

```rust
fn client_level_load(&self, host: &mut dyn ClientHost, event: &mut ClientLevelLoadEvent<'_>);

pub struct ClientLevelLoadEvent {
    pub dimension: & 'a str,
}
```

### `client_level_unload`

The client is dropping its level for `dimension` (`LevelEvent.Unload`
from `Minecraft.setLevel`, `clearClientLevel`, and `disconnect`). On
replacement, the new level's load is heard first, but
`host.level(event.dimension)` still resolves the retiring level, and
previously acquired handles can still read its chunks and available
synchronized datapack registries in this callback. Reconfiguration,
leaving a server, and quitting all unload the current level once.
When quitting single player, this fires before halting its server.
Client-side.
Side: client.

```rust
fn client_level_unload(&self, host: &mut dyn ClientHost, event: &mut ClientLevelUnloadEvent<'_>);

pub struct ClientLevelUnloadEvent {
    pub dimension: & 'a str,
}
```

### `client_mining_predict`

Veto a predicted client dig after the interaction mapping and vanilla eligibility checks.
Auto-tool and mining overlay mods can use this instead of a mining prediction mixin.
The snapshot is read-only. A veto skips the new mining operation and preserves any
retained dig. Release and correction still perform ordinary cleanup.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_mining_predict(&self, host: &dyn ClientHost, event: &mut ClientMiningPredictEvent) -> Flow;

pub struct ClientMiningPredictEvent {
    pub prediction: ClientMiningPrediction,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_packet`

A play packet from the server reached the window's game, decoded,
just before the game handles it (`Connection.genericsFtw` handing it
to `ClientPacketListener`): every packet of the play phase, custom
payloads included, in the order the server sent them. Control packets
are not heard, whether standalone or bundled: keep-alives, chunk batch
starts and finishes, bundle delimiters, resource pack pushes and pops,
cookies, server links, transfers, disconnects, the configuration switch,
`minecraft:brand` and far terrain tiles; neither is the configuration
phase.
Read-only: the game handles the packet as it would without the mod.
Client-side, on any server, single player's own included. With no
listener, the receive path checks one flag and builds no view.
Every packet exposes its protocol type id (`&Identifier`). Custom payloads also expose
their channel (`&str`) and raw bytes (`&[u8]`); no other decoded fields or mutable
bytes cross the API.
The immutable `ClientPacket<'_>` view is valid only for the callback; copy what you
store (`id.clone()`, `channel.to_owned()`, `data.to_vec()`). A panic is logged and
shown in an error toast naming the mod, disables only that mod's `client_packet`
callback for the session, and does not stop later listeners. Reassigning `event.packet`
only changes this listener's event; later listeners see the original packet.
Side: client.

```rust
fn client_packet(&self, host: &mut dyn ClientHost, event: &mut ClientPacketEvent<'_>);

pub struct ClientPacketEvent {
    pub packet: & 'a ClientPacket < 'a >,
}
```

### `client_packet_send`

A play packet the window's game is about to send to the server (`Connection.send`):
every packet of the play phase it sends, in the order it sends them, the selected slot
that goes out before an attack or a use included. Not heard: what the network thread
sends itself (keep-alives, chunk batch acknowledgements, configuration pongs, cookies, the
configuration phase), the answers the
connection sends in whichever phase it is in (a resource pack's status, a dialog's custom
click action), and far terrain requests. Cancel drops the packet: the game goes on as if
it had been sent, so the server never hears of it. Client-side, on any server, single
player's own included. Every packet exposes its protocol type id; custom payloads also
expose their channel and raw bytes, as `client_packet` does for the packets that arrive.
Play-phase pongs pass through this hook; return `Flow::Cancel` to drop a packet, or
mark a later listener `#[listener(receive_cancelled)]`, set `event.cancelled = false`,
and return `Flow::Continue` to clear a cancellation. With no listener, the send path
checks one flag and builds no view.
The immutable `ClientPacket<'_>` view (`id: &Identifier`, `channel: &str`,
`data: &[u8]`) is valid only for the callback; copy what you store (`id.clone()`,
`channel.to_owned()`, `data.to_vec()`). A panic is logged and shown in an error toast
naming the mod, disables only that mod's `client_packet_send` callback for the session,
and leaves the last accepted cancellation unchanged for later eligible listeners (even
if `event.cancelled` was written before panicking). Reassigning `event.packet` only
changes this listener's event; later listeners see the original packet.
Beyond NeoForge: there is no counterpart. Diverges from upstream: new hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_packet_send(&self, host: &dyn ClientHost, event: &mut ClientPacketSendEvent<'_>) -> Flow;

pub struct ClientPacketSendEvent {
    pub packet: & 'a ClientPacket < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_particle_add`

A particle is about to enter this client's world (`ClientLevel.doAddParticle`): every
one, whether the server sent it, a block's or entity's ambient tick, an explosion or
another mod's `ClientHost::add_particle` asked for it. `options` is the particle's
type and data, read-only: a mod that wants a different particle cancels this one and
adds its own. Move it by writing `pos`, or change `velocity`. Return
[`Flow::Cancel`](mod_api::Flow::Cancel) to drop it before it is created.
`override_limiter` and `always_show` are vanilla's flags for this request; they are
not writable. The hook runs before the 32-block camera distance check and the
Particles setting, so a moved particle is checked at the position the listener left;
the setting's random roll is made once, as in vanilla. A position or velocity left
non-finite drops the particle. A panicking listener is contained and the particle
goes on as it was. The listener has no host: it runs inside the particle engine, so
a mod keeps what it needs (a wind, a limit) in its own state, updated from
`client_tick`. With no enabled listener the cost is one check per particle.
Client-side. Diverges from upstream: new hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_particle_add(&self, event: &mut ClientParticleAddEvent<'_>) -> Flow;

pub struct ClientParticleAddEvent {
    pub options: & 'a ParticleOptions,
    pub pos: & 'a mut [f64 ; 3],
    pub velocity: & 'a mut [f64 ; 3],
    pub override_limiter: bool,
    pub always_show: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_pause_change_post`

NeoForge's `ClientPauseChangeEvent.Post`: the pause state changed.
Side: client.

```rust
fn client_pause_change_post(&self, host: &mut dyn ClientHost, event: &mut ClientPauseChangePostEvent);

pub struct ClientPauseChangePostEvent {
    pub paused: bool,
}
```

### `client_pause_change_pre`

NeoForge's `ClientPauseChangeEvent.Pre`: cancel a proposed pause change.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn client_pause_change_pre(&self, host: &mut dyn ClientHost, event: &mut ClientPauseChangePreEvent) -> Flow;

pub struct ClientPauseChangePreEvent {
    pub paused: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `client_pick`

Whenever vanilla picks: once per client tick at `partial_tick = 1.0`,
after the game mode tick and before key handling (also while paused),
and once per frame at the frame's game-time partial tick before extraction.
Both sites overwrite the same stored result. `origin` is the world-space
XYZ eye position of the camera entity used by this pick: interpolated at
the frame's partial tick, current for the tick pick. `original` is the
vanilla answer; block and entity candidates are supplied independently.
Each listener receives the same inputs. Only `result` is shared between
listeners: it starts at `original` and may be replaced or cleared in
dependency order. Tick inputs, including both hands of use, read
the tick's result without another pick. The highlight reads the frame's
result, which can differ from the tick's. Reentrant crosshair_target
reads see `original`. A replacement is validated once at writeback;
invalid output becomes a miss, never a recomputed pick. Consumption does
not recheck block state or entity liveness. Server checks and item-specific
rays (including buckets and brushes) are unchanged. No NeoForge 26.3 counterpart.
Side: client.

Every mod gets `event.result` in order and may add, change or remove result.

```rust
fn client_pick(&self, host: &mut dyn ClientHost, event: &mut ClientPickEvent<'_>);

pub struct ClientPickEvent {
    pub partial_tick: f32,
    pub origin: [f64 ; 3],
    pub original: Option < CrosshairTarget >,
    pub block_candidate: Option < CrosshairTarget >,
    pub entity_candidate: Option < CrosshairTarget >,
    pub result: & 'a mut Option < CrosshairTarget >,
}
```

### `client_player_change_game_type`

NeoForge's `ClientPlayerChangeGameTypeEvent`: observe any `PlayerInfo` game type change
before the new mode is stored and after `LocalPlayer.onGameModeChanged` runs.
`player_id` is `Some` when the profile has a player entity in the client level.
Side: client.

```rust
fn client_player_change_game_type(&self, host: &mut dyn ClientHost, event: &mut ClientPlayerChangeGameTypeEvent);

pub struct ClientPlayerChangeGameTypeEvent {
    pub player_id: Option < i32 >,
    pub player_uuid: u128,
    pub current_game_type: i32,
    pub new_game_type: i32,
}
```

### `client_player_clone`

After the client replaces its player on respawn or dimension change
(NeoForge's `ClientPlayerNetworkEvent.Clone`). Client-side.
Side: client.

```rust
fn client_player_clone(&self, host: &mut dyn ClientHost, event: &mut ClientPlayerCloneEvent);

pub struct ClientPlayerCloneEvent {
    pub old_id: i32,
    pub new_id: i32,
    pub uuid: u128,
    pub died: bool,
    pub dimension_changed: bool,
}
```

### `client_player_logging_in`

The client accepted a play login and initialized its level and player
identity (NeoForge's `ClientPlayerNetworkEvent.LoggingIn`). `player_id`
is the server's entity ID. Client-side,
once per connection, including single player.
Side: client.

```rust
fn client_player_logging_in(&self, host: &mut dyn ClientHost, event: &mut ClientPlayerLoggingInEvent);

pub struct ClientPlayerLoggingInEvent {
    pub player_id: i32,
    pub uuid: u128,
}
```

### `client_player_logging_out`

Before client disconnect teardown (`Minecraft.disconnect`, NeoForge's
`ClientPlayerNetworkEvent.LoggingOut`). Fires once per actual client
disconnect before the client level, handles, or session are torn down,
including no-player disconnect transitions where both `player` and
`game_mode` are `None`. Does not fire on a dimension change or
reconfiguration. Client-side.
Side: client.

```rust
fn client_player_logging_out(&self, host: &mut dyn ClientHost, event: &mut ClientPlayerLoggingOutEvent);

pub struct ClientPlayerLoggingOutEvent {
    pub player: Option < PlayerRef >,
    pub game_mode: Option < GameMode >,
}
```

### `client_resources_reloaded`

Render-thread notification after a resource-pack reload has applied successfully.
Atlas, models, renderer and client caches already refer to the new resources.
Selection/F3+T and server-pack reloads share this point; initial startup does not
(`client_setup` is the once-only moment after the initial load). Receives a
[`ClientReloadHost`] for published asset/data queries; world handles and
transactions are not present on this context.
Side: client.

```rust
fn client_resources_reloaded(&self, context: &dyn ClientReloadHost, event: &mut ClientResourcesReloadedEvent);

pub struct ClientResourcesReloadedEvent {
}
```

### `client_setup`

NeoForge's `FMLClientSetupEvent`: the client has started. It fires once per game
process, on the render thread, after the first client load has applied (the
atlas, models and every client reload listener's published state are final)
and before the title screen's first frame. Returning to the title screen and
opening another world is not a new start, so
it never fires again. This is
the opposite of `client_resources_reloaded`, which never runs at initial
startup and runs after every later reload. The listener runs on the main thread;
work a mod wants done in parallel is its own. The dedicated server has no client and never fires it
(see `server_about_to_start` for its `FMLDedicatedServerSetupEvent`). Receives a
[`ClientSetupContext`] for client setup and published resource queries without
world handles or transactions.
Side: client.

```rust
fn client_setup(&self, context: &mut dyn ClientSetupContext, event: &mut ClientSetupEvent);

pub struct ClientSetupEvent {
}
```

### `client_stopped`

The client has finished shutting down, after `client_stopping`. Fires once
on the render thread for an orderly client exit, not for a dedicated server.
NeoForge's `ClientStoppedEvent`.
Side: client.

```rust
fn client_stopped(&self, host: &mut dyn ClientHost, event: &mut ClientStoppedEvent);

pub struct ClientStoppedEvent {
}
```

### `client_stopping`

The client is closing: it fires once per game process, on the render thread,
when the game shuts down, after the world the player was in is left and
saved, while the game still holds its settings and resources, so a listener
can read them through the `ClientHost` and save its own client state. It is the closing counterpart of `client_setup`.
Closing the window, a quit shortcut and the process's stop signals all reach
it; a crash does not. A dedicated server has no client and never fires it
(`server_stopping` is its stop). Fabric's `ClientLifecycleEvents.CLIENT_STOPPING`
fires earlier, before the integrated server stops, so it is not a counterpart.
NeoForge has no event for this moment. A listener is a pure function of its
`ClientHost` reads and its own state.
Side: client.

```rust
fn client_stopping(&self, host: &mut dyn ClientHost, event: &mut ClientStoppingEvent);

pub struct ClientStoppingEvent {
}
```

### `client_take_item_entity`

This client heard that `collector` picked up `collected` (vanilla's
`ClientPacketListener.handleTakeItemEntity`, the `ClientboundTakeItemEntityPacket`): an item,
an experience orb, an arrow or a trident, taken by this player, another player or a mob.
Told before the client plays the pickup sound, starts the pickup particle and shrinks or
removes `collected`, so `host` still reads it (its stack, for an item). `amount` is the
packet's count taken (`getAmount`): the items taken from an item's stack, 1 otherwise.

Told only when this client tracks `collected`, as vanilla's handler acts only then
(`if (from != null)`). `collector` is None when this client doesn't track the packet's
collector; vanilla then flies the particle to this player instead. Only on a client of a
server, a LAN guest included; a server's own pickups are `item_picked_up`, `pickup_xp` and
`player_pickup_arrow`. Client-side; with no listener a pickup costs one flag check.
Side: client.

```rust
fn client_take_item_entity(&self, host: &dyn ClientHost, event: &mut ClientTakeItemEntityEvent);

pub struct ClientTakeItemEntityEvent {
    pub collected: EntityRef,
    pub collector: Option < EntityRef >,
    pub amount: i32,
}
```

### `client_tick_post`

Once every client tick, paused or not and on the title screen too, after the window's tick ran (NeoForge's
`ClientTickEvent.Post`): the window's `Game` only, so not on a server's
own tick (`server_tick` is that moment). Client-side.
Side: client.

```rust
fn client_tick_post(&self, host: &mut dyn ClientHost, event: &mut ClientTickPostEvent);

pub struct ClientTickPostEvent {
}
```

### `client_tick_pre`

Once every client tick, paused or not and on the title screen too, before the window's tick runs (NeoForge's
`ClientTickEvent.Pre`): the window's `Game` only, so not on a server's
own tick (`server_tick` is that moment). Client-side.
Side: client.

```rust
fn client_tick_pre(&self, host: &mut dyn ClientHost, event: &mut ClientTickPreEvent);

pub struct ClientTickPreEvent {
}
```

### `compute_camera_angles`

Client camera angles before `Camera.setRotation`, third-person mirroring, detached back-off,
and sleeping bed rotation (`ViewportEvent.ComputeCameraAngles` in `Camera.alignWithEntity`).

Starts from the camera entity's interpolated `(view_y_rot(partial), view_x_rot(partial), 0.0)`
in degrees. Each listener sees the preceding listener's assignments, with no filtering
or normalization at dispatch, as in NeoForge's setters. This hook does not run
for the interpolating `NewMinecartBehavior` rider branch.

Third-person front mirroring (`yaw + 180`, `-pitch`, `-roll`), detached back-off along the
rotated look vector, and sleeping bed rotation run after this hook, matching NeoForge.
`ClientHost::set_camera_type` called before or during this hook takes effect before that
detached placement runs. The effective camera angles orient the picture and audio listener;
the entity's eye rotation, the player's aim and the separate view transform do not change.
Side: client.

```rust
fn compute_camera_angles(&self, host: &dyn ClientHost, event: &mut ComputeCameraAnglesEvent);

pub struct ComputeCameraAnglesEvent {
    pub partial: f32,
    pub yaw: f32,
    pub pitch: f32,
    pub roll: f32,
}
```

### `compute_fog_color`

Computed world fog RGB, after ordinary effects and before upload. Title panoramas skip it.
Only finite RGB components in 0..=1 are accepted; alpha and distances stay unchanged.
Side: client.

```rust
fn compute_fog_color(&self, host: &dyn ClientHost, event: &mut ComputeFogColorEvent<'_>);

pub struct ComputeFogColorEvent {
    pub partial: f32,
    pub camera: [f64 ; 3],
    pub fog_type: mod_api :: client :: fog :: FogType,
    pub rgb: & 'a mut [f32 ; 3],
}
```

### `compute_fov`

World field of view in degrees, after camera easing and fluid/death adjustment,
before projection and Nausea spin. There is no separate engine zoom pass.
Called for world rendering and near-plane overlays; hand/HUD FOV uses its own path.
Only finite values in 1..=179 degrees replace the computed FOV.
Side: client.

```rust
fn compute_fov(&self, host: &dyn ClientHost, event: &mut ComputeFovEvent);

pub struct ComputeFovEvent {
    pub partial: f32,
    pub camera: [f64 ; 3],
    pub degrees: f32,
}
```

### `compute_fov_modifier`

NeoForge's `ComputeFovModifierEvent`: the effective camera player's FOV scale (the local
player, or the player being spectated), before camera easing. `player` is that player's
handle, `raw` is `AbstractClientPlayer.getFieldOfViewModifier`'s product before its
final `Mth.lerp`, and `effect_scale` is the Field of View Effects setting the lerp uses.
`modifier` starts as `Mth.lerp(effect_scale, 1, raw)`, the value vanilla uses; write it
to change the field of view. At `effect_scale` 0 that start is 1 whatever `raw` is.
The hook doesn't fire for a non-player camera, for a player with no handle (a detached
spectated snapshot), or while the camera player scopes with a spyglass in first person
(`AbstractClientPlayer.getFieldOfViewModifier` returns `0.1` before the event).
Invalid values or values outside 0.01..=10 revert to the start.
Side: client.

```rust
fn compute_fov_modifier(&self, host: &dyn ClientHost, event: &mut ComputeFovModifierEvent);

pub struct ComputeFovModifierEvent {
    pub player: mod_api :: PlayerRef,
    pub raw: f32,
    pub effect_scale: f32,
    pub modifier: f32,
}
```

### `create_skull_models`

Skull models for a mod's own skull types (NeoForge's
`EntityRenderersEvent.CreateSkullModels`): call `event.register(model)` with one
`SkullModel` per type, giving its `kind`, model layer and default texture. A
`minecraft:head` item model may then name the kind, so the head draws in hand, in a GUI
and in an item frame. Called once at client startup. Any valid canonical
`<namespace>:<path>` identifier (including `minecraft:` for non-vanilla paths) is accepted;
invalid identifiers, the seven built-in vanilla skull types (`minecraft:skeleton`,
`minecraft:wither_skeleton`, `minecraft:player`, `minecraft:zombie`, `minecraft:creeper`,
`minecraft:piglin`, `minecraft:dragon`), duplicate registrations, entries with a layer
neither a mod nor vanilla has, or entries with an empty texture are logged and left out.
API @API:create_skull_models@.
Side: client.

```rust
fn create_skull_models(&self, context: &RegistrationContext, event: &mut CreateSkullModelsEvent<'_>);

pub struct CreateSkullModelsEvent {
     models: & 'a mut Vec < SkullModel >,
}
```

### `customize_boss_event_progress`

One boss bar is about to be drawn (NeoForge's `CustomizeGuiOverlayEvent.BossEventProgress`,
in `BossHealthOverlay`): `bar` is the bar, `x` and `y` come in as its top-left corner in GUI
pixels (91 left of the screen's centre; 12 for the first bar), and `increment` as the
spacing to the next bar's `y` (19). Move `x` and `y` to draw this bar, and its title, there;
set `increment` to space the next bar, which comes in that far below where this one came in
(moving `y` does not move the bars after it). Set `cancel` and this bar is not drawn; the
increment is still applied, leaving room for what a mod draws in its place. Asked once a
frame per bar, in the order the server added them, until the next bar would start a third
of the way down the screen; not under F1. Client-side. A bar the API can't carry (a
server's name text the API refuses) isn't heard and is drawn as vanilla draws it.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn customize_boss_event_progress(&self, host: &dyn ClientHost, event: &mut CustomizeBossEventProgressEvent<'_>) -> Flow;

pub struct CustomizeBossEventProgressEvent {
    pub bar: & 'a mod_api :: ClientBossBar,
    pub x: i32,
    pub y: i32,
    pub increment: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `customize_chat_overlay`

The in-game chat is about to be drawn (NeoForge's `CustomizeGuiOverlayEvent.Chat`, in
`Gui.renderChat`): `x` and `y` come in as the chat's bottom-left corner in GUI pixels
(0 and the GUI height minus 40, vanilla's place); move them to draw the chat elsewhere.
`focused` is whether the chat screen is open, and `gui_width`/`gui_height` the scaled GUI
size. Asked once a frame the chat layer draws, focused or not; not while the chat is
hidden (F1 with the chat closed). Only the drawing moves: the chat screen's input box, and
clicks and hovers on messages, stay where vanilla puts them, as with NeoForge.
Client-side.
Side: client.

```rust
fn customize_chat_overlay(&self, host: &mut dyn ClientHost, event: &mut CustomizeChatOverlayEvent);

pub struct CustomizeChatOverlayEvent {
    pub gui_width: i32,
    pub gui_height: i32,
    pub focused: bool,
    pub x: i32,
    pub y: i32,
}
```

### `emissive`

Register emissive overlay sprite pairs (`EmissiveSpriteRegistration`) at client startup
and on every resource reload, before terrain baking finishes. Call `event.register(pair)`
with typed base and overlay `Identifier`s; per-pixel alpha in the overlay marks
full-bright material over the base sprite without illuminating surrounding blocks or
changing gameplay light. Resolved pairs stay bound to the loaded render-asset generation
until the next reload and share the GPU emissive uniform table with OptiFine overlays.
Side: client.

```rust
fn emissive(&self, context: &RegistrationContext, event: &mut EmissiveEvent<'_>);

pub struct EmissiveEvent {
     layers: & 'a mut Vec < EmissiveSpriteRegistration >,
}
```

### `entity_outline`

Whether an entity the client draws has the glowing outline, and in which
colour (`Entity.isCurrentlyGlowing` and `getTeamColor`, what Fabric's and
NeoForge's glowing and team colour overrides change). `outline` comes
in as vanilla's answer: `Some(0xRRGGBB)`, the team's colour or white,
when the entity glows, None when it doesn't. Set `Some` to make any
entity glow in that colour, None to take its outline away. It changes
only what this client draws: the entity's `Glowing` flag, what the
server and other players see, stays. Asked each frame for every mob,
player (yourself in third person when you hold the camera), dropped item and projectile
drawn. In the ordered body pass, these queries for mobs, players and dropped items follow
level join order, interleaved with general entity renderer submissions. Projectile queries
run in a later pass. General entities, the dragon and end crystals add no outline queries.
API @API:entity_outline@.
Side: client.

```rust
fn entity_outline(&self, host: &dyn ClientHost, event: &mut EntityOutlineEvent<'_>);

pub struct EntityOutlineEvent {
    pub entity_id: u32,
    pub kind: & 'a str,
    pub outline: & 'a mut Option < u32 >,
}
```

### `extract_block_screen_effect`

Before an overlay from `ScreenEffectRenderer` is drawn, once a frame per eligible overlay:
`Block` with the view-blocking `state` at `pos` the camera is
inside, `Water` with water's default `state` at the eye's block `pos`, and `Fire` with
fire's default `state` at the player's block `pos`. Never for a spectator; `Water` and
`Fire` only in first person. Water eligibility comes from the player's eye fluid, sampled
through death tick 20. While the death screen stays open after removal, extraction keeps
that last sample. `camera_submersion` can still override it at the eye.
Cancel to leave the vanilla overlay out, except that a selected fire renderer still decides
whether its vanilla quads follow it. Use [`ExtractBlockScreenEffectEvent::set_custom_renderer`]
to prepend or replace the quads. A failed listener leaves the previous choice and
cancellation intact so later eligible listeners still run. A panic disables that mod's
listener for the session and is reported in the log and the client error toast.
`partial_tick` is world interpolation; `player_partial_tick` is local-player interpolation,
which continues when the level is frozen. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn extract_block_screen_effect(&self, host: &dyn ClientHost, event: &mut ExtractBlockScreenEffectEvent<'_>) -> Flow;

pub struct ExtractBlockScreenEffectEvent {
    pub effect: mod_api :: BlockScreenEffect,
    pub state: mod_api :: BlockState,
    pub pos: BlockPos,
    pub partial_tick: f32,
    pub player_partial_tick: f32,
    pub(super) renderer: & 'a mut Option < mod_api :: __private :: SelectedBlockScreenEffectRenderer >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `flip_frame`

Once for each frame presented, in a world or not, after that frame's
`render_frame_post` (NeoForge's `FlipFrameEvent`): the place to rotate
per-frame GPU data. Not cancellable. A frame that was not presented does
not fire it. Client-side.
Side: client.

```rust
fn flip_frame(&self, host: &mut dyn ClientHost, event: &mut FlipFrameEvent);

pub struct FlipFrameEvent {
}
```

### `frame_graph_setup`

Set up data-driven mod offscreen render passes at the start of level rendering, before
world passes execute (NeoForge 26.3's `FrameGraphSetupEvent`, vanilla `FrameGraphBuilder`).
Client-only, noncancellable. `view` lends the frame's `Camera`, world partial tick, game
time, improved-transparency state and visible `RenderableSection` slice; `graph` allocates
transient per-frame targets and records offscreen passes ordered relative to
`RenderLevelStage` anchors, `LevelTargetBundle` built-in targets, and imported mod
`RenderTargetRef` targets.
Side: client.

```rust
fn frame_graph_setup(&self, host: &dyn ClientHost, event: &mut FrameGraphSetupEvent<'_>);

pub struct FrameGraphSetupEvent {
    pub view: & 'a mod_api :: WorldRenderView < 'a >,
    pub graph: & 'a mut dyn FrameGraphContext,
}
```

### `framerate_limit`

The frame rate this window is about to be held to: Max Framerate after the
inactivity throttle and Battery Mode (260 is unlimited). `focused` is whether the
window has focus, `minimized` whether it is minimised and `in_world` whether a world
is open. A mod's answer takes the game's place, as a frame-rate mod does for a window
in the background: lower it, or raise it above the game's own throttles for menus and
idle windows, up to unlimited (260; anything above counts as 260). Set 0 to skip the
frame's render: nothing is drawn or presented, and the loop waits as it would at 10
frames a second, so the game goes on ticking. A skipped frame fires neither
`render_frame_pre` nor `render_frame_post`. Below 0 keeps the game's limit.
Side: client.

```rust
fn framerate_limit(&self, host: &dyn ClientHost, event: &mut FramerateLimitEvent);

pub struct FramerateLimitEvent {
    pub focused: bool,
    pub minimized: bool,
    pub in_world: bool,
    pub limit: i32,
}
```

### `gather_effect_screen_tooltips`

`GatherEffectScreenTooltipsEvent`: the tooltip of the effect panel the
cursor is over beside the survival or creative inventory. `tooltip`
starts empty when the panel's information is fully visible, or holds
the full name then duration when compact or clipped. Each line has a
colour as `rgba` packs it (`u32::MAX` keeps the text's own); add, change,
reorder or remove lines, and an empty list draws nothing. `effect` is
the effect the panel shows, `screen` the inventory. Asked each frame
a rendered panel is hovered, only while a mod listens. Client-side.
Side: client.

Lists in this event are checked at each edit. A refused entry does not change
another entry or cancel the operation; a panic discards the listener's own list edits.

```rust
fn gather_effect_screen_tooltips(&self, host: &dyn ClientHost, event: &mut GatherEffectScreenTooltipsEvent<'_, '_>);

pub struct GatherEffectScreenTooltipsEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub effect: & 'a ActiveEffect,
    pub tooltip: & 'a mut HookList < 'b , (Text , u32) , TextFormError >,
}
```

### `get_arm_pose`

NeoForge's `IClientItemExtensions.getArmPose`: the pose of the arm that holds `stack` in
`hand`, as a humanoid model draws it (local and remote players and humanoid mobs).
`humanoid` borrows both held stacks, the main arm, use state and selected poses
before listeners answer; item declarations are included in those poses.
Set `pose` to a vanilla or registered custom pose and it
replaces what the item would give, whatever the use animation, a loaded crossbow or the
item's own `arm_pose` declaration say; leave it unset to keep those. Asked once per
draw per humanoid model and non-empty hand (vanilla's `AvatarRenderer.extractRenderState`
→ `getArmPose` runs at extraction, every frame), never for an empty hand, so the swing
`humanoid.is_swinging` reports is the one `setupAnim` poses with on that draw. Abstain
while it is set to keep a held pose from fighting the swing. A two-handed
pose (`bow_and_arrow`, `crossbow_hold`, `crossbow_charge`) still poses the other hand as
vanilla's does. Vanilla's `spear` pose poses an arm only for an
item with a kinetic weapon. Register a custom pose with `ArmPosesRegistrar`,
return `ArmPose::Custom` here, and write its angles in `arm_pose_transform`.
Unknown registration slots are ignored. Mob-specific animations still run after
the humanoid base pose, as in vanilla. Client-side, with a `ClientHost`.
Side: client.

Return `Some` to set `pose`; the first mod returning `Some` wins.

```rust
fn get_arm_pose(&self, host: &dyn ClientHost, event: &mut GetArmPoseEvent<'_>) -> Option<mod_api::ArmPose>;

pub struct GetArmPoseEvent {
    pub entity_id: u32,
    pub hand: Hand,
    pub stack: & 'a mod_api :: ItemStack,
    pub humanoid: & 'a mod_api :: HumanoidRenderState < 'a >,
}
```

### `gui_layer_post`

After the complete body of a vanilla or mod HUD layer (`RenderGuiLayerEvent.Post`).
Fires once with the ID from `gui_layer_pre`, even if F1 or another condition hid
the vanilla drawing, or if a wrapper omitted its previous body. Does not fire
when `gui_layer_pre` cancels the layer. If the body schedules deferred subtitle paint,
Post still fires in the HUD walk, not when that paint runs. Use `event.draw` to
paint after the body, or `render_gui_post` for a pass after the whole HUD walk.
Side: client.

```rust
fn gui_layer_post(&self, host: &dyn ClientHost, event: &mut GuiLayerPostEvent<'_>);

pub struct GuiLayerPostEvent {
    pub layer: & 'a str,
    pub draw: & 'a mut dyn DrawContext,
}
```

### `gui_layer_pre`

Before a vanilla or mod HUD layer (`RenderGuiLayerEvent.Pre`). Draw below the
layer through `event.draw`, or return `Flow::Cancel` to skip its entire body,
including side effects like the air-bubble sound, and `gui_layer_post`.
Fires even when the layer's vanilla drawing is hidden.
A wrapped or replaced layer fires this once, with the slot's original ID.
To change a layer's body rather than veto the whole slot, wrap or replace it
at startup in `register_gui_layers`.

The vanilla anchors, in HUD order, are `minecraft:crosshair`, `hotbar`,
`effects`, `boss_overlay`, `player_health` (hearts only), `armor_level`,
`food_level`, `vehicle_health`, `air_level`,
`contextual_info_bar` (jump, locator or experience bar, with the level number),
`selected_item_name`, `sleep_overlay`, `overlay_message` (action bar), `title`,
`scoreboard_sidebar`, `subtitle_overlay`, `chat` and `tab_list`. Conditions like
F1 or not riding a mount only skip the original vanilla drawing, not these hooks.
The HUD chat slot is visited once, even while the chat screen is open. Focused
chat draws separately in that screen, without another layer event. Deferred subtitle
paint also runs without another event; canceling its original slot prevents scheduling it.
Camera overlays and the debug screen are not HUD layers. The selected item name and action bar keep vanilla's
fixed positions; adding bars doesn't move them. Cancel and redraw the
corresponding layer if it needs to move.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn gui_layer_pre(&self, host: &dyn ClientHost, event: &mut GuiLayerPreEvent<'_>) -> Flow;

pub struct GuiLayerPreEvent {
    pub layer: & 'a str,
    pub draw: & 'a mut dyn DrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `hotbar_attack_indicator_progress`

Edit the stock hotbar's attack indicator for this draw only (`Hud.extractItemHotbar`).
After item extraction, `event.progress` starts at the local player's attack strength
at partial tick zero, even if the camera follows another player. This runs at full
charge too: `1.0` hides the indicator, while a lower value makes it visible.

Each listener receives the last accepted value. Progress must be finite and in
`0.0..=1.0` (`Player.getAttackStrengthScale`); a refused write leaves the accepted
value in place without disabling the listener. This hook cannot cancel the layer
or change the crosshair indicator, attack charge or combat.

Runs with a read-only client Host, only in Hotbar mode with a visible HUD and a
player camera, outside spectator mode. It does not run if the original hotbar body
is cancelled, replaced or skipped by a wrapper.
Side: client.

```rust
fn hotbar_attack_indicator_progress(&self, host: &dyn ClientHost, event: &mut HotbarAttackIndicatorProgressEvent);

pub struct HotbarAttackIndicatorProgressEvent {
    pub progress: f32,
}
```

### `humanoid_setup_anim`

Once per actual `HumanoidModel.setupAnim` invocation, after head/walk/riding
setup and before arm priority/posing. `event.parts` lends the live
[`crate::HumanoidPose`] for this callback, not a snapshot to replace or keep.
`get` reads a present base part's local position and rotation; `set_position`
and `set_rotation` write all three components immediately on any present base
part, matching `HumanoidModel.setupAnim` with no finiteness gate. Later listeners
see edits from earlier ones. Later vanilla ITEM, attack, crouch, bob and swim
animation still apply. Armor stands then replace rotations with their saved pose,
preserving position edits.
`humanoid` contains this invocation's held stacks and use state. Time is
captured for its view; `game_time` is absent outside a level, never wall time.
The Host is read-only. No frame deduplication: layers that actually animate
again get another invocation; copying parent poses does not dispatch.
Side: client.

```rust
fn humanoid_setup_anim(&self, host: &dyn ClientHost, event: &mut HumanoidSetupAnimEvent<'_>);

pub struct HumanoidSetupAnimEvent {
    pub entity_id: u32,
    pub entity_type: & 'a str,
    pub humanoid: & 'a HumanoidRenderState < 'a >,
    pub partial_tick: f32,
    pub game_time: Option < i64 >,
    pub parts: & 'a mut dyn HumanoidPose,
}
```

### `input_key`

A key event after handling, the window's or the control socket's `key` (one press, then
one release for a tap), including repeats and consumed shortcuts (`InputEvent.Key`). `key` is vanilla's name for the physical key (`key.keyboard.a`,
`key.keyboard.unknown` for one it doesn't name; `getKey`), `layout_key` its name
for the key the keyboard layout produced (`getKeycode`: AZERTY's key at QWERTY's
W gives `key.keyboard.z`; a named key such as Enter keeps the physical name;
`None` for a character other than one ASCII letter or digit, a dead key's accent
included since it arrives as its character, and for a key vanilla doesn't name)
and `raw_code` a code telling physical keys apart, named or not (`getScanCode`:
the platform scan code, stable within a platform only). `action` is what it did, and the modifier bits
the screen hooks' GLFW encoding. Not cancellable.
Side: client.

```rust
fn input_key(&self, host: &mut dyn ClientHost, event: &mut InputKeyEvent<'_>);

pub struct InputKeyEvent {
    pub key: & 'a str,
    pub layout_key: Option < & 'a str >,
    pub raw_code: u32,
    pub action: mod_api :: KeyAction,
    pub modifiers: u32,
}
```

### `interaction_key_mapping_triggered`

An interaction mapping is about to act on the tick's crosshair target. `attempt`
distinguishes a queued press from held use or mining. Use asks for each hand tried,
main first. Cancelling the main hand ends the click. Attack and use honour
`swing_hand` independently: it governs only the acting player's own screen.
False suppresses natural local swings; true preserves natural no-swing outcomes.
A cancelled use with true requests a local swing only: neither a use packet nor
a swing packet is sent, so observers see no swing. An uncancelled use sends no
extra client swing packet: observers see the server's success swing, regardless
of this flag. Attack and mining swing packets also honour the item swing veto. Pick
only vetoes its packet and never swings. Fires on the window client.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn interaction_key_mapping_triggered(&self, host: &mut dyn ClientHost, event: &mut InteractionKeyMappingTriggeredEvent) -> Flow;

pub struct InteractionKeyMappingTriggeredEvent {
    pub key: InteractionKey,
    pub hand: Hand,
    pub attempt: InteractionAttempt,
    pub swing_hand: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `key_mapping_pre`

A physical key or mouse button bound to the gameplay mapping `mapping` (`key.jump`,
`key.attack`...) changes state while playing, before the game acts on it. `pressed` is true
for a press (a key's repeat counts as one, as the game takes it) and false for a release.
Cancel a press to drop it for every mapping bound to its input: the game holds nothing and
acts on nothing. A release cannot be canceled, so what the game holds is always let go.
Told for the keys and mouse buttons the window takes (agent control's included), after the
window's own shortcuts (fullscreen, screenshot, debug keys), and only with no screen open;
not for a controller, whose presses go straight to the mappings, nor for a mod's
[`crate::VanillaKeyMappingRef::set_down`] or [`crate::VanillaKeyMappingRef::click`], which do not
change physical input. No NeoForge counterpart.
Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn key_mapping_pre(&self, host: &mut dyn ClientHost, event: &mut KeyMappingPreEvent<'_>) -> Flow;

pub struct KeyMappingPreEvent {
    pub mapping: & 'a str,
    pub pressed: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `living_model_posed`

A living model has been posed (vanilla's RETURN of `EntityModel.setupAnim`; NeoForge has no
event there): after every vanilla posing step, which for a humanoid includes arm priority,
item use, the attack swing, crouch, bob and swim, and before the model draws. Create-style
poses (a player hanging from a chain), emote and animation libraries, carry, sit and lie
mods write here, where nothing vanilla runs afterwards.

It fires once for each model that gets posed for a living draw: the body, and each armour
or equipment model that runs its own `setupAnim` (`HumanoidArmorLayer`,
`EquipmentLayerRenderer`), so a worn chestplate's model gets a call of its own. `entity` is
the draw's render state. `layer` names the model by vanilla's `ModelLayerLocation`
(`minecraft:player#main`, `minecraft:zombie#chestplate`; a mod-registered layer is
`mymod:golem#main`), so a mod-registered layer or renderer is covered too; a model the
game names without a namespace reads as `minecraft:`. A mod layer that redraws stock layers
(`StockLayerDraw::draw_stock_layer`) poses the body and those layers again, and the hook
fires again for each of them, so keep a listener's edit a function of its inputs. `model`
lends the posed hierarchy as a [`crate::FrameModelPoseEdit`], addressed by the part indices
[`crate::FrameModel::part`] resolves: `set_pose(index, pose)` writes position, rotation and
scale, and `reset_pose(index)` returns a part to its bind pose. There is no `hide`: hide
in `render_living_pre`, and use a zero scale here if a part must vanish mid-pose. A
non-finite write is refused for that call and the part keeps its pose. Listeners run in
dependency order and each sees the earlier edits; edits last for this draw, and the
layers and `render_living_post` read the edited pose through their `FrameModel`.

The phases of one living draw, in order: Select (`render_living_pre`: pick and hide),
Animate (`setupAnim`, with `humanoid_setup_anim` inside it), Posed (this hook) and Drawn
(layers and `render_living_post`, read-only).

Client-side, with the loop `context` of the client and no `Host`: it fires inside the
draw. With no listener there is no event and no extra pass.
Side: client.

```rust
fn living_model_posed(&self, context: &dyn LoopContext, event: &mut LivingModelPosedEvent<'_>);

pub struct LivingModelPosedEvent {
    pub entity: & 'a EntityRenderState,
    pub layer: & 'a str,
    pub model: & 'a mut dyn FrameModelPoseEdit,
}
```

### `living_visibility`

How visible `entity` is to `looking` (NeoForge's
`LivingVisibilityEvent`, last in `LivingEntity.getVisibilityPercent`):
the range a mob's targeting check sees it from is scaled by
`visibility`. It comes in as vanilla's percent (sneaking 0.8,
invisibility by armour cover, a worn head's `mob_visibility`: 0.5 to
its own mob type); multiply it to scale. Values below 0 count as 0,
and the result is clamped to 10. Asked for any living target, by the
mobs whose targeting checks scale by visibility (hostile targeting,
sensors, the happy ghast's tempt). A mob target comes in without the
sneaking factor, which vanilla reads through `isDiscrete`.
Server-side.
Side: server.

```rust
fn living_visibility(&self, host: &dyn Host, event: &mut LivingVisibilityEvent);

pub struct LivingVisibilityEvent {
    pub entity: LivingRef,
    pub looking: Option < EntityRef >,
    pub visibility: f64,
}
```

### `map_decorations`

Icons a mod puts on map `map` each time it is drawn: held, in an
item frame or on the cartography table's screen (a map's pixels are
its own; nothing is saved in the map). Push `MapDecoration`s
(an atlas sprite, a position in half map pixels, a rotation, and
whether it shows in a frame and on the screen like vanilla's markers
do); they are drawn after the vanilla ones with the same pose, and a
sprite the atlas lacks is left out. `map.center`, `map.scale` and
`map.dimension` say which blocks the map shows, and
`MapDecoration::x` has the formula. Vanilla's decorations are
not passed in. Asked every frame a map is drawn, so keep it cheap.
The client half of `MapDecorationType` and `addDecoration`: a type
registered on the server and saved in the map's data is not here.
Side: client.

Every mod gets `event.decorations` in order and may add, change or remove decorations.

```rust
fn map_decorations(&self, host: &dyn ClientHost, event: &mut MapDecorationsEvent<'_>);

pub struct MapDecorationsEvent {
    pub map: & 'a mod_api :: MapInfo < 'a >,
    pub decorations: & 'a mut Vec < mod_api :: MapDecoration >,
}
```

### `model_baking_completed`

Every model of a resource load is baked and published (`ModelEvent.BakingCompleted`): the
block and item models and the standalone ones mods asked for (`standalone_models`), in the
store `model` now reads. Fires once per successful model load, after both
`texture_atlas_stitched` calls, at the model manager's apply step on first load and reload.
Listeners ordered after the model manager apply after this hook. It precedes `client_setup`
on startup and `client_resources_reloaded` on later reloads. A refused prepare fires
nothing, and the old handles stay valid. Resolve models once through `render_assets().model`
and keep the `ModelRef`s until the next `model_baking_completed`, when the old ones answer
`ModelError::StaleModel`. Use `host.render_assets().baked_model(key)` to borrow published
geometry during this callback; it does not edit the store. Never look them up by name every
frame. Client-side. A panic rolls back the callback's journaled writes; the mod is reported
and its callback skipped for the session without suppressing other mods' notifications.
Side: client.

```rust
fn model_baking_completed(&self, host: &mut dyn ClientHost, event: &mut ModelBakingCompletedEvent);

pub struct ModelBakingCompletedEvent {
}
```

### `mouse_button_post`

An accepted raw button event finished dispatch, including a screen handler's early return.
Side: client.

```rust
fn mouse_button_post(&self, host: &mut dyn ClientHost, event: &mut MouseButtonPostEvent);

pub struct MouseButtonPostEvent {
    pub button: i32,
    pub pressed: bool,
    pub modifiers: u32,
}
```

### `mouse_button_pre`

Raw mouse button input on any screen, before dispatch; cancel skips dispatch and Post.
Button/modifiers use the same GLFW encoding as screen hooks. Synthetic clicks skip it.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn mouse_button_pre(&self, host: &mut dyn ClientHost, event: &mut MouseButtonPreEvent) -> Flow;

pub struct MouseButtonPreEvent {
    pub button: i32,
    pub pressed: bool,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `mouse_scrolling`

Gameplay scrolling after accumulation, before hotbar/spectator handling.
`scroll` is scaled x/y, `accumulated` whole x/y steps, `buttons` left/middle/right,
and `cursor` the GUI position. Cancel skips gameplay scrolling.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn mouse_scrolling(&self, host: &mut dyn ClientHost, event: &mut MouseScrollingEvent) -> Flow;

pub struct MouseScrollingEvent {
    pub scroll: [f64 ; 2],
    pub accumulated: [i32 ; 2],
    pub buttons: [bool ; 3],
    pub cursor: [f32 ; 2],
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `movement_input_update`

Lends the local player's sampled [`MovementInput`] after sampling, before auto-jump
and sprint decisions. Every listener sees the preceding listeners' edits.

Change `event.input.move_vector` for local movement or `event.input.key_presses` for
key handling and the flags sent to the server. Neither edit rewrites the other.
Auto-jump can set the final jump flag. The sprint flag is a key press, not a switch
for sprinting: vanilla eligibility, the sprint latch and double-tap still apply.
Side: client.

```rust
fn movement_input_update(&self, host: &dyn ClientHost, event: &mut MovementInputUpdateEvent<'_>);

pub struct MovementInputUpdateEvent {
    pub input: & 'a mut MovementInput,
}
```

### `music`

Choose this client's music, once a client tick: `music` and `volume`
hold what vanilla chose (`Minecraft.getSituationalMusic` and
`getMusicVolume`: the biome's track, the creative or underwater one, a
boss's, the menu's; None for silence). Set `music` to a track of your
own, a sound event of your content mod's `sounds.json` such as
`Music::new("mymod:music.spring", 1200, 6000, false)` (the delays in
ticks between songs, and whether it cuts off a different song playing),
None to keep vanilla's quiet, or change `volume` (0 to 1) to fade it.
Side: client.

```rust
fn music(&self, host: &dyn ClientHost, event: &mut MusicEvent<'_>);

pub struct MusicEvent {
    pub music: & 'a mut Option < Music >,
    pub volume: f32,
}
```

### `music_layers`

The tracks to play over (or instead of) the music on this client,
asked once a client tick: push a `MusicLayer` (a sound event, looped,
and its volume, 0 to 1) for each. A layer eases to a new volume over up
to two seconds, and one left out fades out and stops; layers that
first appear in the same tick start together, so list every stem of a
piece from the start, the silent ones at volume 0, and raise them (a
fuller arrangement as a village grows). Their sound events should be
`stream: true` in `sounds.json`.
Side: client.

Every mod gets `event.layers` in order and may add, change or remove layers.

```rust
fn music_layers(&self, host: &dyn ClientHost, event: &mut MusicLayersEvent<'_>);

pub struct MusicLayersEvent {
    pub layers: & 'a mut Vec < MusicLayer >,
}
```

### `panel_event`

`event` happened on mod `mod_id`'s panel (`native_panel_items`): the
player's click, key or edit, or (`Search`, since version 2) the
owner's own `panel_search` reaching its box, on the first frame that
draws it, with no player edit. Since version 3 a left click on an
item with nothing carried comes as `Clicked` when the button comes up
without a drag, and a drag off the list ends as `Dropped`. Act on it
when it is yours.
Side: client.

```rust
fn panel_event(&self, host: &mut dyn ClientHost, event_: &mut PanelEventEvent<'_>);
```

### `play_level_sound_at_entity`

A sound bound to `entity` is about to play (NeoForge's
`PlayLevelSoundEvent.AtEntity`, in `Level.playSeededSound`'s entity
overload, `playSound(except, sourceEntity, ...)`): a goat horn, a frog's
tongue, eating and spawn, an animal eating (frog, goat, sniffer), a long
jump, a goat's ram, a breeze's charge and deflection, shearing (sheep,
mooshroom, snow golem, bogged, copper golem), dye on a sheep, an axe on a
copper golem, an allay's item and duplication, a ghastling hatching, a
trident thrown (the trident) or riptide (the player), and a mod's sound
bound to an entity. Queued server sounds are asked as they go out. For a transactional
server request, the hook runs synchronously at the call; only the resolved effect is
deferred. Sounds emitted by a level-sound listener are not re-dispatched to level-sound
listeners. The fields and their rules are `play_level_sound_at_position`'s. Client entity-sound
packets ask before playback and keep following their emitter; an absent
emitter plays nothing. `LocalPlayer.playSound` also asks this hook,
including steps, falls, hurt, bundle clicks and consumption; these remain
positional sounds, not following sounds. Both sides, distinguished by `HostSide`.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn play_level_sound_at_entity(&self, host: HostSide, event: &mut PlayLevelSoundAtEntityEvent<'_>) -> Flow;

pub struct PlayLevelSoundAtEntityEvent {
    pub entity: EntityRef,
    pub sound: & 'a mut Identifier,
    pub source: & 'a mut SoundSource,
    pub volume: f32,
    pub pitch: f32,
    pub original_volume: f32,
    pub original_pitch: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `play_level_sound_at_position`

A sound is about to play at `position` in `level` (NeoForge's
`PlayLevelSoundEvent.AtPosition`, in `Level.playSeededSound`):
every server sound not bound to an entity, mobs' own sounds included
(`Entity.playSound` plays at the entity's position). A mod may change
`sound`, `source`, `volume` and `pitch`, or set `cancel` and no player
hears it; `original_volume` and `original_pitch` are as asked. The sound
engine processes the supplied volume and pitch. Sounds the server's level plays during
the tick are asked as they go out, at the end of the tick, with the state
then. `/playsound` sends its packet directly and isn't asked, as in
vanilla on the server. On the client, incoming sound packets ask before
playback, including `/playsound`; client-predicted and game-event level
requests ask here too. Canceling a sound does not cancel its action or prediction.
Server and client requests are separate:
`HostSide` identifies which one is being edited. UI and sound-engine-only
playback do not ask this hook. For a transactional server request, the hook runs
synchronously at the call; only the resolved effect is deferred. Sounds emitted by a
level-sound listener are not re-dispatched to level-sound listeners. Both sides.
Side: both.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn play_level_sound_at_position(&self, host: HostSide, event: &mut PlayLevelSoundAtPositionEvent<'_>) -> Flow;

pub struct PlayLevelSoundAtPositionEvent {
    pub level: LevelRef,
    pub position: [f64 ; 3],
    pub sound: & 'a mut Identifier,
    pub source: & 'a mut SoundSource,
    pub volume: f32,
    pub pitch: f32,
    pub original_volume: f32,
    pub original_pitch: f32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `play_sound`

`starting` is true for starts and loop replays, false for a live channel refresh.
A ticking sound's live refresh applies volume, pitch and `effects` transiently; a refresh
for a category volume change applies volume and pitch. `None` stops the channel.
Base volume and pitch edits, including zero, negative and infinite values, go through
`SoundEngine.calculateVolume` and `calculatePitch`, as they do in `play_local_sound`,
at a start and at a live refresh alike. Invalid `effects` (`SoundEffects::valid`) refuse playback.
A sound is about to play (`PlaySoundEvent`, vanilla's `SoundEngine.play`): `original` is the sound as asked for, `sound` starts as a copy of it. Edit `sound` (its volume, pitch, source, position, identifier, looping, delay, attenuation, relativeness or `effects`) to change what plays, or set it to `None` to play nothing. `effects` (`SoundEffects`) is the mixer's DSP for this one sound: its gain, a low-pass and a high-pass on the direct sound and sends to the shared `room`, `hall` and `cavern` reverbs, each in a fixed range (`SoundEffects::valid`: a value out of range, NaN or an infinity refuses the play, never clamped). A sound that doesn't tick keeps the effects it started with. It is asked before the engine's own checks (output open, sound resolved, volume, channel pool), for every sound the client plays through the sound engine, so answer fast; later mods see earlier mods' edits in `sound` and the sound as asked for in `original`. A new `identifier` is resolved again, with its own weighted pick. The listener gets the `ClientHost`. A start fires inside the play call itself and plays at once with the answer, as vanilla's `SoundEngine.play` does; a live refresh fires once per audio tick and applies at that tick. Client-side only; a server has no sound.
`instance` is an engine-local sound instance id, unchanged across its live updates.
Side: client.

```rust
fn play_sound(&self, host: &mut dyn ClientHost, event: &mut PlaySoundEvent<'_>);

pub struct PlaySoundEvent {
    pub instance: u64,
    pub starting: bool,
    pub original: & 'a SoundPlay,
    pub sound: & 'a mut Option < SoundPlay >,
}
```

### `play_sound_source`

A sound that is not streamed has started on `channel` (`PlaySoundSourceEvent`), after the engine set its pitch, volume, attenuation, looping and position: `sound` is what is playing, after `play_sound`'s edits. A notice: the channel is an id only and gives no control. Streamed sounds (music, records) fire `play_streaming_source` instead. Client-side only.
Side: client.

```rust
fn play_sound_source(&self, context: &dyn LoopContext, event: &mut PlaySoundSourceEvent<'_>);

pub struct PlaySoundSourceEvent {
    pub sound: & 'a SoundPlay,
    pub channel: & 'a ChannelRef,
}
```

### `play_streaming_source`

A streamed sound (music, a record) has started on `channel` (`PlayStreamingSourceEvent`): `sound` is what is playing, after `play_sound`'s edits. A notice: the channel is an id only and gives no control. Other sounds fire `play_sound_source` instead. Client-side only.
Side: client.

```rust
fn play_streaming_source(&self, context: &dyn LoopContext, event: &mut PlayStreamingSourceEvent<'_>);

pub struct PlayStreamingSourceEvent {
    pub sound: & 'a SoundPlay,
    pub channel: & 'a ChannelRef,
}
```

### `prepare_render_buffers`

Prepare geometry and update retained instance data before pass-bearing world stages execute
(NeoForge 26.3's `PrepareRenderBuffersEvent`, vanilla `LevelRenderer.prepareTranslucents`).
Runs before a classic shader pack's sky or celestial work; `AfterSky` is not a preparation hook.
Client-only, noncancellable. `view` lends the frame's camera, world partial tick, game
time, improved-transparency state and visible sections.
Side: client.

```rust
fn prepare_render_buffers(&self, host: &dyn ClientHost, event: &mut PrepareRenderBuffersEvent<'_>);

pub struct PrepareRenderBuffersEvent {
    pub view: & 'a mod_api :: WorldRenderView < 'a >,
    pub context: & 'a mut dyn PrepareRenderBuffersContext,
}
```

### `recipes_received`

The server's recipes of `recipe_types` arrived (NeoForge's
`RecipesReceivedEvent`): `host.recipes_of_type` reads the server's recipes
of those types in place of the window's own, so rebuild what you made
of them. Vanilla serializers expose resolved candidates, not native
ingredient predicates; matching on the server remains authoritative.
The window retains the resolved recipes of the types not sent.
It comes after a join, once the window has its player, and
after every `/reload`, on a server whose mods asked for them
(`native_datapack_sync`), single player included; with no types when
the server stopped sending them and the window is back on its own
recipes. A recipe's recipe book ids are not part of what arrives:
`recipe_book_ids` answers them. Client-side.
Side: client.

```rust
fn recipes_received(&self, host: &mut dyn ClientHost, event: &mut RecipesReceivedEvent<'_>);

pub struct RecipesReceivedEvent {
    pub recipe_types: & 'a [String],
}
```

### `register_block_state_models`

Register the block-state definition types a mod adds (NeoForge's
`RegisterBlockStateModels`, its `registerDefinition`). Asked once at start on the client,
before resources load. Use [`RegisterBlockStateModelsEvent::register`] to bind each type
identifier to its provider callback; a blockstate file whose `neoforge:definition_type`
names a registered id invokes that provider directly on every load and reload. Any valid
`<namespace>:<path>` identifier is accepted; a later registration for the same id replaces
the earlier one.
Side: client.

```rust
fn register_block_state_models(&self, context: &RegistrationContext, event: &mut RegisterBlockStateModelsEvent<'_>);

pub struct RegisterBlockStateModelsEvent {
    pub(super) definitions: & 'a mut Vec < BlockStateDefinitionRegistration >,
}
```

### `register_block_tint_sources`

The tint sources of blocks (NeoForge's `RegisterColorHandlersEvent.BlockTintSources`,
vanilla's `BlockColors.register`): `register(layers, blocks)`, and a model face with
`tintindex` i is multiplied by layer i of its block's list; a face past the list is not
tinted. A layer is one of vanilla's sources (`VanillaTint`) or the mod's own
`BlockTintSource`. Blocks are ids, a mod's or vanilla's, and a later registration for a
block replaces the earlier one, vanilla's own colours included. Asked once at start on the
client, before resources load; every resource load, a pack reload included, applies the
registrations again. An id no block has is logged and skipped.
If this listener panics or a phase call is refused, none of its registrations take effect.
Side: client.

```rust
fn register_block_tint_sources(&self, context: &RegistrationContext, event: &mut RegisterBlockTintSourcesEvent<'_>);

pub struct RegisterBlockTintSourcesEvent {
    pub sources: & 'a mut dyn BlockTintSources,
}
```

### `register_client_commands`

The client's own commands (NeoForge's `RegisterClientCommandsEvent`): push
each usage with its executor attached by [`Command::executes_client`]
(`Command::new("x <mode:word>").executes_client(...)`).
Asked when a connection starts and again when the server sends its
own tree. Client and server branches can share a root in the chat's
display tree, but run in separate dispatchers. Only an unknown command
or argument in the client dispatcher proceeds to the server.
A usage's `level` is checked against the local player's permission level, as
NeoForge's `ClientCommandHandler.getSource` builds its source with
`player.permissions()` (the level the server's entity events 24 to 28 set): below it,
the usage is neither completed nor run. Server-only handle argument kinds (`player`,
`players`, `entity`, `entities`, `dimension`) are refused.
Side: client.

Each mod receives its own empty `event.commands` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_client_commands(&self, host: &mut dyn ClientHost, event: &mut RegisterClientCommandsEvent<'_>);

pub struct RegisterClientCommandsEvent {
    pub commands: & 'a mut Vec < mod_api :: ClientCommandRegistration >,
}
```
