# Métodos do host (parte 2/4): draw … keys

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: estes são os métodos chamados direto no host do hook (`host.metodo(...)`), por área.
`*Host` vale nos dois lados (leitura), `*ServerHost` só com `&mut dyn ServerHost`, `*ClientHost` só no
cliente. Métodos de um objeto específico ficam nos handles (pasta `Handles/`).

Áreas neste arquivo: draw, effects, entities, fluids, item_entities, item_particles, items, keys

## `DrawContext` (draw)

Drawing surface lent to a HUD, screen or tooltip hook. Coordinates are in logical GUI pixels.
Use [`Self::with_scissor`] to clip the full context, including widgets and scenes, or
[`Self::draw_gui`] to draw a checked group of primitives with a scoped pose and scissor.

### `draw_gui`

Lend a [`GuiCanvas`] with an identity pose for one drawing group, within the context's
current scissor. Draws commit in order on `Ok(())`; returning a refusal with `?` or
unwinding discards the whole group, including successful nested scopes. Return
[`GuiDrawError::Abort`] to discard it explicitly. The callback's own state changes
and independent host calls are not rolled back.

```rust
fn draw_gui(&mut self, draw: &mut dyn FnMut(&mut dyn GuiCanvas) -> Result<(), GuiDrawError>, ) -> Result<(), GuiDrawError>;
```

### `draw_menu_background`

`Screen.renderMenuBackground`: draws the tiled menu background (32x32) across `rect`
(`[x, y, w, h]` in GUI pixels). If `in_world` is true, uses the dark translucent
texture (`gui/inworld_menu_background`); otherwise uses the opaque dirt-like
texture (`gui/menu_background`). API @API:screen_transparent_background@.

```rust
fn draw_menu_background(&mut self, rect: [f32;4], in_world: bool);
```

### `draw_menu_background_with_piping`

[`draw_menu_background`](Self::draw_menu_background), then - when `piping` - vanilla's list
header and footer separators, as `BackgroundWithPipingWidget` draws them: a two-pixel
header immediately above `rect` and a two-pixel footer immediately below it, both as wide
as `rect`, in the same in-world or menu style. `piping` false draws exactly what
`draw_menu_background` does. A negative or non-finite rectangle draws nothing when piping.

```rust
fn draw_menu_background_with_piping(&mut self, rect: [f32;4], in_world: bool, piping: bool);
```

### `draw_scene`

