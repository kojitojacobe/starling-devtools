# Métodos do host (parte 1/4): advancements … draw

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: estes são os métodos chamados direto no host do hook (`host.metodo(...)`), por área.
`*Host` vale nos dois lados (leitura), `*ServerHost` só com `&mut dyn ServerHost`, `*ClientHost` só no
cliente. Métodos de um objeto específico ficam nos handles (pasta `Handles/`).

Áreas neste arquivo: advancements, audio, block_entities, block_states, boss_bars, client_input, client_narrator, client_options, client_render, client_text, client_view, config, configuration_tasks, datafix, displays, draw

## `AdvancementsServerHost` (advancements)

The server host's methods of the `advancements` area, implemented by the game and reached through [`ServerHost`].

### `advancement`

Side: server.
`ServerAdvancementManager.get(id)`: the loaded advancement `id`, from the
set the last data-pack load or `/reload` built (loaded on first use).
None when no advancement has that id.

```rust
fn advancement(&mut self, id: &Identifier) -> Option<AdvancementInfo>;
```

## `AudioClientHost` (audio)

Audio streams and microphone capture for [`crate::ClientHost`]. Streams use a pool separate from vanilla's
sound instances, fire no sound hooks and require a mod call on a live client from setup
onward. The mixer resamples to the output's rate and applies the stream's volume, category
and master gain, `muffle_sounds`, and the position and linear range fade for spatial mono.
Muted streams still advance. Keep the returned handle for as long as playback
should continue; dropping it stops the stream.

### `microphone_devices`

Side: client.
Lists the client's available audio input devices, each with a distinct opaque selector
([`MicDevice::id`]) and a human-readable display label ([`MicDevice::label`]). Returns an
empty list when no input devices exist or client audio capture is disabled. An individual
inaccessible endpoint does not hide other available inputs. On macOS, listing does not
request microphone permission.

Refuses with [`MicRefusal::OnServer`] on a server, [`MicRefusal::OsDenied`] if OS permissions
block enumeration or leave no listable inputs, [`MicRefusal::Unavailable`] outside client
setup or later, [`MicRefusal::Busy`] if probing reports a busy device with no available
inputs, or [`MicRefusal::DeviceFailed`] if device enumeration fails.

```
use mod_api::{ClientHost, MicDevice, MicRefusal};

fn list(host: &dyn ClientHost) -> Result<Vec<MicDevice>, MicRefusal> {
    host.microphone_devices()
}
```

```rust
fn microphone_devices(&self) -> Result<Vec<MicDevice>, MicRefusal>;
```

### `open_audio_stream`

Side: client.
Gives the mixer a native source of interleaved signed 16-bit PCM, like NeoForge's
`SoundInstance.getStream`. The mixer takes ownership and calls [`AudioStream::read`]
serially on the output's shared worker as it needs frames, with no `Host` or world borrow.
The device callback requests PCM but never calls or waits for the source. Returning `0`
signals EOF so already-queued frames drain before playback stops; return `n > 0` without
writing to the zeroed buffer for temporary silence. An async or network producer bridges
through its own nonblocking buffer inside [`AudioStream::read`].

Refuses with [`AudioRefusal`] when playback is unavailable, the spec is invalid, a stream
limit is reached, or the pull worker cannot take the source.

```
use mod_api::{AudioStream, SoundSource, StreamSpec};
# use mod_api::{AudioRefusal, AudioStreamRef, ClientHost};

struct Clip(std::vec::IntoIter<i16>);
impl AudioStream for Clip {
    fn read(&mut self, pcm: &mut [i16]) -> usize {
        let mut frames = 0;
        for (out, sample) in pcm.iter_mut().zip(self.0.by_ref()) {
            *out = sample;
            frames += 1; // One sample per frame in this mono stream.
        }
        frames // 0 signals EOF.
    }
}

# fn open(host: &dyn ClientHost, samples: Vec<i16>) -> Result<AudioStreamRef, AudioRefusal> {
let spec = StreamSpec::new(SoundSource::Music, 1, 48_000);
host.open_audio_stream(&spec, Box::new(Clip(samples.into_iter())))
# }
```

```rust
fn open_audio_stream(&self, _spec: &StreamSpec, _source: Box<dyn AudioStream>, ) -> Result<AudioStreamRef, AudioRefusal>;
```

### `open_microphone`

Side: client.
Opens live PCM capture from the system default or selected input device directly on the
client. Returns a client-local [`MicRef`] readable from any thread off the OS audio
callback: [`MicRef::read`] writes only validated whole interleaved signed 16-bit PCM frames
from a bounded [`MIC_RING_MAX_MS`] ms ring that drops the oldest frames on overflow,
leaving any unreturned suffix untouched and returning `0` immediately on concurrent reader
contention. Calling [`MicRef::close`] or dropping the handle stops capture and waits for
the stream's teardown thread to release the OS input device before returning; a backend
device error also releases the OS stream promptly without waiting for `close`, drop, or a
tick. The engine never records or transmits captured audio. On macOS, opening a matching
input can wait for the operating system's first microphone permission decision, before
probing the input configuration. A label matching only an output does not request
microphone permission.

Refuses with [`MicRefusal`] when called on a server, outside client setup or later, with
an invalid [`MicSpec`], when the OS denies permission or prevents checking the selected
input, when an input vanished, when discovery cannot establish a unique label match,
or when no matching device can be opened.

```
use mod_api::{ClientHost, MicRef, MicRefusal, MicSpec};

fn open(host: &dyn ClientHost) -> Result<MicRef, MicRefusal> {
    host.open_microphone(&MicSpec::new(1, 48_000))
}

// On any thread: read whole interleaved frames without blocking on a tick or callback.
fn drain(mic: &MicRef, pcm: &mut [i16]) -> usize {
    mic.read(pcm) as usize
}
```

```rust
fn open_microphone(&self, _spec: &MicSpec) -> Result<MicRef, MicRefusal>;
```

## `BlockEntitiesHost` (block_entities)

The host's methods both sides share of the `block_entities` area, implemented by the game and reached through [`Host`].

### `block_entity`

Side: both.
Find a block entity in a loaded chunk of an open level, or on a client in
the level it shows. Tick and menu callbacks keep the entity resident and readable until removal.

```rust
fn block_entity(&self, level: LevelRef, pos: [i32;3]) -> Option<BlockEntityRef>;
```

### `block_entity_identity`

Side: both.
The handle [`BlockEntitiesHost::block_entity`] gives, and also for a block entity
temporarily taken out by an engine operation. Its identity and attachments stay in place,
so its Part state (`BlockEntityPartState`) can still check its handle even though
data reads find nothing until the row is put back.

```rust
fn block_entity_identity(&self, level: LevelRef, pos: [i32;3]) -> Option<BlockEntityRef>;
```

## `BlockStatesHost` (block_states)

The host's methods both sides share of the `block_states` area, implemented by the game and reached through [`Host`].

### `block_item`

Side: both.
`Block.asItem`: the block's item identity, including air for a block with
no item; None if either resolved identity is unavailable.

```rust
fn block_item(&self, block: BlockKey) -> Option<ItemKey>;
```

### `block_state_default`

Side: both.
The default state of the resolved `block` key:
`Block.defaultBlockState`, the one a block takes when nothing else
says. None for an unknown block.

```rust
fn block_state_default(&self, block: BlockKey) -> Option<BlockState>;
```

### `block_state_id`

Side: both.
The state `name` names, read as `/setblock` reads a block
(`BlockStateParser.parseForBlock`): `minecraft:oak_stairs[facing=east]`,
`stone` for `minecraft:stone`, the properties left out at their
default. Returns an owned block key and canonical local ordinal, never
vanilla's numeric `Block.getId`. None for an unknown block,
a property it doesn't have or a value it can't take, or block NBT
(`{...}`); and, as `/setblock`'s argument, for anything after the
block.

```rust
fn block_state_id(&self, name: &str) -> Option<BlockState>;
```

### `block_state_string`

Side: both.
The state `state` as `/setblock` takes it back
(`BlockStateParser.serialize`): its block, then each property in
name order, `minecraft:oak_stairs[facing=east,half=bottom,...]`, or
the block alone for one with no properties. None for an unknown key
or local ordinal; an invalid value never falls back to air.

```rust
fn block_state_string(&self, state: BlockState) -> Option<String>;
```

### `fluid_key`

Side: both.
Resolve a registered fluid identifier.

```rust
fn fluid_key(&self, id: &str) -> Option<FluidKey>;
```

### `item_block`

Side: both.
The block `item` places (`BlockItem.getBlock`, as `Block.byItem` reads
it): `minecraft:wheat_seeds` places `minecraft:wheat`, and a
standing/wall item places its standing block, not the wall variant.
None for an item that places no block, and for an unknown item.

```rust
fn item_block(&self, item: ItemKey) -> Option<BlockKey>;
```

### `item_crafting_remainder`

Side: both.
`Item.getCraftingRemainder`: Sunrise currently stores the remainder's
item id, so the result is a single plain stack.

```rust
fn item_crafting_remainder(&self, stack: &ItemStack) -> Option<ItemStack>;
```

## `BossBarsServerHost` (boss_bars)

The server host's methods of the `boss_bars` area, implemented by the game and reached through [`ServerHost`].

### `boss_bar`

