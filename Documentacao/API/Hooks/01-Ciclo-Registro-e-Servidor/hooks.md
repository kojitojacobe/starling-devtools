# Hooks: Ciclo Registro e Servidor

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `add_attribute_tooltips`, `add_pack_finders`, `add_server_reload_listeners`, `blocks`, `console_line`, `data_pack_files`, `datapack_sync`, `difficulty_changed`, `game_rule_changed`, `game_shutting_down`, `mod_container_viewers`, `mod_mismatch`, `register`, `register_cauldron_fluid_content`, `register_cauldron_interaction`, `register_commands`, `register_configuration_tasks`, `register_enchantment_effects`, `register_game_tests`, `register_json_animation_types`, `register_villager_professions`, `server_about_to_start`, `server_level_event`, `server_started`, `server_starting`, `server_stopped`, `server_stopping`, `server_tick`, `server_tick_rate_changed`, `setting_changed`, `tags_updated`

### `add_attribute_tooltips`

`AddAttributeTooltipsEvent`: the lines that follow a stack's attribute lines
(`ItemStack.addAttributeTooltips`), after the modifiers the stack shows and
`gather_skipped_attribute_tooltips` left in. Push lines to `lines`, each with a colour as
`rgba` packs it (`u32::MAX` keeps the text's own); they land beside the attribute lines
without finding where those end. `shown` is whether the stack's
`minecraft:tooltip_display` shows the attribute modifiers (`shouldShow`); the hook is
asked either way. `player` and `player_entity_id` are the local player's,
`None` for the recipe book's search text, which has none and drops the colours, and for a stack
nested in another's tooltip (a crossbow's loaded projectile); `advanced`
(F3+H) and `creative` (a creative tab's own slot) are the tooltip's `TooltipFlag`.
Asked when lines are built for display, recipe book search or `ItemResource::tooltip`.
Display and resource-query builds skip it when the stack hides its entire tooltip.
Reentrant line queries do not dispatch it.
Client-side, only while a mod listens.
A component deeper than 512 nodes refuses capture or the whole writeback;
no event field is applied if any Text field fails conversion.
Side: client.

```rust
fn add_attribute_tooltips(&self, host: &dyn ClientHost, event: &mut AddAttributeTooltipsEvent<'_>);

pub struct AddAttributeTooltipsEvent {
    pub player: Option < u128 >,
    pub player_entity_id: Option < i32 >,
    pub stack: & 'a ItemStack,
    pub shown: bool,
    pub advanced: bool,
    pub creative: bool,
    pub lines: & 'a mut Vec < (Text , u32) >,
}
```

### `add_pack_finders`

Add discoverable resource or data packs before a repository selects its
packs (`AddPackFindersEvent`). The builder reports the repository's pack
type. Runs at startup and whenever that repository is rediscovered; no
world state is available during startup registration. Disabled native
mods' listeners are skipped from the first startup discovery onwards.
A callback that panics contributes no packs; later callbacks still run.
Side: both.

```rust
fn add_pack_finders(&self, context: &mut dyn PackDiscoveryContext, event: &mut AddPackFindersEvent<'_>);

pub struct AddPackFindersEvent {
    pub packs: & 'a mut dyn mod_api :: PackFinders,
}
```

### `add_server_reload_listeners`

Register server data reload listeners after packs are selected. The
[`ReloadContext`] gives registry access at registration, as
`AddServerReloadListenersEvent.getRegistryAccess` does. Runs every data
load on the owning server thread; world handles, services and
transactions are not present on this context. Existing data-load
callbacks retain their [`DataLoadContext`].
Each listener's `prepare` returns an owned action, consumed once on the
server thread after all prepares succeed.
Registration errors are returned and logged at the call, without stopping
the reload. A panicking registration callback contributes no ordered or
retained listeners or dependencies; unrelated callbacks still run.
Side: server.

```rust
fn add_server_reload_listeners(&self, context: &dyn ReloadContext, event: &mut AddServerReloadListenersEvent<'_>);

pub struct AddServerReloadListenersEvent {
    pub listeners: & 'a mut dyn ServerReloadListeners,
}
```

### `blocks`

Declare blocks in code once at startup on each side, before resources load.
Pass each `mod_api::Block` to `event.register`. The declaration belongs to the
submitting package — in its own namespaces or in a content package it serves
(`served_by`) — and works like `data/<id>/sunrise/block/<path>.json` in a
content mod, including a block item unless disabled with `Block::with_item(false)`.
Duplicate IDs across the host and served layers, and declarations into a
`side = "server"` package's namespace, are refused.
`register` returns a typed `DeclarationError` for invalid IDs or fields.
The game records the refusal and stops startup even if a returning listener ignores it.
A panic discards this listener's declarations and diagnostics without rejecting startup.
Bare block IDs use the submitting mod ID; valid explicit names retain their namespace.
Side: both.

```rust
fn blocks(&self, context: &RegistrationContext, event: &mut BlocksEvent<'_>);

pub struct BlocksEvent {
    mod_id: &'static str,
    refusals: &'a mut Vec<super::parts::DeclarationRefusal>,
    blocks: &'a mut super::parts::DeclarationSink<'a, mod_api :: Block>,
}
```

### `console_line`

Observe an operator-visible log line on a dedicated or integrated server. `level` is
`INFO`, `WARN` or `ERROR`, `thread` names the logging thread, and `message` is the text
without its timestamp, thread or level prefix. Lines from every logging thread are
delivered in order on the server thread at the start of the next server tick. The
tap starts on the first tick with an enabled listener; without one, no log is captured and no
queue is allocated or locked in the idle path. A listener's own log calls are not tapped.
The queue keeps the oldest 4096 lines and discards later ones until it drains. `dropped`
reports the number discarded on the first line of that batch and is zero on all other
lines. `message` keeps its first 8192 bytes and `thread` its first 128, at a character
boundary. A listener cannot change or suppress the log.
Side: server.

```rust
fn console_line(&self, host: &mut dyn ServerHost, event: &mut ConsoleLineEvent<'_>);

pub struct ConsoleLineEvent {
    pub level: & 'a str,
    pub thread: & 'a str,
    pub message: & 'a str,
    pub dropped: u64,
}
```

### `data_pack_files`

The server is assembling its data tables from the world's data packs
(`ReloadableServerResources`): a world is opening, or `/reload` was
run, and the recipes, tags, loot and advancements are built after
this. Push `(path, bytes)` pack files and they join this load. `path`
is the overlay's key, `<kind>/<namespace>:<path>` without `.json`, over
the kinds the tables read: `recipe/mymod:thing`,
`tags/mymod:block/thing`, `loot_table/…`, `advancement/…`,
`trade_set/…`, `villager_trade/…`, `dialog/…`. A file that isn't JSON
is skipped with a warning. Asked once per load on both paths, so this
is where a mod recomputes them.
Contributed files sit below the world's own data packs: a pack's file
for the same path still overrides a mod's. Server-side (the single
player's integrated server included). Listener applies run first. A later reload refusal
preserves the old engine generation, but does not undo callback effects. Contributions
share one list, so a failed file cannot be attributed to a particular mod.
Side: server.

Every mod gets `event.files` in order and may add, change or remove files.

```rust
fn data_pack_files(&self, host: &mut dyn ServerHost, event: &mut DataPackFilesEvent<'_>);

pub struct DataPackFilesEvent {
    pub files: & 'a mut Vec < (String , Vec < u8 >) >,
}
```

### `datapack_sync`

Collect recipe types once the joining player exists, after admission
and before that player's recipes are sent. On reload,
asked once per online player, at most once per player per reload,
before their recipes are re-sent. With nobody online this
hook is not asked. `player` always identifies the recipient.
Configuration tags precede admission. Only this player's Sunrise
client receives the selected recipes; vanilla clients receive nothing
new. Recipes using a vanilla serializer carry the server's resolved
item candidates, not the source's ingredient definitions or bound
predicates. A mod serializer still writes its own recipe content.
An empty answer retains the client's own recipes, or restores
them after an earlier nonempty answer.
Side: server.

Every mod gets `event.recipe_types` in order and may add, change or remove recipe_types.

```rust
fn datapack_sync(&self, host: &mut dyn ServerHost, event: &mut DatapackSyncEvent<'_>);

pub struct DatapackSyncEvent {
    pub player: PlayerRef,
    pub recipe_types: & 'a mut Vec < String >,
}
```

### `difficulty_changed`

The server's difficulty changed, from `from` to `to` (`peaceful`,
`easy`, `normal`, `hard`; NeoForge's `DifficultyChangeEvent`). It is
vanilla's `MinecraftServer.setDifficulty`, which `/difficulty`, a
dedicated server's management and a test environment's difficulty all
go through, and it is told only when the difficulty is another one. It
only hears: the change has already happened. Server-side.
Side: server.

```rust
fn difficulty_changed(&self, host: &mut dyn ServerHost, event: &mut DifficultyChangedEvent<'_>);

pub struct DifficultyChangedEvent {
    pub from: & 'a str,
    pub to: & 'a str,
}
```

### `game_rule_changed`

A server game rule `rule` (`minecraft:keep_inventory`) was set to
`value` (`GameRuleChangedEvent`, from `GameRules.set` with a server:
`/gamerule`, the game rules screen, the management protocol, a test
environment, `server.properties`). `actor` is the `PlayerRef` when a player
caused the change. `level.visit_game_rules(host, &mut visit)` on any server level
visits the available rules, including the new value. Server-side.
Side: server.

```rust
fn game_rule_changed(&self, host: &mut dyn ServerHost, event: &mut GameRuleChangedEvent<'_>);

pub struct GameRuleChangedEvent {
    pub rule: & 'a str,
    pub value: GameRuleValue,
    pub actor: Option < PlayerRef >,
}
```

### `game_shutting_down`

The game process is shutting down, after the client or dedicated server
has stopped. Fires once on the process's game thread on an orderly exit,
with the host for that side. NeoForge's `GameShuttingDownEvent`.
Side: both.

```rust
fn game_shutting_down(&self, host: HostSide, event: &mut GameShuttingDownEvent);

pub struct GameShuttingDownEvent {
}
```

### `mod_container_viewers`

The number of players with the mod container at `pos` of `dimension`
open went from `previous` to `viewers` (vanilla's
`ContainerOpenersCounter`, as a barrel keeps it): 0 to more than 0 is
`onOpen`, back to 0 is `onClose`, any change `openerCountChanged`, so a
block can show itself open while `viewers` is not 0. Incremented
synchronously when a non-spectator opens the menu, decremented when
it closes (including disconnect), and rechecked every five ticks while
open, including copper golems in range. Rechecks also report unchanged
counts. Zero crossings post container_open/container_close game events:
the opening or closing player is the source, none on a recheck.
Server-side; open/close runs with the player's state in place.
Side: server.

```rust
fn mod_container_viewers(&self, host: &mut dyn ServerHost, event: &mut ModContainerViewersEvent<'_>);

pub struct ModContainerViewersEvent {
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub viewers: u32,
    pub previous: u32,
}
```

### `mod_mismatch`

A saved mod list (code and content mods) was read while opening a world. Fires
when a nonempty list exists, changed or unchanged, never when the lists are absent
or empty (an empty saved list counts as absent), once per open.
Versions use the loader's comparison; minecraft is excluded. Newly added mods
are not differences. Call [`ModMismatchEvent::mark_resolved`] with a mismatched
mod id to mark a migration; the first resolving listener is recorded and earlier
markers cannot be removed or overwritten.
When a saved mod is no longer loaded, it fires before the world opens, on the
side that asks (the client in singleplayer, the dedicated server), and a
resolved id is taken off the question; otherwise it fires on the opening
server before world-state restoration, after preparation.
Side: both.

```rust
fn mod_mismatch(&self, host: HostSide, event: &mut ModMismatchEvent<'_>);

pub struct ModMismatchEvent {
    pub(super) mod_id: &'static str,
    pub mismatches: & 'a [mod_api :: ModMismatch],
    pub(super) resolved: & 'a mut Vec < mod_api :: ModMismatchResolution >,
}
```

### `register`

Once, at startup: attach this mod's parts (`let shaft = r.block_key("mymod:shaft"); r.block_part(shaft, Shaft)`).
If this callback panics, its pending registrations are discarded and its recorded refusals are logged.

```rust
fn register(&self, r: &mut dyn Registrar, cx: &RegistrationContext);
```

### `register_cauldron_fluid_content`

Say which fluid, and how much, one of your cauldron blocks holds (NeoForge
`RegisterCauldronFluidContentEvent`), so the fluid capability (`FLUIDS`) fills and
drains it as it does vanilla's water and lava cauldrons. Asked once the block registry
is resolved, before any world opens, and again on a resource reload. Give
`event.contents.register(block, fluid, total, level)` the block and fluid keys your
`register` hook requested, the millibuckets the cauldron holds when full, and the name
of its integer level property, or none for a cauldron only ever full. The engine
refuses, with one logged warning naming both sides, a block that already has a content,
a fluid that already has a cauldron, an unknown block or fluid, a level property the
block lacks or that isn't an integer, and a total of 0 or one that doesn't divide
evenly by the levels; the rest of a mod's contents still apply.
If this listener panics or a phase call is refused, none of its registrations take effect.
Side: server.

```rust
fn register_cauldron_fluid_content(&self, context: &RegistrationContext, event: &mut RegisterCauldronFluidContentEvent<'_>);

pub struct RegisterCauldronFluidContentEvent {
    pub contents: & 'a mut dyn CauldronFluidContents,
}
```

### `register_cauldron_interaction`

Register cauldron item interactions, by exact item or by item tag, on both sides before
snapshot publication. Vanilla dye tags take precedence, then item tags in registration
order, then exact items; registering the same key again overwrites the entry in place.
Registered callbacks run on the server through [`Interaction::interact`]. A panic or phase
refusal discards that listener's entries, including queued registrations to all
dispatchers, before the next listener runs.
Side: both.

```rust
fn register_cauldron_interaction(&self, context: &RegistrationContext, event: &mut RegisterCauldronInteractionEvent<'_>);

pub struct RegisterCauldronInteractionEvent {
    pub interactions: & 'a mut dyn CauldronInteractions,
}
```

### `register_commands`

The commands native mods add to the server's command tree: push each usage with
its executor attached by [`Command::executes`]. Asked whenever the server builds
its command tree, as the reference loader's
`Commands` does: when a world opens (a dedicated server, a LAN host, single player's
server thread), before its functions load, so a function line may name your command;
on each `/reload` and data pack change, so a command you stop pushing is refused by the
next functions loaded; and after a mod calls `host.commands().refresh_commands()`.
Every player's chat box completes them as vanilla's, within their level. A usage
under a root vanilla owns merges into it, as `RegisterCommandsEvent` registers into
vanilla's `CommandDispatcher` (Brigadier's `CommandNode.addChild`): vanilla's usages and
permissions stay, the mod's children are added beside them, and an executor at a vanilla
node replaces vanilla's (see [`Command`]). A lower-level child opens traversal through a
prefix without changing that prefix's own execution permission. When accepted usages
execute at the same node (including optional prefixes), each later accepted registration
overwrites that node's executor (matching Brigadier's `CommandNode.addChild`, which sets
`child.command = node.getCommand()`) together with Sunrise's paired execution permission
level for that node. Only that node's executor runs, attributed to its mod; if the
owner is disabled, execution is refused rather than handed to another mod.
Clients get the command tree, not executors. An argument's kind is one
of `word`, `string` (a word or a quoted phrase), `text`, `integer`, `integer(min,max)`,
`long`, `long(min,max)`, `number`, `boolean`, `player`, `item`, `block_pos`, `vec3` and `vec2`,
or a command argument type a mod
registered (`Registrar::register_command_argument`), named by its namespaced id.
Side: server.

