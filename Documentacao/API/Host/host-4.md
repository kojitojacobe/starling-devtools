# Métodos do host (parte 4/4): services … text

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: estes são os métodos chamados direto no host do hook (`host.metodo(...)`), por área.
`*Host` vale nos dois lados (leitura), `*ServerHost` só com `&mut dyn ServerHost`, `*ClientHost` só no
cliente. Métodos de um objeto específico ficam nos handles (pasta `Handles/`).

Áreas neste arquivo: services, tags, text

## `RuntimeLevels` (services)

The runtime_levels service, reached through its host.
Success from `open`, `unload` or `delete` admits a queued request, not its completion.
These requests are not restricted to the calling mod's namespace.
Apply failures are logged with the requesting mod and level id. A failed open
leaves the id unpublished and free to retry; a failed unload keeps it open for retry.

### `delete`

Side: server.
Remove the runtime level `id`, folder and all, once this server tick's levels
have ticked. A level that is open is saved and closed first (`level_unload` fires), as by
`unload`; a level that is not open, such as the leftovers of a crash, only has its files
removed, and a level with no files is nothing to delete. The structure references the
game keeps beside the world for the level go with its folder, unless another id would
share the file (`a_b:c` and `a:b_c` do) and that level exists. Links under `dimensions` or
`data` are never followed: the removal fails and is logged. Refused, now and again when
it is applied, with [`RuntimeLevelError::PlayersInside`] while a player or an arrival not
yet landed is in the level, with [`RuntimeLevelError::LevelsBelow`] while a level below
the id exists (`mymod:instance/ab` below `mymod:instance`: the folders nest), and with
[`RuntimeLevelError::AlreadyOpen`] for a level still waiting to open. A vanilla, startup
or data-pack id is refused with [`RuntimeLevelError::ReservedId`]. An `open` of a level
that is open and being deleted is `AlreadyOpen` until the delete is applied; one of a
level that was not open, made after the `delete`, is applied after it and starts empty.
If the level closed but its files could not all be removed, it stays closed and
`is_open` is false, `open` of the id is [`RuntimeLevelError::Removing`] and an `open`
already queued is dropped with a log line, until a second `delete` has removed them.

```rust
fn delete(&mut self, id: &str) -> Result<(), RuntimeLevelError>;
```

### `is_open`

Side: server.
Whether the level `id` is open: false until a queued `open` is applied, true until a
queued `unload` or `delete` is. Takes `&mut self` as the service's other methods do: a frame
resource is reached one way.

```rust
fn is_open(&mut self, id: &str) -> bool;
```

### `open`

Side: server.
Open the level `id` (`mymod:instance/ab`), as `level` describes. The request is checked
now and applied after this server tick's levels have ticked, never inside a level's tick:
the level is not open, and `is_open` says false, until then. The handle names this open of
the level and never a later one. A folder that exists under the id is reopened as it was
saved. `level_load` fires when it opens. Refused with [`RuntimeLevelError`] for an invalid
or reserved id, one already open or waiting, an unknown dimension type or generator, or an
unknown, invalid or incompatible biome source.

```rust
fn open(&mut self, id: &str, level: RuntimeLevel) -> Result<LevelRef, RuntimeLevelError>;
```

### `unload`

Side: server.
Save and close the open runtime level `id`, keeping its folder, once this server
tick's levels have ticked: `level_unload` fires then. Refused with
[`RuntimeLevelError::PlayersInside`] while a player or an arrival not yet landed is in the
level, now and again when it is applied: the mod moves its players out first
(`entity_teleport_to_level`). [`RuntimeLevelError::NotOpen`] means no runtime level
of that id is open to unload.

```rust
fn unload(&mut self, id: &str) -> Result<(), RuntimeLevelError>;
```

## `RenderAssets` (services)

The render_assets service, reached through its host.

