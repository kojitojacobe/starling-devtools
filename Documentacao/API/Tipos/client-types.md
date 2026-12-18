# Tipos: `client-types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/client/types.rs`

The family of a client notification entering the toast queue.

```rust
pub enum ToastKind {
    /// An advancement completed by the local player.
    Advancement,
    /// Newly unlocked recipe displays.
    Recipe,
    /// A tutorial hint, including its progress indicator.
    Tutorial,
    /// A system notice, such as narrator status, backups or pack downloads.
    System,
    /// A toast without one of the above families, including now-playing music.
    Other,
    /// A notification submitted through `ClientHost::add_toast`.
    Mod,
}
```

The optional 16×16 GUI icon of a [`ModToast`].

```rust
pub enum ToastIcon {
    /// Draw this stack's item model, without a count or durability overlay.
    Item(ItemStack),
    /// Draw a sprite from the GUI atlas, identified by its resource name.
    Sprite(Identifier),
}
```

A client mod notification submitted through `ClientHost::add_toast`.

```rust
pub struct ModToast {
    /// Title, drawn in yellow unless styled otherwise.
    pub title: Text,
    /// Optional text under the title.
    pub description: Option<Text>,
    /// Optional icon to the left of the text.
    pub icon: Option<ToastIcon>,
    /// An optional token for replacing a visible or queued mod toast. Use your mod's namespace.
    /// Without a token, each accepted request is a separate toast.
    pub kind: Option<Identifier>,
    /// Milliseconds fully visible, before applying the user's Notification Time multiplier.
    /// `None` uses vanilla `SystemToastId`'s default of 5000 ms.
    pub display_ms: Option<u64>,
}
```

#### Métodos de `ModToast`

- Create a notification with just a title and vanilla's default display time.
  ```rust
  pub fn new(title: Text) -> Self;
  ```
Why a requested toast was not queued.

```rust
pub enum AddToastError {
    /// The host cannot submit notifications to a client window.
    Unavailable,
    /// The title or description could not be represented as game text.
    Text(TextFormError),
    /// The item stack could not be represented as an icon.
    Icon(StackWriteError),
}
```

