# Hooks: Cliente e Render (parte 3/3)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `screen_render_foreground`, `screen_render_inventory_mob_effects`, `screen_render_post`, `screen_render_pre`, `screen_room`, `screen_transparent_background`, `section_visibility`, `shader_params`, `sound_engine_load`, `standalone_models`, `submit_custom_geometry`, `substitute_inline_images`, `texture_atlas_stitched`, `toast_add`, `viewed_level_sound`, `visuals`, `window_resize`

### `screen_render_foreground`

The open screen has drawn its contents (`ScreenEvent.Render.Foreground`, vanilla's point before the deferred tooltips and the preedit overlay). Not cancellable. Tooltips, the dragged stack and the preedit overlay draw over this hook; use `screen_render_post` for drawing over the screen's tooltips. It does not fire when `screen_render_pre` cancelled. Fires once a frame on the window, for the screens `screen_render_post` covers: a screen of the game's, the title's own screens, Win and Options. Not while playing with no screen, nor for a server dialog, the server pack, link and code-of-conduct prompts, a book or a sign editor drawn over gameplay. Draw with `native_fill`, `native_sprite` and `native_text`; `screen.rect` is the screen's container panel (or the whole window). Receives `&dyn ClientHost` while drawing reads the widget override table: change widgets from a tick, input or widget callback; the effect shows on the next frame.
Side: client.

```rust
fn screen_render_foreground(&self, host: &dyn ClientHost, event: &mut ScreenRenderForegroundEvent<'_>);

pub struct ScreenRenderForegroundEvent {
    pub draw: & 'a mut dyn DrawContext,
    pub screen: & 'a ScreenView < 'a >,
}
```

### `screen_render_inventory_mob_effects`

Ahead of the effect panels beside the survival and creative
inventories (`ScreenEvent.RenderInventoryMobEffects`, vanilla's
`EffectsInInventory.extractRenderState`): `available_space` is the
width in GUI pixels right of the container, at least 32 (with no effect
to show, or less room, vanilla draws nothing and this does not fire).
`compact` picks icons over full panels (vanilla's choice is compact
under 120) and `horizontal_offset` shifts the stack right (negative
left). Set `canceled` and the panels are not drawn: draw your own with
`screen_render_post`. Once a frame while the screen draws them,
on the window only; if the effects space changes within a frame (the
recipe book opening between two layout builds), it is asked again for
the new space. The exclusion areas follow this choice in the same frame.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_render_inventory_mob_effects(&self, host: &dyn ClientHost, event: &mut ScreenRenderInventoryMobEffectsEvent<'_>) -> Flow;

pub struct ScreenRenderInventoryMobEffectsEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub available_space: i32,
    pub compact: bool,
    pub horizontal_offset: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_render_post`

The open screen has drawn itself and its tooltips (`Screen.render`,
the point of `ScreenEvent.Render.Post`): draw over it with
`native_fill`, `native_sprite` and `native_text`, `screen.rect` being
its container panel (or the whole window) and `screen.id` the screen
it is. Once a frame on the window, never while playing with no screen;
`&dyn ClientHost` reads and draws only while the screen reads the widget override table
(change widgets from a tick, input or widget callback; the effect shows on the next frame).
The Win and Options screens call it on their own path, after their drawing.

The screens drawn over gameplay (a server dialog, the server pack,
command, link and code-of-conduct prompts, a book, a sign editor) fire
it once a frame after the topmost overlay draws and before context menus
and toasts, with their `ScreenView.id` (`dialog`, `server_pack_prompt`,
`command_prompt`, `link_prompt`, `code_of_conduct`, `book_view`,
`book_edit`, `sign_editor`) and the whole window as `rect` (suppressing
`screen_render_post` on any screen covered underneath). The title's own
screens (`title`, `world_select`, `world_create`, `multiplayer`…) fire
it too, their `screen.id` from the title state machine and the whole
window their `rect`, when no dialog or prompt covers them.
Side: client.

```rust
fn screen_render_post(&self, host: &dyn ClientHost, event: &mut ScreenRenderPostEvent<'_>);

pub struct ScreenRenderPostEvent {
    pub draw: & 'a mut dyn DrawContext,
    pub screen: & 'a ScreenView < 'a >,
}
```

### `screen_render_pre`

Before the open screen draws itself (`ScreenEvent.Render.Pre`, vanilla's `Screen.renderWithTooltips`): draw to put something under it, or set `canceled` and the screen is not drawn, and neither is its `screen_render_background` or `screen_render_foreground`. The world, the HUD layers and the toasts still draw, and `screen_render_post` still fires. Fires once a frame on the window, for the screens `screen_render_post` covers: a screen of the game's, the title's own screens, Win and Options. Not while playing with no screen, nor for a server dialog, the server pack, link and code-of-conduct prompts, a book or a sign editor drawn over gameplay. Draw with `native_fill`, `native_sprite` and `native_text`; `screen.rect` is the screen's container panel (or the whole window). Receives `&dyn ClientHost` while drawing reads the widget override table: change widgets from a tick, input or widget callback; the effect shows on the next frame.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_render_pre(&self, host: &dyn ClientHost, event: &mut ScreenRenderPreEvent<'_>) -> Flow;

pub struct ScreenRenderPreEvent {
    pub draw: & 'a mut dyn DrawContext,
    pub screen: & 'a ScreenView < 'a >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_room`

Room for a mod's own panels beside the open container screen's window, in GUI pixels:
`left` and `right` start at 0; raise one to the width your panel takes on that side of the
window, its gap included, and leave it be otherwise. A room on the left is measured from
the recipe book open beside the window (its selected tab included), not from the window.
Later mods see earlier mods' answers: keep the larger
(`event.right = event.right.max(mine)`). When the left room, the recipe book, the window and
the right room all fit across the screen, the window and the book move right by half the
left room less half the right room (each rounded down), so the four stay centred as
vanilla's recipe book moves the window right to make room for itself
(`RecipeBookComponent.updateScreenPosition`); when they don't fit, or a mod menu's recipe
book toggle would leave the screen, nothing moves. Version 2: a left room was added, so
another mod's left answer can change or cancel the move a right-only answer gets.
The query's `ScreenView::rect` is pre-reservation. Later draw/input views expose the
shifted window; check the room you asked against the viewport before drawing in it.
Keep this query pure and cheap. Its answer is memoized for the frame and screen; recursive
queries during dispatch see zero. Asked once a
frame while the player's inventory, a container or a mod's menu screen is open, not for the
creative inventory, a merchant's or a beacon's screen, nor while the recipe book covers the
window of a narrow screen; an answer that changes geometry builds the layout again in the
same frame (slots, book and effect panels move with the window). Not finite or below 0
counts as 0. Beyond NeoForge: a mod there reads the container screen's `leftPos` but has no
event to move it, so it draws in the space that's left.
Side: client.

Every mod gets `event.right` in order and may add, change or remove right.

```rust
fn screen_room(&self, host: &dyn ClientHost, event: &mut ScreenRoomEvent<'_>);

pub struct ScreenRoomEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub left: f32,
    pub right: f32,
}
```

### `screen_transparent_background`

`Screen.renderTransparentBackground`: draws the translucent dark background
behind an in-game screen (inventory, container, creative, book, sign, editor).
Set `canceled` (or return `Flow::Cancel`) to suppress the vanilla dark gradient,
allowing a mod to draw its own background or apply menu background blur
via `Host::apply_screen_blur`. API @API:screen_transparent_background@.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_transparent_background(&self, host: &dyn ClientHost, event: &mut ScreenTransparentBackgroundEvent<'_>) -> Flow;

pub struct ScreenTransparentBackgroundEvent {
    pub screen: & 'a str,
    pub batch: & 'a mut dyn DrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `section_visibility`

A chunk section in the player's current level is about to mesh: return one
`SectionVisibility` or `None`. `input` is the raw section with its one-block border, read
before any mod hid a state. `SectionCell::State` gives the canonical `BlockState`.
Biome reads give the stored registered key, or `None` for a missing column or an
unresolved biome slot.
Asked on the client world thread before the section goes to a meshing worker, including
remeshes after a neighbouring column arrives or unloads, a resource reload, or
`ClientHost::refresh_render_visibility`. A first all-air compile is
skipped if no mod contributes section geometry. Other levels drawn through level views
do not call this hook. Answers
only take away, and every mod's are combined, so no mod brings back what another hid. An
answer that breaks a bound is refused whole, logged once, and the section draws without
it. With no mod listening, the mesher pays nothing.
Side: client.

Return `Some` to give one answer, or `None` to abstain. The game collects each mod's answer in order.

```rust
fn section_visibility(&self, host: &dyn ClientHost, event: &mut SectionVisibilityEvent<'_>) -> Option<SectionVisibility>;

pub struct SectionVisibilityEvent {
    pub input: & 'a SectionVisibilityInput,
}
```

### `shader_params`

The values native mods hand their shader packs in this frame,
`partial` ticks past the last tick (0 to 1): a pack's WGSL reads
them as `frame.mods` (eight `vec4<f32>`). Write the slots your own
pack reads; a mod that bundles its pack as `native-<mod id>` is the
one that pack is for. Asked once a frame while a pack is on; a value
that isn't finite reads as 0 (`native_shader_params_now`).
Side: client.

```rust
fn shader_params(&self, host: &dyn ClientHost, event: &mut ShaderParamsEvent<'_>);

pub struct ShaderParamsEvent {
    pub partial: f32,
    pub params: & 'a mut [[f32 ; 4] ; 8],
}
```

### `sound_engine_load`

The sound engine opened its output (`SoundEngineLoadEvent`): once at window start, after each resource reload (with the `context` of the new resource generation) and when the output device changes. Nothing fires with no sound output (no device, or audio turned off). Client-side only.
Side: client.

```rust
fn sound_engine_load(&self, context: &dyn LoopContext, event: &mut SoundEngineLoadEvent);

pub struct SoundEngineLoadEvent {
}
```

### `standalone_models`

Models no blockstate names, registered once on the client before resources load.
Use [`StandaloneModelsEvent::register_model`] for plain files or
[`StandaloneModelsEvent::register`] to bind a baker and its file dependencies.
Every resource load rebakes both from the active pack files. Failed bakes publish
no model and log the registering mod. Look up results through `RenderAssets::model`
in or after `model_baking_completed`.
Side: client.

```rust
fn standalone_models(&self, context: &RegistrationContext, event: &mut StandaloneModelsEvent<'_>);

pub struct StandaloneModelsEvent {
    pub(super) registrations: & 'a mut Vec < StandaloneModelRegistration >,
}
```

### `submit_custom_geometry`

Submit unlit geometry after particle submission, before opaque rendering
(NeoForge 26.3 `SubmitCustomGeometryEvent`, vanilla `LevelRenderer.submitFeatures`).
Client-only, noncancellable. `view` lends the frame's `Camera`, world partial tick, game
time, improved-transparency state and visible `RenderableSection` slice. Submit from
extracted state.
Side: client.

```rust
fn submit_custom_geometry(&self, host: &dyn ClientHost, event: &mut SubmitCustomGeometryEvent<'_>);

pub struct SubmitCustomGeometryEvent {
    pub view: & 'a mod_api :: WorldRenderView < 'a >,
    pub draw: & 'a mut dyn WorldDrawContext,
}
```

### `substitute_inline_images`

Propose inline images for one nonempty, translated text run in chat history or on either
face of a sign, after legacy formatting and before wrapping, measuring and bidi reordering.
Existing inline objects are not passed to the hook. The `run` is one resolved style span;
ranges cannot cross spans or line breaks. Push UTF-8 byte ranges into `images`, in priority
order. The first valid, nonoverlapping proposal wins in hook dispatch order. Missing sprites
and invalid ranges are ignored, leaving the original characters available to later proposals.

An accepted range draws one 8×8 `minecraft:gui` sprite or dynamic texture glyph with an
advance of 8, using the span's color, or white when the span has none; on a sign, the
sign's dye never tints it.
Chat hover and click use the span's style at the glyph's displayed position.
The source component, chat history and signatures, and sign editing are not changed.
Cached layout can reuse answers while the text, resources, sprite geometry and enabled mods
are unchanged. To animate a glyph, update the pixels of the same dynamic texture id. A
sign draws a dynamic texture as a quad of its own, under the same one lookup rule as chat
(a live dynamic texture of that id, then the atlas); one released after the sign's text was
laid out draws the missing texture until the text is laid out again.
Side: client.

Each mod receives its own empty `event.images` batch; every entry it adds is recorded
as that mod's.

```rust
fn substitute_inline_images(&self, host: &dyn ClientHost, event: &mut SubstituteInlineImagesEvent<'_>);

pub struct SubstituteInlineImagesEvent {
    pub run: & 'a str,
    pub images: & 'a mut Vec < InlineImageReplacement >,
}
```

### `texture_atlas_stitched`

An atlas was stitched and published (`TextureAtlasStitchedEvent`): `atlas` names it. Fires
once per atlas, the blocks' first and then the GUI's, during atlas publication before the
model manager applies. Model lookups still see the previous generation (none at startup).
It precedes `client_setup` on startup and `client_resources_reloaded` on later reloads.
Listeners ordered after the model manager apply after both stitches. A refused prepare
fires nothing. Look the sprites a mod draws up here, once, and keep what it finds until the next stitch of that
atlas: `texture_sprites` for [`TextureAtlas::Blocks`], `gui_sprite` for
[`TextureAtlas::Gui`]. Never look them up by name every frame. A sprite of an atlas the mod
registered (`register_texture_atlases`) is stitched into its own texture, not the shared GUI
atlas: the [`AtlasRegion`] `gui_sprite` answers for it holds UVs local to that texture, so
draw it by its name (`TextureAtlasRegistration::sprite_name`), which selects the owning
texture, and never combine its UVs with another sprite's atlas. Client-side.
A panic rolls back the callback's journaled writes; the mod is reported and its callback skipped for
the session without suppressing other mods' notifications.
Side: client.

```rust
fn texture_atlas_stitched(&self, host: &mut dyn ClientHost, event: &mut TextureAtlasStitchedEvent);

pub struct TextureAtlasStitchedEvent {
    pub atlas: mod_api :: TextureAtlas,
}
```

### `toast_add`

A client toast is about to enter its queue (`ToastAddEvent`). Return
`Flow::Cancel` to discard only this candidate, before slot allocation,
animation or sound. `kind` identifies its family; music is `Other`.
Replace `title` and `description` to change the displayed components.
For advancements the title is the frame label and the description is
the advancement name. Existing recipe/system toasts updated in place
do not fire another add event. Requests from `ClientHost::add_toast` enter as
`ToastKind::Mod`, including requests that would replace an existing mod toast.
Integrated-server error notices are new system toast candidates on the owning
client, not on the server or its guests.
Pending chunk I/O reports stay with that window when the world closes.
Client-lib and title producers prepare candidates for the game to admit
with a `ClientHost` before applying.
Diagnostics naming a mod's panicking callback are not candidates for
this hook and cannot be edited or cancelled.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn toast_add(&self, host: &dyn ClientHost, event: &mut ToastAddEvent<'_>) -> Flow;

pub struct ToastAddEvent {
    pub kind: mod_api :: ToastKind,
    pub title: & 'a mut Text,
    pub description: & 'a mut Option < Text >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `viewed_level_sound`

A sound of a level the server opened for viewing (#3716) reached this client, and the
client asks where in the player's own level to play it. `level` is the viewed level's
handle (what `host.level` gives for it) and `position` the sound's position there; `sound`,
`source` and `seed` are the server's. `play_at` starts as None, and a sound left None is not
played. Set it to a position in the player's level and the sound plays there, as the
player's own level plays a sound packet (no distance delay), with the `volume` and `pitch`
the listeners leave and the same seed. A non-finite `play_at` is not a placement. Volume
and pitch are passed to the sound engine without a separate veto. Only a server of
`sunrise:levels` revision 3 sends these. A sound bound to an entity of the viewed level
has that entity's position there and plays at `play_at` without following it. Sounds of
the player's own level ask `play_level_sound_at_position` and `play_level_sound_at_entity`,
never this hook. With no listener the sound is dropped after
one check, with nothing decoded or allocated. Client-side. Diverges from upstream: new
hook, a Sunrise addition with no NeoForge counterpart.
Side: client.

```rust
fn viewed_level_sound(&self, host: &mut dyn ClientHost, event: &mut ViewedLevelSoundEvent<'_>);

pub struct ViewedLevelSoundEvent {
    pub level: LevelRef,
    pub sound: & 'a Identifier,
    pub source: SoundSource,
    pub position: [f64 ; 3],
    pub volume: f32,
    pub pitch: f32,
    pub seed: i64,
    pub play_at: & 'a mut Option < [f64 ; 3] >,
}
```

### `visuals`

The world frame's local, world-space rim and colored-light sources.
Push requests; Sunrise validates and limits them before rendering.
Called only while a world is visible.
Side: client.

```rust
fn visuals(&self, host: &dyn ClientHost, event: &mut VisualsEvent<'_>);

pub struct VisualsEvent {
    pub rims: & 'a mut Vec < BlockRim >,
    pub lights: & 'a mut Vec < ColoredLight >,
}
```

### `window_resize`

After a window resize or applying a changed GUI scale, fullscreen, or Unicode font setting.
`width` and `height` are physical pixels; `gui_width` and `gui_height` are scaled GUI pixels.
Fires only when physical or scaled dimensions change.
Side: client.

```rust
fn window_resize(&self, host: &mut dyn ClientHost, event: &mut WindowResizeEvent);

pub struct WindowResizeEvent {
    pub width: u32,
    pub height: u32,
    pub gui_width: u32,
    pub gui_height: u32,
}
```
