# `DisplayRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A display entity of the open world (`block_display`, `item_display` or
`text_display`), narrowed with `host.display`.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: alignment, background, billboard, block_state, brightness, default_background, entity, glow_color_override, height, interpolation_duration, item_context, kind, line_width, see_through, set_alignment, set_background, set_billboard, set_block_state, set_brightness, set_default_background, set_glow_color_override, set_height, set_interpolation_duration, set_item, set_item_context, set_line_width, set_see_through, set_shadow_radius, set_shadow_strength, set_start_interpolation, set_teleport_duration, set_text, set_text_opacity, set_text_shadow, set_transformation, set_view_range, set_width, shadow_radius, shadow_strength, start_interpolation, teleport_duration, text, text_opacity, text_shadow, transformation, view_range, width, with_item

### `alignment`

Side: server.
`TextDisplay.getAlign`, from the left and right flags.

```rust
pub fn alignment(self, host: &dyn Host) -> Option<TextAlignment>;
```

### `background`

Side: server.
`TextDisplay.getBackgroundColor`: ARGB.

```rust
pub fn background(self, host: &dyn Host) -> Option<i32>;
```

### `billboard`

Side: server.
`Display.getBillboardConstraints`.

```rust
pub fn billboard(self, host: &dyn Host) -> Option<Billboard>;
```

### `block_state`

Side: server.
`BlockDisplay.getBlockState`; None for another kind of display.

```rust
pub fn block_state(self, host: &dyn Host) -> Option<BlockState>;
```

### `brightness`

Side: server.
`Display.getBrightnessOverride`: block and sky light, 0 to 15 each, or None for no override.

```rust
pub fn brightness(self, host: &dyn Host) -> Option<(u8, u8)>;
```

### `default_background`

Side: server.
`TextDisplay.FLAG_USE_DEFAULT_BACKGROUND`.