How clouds are drawn (vanilla's `CloudStatus`, the Clouds option).

```rust
pub enum CloudStatus {
    /// No clouds (`OFF`, `renderClouds:false`).
    Off,
    /// Flat clouds (`FAST`, `renderClouds:fast`).
    Fast,
    /// Volumetric clouds (`FANCY`, `renderClouds:true`).
    Fancy,
}
```

What a key did in an `input_key` event (GLFW's `action`: release 0, press 1, repeat 2).

```rust
pub enum KeyAction {
    /// The key was let go.
    Release,
    /// The key went down.
    Press,
    /// The key is held and the operating system repeats it.
    Repeat,
}
```

A snapshot of the client window's modifier keys.

The bits use GLFW's input-event encoding: shift 1, control 2, alt 4 and super 8.

```rust
pub struct ClientModifiers {
    /// Modifier bits in GLFW's input-event encoding.
    pub bits: u32,
}
```

#### Métodos de `ClientModifiers`

- Construct a snapshot from GLFW modifier bits.
  ```rust
  pub fn new(bits: u32) -> Self;
  ```
- Whether shift is held.
  ```rust
  pub fn shift(self) -> bool;
  ```
- Whether control is held.
  ```rust
  pub fn control(self) -> bool;
  ```
- Whether alt is held.
  ```rust
  pub fn alt(self) -> bool;
  ```
- Whether super is held.
  ```rust
  pub fn super_key(self) -> bool;
  ```
A resolved vanilla key mapping for one running client.

Resolve it with [`vanilla_key_mapping`](crate::prelude::ClientInputClientHost::vanilla_key_mapping)
in `client_setup`. Keep it across rebinding, options replacement, and screen or world changes.
A different client refuses it with [`MappingError::Stale`]; resolve the saved mapping name
against that client. Persist the name, not this handle.

```rust
pub struct VanillaKeyMappingRef {
    pub(super) client_generation: std::num::NonZeroU64,
    pub(super) slot: usize,
}
```

A resolved mod key mapping in the current client's registration roster.

Resolve it with [`mod_key_mapping`](crate::prelude::ClientInputClientHost::mod_key_mapping)
after registration, usually in `client_setup`. Rebinding, resetting and changing screens do not
invalidate it. If the client or its ordered registration roster is replaced, discard the stale
handle and resolve again. Persist the owner and id, not this handle.

```rust
pub struct ModKeyMappingRef {
    pub(super) registry_generation: std::num::NonZeroU64,
    pub(super) slot: usize,
}
```

Why resolving or using a vanilla key mapping, or reading a translated mod key label, was refused.

```rust
pub enum MappingError {
    /// Resolution found no vanilla mapping with the given name.
    Unknown {
        /// The name asked for.
        key: String,
    },
    /// The handle does not belong to the current client or no longer identifies a mapping.
    Stale,
    /// No client mapping backend is available in this host or phase.
    Unavailable,
    /// The translated binding label could not be represented as API text.
    Label(TextFormError),
}
```

Why [`confirm_link`](crate::prelude::ClientInputClientHost::confirm_link) opened no prompt.
Nothing is opened or changed when it is returned.

```rust
pub enum OpenLinkError {
    /// The text is not an http or https URI (`Util.parseAndValidateUntrustedUri`): another
    /// scheme (`file:`, `javascript:`, `ftp:`), no scheme, or a malformed URI such as one with
    /// a space. The scheme is matched without regard to case.
    Invalid,
    /// This host has no native window (a server or a headless host).
    Unavailable,
}
```

Why [`open_path`](crate::prelude::ClientInputClientHost::open_path) opened nothing.

```rust
pub enum OpenPathError {
    /// The path does not exist. No process was started.
    NotFound,
    /// The operating system could not hand the path to the desktop's handler; the text is the
    /// system's own error.
    Failed(String),
    /// This host has no native window (a server or a headless host).
    Unavailable,
}
```

A read-only view of a play packet in `Hooks::client_packet` or `Hooks::client_packet_send`.

The view is valid only during the hook. Only custom payloads expose more
than the packet type. Copy any data you need to keep after the hook returns.

```rust
pub struct ClientPacket<'a> {
    /// The protocol type, such as `minecraft:ping` or `minecraft:custom_payload`.
    /// An id outside the protocol's packet table is reported as `sunrise:unknown`.
    pub id: &'a Identifier,
    /// The channel and bytes of a custom payload; `None` for other packet types.
    pub custom_payload: Option<ClientPayload<'a>>,
}
```

#### Métodos de `ClientPacket`

- Construct a view from a borrowed type identifier and an optional payload view.
  ```rust
  pub fn new(id: &'a Identifier, custom_payload: Option<ClientPayload<'a>>) -> Self;
  ```
A borrowed channel and uninterpreted byte slice from a play custom payload.

```rust
pub struct ClientPayload<'a> {
    /// The namespaced plugin channel, exactly as carried by the packet.
    pub channel: &'a str,
    /// The payload bytes, without the packet id or channel prefix.
    pub data: &'a [u8],
}
```

#### Métodos de `ClientPayload`

- Borrow a custom payload's channel and bytes without interpreting them.
  ```rust
  pub fn new(channel: &'a str, data: &'a [u8]) -> Self;
  ```
Camera values from the most recently extracted world frame.

```rust
pub struct Camera {
    /// The camera position in blocks (x, y, z).
    pub position: [f64; 3],
    /// The eye height above the position, in blocks.
    pub eye_height: f32,
    /// The fraction of the current tick elapsed, 0 to 1.
    pub partial_tick: f32,
    /// The horizontal rotation in degrees.
    pub yaw: f32,
    /// The vertical rotation in degrees; negative looks up.
    pub pitch: f32,
    /// The roll rotation around the view axis in degrees (`ViewportEvent.ComputeCameraAngles`).
    pub roll: f32,
    /// The vertical field of view in degrees.
    pub fov_degrees: f32,
    /// The near clip distance in blocks.
    pub near: f32,
    /// The far clip distance in blocks.
    pub far: f32,
    /// Camera-relative view matrix in column-major order.
    pub view: [f32; 16],
    /// Reversed-Z projection matrix in column-major order.
    pub projection: [f32; 16],
    /// The id of the dimension drawn, such as `minecraft:overworld`.
    pub dimension: String,
}
```

A snapshot of the client's input preferences.

```rust
pub struct ClientInputOptions {
    /// Mouse sensitivity, normally between 0 and 1.
    pub sensitivity: f32,
    /// Whether horizontal mouse movement is inverted.
    pub invert_x: bool,
    /// Whether vertical mouse movement is inverted.
    pub invert_y: bool,
    /// Multiplier applied to mouse wheel movement.
    pub mouse_wheel_sensitivity: f32,
    /// Whether scroll input is reduced to discrete steps.
    pub discrete_scroll: bool,
    /// Whether crouching toggles instead of requiring a held key.
    pub toggle_crouch: bool,
    /// Whether sprinting toggles instead of requiring a held key.
    pub toggle_sprint: bool,
    /// Whether automatic jumping is enabled.
    pub auto_jump: bool,
    /// Whether cinematic smooth camera is active (`Options.smoothCamera`).
    pub smooth_camera: bool,
}
```

Snapshot of the open screen's vanilla recipe book (`RecipeBookComponent.isVisible`,
`RecipeBookPage.hoveredButton`). Returned by `ClientHost::recipe_book`; `None` when the
open screen has no recipe book.

```rust
pub struct RecipeBookView {
    /// Whether the recipe book panel is open (`RecipeBookComponent.isVisible`).
    pub visible: bool,
    /// The recipe button currently under the pointer (`RecipeBookPage.hoveredButton`),
    /// or `None` when the book is hidden or no recipe button is hovered.
    pub hovered: Option<RecipeEntry>,
}
```

#### Métodos de `RecipeBookView`

- Construct a recipe-book view snapshot.
  ```rust
  pub fn new(visible: bool, hovered: Option<RecipeEntry>) -> Self;
  ```
The hovered recipe button's active entry (`RecipeButton.getCollection` / `getCurrentRecipe`).

```rust
pub struct RecipeEntry {
    /// The recipe identifier (`minecraft:oak_planks`), or empty if the server sent a display
    /// with no matching local recipe id.
    pub id: String,
    /// The book's display id (`RecipeButton.getCurrentRecipe`, `RecipeDisplayId`), accepted by
    /// `ClientHost::place_recipe`.
    pub book_id: i32,
    /// Whether this entry can be crafted from the open menu's items (`RecipeCollection.isCraftable`).
    pub craftable: bool,
    /// How many recipes share this button (`RecipeButton.isOnlyOption` is `alternatives <= 1`;
    /// 1 for an individual entry in the alternatives overlay).
    pub alternatives: usize,
    /// Stacks the recipe's result display cycles through.
    pub results: Vec<ItemStack>,
}
```

#### Métodos de `RecipeEntry`

- Construct a hovered recipe-entry snapshot.
  ```rust
  pub fn new(id: String, book_id: i32, craftable: bool, alternatives: usize, results: Vec<ItemStack>, ) -> Self;
  ```
A snapshot of the client's graphics preferences.

```rust
pub struct ClientGraphicsOptions {
    /// Field of view in degrees, 30 to 110.
    pub fov: f32,
    /// Render distance in chunks.
    pub render_distance: i32,
    /// Simulation distance in chunks.
    pub simulation_distance: i32,
    /// Brightness, 0 to 1.
    pub brightness: f32,
    /// Frame rate limit; 260 means unlimited.
    pub max_fps: u32,
    /// Whether vertical sync is on.
    pub vsync: bool,
    /// Whether the window is fullscreen.
    pub fullscreen: bool,
    /// Whether the view bobs while walking.
    pub view_bobbing: bool,
    /// Whether smooth lighting is on.
    pub smooth_lighting: bool,
    /// Particle setting: 0 all, 1 decreased, 2 minimal.
    pub particles: u8,
    /// Entity distance scale.
    pub entity_distance: f32,
    /// Biome blend radius.
    pub biome_blend: i32,
}
```

A snapshot of the client's GUI and accessibility preferences.

```rust
pub struct ClientGuiOptions {
    /// Requested GUI scale; 0 means automatic.
    pub gui_scale: u32,
    /// Attack indicator: 0 off, 1 crosshair, 2 hotbar.
    pub attack_indicator: u8,
    /// Whether the main hand is the left one.
    pub main_hand_left: bool,
    /// Whether the debug screen shows reduced information.
    pub reduced_debug_info: bool,
    /// Current `advancedItemTooltips` preference, toggled with F3+H.
    /// This is the user's preference, independent of a tooltip request's advanced flag.
    pub advanced_item_tooltips: bool,
    /// Whether the high contrast resource pack is on.
    pub high_contrast: bool,
    /// Whether subtitles are shown.
    pub show_subtitles: bool,
    /// Multiplier for how long subtitles and toasts stay.
    pub notification_display_time: f32,
    /// Opacity of the background behind text, 0 to 1.
    pub text_background_opacity: f32,
    /// The "Text Background: Chat only" switch (`backgroundForChatOnly`, on by default): only
    /// chat takes [`Self::text_background_opacity`]; every other backdrop keeps its caller's
    /// default. [`Self::background_opacity`] and [`Self::background_color`] resolve it.
    pub background_for_chat_only: bool,
    /// Menu background blur radius.
    pub menu_blur: i32,
    /// Distortion / screen effect intensity scale (`Options.screenEffectScale`, 0 to 1).
    pub screen_effect_scale: f32,
    /// How far the camera tilts when the player is hurt, 0 (off) to 1 (`damageTiltStrength`,
    /// the Damage Tilt accessibility option): the factor of vanilla's own hurt tilt, so a mod's
    /// camera shake can scale with it as that tilt does.
    pub damage_tilt_strength: f64,
}
```

#### Métodos de `ClientGuiOptions`

- `Options.getBackgroundOpacity(default)`: the opacity of a text backdrop whose own default
  ```rust
  pub fn background_opacity(&self, default_opacity: f32) -> f32;
  ```
- `Options.getBackgroundColor(default)`: black ARGB with [`Self::background_opacity`]'s
  ```rust
  pub fn background_color(&self, default_opacity: f32) -> u32;
  ```
A snapshot of the client's chat preferences.

```rust
pub struct ClientChatOptions {
    /// Which chat is shown: 0 all, 1 commands only, 2 hidden.
    pub visibility: u8,
    /// Whether colours in chat show.
    pub colors: bool,
    /// Whether links in chat are clickable.
    pub links: bool,
    /// Raw `chatOpacity` preference, 0 to 1; text opacity is `value * 0.9 + 0.1`.
    /// Background opacity is [`ClientGuiOptions::text_background_opacity`].
    pub opacity: f32,
    /// Chat scale.
    pub scale: f32,
    /// Chat width, 0 to 1 of its range.
    pub width: f32,
    /// Chat height while the chat is open, 0 to 1 of its range.
    pub height_focused: f32,
    /// Chat height while the chat is closed, 0 to 1 of its range.
    pub height_unfocused: f32,
    /// Chat line spacing.
    pub line_spacing: f32,
    /// Seconds between player chat messages showing.
    pub delay: f64,
}
```

A snapshot of the client's audio preferences.

```rust
pub struct ClientAudioOptions {
    /// Master volume, 0 to 1.
    pub master_volume: f32,
}
```

Borrowed humanoid inputs at arm-pose extraction, shared by players and mobs.
Poses are in main/off-hand order, before listeners answer; item declarations
are already included. Model-specific animation may subsequently adjust the arms.

```rust
pub struct HumanoidRenderState<'a> {
    /// Stack held in the main hand; empty stacks are absent.
    pub main_hand: Option<&'a ItemStack>,
    /// Stack held in the off hand; empty stacks are absent.
    pub off_hand: Option<&'a ItemStack>,
    /// Whether the entity's main arm is its left arm.
    pub main_arm_left: bool,
    /// Whether the entity is currently using an item.
    pub is_using_item: bool,
    /// Hand currently using an item, absent when no item is in use.
    pub use_hand: Option<Hand>,
    /// Elapsed item-use ticks at extraction.
    pub ticks_using_item: i32,
    /// Animation of the item currently being used.
    pub use_animation: UseAnimation,
    /// Whether the entity is swinging an arm (`LivingEntity.isSwinging`, the swing state
    /// itself, not the interpolated animation progress), as extracted for this draw. Both
    /// hands see the same flag, from the first tick of a swing. False for armor stands.
    pub is_swinging: bool,
    /// Selected main-hand pose before any hook answers.
    pub main_arm_pose: ArmPose,
    /// Selected off-hand pose before any hook answers.
    pub off_arm_pose: ArmPose,
}
```

Context and adjustable pose for a first-person hand render.

Translation is in blocks and rotation is in degrees (pitch, yaw, roll).
The renderer applies the transform before the ordinary hand and item poses.

```rust
pub struct HandRender<'a> {
    /// The UUID of the player whose hand is drawn.
    pub player: u128,
    /// The network id of that player.
    pub player_entity_id: i32,
    /// Which hand is drawn.
    pub hand: Hand,
    /// The stack shown in the hand; `None` for the empty main-hand arm.
    pub stack: Option<&'a ItemStack>,
    /// The fraction of the current tick elapsed, 0 to 1.
    pub partial: f32,
    /// The player pitch interpolated for this frame, in degrees.
    pub interpolated_pitch: f32,
    /// The swing progress, 0 to 1.
    pub swing: f32,
    /// The inverse equip height, including the swap animation scale.
    pub equip: f32,
    /// Vanilla packed light at the eyes (`LightCoordsUtil.pack`: block << 4 | sky << 20).
    pub packed_light: u32,
    /// A mod-set offset in blocks; applied before the hand is drawn.
    pub translation: [f32; 3],
    /// A mod-set rotation as pitch, yaw and roll in degrees.
    pub rotation: [f32; 3],
    /// A mod-set uniform scale; 1 leaves the size alone.
    pub scale: f32,
}
```

How a sound fades with distance (`SoundInstance.Attenuation`).

```rust
pub enum SoundAttenuation {
    /// Heard at full volume everywhere.
    None,
    /// Fades linearly to silence at the sound's range.
    Linear,
}
```

A sound about to play, for `play_sound` (`SoundInstance`'s own settings:
vanilla's `getIdentifier`, `getSource`, `getVolume`, `getPitch`, `getX/Y/Z`,
`isLooping`, `getDelay`, `getAttenuation` and `isRelative`).

```rust
pub struct SoundPlay {
    /// The sound event (`minecraft:entity.pig.ambient`).
    pub identifier: String,
    /// The mixer group it plays on.
    pub source: SoundSource,
    /// Finite base volume, before sound-file scaling and `SoundEngine.calculateVolume`.
    /// A volume above 1 can increase attenuation distance before the final volume is clamped.
    pub volume: f32,
    /// Finite base pitch; 1.0 is unchanged before sound-file scaling. The engine clamps the
    /// scaled pitch (`SoundEngine.calculatePitch`).
    pub pitch: f32,
    /// Where it plays, in world blocks or as an offset from the listener when `relative`.
    pub position: [f64; 3],
    /// It restarts when it ends.
    pub looping: bool,
    /// A positive value schedules a repeat that many ticks after a looping sound ends.
    /// Zero or a negative value loops automatically (`SoundEngine.requiresManualLooping`).
    pub delay: i32,
    /// How it fades with distance.
    pub attenuation: SoundAttenuation,
    /// Its position is an offset from the listener, wherever they move.
    pub relative: bool,
    /// How the mixer shapes it: its own gain, filters and reverb sends ([`SoundEffects`], with
    /// every field's range). [`SoundEffects::NONE`] by default, which changes nothing.
    ///
    /// Set at the play (`play_local_sound`, or a `play_sound` edit with `starting` true), and
    /// changed afterwards only on the live refresh of a ticking sound (a `play_sound` edit with
    /// `starting` false, once a tick). A sound that doesn't tick keeps the effects it started
    /// with until it ends: nothing changes them after it starts. A value out of range refuses
    /// the play or the edit ([`SoundEffects::valid`]).
    pub effects: SoundEffects,
    /// Optional seed for choosing the sound variant (`RandomSource.create(seed)`).
    ///
    /// `Some(seed)` seeds the sound instance's random with `seed` (`LegacyRandomSource(seed)`)
    /// without drawing from the client level's random stream. `None` (the default of
    /// [`SoundPlay::ui`] and [`SoundPlay::at`]) lets the engine supply the random: positioned
    /// plays (`!relative`) draw `ClientLevel.random.nextLong()` at the `play_local_sound` call
    /// while a client level is loaded (matching `ClientLevel.playLocalSound`), and relative
    /// plays (`relative`, such as [`SoundPlay::ui`]) use an unseeded random (matching
    /// `SimpleSoundInstance.forUI`) without advancing `ClientLevel.random`. With no client
    /// level loaded, a positioned play is unseeded too and draws from no stream.
    pub seed: Option<i64>,
}
```

How the mixer shapes one sound ([`SoundPlay::effects`]): a gain, a low-pass and a high-pass on
the sound heard directly, and how much of it goes to each of three shared reverbs. A muffled
sound behind a wall takes a low `lowpass` and some `direct` away; a sound in a cave sends to
`cavern`. Every change glides over one output buffer, so moving them each tick never clicks.
[`SoundEffects::NONE`] changes nothing, and a sound with it plays exactly as without effects.

Every field's valid range, inclusive at both ends:

| field | range | off / open |
| --- | --- | --- |
| `gain` | 0 to 1 | 1 |
| `direct` | 0 to 1 | 1 |
| `lowpass` | 20 to 20000 Hz | 20000 (open) |
| `highpass` | 0 to 20000 Hz | 0 (off) |
| `room`, `hall`, `cavern` | 0 to 1 | 0 (no send) |
| `reverb_lowpass` | 20 to 20000 Hz | 20000 (open) |

The cutoffs are in hertz whatever the output's sample rate, so the same value is valid on
every device. NaN, infinities and anything outside a range are refused, never clamped
([`SoundEffects::valid`]): the `play_sound` edit at the start, the live refresh of a ticking
sound and `play_local_sound` all run that one check, and a refused value plays nothing (or
stops a live sound). Inside the mixer, a direct-sound cutoff above the output's Nyquist frequency
(half its sample rate; the mixer stops at 0.49 of the rate) works as that limit: on a 32 kHz
output, `lowpass` 18000 filters as 15680 would. That limit depends on the device, not on the
value, and is not a refusal.

A plain value with no sound id in it, so other audio may take the same type later.

```rust
pub struct SoundEffects {
    /// The whole sound's level, direct and sent, 0 to 1, after its volume and distance. It
    /// doesn't change how far the sound carries.
    pub gain: f32,
    /// The level of the sound heard directly, 0 to 1; the sends keep theirs. Lower it for a
    /// sound heard only around a corner or through a wall.
    pub direct: f32,
    /// The direct sound's low-pass cutoff in hertz, 20 to 20000, independent of the output
    /// rate: at 20000 it is open (no filter). A two-pole Butterworth (12 dB per octave).
    pub lowpass: f32,
    /// The direct sound's high-pass cutoff in hertz, 0 to 20000, independent of the output
    /// rate: at 0 it is off (no filter). A two-pole Butterworth (12 dB per octave).
    pub highpass: f32,
    /// The send to the small room's reverb, 0 to 1: 0.6 s to fall 60 dB, damped above 7000 Hz
    /// (a house, a corridor).
    pub room: f32,
    /// The send to the hall's reverb, 0 to 1: 1.8 s to fall 60 dB, damped above 4500 Hz (a
    /// large build, a ravine).
    pub hall: f32,
    /// The send to the cavern's reverb, 0 to 1: 4.0 s to fall 60 dB, damped above 3000 Hz (a
    /// deep cave).
    pub cavern: f32,
    /// The sends' low-pass cutoff in hertz, 20 to 20000, independent of the output rate: at
    /// 20000 it is open. A one-pole low-pass (6 dB per octave) on what goes to the reverbs.
    pub reverb_lowpass: f32,
}
```

#### Métodos de `SoundEffects`

- Every value is a finite number in its range: `gain`, `direct`, `room`, `hall` and
  ```rust
  pub fn valid(&self) -> bool;
  ```
#### Métodos de `SoundPlay`

- Sound event `identifier` at the listener, not fading with distance, on the interface
  ```rust
  pub fn ui(identifier: &str) -> Self;
  ```
- Sound event `identifier` at `position` on `source`, fading with distance, at volume
  ```rust
  pub fn at(identifier: &str, source: SoundSource, position: [f64;3]) -> Self;
  ```
- The same sound at `volume`.
  ```rust
  pub fn with_volume(self, volume: f32) -> Self;
  ```
- The same sound at `pitch`.
  ```rust
  pub fn with_pitch(self, pitch: f32) -> Self;
  ```
- The same sound shaped by `effects`.
  ```rust
  pub fn with_effects(self, effects: SoundEffects) -> Self;
  ```
- The same sound with an explicit variant-selection seed (`RandomSource.create(seed)`).
  ```rust
  pub fn with_seed(self, seed: i64) -> Self;
  ```
- The same sound looping, with a pause of `delay` ticks between repeats if positive.
  ```rust
  pub fn looping(self, delay: i32) -> Self;
  ```
A sound a client mod started with `play_local_sound`, to follow and control: `state`, `stop`,
`fade`, `move_to` and `set_pitch`. Each handle names one play and is never reused. Once the sound has ended, been
stopped or been cleared (leaving or changing levels stops every sound), the handle is stale: it
reads [`SoundState::Stopped`] and its writes do nothing. It stays valid across a change of
output device, which keeps the sounds playing.

Dropping or overwriting the handle doesn't stop the sound: keep a looping sound's handle while
it plays (stop it before starting another in its place), or nothing can stop it until the
player leaves the level.

```rust
pub struct SoundRef {
    pub(crate) id: u64,
}
```

Where a mod's sound is ([`SoundRef`]'s `state`).