Each mod receives its own empty `event.commands` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_commands(&self, host: &mut dyn ServerHost, event: &mut RegisterCommandsEvent<'_>);

pub struct RegisterCommandsEvent {
    pub commands: & 'a mut Vec < mod_api :: CommandRegistration >,
}
```

### `register_configuration_tasks`

Append tasks for this connecting profile, on the server thread after the
built-in configuration steps. Runs for every peer, including vanilla.
The profile has no player handle yet. Use `event.connection.has_channel`
to check what the peer negotiated and `event.register(task)` to give this
connection an owned task. Tasks start in registration order, including tasks of the same
type, and can finish, wait or fail this peer.
A panic while reading a task's type refuses admission and disables that task implementation
for its mod. If a registration listener itself panics, only its staged tasks, diagnostic
and journaled writes are discarded. Other listeners still configure the same peer, and
the panicking registration listener is skipped for later peers.
Delayed tasks complete via `IPayloadContext::finish_configuration_task`
with their task type from either a server main-thread or network-thread
configuration payload handler.
There is no task timeout: answering keep-alives can hold configuration
indefinitely. A silent or disconnected connection still ends normally.
Side: server.

```rust
fn register_configuration_tasks(&self, host: &mut dyn ServerHost, event: &mut RegisterConfigurationTasksEvent<'_>);

pub struct RegisterConfigurationTasksEvent {
    pub connection: mod_api :: ConfigurationConnection,
    pub player: u128,
    pub name: & 'a str,
    pub(super) registration: & 'a mut mod_api :: __private :: ConfigurationTaskRegistration,
}
```

### `register_enchantment_effects`

Register codecs in the enchantment value and entity effect type registries.
Selected definitions bind their named codec once during resource loading.
The decoded effect runs at its component's stage, not as a global hit listener.
A refusing or panicking registration callback publishes none of its codecs.
Side: server.

```rust
fn register_enchantment_effects(&self, context: &RegistrationContext, event: &mut RegisterEnchantmentEffectsEvent<'_>);

pub struct RegisterEnchantmentEffectsEvent {
    pub effects: & 'a mut dyn EnchantmentEffects,
}
```

### `register_game_tests`

Register namespaced test functions before the world's test definitions load.
Each function runs with a ServerHost once per attempt in the real test level.
The runner retains ownership of retries, timeout and completion.
A listener that panics or incurs a phase refusal publishes neither its definitions
nor its functions.
Side: server.

```rust
fn register_game_tests(&self, host: &dyn Host, event: &mut RegisterGameTestsEvent<'_>);

pub struct RegisterGameTestsEvent {
    pub functions: & 'a mut dyn GameTests,
}
```

### `register_json_animation_types`

Register the custom animation targets and interpolations a mod adds for keyframe animation
files to name (NeoForge's `RegisterJsonAnimationTypesEvent`). Asked once at start on the
client, before resources load. Use [`RegisterJsonAnimationTypesEvent::register_target`] and
[`RegisterJsonAnimationTypesEvent::register_interpolation`] to bind each identifier directly
to its callbacks. Any valid `<namespace>:<path>` identifier (including `minecraft:`) is
accepted; duplicates and collisions with the built-in targets (`minecraft:position`,
`minecraft:rotation`, `minecraft:scale`) or built-in interpolations (`minecraft:linear`,
`minecraft:catmullrom`) are rejected as registration errors.
Side: client.

```rust
fn register_json_animation_types(&self, context: &RegistrationContext, event: &mut RegisterJsonAnimationTypesEvent<'_>);

pub struct RegisterJsonAnimationTypesEvent {
    pub(super) types: & 'a mut Vec < JsonAnimationTypeRegistration >,
}
```

### `register_villager_professions`

Declare villager professions once per mod load, before world admission.
The engine resolves every reference atomically with the owning resource tables.
Vanilla replacement and overlapping custom acquisition POIs are refused.
NeoForge adds a profession through `RegisterEvent` on `Registries.VILLAGER_PROFESSION`;
this hook declares it as data, so only the registration moment corresponds.
If this listener panics or a phase call is refused, none of its registrations take effect.
Side: server.

```rust
fn register_villager_professions(&self, context: &RegistrationContext, event: &mut RegisterVillagerProfessionsEvent<'_>);

pub struct RegisterVillagerProfessionsEvent {
    pub professions: & 'a mut dyn VillagerProfessions,
}
```

### `server_about_to_start`

The server is about to open its worlds: nothing of the world is
loaded yet (NeoForge's `ServerAboutToStartEvent`, "called before the
server begins loading anything"). Vanilla's `MinecraftServer.loadLevel`
start. Server-side: the single player server thread once Play is
pressed, a dedicated server after its listener has bound. A bind
failure skips this event and still reaches `server_stopped`. On a successful
open this is followed by `level_load`, `server_starting`, and
`server_started`; a failed open skips `server_starting`,
`server_started`, and `server_stopping`, still runs `stopServer`
teardown (`level_unload` for opened levels), and reaches
`server_stopped`. `dedicated` tells a dedicated server from the single
player one.
Side: server.

```rust
fn server_about_to_start(&self, host: &mut dyn ServerHost, event: &mut ServerAboutToStartEvent);

pub struct ServerAboutToStartEvent {
    pub dedicated: bool,
}
```

### `server_level_event`

A level event is about to go out from the server (`ServerLevel.levelEvent` and
`globalLevelEvent`): event `id` (1000s are sounds, 2000s particles, 3000s other effects)
at `pos` in level `dimension`, with its `data`. `global` is a global event (the wither's
spawn 1023, the dragon's death 1028, an End portal opening 1038), sent to every player
while the `global_sound_events` rule is on; otherwise it goes to the players within 64
blocks in that level, as a plain event. Set `canceled` and it goes to nobody: no
`ClientboundLevelEventPacket` is sent, and the world's own player neither hears nor sees
it. To narrow an event instead, cancel it and play your own sound for the players you
choose (`PlayerRef::play_sound`) or near the position (`LevelRef::play_sound`). Asked
for every level event the server sends, the game's and mods' alike (`LevelRef::level_event`
and `global_level_event`), so check `id` first. Server-side. NeoForge has no event for
this.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn server_level_event(&self, host: &mut dyn ServerHost, event: &mut ServerLevelEventEvent<'_>) -> Flow;

pub struct ServerLevelEventEvent {
    pub dimension: & 'a str,
    pub id: i32,
    pub pos: [i32 ; 3],
    pub data: i32,
    pub global: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `server_started`

The server has opened its worlds and is about to run its tick loop
(NeoForge's `ServerStartedEvent`): every level is loaded, no player has
joined, and the first tick has not run. The integrated server's initial
world save has completed before `server_starting` and this notice. It
saves the world, not an already joined player. Fired once per successful
open; failed startup skips it but still reaches `server_stopped`.
A listener panic does not undo the initial save or fail startup. It
discards that callback's journaled server writes, including nested
commits, but not effects made outside the Host transaction journal.
`dedicated` distinguishes a dedicated from an integrated server.
Side: server.

```rust
fn server_started(&self, host: &mut dyn ServerHost, event: &mut ServerStartedEvent);

pub struct ServerStartedEvent {
    pub dedicated: bool,
}
```

### `server_starting`

Fired once on both dedicated and integrated servers after configured
world and level loading (`level_load`), adopted datapack and text setup,
spawn preparation, and the initial world save, before `server_started`
and before accepting play (matching NeoForge's `ServerStartingEvent` at
the end of `DedicatedServer.initServer` and `IntegratedServer.initServer`).
Does not fire if startup fails before that point; a failed startup still
runs teardown and reaches `server_stopped`.
Side: server.

```rust
fn server_starting(&self, host: &mut dyn ServerHost, event: &mut ServerStartingEvent);

pub struct ServerStartingEvent {
    pub dedicated: bool,
}
```

### `server_stopped`

Fired once at the end of server teardown (NeoForge's
`ServerStoppedEvent` via `ServerLifecycleHooks.handleServerStopped`),
after `stopServer` completes (network admission stop, player save and
disconnect, final world save for an adopted world, per-level close and
`level_unload` when the save and level close succeed, and storage
release), on both integrated and dedicated servers. Always fires once
`runServer` enters, even when startup failed (including a dedicated TCP
port bind failure before `server_about_to_start`), the tick loop errored
or panicked, the final save failed, or a shutdown listener panicked.
This is the place for a mod to join its own threads and flush what it keeps: the
server thread waits for each listener to return before it finishes shutting down.
The world's session is already retired here, whether or not the final save
succeeded, so nothing here can read or write the world; on an orderly stop `server_stopping`
is the place for that, and it is not fired after a failed tick or a panic.
The world's Server configs are still loaded; `config_unloading`
follows this event.
Failed opens save only worlds already adopted by the server (the
prepared level is installed; the session lock alone is not adoption).
Side: server.

```rust
fn server_stopped(&self, host: &mut dyn ServerHost, event: &mut ServerStoppedEvent);

pub struct ServerStoppedEvent {
    pub dedicated: bool,
}
```

### `server_stopping`

Fired once at the start of an orderly server shutdown (NeoForge's
`ServerStoppingEvent` in `MinecraftServer.runServer`, after the tick
loop exits normally and before `stopServer`), before network shutdown,
player disconnect and save, final world save, level unloads, and
`server_stopped`. Worlds are still loaded and players are still
connected so a mod can save its own data or notify them. The shutdown waits
for each listener, so one that blocks here delays the world save and the player
disconnects: keep it short, and put joins and flushes of the mod's own threads in
`server_stopped`. Not fired on a
failed startup or when the tick loop exits with an error or panic: those
paths jump directly to `stopServer` teardown and `server_stopped`.
Side: server.

```rust
fn server_stopping(&self, host: &mut dyn ServerHost, event: &mut ServerStoppingEvent);

pub struct ServerStoppingEvent {
    pub dedicated: bool,
}
```

### `server_tick`

The authoritative server tick's phases: `ServerTickStart` before any
level is ticked (NeoForge's `ServerTickEvent.Pre`), `ServerTickEnd`
after the last (`.Post`). Runs on integrated and dedicated servers only.
To read a loaded block, resolve the dimension with `host.level(dimension)`
and call `level.block_state(host, pos)` on the returned handle. A paused
pass fires nothing; a frozen world carries `world_running` false except
during a requested step. `host.server_has_time()` says whether optional
work still fits before the next tick is due (`ServerTickEvent.hasTime`).
Side: server.

```rust
fn server_tick(&self, host: &mut dyn ServerHost, event: &mut ServerTickEvent<'_>);

pub struct ServerTickEvent {
    pub context: & 'a LifecycleContext,
    pub phase: ServerTickPhase,
}
```

### `server_tick_rate_changed`

`MinecraftServer.onTickRateChanged`, before the server adjusts its autosave wait. Runs
after every successful tick-rate write, including an equal value, before the server sends
the resulting clock state. Also runs when a `/tick sprint` ends: on its own, by
`/tick sprint stop` or by `/tick freeze`. Read the current rate with `host.tick_stats()`.
Server-only: a client receiving the rate or reporting a sprint does not fire it.

Calling `host.set_tick_rate` from a listener still writes the rate; nested dispatch skips
callbacks for this hook already running on this thread. A panicking callback is logged
with the mod's ID, shown in an error toast and disabled for the session. Phase and
reentry refusals are logged each time without disabling the callback. A failure does
not undo other writes the listener made. NeoForge has no counterpart.
Side: server.

```rust
fn server_tick_rate_changed(&self, host: &mut dyn ServerHost, event: &mut ServerTickRateChangedEvent);

pub struct ServerTickRateChangedEvent {
}
```

### `setting_changed`

A registered setting changed through a typed write, Options > Mods, or a settings reload.
Runs on the side that changed the value, after publishing it. Only the setting's owner
hears it. `value` is the new value. The
listener gets a read-only [`Host`](crate::Host): the write that caused the notice is
already committed, and a listener that wrote its own key from here would notify itself
without end. Make a follow-up write from the callback that made the first one.
Side: both.

```rust
fn setting_changed(&self, host: &dyn Host, event: &mut SettingChangedEvent<'_>);

pub struct SettingChangedEvent {
    pub mod_id: & 'a str,
    pub key: & 'a str,
    pub value: SettingValue,
}
```

### `tags_updated`

Tags changed, and what depends on them should be rebuilt (NeoForge's
`TagsUpdatedEvent`); `cause` says how. The place to drop caches
derived from the data and to rebind what depends on it.

`ServerDataLoad`: the server's data tables are built. The recipes,
tags, loot and advancements of the world's data packs, and the files
mods added through `data_pack_files`, are what the helpers read
from now on. `reload` is false on a world's first open, before its
chunks and players are loaded, and true after `/reload` rebuilt them,
once the players were sent the new data. Fires on the server, the
single player's integrated server included.

`ClientPacketReceived`: a client applied the block, item and fluid
tags its server sent, and the `tags()` service reads them from now on.
Fires once at login, for configuration's tags, and once for each update in play, on the game
thread. `integrated_server` is true in single player, where both
causes fire: `cause.should_update_static_data()` is then false here,
so that data the two threads share is updated once, on the server.

Receives a [`ReloadContext`] for published data queries; world handles and
transactions are not present on this context.
Side: both.

```rust
fn tags_updated(&self, context: &dyn ReloadContext, event: &mut TagsUpdatedEvent);

pub struct TagsUpdatedEvent {
    pub cause: mod_api :: TagsUpdateCause,
}
```