```rust
pub fn default_background(self, host: &dyn Host) -> Option<bool>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `glow_color_override`

Side: server.
`Display.getGlowColorOverride`: an ARGB color, or -1 for none.

```rust
pub fn glow_color_override(self, host: &dyn Host) -> Option<i32>;
```

### `height`

Side: server.
`Display.getHeight`: the culling box's height, 0 for none.

```rust
pub fn height(self, host: &dyn Host) -> Option<f32>;
```

### `interpolation_duration`

Side: server.
`Display.getTransformationInterpolationDuration`, in ticks.

```rust
pub fn interpolation_duration(self, host: &dyn Host) -> Option<i32>;
```

### `item_context`

Side: server.
`ItemDisplay.getItemTransform`: how the item is displayed.

```rust
pub fn item_context(self, host: &dyn Host) -> Option<ItemDisplayContext>;
```

### `kind`

Side: server.
Which `Display` subclass the entity is.

```rust
pub fn kind(self, host: &dyn Host) -> Option<DisplayKind>;
```

### `line_width`

Side: server.
`TextDisplay.getLineWidth`.

```rust
pub fn line_width(self, host: &dyn Host) -> Option<i32>;
```

### `see_through`

Side: server.
`TextDisplay.FLAG_SEE_THROUGH`.

```rust
pub fn see_through(self, host: &dyn Host) -> Option<bool>;
```

### `set_alignment`

Side: server.
Sets the alignment; false for another kind of display.

```rust
pub fn set_alignment(self, host: &mut dyn ServerHost, alignment: TextAlignment) -> bool;
```

### `set_background`

Side: server.
`TextDisplay.setBackgroundColor`; false for another kind of display.

```rust
pub fn set_background(self, host: &mut dyn ServerHost, argb: i32) -> bool;
```

### `set_billboard`

Side: server.
`Display.setBillboardConstraints`.

```rust
pub fn set_billboard(self, host: &mut dyn ServerHost, billboard: Billboard) -> bool;
```

### `set_block_state`

Side: server.
`BlockDisplay.setBlockState`; false for another kind of display or an unknown state.

```rust
pub fn set_block_state(self, host: &mut dyn ServerHost, state: BlockState) -> bool;
```

### `set_brightness`

Side: server.
`Display.setBrightnessOverride`; None clears the override. False for a
light level above 15.

```rust
pub fn set_brightness(self, host: &mut dyn ServerHost, brightness: Option<(u8, u8)>) -> bool;
```

### `set_default_background`

Side: server.
Sets the default-background flag; false for another kind of display.

```rust
pub fn set_default_background(self, host: &mut dyn ServerHost, on: bool) -> bool;
```

### `set_glow_color_override`

Side: server.
`Display.setGlowColorOverride`.

```rust
pub fn set_glow_color_override(self, host: &mut dyn ServerHost, color: i32) -> bool;
```

### `set_height`

Side: server.
`Display.setHeight`. Stores the given float; false if the display is unavailable.

```rust
pub fn set_height(self, host: &mut dyn ServerHost, height: f32) -> bool;
```

### `set_interpolation_duration`

Side: server.
`Display.setTransformationInterpolationDuration`.

```rust
pub fn set_interpolation_duration(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_item`

Side: server.
`ItemDisplay.setItemStack`; None empties it. False for another kind of display.

```rust
pub fn set_item(self, host: &mut dyn ServerHost, stack: Option<ItemStack>) -> Result<bool, StackWriteError>;
```

### `set_item_context`

Side: server.
`ItemDisplay.setItemTransform`; false for another kind of display.

```rust
pub fn set_item_context(self, host: &mut dyn ServerHost, context: ItemDisplayContext) -> bool;
```

### `set_line_width`

Side: server.
`TextDisplay.setLineWidth`; false for another kind of display.

```rust
pub fn set_line_width(self, host: &mut dyn ServerHost, width: i32) -> bool;
```

### `set_see_through`

Side: server.
Sets the see-through flag; false for another kind of display.

```rust
pub fn set_see_through(self, host: &mut dyn ServerHost, on: bool) -> bool;
```

### `set_shadow_radius`

Side: server.
`Display.setShadowRadius`. Stores the given float; false if the display is unavailable.

```rust
pub fn set_shadow_radius(self, host: &mut dyn ServerHost, radius: f32) -> bool;
```

### `set_shadow_strength`

Side: server.
`Display.setShadowStrength`. Stores the given float; false if the display is unavailable.

```rust
pub fn set_shadow_strength(self, host: &mut dyn ServerHost, strength: f32) -> bool;
```

### `set_start_interpolation`

Side: server.
`Display.setTransformationInterpolationDelay`. Like vanilla, every
call is sent to the clients that track the display, even with the
delay it already has, and each client restarts its interpolation.

```rust
pub fn set_start_interpolation(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_teleport_duration`

Side: server.
`Display.setPosRotInterpolationDuration`, kept from 0 to 59 as
vanilla's load keeps it.

```rust
pub fn set_teleport_duration(self, host: &mut dyn ServerHost, ticks: i32) -> bool;
```

### `set_text`

Side: server.
`TextDisplay.setText`; false for another kind of display.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn set_text(self, host: &mut dyn ServerHost, text: Text) -> Result<bool, TextFormError>;
```

### `set_text_opacity`

Side: server.
`TextDisplay.setTextOpacity`; false for another kind of display.

```rust
pub fn set_text_opacity(self, host: &mut dyn ServerHost, opacity: i8) -> bool;
```

### `set_text_shadow`

Side: server.
Sets the shadow flag; false for another kind of display.

```rust
pub fn set_text_shadow(self, host: &mut dyn ServerHost, on: bool) -> bool;
```

### `set_transformation`

Side: server.
`Display.setTransformation` writes the four components as given and does not
normalize or reject quaternions. This returns false if the display is unavailable.
The NBT transformation codec is separate: it normalizes quaternion component
lists when loading. Clients interpolate to the new transformation when the
start delay is set (`set_start_interpolation`).

```rust
pub fn set_transformation(self, host: &mut dyn ServerHost, transformation: Transformation) -> bool;
```

### `set_view_range`

Side: server.
`Display.setViewRange`. Stores the given float; false if the display is unavailable.

```rust
pub fn set_view_range(self, host: &mut dyn ServerHost, range: f32) -> bool;
```

### `set_width`

Side: server.
`Display.setWidth`. Stores the given float; false if the display is unavailable.

```rust
pub fn set_width(self, host: &mut dyn ServerHost, width: f32) -> bool;
```

### `shadow_radius`

Side: server.
`Display.getShadowRadius`.

```rust
pub fn shadow_radius(self, host: &dyn Host) -> Option<f32>;
```

### `shadow_strength`

Side: server.
`Display.getShadowStrength`.

```rust
pub fn shadow_strength(self, host: &dyn Host) -> Option<f32>;
```

### `start_interpolation`

Side: server.
`Display.getTransformationInterpolationDelay`: ticks before an
interpolation starts.

```rust
pub fn start_interpolation(self, host: &dyn Host) -> Option<i32>;
```

### `teleport_duration`

Side: server.
`Display.getPosRotInterpolationDuration`: ticks a move eases over, 0 to 59.

```rust
pub fn teleport_duration(self, host: &dyn Host) -> Option<i32>;
```

### `text`

Side: server.
`TextDisplay.getText`; None for another kind of display.
Refuses text deeper than 512 component nodes before applying any changes.

```rust
pub fn text(self, host: &dyn Host) -> Result<Option<Text>, TextFormError>;
```

### `text_opacity`

Side: server.
`TextDisplay.getTextOpacity`: -1 is opaque, else 0 to 127 then -128 to -2.

```rust
pub fn text_opacity(self, host: &dyn Host) -> Option<i8>;
```

### `text_shadow`

Side: server.
`TextDisplay.FLAG_SHADOW`.

```rust
pub fn text_shadow(self, host: &dyn Host) -> Option<bool>;
```

### `transformation`

Side: server.
`Display.createTransformation`: the current server-side components, before any client interpolation.

```rust
pub fn transformation(self, host: &dyn Host) -> Option<Transformation>;
```

### `view_range`

Side: server.
`Display.getViewRange`.

```rust
pub fn view_range(self, host: &dyn Host) -> Option<f32>;
```

### `width`

Side: server.
`Display.getWidth`: the culling box's width, 0 for none.

```rust
pub fn width(self, host: &dyn Host) -> Option<f32>;
```

### `with_item`

Lends the current `ItemDisplay.getItemStack` without copying its components.
Use [`ItemStackView::project`] if you need the components or an owned stack
that can outlive this call. Returns `None` without calling `read` when the
stack is empty, this is not a live item display, or the read is unavailable.

```rust
pub fn with_item<R>(self, host: &dyn Host, read: impl for<'a>FnOnce(ItemStackView<'a>) -> R, ) -> Option<R>;
```