```rust
pub enum SoundState {
    /// Not started yet: queued for the next audio update, waiting out `play_local_sound`'s
    /// `after` ticks, or between a looping sound's repeats (`SoundPlay::looping`'s `delay`).
    Waiting,
    /// Playing (`SoundEngine.isActive`).
    Playing,
    /// Over: it ended, was stopped, faded out or was cleared. It never plays again.
    Stopped,
}
```

What a mod answers to `screen_opening` (`ScreenEvent.Opening`): the screen
that was about to open does not. The first mod to answer wins.

```rust
pub enum ScreenOpening {
    /// `Opening.setCanceled(true)`: the current screen stays open.
    Cancel,
    /// `Opening.setNewScreen(..)`: the answering mod's own screen
    /// (`Host::mod_screen_open`) opens instead, if it can open there (over the
    /// world or the title's screens, not over a book, a prompt or while a
    /// world loads; the screen that was about to open does then). Over the
    /// title, closing it returns to the title screen.
    ModScreen,
    /// `Opening.setNewScreen(..)` with a vanilla screen: `target` opens
    /// instead, as it opens on its own. A target that can't open here (a
    /// title screen in a world, a world's screen on the title or while the
    /// world loads) keeps the screen that was about to open, and the game
    /// logs it.
    Vanilla(ScreenTarget),
}
```