### `animation`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
The keyframe animation `id`, from `assets/<namespace>/neoforge/animations/entity/<path>.json`
in the mod's or a pack's resources (NeoForge's `Model.getAnimation`), as the latest resource
load read it; `None` when no file gives it or the file failed to load. Get and
[`AnimationHolder::bake`] it once in `client_setup` and again in
`client_resources_reloaded`, not each frame.

```rust
fn animation(&self, id: &Identifier) -> Option<AnimationHolder>;
```

### `atlas_sprite_pixels`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
The pixels of one blocks-atlas sprite, as `TextureAtlas.getSprite(..)`'s `SpriteContents`
holds them: the first frame of an animated sprite (the one its `.mcmeta` starts on, not the
whole strip), untinted, RGBA8, read on the CPU from the published resources with no GPU
readback. `sprite` is the reference `texture_sprites` and `block_sprites` answer; it names
the blocks atlas, the only atlas a `SpriteRef` indexes (`TextureAtlas::Blocks`).

The size is the sprite's own frame as the engine stitched it, larger than the texture
budget lets the atlas array hold it included: such a sprite comes back at its own size, not
shrunk to the array's edge. A frame the atlas squared (a `.mcmeta` frame that is not
square) comes back squared. `AtlasSpriteError::NoSuchSprite` only for a reference whose array or layer is
out of range; `AtlasSpriteError::NotReady` before any resources are published. A
`SpriteRef` carries no generation: one kept across a resource reload may name a different
sprite and is read as that sprite, so resolve references again whenever
`block_sprites_version` changes. Each call copies the pixels: read once in `client_setup` or
`client_resources_reloaded` to bake a lookup texture, a colour table or a preview, not
each frame.

```rust
fn atlas_sprite_pixels(&self, sprite: SpriteRef, ) -> Result<AtlasSpritePixels, AtlasSpriteError>;
```

### `baked_model`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Borrow the baked model `key` names: its geometry and sprite names, before draw-time
tints, lighting or material selection. `ModelError::StaleModel` once a successful resource
reload supersedes the key's generation; `ModelError::UnknownModel` for a slot the store
lacks. Retain the key and borrow the model when reading its quads, without copying them.

```rust
fn baked_model(&self, key: BakedModelKey) -> Result<BakedModelView<'_>, ModelError>;
```