Draws `blocks`, a scene of block states at positions of its own (not
the world's), into the box `rect` (x0, y0, x1, y1, GUI pixels) of a
screen's `batch`, seen as `view` says: Create's Ponder scenes. Each
block is drawn with its model, full bright and shaded by face, a face
against a solid neighbour in the scene left out; a block with an
`entity` (a mod's) is drawn by `block_entity_submit` as in the
world too, its `spin` parts turning with the game time. What lies
outside the box is cut off, and the scene has a depth of its own, so
it never covers the screen's other drawing or is covered by it but in
the order drawn. Draw it from a client screen callback such as
one installed with [`crate::MenuScreen::with_draw`].

The scene may live too: entities standing in it (`scene.entities`, the
descriptions [`entity`](Self::entity) takes, prepared and drawn by the same
path, sorted with the blocks) and particles (the blocks' own animate ticks,
`SCENE_ANIMATE_PICKS` picks a tick among its blocks, and the mod's), ticked by
a clock the scene owns, kept per calling mod and clock id. A scene of blocks
alone keeps no state. Refused by name ([`SceneError`]): over a cap (16
entities, 512 live particles, 4 animating scenes a frame), an entity
`entity` would refuse, or input that isn't drawable. A nonpositive or nonfinite scale
is `BadView` before anything else happens: it keeps no scene, advances no clock and
spends none of the frame's animation budget.
API @API:scenes_in_screens@.

```rust
fn draw_scene(&mut self, rect: [f32;4], scene: &Scene, view: SceneView, ) -> Result<(), SceneError>;
```

### `ellipsize`

`IFontExtension.ellipsize`: `text` when it fits `width` GUI pixels, else its longest start
that fits with `"..."` after it. When even the ellipsis is at least as wide as `width`,
the text is trimmed without one, so the result stays inside `width` where a character
allows. The styles of the kept spans are kept, and the ellipsis is unstyled. A non-finite
or negative width returns empty text. [`TextFormError`] when the text's component metadata
cannot be represented.

```rust
fn ellipsize(&self, text: &Text, width: f32) -> Result<Text, TextFormError>;
```

### `entity`

Draws living entity `entity` standing in `view.rect`, `view.size` GUI
pixels a block, turned as `view.look` says: vanilla's
`InventoryScreen.renderEntityInInventoryFollowsMouse` (`GuiEntityLook::At`
the cursor) and `renderEntityInInventory` (`GuiEntityLook::Turned`), as
a mob page, an entity icon or a data model's mob shows it. It is drawn by
its type's renderer as in the world (a mod's `register_entity_renderers`
renderer and `register_entity_layers` layers included, else the vanilla
model), full bright, lit by `Lighting.ENTITY_IN_UI`'s two lights, with a
depth of its own and cut off at the box. A client's call, available
with [`crate::MenuScreen::with_draw`], `render_gui_post`, or `screen_render_post`.

```rust
fn entity(&mut self, entity: &GuiEntity, view: GuiEntityView) -> Result<(), GuiEntityError>;
```

### `fill`

A rectangle in GUI pixels, `argb` (0x78000000 is the extras' box).

```rust
fn fill(&mut self, rect: [f32;4], argb: u32);
```

### `fill_gradient`

`GuiGraphics.fillGradient`: fill `[x, y, w, h]` in GUI pixels, blending from straight-alpha
ARGB `top` at `y` to `bottom` at `y + h`. [`Self::with_scissor`] clips the ramp without
changing its colours. Zero area, inversion on exactly one axis, or non-finite geometry
draws nothing. With both axes inverted, the bounds are sorted and the colours flipped,
keeping `top` at `y`, now the lower edge. For a posed or checked draw, use
[`GuiCanvas::fill_gradient`] inside [`Self::draw_gui`].

```rust
fn fill_gradient(&mut self, rect: [f32;4], top: u32, bottom: u32);
```

### `fluid`

Fluid `fluid` (`minecraft:water`, `mymod:oil`) drawn as a square with its top left at `at`, `size`
GUI pixels wide (16 in a slot): the sprite its look names (`data/<mod>/sunrise/fluid/<name>.json`)
tinted with its colour, else a flat square of the colour, which vanilla water and lava have. What a
recipe viewer draws for a fluid stack; the slot and the amount are the mod's.

```rust
fn fluid(&mut self, fluid: &str, at: [f32;2], size: f32);
```

### `gui_draw_item_with`

Draw an item stack with custom count/decoration text (or None) at `at` in GUI units.
Uses the same nonresident stack encoding as `item_stack`, not write validation.

```rust
fn gui_draw_item_with(&mut self, stack: &ItemStack, at: [f32;2], text: Option<&str>);
```

### `gui_nine_slice`

Vanilla's nine-slice widget rendering. `color` is ARGB, as `fill` uses.

```rust
fn gui_nine_slice(&mut self, sprite: &str, rect: [f32;4], color: u32);
```

### `gui_tooltip`

A vanilla tooltip at the cursor, in GUI pixels. This local draw has no serialization
depth cap, but unrepresentable component metadata refuses the tooltip before drawing.

```rust
fn gui_tooltip(&mut self, lines: &[Text], at: [f32;2]) -> Result<(), TextFormError>;
```

### `item`

Item `item`'s icon (`mymod:machine`) with its top left at `at`,
`size` GUI pixels square (16 in a slot); false for an unknown item.

```rust
fn item(&mut self, item: ItemKey, at: [f32;2], size: f32) -> bool;
```

### `item_model`

Item `item`'s icon drawn with model `model` (`minecraft:paper` as
`mymod:wheel_icon`, an `item_model` of a content mod's), as [`Self::item`]
draws one; false for an unknown item.

```rust
fn item_model(&mut self, item: ItemKey, model: &str, at: [f32;2], size: f32) -> bool;
```

### `item_stack`

Stack drawing does not enforce resident count or damage maxima. Unknown
item identities or unrepresentable component payloads still refuse drawing.
Draw a stack and its slot decorations, except the count, at `at`,
`size` GUI pixels square. False when nothing was drawn: an unknown item
or an empty stack (air, or a count of 0, as `ItemStack.isEmpty`).

```rust
fn item_stack(&mut self, stack: &ItemStack, at: [f32;2], size: f32) -> bool;
```

### `model_3d`

Draws an item or a resolved standalone model in 3D at `view.at`, `view.size` GUI pixels a
block, under the 3x4 `view.transform` the caller gives (any rotation, roll included), as
Create's symmetry wand screen draws its wand and its mirror. Orthographic, in the frame
`x` right, `y` up, `z` towards the viewer.

- The item stack is borrowed for this call. The item is drawn as a slot draws it (its
  model's `gui` display transform, then `view.transform`, lit with the GUI light that
  model asks for: flat items side lit, block-like items front lit); its count, damage bar
  and cooldown are not drawn.
- A model is drawn full bright and shaded by face, as the blocks of a scene are.
- Both subjects have a depth of their own, so a draw never intersects what the screen
  drew before or after it, and later drawing covers it in call order. An item's faces meet
  each other by depth, as a model's do, and its enchantment glint follows them; the
  OptiFine CIT glint layers of a stack are not drawn on this path yet (sunrise#3555). There
  is no z input. Both are cut by the clips opened with [`DrawContext::with_scissor`], as
  `fill` is.

A client's call, available with [`crate::MenuScreen::with_draw`], `render_gui_post`,
or `screen_render_post`. A `minecraft:air` stack returns `Ok(())` without using the view or
converting components.
A non-air item with an unreadable component override returns [`Gui3dError::InvalidStack`].
Per call it draws the subject's baked quads, the cached
model a slot's item uses, with nothing on the tick path.

```rust
fn model_3d(&mut self, subject: Gui3dSubject<'_>, view: Gui3dView) -> Result<(), Gui3dError>;
```

### `quad`

A quad of corners `points` (in order round it) in GUI pixels, `argb`:
a wedge, a slanted bar, or another shape that [`Self::fill`] can't draw.

```rust
fn quad(&mut self, points: [[f32;2];4], argb: u32);
```

### `scrolling_text`

`GuiGraphics.drawScrollingString`: `text` centred in `rect` (`[x, y, w, h]` in GUI
pixels, as [`fill`](Self::fill) takes it) when it fits, in `argb`; when it is wider than
the rectangle, its left edge is pinned to `rect` and the line slides back and forth on the
GUI clock inside a clip to `rect`, as vanilla's `ActiveTextCollector.defaultScrollingHelper`
does. A zero or negative width or height draws nothing. [`TextFormError`] when the text's
component metadata cannot be represented.

```rust
fn scrolling_text(&mut self, text: &Text, rect: [f32;4], argb: u32, ) -> Result<(), TextFormError>;
```

### `size`

The GUI's size in GUI pixels, width then height.

```rust
fn size(&self) -> [f32;2];
```

### `sprite`

Part `src` (`[x, y, w, h]` in the sprite's own pixels) of sprite
`name` (a GUI atlas sprite by its id, `container/slot` or a mod's `mymod:panel`, another
texture the atlas holds such as vanilla's `gui/...` files; a client mod's dynamic texture
is not one: draw it with `GuiCanvas::texture`),
drawn stretched into `dst` (`[x, y, w, h]` in GUI pixels), every texel multiplied by
`tint` (`0xAARRGGBB`, a fluid's colour) when there is one. False when there is
no such sprite.

```rust
fn sprite(&mut self, name: &str, src: [f32;4], dst: [f32;4], tint: Option<u32>) -> bool;
```

### `sprite_inscribed`

`GuiGraphicsExtractorExtension.blitInscribed`: sprite `name` at its largest size that keeps
its aspect ratio inside `rect` (`[x, y, w, h]` in GUI pixels), centred in it. False when
the sprite is unknown or the rectangle has no area.

```rust
fn sprite_inscribed(&mut self, name: &str, rect: [f32;4]) -> bool;
```

### `sprite_region`

A raw stretched sub-region of sprite `name`: `src` (`[x, y, w, h]` in sprite pixels) drawn
into `dst` (`[x, y, w, h]` in GUI pixels), every texel multiplied by `tint`
(`0xAARRGGBB`) when there is one. Unlike [`Self::sprite_whole`] this ignores the sprite's
`gui.scaling`, so it is the right primitive for a texture region a widget resizes itself.
False when the sprite is unknown or either rectangle has no area.

```rust
fn sprite_region(&mut self, name: &str, src: [f32;4], dst: [f32;4], tint: Option<u32>, ) -> bool;
```

### `sprite_whole`

`GuiGraphics.blitSprite` of the whole sprite `name` into `dst` (`[x, y, w, h]` in GUI
pixels), honouring the sprite's `gui.scaling`: nine-sliced, tiled, or stretched when it
has none. Every texel is multiplied by `tint` (`0xAARRGGBB`) when there is one. False when
the sprite is unknown or the rectangle has no area. Use [`Self::sprite_region`] for a raw
stretched sub-region instead of the metadata-aware whole sprite.

```rust
fn sprite_whole(&mut self, name: &str, dst: [f32;4], tint: Option<u32>) -> bool;
```

### `text`

Plain text at `[x, y]` in GUI pixels, with straight-alpha `argb` (`0xFFFFFFFF` is opaque
white). Fully transparent text draws nothing. For a styled [`Text`], use
[`GuiCanvas::text`] inside [`Self::draw_gui`].

```rust
fn text(&mut self, text: &str, at: [f32;2], argb: u32, shadow: bool);
```

### `text_scaled`

A plain line as in [`Self::text`], scaled about `at`, its top-left corner. For styled
text use [`GuiCanvas::text`] in a [`GuiCanvas::scope`] with translate to `at`, scale,
then translate back, as with vanilla's GUI pose.

```rust
fn text_scaled(&mut self, text: &str, at: [f32;2], scale: f32, argb: u32, shadow: bool);
```

### `text_width`

The width of `text` in GUI pixels as [`Self::text`] draws it (`Font.width`).

```rust
fn text_width(&self, text: &str) -> f32;
```

### `text_width_styled`

`Font.width(Component)`: the width of styled `text` in GUI pixels, as the default font
measures it (component styles and children included). 0 for text with no drawn glyphs.

```rust
fn text_width_styled(&self, text: &Text) -> f32;
```

### `text_with_font`

Draw formatted [`Text`] at `(x, y)` in GUI pixels, in `argb` (`0xAARRGGBB`) with optional
drop shadow. `font` applies where the text has no explicit font. An unknown font ID uses
missing glyphs, not `minecraft:default`. Returns the drawn width in GUI pixels, or
[`TextFormError`] if the text's component metadata cannot be represented. Local text
is not subject to serialization limits.

```rust
fn text_with_font(&mut self, font: &Identifier, text: &Text, at: [f32;2], argb: u32, shadow: bool, ) -> Result<f32, TextFormError>;
```

### `tiled_sprite`

Repeats sprite `sprite` across `rect` (`[x, y, w, h]` in GUI pixels) with each tile
sized `size` GUI pixels square, tinted by `argb`. False when the sprite is not in the HUD atlas.
API @API:screen_transparent_background@.

```rust
fn tiled_sprite(&mut self, sprite: &str, rect: [f32;4], size: f32, argb: u32) -> bool;
```

### `with_scissor`

Run `draw` with the full drawing context clipped to `rect` (`[x, y, w, h]` in GUI pixels,
as [`fill`](Self::fill) takes it), like `GuiGraphics.enableScissor` / `disableScissor`.
Draw through the context passed to the callback. Clips nest by intersection; a nonpositive
extent clips everything. The enclosing clip is restored when the callback returns or
unwinds. [`GuiClipRefusal`] means the callback was not called.

The callback returns `()` and the scope does not roll back draws. For a fallible group
of primitives with a local pose and scissor, use [`GuiCanvas::scope`] inside [`Self::draw_gui`].

```rust
fn with_scissor(&mut self, rect: [f32;4], draw: &mut dyn FnMut(&mut dyn DrawContext), ) -> Result<(), GuiClipRefusal>;
```

### `wrap_text`

`GuiGraphicsExtractor.textWithWordWrap`'s layout: `text` split into lines no wider than
`width` GUI pixels, breaking at spaces where possible and inside a word only when it is
wider than the line. The width is floored to whole GUI pixels first, so a fractional width
gives the same layout as its floor. A single glyph wider than the whole width is kept on
its own line rather than split (vanilla `StringSplitter`'s exception), so that line can be
wider than `width`. Each line keeps the component styles it was built from, and an empty
or non-finite width, or text with no characters, returns an empty list. A line break
consumes the space it broke at. [`TextFormError`] when the text's component metadata cannot
be represented.

```rust
fn wrap_text(&self, text: &Text, width: f32) -> Result<Vec<Text>, TextFormError>;
```

## `BlockEntityDrawContext` (draw)

What a block entity, mob or player submit hook draws with, in blocks under a pose stack (`PoseStack`): one per hook call.

### `animation_time`

The frame on this client's animation clock, in ticks: what turns `spin` parts.
It counts the ticks this client's level has run plus a phase that holds on pause
or `/tick freeze` and resumes without a jump. `/tick step` advances it by whole
ticks. The server's time updates never set it back, unlike `game_time`. Each
client counts from its own start, so it means nothing on the server or to another client.

```rust
fn animation_time(&self) -> f64;
```

### `block`

Draws `state`'s baked block model under the current draw pose with its
default tints, matching vanilla's `SubmitNodeCollector.submitBlockModel`.
Resolve states once through `host.block_states()` (or pass an event's
resolved `BlockState`) rather than parsing properties each frame. A
moving part that is not a block is a standalone model ([`Self::model`]).
The state's selected model parts, atlas coordinates and tints are bound to the active
resources. Returns `false` for an unknown state; a valid empty model draws nothing.

```rust
fn block(&mut self, state: BlockState) -> bool;
```

### `block_entity`

Draws `entity`, a block entity a mod carries (a moving structure's chest, sign, banner or
another mod's machine), under `draw`'s current pose and light, as vanilla's
`BlockEntityRenderDispatcher` extracts and submits one. The pose starts at the block's
lower north-west corner as in a block entity's own submit; the light is `draw.light`, which
the caller samples itself; the overlay is vanilla's `NO_OVERLAY`.

A block entity of the game goes through the engine's vanilla renderer for its block state
(`entity.state`), read from `entity.fields.nbt`, with no case for any type. A mod's goes
to its registered [`BlockEntityPart`](crate::BlockEntityPart) submit with the entity as a
[`BlockEntityDataView`]. A type with no renderer draws nothing and returns `Ok(())`, as the
dispatcher does when it finds none.

Nothing ticks. The renderer has no level, so what it reads from one is its default:
a double chest draws as a single closed chest, an enchanting table as its closed book
lying on it, a conduit inactive, an end portal and gateway on every face with no beam,
a banner's flag at rest, a beacon with no beam (its sections are computed in a tick it
never gets), and a spawner or a bed, which have no block entity renderer here, nothing.
Animations driven by tickers (chest lids, the bell's shake, the enchanting book, conduit
rotation) stay at rest: build a new [`SceneBlockEntity`] when the data changes. The dispatcher's `shouldRender` culling is skipped, since the caller's
entity was already culled; the block entity's own position is never used.

Returns [`BlockEntityDrawRefusal::Nested`], drawing nothing, when called from inside a
mod's submit that `block_entity` itself dispatched. One level is allowed: input a mod
controls must never recurse without end, and a carried block entity is drawn from an
entity renderer, not from inside another block entity's draw.

```rust
fn block_entity(&mut self, entity: &SceneBlockEntity) -> Result<(), BlockEntityDrawRefusal>;
```

### `crumbling`

While `on`, what is drawn next by `quad`, `cube`, `block`, `model` and `terrain_model`
receives the breaking crack at this position (`ModelFeatureRenderer.CrumblingOverlay`, as
`ChestRenderer` covers the parts it chooses): that geometry is drawn again under the
stage's `destroy_stage_0..9` sprite in the frame's `DESTROY` pass, after the block
entities, wherever [`Self::crumbling_stage`] is `Some` at draw time. Items, text,
`model_part` and `fluid_box` are never covered. Off by default; lasts until
`crumbling(false)` or the end of the draw. With `keep`, the marked geometry shows
the current stage, starting, advancing and clearing as the crack does, with no new
`block_entity_submit`, and under `spin` the crack turns with it. Models drawn
under it are drawn as vertices, not instanced copies, while their block is
cracked. Display only, a client's call.

```rust
fn crumbling(&mut self, on: bool);
```

### `crumbling_stage`

The breaking stage, `0..=9`, being drawn at this block entity's position, or `None`
when nobody is mining it or the draw is not a world block entity's (an entity, a mob
model or a preview). It is `Some` at the cracked block and at each extra position its
`break_progress_positions` answer gave, for the local player's crack and for other
players' (`BlockEntityRenderState.breakProgress`; the highest stage at a position when
several players mine it). Read when the block entity is submitted: geometry kept with
`keep` is not submitted again as the stage changes, so mark it with
[`Self::crumbling`] and let the game apply the stage each frame.

```rust
fn crumbling_stage(&self) -> Option<u8>;
```

### `cube`

Draws a box from `from` to `to` (texels of 16 per block, as a block
model's element) under `draw`'s pose, with the faces given, by
`Direction` (down, up, north, south, west, east), baked as a model
element's are (`FaceBakery`), times the 0xRRGGBB `tint`. A turned box
is drawn under a turned pose (`BlockEntityDraw::rotate_about`). False
when a face's sprite is unknown; that face is left out.

```rust
fn cube(&mut self, from: [f32;3], to: [f32;3], faces: [Option<CubeFace<'_>>;6], tint: u32, ) -> bool;
```

### `fluid_box`

Draws `stack` as a still fluid filling `bounds` (`[x0, y0, z0, x1, y1, z1]` in blocks
under `draw`'s pose), as a tank's contents: `minecraft:water`, `minecraft:lava` or any
fluid with a look (`data/<mod>/sunrise/fluid/<name>.json`; a registered fluid without a
look or sprite falls back to `minecraft:missingno`). A stack's components change
nothing: pass `options.argb` to colour a potion-like stack. Each face tiles the fluid's
animated still sprite (`block/water_still`, a look's `sprite`; a look with no sprite draws
its tint flat), one tile per block, cut at whole-block lines and keeping each part's
place in its tile, with no inset of the box. The tint is the fluid's (water `0xFF3F76E4`,
lava white, a look's `tint`, grey `0xFF9A9A9A` when it has none, as `fluid` draws it), not the biome's water
colour, unless `options.argb` replaces it. Sky light stays as `draw.light`; block light
rises to the fluid's `light_level` (15 for lava). No face is shaded by direction. Faces are sorted far to
near, alpha blended, culled from behind and write depth, drawn with the block entities
before the level's translucent terrain. An empty or unresolved stack, or reversed or
non-finite bounds, draws nothing; valid quads are submitted individually up to the
device's vertex and index buffer capacity for the combined entity batch.

```rust
fn fluid_box(&mut self, stack: &FluidStack, bounds: [f32;6], options: FluidBoxOptions);
```

### `game_time`

The level's game time, for animations.

```rust
fn game_time(&self) -> i64;
```

### `instance_group`

Draws a retained [`InstanceGroupRef`] under `draw`'s current pose: each live copy in the
group is transformed by the group transform and then by `draw`'s pose stack. Works in
entity renderers, entity layers, block entities, and screen scenes. Stale, destroyed, or
disabled-owner groups return [`GroupError::Stale`] without appending geometry.

```rust
fn instance_group(&mut self, group: InstanceGroupRef) -> Result<(), GroupError>;
```

### `item`

Draws `stack` under `draw`'s pose as an item is drawn in the world
(`ItemModelResolver.updateForTopItem` and `ItemStackRenderState.submit`), centred on the
pose's origin, in its model's `display` transform: `Fixed` as a
campfire's or an item frame's, `Ground` as a dropped item's. `seed`
picks among random models (a campfire passes its slot plus its
position's hash). `owner_yaw` makes the block entity the item's
owner (`ItemOwner`), at the block's centre and turned that many
degrees (`getVisualRotationYInDegrees`), as a shelf is: a compass on
it points to its target from there. None draws it with no owner, as
a campfire does. False for an empty stack or one with no model. The
client's copy of a block entity has no item slots (`entity.items` is
empty there): send the stacks you draw in
`block_entity_update_tag` and read them from `entity.nbt`.

```rust
fn item(&mut self, stack: &ItemStack, display: ItemDisplayContext, owner_yaw: Option<f32>, seed: i32, ) -> bool;
```

### `item_tinted`

[`Self::item`] with every vertex it draws, tinted layers included, multiplied by the
straight-alpha `0xAARRGGBB` `argb`, as a buffer source that multiplies each vertex colour
draws it: an item fading in or out, a ghost item, a tinted display. The display transform,
owner, seed and light are [`Self::item`]'s. `0xFFFFFFFF` draws exactly what [`Self::item`]
draws.

Below an alpha of 255, the item's quads draw as `RenderTypes.entityTranslucent` blends:
alpha blended with depth writes, in the entity pass before banner patterns and the
glint overlay, so a patterned shield keeps its base, patterns and glint in order. They are
drawn in submission order, not sorted, and stay in that pass with improved transparency on
too. Each pixel's coverage is the asked alpha times the texture's: an enchanted item's
glint draws after it at the same depth, adding light as vanilla's glint render types do,
at its own strength and without raising that coverage.

A zero alpha (`argb >> 24 == 0`) draws nothing and returns false: the stack is not
resolved, so its model hooks do not run for that call. Otherwise false as [`Self::item`]
answers.

```rust
fn item_tinted(&mut self, stack: &ItemStack, display: ItemDisplayContext, owner_yaw: Option<f32>, seed: i32, argb: u32, ) -> bool;
```

### `keep`

Keeps what this call drew, with neither `block_entity_submit` nor
`block_entity_render_bounding_box` called until its state, block entity,
light, resource packs or the font's glyph cache change. A kept draw not drawn
for 100 ticks is dropped, and the next frame that draws the block submits it
again. A draw that fills the frame's entity quad batch is not kept (it may have
been cut short; a later frame with room extracts it again), even when it fits
exactly. Parts marked with `spin` keep turning on the
animation clock (`animation_time`); other geometry stays as submitted. Do not bake frame-dependent
values into kept vertices: item glint and time-dependent item models stop
where they were, and neighboring blocks do not invalidate the cache.

```rust
fn keep(&mut self);
```

### `level_light`

Lights what is drawn next by the level's sky and block light. Each element uses
one level-light sample, at its centre under the pose and any applied `spin`:
the unit-cell centre for `block`, `model` and `terrain_model`, the box midpoint
for `cube`, or the mean of the corners for `quad`. Baked emission and other
per-channel light floors still apply. Items, text and other draws keep the fixed
light setting. `set_light` returns to fixed light, which is the default.

Works in world block-entity and entity renderers. Level-less scenes, previews
and mob model frames use the fixed light, as does an element whose sample centre
lies outside the representable cell coordinates. With `keep`, geometry under
`spin` is sampled again each frame without a new submit; stationary geometry keeps
the light it was drawn with until the draw is invalidated.

```rust
fn level_light(&mut self);
```

### `light`

The fixed light setting, even while [`Self::level_light`] is enabled. It starts
as the block's or entity's light: 16 times sky light in bits 0..8 and 16 times
block light in bits 8..16.

```rust
fn light(&self) -> u32;
```

### `model`

Draws the resolved standalone model under `draw`'s pose: unturned, from
the block's lower north-west corner, lit by `draw.light`. Faces with a tint
index are multiplied by `tint` (`0xAARRGGBB`, the same as [`crate::WorldQuad::color`];
`0xFFFFFFFF` for none), alpha included. Faces with no tint index stay opaque.
A stale generation or absent slot returns an error without appending geometry.

```rust
fn model(&mut self, model: ModelRef, tint: u32) -> Result<(), ModelError>;
```

### `model_part`

Draws model part `part` and the parts under it under `draw`'s pose, as
vanilla's `ModelPart.render` does: each part moved to its place (in
texels, 16 to a block), turned about z, then y, then x, and scaled,
its faces textured from `sprite` (`mymod:entity/golem`, a content
mod's `assets/mymod/textures/entity/golem.png`, or vanilla's
`entity/zombie/zombie`) times the 0xRRGGBB `tint`. A part that isn't
`visible` draws nothing, one that skips drawing (`skip_draw`) only its
children. A mob's model is built in the model's own frame (+y down,
its front towards -z, its feet 24 texels down): in `render_living_pre`,
`draw.scale([1.0, -1.0, -1.0])` then `draw.translate([0.0, -1.501,
0.0])` first, as `LivingEntityRenderer` does. False for an unknown
sprite. API @API:model_layers@.

```rust
fn model_part(&mut self, part: &ModelPart, sprite: &str, tint: u32) -> bool;
```

### `partial`

The frame's partial tick, 0 to 1 (`BlockEntityRenderState`).

```rust
fn partial(&self) -> f32;
```

### `pop`

`PoseStack.popPose`; the block's own pose is never popped.

```rust
fn pop(&mut self);
```

### `prepared_item`

Draws a [`PreparedItemRef`] resolved by
[`ClientRenderClientHost::prepare_item`](crate::prelude::ClientRenderClientHost::prepare_item)
under `draw`'s current pose, matching [`Self::item`] without resolving the stack's model
again. A stale or destroyed handle draws nothing and returns [`ModelError::StaleModel`].

```rust
fn prepared_item(&mut self, item: PreparedItemRef) -> Result<(), ModelError>;
```

### `push`

`PoseStack.pushPose`: `pop` comes back to the pose as it is now.

```rust
fn push(&mut self);
```

### `quad`

Draws a quad with `corners` in blocks under `draw`'s pose, in a model
face's order (top left, bottom left, bottom right, top right as seen
from its front), textured with the `uv` rectangle (u0, v0, u1, v1 in
texels of 16 per side) of `sprite` (`mymod:entity/screen`,
`mymod:block/casing`, `block/stone`) times the 0xRRGGBB `tint`
(0xFFFFFF for none). True when the quad's four vertices are appended to the current
draw; false, with nothing appended, for an unknown sprite, a transformed position or UV
that is not finite, or a quad the frame's batch has no room for, as
[`Self::textured_quad`] answers. Its UVs are texels of 16; those of
[`Self::textured_quad`] are unit.

```rust
fn quad(&mut self, sprite: &str, corners: [[f32;3];4], uv: [f32;4], tint: u32) -> bool;
```

### `rotate_about`

Turns what is drawn next by `degrees` about `axis` (counterclockwise
seen from the axis' positive end, as `Axis.rotationDegrees`) through
`pivot`, in blocks from the pose's origin: `[0.5; 3]` is the block's centre.

```rust
fn rotate_about(&mut self, axis: [f32;3], degrees: f32, pivot: [f32;3]);
```

### `scale`

Scales what is drawn next by `by` about the pose's origin.

```rust
fn scale(&mut self, by: [f32;3]);
```

### `set_light`

Lights what is drawn next with `light` (as `native_draw_light` reads it).

```rust
fn set_light(&mut self, light: u32);
```

### `spin`

What is drawn next turns by itself: `degrees_per_tick` degrees each tick of the
animation clock (`animation_time`; a shaft at `rpm` turns `rpm * 0.3`), about `axis`
through `pivot`, both in blocks from the block's corner whatever the pose,
counterclockwise seen from the axis' positive end. Its angle is
`animation_time * degrees_per_tick + phase`: parts drawn with the same speed keep
their phases apart (a cog meshing with its neighbour). Draw the part at rest; the
game turns it each frame, and with `keep` without asking again until the block
entity changes. With a new speed, pass `old_angle - animation_time() * new_speed`
as the phase to keep the part where it was. For `quad` and `cube`, directional
shading follows the turn. Light stays fixed unless `level_light` is on. Until
`still` or the next `spin`. Entity renderer and mob model frames draw it at rest.

```rust
fn spin(&mut self, axis: [f32;3], pivot: [f32;3], degrees_per_tick: f32, phase: f32);
```

### `still`

What is drawn next stands still again, after `spin`.

```rust
fn still(&mut self);
```

### `terrain_model`

Draws the resolved standalone model under `draw`'s pose, as [`Self::model`] places it,
with the terrain's own materials: the block sprites (animated, mipmapped as the options
set, sampled as vanilla's moving blocks are: linear minification, nearest
magnification), back faces culled, colour and depth written as opaque terrain, lit by
`draw.light` raised by each quad's own emission. `options` picks the material
(each quad's `solid`, `cutout` or `cutout_mipped`, or one for all: cutout discards
under alpha 0.1, cutout-mipped under 0.5), the directional
shading (independent of light), one sprite drawn as another with moved UVs, a UV
shrink, and a `0xRRGGBB` tint on quads with a tint index. What a machine's belts,
shafts and casings draw with. A stale generation or absent slot returns [`ModelError`]
without appending geometry; otherwise quads are submitted individually (missing sprites
fall back to `minecraft:missingno`, an unmatched `uv_shift` is a no-op, and invalid
primitives are skipped individually).

```rust
fn terrain_model(&mut self, model: ModelRef, options: TerrainModelOptions<'_>, ) -> Result<(), ModelError>;
```

### `text`

Draws `text` under `draw`'s pose as vanilla's `Font.drawInBatch` draws a component in
the world (a sign's line, a text display's): in the pose's x-y plane, one unit a font
pixel, y down, its left end at `at`, facing +z. Scale the pose first as a sign does
(`draw.scale([1.0 / 64.0, -1.0 / 64.0, 1.0 / 64.0])` for its letters, 8 pixels high).
Styles are drawn as name tags and text displays draw them: each span's colour (the
rest in the 0xRRGGBB `color`), bold, italic, underline, strikethrough, obfuscated, its
font, inline objects and `§` codes, right-to-left text in visual order. `glowing` text
is full bright (a glow ink sac's), the rest lit by `light`. With `outline`, a 0xRRGGBB
colour (`Some(0)` is black), each glyph is ringed with it as glowing sign text is
(`Font.drawInBatch8xOutline`; nine glyphs' worth of quads each). Returns the width
drawn, in font pixels (`Font.width`): centre a line by starting it at minus half its
width. Obfuscated glyphs change only when the block is drawn again: kept text stands
still. Clamp text read from NBT, and widen `block_entity_render_bounding_box`
for a long line. Unrepresentable component metadata returns `TextFormError` before
drawing; the local component has no serialization depth cap. API @API:draw_text@.

```rust
fn text(&mut self, text: &Text, at: [f32;2], color: u32, glowing: bool, outline: Option<u32>, ) -> Result<f32, TextFormError>;
```

### `text_width`

The width of `text` in font pixels, as `text` draws it, styles included
(`Font.width`), to lay a line out before drawing it.

```rust
fn text_width(&self, text: &Text) -> f32;
```

### `textured_quad`

Draws a quad of `corners` in blocks under `draw`'s pose, in `quad`'s corner order, showing
the client mod's dynamic texture (`create_dynamic_texture`) that `render_type` was made
for (`RenderAssets::entity_solid`, `entity_cutout` or `entity_translucent`, as vanilla's
`RenderTypes.entitySolid(texture)`, `entityCutout` and `entityTranslucent` are), times the
0xRRGGBB `tint` (0xFFFFFF for none). `uv` is each corner's texture coordinate, one per
corner in the order of `corners`, in unit coordinates: 0 to 1 is the texture once, and
the texture repeats beyond it. A monitor shows its whole texture with
`[[0.0, 0.0], [0.0, 1.0], [1.0, 1.0], [1.0, 0.0]]`. `quad`'s UVs are texels of 16.

The texture is looked up each frame the quad draws, not when it is submitted:
`update_dynamic_texture` shows on the next frame with no new geometry, and kept geometry
(`keep`) stays valid. A texture released after the quad was submitted draws the missing
texture, as vanilla's `TextureManager.getTexture` answers after `release`. Light follows
`quad`: `set_light`, `level_light`, and `unlit(true)` for full bright and no directional
shading. `cutout` and `translucent` discard texels under alpha 0.1
(`ALPHA_CUTOUT`); `translucent` blends, writes depth and, outside a shader pack, sorts far
to near. `solid` keeps the entity shader's alpha discard too, where vanilla's
`ENTITY_SOLID` has none: give it an opaque texture. Under a shader pack the quad draws through the pack's entity program (the
block entity program in a block entity's draw), with its texture bound as the entity
texture.

It takes only a dynamic texture id: a render type made for any other id, such as a
texture in the resource packs, draws nothing and returns false.

Returns true when the quad's four vertices are appended to the current draw. Returns
false, appending nothing, when `render_type` is not one of the three texture-taking
built-ins or is stale, when no dynamic texture named by it is live, when a corner or UV
is not finite, when the frame's batch has no room for the quad, or in a first-person hand
or arm draw (`render_hand`, `render_arm`). It never panics.

```rust
fn textured_quad(&mut self, render_type: RenderTypeRef, corners: [[f32;3];4], uv: [[f32;2];4], tint: u32, ) -> bool;
```

### `translate`

Moves what is drawn next by `by`, in blocks.

```rust
fn translate(&mut self, by: [f32;3]);
```

### `unlit`

While `on`, what is drawn next by `item`, `block`, `cube`, `quad`, `model` and
`model_part` skips directional face shading (brightness 1.0) and draws at full-bright
light (block and sky 15), whatever the light setting or [`Self::level_light`]. The
lightmap is still sampled there, so what changes its top cell (night, `darkness`,
coloured lights) still reaches it. Stands for NeoForge's unlit render types
(`NeoForgeRenderTypes.getItemCutoutUnlit`, `getItemTranslucentUnlit`, their glint
variants, `getEntityUnlitTranslucent`): a hologram, a glowing display, a projected item.
An item's enchantment glint still draws over it; `terrain_model` keeps its own
shading option and text its own `glowing`. Off by default; lasts until `unlit(false)`
or the end of the draw. A client's call.

```rust
fn unlit(&mut self, on: bool);
```

### `view`

Read-only frame state for the world view this draw belongs to.

[`Self::partial`], [`Self::game_time`] and [`Self::animation_time`] are shorthands
returning the same values as this view. In [`DrawContext::draw_scene`], the view carries
the scene's camera and clock with `camera_entity_eye: None`.

```rust
fn view(&self) -> &WorldRenderView<'_>;
```

## `CameraDrawContext` (draw)

What a [`BlockScreenEffectRenderer`](crate::BlockScreenEffectRenderer) draws with: quads in
camera space, in blocks, with `+x` right, `+y` up and the camera at the origin looking down `-z`. It is the
space of `ScreenEffectRenderer`'s own quads, whose whole-view quad has corners at `(±1, ±1, -0.5)`,
under the first-person hand's projection. Quads draw in the order given, after the level and
the hand and before the GUI, alpha-blended with no depth test; give corners in order round the quad.

### `quad`

A quad of corners `corners` in solid `argb`. False, with nothing drawn, for a coordinate
that is not finite.

```rust
fn quad(&mut self, corners: [[f32;3];4], argb: u32) -> bool;
```

### `sprite`

A quad of corners `corners` showing sprite `name` of the game's 2D atlas (`block/fire_1`,
`misc/underwater`), with `uv` the texture coordinates of each corner in sprite units (0 to
1 is the sprite once; beyond that it repeats), every texel multiplied by `argb`. False,
with nothing drawn, when there is no such sprite or a coordinate is not finite.

```rust
fn sprite(&mut self, name: &str, corners: [[f32;3];4], uv: [[f32;2];4], argb: u32) -> bool;
```

## `WorldDrawContext` (draw)

Per-view world geometry, cleared even without listeners; backing storage grows dynamically.

### `draw_indirect`

Draw `draw.max_count` commands a compute shader wrote into a storage buffer
(vanilla's `RenderPass.drawIndexedIndirect(commands, drawCount)` and `drawIndirect`), with
no CPU readback, or with a count buffer as many as the GPU wrote, at most `max_count`. The
same draw on every backend and through a translated shader pack. See [`IndirectDraw`] for
the command layout. Everything is checked before anything is recorded (never panics,
never triggers a GPU validation error): pipeline liveness
([`PipelineDrawError::Pipeline`]), mesh ownership, liveness and strides
([`PipelineDrawError::Mesh`]), the command and count buffers' handles
([`PipelineDrawError::Buffer`]) and their use as indirect arguments
([`PipelineDrawError::InvalidIndirect`]), a count buffer the adapter cannot read
([`PipelineDrawError::UnsupportedIndirectCount`]), and the bindings. A `max_count` of
zero is a legal no-op.

```rust
fn draw_indirect(&mut self, draw: &IndirectDraw<'_>) -> Result<(), PipelineDrawError>;
```

### `draw_instance_group`

Submit a retained group's live copies for this view, with per-view culling and the batch
route rules. Each call submits explicitly; repeated submissions of the same group in one
view each draw again. Updates made to the group's records, active length, or group
transform during `Hooks::prepare_render_buffers` take effect on this same frame before
instance uploads. Storage grows dynamically across views.
Shader packs and overlays use the same CPU path as transient model batches.
Retired groups return [`GroupError::Stale`], even if drawn earlier this view.

```rust
fn draw_instance_group(&mut self, group: InstanceGroupRef) -> Result<(), GroupError>;
```

### `draw_mesh`

Draw a retained GPU [`MeshRef`] with `pipeline`, recording a POD draw command with zero
per-frame CPU vertex copying. Validates pipeline liveness, mesh ownership/liveness,
per-binding strides against the pipeline's [`VertexFormat`] bindings, and vertex/index/
instance bounds before queueing (never panics, never triggers a GPU validation error).

```rust
fn draw_mesh(&mut self, pipeline: RenderPipelineRef, mesh: MeshRef, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<(), PipelineDrawError>;
```

### `draw_model_instances`

Draw every valid visible copy in `instances` of the resolved `model`.

One batch per model. The engine uploads only the instance records on the opaque
and cutout route, and bakes the same prepared geometry on the CPU when a shader
pack, a copy with an [`Overlay`], a [`ModelInstance::color`] other than white, a
[`ModelInstance::hidden_faces`] or another route cannot take instances. A
`shaders/` pack shades those copies as block entities, with the program that shades
[`BlockEntityDrawContext::model`], except the translucent copies below and copies of a
block state model, which take the terrain model materials. A copy with a colour alpha below `0xFF`, or of a model
with a translucent face, is drawn in the sorted translucent material vanilla uses for a
translucent block outside the terrain (`translucent_moving_block`: alpha blended, depth
tested, depth written, back faces culled), their quads sorted far to near each frame as
vanilla's `sortOnUpload` does. The special renderer's part of a block state model
(`RenderAssets::block_state_model`) follows its copy's faces in the entity materials,
multiplied by [`ModelInstance::color`], and blends as `entity_translucent` when that
colour's alpha is below `0xFF`; the end portal's and gateway's starfield ignores the
colour, as vanilla's `end_portal` render type does. Quads of that part whose pose throws
them past the finite range are skipped individually.
Tint is `0xAARRGGBB` and light is [`LightCoords`]: both stay in
vanilla's space, and the engine converts them to the frame. A tint's alpha
multiplies only faces that have a tint index, the same as vanilla's model
renderer; [`ModelInstance::color`] multiplies every face. Each copy is culled against
the view frustum first; individual visible copies with non-finite coordinates or
transforms, or light channels outside `0..=15`, are skipped without rolling back
valid copies in the same slice. Storage grows dynamically (falling back to CPU baking
beyond GPU buffer room). Stale or unknown models return [`InstanceError::Model`].

```rust
fn draw_model_instances(&mut self, model: ModelRef, instances: &[ModelInstance], ) -> Result<(), InstanceError>;
```

### `draw_text_mesh`

Draws a mesh laid out by
[`ClientTextClientHost::prepare_text`](crate::prelude::ClientTextClientHost::prepare_text)
under `pose` at `origin`, as [`Self::text`] draws its text with its options, each vertex's
colour multiplied by `0xAARRGGBB` `argb` (a fade): with `0xFFFFFFFF`, exactly the
vertices [`Self::text`] draws. Returns the width drawn, in font pixels. Refuses what
[`Self::text`] refuses ([`DrawError::NonFinite`]) and a stale mesh
([`DrawError::StaleTextMesh`]); on `Err` nothing is drawn.

```rust
fn draw_text_mesh(&mut self, mesh: TextMeshRef, origin: [f64;3], pose: [f32;12], argb: u32, ) -> Result<f32, DrawError>;
```

### `draw_vertices`

Draw transient per-frame vertex (and optional index) byte slices with `pipeline`,
uploaded into growing per-view GPU byte pages (bounded only by `max_buffer_size`).
Validates pipeline liveness, binding count and stride alignment, and vertex/index/instance
bounds before queueing.

```rust
fn draw_vertices(&mut self, pipeline: RenderPipelineRef, vertices: &[&[u8]], indices: Option<(IndexFormat, &[u8])>, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<(), PipelineDrawError>;
```

### `lines`

Submit unlit ARGB world lines atomically. Invalid coordinates or widths leave the
submitted geometry unchanged.

```rust
fn lines(&mut self, lines: &[WorldLine]) -> Result<(), DrawError>;
```

### `name_tag`

A label at world position `at`, drawn as vanilla draws a name tag
(`SubmitNodeCollection.submitNameTag`): 0.5 blocks above `at`, facing the camera,
[`NameTagOptions::scale`] blocks per font pixel, a name tag's 0.025 unless
[`NameTagOptions::with_scale`] sets another (so it shrinks with distance; scale by
distance yourself for a constant screen size), centred, in `text`'s styles. Without
[`NameTagOptions::see_through`] it is drawn once, as a sneaking name: depth tested and
translucent, the faded text on the backdrop, in [`NameTagOptions::light`] as given. With
it, twice, as an unsneaking name: opaque in the world (sky and block light each at least
2, or exactly [`NameTagOptions::light`] with [`NameTagOptions::exact_light`]), and
faded on the backdrop over everything, walls included, unlit. Labels draw with the
world's name tags, far to near, whatever the stage.
Refuses a non-finite `at`, or text positions that overflow f32 at a huge scale
([`DrawError::NonFinite`]), and a scale that is not finite, or is zero or negative
([`DrawError::InvalidScale`]); on `Err` nothing is drawn.
Only visible text and styles are used, not click, hover or opaque metadata.

```rust
fn name_tag(&mut self, at: [f64;3], text: &Text, options: NameTagOptions, ) -> Result<(), DrawError>;
```

### `pack_override_state`

Whether the active Iris/OptiFine shader pack currently routes `pipeline` through one of
its translated programs ([`PackOverrideState::Bound`]), fell back to the mod's own shader
([`PackOverrideState::UnboundPack`]), or no shader pack is active
([`PackOverrideState::NoPack`]).

```rust
fn pack_override_state(&self, pipeline: RenderPipelineRef, ) -> Result<PackOverrideState, RenderPipelineError>;
```

### `pipeline_quads`

Submit world quads drawn by the mod pipeline `pipeline`: shorthand over
[`Self::draw_vertices`] for pipelines using the default vertex format
(`VertexFormat::position_tex_color`) and [`PrimitiveTopology::Quads`]. Checks
`RenderPipelineRef` validity and staleness ([`PipelineDrawError::Pipeline`]), refuses
non-`Quads` pipelines
([`PipelineDrawError::TopologyMismatch`]) and custom vertex-format pipelines
([`PipelineDrawError::VertexFormatMismatch`]), skips any quad with non-finite coordinates
or UVs individually without rejecting valid quads in the same slice, and lets quad storage
grow dynamically into the GPU buffers. Within a stage, pipeline draws run after plain
quads and lines, in the order submitted.

```rust
fn pipeline_quads(&mut self, pipeline: RenderPipelineRef, quads: &[PipelineQuad], ) -> Result<(), PipelineDrawError>;
```

### `quads`

Submit unlit, alpha-blended world quads atomically, using the white atlas texel.
Refuses non-finite coordinates ([`DrawError::NonFinite`]); quad storage grows
dynamically into the GPU buffers with no fixed per-view cap.

```rust
fn quads(&mut self, quads: &[WorldQuad]) -> Result<(), DrawError>;
```

### `set_pack_uniform`

Supply this frame's value for a mod-declared shader-pack uniform ([`PackUniformDecl`]).
Returns `true` when `name` matches a registered mod uniform with the matching
[`PackUniformType`], and `false` otherwise (never panics). When the declaration specifies
a `previous_name`, the engine automatically tracks the prior frame's value under it.

```rust
fn set_pack_uniform(&mut self, name: &str, value: PackUniformValue) -> bool;
```

### `text`

Draws `text` as [`BlockEntityDrawContext::text`] does, through the same glyph path, under
a pose of the mod's own: `pose` (row-major 3×4, as [`ModelInstance::transform`]) placed
at world position `origin`, the camera subtracted in `f64`. The line lies in the pose's
x-y plane, one unit a font pixel, y down, its left end at [`WorldTextOptions::at`],
read from +z: a sign's `scale(1/64, -1/64, 1/64)` for letters 8 pixels high, a name
tag's camera rotation ([`WorldRenderView::camera_rotation`]) and
`scale(0.025, -0.025, 0.025)` for a camera-facing line, then any roll, tilt or fixed
facing of the mod's own (`PoseStack.mulPose`, as `RenderLevelStageEvent` mods turn
their pose before `Font.drawInBatch`). Styles are drawn as name tags and text displays
draw them: each span's colour, bold, italic, underline, strikethrough, obfuscated, its
font, inline objects and `§` codes, right-to-left text in visual order. `options` are
`Font.drawInBatch`'s colour, shadow, backdrop, light and display mode, plus
[`WorldTextOptions::glowing`] and [`WorldTextOptions::outline`] as glowing sign text
(`Font.drawInBatch8xOutline`). Depth-tested text draws with the world's name tags, far to
near by `origin`, and see-through text over everything after them, whatever the stage.
Only the side the line reads from shows: seen from its -z side it draws nothing, as
vanilla's back-face culled text pipelines (and a pack's `core/text`) draw nothing.
Returns the width drawn, in font pixels (`Font.width`, rounded up).
Refuses a non-finite `origin`, `pose` or `options.at`, or a finite one that overflows a
corner to infinity or NaN ([`DrawError::NonFinite`]); on `Err` nothing is drawn. Only visible text and styles are used, not click, hover or
opaque metadata.

```rust
fn text(&mut self, origin: [f64;3], pose: [f32;12], text: &Text, options: WorldTextOptions, ) -> Result<f32, DrawError>;
```

### `text_width`

The width of `text` in font pixels as [`Self::text`] draws it, styles included
(`Font.width`), to lay a line out (centre it at minus half its width) before drawing it.

```rust
fn text_width(&self, text: &Text) -> f32;
```

### `with_pipeline_modifier`

Run `draw` with `modifier` pushed onto the active pipeline modifier stack (NeoForge's
`RenderSystem.renderWithPipelineModifier`). Applies to `lines`, `quads`, `pipeline_quads`,
and `draw_model_instances` drawn inside `draw` (not `name_tag` labels). Only the
modifier's `depth` applies to the built-in `lines`, `quads` and `draw_model_instances`;
the whole `PipelineModifier` applies to a registered pipeline drawn with `pipeline_quads`.

Scopes nest: the most recently pushed modifier applies first, then older ones, so for a
field set by two modifiers the outermost wins (`PipelineModifierStack.apply`). The
modifier is popped automatically when `draw` returns or unwinds.

```rust
fn with_pipeline_modifier(&mut self, modifier: PipelineModifierRef, draw: &mut dyn FnMut(&mut dyn WorldDrawContext), );
```

## `PrepareRenderBuffersContext` (draw)

CPU-side submission of batches for the current world view. The renderer uploads them after
this hook, before it opens any pass that may draw them.

### `draw_indirect`

Prepare a GPU-driven [`IndirectDraw`] for `stage` (standard pass stages or
[`RenderLevelStage::OitTranslucent`]), checked as
[`WorldDrawContext::draw_indirect`] checks it.

```rust
fn draw_indirect(&mut self, stage: RenderLevelStage, draw: &IndirectDraw<'_>, ) -> Result<PreparedWorldDraw, PipelineDrawError>;
```

### `draw_mesh`

Prepare a retained GPU [`MeshRef`] draw for `stage` (standard pass stages or
[`RenderLevelStage::OitTranslucent`]).

```rust
fn draw_mesh(&mut self, stage: RenderLevelStage, pipeline: RenderPipelineRef, mesh: MeshRef, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<PreparedWorldDraw, PipelineDrawError>;
```

### `draw_vertices`

Prepare a transient per-frame vertex/index draw for `stage` (standard pass stages or
[`RenderLevelStage::OitTranslucent`]).

```rust
fn draw_vertices(&mut self, stage: RenderLevelStage, pipeline: RenderPipelineRef, vertices: &[&[u8]], indices: Option<(IndexFormat, &[u8])>, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<PreparedWorldDraw, PipelineDrawError>;
```

### `lines`

Prepare an atomic batch of unlit ARGB world lines for `stage`.

```rust
fn lines(&mut self, stage: RenderLevelStage, lines: &[WorldLine], ) -> Result<PreparedWorldDraw, DrawError>;
```

### `pipeline_quads`

Prepare a batch of mod-pipeline quads for `stage` (standard pass stages or
[`RenderLevelStage::OitTranslucent`]). Refuses pipelines whose effective
[`PrimitiveTopology`] is not [`PrimitiveTopology::Quads`]
([`PipelineDrawError::TopologyMismatch`]). At `OitTranslucent`, a pipeline without
[`RenderPipeline::order_independent`] or with [`PipelineBlend::Opaque`] is refused with
[`PipelineDrawError::Pipeline`] (`RenderPipelineError::Invalid`), logged once per mod and
pipeline. Individual quads with non-finite coordinates or UVs are skipped.

```rust
fn pipeline_quads(&mut self, stage: RenderLevelStage, pipeline: RenderPipelineRef, quads: &[PipelineQuad], ) -> Result<PreparedWorldDraw, PipelineDrawError>;
```

### `quads`

Prepare an atomic batch of unlit, alpha-blended world quads for `stage`.

```rust
fn quads(&mut self, stage: RenderLevelStage, quads: &[WorldQuad], ) -> Result<PreparedWorldDraw, DrawError>;
```

## `WorldPassDrawContext` (draw)

Draw batches prepared for the active standard render stage, in call order.

### `draw`

Draw a batch returned by `PrepareRenderBuffersContext`. A batch for another view or
stage is refused, leaving the current pass unchanged.

```rust
fn draw(&mut self, batch: PreparedWorldDraw) -> Result<(), PreparedWorldDrawError>;
```

## `WorldOitPassDrawContext` (draw)

Draw batches prepared for the active order-independent transparency (OIT) sub-pass.

### `draw`

Draw a lines or quads batch prepared for this view and sub-pass, in call order.

```rust
fn draw(&mut self, batch: PreparedWorldDraw) -> Result<(), PreparedWorldDrawError>;
```

### `oit_stage`

Which OIT sub-pass is currently active (`DepthBounds`, `Transmittance`, or `Accumulate`).

```rust
fn oit_stage(&self) -> OitStage;
```

## `RenderLevelStageContext` (draw)

Stage capability passed to [`Hooks::render_level_stage`](crate::Hooks::render_level_stage).
Distinguishes no-pass stages (`AfterSky`, `AfterLevel`), standard world render passes, and
OIT translucent sub-passes.

### `has_render_pass`

Whether this stage provides an active render pass.

```rust
fn has_render_pass(&self) -> bool;
```

### `oit_pass`

Borrow the active OIT sub-pass stage and draw context if this is an OIT stage.

```rust
fn oit_pass(&mut self) -> Option<(OitStage, &mut dyn WorldOitPassDrawContext)>;
```

### `pass`

The active pass capability for this stage, or [`StagePass::None`] for no-pass stages.

```rust
fn pass(&mut self) -> StagePass<'_>;
```

### `world_pass`

Borrow the standard world-pass draw context if this is a standard pass stage.

```rust
fn world_pass(&mut self) -> Option<&mut dyn WorldPassDrawContext>;
```

## `OffscreenDrawContext` (draw)

Draw recorder handed to a pass callback inside [`FrameGraphContext::add_pass`].

Draws are recorded as data during [`crate::Hooks::frame_graph_setup`] and executed when the
pass runs in the compiled frame graph. Self-sampling the pass's own target returns
[`PipelineDrawError::TargetReadWriteHazard`].

### `draw_indirect`

Record a GPU-driven [`IndirectDraw`] into this offscreen pass, checked as
[`WorldDrawContext::draw_indirect`] checks it. A compute node earlier in the graph can
write the commands this pass reads.

```rust
fn draw_indirect(&mut self, draw: &IndirectDraw<'_>) -> Result<(), PipelineDrawError>;
```

### `draw_mesh`

Record a retained GPU [`MeshRef`] draw into this offscreen pass. Checked as
[`WorldDrawContext::draw_mesh`] checks it: [`PipelineDrawError::InvalidRange`] for a
range outside the mesh, and for a `Quads`, `Lines` or `TriangleFan` draw whose generated
indices would not fit the device's largest buffer. A refused draw records nothing.

```rust
fn draw_mesh(&mut self, pipeline: RenderPipelineRef, mesh: MeshRef, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<(), PipelineDrawError>;
```

### `draw_vertices`

Record a transient per-frame vertex/index draw into this offscreen pass. Checked as
[`WorldDrawContext::draw_vertices`] checks it: [`PipelineDrawError::InvalidRange`] for an
index that, after `base_vertex`, addresses a record below 0 or past the shortest
vertex-step slice, for an instance range past an instance-step slice, and for generated
indices too large for the device's largest buffer. A refused draw records nothing.

```rust
fn draw_vertices(&mut self, pipeline: RenderPipelineRef, vertices: &[&[u8]], indices: Option<(IndexFormat, &[u8])>, draw: MeshDraw, bindings: &DrawBindings<'_>, ) -> Result<(), PipelineDrawError>;
```

### `pipeline_quads`

Shorthand for drawing [`PipelineQuad`]s into this offscreen pass with a quad pipeline of the
default vertex format (`VertexFormat::position_tex_color`).

```rust
fn pipeline_quads(&mut self, pipeline: RenderPipelineRef, quads: &[PipelineQuad], ) -> Result<(), PipelineDrawError>;
```

## `FrameGraphContext` (draw)

Per-frame graph setup surface passed to
[`crate::Hooks::frame_graph_setup`] (NeoForge 26.3's `FrameGraphSetupEvent`, vanilla
`FrameGraphBuilder`).

### `add_compute_pass`

Add a compute node to this frame's graph: `record` issues dispatches synchronously during
setup, and the graph runs them outside any render pass at the node's place in the
topological order. Never culled. A dispatch the device cannot run is refused by
[`ComputeDispatchContext`] with an `Err`, never a panic.

```rust
fn add_compute_pass(&mut self, desc: ComputePassDescriptor, record: &mut dyn FnMut(&mut dyn ComputeDispatchContext), ) -> Result<FramePassId, FrameGraphError>;
```

### `add_pass`

Add a data-driven offscreen render pass to this frame's graph
(`FrameGraphBuilder.addPass`).

`record` records draw commands synchronously during setup. Kept passes are executed in
deterministic topological order (registration order breaks ties); cycles are refused with
[`FrameGraphError::Cycle`] without panicking or breaking other passes in the frame.

```rust
fn add_pass(&mut self, desc: FramePassDescriptor, record: &mut dyn FnMut(&mut dyn OffscreenDrawContext), ) -> Result<FramePassId, FrameGraphError>;
```

### `create_transient`

Allocate a transient per-frame offscreen render target (`FrameGraphBuilder.createInternal`).

Pooled across frames and released after the last pass in the compiled graph that reads it.
Passes that write only to transient targets with no downstream reader reaching an external
target (`FrameTarget::Mod` or a built-in `LevelTargetBundle` target) are culled unless
`disable_culling` is set.

```rust
fn create_transient(&mut self, desc: &RenderTargetDescriptor, ) -> Result<TransientTargetId, RenderTargetError>;
```

## `EffectsClientHost` (effects)

The client host's methods of the `effects` area, implemented by the game and reached through [`crate::ClientHost`].

### `add_particle`

Side: client.
ClientLevel.addParticle: submits one local particle through the ordinary provider, camera-distance, setting and population limits. False without a loaded client world, for non-finite input or for an item crumb whose colour has a component outside 0 to 1. True means submitted, not necessarily visible.
For a registered `ParticleType`, pass `ty.options(value)`; the matching client factory
receives the value and original auxiliary inputs before the particle is queued.

```rust
fn add_particle(&mut self, options: &ParticleOptions, at: [f64;3], velocity: [f64;3]) -> bool;
```

### `audio_device`

Side: client.
The output device the options ask for (`Options.soundDevice`).

```rust
fn audio_device(&self) -> String;
```

### `audio_devices`

Side: client.
The output devices sound can play on (`SoundEngine.getAvailableSoundDevices`).

```rust
fn audio_devices(&self) -> Vec<String>;
```

### `clear_particles`

Side: client.
`ParticleEngine.clearParticles`: every particle and emitter goes before the next
frame is drawn or the next particle tick runs, whichever comes first. It takes
`&self`, so a screen or render hook can ask, as with `native_play_local_sound`.
False on a server.

```rust
fn clear_particles(&self) -> bool;
```

### `create_fireworks`

Side: client.
`ClientLevel.createFireworks`: draws a firework's explosions in this client's world as a
bursting rocket draws them (`FireworkParticles.Starter`): each explosion's shape, colours,
fade colours, trail and twinkle, one every other tick. The blast, and the crackle after a
twinkling explosion, play only when `request.audible`, as for a rocket that isn't silent.
Only the picture and the sound: no entity, no damage, nothing sent to the server, and other
players see nothing (a mod's server half tells each client half to draw it). True means
queued; false on a server, without a client player or world, or for non-finite input.
API @API:client_fireworks@.

```rust
fn create_fireworks(&mut self, request: &FireworksRequest) -> bool;
```

### `muffle_sounds`

Muffles the game's sounds for a while, as ears ringing after a close
blast hear them: `amount` (0 to 1) of every sound's volume is taken
away and `lowpass` (0 to 1) dulls it, from untouched to a 300 Hz
low-pass. Both start in full and fade back in a straight line over
`ticks` client ticks, held while the game is paused. The sound events in
`exempt` (`mymod:ear.ringing`) play clearly through it, those already
playing too, so the mod's own ringing stays sharp. Everything else is
muffled, music and the interface's clicks included. A new call replaces
the muffle in place; `ticks` 0 ends it at once. Nothing changes while no
mod calls it. False, with nothing changed, on a server, for an amount or
strength outside 0 to 1, or for an exempt event that isn't
`namespace:path`. API @API:muffle_sounds@.

```rust
fn muffle_sounds(&mut self, amount: f32, lowpass: f32, ticks: u32, exempt: &[&str]) -> bool;
```

### `particle_count`

Side: client.
The particles alive in the client's level (`ParticleEngine.countParticles`): 0 once
a clear is asked, and on a server.

```rust
fn particle_count(&self) -> u32;
```

### `play_local_sound`

Side: client.
Plays `sound` for this player only (`SoundPlay`'s event: `minecraft:ui.button.click`,
or a mod's own from its `assets/<id>/sounds.json`): nothing is sent to the server, and
other players don't hear it. It takes `&self`, so a screen, key or mouse hook can play
one: the sound is queued and starts at the next audio update (once a client tick),
`after` unpaused sound-engine ticks from then (`SoundEngine.playDelayed`).
`SoundPlay::ui` starts at the listener (`SimpleSoundInstance.forUI`); `SoundPlay::at`
starts at a position in the client's level with distance attenuation. The sound engine
computes final volume and pitch; a volume above 1 can carry farther.

Variant selection follows vanilla: when `sound.seed` is `Some(seed)`, the instance is
seeded with `RandomSource.create(seed)` and `ClientLevel.random` does not move; when
`sound.seed` is `None`, a positioned play (`!sound.relative`) in a loaded client level
draws `ClientLevel.random.nextLong()` at the call (`ClientLevel.playLocalSound`), while
a listener-relative play (`sound.relative`) uses an unseeded random
(`SimpleSoundInstance.forUI`) without advancing `ClientLevel.random`. With no client
level loaded, an unseeded positioned play is unseeded too. Refused calls draw nothing.

Returns a `SoundRef` for this play, not a promise that it will be audible. Returns `None`
on a server, for a malformed namespaced sound event ID, a position that would not be finite
in the mixer's float coordinates, non-finite volume or pitch, or invalid `SoundEffects`.
An event the resources don't have plays nothing and its handle reads `Stopped` once tried.

```rust
fn play_local_sound(&self, sound: &SoundPlay, after: u32) -> Option<SoundRef>;
```

### `set_sound_source_scale`

Side: client.
Scales `source`'s volume by `scale` (0 to 1, clamped), the sounds playing now included
(music, a record), as the Options volume sliders update live channels
(`SoundEngine.updateCategoryVolume`). It multiplies the player's slider, which keeps its
own value and is never saved with the scale; the master's scale scales every source.
1 undoes it. One scale per source for all mods: the last call wins. A mod may lower the
volume while the window is in the background, for example.

```rust
fn set_sound_source_scale(&mut self, source: SoundSource, scale: f32);
```

### `set_sounds_paused`

Side: client.
Pauses every playing sound, music and the interface's included, until `false` resumes
them (`Channel.pause`, `unpause`); a pause the game holds itself (its pause menu) stays
held. It takes effect on the next client tick, as the game's own pause does. New sounds
still start while paused. One switch for all mods: the last call wins.

```rust
fn set_sounds_paused(&mut self, paused: bool);
```

### `sound_events`

Every sound event the client's resources have (`SoundManager.getAvailableSounds`).

```rust
fn sound_events(&self) -> Vec<Identifier>;
```

### `sound_source_scale`

Side: client.
A mod's scale over `source`'s volume (`set_sound_source_scale`), 1 when none is set. For
a source other than the master, the master's scale is included.

```rust
fn sound_source_scale(&self, source: SoundSource) -> f32;
```

## `EntitiesHost` (entities)

The host's methods both sides share of the `entities` area, implemented by the game and reached through [`Host`].

### `entity`

Side: both.
The entity `id` (the id events carry) as a handle for the `entity_*`
methods: None with no world open, or for no such entity in the accessible
sections of the level in place or among the server's players. On a client (API
@API:client_entity_refs@), any entity the server shows this window,
this window's own player included. API 373.

```rust
fn entity(&self, id: u32) -> Option<EntityRef>;
```

### `level`

Side: both.
The level `dimension` (`minecraft:the_nether`) as a handle: on a client,
the level it shows, whatever the server calls it, and each level the
server opened for viewing (`sunrise:levels`) while that view is open. A
viewed level's handle answers its block reads from its own world:
`block_state`, `block`, `block_property`, `clip`, `visit_block_collisions`,
`has_collisions`, and the fluid reads built on `block_state`
(`fluid_shape`, `fluid_height`, `fluid_height_for_camera`,
`fluid_can_be_replaced_with`). `get_enchant_power_bonus` uses the viewed level as context.
Its other reads, its entity reads and
every write refuse it. It answers None while the server has the level
closed; a close and a later open within the same client level make the
old handle read again. A login, a reconfiguration or a respawn into
another level replaces the client level: the old handle stays stale and
the mod asks `host.level` again. None with no world open, or for a
dimension the server hasn't loaded. In `client_level_load`, the new level
resolves by the event's dimension even before it is installed; in
`client_level_unload`, the retiring level still resolves. API 373.

```rust
fn level(&self, dimension: &str) -> Option<LevelRef>;
```

## `EntitiesServerHost` (entities)

The server host's methods of the `entities` area, implemented by the game and reached through [`ServerHost`].

### `experience_orb`

Side: server.
Narrows `entity` to an [`ExperienceOrbRef`] across the active and parked
server levels. Returns `Ok(None)` when the handle is stale, removed, held
out, or names a non-orb entity; returns `Err(LevelReadError::Unavailable)`
on a client or outside the world phase.

```rust
fn experience_orb(&self, entity: EntityRef) -> Result<Option<ExperienceOrbRef>, LevelReadError>;
```

## `FluidsHost` (fluids)

The host's current cauldron content table, including mod registrations.

### `cauldron_content_for_block`

Side: both.
Contents registered for `block`, or none if absent or no table has been built.
Reads the current resource generation, including after reload.

```rust
fn cauldron_content_for_block(&self, block: BlockKey) -> Option<CauldronContent>;
```

### `cauldron_content_for_fluid`

Side: both.
Contents registered for `fluid`, or none if absent or no table has been built.

```rust
fn cauldron_content_for_fluid(&self, fluid: FluidKey) -> Option<CauldronContent>;
```

### `cauldron_level`

Side: both.
Current level of `state`, or none without registered contents or a built table.
Always-full contents answer their maximum level.

```rust
fn cauldron_level(&self, state: BlockState) -> Option<u32>;
```

## `FluidsServerHost` (fluids)

The server host's methods of the `fluids` area, implemented by the game and reached through [`ServerHost`].

### `fluid_interaction_result`

Side: server.
What a liquid cell of `source` becomes beside one cell (`neighbour`, a block state whose
fluid is read through it, so a waterlogged block holds water) with `below` under it:
the open world's fluid interaction table (vanilla's lava rules, then every mod's
entries, as `LiquidBlock.shouldSpreadLiquid` and NeoForge's `FluidInteractionRegistry`
walk it) for that one neighbour, with the same exact-tag and family matching, a source
cell's result for a source and the flowing result otherwise. `None` is no interaction,
and for a fluid with no entries or one that has no world form. A pure read: it changes
no world, fires no `fluid_place_block` and plays no fizz. A liquid checks its five
neighbours in vanilla's order, above, north, south, west, east (never below), and the
first that answers wins: loop over them in that order to ask the same.

```rust
fn fluid_interaction_result(&self, source: FluidState, neighbour: BlockState, below: BlockState, ) -> Option<BlockState>;
```

## `ItemEntitiesHost` (item_entities)

The host's methods both sides share of the `item_entities` area, implemented by the game and reached through [`Host`].

### `item_entity`

Side: both.
Narrows an entity to a dropped item, or None for another kind, a
stale handle, a client, or an item temporarily taken out for ticking.

```rust
fn item_entity(&self, entity: EntityRef) -> Option<ItemEntityRef>;
```

## `ItemParticlesClientHost` (item_particles)

Item particle model resolution on the client.

### `item_particle_options`

Resolve vanilla's `ItemParticleOption` for this stack using the ground
display context and seed 0, exactly like the game's eating particles.
Includes every resolved model layer's particle sprite, respecting resource
packs and stack component overrides. Returns `None` for an invalid stack
or unavailable resources/provider. Available in Setup, Reloading and World.
Resolve again after a resource reload; this read allocates the sprite list.

```rust
fn item_particle_options(&self, stack: &ItemStack) -> Option<ParticleOptions>;
```

## `ItemsHost` (items)

The host's methods both sides share of the `items` area, implemented by the game and reached through [`Host`].

### `built_creative_tabs`

Side: both. The catalog this side last finished building, as
`CreativeModeTab.getDisplayItems` reads it, for a reader that only has `&dyn Host`.
It never builds and never fires `build_creative_mode_tab_contents`. `Ok(None)` before
this side has built once (a read through [`creative_tabs`](Self::creative_tabs), or the
creative screen, builds it); [`CreativeTabReadError::Unavailable`] in setup or reload
and without a live world. The snapshot keeps the permissions of that build and stays
immutable: a later build publishes a new one.

```rust
fn built_creative_tabs(&self, ) -> Result<Option<std::sync::Arc<CreativeModeTabs>>, CreativeTabReadError>;
```

### `creative_tabs`

Side: both. Read the creative catalog against this world's active holders and flags.
On a cache miss, build it with explicit `permissions` and dispatch
`build_creative_mode_tab_contents`. It does not require an open creative screen.
A same-parameter read from a listener sees tabs already built and the previous
contents of tabs not yet built. Reentering with different parameters is refused.
Published snapshots stay immutable. Permission is a build parameter, not a grant.
During setup, reload, or without a live world, returns [`CreativeTabReadError::Unavailable`].

```rust
fn creative_tabs(&mut self, permissions: CreativeTabPermissions, ) -> Result<std::sync::Arc<CreativeModeTabs>, CreativeTabReadError>;
```

### `enchantment_min_cost`

Side: both.
`Enchantment.getMinCost(level)`: the enchanting power needed, or None for an unknown id.

```rust
fn enchantment_min_cost(&self, id: &str, level: u32) -> Option<i32>;
```

### `enchantment_supports`

Side: both.
Whether `item` is in enchantment `id`'s `supported_items` (`Enchantment.isSupportedItem`);
false for an unknown id. Does not consult Item Part overrides.

```rust
fn enchantment_supports(&self, id: &str, item: ItemKey) -> bool;
```

### `enchantments`

Side: both.
Registered enchantments (`Registries.ENCHANTMENT`) in registry order, with `max_level`
(`Enchantment.getMaxLevel`), selection `weight`, `anvil_cost` (the base anvil fee per
enchantment level) and whether each is a curse. A server answers from its own registry,
data packs included; a client from the server's synced entries when it has them, and
the local table otherwise. The other enchantment reads use the same table.

```rust
fn enchantments(&self) -> Vec<EnchantmentInfo>;
```

### `enchantments_compatible`

Side: both.
Whether enchantments `a` and `b` may share an item (`Enchantment.areCompatible`), by the
world's enchantment definitions. API @API:item_components@.

```rust
fn enchantments_compatible(&self, a: &str, b: &str) -> bool;
```

### `entity_type_default_attribute`

Side: both.
An entity type's default value of an attribute, with no entity spawned
(`DefaultAttributes.getSupplier(type).getValue(attribute)`): what a new entity of
`entity_type` (`minecraft:zombie`) has for `attribute` (`minecraft:max_health`) before
any modifier, its supplier's base inside the attribute's range, for vanilla's types and
mods' (a mod type's declared row, NeoForge's `EntityAttributeCreationEvent` and
`EntityAttributeModificationEvent` included). Both names are read as `Identifier.parse`
reads them: `max_health` and `:max_health` are `minecraft:`'s. The Host and typed
reload/setup contexts share this read on both sides; it never unwinds. `None` before
publication, for an unregistered type or one with no supplier (such as `minecraft:item`),
or for a missing attribute.

```rust
fn entity_type_default_attribute(&self, entity_type: &str, attribute: &str) -> Option<f64>;
```

### `entity_type_dimensions`

Side: both.
An entity type's registered size, with no entity spawned (`EntityType.getDimensions()`:
`EntityDimensions.width()`, `height()` and `eyeHeight()`), for vanilla's types and mods'
(a mod type has its template's row). The type's default before any `entity_size` answer
for a live entity, a baby's or a `minecraft:scale` attribute's change, a pose's size.
This is `getDimensions()` and nothing more: the box a spawn at `(x, y, z)` tests,
`EntityType.getSpawnAABB`, is `spawnDimensionsScale * width / 2` either side of x and z
and `spawnDimensionsScale * height` up from y, and that scale (4.0 for the slime and the
magma cube, 2.0 for the sulfur cube, 1.0 for every other type) is not part of this read: a
mod testing whether a cube mob fits scales the size itself. `entity_type` is read as
`Identifier.parse` reads it. `None` for an unregistered type or one whose row has no
size.

```rust
fn entity_type_dimensions(&self, entity_type: &str) -> Option<EntityTypeDimensions>;
```

### `entity_type_in_tag`

Side: both.
`EntityType.is(TagKey)`: whether `entity_type` (`minecraft:player`) is in the entity
type tag `tag` (`minecraft:cannot_be_pushed_onto_boats`).

```rust
fn entity_type_in_tag(&self, entity_type: &str, tag: &str) -> bool;
```

### `hover_name`

Side: both.
`ItemStack.getHoverName()` as a component. The custom name wins, then a written book's
nonblank raw title. Otherwise the item's name is used: a mod item's `ItemPart::item_name`
answer replaces its default; `None` keeps it. Vanilla item overrides (such as potion
contents or a profiled player head) participate in the item-name step; the base item uses
the stack's `item_name` patch or inherits its prototype's value. A removal in the
stack's patch reads empty; if a mod item's prototype has no `item_name` (including
when the mod removes it), the game uses its item or block translation key. Only a
fallback written into a component is kept.
It carries no rarity colour or italics (`getStyledHoverName` adds those). Each viewer
renders a translatable in their own language; call `text_string` on it for a string in
this side's language. An invalid stack is a [`TextFormError`].

```rust
fn hover_name(&self, stack: &ItemStack) -> Result<Text, TextFormError>;
```

### `item_abilities`

Side: both.
Every item ability the game asks `can_perform_action` about (NeoForge's
`ItemAbility.getActions`): plain names such as `sword_sweep` and `shears_trim`,
sorted. A mod's own abilities are ids it owns and are not listed.

```rust
fn item_abilities(&self) -> Vec<String>;
```

### `item_burn_time`

Side: both.
Item `item`'s cooking-fuel burn time in ticks (`FuelValues.burnDuration` of its `cooking_fuel`
component, the data pack's context int provider resolved), None where it is no fuel. Every
condition in the provider reads false here, while the furnace evaluates `block/fast_cooking`
against the real block, so an item with a fast-cooking condition reads its non-fast time. API
@API:item_components@.

```rust
fn item_burn_time(&self, item: ItemKey) -> Option<i32>;
```

### `item_compost_chance`

Side: both.
Item `item`'s chance to raise a composter's level (its `compostable` component's layers provider
resolved), None where it is not compostable. API @API:item_components@.

```rust
fn item_compost_chance(&self, item: ItemKey) -> Option<f32>;
```

### `item_default_component`

Side: both.
Item `item`'s default value of component `component`, in its prototype
(`Item.components().get`): `minecraft:max_damage` on an iron sword is `250`, data
packs' and native mods' changes included. Read from the item report's JSON, so a
number is an `Int`, `Long` or `Double` and a boolean a `Byte`. None where the item
hasn't the component, and for an unknown item.

```rust
fn item_default_component(&self, item: ItemKey, component: &str) -> Option<Tag>;
```

### `item_from_json`

Side: both.
Decode one complete JSON value as an optional item stack with vanilla's
`ItemStack.OPTIONAL_CODEC` (`ItemStack.CODEC` wrapped in `ExtraCodecs.optionalEmptyMap`)
over `JsonOps`: `{}` decodes as `Ok(None)`, and
`{"id":"...","count":N,"components":{...}}` decodes as `Ok(Some(stack))`, resolving
item identifiers (outer and nested) and persistent component types against this side's
registries. `count` defaults to 1 and must be in `1..=99` after Java's `Number.intValue`;
bare identifiers default to `minecraft:`; component removals use `"!id":{}`.

Follows `JsonOps` type rules: booleans require JSON booleans, numbers require JSON
numbers, `Unit` and removal payloads require JSON objects, and JSON `null` in optional
record fields is treated as absent. Returns [`ItemJsonError`] naming the failing field on
bad JSON, an unknown item or component, or a malformed value. Does not enforce resident
`max_stack_size` limits beyond `1..=99`; write boundaries check those separately.

```rust
fn item_from_json(&self, json: &str) -> Result<Option<ItemStack>, ItemJsonError>;
```

### `item_from_snbt`

Side: both.
Parse one complete SNBT compound as a saved `ItemStack.CODEC` item:
`{id:"minecraft:diamond_sword",count:1,components:{"minecraft:damage":5}}`
(`stone` is `minecraft:stone`). `count` defaults to 1; a present number must be in
1..=99 after Java’s `Number.intValue`. Unknown fields such as `Count` are ignored.
Trailing whitespace is allowed. The shared SNBT parser's structural rules apply,
but no binary NBT byte quota is applied to the text. Bad syntax, an invalid item or
component patch, and an unknown item return `None` and log the failure reason.

```rust
fn item_from_snbt(&self, snbt: &str) -> Option<ItemStack>;
```

### `item_key`

Side: both.
Resolve an item once at load, including vanilla items, to its process-local identity.
None if the completed registry does not contain the identifier.

```rust
fn item_key(&self, id: &Identifier) -> Option<ItemKey>;
```

### `item_to_json`

Side: both.
Encode an optional item stack as JSON with vanilla's `ItemStack.OPTIONAL_CODEC`
(`ItemStack.CODEC` wrapped in `ExtraCodecs.optionalEmptyMap`) over `JsonOps`:
`None` (an empty stack) encodes as `{}`, and `Some(stack)` encodes as
`{"id":"...","count":N}` with `"components":{...}` when the stack carries non-default
persistent components or explicit removals (`"!minecraft:damage":{}`), resolved against
this side's item and component registries.

Each component uses its codec's JSON form: real JSON booleans, integers versus floats,
`ComponentSerialization.CODEC` text components, canonical identifiers, and nested
`ItemStackTemplate` objects. Transient components are omitted and prototype-equal
components are elided. Returns [`ItemJsonError`] naming the failing field when the item
is unknown or air, `count` is outside `1..=99`, or a component cannot be encoded.

```rust
fn item_to_json(&self, stack: Option<&ItemStack>) -> Result<String, ItemJsonError>;
```

### `max_damage`

Side: both.
Default durability of the resolved item, or none if its metadata is unavailable.
Stack-specific component overrides are checked at the game's write boundary.

```rust
fn max_damage(&self, item: ItemKey) -> Option<u32>;
```

### `max_stack_size`

Side: both.
The most of the item `item` one slot holds (`Item.getDefaultMaxStackSize`),
or `None` for an unknown item: for a mod's container that fills or
merges stacks itself.

```rust
fn max_stack_size(&self, item: ItemKey) -> Option<u32>;
```

## `ItemsClientHost` (items)

The client host's methods of the `items` area, implemented by the game and reached through [`crate::ClientHost`].

### `creative_search_items`

Side: client.
The creative search tab's final display order, for ranking stacks in inventory sorters.
This requests the same catalog as the creative screen (using the player's permission and
Operator Items Tab option). On a miss it dispatches the creative build hook. During setup,
reload, a different build, or without a live catalog, this returns an empty list.

```rust
fn creative_search_items(&mut self) -> Vec<ItemStack>;
```

### `potions`

Side: client.
Registered potions (`Registries.POTION`), in registry order, each by its registry id:
vanilla's 46, from `minecraft:water` to `minecraft:infested` (content mods cannot declare
potions yet). The game builds the list once; each call copies it. A mod builds the potion, splash,
lingering or tipped-arrow stack itself with the `minecraft:potion_contents` component.

```rust
fn potions(&self) -> Vec<PotionInfo>;
```

## `KeysHost` (keys)

The host's registry-wide key reads of the `keys` area, implemented by the game
and reached through [`Host`].

### `biome`

Side: both. Resolve a biome by canonical namespaced id (`minecraft:plains`) in the
installed world-data generation (server) or synced biome registry (client) as a scoped
[`BiomeView`]. Returns [`BiomeKeyError::Unavailable`] before world data or a client's
synced biome registry is installed, [`BiomeKeyError::InvalidIdentifier`] for an invalid
id, and [`BiomeKeyError::UnknownBiome`] for an id absent from the installed generation.

```rust
fn biome(&self, id: &str) -> Result<BiomeView<'_>, BiomeKeyError>;
```

### `block_key`

Side: both.
The key of the block named `id`, for a name that only arrives at run time (data, config,
a command, a network message). `id` is the full registry name, `minecraft:stone` or
`mymod:machine`. None for a name the registry does not hold, and before the registry is
complete (during registration, use `Registrar::block_key`). Does not allocate.

```rust
fn block_key(&self, id: &str) -> Option<BlockKey>;
```

### `block_keys`

Side: both.
Every block key in the registry's registration order: vanilla's first, then
mod blocks in the order they registered. A block registry lists a name once
per state; this yields it once. Empty before the block table completes.

```rust
fn block_keys(&self) -> Vec<BlockKey>;
```

### `effect_key`

Side: both.
The key of the effect named `id`: the full registry name, `minecraft:speed` or
`mymod:rage`. None for a name the registry does not hold, and before the registry is
complete (during registration, use `Registrar::effect_key`). Does not allocate.

```rust
fn effect_key(&self, id: &str) -> Option<EffectKey>;
```

### `enchantment_keys`

Side: both.
Every enchantment key in global sorted loaded-registry order, including
vanilla and mod data-pack entries together (`RegistryDataLoader` sorts by id).

```rust
fn enchantment_keys(&self) -> Vec<EnchantmentKey>;
```

### `entity_type_keys`

Side: both.
Every entity-type key: built-in and content types in registry order
(`BuiltInRegistries.ENTITY_TYPE`), then native general types ordered by
declaring mod and type id.

```rust
fn entity_type_keys(&self) -> Vec<EntityTypeKey>;
```

### `game_event_key`

Side: both. Exact startup game-event id; None before registry completion or for an unknown id.

```rust
fn game_event_key(&self, id: &str) -> Option<GameEventKey>;
```

### `item_keys`

Side: both.
Every item key in the registry's registration order: vanilla's first, then
mod items in the order they registered. Empty before the item table completes.

```rust
fn item_keys(&self) -> Vec<ItemKey>;
```

### `menu_keys`

Side: both.
Every built-in menu-type key in registry order (`BuiltInRegistries.MENU` order):
vanilla's first, then mod types in the order they registered.

```rust
fn menu_keys(&self) -> Vec<MenuKey>;
```

### `registry_entry`

Side: both.
Resolve a canonical entry in the current side's live registry. None for an
unknown registry or entry, or before that registry is available.

`minecraft:worldgen/world_preset` has no published complete registry owner, so this
returns `None` for it even when prepared preset files exist or a world selected that
preset.

```rust
fn registry_entry(&self, registry: &str, id: &str) -> Option<RegistryEntry>;
```

### `registry_entry_in_tag`

Side: both.
Membership in the current side's merged tags. None for an unavailable registry or
entry; an absent tag, or a tag not containing the entry, returns false.

```rust
fn registry_entry_in_tag(&self, entry: &RegistryEntry, tag: &str) -> Option<bool>;
```

### `registry_protocol_id`

Side: both.
The network id of `name` in `registry` (`Registry.getId`): the number a packet carries for
it, for a mod that builds or reads raw packets (`minecraft:particle_type` and
`minecraft:flame`). Built-in registries answer their fixed ids, mod entries included;
data-driven ones (`minecraft:damage_type`, `minecraft:biome`, ...) answer the order the
server synced them in; custom data component types are included. A client reads its own
connection's registries, a server the ones it sends. The id holds for one connection and one
data reload: do not keep it across a reconnect, a reconfiguration or `/reload`. None for an
unknown registry or name, on a client before that registry was synced, and with no
connection. Allocates nothing; each registry is searched in order. Use
[`ItemKey::registry_id`] for the local prepared item number used by scatter rendering;
that read is available without a connection and is not a packet lookup.

```rust
fn registry_protocol_id(&self, registry: &Identifier, name: &Identifier) -> Option<i32>;
```

### `visit_registry_entries`

Side: both.
Visit the canonical entry IDs in the current side's registry, in the table's existing
order: numeric IDs for protocol tables, lexical order for name-keyed local tables.
IDs are borrowed for each call; use [`Identifier::parse`] if you need to retain a typed ID.
Return `ControlFlow::Break(())` to stop, or `ControlFlow::Continue(())` to keep visiting.
Returns `Ok(Continue(()))` on completion, including for an empty registry, or
`Ok(Break(()))` on early stop. An unknown registry or one not exposed on this side
returns [`RegistryReadError::UnknownRegistry`]. Without a live session, returns [`RegistryReadError::Unavailable`]. Neither calls `visit`.

```rust
fn visit_registry_entries(&self, registry: &str, visit: &mut dyn FnMut(&str) -> core::ops::ControlFlow<()>, ) -> Result<core::ops::ControlFlow<()>, RegistryReadError>;
```