A vanilla screen a mod's `screen_opening` answer opens in place of the one
asked for (`ScreenOpening::Vanilla`): the screens that open with no
arguments, named after the `ScreenView.id` they open with.

```rust
pub enum ScreenTarget {
    /// In a world: the pause menu (`PauseScreen`), `paused`.
    Pause,
    /// In a world: the options (`OptionsScreen`), `options`.
    Options,
    /// In a world: the player's inventory (`InventoryScreen`; the creative
    /// inventory in creative mode), `inventory` or `creative`.
    Inventory,
    /// In a world: the advancements (`AdvancementsScreen`), `advancements`.
    Advancements,
    /// In a world: the statistics (`StatsScreen`), `stats`.
    Stats,
    /// In a world: an empty chat box (`ChatScreen`), `chat`.
    Chat,
    /// On the title: the title screen itself (`TitleScreen`), `title`.
    Title,
    /// On the title: the world list (`SelectWorldScreen`; Create New World
    /// when there is no world), `world_select`.
    WorldSelect,
    /// On the title: Create New World (`CreateWorldScreen`), `world_create`.
    WorldCreate,
    /// On the title: the server list (`JoinMultiplayerScreen`), `multiplayer`.
    Multiplayer,
    /// On the title: Add Server (`EditServerScreen` for a new server),
    /// `add_server`; it returns to the server list.
    AddServer,
    /// In a world or on the title: Video Settings (`VideoSettingsScreen`), `video_settings`.
    VideoSettings,
    /// When HDR output is active on the current renderer: the fullscreen HDR calibration wizard,
    /// `hdr_calibration`. Refused when HDR output is inactive.
    HdrCalibration,
    /// On the title: Direct Connection (`DirectJoinServerScreen`),
    /// `direct_connect`; it returns to the server list.
    DirectConnect,
}
```