Side: server.
An existing custom boss bar by id (`minecraft:` when no namespace), or
None. Saved bars are there from the world's start, as vanilla's
`CustomBossEvents`. Boss bars of mobs and raids are not custom boss
events.

```rust
fn boss_bar(&self, id: &str) -> Option<BossBarRef>;
```

### `boss_bars`

Side: server.
Every custom boss bar, in the order `/bossbar list` shows them.

```rust
fn boss_bars(&self) -> Vec<BossBarRef>;
```

### `create_boss_bar`

Side: server.
`/bossbar add`: a new bar, visible, white, `progress`, at 0 of 100, with
nobody added. None if the id is taken or invalid, or outside a server.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
fn create_boss_bar(&mut self, id: &str, name: Text, ) -> Result<Option<BossBarRef>, TextFormError>;
```

## `ClientInputClientHost` (client_input)

The client host's methods of the `client_input` area, implemented by the game and reached through [`crate::ClientHost`].

### `clipboard_text`

Side: client.
The clipboard's text (`KeyboardHandler.getClipboard`), empty when it holds none.
Works from any client callback (a tick, a frame, a payload handler, an input event, a
screen hook), as vanilla's `KeyboardHandler`; None only without a native window (a
server or a headless host).

```rust
fn clipboard_text(&self) -> Option<String>;
```

### `confirm_link`

Side: client.
Opens the link confirmation over whatever screen is open (`ConfirmLinkScreen.confirmLinkNow`).
Yes hands `uri` to the desktop's browser (`Blaze3D.openUri`); Copy to Clipboard copies it;
every answer returns to the screen that was open. The player's answer is the consent, so no
input event is needed: a tick or a payload handler may call it. `trusted` only changes the
prompt, as vanilla's argument does: untrusted shows `chat.link.confirm`, the
`chat.link.warning` line and Yes / Copy to Clipboard / No; trusted shows
`chat.link.confirmTrusted`, no warning line and Open in Browser / Copy to Clipboard / Cancel.
The chat's Web Links and Prompt on Links options gate chat click events only and do not
apply. Only http and https URIs are accepted, as `Util.parseAndValidateUntrustedUri` does
(the scheme in any case); anything else returns [`OpenLinkError::Invalid`] and opens
nothing. Returns [`OpenLinkError::Unavailable`] without a native window (a server or a
headless host). A screen hook that cancels the prompt's opening leaves it unopened, as
for any screen.

```rust
fn confirm_link(&mut self, uri: &str, trusted: bool) -> Result<(), OpenLinkError>;
```

### `cursor`

Side: client.
Where the mouse is, in GUI pixels.

```rust
fn cursor(&self) -> [f32;2];
```

### `inject_char`

Side: client.
Injects a committed Unicode character into the open screen through vanilla's character
entry point (`KeyboardHandler.charTyped`). Returns `false` without dispatching when no
screen is open or `ch` is `'\0'`.

```rust
fn inject_char(&mut self, ch: char) -> bool;
```

### `inject_key`

Side: client.
Injects a keyboard press, repeat, or release through vanilla's keyboard entry point
(`KeyboardHandler.keyPress`). `key` is a vanilla physical key name such as
`"key.keyboard.escape"`, `"key.keyboard.tab"`, or `"key.keyboard.down"`; `modifiers` uses
GLFW's modifier bits (shift 1, control 2, alt 4, super 8) and is held only for the
duration of this call. Returns `false` without dispatching for an unknown key name or
outside a client host.

```rust
fn inject_key(&mut self, key: &str, action: KeyAction, modifiers: ClientModifiers) -> bool;
```

### `inject_pointer_button`

Side: client.
Injects a mouse button press or release (`MouseHandler.onButton`) at the current pointer
position. `button` uses GLFW's mouse button index (`0` left, `1` right, `2` middle,
`3` back, `4` forward), and `modifiers` is held only for the duration of this call.
Returns `false` without dispatching for an unsupported button index or outside a client
host.

```rust
fn inject_pointer_button(&mut self, button: i32, pressed: bool, modifiers: ClientModifiers, ) -> bool;
```

### `inject_pointer_move`

Side: client.
Injects a pointer move (`MouseHandler.onMove`) to GUI pixel coordinates `(x, y)`.
Returns `false` without dispatching if either coordinate is not finite or outside a client
host.

```rust
fn inject_pointer_move(&mut self, x: f32, y: f32) -> bool;
```

### `inject_scroll`

Side: client.
Injects a mouse-wheel scroll (`MouseHandler.onScroll`) delivered at GUI pixel `(x, y)`
with line deltas `(dx, dy)` without disturbing the resting cursor position. Returns
`false` without dispatching if any argument is not finite or outside a client host.

```rust
fn inject_scroll(&mut self, x: f32, y: f32, dx: f32, dy: f32) -> bool;
```

### `is_mouse_grabbed`

Side: client.
Whether the window holds the pointer (`MouseHandler.isMouseGrabbed`): true while the
player looks around in a world, false with a screen open or the window released.

```rust
fn is_mouse_grabbed(&self) -> bool;
```

### `last_input_type`

Side: client.
What the player used last to navigate a screen (`Minecraft.getLastInputType()`).

```rust
fn last_input_type(&self) -> InputType;
```

### `millis`

Side: client.
Milliseconds on the game's own clock (`Util.getMillis`), counting from the game's start:
what a text field's cursor blinks by and what tells a double click from two clicks.
Only differences between two readings mean anything.

```rust
fn millis(&self) -> u64;
```

### `mod_key_mapping`

Side: client.
Resolve `owner`'s registered mapping `id` once after registration, usually in `client_setup`.
Keep the handle for subsequent calls; save the owner and id, not the handle. Any mod can
resolve, read, rebind or reset any registered mapping.
Returns [`ModKeyRefusal::NotRegistered`] for an unknown owner or id and
[`ModKeyRefusal::Unavailable`] when there is no client backend in this host.

```rust
fn mod_key_mapping(&self, owner: &str, id: &str) -> Result<ModKeyMappingRef, ModKeyRefusal>;
```

### `modifiers`

Side: client.
The current window modifier keys in the same GLFW encoding as input hooks.
Cleared when the window loses focus; available even outside a world.

```rust
fn modifiers(&self) -> ClientModifiers;
```

### `open_path`

Side: client.
Hands `path` to the desktop's handler at once, with no confirmation (`Blaze3D.openPath`):
a folder opens in the default file manager, a file in the program the system assigns it.
The path comes from the mod; no input event is needed. A path that does not exist returns
[`OpenPathError::NotFound`] and starts no process; any other failure of the system's
call returns [`OpenPathError::Failed`] with its text. Returns [`OpenPathError::Unavailable`]
without a native window (a server or a headless host).

```rust
fn open_path(&self, path: &std::path::Path) -> Result<(), OpenPathError>;
```

### `playing`

Side: client.
Playing, with nothing over the world: in-game keys and camera effects apply.

```rust
fn playing(&self) -> bool;
```

### `right_click_delay`

Side: client.
`Minecraft.rightClickDelay`: the client ticks before a held use key uses again. Each use
(`startUseItem`) sets it to 4, the client tick counts it down by one, and a held use key
uses again when it reads 0. None outside a client world.

```rust
fn right_click_delay(&self) -> Option<u32>;
```

### `set_clipboard_text`

Side: client.
Puts `text` on the clipboard (`KeyboardHandler.setClipboard`) from any client
callback, as `clipboard_text` reads it. False, with nothing copied, only without a
native window (a server or a headless host); empty text is ignored and leaves the
clipboard unchanged, as vanilla's.

```rust
fn set_clipboard_text(&self, text: &str) -> bool;
```

### `set_mouse_grabbed`

Side: client.
Grabs or releases the pointer as `MouseHandler.grabMouse` and `releaseMouse` do.
Grabbing does nothing when the window is inactive or already holds the pointer, with no
player in a world, while connecting or loading, or on the death screen (where
`setScreen(null)` does not return to the world); otherwise it closes the open screen
(`setScreen(null)`, a container's menu with it) and takes the pointer, with the
checks the game's own grab has: a screen a mod kept open, a prompt, a dialog and a
LAN guest's action leave it released. Releasing does nothing when the pointer is not
grabbed. A release in a world is undone by the player's next click in it, as vanilla's
is (`MouseHandler.onButton`). Does nothing on a host without a client window.

```rust
fn set_mouse_grabbed(&mut self, grabbed: bool);
```

### `set_os_cursor_hidden`

Side: client.
Requests that the operating system cursor be hidden (`hidden = true`) or shown again
(`hidden = false`) while the pointer is not grabbed (`MouseHandler.grabMouse` /
`releaseMouse`). Grabbing the pointer always hides the OS cursor regardless of this flag.
Returns `false` outside a client host.

```rust
fn set_os_cursor_hidden(&mut self, hidden: bool) -> bool;
```

### `set_right_click_delay`

Side: client.
Sets `Minecraft.rightClickDelay` to `ticks`, as a mod that changes how fast a held use
key repeats does after a use: 0 lets the held key use again on the next client tick's key
step, a larger value waits longer. The next use sets it back to 4. It changes only this
client's timing: the server checks every use packet as it always does. Unlike vanilla's
`int`, it can't be negative. False, changing nothing, outside a client world.

```rust
fn set_right_click_delay(&mut self, ticks: u32) -> bool;
```

### `vanilla_key_mapping`

Side: client.
Resolve a vanilla mapping name such as `key.jump`, not a binding name such as
`key.keyboard.space`. Keep the handle for subsequent reads and writes. An unknown name returns
[`MappingError::Unknown`]; a host or phase without client input returns
[`MappingError::Unavailable`].

```rust
fn vanilla_key_mapping(&self, name: &str) -> Result<VanillaKeyMappingRef, MappingError>;
```

## `ClientNarratorClientHost` (client_narrator)

Lines a client mod hands the player's narrator (`Minecraft.getNarrator()`).

### `narrate`

Side: client.
Has the narrator say `text` as a system message, through the same
`GameNarrator` the game's own narration uses: `Narration::Now` is
`saySystemNow` (cuts off what is being said), `Narration::Queued` is
`saySystemQueued`. The player's Narrator option, the voice volume and
the narrator's log of recent lines apply as to vanilla's lines. The
text is the component's plain string (`Component.getString`) in the
current language, bounded only by the component's own form limits.
Nothing reaches the server. Refused with nothing said, by name, as
[`NarrateError`] lists: an empty line, the option Off or Chat only, or
no speech. Available from client setup onward.

```rust
fn narrate(&mut self, text: &Text, when: Narration) -> Result<(), NarrateError>;
```

## `ClientOptionsClientHost` (client_options)

The client host's methods of the `client_options` area, implemented by the game and reached through [`crate::ClientHost`].

### `apply_render_controls`

Side: client.
Apply a sparse update to user-adjustable renderer controls, persisting to
`sunrise-graphics.txt` and applying live renderer effects without touching `None` fields.

```rust
fn apply_render_controls(&mut self, change: &RenderControlsChange);
```

### `apply_vanilla_video_options`

Side: client.
Apply a sparse update to persistent vanilla video options through vanilla validation,
live effects (including texture atlas reload when mipmap levels change), and `options.txt`
persistence without touching `None` fields. Session-only setters remain separate.

```rust
fn apply_vanilla_video_options(&mut self, change: &VanillaVideoOptionsChange);
```

### `audio_options`

Side: client.
A snapshot of the current audio preferences.

```rust
fn audio_options(&self) -> ClientAudioOptions;
```

### `chat_options`

Side: client.
A snapshot of the current chat preferences.

```rust
fn chat_options(&self) -> ClientChatOptions;
```

### `cloud_status`

Side: client.
How clouds are drawn now: the session's choice (`set_session_clouds`), else the option.

```rust
fn cloud_status(&self) -> CloudStatus;
```

### `graphics_options`

Side: client.
A snapshot of the current graphics preferences.

```rust
fn graphics_options(&self) -> ClientGraphicsOptions;
```

### `gui_options`

Side: client.
A snapshot of the current GUI and accessibility preferences. Its
`gui_scale` is only the option, where 0 means automatic; read
[`Self::gui_scale`] for the scale the window applies.

```rust
fn gui_options(&self) -> ClientGuiOptions;
```

### `gui_scale`

Side: client.
The GUI scale in effect (`Window.getGuiScale`), at least 1; none on a
server or when no window exists. Vanilla's `Window.calculateScale`
resolves it from the GUI Scale option and the window size: the option is
a maximum (0 = automatic, not a guarantee), and with the Unicode font
forced an odd result is raised by one. This read returns the scale the
window applies, never a separate recomputation. Divide
[`Self::window_size`] by this scale, rounding up, for the GUI-scaled
width and height (`Window.getGuiScaledWidth/Height`); draw callbacks
read their GUI dimensions from [`DrawContext::size`].

```rust
fn gui_scale(&self) -> Option<u32>;
```

### `input_options`

Side: client.
A snapshot of the current input preferences.

```rust
fn input_options(&self) -> ClientInputOptions;
```

### `render_control_capabilities`

Side: client.
Read-only snapshot of the active graphics device and display capabilities.

```rust
fn render_control_capabilities(&self) -> RenderControlCapabilities;
```

### `render_controls`

Side: client.
Read-only snapshot of the current effective user-adjustable renderer controls.

```rust
fn render_controls(&self) -> RenderControlsState;
```

### `set_session_clouds`

Side: client.
Sets how clouds are drawn for this session only, without writing `options.txt`
(`Options.cloudStatus`); `None` goes back to the player's saved option. The options screen
keeps showing and saving the player's own value. The next frame draws with it.

```rust
fn set_session_clouds(&mut self, clouds: Option<CloudStatus>);
```

### `set_session_view_bobbing`

Side: client.
Turns view bobbing on or off for this session only, without writing `options.txt`
(`Options.bobView`); `None` goes back to the player's saved option. The options screen
keeps showing and saving the player's own value; `graphics_options().view_bobbing` reads
the one in effect. The next frame's camera bobs, or not, with it.

```rust
fn set_session_view_bobbing(&mut self, view_bobbing: Option<bool>);
```

### `set_session_vsync`

Side: client.
Turns VSync on or off for this session only, without writing `options.txt`, and
reconfigures the window's surface at once, as changing the option does
(`Options.enableVsync`, `Minecraft.invalidateSurfaceConfiguration`). `None` goes back to
the player's saved option. The options screen keeps showing and saving the player's own
value; `graphics_options().vsync` reads the one in effect.

```rust
fn set_session_vsync(&mut self, vsync: Option<bool>);
```

### `shader_pack_active`

Side: client.
Whether a shader pack is currently loaded and active (Iris's
`IrisApi.isShaderPackInUse()`). `false` on a server, when no renderer
exists, or while no shader pack is running.

```rust
fn shader_pack_active(&self) -> bool;
```

### `shader_pack_state`

Side: client.
The active shader pack's cloud and shadow-pass state for the current frame, or `None`
when no pack is active (the same rule as [`Self::shader_pack_active`]: `None` on the
title screen and while unloading). Taken at the start of each frame's render; read it in
the render callbacks to cull shadow-casting geometry against
[`ShaderPackState::shadow`] and to skip clouds when [`ShaderPackState::hides_clouds`].
Compare [`ShaderPackState::generation`] each frame to notice a pack loaded, switched or
turned off.

```rust
fn shader_pack_state(&self) -> Option<ShaderPackState>;
```

### `window_size`

Side: client.
The window's width and height in framebuffer pixels (`Window.getWidth`
and `Window.getHeight`), whatever the GUI scale; none on a server or
when no window exists. Readable at any time: `window_resize` reports
this same size, so the two always agree.

```rust
fn window_size(&self) -> Option<[u32;2]>;
```

## `ClientRenderClientHost` (client_render)

The client host's methods of the `client_render` area, implemented by the game and reached through [`crate::ClientHost`].

### `biome_tint`

The resolver's blended colour at `pos` in the current client level, as opaque ARGB.
Like `ClientLevel.getBlockTint` (`BiomeColors.getAverageGrassColor` and its counterparts),
this samples a square at the block's height using the client's biome blend radius and the
same biome colours as the mesher, including updates from [`Self::refresh_biome_colors`].
Use [`ColorResolver::Grass`] or [`ColorResolver::Foliage`] without looking up a block state or
a model. For a specific block or fluid face, use [`Self::block_tint_color`].
Returns [`LevelReadError::Unavailable`] outside the World phase or when the host has
no client level to read.

```rust
fn biome_tint(&self, pos: [i32;3], resolver: ColorResolver) -> Result<u32, LevelReadError>;
```

### `block_sprites`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
For a client mod: what each resolved block state draws on its six sides, preserving
its properties without reparsing names. Resolve states once at load. Each face's sprite (array and
layer, as `WorldDrawn::block_sprites` cuts them) and its texture by the name `cube` and `quad` take,
where it lies on the side, how its texture runs across it (`FaceSprite::quad_on` draws it on another
block's box, turned as its model turns it), its tint source and index (`block_tint_color`) and
whether it is cut out, translucent or animated; its particle sprite; whether it is a plain
cube. None for a block the game does not know. The model is the state's first random variant. API
380.

```rust
fn block_sprites(&self, blocks: &[BlockState]) -> Vec<Option<BlockSprites>>;
```

### `block_sprites_version`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
For a client mod: changes each time the resources load (a resource pack turned on or off can move every
sprite): ask `native_block_sprites` again then. API 380.

```rust
fn block_sprites_version(&self) -> u64;
```

### `block_tint_color`

Side: client.
For a client mod drawing a block's faces itself (a copycat drawing its material's, from
`block_sprites`): the 0xRRGGBB colour a face of `state` with tint index `tint_index`
(`FaceSprite::tint_index`) is multiplied by at `pos`, as the chunk mesher tints it there
(biome blend included). Grass, foliage and water use the client's current biome colours,
including updates from [`Self::refresh_biome_colors`]. A face's own tint source or a pack
colormap can give it a different colour. Returns `None` for an untinted face (-1, or an
index past the state's tints). For a biome colour independent of the face's tint source,
use [`Self::biome_tint`].

```rust
fn block_tint_color(&self, state: BlockState, tint_index: i32, pos: [i32;3]) -> Option<u32>;
```

### `create_dynamic_texture`

Side: client.
Vanilla's `TextureManager.register` of a `DynamicTexture` under `id`, then its `upload`:
the calling mod's RGBA texture `id`, in its own namespace (`mymod:dynamic/panel`), made
from `rgba`, `width * height` pixels of four bytes, row by row from the top left. The
texture is a GPU texture of its own, as `DynamicTexture` makes one: `RGBA8_UNORM` (the
sRGB format is not offered: vanilla's dynamic textures and block atlas are UNORM),
sampled nearest with repeat by the GUI, with no choice of format. It has `mip_levels`
levels: 1 is vanilla's `DynamicTexture` and the default choice, and up to the full chain
(`32 - max(width, height).leading_zeros()`) is allowed. `rgba` fills level 0 only; the
other levels start empty and are filled from the CPU, as vanilla's `MipmapGenerator` does
for the block atlas, with one
[`update_dynamic_texture_region`](Self::update_dynamic_texture_region) per level (no
mipmap is generated on the GPU). Draw it with
[`GuiCanvas::texture`] under `id` (`region.tex` its size), from the next frame on, always
sampling level 0; a mod pipeline binds it by id (`TextureSource::DynamicTexture`) and
reads every level through a [`Sampler`] whose `max_lod` allows them. Any mod
may draw the id, only the owner changes it. It survives resource reloads (F3+T, a pack
change) and a world closing, and lasts until
[`release_dynamic_texture`](Self::release_dynamic_texture) or the mod's unload; if the game loses its graphics device the texture is gone and the next update reads
[`DynamicTextureError::Unknown`], so create it again.

The game keeps no copy of the pixels, and there is no count limit. Refused by name, with
nothing changed and nothing allocated, as [`DynamicTextureError`] lists: `Unavailable`
when nothing draws here, `NotOwned` for an id outside the mod's owned namespaces (its
manifest namespaces or a content package it serves via `served_by`), `BadSize` for a side
of 0 or pixels that are not `width * height * 4` bytes, `TooLarge` for a side past the
device's largest 2D texture, `BadMipLevels` for `mip_levels` of 0 or past the full
chain, and `NameTaken` for an id that already names a dynamic texture. Running out of
GPU memory is not seen here: the frame that makes the texture logs it, and the id draws
vanilla's missing texture.

```rust
fn create_dynamic_texture(&mut self, id: &Identifier, width: u32, height: u32, mip_levels: u32, rgba: &[u8], ) -> Result<(), DynamicTextureError>;
```

### `create_mesh`

Side: client.
Allocate retained GPU vertex buffer(s) and an optional index buffer (`GpuBuffer`),
returning an owner-checked generational [`MeshRef`] handle. Buffer sizes must be non-zero,
stride/index/4-byte aligned, and at most `device.limits().max_buffer_size`. Handles are
retired automatically on mod disable, world close, resource reload, or [`MeshRef::release`].

```rust
fn create_mesh(&self, desc: &MeshDescriptor<'_>) -> Result<MeshRef, MeshError>;
```

### `create_render_target`

Side: client.
Allocate a mod-owned offscreen GPU render target (`RenderTarget` / `TextureTarget`),
returning an owner-checked generational [`RenderTargetRef`] handle.

Size is validated against `1..=device.limits().max_texture_dimension_2d`, colour
attachments against `0..=MAX_COLOR_TARGETS` (with at least one colour or depth
attachment), `mip_levels` against `1..=RenderTargetDescriptor::max_mip_levels(size)` and
a requested storage access against the adapter ([`RenderCapabilities`]): all before any
GPU call, and the allocation itself sits in error scopes, so a refusal is an `Err`.
Contents are retained across frames until reallocated by [`RenderTargetRef::resize`]. A
target survives a resource reload and a world close, and is freed by
[`RenderTargetRef::release`] or when its mod unloads. A device refusal (out of memory or
a validation failure) is [`RenderTargetError::Device`].

```rust
fn create_render_target(&self, desc: &RenderTargetDescriptor, ) -> Result<RenderTargetRef, RenderTargetError>;
```

### `create_storage_buffer`

Side: client.
Allocate a retained GPU storage buffer (vanilla's `GpuBuffer`), returning an owner-checked
generational [`StorageBufferRef`]. `desc.size` is at least 4, a multiple of 4 and at most
`device.limits().max_buffer_size`; a binding takes a range of at most
`max_storage_buffer_binding_size` bytes ([`StorageBufferRef::slice`]). The buffer survives
a resource reload and a world close, and is freed by [`StorageBufferRef::release`] or when
the mod unloads. Refused, never panicking, for a size the device cannot hold.

```rust
fn create_storage_buffer(&self, desc: &StorageBufferDescriptor, ) -> Result<StorageBufferRef, BufferError>;
```

### `create_uniform_buffer`

Side: client.
Allocate a retained GPU std140 uniform buffer initialized with `bytes` (non-empty, 4-byte
aligned, and at most `device.limits().max_uniform_buffer_binding_size`), returning an
owner-checked generational [`UniformBufferRef`] handle. Retired automatically on mod
disable, world close, resource reload, or [`UniformBufferRef::release`].

```rust
fn create_uniform_buffer(&self, bytes: &[u8]) -> Result<UniformBufferRef, BufferError>;
```

### `gui_sprite`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
For a client mod: where GUI sprite `sprite` lies in the GUI atlas and its size, none for one the atlas lacks
or whose entry its definition removed (a server's metrics-only atlas lacks them all). The atlas names its
sprites by GUI id, the id its definition lists them under: `minecraft:container/slot` (also given as
`container/slot`), a mod's `mymod:panel`; a sprite a registered sprite source made in `gui.json` is found
by the id it named; a client mod's dynamic texture is not a GUI sprite (draw it with `GuiCanvas::texture`).

```rust
fn gui_sprite(&self, sprite: &Identifier) -> Option<AtlasRegion>;
```

### `item_uses_block_light`

Side: client.
`ItemStackRenderState.usesBlockLight` of `stack`'s model resolved for `context`
(`ItemModelResolver.updateForTopItem`, no owner or level): whether the model is lit as a
block is, from the side (`gui_light: side`, vanilla's 3D item models), where a flat item
is lit from the front. It is what the 1.21.3 `BakedModel.isGui3d` became: a mod uses it to
draw a stack as a flat sprite or as a 3D model. False for an
empty or invalid stack, and for a model that draws nothing. Reads the model the client
resolved from its resource packs.

```rust
fn item_uses_block_light(&self, stack: &ItemStack, context: ItemDisplayContext) -> bool;
```

### `prepare_item`

Side: client.
Resolve `stack`'s item model once for `display` and `seed`
(`ItemModelResolver.updateForTopItem`, no owner), returning a retained [`PreparedItemRef`]
for [`BlockEntityDrawContext::prepared_item`]. Returns [`ModelError::UnknownModel`] for
an empty stack, an unknown/invalid stack, or a model that draws nothing. The handle goes
stale on a successful resource reload, world close, owner mod disable, or
[`PreparedItemRef::destroy`].

```rust
fn prepare_item(&self, stack: &ItemStack, display: ItemDisplayContext, seed: i32, ) -> Result<PreparedItemRef, ModelError>;
```

### `refresh_biome_colors`

Side: client.
Asks `biome_colors` again for every biome and, when the colours
differ from those in use, rebuilds every loaded section and the far
terrain with them (`LevelRenderer.allChanged`, as changing Biome Blend
does). Call it when your colours change (a new season, a new day of a
slow fade) and once when the player joins, not every frame: a rebuild
takes the workers a few seconds.

```rust
fn refresh_biome_colors(&mut self);
```

### `refresh_render_visibility`

Side: client.
Asks `block_render_visibility` again for every state and, when the answers differ
from those in use, remeshes every loaded section with them. While a mod listens to
`section_visibility`, rebuilds meshes in the player's current level and asks about them
again, except for a first all-air compile with no section geometry contributors. Other
viewed levels do not call that hook; no NeoForge counterpart has been verified. Call it
when a decision changes (a toggle key, a scan finishing), not every frame. With no part
answering or listener, the mesher keeps its no-mod path.

```rust
fn refresh_render_visibility(&mut self);
```

### `release_dynamic_texture`

Side: client.
Vanilla's `TextureManager.release`: releases the calling mod's texture `id`. Its GPU
texture is freed and the id can be created again. A mod's textures are also released when
the mod unloads, and a draw of the id already submitted that frame shows vanilla's missing
texture. Refused by name, with nothing changed: `Unavailable`, `NotOwned` for an
id outside the mod's namespace and `Unknown` for one that names no texture.

```rust
fn release_dynamic_texture(&mut self, id: &Identifier) -> Result<(), DynamicTextureError>;
```

### `render_capabilities`

Side: client.
The optional device features render code can use, read from the adapter the game runs on
([`RenderCapabilities`]).

```rust
fn render_capabilities(&self) -> RenderCapabilities;
```

### `set_block_extra_models`

Side: client.
The standalone models (resolved with [`RenderAssets::model`]) drawn as part of the block
at `pos` in this client's level, as NeoForge's `ModelData` lets a block's model choose
parts at run time without a block state for each choice: a cable's per-side channel
counts. The chunk mesher draws them after the block's own models, unturned from the
block's lower north-west corner (with its offset), in the block's own light and tints.
Each quad takes its render layer as a block's would (cut out, translucent), and a face
with a cull direction is culled by the neighbour there as the block's own faces are. On
air they draw nothing.

`models` replaces the list the position had; an empty list clears it. The section is
meshed again when the list changes. The list is the client's own, never saved or sent:
it is cleared when the block state at `pos` or the player's level changes. A resend of
a resident column preserves attachments at unchanged cells; unloading the column clears
them. A block entity is not needed. The attachment pass reads prepared mod tint colours
instead of calling providers on its workers.
After the block geometry, extra faces are drawn in block and list order. Drawing stops
before the next face whose worst-case expansion cannot fit the section's upload budget,
so the last model may be partially drawn.

A handle a resource reload made stale draws nothing until the list is set again from the
new handles. The reload and setup contexts do not expose this setter. Resolve new handles
in `client_resources_reloaded` with [`RenderAssets::model`] and set the lists again from a
live client callback, such as `client_tick_pre`.

A refused call changes nothing: `NotLoaded` means the position is outside a resident
column or the level height; `Model` means the handle is stale or is not a registered
standalone model.

```rust
fn set_block_extra_models(&mut self, pos: [i32;3], models: &[ModelRef], ) -> Result<(), BlockExtraModelsError>;
```

### `set_blocks_dirty`

Side: client.
Marks for remeshing every loaded chunk section that holds a block of the box from
`min - 1` to `max + 1` (block positions, both corners included: the box widened by one
block on each axis), as `LevelExtractor.setBlocksDirty` does, so a box touching a
section's edge also marks the section across it. Sections that are not loaded, or
outside the level's height, are skipped.

```rust
fn set_blocks_dirty(&mut self, min: [i32;3], max: [i32;3]);
```

### `set_section_dirty`

Side: client.
Marks the loaded chunk section `section` (section coordinates: block X, Y and Z shifted
right by 4) for remeshing, as `LevelExtractor.setSectionDirty` does; with `with_neighbors`
each loaded section of the 27 from one below to one above it on every axis, whether or
not `section` itself is loaded (`ClientLevel.setSectionDirtyWithNeighbors`).
Use it when your mod changes how blocks look (a tint or texture toggle, an overlay) and
the meshes must follow, without unloading chunks. Returns whether `section` itself was
marked: `false` when it is not loaded or is outside the level's height.

```rust
fn set_section_dirty(&mut self, section: [i32;3], with_neighbors: bool) -> bool;
```

### `texture_sprites`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
For a client mod: each texture's sprite by name (`minecraft:block/stone`, `block/stone`) in the blocks
atlas, none for one it lacks. The blocks atlas holds the sprites block models name and every sprite a
mod's sprite source made in it, though no model names it; a sprite only the items atlas lists is not
in it. API 380.

```rust
fn texture_sprites(&self, textures: &[&str]) -> Vec<Option<SpriteRef>>;
```

### `update_dynamic_texture`

Side: client.
Vanilla's `DynamicTexture.upload` of new pixels: the calling mod's texture `id` takes
`rgba`, `width * height` pixels of four bytes, from the next frame on. A different size
makes a new texture under the same id, as registering a new `DynamicTexture` under an id
does, keeping its `mip_levels` (the new size's full chain must hold them, else
`BadMipLevels`), with level 0 holding `rgba` and the other levels empty. Writes apply in
the order they were made, none merged. Send one when the texture
changed, not every frame; for a part of it, use
[`update_dynamic_texture_region`](Self::update_dynamic_texture_region).

Refused by name, with nothing changed, as [`DynamicTextureError`] lists: `Unavailable`,
`NotOwned`, `Unknown` for an id that names no texture, `BadSize` and `TooLarge`.

```rust
fn update_dynamic_texture(&mut self, id: &Identifier, width: u32, height: u32, rgba: &[u8], ) -> Result<(), DynamicTextureError>;
```

### `update_dynamic_texture_region`

Side: client.
`CommandEncoder.writeToTexture`'s region overload on the calling mod's texture `id`:
`rgba`, `size[0] * size[1]` pixels of four bytes, replaces the region of mip level
`mip_level` (0 is the full-size image) whose top left pixel is `origin`, from the next
frame on, applied in the order the writes were made. `origin` and `size` are in pixels of
that level, whose side is the texture's side shifted right by `mip_level`, at least 1.
The rest of the texture is kept.

Refused by name, with nothing changed, as [`DynamicTextureError`] lists: `Unavailable`,
`NotOwned`, `Unknown`, `BadMipLevels` for a `mip_level` the texture does not have,
`BadSize` for a side of 0 or pixels that are not `size[0] * size[1] * 4` bytes, and
`OutOfBounds` for a region not inside that level.

```rust
fn update_dynamic_texture_region(&mut self, id: &Identifier, mip_level: u32, origin: [u32;2], size: [u32;2], rgba: &[u8], ) -> Result<(), DynamicTextureError>;
```

### `visit_rendered_chunk_columns`

Side: client.
Visits the chunk columns of the level the client shows whose sections the level renderer
has queued for meshing, `[x, z]` in chunk coordinates (block X and Z shifted right by 4),
in no particular order: the loaded footprint of vanilla terrain, which a distant-terrain
mod rasterizes to meet it without a seam. A column joins once its sections are queued for
meshing after it loads, and leaves when it unloads or falls past the render distance.
Its meshes may still be in flight for a frame or two after it joins. Every section of a
listed column, from the level's bottom to its top, is in the footprint.
Return `ControlFlow::Break(())` to stop; the walk returns what the last call returned,
`Continue(())` when it visited every column, including none. Nothing is visited before a
level is shown.

```rust
fn visit_rendered_chunk_columns(&self, visit: &mut dyn FnMut([i32;2]) -> core::ops::ControlFlow<()>, ) -> core::ops::ControlFlow<()>;
```

## `ClientTextClientHost` (client_text)

Read-only component resolution and access to the client tooltip font.

### `language_right_to_left`

Side: client.
`Language.isDefaultRightToLeft`, the flag `Font.isBidirectional` reads: whether the
active language reads right to left (its `bidirectional` in a pack's `language`
section), false for the default language. Lay out a row of GUI or tooltip pieces in
reading order with it. Available outside drawing and outside a logged-in world,
including client setup, as the other text reads are.

```rust
fn language_right_to_left(&self) -> bool;
```

### `prepare_text`

Side: client.
Lay `text` out once, as [`GuiCanvas::text`] and [`WorldDrawContext::text`] lay it out
on every call (`Font.prepareText`, `Font.prepare8xTextOutline` with an outline and
`Font.prepareBackground`: styles and `§` codes resolved in the current language,
`Language.getVisualOrder`'s bidi reordering and Arabic joining, the glyph quads with
their shadow, the outline's eight ringing copies and the backdrop), and keep the mesh
for [`GuiCanvas::draw_text_mesh`] and [`WorldDrawContext::draw_text_mesh`]: a HUD line,
a label or a lyric line drawn every frame but changed every few seconds. Vanilla lays
text out on every draw; the mesh moves that work out of each frame's draw. Wrapped
labels ([`GuiCanvas::text_with_word_wrap`]), [`DrawContext::text`] and name tags are
still laid out on each draw.

`options` are what [`WorldDrawContext::text`] takes. The GUI draw uses
[`WorldTextOptions::at`], [`WorldTextOptions::color`] and [`WorldTextOptions::shadow`],
the arguments of [`GuiCanvas::text`]; the world draw uses them all. Each draw makes
exactly the vertices the per-frame call with the same text and options makes. Text with
obfuscated characters, and GUI text with inline objects, is kept as text and laid out
again at each draw, so obfuscated glyphs still change and player heads are still asked
for as the per-frame calls do.

Refuses, in this order: a non-finite [`WorldTextOptions::at`]
([`TextMeshError::NonFinite`]), a call inside a GUI drawing group
([`TextMeshError::InDrawGroup`]), and text [`GuiCanvas::text`] refuses
([`TextMeshError::Text`]), even for a mesh only the world draw will use, though
[`WorldDrawContext::text`] draws such text. Each call lays the line out twice (once for
the GUI, once for the world) and looks at every held mesh once, releasing those whose
glyphs moved. The mesh is valid until [`TextMeshRef::destroy`], its mod's disabling, the
next resource reload, a language change, or a move of the font's glyphs in the atlas;
its draws then answer stale. Available outside drawing and outside a logged-in world,
including client setup; a mesh made during client setup goes stale at the first resource
load, and a host with no client game answers [`TextMeshError::Stale`].

```rust
fn prepare_text(&self, text: &Text, options: WorldTextOptions, ) -> Result<TextMeshRef, TextMeshError>;
```

### `text_split`

Side: client.
`Font.split(FormattedText, width)`: wrap a component at `width` unscaled
GUI pixels. Lines retain styles, resolve the current language and use
the same active font as tooltip layout. Newlines force breaks; a width
below one follows vanilla's one-pixel minimum, without rejecting input.
Available outside drawing. In-memory text reads do not enforce the
512-node serialization depth cap or `ExtraCodecs` profile/property bounds.

```rust
fn text_split(&self, text: &Text, width: i32) -> Vec<Text>;
```

### `text_width`

Side: client.
`Font.width(FormattedText)`: the width of a component in unscaled GUI
pixels, using the current language, styles and resource-pack fonts.
Available outside a draw, including client setup and tooltip-component
sizing. Like `ClientTooltipComponent.getWidth(Font)`, this measures with
the rendering client's active font, not a font chosen by the mod.
Build a [`Text`] component directly and lend it to this read.
In-memory text reads do not enforce the 512-node serialization depth cap
or `ExtraCodecs` profile/property bounds.

```rust
fn text_width(&self, text: &Text) -> i32;
```

### `visit_text_lines`

Wrap with the active font as in `Font.split`, and lend each placed line in
logical order. Returns the laid-out dimensions, even outside a draw.
The wrapping width and all line positions and returned dimensions are in
scaled GUI pixels. Clone a line's text to keep it after the visitor returns.
Invalid layout geometry (including a non-finite scaled result) refuses before visiting
any line; no line or character output cap applies.
Use [`GuiCanvas::text_with_word_wrap`] for drawing a label without replaying its lines.

```rust
fn visit_text_lines(&self, text: &Text, spec: TextLayoutSpec, visit: &mut dyn FnMut(TextLine<'_>), ) -> Result<TextLayoutSize, TextLayoutError>;
```

### `visit_text_visual_order`

Side: client.
`Component.getVisualOrderText()`: current-language, styled characters in
visual order, including bidi shaping and mirroring. Available outside
drawing, including client setup. Sink indices are UTF-16 offsets within
the current directional and effective-style run, not within the input
component tree. Independently set equal styles do not restart a run.
Custom click IDs compare by namespace and path for grouping, without
rewriting each character's returned click event.
A resolved color is returned as uppercase `#RRGGBB`.
Action keybinds resolve to their assigned keys as in `text_string`.
In-memory text reads do not enforce the 512-node serialization depth cap
or `ExtraCodecs` profile/property bounds.
No NeoForge hook counterpart is documented.
The visitor returns true to continue and false to stop. The result is true
if the whole sequence was visited. Use `character.to_owned()` to retain it.

```rust
fn visit_text_visual_order(&self, text: &Text, visit: &mut dyn FnMut(VisualTextCharacterRef<'_>) -> bool, ) -> bool;
```

## `ClientViewClientHost` (client_view)

The client host's methods of the `client_view` area, implemented by the game and reached through [`crate::ClientHost`].

### `camera`

Side: client.
The most recently extracted world frame's camera, if one exists.
`None` outside a loaded level (the title screen, before login, while reconfiguring) and
before that level's first camera extraction; leaving a world clears the last one.
During GUI rendering this is the current frame, including bob/spin and FOV.

```rust
fn camera(&self) -> Option<Camera>;
```

### `camera_entity`

Side: client.
The entity the view follows (`Minecraft.getCameraEntity`): the entity a server attached
the camera to, else the local player. None outside a client world.

```rust
fn camera_entity(&self) -> Option<EntityRef>;
```

### `camera_type`

Side: client.
The window's camera type (`Options.getCameraType`), including its latest pending request.

```rust
fn camera_type(&self) -> CameraType;
```

### `clock`

Side: client.
The clock of the world this window shows, for client mods: its game
time and time of day as the server last sent them
(`ClientboundSetTimePacket`), advanced each tick between packets; none
on the title screen.

```rust
fn clock(&self) -> Option<Clock>;
```

### `crosshair_target`

Side: client.
The committed `client_pick` result (Minecraft.hitResult), computed
at partial tick 1.0 before each tick's inputs, including while paused,
and at the frame's partial tick before extraction. Each input reads its
tick's result; the highlight reads the frame's result. Reads during
dispatch see original. None before the first pick, without a client world
or on a miss. Consumption never recasts or rechecks target liveness;
a block broken earlier in a tick remains that tick's use target.

```rust
fn crosshair_target(&self) -> Option<CrosshairTarget>;
```

### `gui_status_heights`

Side: client.
How far above the bottom edge the HUD's status rows reach, left and right in GUI pixels
(NeoForge's `Hud.leftHeight` and `rightHeight`), as they stand when the current HUD layer
starts: both are 39 (the hotbar and experience bar) before `minecraft:player_health`,
and each vanilla row adds its height as it draws (health and armour on the left, food,
a vehicle's hearts and air on the right). A layer placed `Below` a vanilla row sees the
height that row draws at, and one placed `Above` it the height after it. A vanilla row
that is hidden, canceled or replaced adds nothing. None outside the HUD layer pass.

```rust
fn gui_status_heights(&self) -> Option<[i32;2]>;
```

### `gui_ticks`

Side: client.
The HUD tick counter (`Hud.getGuiTicks`): advances once per unpaused client tick,
including on the title screen, independently of server tick freeze. Wraps as a Java int.

```rust
fn gui_ticks(&self) -> i32;
```

### `has_waypoints`

Side: client.
Whether the server tracks any waypoint for this client
(`ClientWaypointManager.hasWaypoints`), the waypoints the locator bar draws. The HUD's
contextual bar reads the same fact. Which bar the HUD shows is not exposed: vanilla's
`Hud.nextContextualInfoState` is private.

```rust
fn has_waypoints(&self) -> bool;
```

### `hud_mode`

Side: client.
Read effective HUD visibility independently of first-person hands.

```rust
fn hud_mode(&self) -> HudMode;
```

### `is_paused`

Side: client.
The applied client pause state, not whether a pause screen is open.

```rust
fn is_paused(&self) -> bool;
```

### `jump_riding_scale`

Side: client.
How far the local player has charged its mount's jump (`LocalPlayer.getJumpRidingScale`),
0.0 to 1.0: the value the HUD's jump bar draws and `Hud.willPrioritizeJumpInfo` tests
(`> 0`). It rises while the jump key is held on a [`Self::jumpable_vehicle`] and drops
back to 0.0 when the jump is released and its cooldown runs out. 0.0 once a client tick
has run with the player controlling no mount that can jump (that tick resets it), and
outside a client world. Read-only: the jump key
drives it, and the server checks the jump it is sent.

```rust
fn jump_riding_scale(&self) -> f32;
```

### `jumpable_vehicle`

Side: client.
The vehicle the local player controls that can jump now (`LocalPlayer.jumpableVehicle`):
the player is its controlling passenger (`getControlledVehicle`: the first one, on its
saddle) and it can jump (`PlayerRideableJumping.canJump`): a saddled horse, donkey,
mule, nautilus or camel, the camel neither sitting nor getting up or down; a pig or a
strider never jumps. The HUD's jump bar makes the same decision. None when the player
controls no such vehicle (a second passenger included), or outside a client world.

```rust
fn jumpable_vehicle(&self) -> Option<EntityRef>;
```

### `local_item_use`

Side: client.
The local player's ordinary item use as the client sees it: the hand, ticks used and
ticks left (`isUsingItem`, `getUsedItemHand`, `getTicksUsingItem`,
`getUseItemRemainingTicks`). None when the player uses no item or no client world is open.
Does not report input intercepted by [`crate::ClientItemUseBehavior`]. Sends nothing.

```rust
fn local_item_use(&self) -> Option<ItemUse>;
```

### `mining_destroy_delay`

Side: client.
The ticks left before the local player's next block starts breaking
(`MultiPlayerGameMode.destroyDelay`): 5 after a block breaks or creative's instant break
starts, then one less for each tick the attack key keeps continuing the destroy
(`continueDestroyBlock`), until 0 lets the next block start. While it is above 0 a
held attack starts no break. Read-only: vanilla has no public setter. 0 outside a
client world.

```rust
fn mining_destroy_delay(&self) -> u32;
```

### `project`

Side: client.
World point `at` projected on this frame's screen (`GameRenderer.projectPointToScreen`):
normalised device x and y, -1 to 1 across the screen (x to the right, y up), and depth z
(reversed: nearer is larger). The view is the camera's rotation without bob or spin, as
vanilla's. Unlike vanilla, None for a point behind the camera or a non-finite `at`; also None
outside a world, before extraction, and between render frames. Supported during GUI,
screen and world drawing after camera extraction. In GUI pixels of a [`DrawContext`] of size
`[w, h]`: `((x + 1) / 2 * w, (1 - y) / 2 * h)`.

```rust
fn project(&self, at: [f64;3]) -> Option<[f32;3]>;
```

### `raycast`

Side: client.
The first block along the view within `distance`, in loaded chunks only;
`None` on a miss or a nonpositive or non-finite `distance`.

```rust
fn raycast(&self, distance: f32) -> Option<Hit>;
```

### `set_camera_entity`

Side: client.
Points the view at `entity` (`Minecraft.setCameraEntity`), as a server's camera packet
does; the local player's own ref puts it back. True when the view now follows it; false,
with nothing changed, for a stale ref, an entity this window is not shown, or one the
camera cannot follow (only the local player and mobs). While the view is off the player,
the player sends no moves (`LocalPlayer.isControlledCamera`). When the camera entity is
removed, the view returns to the local player. A mod can also release the view by calling
this with the player's ref; this client-only selection does not notify the server.

```rust
fn set_camera_entity(&mut self, entity: EntityRef) -> bool;
```

### `set_camera_type`

Side: client.
Request the window's camera type without cycling, also from shared-host callbacks.
The last request wins and [`Self::camera_type`] reports it immediately. Requests before
or during `compute_camera_angles` apply before that frame's detached camera placement,
FOV and spectator post effects. Requests during `camera_position` re-align an entity-bound
camera with the already-computed angles, keeping only coordinates explicitly pinned by listeners.
The selected custom camera is not re-aligned. Later requests apply at the next frame's
camera extraction. No cycle hook is emitted.

```rust
fn set_camera_type(&self, camera_type: CameraType);
```

### `set_gui_status_heights`

Side: client.
Sets the HUD status columns' heights, left and right in GUI pixels above the bottom
edge, as assigning NeoForge's `Hud.leftHeight` and `rightHeight` does: the vanilla rows
that draw after the current layer start from them, and add their own height on top. A
layer placed `Below` `minecraft:vehicle_health` that raises the right column moves the
mount's hearts and the air row up; a wrapper that sets them before `draw_previous` moves
the row it wraps. Rows already drawn stay where they are, and both columns go back to 39
at the start of each HUD pass. `gui_status_heights` reads the new heights at once. False,
setting nothing, outside the HUD layer pass.

```rust
fn set_gui_status_heights(&self, heights: [i32;2]) -> bool;
```

### `set_hud_mode`

Side: client.
Select HUD and hand visibility, including after vanilla F1 input handling.
Other first-person hand restrictions and render cancellation still apply.
This does not change the player's F1 preference for mandatory mod-error diagnostics.

```rust
fn set_hud_mode(&mut self, mode: HudMode);
```

### `set_local_rotation`

Side: client.
Turns the local player's view to `yaw` and `pitch` (degrees), as `setYRot` and `setXRot`
store them: yaw as given (not wrapped; the server wraps it), pitch `% 360` then clamped to
-90..90. The previous-frame angles move by the same amount, as `Entity.turn` does for the
mouse, so the view doesn't jump for a frame. Sends no packet: the game's own player sync of
this client tick sends the look in its one move packet, only while the camera is the player
(the rotation-only packet when riding); a call after that step goes out the next tick.
`NotFinite`, changing nothing, for a NaN or infinite value; `NoWorld` outside a client world.

```rust
fn set_local_rotation(&mut self, yaw: f32, pitch: f32) -> Result<(), LocalRotationError>;
```

### `set_overlay_message`

Side: client.
Shows `line` over this window's hotbar (the action bar), as `Hud.setOverlayMessage`
does: it replaces the current line, empty text included, and restarts the stock
overlay timer and fade (`Hud.tick`, `Hud.extractOverlayMessage`). `animate_color`
cycles the colour as a jukebox's "Now Playing" line does. One slot: a server's
action-bar packet or a jukebox message replaces a mod's line, and a mod's line
replaces theirs. Nothing joins chat or its history, no chat event fires, nothing is
narrated and nothing is sent. Text the boundary refuses is an error and the previous
line stays.

```rust
fn set_overlay_message(&mut self, line: Text, animate_color: bool) -> Result<(), TextFormError>;
```

### `tick_rate`

Side: client.
The tick rate state of the world this window shows (`ClientLevel.tickRateManager()`):
its rate, whether it is frozen and the frozen steps left to run, as the server last
sent them (`ClientPacketListener.handleTickingState` / `handleTickingStep`). It is there
from `Login`, when the client level is made, before the player is placed; none outside
a client world (the title screen, before login, or while reconfiguring).

```rust
fn tick_rate(&self) -> Option<ClientTickRate>;
```

### `turn_player`

Side: client.
Applies a relative look delta to the local player (`Entity.turn(dx, dy)` in vanilla's
`0.15`-degree units), firing `player_turn`, updating previous-frame interpolation angles
and boat clamping, and notifying the look tutorial. Returns `false`, changing nothing, if
outside a client world or either delta is not finite.

```rust
fn turn_player(&mut self, dx: f64, dy: f64) -> bool;
```

### `view_hit`

Side: client.
The first block along the view across loaded chunks only, and its distance; `None` on a miss.
The shape clip does not depend on how far away other chunks are loaded.

```rust
fn view_hit(&self) -> Option<(f32, Hit)>;
```

## `ConfigHost` (config)

The host's methods both sides share of the `config` area, implemented by the game and reached through [`Host`].

### `config_dir`

Side: both.
The game's `config/` folder beside `options.txt` (beside
`server.properties` on a dedicated server), as on NeoForge
(`FMLPaths.CONFIGDIR`). Shared by every mod; mods read and write their
own config files with ordinary `std::fs` calls. Nothing is created here.

```rust
fn config_dir(&self) -> &std::path::Path;
```

### `dimension`

Side: both.
The level in place (`minecraft:overworld`), for a hook that isn't told
which it runs in.

```rust
fn dimension(&self) -> &'static str;
```

### `dist`

Physical process, not the logical side of this hook.

```rust
fn dist(&self) -> Dist;
```

### `game_version`

Exact Minecraft version supported by this process.

```rust
fn game_version(&self) -> &'static str;
```

### `instance_dir`

Side: both.
The instance (game) folder, which its players share: `saves/`,
`resourcepacks/`, `shaderpacks/` and `sunrise-mods/` are in it, and the
title's screens create worlds and read packs there. A world's own
`datapacks/` is in that world's folder (`saves/<world>/datapacks`).
The folder the game runs in (`--player-dir` moves a player's options
and servers only, not the instance). Nothing is created.

```rust
fn instance_dir(&self) -> PathBuf;
```

### `mods`

Side: both.
The packages enabled and admitted at startup, in dispatch order (NeoForge's
`ModList.get()`): the view registration reads through
[`RegistrationContext::mods`](crate::RegistrationContext::mods). `mods().get(id)` is one
package's manifest facts, its [`name`](crate::PackageInfo::name) and
[`version`](crate::PackageInfo::version) among them (`IModInfo.getVersion`); `None` for a
package that isn't installed or was off at startup. `name` is empty when the manifest
gives none: `mods().display_name(id)` is the name to show (`IModInfo.getDisplayName`),
the id in that case, and `Minecraft` for `minecraft`. The game itself is not a package:
`mods().get("minecraft")` is `None` and its version is
[`game_version`](Self::game_version). The view is shared: cloning it copies no package.

```rust
fn mods(&self) -> LoadedMods;
```

### `on`

Side: both.
Whether the player left mod `mod_id` on in Options > Mods. A mod
turned off does nothing (check this first in each hook) until the
launcher's next build leaves it out.

```rust
fn on(&self, mod_id: &str) -> bool;
```

### `server_data_version`

The engine's `DataVersion` written into level data and chunks.
Constant on both sides, including before a world is open; this describes this
game build, not the version of a remote server or an older save.

```rust
fn server_data_version(&self) -> i32;
```

### `server_has_time`

Side: both.
Whether the server's current tick still has time before the next one is
due (`MinecraftServer.haveTime`, NeoForge's `ServerTickEvent.hasTime` and
`LevelTickEvent.hasTime`): a mod doing optional work in `server_tick` or
`level_tick_pre`/`level_tick_post` skips it when this is false. Always
true on a client, and outside a scheduled tick.

```rust
fn server_has_time(&self) -> bool;
```

### `setting`

Side: both.
Read this side's live value of an owner-bound setting registered through
[`SettingsRegistrar::register_setting`](crate::SettingsRegistrar::register_setting).
Writes are the side's own (`set_setting` on `ClientHost` or `ServerHost`).

```rust
fn setting(&self, key: SettingKey) -> Result<SettingValue, SettingAccessError>;
```

### `setting_bool`

Side: both.
Read a toggle setting through its owner-bound [`SettingKey`].

```rust
fn setting_bool(&self, key: SettingKey) -> Result<bool, SettingAccessError>;
```

### `setting_choice`

Side: both.
Read a choice setting's selected index through its owner-bound [`SettingKey`].

```rust
fn setting_choice(&self, key: SettingKey) -> Result<u32, SettingAccessError>;
```

### `setting_color`

Side: both.
Read a colour setting (`0xRRGGBB`) through its owner-bound [`SettingKey`].

```rust
fn setting_color(&self, key: SettingKey) -> Result<u32, SettingAccessError>;
```

### `setting_f64`

Side: both.
Read a range setting's number through its owner-bound [`SettingKey`].

```rust
fn setting_f64(&self, key: SettingKey) -> Result<f64, SettingAccessError>;
```

### `sunrise_version`

Sunrise version printed in crash reports.

```rust
fn sunrise_version(&self) -> &'static str;
```

## `ConfigServerHost` (config)

The server host's methods of the `config` area, implemented by the game and reached through [`ServerHost`].

### `game_rule`

Side: server.
Read the server-wide rule from the first server hook onward.
Returns `UnknownRule` for an unknown id; level reads use the same store.

```rust
fn game_rule(&self, id: &str) -> Result<GameRuleValue, GameRuleReadError>;
```

### `game_tests_enabled`

Startup opt-in for test-only content. Test registration runs regardless.

```rust
fn game_tests_enabled(&self) -> bool;
```

### `reload_resources`

Side: server.
The retained server reload listeners of the last successful reload.

```rust
fn reload_resources(&self) -> &dyn ServerReloadResources;
```

### `server_is_published`

Side: server.
Whether the server is open to players other than a single-player world's owner
(`MinecraftServer.isPublished`): always true on a dedicated server; on a single-player
world's server, true while it is open to LAN (the Open to LAN screen or `/publish`) and
false again once that ends (`/unpublish`). No hook fires when it changes: read it when
the answer matters.

```rust
fn server_is_published(&self) -> bool;
```

### `server_set_simulation_distance`

Side: server.
Sets the live simulation distance through `PlayerList.setSimulationDistance` on either
server, including unpublished worlds. Players get the new distance and simulation tickets
use it. Returns `false` and logs the refusal if the player list is unavailable or the input
is outside the 2–32 supported endpoints of `Options.simulationDistance`.
An unchanged owner option does not override this write; a changed one does.
This does not change `server.properties` or the owner's options.

```rust
fn server_set_simulation_distance(&mut self, distance: i32) -> bool;
```

### `server_set_view_distance`

Side: server.
Sets the live view distance through `PlayerList.setViewDistance` on either server,
including unpublished worlds. Players get the new chunk radius, and chunk tracking
and loading tickets use the new distance. Returns `false` and logs the refusal if
the player list is unavailable or the input is outside `ChunkMap`'s 2–32 supported range.
The integrated server follows the owner's render distance at the end of an unpaused tick.
A view-distance write from a server-tick listener can be superseded at the end of that tick.
This does not change `server.properties` or the owner's options.

```rust
fn server_set_view_distance(&mut self, distance: i32) -> bool;
```

### `server_simulation_distance`

Side: server.
The live simulation distance in chunks advertised by `PlayerList.getSimulationDistance`.
Available on dedicated and integrated servers, including unpublished worlds;
`None` when no logical server player list is available.

```rust
fn server_simulation_distance(&self) -> Option<i32>;
```

### `server_view_distance`

Side: server.
The live view distance in chunks advertised by `PlayerList.getViewDistance`.
Available on dedicated and integrated servers, including unpublished worlds;
`None` when no logical server player list is available.

```rust
fn server_view_distance(&self) -> Option<i32>;
```

### `set_setting`

Persist and publish a setting on this server and synchronously notify its owner.
Returns `Ok(true)` if the value changed (`Range` values compare by bits),
or `Ok(false)` if it was already equal.

```rust
fn set_setting(&mut self, key: SettingKey, value: SettingValue, ) -> Result<bool, SettingAccessError>;
```

### `set_tick_rate`

Side: server.
Sets the logical server's tick rate (`ServerTickRateManager.setTickRate`).
`TickRateManager.setTickRate` raises finite values below 1 to 1; `/tick rate`'s upper
bound is only a command argument limit. Every accepted write, even an equal one, fires
`server_tick_rate_changed`, shortens the autosave wait if needed, then sends the final
rate and freeze state to clients. A nested write skips callbacks for this hook already
running on this thread. A non-finite rate or a call off the logical server returns
`false` and logs the refusal without changing the clock.

```rust
fn set_tick_rate(&mut self, rate: f32) -> bool;
```

### `tick_rate_is_frozen`

Side: server.
Whether the server's ticking is frozen (`TickRateManager.isFrozen`, `/tick freeze`). A
frozen server still runs the ticks `/tick step` asks for, so `server_tick_start`'s
`world_running` can be true while this is true. None on a client.

```rust
fn tick_rate_is_frozen(&self) -> Option<bool>;
```

### `tick_stats`

Side: server.
The server's tick rate (20 by default) and the
milliseconds its ticks took on average lately, as `/tick query`
reports them. The ticks a second it keeps up is the rate, or
1000 / milliseconds when that is lower.

```rust
fn tick_stats(&self) -> (f32, f64);
```

### `visit_game_rules`

Side: server.
Visit the available rules in the server-wide store, with their borrowed namespaced IDs
and typed values. Readable from `server_about_to_start`, before any level exists; level
visits use the same store. Return `Break(())` to stop. An unavailable rule store returns
`Unavailable`.

```rust
fn visit_game_rules(&self, visit: &mut dyn FnMut(&str, GameRuleValue) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, ServerReadError>;
```

### `visit_tick_times`

Side: server.
The last 100 server ticks' durations in nanoseconds, as
`MinecraftServer.getTickTimesNanos` lays them out: the tick numbered `n` at index
`n % 100`, 0 where none was recorded yet. The visit is in slot order; return `Break(())`
to stop, or collect the values to sort them for percentiles. `tick_stats` has the average.
A host without a server clock returns `Unavailable`.

```rust
fn visit_tick_times(&self, visit: &mut dyn FnMut(u64) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, ServerReadError>;
```

### `world_dir`

Side: server.
The open world's folder (`world/`, beside its `level.dat`): a server
mod keeps its data in a folder of its own there, so the world's
backups carry it. None when no world is open.

```rust
fn world_dir(&self) -> Option<PathBuf>;
```

## `ConfigClientHost` (config)

The client host's methods of the `config` area, implemented by the game and reached through [`crate::ClientHost`].

### `clear_translations`

Side: client.
Drops every translation entry the calling mod set with `set_translations`, in every
language. Nothing happens outside a mod's call.

```rust
fn clear_translations(&self);
```

### `set_setting`

Persist and publish a setting, update Options > Mods, and synchronously notify its owner.
Returns `Ok(true)` if the value changed (`Range` values compare by bits),
or `Ok(false)` if it was already equal.

```rust
fn set_setting(&mut self, key: SettingKey, value: SettingValue, ) -> Result<bool, SettingAccessError>;
```

### `set_translations`

Side: client.
Sets the calling mod's own translation entries for language `code` (`en_us`, `de_de`) from
its own data, such as language files a pack keeps under `config/`: `translate` components,
tooltips, chat and other mods' screens then resolve these keys like any pack's. They lie
over the resource packs' entries (a key a pack also has shows the mod's text) and are
applied again after every resource reload and language change; the selected language
falls back to the mod's `en_us` entries for a key it lacks, as pack files do. Each call
replaces this mod's earlier entries for `code`; an empty list drops them. Mods apply in id
order, so of two mods setting one key the later id wins. Returns the number of entries
now set, or `None`, with nothing changed, outside a mod's call, for a `code` that isn't
1 to 16 characters of `a`-`z`, `0`-`9` and `_`, or for more than 65,536 entries, a key over
256 bytes or a text over 32,767 bytes. Client only; a server resolves no translations.

```rust
fn set_translations(&self, code: &str, entries: Vec<(String, String)>) -> Option<usize>;
```

### `translate`

Side: client.
The selected language's text for a translation key (`Component.translatable`'s lookup), `None`
when no language layer defines it.

```rust
fn translate(&self, key: &str) -> Option<String>;
```

## `ConfigurationTasksServerHost` (configuration_tasks)

Server-side configuration capabilities before a player handle exists.

### `configuration_has_channel`

Side: server. Whether the peer negotiated this configuration channel.

```rust
fn configuration_has_channel(&self, connection: ConfigurationConnection, channel: &PayloadId, ) -> bool;
```

### `configuration_send_payload`

Side: server. Queue a send on the registered configuration channel for this
connection while its configuration epoch is active, regardless of current
task state. A saved connection returns [`ConfigurationTaskError::Disconnected`]
after it moves to Play. Prefer [`ConfigurationTaskContext::send_payload`] in
start and tick callbacks.

```rust
fn configuration_send_payload(&mut self, connection: ConfigurationConnection, channel: &PayloadId, bytes: PayloadBytes, ) -> Result<(), ConfigurationTaskError>;
```

## `DatafixHost` (datafix)

The shared host's saved-data upgrade, reached through [`Host`].

### `upgrade_nbt`

Side: both.
Run the game's data fixers on one saved compound, from `data_version` to the current
game data version. This needs no world, adds no `DataVersion` field, and runs no fixes
that operate on the enclosing chunk or file. Use [`NbtDataType::EntityTree`] if the
upgrade should include riders and passengers as well as the root entity. Like
vanilla's standalone fixers, entity and block-entity roots can retain legacy
keys alongside newly written ones.

Unknown mod IDs are preserved; generic format changes can still apply (for example,
an item stack's count and components). At the game's current version a well-formed
compound comes back unchanged. Data older than the first schema is read with
that schema, including unversioned data (`data_version = -1`).

Returns [`NbtUpgradeError`] for a future source version, malformed
data, unavailable legacy datafix tables, or input or output past vanilla's encoded
NBT read depth.

```rust
fn upgrade_nbt(&self, _kind: NbtDataType, _data_version: i32, _nbt: Compound, ) -> Result<Compound, NbtUpgradeError>;
```

## `DisplaysServerHost` (displays)

The server host's methods of the `displays` area, implemented by the game and reached through [`ServerHost`].

### `display`

Side: server.
Narrows an entity to a display, or None for another kind, a stale
handle or a client.

```rust
fn display(&self, entity: EntityRef) -> Option<DisplayRef>;
```

## `DrawClientHost` (draw)

The client host's methods of the `draw` area, implemented by the game and reached through [`crate::ClientHost`].

### `bake_layer`

Side: client.
Entity model layer `layer` baked into its `ModelPart` tree, each part
at its pose, as `EntityModelSet.bakeLayer` bakes it: one a native mod
registered (`register_layer_definitions`), or a prepared vanilla definition by its
`entity-models.json` name (`minecraft:zombie#main`,
`minecraft:player#main`). Layers are indexed once per client resource
load and reload rather than read from disk on each call. The tree is
the caller's own copy: bake it once, as a renderer does, and reuse it
while setting its parts' poses each frame. None for a layer neither
has. API @API:model_layers@.

```rust
fn bake_layer(&self, layer: &str) -> Option<ModelPart>;
```

### `fluid_name`

Side: client.
Fluid `fluid`'s name as the lang names it (`fluid_type.<mod>.<name>`, vanilla's by its block),
else its path in words.

```rust
fn fluid_name(&self, fluid: &str) -> String;
```