### `block_state_model`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
The model of block state `state` as vanilla draws a block state outside the terrain (a
moving piston block, a falling block, a block display): all the parts its blockstate file
selects for its properties, weighted alternatives picked at the fixed seed
`BlockEntityDrawContext::block` uses, tint layers from the block's tint sources without a
position. Any state: a mod's, vanilla's, a resource pack's. A block vanilla also draws with
a special renderer (the blocks vanilla's `BuiltInBlockModels` lists: chests, shulker
boxes, banners, heads and skulls, the bell, conduit, decorated pot, enchanting table's
book, copper golem statues, the end portal and gateway) is their composite: the
blockstate parts, then the special renderer's geometry with no block entity data (a
closed lid, a closed book lying on the enchanting table, a still banner with no
patterns, every face of the end portal and gateway, no profile), as a block display
shows it. It draws through
[`WorldDrawContext::draw_model_instances`](crate::WorldDrawContext::draw_model_instances),
[`InstanceGroupRef`] and `BlockEntityDrawContext::terrain_model`; the special part takes
the entity materials, no tint and no hidden faces. `ModelError::UnknownModel` for a state
that draws nothing (air, a block with no model) or one the live block-state index lacks
(a block it does not hold, or an ordinal past the block's states).
Resolve once per distinct state in `client_setup` and again in `client_resources_reloaded`,
not each frame; the handle goes stale on a reload.

```rust
fn block_state_model(&self, state: BlockState) -> Result<ModelRef, ModelError>;
```

### `block_state_models`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Keys of every baked model `state` can draw in the current published generation, in bake
order without repeats: each weighted alternative and each multipart part its properties
select, whichever one a position's seed would pick. Borrow the list from this generation;
a valid state with no baked binding has no keys. A state the live block-state index lacks
(a block it does not hold, or an ordinal past the block's states) returns
`ModelError::UnknownModel`. Retain the keys until the next `model_baking_completed`.

```rust
fn block_state_models(&self, state: BlockState) -> Result<BakedModelKeys<'_>, ModelError>;
```

### `compute_pipeline`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Resolve the handle of a registered compute pipeline ([`ComputePipeline`]) by ID once in
`client_setup` and again in `client_resources_reloaded`, not each frame. Returns
[`ComputePipelineError::Unknown`] for an unregistered ID,
[`ComputePipelineError::Invalid`] when the shader did not build in the current resource
load or the device refuses it, and [`ComputePipelineError::UnsupportedFeature`] when it
needs subgroup operations or `subgroupBarrier()` support the adapter lacks (DirectX 12
adapters lack subgroup barriers even when
[`RenderCapabilities::subgroup`](crate::RenderCapabilities::subgroup) is `true`).

```rust
fn compute_pipeline(&self, id: &Identifier, ) -> Result<ComputePipelineRef, ComputePipelineError>;
```

### `entity_cutout`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
As [`Self::entity_solid`] for `RenderTypes.entityCutout(texture)`: texels under alpha 0.1
are discarded.

```rust
fn entity_cutout(&self, texture: &Identifier) -> Result<RenderTypeRef, RenderTypeError>;
```

### `entity_solid`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
The render type `RenderTypes.entitySolid(texture)`: the built-in `minecraft:entity_solid`
drawing the dynamic texture `texture`, for `BlockEntityDrawContext::textured_quad`.
Memoized per texture as vanilla's is, so the same `texture` gives the same handle in one
resource load; resolve it once in `client_setup` and again in
`client_resources_reloaded`, not each frame. The texture need not exist yet: a draw asks
whether it does. Only `textured_quad` takes this handle; any other draw refuses it as
[`RenderTypeError::Unknown`].

```rust
fn entity_solid(&self, texture: &Identifier) -> Result<RenderTypeRef, RenderTypeError>;
```

### `entity_translucent`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
As [`Self::entity_solid`] for `RenderTypes.entityTranslucent(texture)`: alpha blended,
depth written, quads sorted far to near.

```rust
fn entity_translucent(&self, texture: &Identifier) -> Result<RenderTypeRef, RenderTypeError>;
```

### `model`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Resolve a registered standalone model once in `client_setup` and again in
`client_resources_reloaded`, not each frame. Resource-pack overrides and other
namespaces use the normal shared model store; no resource is read or baked here.

```rust
fn model(&self, id: &Identifier) -> Result<ModelRef, ModelError>;
```

### `pipeline_modifier`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Resolve the handle of a registered pipeline modifier by ID once in `client_setup`
(also valid in `client_resources_reloaded`). `Unknown` for an ID no mod registered.
Modifiers are static across resource reloads.

```rust
fn pipeline_modifier(&self, id: &Identifier, ) -> Result<PipelineModifierRef, RenderPipelineError>;
```

### `pipeline_pack_bound`

Side: client.
Whether a shader pack is active and compiled a pack program for `pipeline`'s
[`PackBinding`], so the pack draws it (Iris's `DHCompatInternal.shouldOverride` and
`shouldOverrideShadow`; `incompatiblePack` is the opposite). `false` when no pack is
active (the title screen included), when `pipeline` is stale or invalid, and when the
pack has no matching program or the pipeline has no `PackBinding`: the engine then draws
the pipeline through the mod's own shaders. Read in the render callbacks, as the state
was at the start of the frame; [`ShaderPackState::generation`] says when to ask again.

```rust
fn pipeline_pack_bound(&self, pipeline: RenderPipelineRef) -> bool;
```

### `render_pipeline`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Resolve the handle of a registered render pipeline by ID once in `client_setup` and
again in `client_resources_reloaded`, not each frame. `Unknown` for an ID
no mod registered, `Invalid` for one whose shader the current resources don't give or that
didn't compile. Nothing is read or compiled here.

```rust
fn render_pipeline(&self, id: &Identifier) -> Result<RenderPipelineRef, RenderPipelineError>;
```

### `render_type`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
Resolve the handle of a built-in ([`BUILTIN_RENDER_TYPE_IDS`]) or registered custom
[`RenderSetup`] render type by ID once in `client_setup` and again in
`client_resources_reloaded`, not each frame. Returns [`RenderTypeError::Unknown`] for an
unregistered ID, or [`RenderTypeError::Invalid`] when a custom render type's underlying
optional pipeline failed to build in the current resource load.

```rust
fn render_type(&self, id: &Identifier) -> Result<RenderTypeRef, RenderTypeError>;
```

### `shader_pack_block_id`

Side: client.
Published asset/data read: available in Setup, Reloading and World.
The active `shaders/` pack's `block.properties` integer id (`mc_Entity`) for `state`, as
Sunrise's shader-pack loader maps it: the one the engine's own terrain carries for it.
`None` when no pack is active and rendering (the title screen and a pack still loading
included), when the active pack is not a `shaders/` pack, when the pack gives `state` no
id, and when `state` is not in the live block-state index.

The answer changes when the active pack is loaded, switched or turned off, and
`shader_pack_active()` stays `true` across a switch from one pack to another. Compare
[`ShaderPackState::generation`] (from `shader_pack_state()`) to notice such a change, and
ask again when it moves; keep no cache beyond that.
Item and entity ids are not part of this read.

```rust
fn shader_pack_block_id(&self, state: BlockState) -> Option<i32>;
```

## `InstanceGroups` (services)

Client-side persistent copies of resolved models.

### `create_group`

Allocate storage for `capacity` copies, initially length zero.
Create at setup/reload, not each frame. Visible GPU-routed copies upload each drawn frame.
Reload, world close, disabling the owning mod, or explicit destroy retires the group.
Re-enabling a mod never revives its old handles; recreate groups after publication.

```rust
fn create_group(&self, model: ModelRef, capacity: u32) -> Result<InstanceGroupRef, GroupError>;
```

## `TagsHost` (tags)

The host's methods both sides share of the `tags` area, implemented by the game and reached through [`Host`].

### `tags`

The merged-tag service, using load-resolved block, item, fluid and tag keys.

```rust
fn tags(&self) -> &dyn Tags;
```

## `TextHost` (text)

The methods of the `text` area on both sides, implemented by the game and reached through [`Host`].

### `text_from_json`

Side: both.
Reads a text component as `/tellraw` and `ComponentSerialization.CODEC` take it: one
JSON or SNBT value (`"plain"`, `{"text":"Hi","color":"gold"}`, `["a",{"text":"b"}]`,
`translate`, `extra`, click and hover events), with nothing but whitespace after it
(Paper's `GsonComponentSerializer.deserialize`). None when it does not parse as one component:
an object needs one content key (a `type` binds alone, a null `type` counts as absent),
`text` must be a string, `extra` a non-empty list, and a style field that is present and
wrong refuses the whole component. Command, URL and page click actions use `command`, `url`
and `page`, respectively; a legacy `value`-only click for those actions is refused.
`open_url` requires a well-formed HTTP(S) URI; a malformed URI or another scheme
refuses the component (`Ok(None)`).
`show_item` refuses `minecraft:air`; a component removal (`!id`) requires an object value.
An object whose only content key is `index` is refused,
as in vanilla's codec; Sunrise follows vanilla there.

```rust
fn text_from_json(&self, json: &str) -> Result<Option<Text>, TextFormError>;
```

### `text_from_legacy`

Side: both.
Reads legacy formatting codes (`§a`, `§l`, `§r`...) as the font draws them
(`Style.applyLegacyFormat`; Bukkit's `ChatColor` strings): a colour code resets the
decorations, `§r` resets everything, an unknown code is dropped. `&` codes are not
read; a mod that takes them replaces `&` with `§` first, as
`ChatColor.translateAlternateColorCodes` does.

```rust
fn text_from_legacy(&self, legacy: &str) -> Result<Text, TextFormError>;
```

### `text_from_nbt`

Side: both.
Read a component with `ComponentSerialization.CODEC` and `NbtOps`.
A string is literal, including `§` codes. Numeric style flags are true when
nonzero, and a custom click payload keeps its original NBT tag types.
`Ok(None)` means the tag does not decode as a component; nesting beyond the
512 containers allowed by vanilla NBT returns [`TextFormError::TooDeep`].

```rust
fn text_from_nbt(&self, tag: &Tag) -> Result<Option<Text>, TextFormError>;
```

### `text_string`

Side: both.
`Component.getString()`: resolve translations, arguments, keybinds and
siblings to plain characters. Styles do not add characters; literal
legacy formatting codes remain.

On the client and its integrated server this uses the client process's
active language, resource-pack layers and key bindings, not a remote
player's language. A dedicated server uses built-in English, then
adds English from its enabled mods and data packs once before
`server_starting`. Keybind components there return the literal ID.
On a dedicated server, a component-valued translation replaces its
arguments and fallback.
Available outside drawing, including setup and pack discovery (before
language resources load, translations resolve to their fallback or key).
In-memory text reads do not enforce the 512-node serialization depth cap
or `ExtraCodecs` profile/property bounds.

```rust
fn text_string(&self, text: &Text) -> String;
```

### `text_to_nbt`

Side: both.
Encode one component with `ComponentSerialization.CODEC` and `NbtOps`.
An unstyled literal with no siblings encodes as a string. Translations and
styles are stored, not resolved. Refuses malformed fields and nesting
beyond vanilla NBT's 512 containers.

```rust
fn text_to_nbt(&self, text: &Text) -> Result<Tag, TextFormError>;
```