Where a mod menu's recipe-book toggle sits: `x` GUI pixels right of the menu's left edge and
`y` below the line `from` names. Vanilla screens place theirs either way:
`leftPos + 5, topPos + 34` is `x: 5.0, y: 34.0, from: Menu`, and
`leftPos + 5, height / 2 - 49` is `x: 5.0, y: -49.0, from: ScreenCentre`.

```rust
pub struct RecipeBookToggle {
    /// Pixels right of the menu's left edge.
    pub x: f32,
    /// Pixels below the line `from` names; negative above it.
    pub y: f32,
    /// What `y` counts from.
    pub from: ToggleOrigin,
}
```

The line a recipe-book toggle's `y` counts from.

```rust
pub enum ToggleOrigin {
    /// The menu's top edge.
    #[default]
    Menu,
    /// The window's vertical centre, as vanilla's `height / 2` (integer division, so an odd
    /// window height rounds down).
    ScreenCentre,
}
```

The stable identifier reported by screen hooks for an observed screen.

```rust
pub struct ScreenId {
    /// The same identifier as [`ScreenView::id`], such as `inventory` or `paused`.
    pub id: String,
}
```

The sign the sign editor is on (`ScreensClientHost::sign_editor`).

```rust
pub struct SignEditView {
    /// The block position of the sign being edited.
    pub pos: BlockPos,
    /// Whether the side being edited is the sign's front (`true`) or back (`false`).
    pub front: bool,
}
```

What a [`ScreenRegion`] is: one of the parts vanilla 26.3 draws outside a container screen's panel.

```rust
pub enum ScreenRegionKind {
    /// The open recipe book's panel (`RecipeBookComponent`, 147 x 166, left of the container's window).
    RecipeBook,
    /// The open recipe book's column of category tabs (`RecipeBookTabButton`s at `xPosTab`, 35 x 27 each, 27 apart),
    /// left of its panel; as tall as the tabs the book shows.
    RecipeBookTabs,
    /// One tab of the creative inventory (`CreativeModeInventoryScreen.extractTabButton`, 26 x 32),
    /// above or below its panel: one region per tab drawn.
    CreativeTab,
    /// The active effects beside the inventory (`EffectsInInventory`), as wide and tall as they draw (compact or
    /// full rows), after `render_inventory_mob_effects` moved or resized them.
    Effects,
}
```

A region of the open screen that the game itself draws outside its container panel ([`ScreenView::rect`]), in
GUI pixels from the window's top left, as `[x, y, width, height]`.

```rust
pub struct ScreenRegion {
    /// What the game draws there.
    pub kind: ScreenRegionKind,
    /// Where: `[x, y, width, height]` in GUI pixels.
    pub rect: [f32; 4],
}
```

#### Métodos de `ScreenRegion`

- A region of `kind` at `rect` (`[x, y, width, height]` in GUI pixels).
  ```rust
  pub const fn new(kind: ScreenRegionKind, rect: [f32;4]) -> Self;
  ```
The open screen, for the screen hooks (`screen_render_post`, the
mouse ones `screen_mouse_button_pressed_pre`, `..._released_pre` and
`screen_mouse_scrolled_pre`, and the key ones
`screen_key_pressed_pre` and `screen_char_typed_pre`): what
it is, its menu and title, where its container panel is, how many slots its
menu has, and where the mouse and the frame's partial tick are.

```rust
pub struct ScreenView<'a> {
    /// One id per `Screen` (`Screen::id`): `inventory`, `creative`, `paused`,
    /// `stats`, `options`, `win`… Stable across releases, so a mod can match
    /// on it. Every container, station and mod window draws on the inventory
    /// screen and so reports `inventory`: tell them apart by `menu` and
    /// `title` (both None on a window the client opened itself) and by
    /// `slots`. The title's own screens report theirs: `title`,
    /// `world_select`, `world_create`, `world_create_flat`, `world_edit`,
    /// `multiplayer`, `add_server`, `direct_connect`…, with no menu, no title
    /// and no slots.
    pub id: &'static str,
    /// The mod whose own screen this view represents when `id == "mod"`, or
    /// `None` for vanilla, title, and overlay screens.
    ///
    /// Carries the owning mod id of the receiving screen snapshot even if a
    /// handler closed it or opened another mod's screen before a Post or
    /// Closing hook ran. Prefer `event.screen.mod_screen` over live
    /// [`crate::ClientHost::mod_screen`] when identifying the screen an event
    /// targeted.
    pub mod_screen: Option<&'a str>,
    /// The type id of the menu the server opened for this screen
    /// (`minecraft:generic_9x3`, `minecraft:furnace`, a mod's own id; a mount's
    /// inventory is `sunrise:mount<n>`). None on a screen without one (the
    /// client's own inventory, creative, the pause menu, stats…) and for a
    /// menu type the client does not know.
    pub menu: Option<&'a str>,
    /// The title the server gave the open menu, if it has one: the component
    /// itself, borrowed as an owned API component tree.
    /// None when the server gave none, on a screen the client opened, and
    /// while playing.
    pub title: Option<&'a Text>,
    /// The screen's container panel in GUI pixels, `[x, y, width, height]`;
    /// the whole window for a screen with none. The panel is where the game
    /// draws the window: 176 wide for most, wider for the merchant and the
    /// beacon, a mod screen's own size for a mod's.
    pub rect: [f32; 4],
    /// The slots the open menu has, as `Game::slots` counts them: the player
    /// inventory's 36, then the container's, the station's, the mod screen's
    /// or the crafting grid's (a screen with no menu of its own still counts
    /// the inventory menu's). Counted, not listed.
    pub slots: usize,
    /// The pointer in GUI pixels (`Screen.mouseX`, `mouseY`, from the
    /// window's top left), as `cursor` gives it: for hover highlights.
    pub mouse: [f32; 2],
    /// This frame's partial tick (`getGameTimeDeltaPartialTick(false)`, 0 to
    /// 1): what the screen draws animation against.
    pub partial_tick: f32,
    /// What the game draws outside `rect`: the book panel and tabs, creative tabs,
    /// and inventory effects. Render.Post sees the current draw, or an empty slice if
    /// Pre canceled it. Input and the earlier render phases see the last published draw
    /// for the screen. Opening, closing, init, screen room and the inventory-effects
    /// layout hook see an empty slice. Hidden regions and areas drawn by other mods
    /// are not included.
    pub regions: &'a [ScreenRegion],
}
```

A camera-local visual light, with no gameplay light or shadow writes.

```rust
pub struct ColoredLight {
    /// The light's position in blocks.
    pub at: [f64; 3],
    /// The colour as `0xRRGGBB`.
    pub rgb: u32,
    /// How far it reaches, in blocks.
    pub radius: f32,
    /// The light's strength.
    pub intensity: f32,
}
```

#### Métodos de `ColoredLight`

- A light at `at` in `rgb`, reaching `radius` blocks at strength `intensity`.
  ```rust
  pub const fn new(at: [f64;3], rgb: u32, radius: f32, intensity: f32) -> Self;
  ```
Layout for a window's [`crate::MenuScreen`]: its size, where
each of the container's slots is (`Slot.x`, `Slot.y`), and the player
inventory's first row (vanilla's is 84; the hotbar is 58 below it) and
left column, from its top left. The screen controls client presentation
and per-slot active/visibility state (`Slot.isActive()`); server-side
placement and pickup rules belong to the menu and its `MenuPart`.

```rust
pub struct MenuScreenLayout {
    /// Positive finite width in GUI pixels. Vanilla's container screens are 176 wide.
    pub width: f32,
    /// Positive finite height in GUI pixels; vanilla's is 166.
    pub height: f32,
    /// Slot geometry at its original backing index. `Some(slot)` shows the slot
    /// initially; `None` (including omitted trailing entries) marks an initially
    /// inactive/hidden slot (`Slot.isActive()`) that can be activated later with
    /// [`crate::prelude::ScreensClientHost::set_screen_slot`]. Don't compact this
    /// list; there are no entries past the backing.
    pub slots: Vec<Option<ScreenSlot>>,
    /// The y of the player inventory's first row; vanilla's is 84.
    pub inventory_y: f32,
    /// The inventory's left column (vanilla's is 8).
    pub inventory_x: f32,
    /// Top left of the armour column, head first with each slot 18 below the last, when the
    /// menu type declares `player_equipment` (`InventoryMenu`'s is `[8, 8]`); unused otherwise.
    /// An empty armour slot shows vanilla's empty-slot sprite for its piece.
    pub armor_x: f32,
    /// See [`Self::armor_x`].
    pub armor_y: f32,
    /// Top left of the off-hand slot when the menu type declares `player_equipment`
    /// (`InventoryMenu`'s is `[77, 62]`); unused otherwise. Empty, it shows the shield sprite.
    pub offhand_x: f32,
    /// See [`Self::offhand_x`].
    pub offhand_y: f32,
    /// Title label position in GUI pixels from the screen's top-left corner.
    /// `None` uses vanilla's `[8, 6]`. Ignored when `own_labels` is true.
    pub title_label: Option<[f32; 2]>,
    /// Inventory label position in GUI pixels from the screen's top-left corner.
    /// `None` uses `[8, height - 94]`, independently of inventory slot positions.
    /// Ignored when `own_labels` is true.
    pub inventory_label: Option<[f32; 2]>,
    /// Sunrise leaves the title and inventory label for the screen's draw callback.
    pub own_labels: bool,
    /// Leave the background to the screen's draw callback, omitting the
    /// default panel and slot frames.
    pub own_background: bool,
    /// The registered recipe book hosted beside this menu. Its declarations must
    /// target this menu; no panel is enabled until authoritative settings arrive.
    /// If the menu declares a book with `MenusRegistrar::menu_recipe_book`, this
    /// field must name that book. Otherwise the book is optional and display-only.
    pub recipe_book: Option<crate::RecipeBookTypeKey>,
    /// Optional 20 × 18 recipe-book toggle position, from this menu's left and, per
    /// [`RecipeBookToggle::from`], its top or the window's centre.
    /// The screen author reserves this area, as vanilla screen templates do.
    /// Without an anchor the engine uses an external gutter; if none fits,
    /// the book is refused with a diagnostic while the menu remains usable.
    pub recipe_book_toggle: Option<RecipeBookToggle>,
    /// The recipe book's result ghost gets a 24 × 24 frame, vanilla's
    /// `AbstractRecipeBookScreen.isBiggerResultSlot` for a crafting-table-sized result. Off by
    /// default.
    pub recipe_book_big_result: bool,
}
```

One visible container slot, including vanilla's `Slot.getNoItemIcon`.
Its index in [`MenuScreenLayout::slots`] is the menu's backing index.

```rust
pub struct ScreenSlot {
    /// Top-left in GUI pixels relative to the screen.
    pub position: [f32; 2],
    /// GUI sprite identifier, such as `minecraft:container/slot/ingot`.
    /// Drawn at 16 × 16 only when the displayed stack is empty, including
    /// quick-craft previews. Unknown sprites draw the missing texture,
    /// matching vanilla's `Slot.getNoItemIcon`.
    pub no_item_icon: Option<String>,
}
```

An item the panel shows (`panel_items`): its id
(`minecraft:diamond`), a count (1 draws none) and its components beyond
the item's own, in vanilla's item syntax, or "".

```rust
pub struct Stack {
    /// The item identity, resolved once at load.
    pub item: ItemKey,
    /// How many are in the stack.
    pub count: u32,
    /// The stack's data components, as the game's JSON form.
    pub components: String,
}
```

How a mod's item panel (`panel_items`) looks (`panel_style`).

```rust
pub enum PanelStyle {
    /// The recipe book's page arrows and a plain search box (the default).
    #[default]
    RecipeBook,
    /// A recipe viewer's: square page buttons on a bar over the items and
    /// the viewer's search box, as Sunrise's Recipes panel draws them.
    Viewer,
    /// JEI's look on Minecraft 1.12: the items flush with the screen's right
    /// edge under a row of square page buttons that always shows (they wrap
    /// around), the viewer's search box at the foot of the screen with a
    /// settings button beside it that opens the mod's page in Options > Mods,
    /// and a whole slot lit under the pointer.
    Classic {
        /// The search box under the window when there is room below it (JEI's
        /// "center search bar"), else under the items.
        centred_search: bool,
        /// Lay the panel out beside a window at least this wide, centred on
        /// the screen (a recipe screen the mod draws over the container);
        /// 0 for the container's own.
        window_width: u16,
    },
}
```

What the player did on a native mod's panel (`panel_event`).

```rust
pub enum PanelEvent {
    /// A click on an item of the panel, by its index in
    /// `panel_items`' list: a right click as it goes down, a left click as
    /// it comes up without having become a drag (`Dropped`), or as it goes
    /// down while a stack is carried.
    Clicked {
        /// The item's index in the panel's list.
        index: u32,
        /// Whether it was a right click.
        right: bool,
    },
    /// The search box's text, each time it changes: the player's edit, or
    /// the owner's own `panel_search` once its box draws. The same event for
    /// both, so the filter changes in one place.
    Search(String),
    /// A physical key (`key.keyboard.r`) went down
    /// while the pointer was on an item: a slot of the screen's, or the
    /// panel's.
    Key {
        /// The key's name, such as `key.keyboard.r`.
        key: String,
        /// The item the pointer was on.
        stack: Stack,
    },
    /// A click on a slot of a recipe the panel shows (`panel_recipes`): the
    /// recipe's index in the page's `recipes` and the slot's in it (the results
    /// come after the slots), and the stack it showed then.
    SlotClicked {
        /// The recipe's index in the panel's list.
        recipe: u32,
        /// The slot's index in the recipe; results come after the slots.
        slot: u32,
        /// The stack the slot showed then.
        stack: Stack,
        /// Whether it was a right click.
        right: bool,
    },
    /// The action button of the recipe at this index of the `panel_recipes`
    /// page.
    Action(u32),
    /// The player turned the `panel_recipes` page: the index of the first
    /// recipe now shown.
    Page(u32),
    /// The `panel_recipes` page's back button; the mod decides what follows
    /// (`panel_recipes(mod_id, None)` shows the items again).
    Back,
    /// The player picked the tab at this index of the `panel_recipes` page's
    /// `tabs`.
    Tab(u32),
    /// The player dragged an item off the panel's `panel_items` list and let
    /// go of it outside the panel, over the open screen (JEI's ghost
    /// ingredient drag). A drag starts once the pointer moves 4 GUI pixels
    /// with the left button held on an item; until then the press is a
    /// click, which comes as `Clicked` on its release while the list still
    /// has that item at its index. The press belongs to the menu open when it
    /// went down: dropping it back on the panel, Escape, the window losing
    /// focus, and that menu closing or being replaced cancel it, and a
    /// screen hook that cancels the release drops it; none of these sends
    /// anything. The game moves nothing and no screen hears the release:
    /// the mod decides what the drop does (a filter slot of a menu it knows,
    /// say) and checks it on its own server.
    Dropped {
        /// The dragged item, as the mod sent it.
        stack: Stack,
        /// Where it was let go, in GUI pixels from the window's top left
        /// (`Screen.mouseX`, as `ScreenView::mouse` gives it).
        x: f32,
        /// As `x`, down from the top.
        y: f32,
    },
}
```

The client's ordinary crosshair hit (`Minecraft.hitResult`), within the
current interaction ranges. Entity handles belong to the current client
level's epoch, including dragon parts; a replacement level invalidates them.

```rust
pub enum CrosshairTarget {
    /// The crosshair is on a block.
    Block {
        /// The block's position.
        pos: BlockPos,
        /// The block's state.
        state: BlockState,
        /// Where on the block the ray hit.
        hit: BlockHit,
    },
    /// The crosshair is on an entity.
    Entity {
        /// The entity under the crosshair.
        entity: EntityRef,
        /// The hit point in blocks.
        point: [f64; 3],
    },
}
```

One boss bar the client shows (vanilla's `LerpingBossEvent`), as
`customize_boss_event_progress` reads it. Any bar the server sends: mob,
raid and `/bossbar` ones alike.

```rust
pub struct ClientBossBar {
    /// The bar's UUID, as the server's boss event packets name it.
    pub uuid: u128,
    /// The title drawn above the bar.
    pub name: Text,
    /// The fill drawn this frame, 0 to 1 (`getProgress`, eased toward the
    /// server's value).
    pub progress: f32,
    /// The bar's color.
    pub color: BossBarColor,
    /// The notches drawn over it.
    pub overlay: BossBarOverlay,
    /// Whether it darkens the sky (`shouldDarkenScreen`).
    pub darken_screen: bool,
    /// Whether it plays the boss music (`shouldPlayBossMusic`).
    pub play_boss_music: bool,
    /// Whether it thickens the fog (`shouldCreateWorldFog`).
    pub create_world_fog: bool,
}
```

What the player used last to navigate a screen (`net.minecraft.client.InputType`).

```rust
pub enum InputType {
    /// No input recorded yet.
    #[default]
    None,
    /// Mouse click (`MouseHandler.onButton`).
    Mouse,
    /// Arrow-key navigation (`Screen.keyPressed`).
    KeyboardArrow,
    /// Tab / Shift+Tab navigation (`Screen.keyPressed`).
    KeyboardTab,
}
```

#### Métodos de `InputType`

- Whether the last input type was mouse (`InputType.isMouse`).
  ```rust
  pub fn is_mouse(self) -> bool;
  ```
- Whether the last input type was keyboard navigation (`InputType.isKeyboard`).
  ```rust
  pub fn is_keyboard(self) -> bool;
  ```
The currently focused widget on the open screen
(`ContainerEventHandler.getCurrentFocusPath()` + `AbstractSliderButton.canChangeValue`).

```rust
pub struct ScreenFocus {
    /// Bounding rectangle `[x, y, width, height]` in GUI pixels (`ScreenRectangle`).
    pub rect: [f32; 4],
    /// Whether the focused widget is a slider currently taking horizontal arrow edits
    /// (`AbstractSliderButton.canChangeValue`).
    pub slider_editing: bool,
}
```

#### Métodos de `ScreenFocus`

- Construct a focus snapshot from its GUI rectangle and slider-edit state.
  ```rust
  pub fn new(rect: [f32;4], slider_editing: bool) -> Self;
  ```
One scrollable area drawn on the open screen (`AbstractScrollArea`).

```rust
pub struct ScreenScrollArea {
    /// Bounding rectangle `[x, y, width, height]` in GUI pixels (`getRectangle`).
    pub rect: [f32; 4],
    /// Current vertical scroll offset in GUI pixels (`scrollAmount`).
    pub scroll_amount: f32,
    /// Maximum vertical scroll offset in GUI pixels (`maxScrollAmount`).
    pub max_scroll_amount: f32,
}
```

#### Métodos de `ScreenScrollArea`

- Construct a scroll-area snapshot.
  ```rust
  pub fn new(rect: [f32;4], scroll_amount: f32, max_scroll_amount: f32) -> Self;
  ```
- Whether this area can still scroll upward toward `0.0` (`AbstractScrollArea.scrollAmount`).
  ```rust
  pub fn can_scroll_up(&self) -> bool;
  ```
- Whether this area can still scroll downward toward `max_scroll_amount` (`AbstractScrollArea`).
  ```rust
  pub fn can_scroll_down(&self) -> bool;
  ```
Container slots (`AbstractContainerMenu.slots`) and scrollable regions
(`AbstractScrollArea`) drawn on the open screen.

```rust
pub struct ScreenTargets {
    /// Container or creative inventory slot rectangles `[x, y, width, height]` in GUI pixels.
    pub slots: Vec<[f32; 4]>,
    /// Scrollable regions on the current screen.
    pub scroll_areas: Vec<ScreenScrollArea>,
}
```

#### Métodos de `ScreenTargets`

- Construct a targets snapshot.
  ```rust
  pub fn new(slots: Vec<[f32;4]>, scroll_areas: Vec<ScreenScrollArea>) -> Self;
  ```