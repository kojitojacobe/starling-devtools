# Hooks: Cliente e Render (parte 2/3)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `register_client_item_extensions`, `register_client_tooltip_component_factories`, `register_color_resolvers`, `register_debug_entries`, `register_debug_renderers`, `register_dimension_transition_screen`, `register_entity_layers`, `register_entity_renderers`, `register_entity_spectator_shaders`, `register_fluid_models`, `register_gui_layers`, `register_item_models`, `register_item_tint_sources`, `register_layer_definitions`, `register_model_loaders`, `register_particle_groups`, `register_particle_providers`, `register_pipeline_modifiers`, `register_preset_editors`, `register_range_select_item_model_property`, `register_render_controls`, `register_render_pipelines`, `register_render_state_modifiers`, `register_select_item_model_property`, `register_special_model_renderer`, `register_sprite_sources`, `register_texture_atlases`, `render_arm`, `render_fog`, `render_frame_post`, `render_frame_pre`, `render_gui_post`, `render_gui_pre`, `render_hand`, `render_item_in_frame`, `render_level_stage`, `render_living_post`, `render_living_pre`, `render_name_tag_can_render`, `render_name_tag_do_render`, `render_player_post`, `render_player_pre`, `render_tooltip_gather_components`, `render_tooltip_pre`, `render_tooltip_texture`, `render_view_transform`, `resolve_player_skin`, `screen_char_typed_post`, `screen_char_typed_pre`, `screen_closing`, `screen_exclusion_areas`, `screen_files_dropped`, `screen_init_post`, `screen_init_pre`, `screen_key_pressed_post`, `screen_key_pressed_pre`, `screen_key_released_post`, `screen_key_released_pre`, `screen_mouse_button_pressed_post`, `screen_mouse_button_pressed_pre`, `screen_mouse_button_released_post`, `screen_mouse_button_released_pre`, `screen_mouse_dragged_post`, `screen_mouse_dragged_pre`, `screen_mouse_moved_pre`, `screen_mouse_scrolled_post`, `screen_mouse_scrolled_pre`, `screen_opening`, `screen_pointer_motion`, `screen_preedit_post`, `screen_preedit_pre`, `screen_render_background`

### `register_client_item_extensions`

Register worn equipment providers on the client, like NeoForge's RegisterClientExtensionsEvent.
Each client resource load bakes the requested models and binds the requested atlas sprites
before reload listeners apply. Models may use any valid namespace. Draw callbacks borrow
the live stack and asset layer and select from those bindings. An ordinary registration
error rejects only that call and preserves other successful registrations. A panic discards only
that listener's batch. Do not keep references from a discarded
batch. Server-only packages cannot listen.
Side: client.

```rust
fn register_client_item_extensions(&self, context: &RegistrationContext, event: &mut RegisterClientItemExtensionsEvent<'_>);

pub struct RegisterClientItemExtensionsEvent {
    pub extensions: & 'a mut dyn mod_api :: ClientItemExtensionsRegistrar,
}
```

### `register_client_tooltip_component_factories`

Register client tooltip component factories for custom `TooltipComponentData` types
(NeoForge's `RegisterClientTooltipComponentFactoriesEvent`). Asked once at client
startup. Call `event.factories.register::<MyData, MyClientComponent>(|data| ...)` to
map each custom `TooltipComponent` produced by `ItemPart::tooltip_image` or
`render_tooltip_gather_components` into a `ClientTooltipComponent` that measures and
draws itself. A later registration for the same type replaces the earlier one. A listener
that panics leaves all previously registered factories in place and publishes none of its own.
Side: client.

```rust
fn register_client_tooltip_component_factories(&self, context: &RegistrationContext, event: &mut RegisterClientTooltipComponentFactoriesEvent<'_>);

pub struct RegisterClientTooltipComponentFactoriesEvent {
    pub factories: & 'a mut dyn mod_api :: ClientTooltipComponentFactoriesRegistrar,
}
```

### `register_color_resolvers`

The colour resolvers block tints blend over the biomes around a block (NeoForge's
`RegisterColorHandlersEvent.ColorResolvers`): `register(resolver)` adds the mod's own
`BiomeColorResolver` and returns the `ColorResolver` to pass to `ClientHost::biome_tint`
or `BlockAndTintGetter::block_tint`. The game blends a mod's resolver over the biome blend
radius and caches it per section while it meshes, as it does vanilla's grass, foliage and
water. Asked once at start on the client, before `register_block_tint_sources` and before
resources load.
If this listener panics or a phase call is refused, none of its registrations take effect.
Side: client.

```rust
fn register_color_resolvers(&self, context: &RegistrationContext, event: &mut RegisterColorResolversEvent<'_>);

pub struct RegisterColorResolversEvent {
    pub resolvers: & 'a mut dyn ColorResolvers,
}
```

### `register_debug_entries`

Register F3 debug entries once at client startup (NeoForge's `RegisterDebugEntriesEvent`).
Each mod receives an empty batch. Push `DebugEntry::text` with its line callback or
`DebugEntry::renderer` for a renderer toggle. Call [`DebugEntry::with_reduced_debug_info`]
to opt an entry into showing under reduced debug info (default `false`, matching vanilla's
`DebugScreenEntry.isAllowed`). Text callbacks run only while their entry is visible.
Malformed or duplicate IDs (including built-in vanilla entry IDs) are logged and left out.
Side: client.

Each mod receives its own empty `event.entries` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_debug_entries(&self, context: &RegistrationContext, event: &mut RegisterDebugEntriesEvent<'_>);

pub struct RegisterDebugEntriesEvent {
    pub entries: & 'a mut Vec < DebugEntry >,
}
```

### `register_debug_renderers`

Collect world-space debug renderers at each client renderer-list refresh (NeoForge's
`RegisterDebugRenderersEvent`). Push `DebugRenderer::new(draw)` for each renderer that
should run until the next refresh. Use `event.is_debug_entry_enabled(id)` to gate a
renderer on a vanilla or startup `DebugEntry` switch, or push unconditionally.
Side: client.

Each mod receives its own empty `event.renderers` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_debug_renderers(&self, context: &RegistrationContext, event: &mut RegisterDebugRenderersEvent<'_>);

pub struct RegisterDebugRenderersEvent {
    pub(super) entries: & 'a dyn mod_api :: __private :: DebugEntryStates,
    pub renderers: & 'a mut Vec < DebugRenderer >,
}
```

### `register_dimension_transition_screen`

Register loading-screen factories once at client startup (NeoForge's
`RegisterDimensionTransitionScreenEvent`). Each mod receives an empty batch.
Conditional pairs take priority over incoming, then outgoing. The first valid
factory for a key wins. Unmatched travel, login and death use vanilla for a new screen.
The client keeps whichever presentation is already open on an in-place load update.
Side: client.

Each mod receives its own empty `event.screens` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_dimension_transition_screen(&self, context: &RegistrationContext, event: &mut RegisterDimensionTransitionScreenEvent<'_>);

pub struct RegisterDimensionTransitionScreenEvent {
    pub screens: & 'a mut Vec < mod_api :: DimensionTransitionScreen >,
}
```

### `register_entity_layers`

The layers a mod inspects, hides or adds on living entity renderers (NeoForge's
`EntityRenderersEvent.AddLayers`): `add(target, layer)`, `stock_layers(&target)` and
`hide(target, stock_layer)`. Every living entity of the type, or every player of the player
model, in view draws `EntityRenderLayer::submit` after its model, its unhidden stock layers
and the mod layers added before, with `StockLayerDraw` to redraw a hidden stock layer per
entity. The final body model is borrowed for `submit`; it is `None` when no body was posed,
as after a successful replacement renderer. `entity_types`, `is_living`, `player_models`,
`has_mod_renderer` and `stock_layers` tell what renderers this load built. A target that is
no living entity type, or a stock layer a renderer lacks, is refused by name. Asked on the
client on every resource load, the first one and each reload, after the renderers resolve
(`register_entity_renderers`): added layers and hidden stock layers don't carry over from
one load to the next, so register them again each time. A mod's layer that panics in
`submit` stays disabled when re-added with the same `Arc`. In the ordered body pass,
layers submit in level join order, interleaved with general entity renderer submissions.
If this registration listener panics or is phase-refused, none of its added layers or
stock-layer hides take effect; later listeners still register in the same order.
Side: client.

```rust
fn register_entity_layers(&self, context: &RegistrationContext, event: &mut RegisterEntityLayersEvent<'_>);

pub struct RegisterEntityLayersEvent {
    pub layers: & 'a mut dyn EntityLayers,
}
```

### `register_entity_renderers`

The code-defined renderers of entity types (NeoForge's
`EntityRenderersEvent.RegisterRenderers`, `registerEntityRenderer`): `register(type,
renderer)`, and every entity of the type `type` (`mymod:bolt`) in view is drawn by
`EntityRenderer::submit` in place of the type's own drawing. A later registration for a
type replaces the earlier one; a type the game does not know is logged with its id and
draws nothing new. Asked once at start on the client, before resources load; the game
resolves each type's renderer on every resource load. This build draws the registered
renderers of content mods' thrown types, of the living types drawn as mobs (in place of
the model and its vanilla layers), of primed TNT (in place of the flashing cube), of
experience orbs (in place of the billboarded orb quad) and of paintings (in place of the
painting's quads) and of item frames and glow item frames (in place of the frame model and
the item or map on its face);
general entity types draw only through their renderer, if registered. That renderer reads
the published generation of synced attachments through `EntityRenderState::attachments`.
Other entity families keep their own drawing, including the dragon and end crystals. General, living,
primed TNT and experience orb renderers submit at each entity's slot in level join order.
If this listener panics, none of its registrations take effect.
Side: client.

```rust
fn register_entity_renderers(&self, context: &RegistrationContext, event: &mut RegisterEntityRenderersEvent<'_>);

pub struct RegisterEntityRenderersEvent {
    pub renderers: & 'a mut dyn EntityRenderers,
}
```

### `register_entity_spectator_shaders`

Register the screen effect spectating an entity type puts on, once at client startup
(NeoForge's `RegisterEntitySpectatorShadersEvent`), as vanilla's creeper, spider and
enderman do. Pass each `EntitySpectatorShader` to `event.register(shader)`.
The first registration for an entity type wins, vanilla's own counting as
first, so a mod can't change what the vanilla mobs show; a skipped or malformed
registration is logged. The effect applies while the first-person view follows that
entity, and the third-person view or leaving it clears it.
Side: client.

```rust
fn register_entity_spectator_shaders(&self, context: &RegistrationContext, event: &mut RegisterEntitySpectatorShadersEvent<'_>);

pub struct RegisterEntitySpectatorShadersEvent {
     shaders: & 'a mut Vec < mod_api :: EntitySpectatorShader >,
}
```

### `register_fluid_models`

The models of your world fluids (NeoForge's `RegisterFluidModelsEvent`): call
`event.register(model)` with a `FluidModel` per fluid whose look doesn't say all of it. Its
sprites are block atlas textures, baked at every resource load from that pack's files; the
tint stays the look's. A fluid without one draws its look's sprite on every surface, or
water's textures when it has none. Asked at startup and on resource reload before baking, and
only on the client.
Side: client.

```rust
fn register_fluid_models(&self, context: &RegistrationContext, event: &mut RegisterFluidModelsEvent<'_>);

pub struct RegisterFluidModelsEvent {
     models: & 'a mut Vec < mod_api :: FluidModel >,
}
```

### `register_gui_layers`

Register, wrap or replace a HUD layer with an owned draw callback (NeoForge's
`RegisterGuiLayersEvent`). Asked once at client startup. The installed body runs
between `gui_layer_pre` and `gui_layer_post` unless Pre cancels it. Use
`event.layers.register(id, placement, Box::new(draw))` to insert a new slot,
or `replace_layer` and `wrap_layer` to change an existing slot's body.
`minecraft:player_health` is the heart slot only. Use `minecraft:air_level` as the
`Above` anchor to place a layer above all status rows. A status replacement or wrapper
runs even when the original body would not draw, including under F1.
A listener sees its pending edits; they publish only after a successful return.
A panic during registration, including while dropping a superseded staged body, disables
that listener for the session and reports its mod in the log and client error toast.
Side: client.

```rust
fn register_gui_layers(&self, context: &RegistrationContext, event: &mut RegisterGuiLayersEvent<'_>);

pub struct RegisterGuiLayersEvent {
    pub layers: & 'a mut dyn GuiLayerRegistrar,
}
```

### `register_item_models`

Register the item model node types a mod adds (NeoForge's `RegisterItemModelsEvent`). Asked
once at start on the client, before resources load. Use [`RegisterItemModelsEvent::register`]
to bind each type identifier directly to its decode-time factory, which parses the node's
JSON object through [`ItemModelConfig`] once on each load/reload, declares any nested child item models through
[`ItemModelChildren`], and returns the per-stack callback that pushes [`ItemModelLayer`]
choices referencing those child keys. Any valid [`Identifier`] (including `minecraft:`) is
accepted; a later registration for the same id replaces the earlier one (last-writer-wins),
and registering a built-in vanilla or engine item model type id overrides that built-in when
decoding item definitions.
Side: client.

```rust
fn register_item_models(&self, context: &RegistrationContext, event: &mut RegisterItemModelsEvent<'_>);

pub struct RegisterItemModelsEvent {
    pub(super) models: & 'a mut Vec < ItemModelRegistration >,
}
```

### `register_item_tint_sources`

Register the item tint sources a mod adds (NeoForge's
`RegisterColorHandlersEvent.ItemTintSources`). Asked once at start on the client, before
resources load. Use [`RegisterItemTintSourcesEvent::register`] to bind each tint source
identifier directly to its decode-time factory, which parses the tint entry's JSON object
once on each load/reload and returns the per-stack ARGB colour callback. Any valid
`<namespace>:<path>` identifier (including `minecraft:`) is accepted; a later registration
for the same id replaces the earlier one (last-writer-wins), and registering a built-in
vanilla tint source id overrides that built-in when decoding item definitions.
Side: client.

```rust
fn register_item_tint_sources(&self, context: &RegistrationContext, event: &mut RegisterItemTintSourcesEvent<'_>);

pub struct RegisterItemTintSourcesEvent {
    pub(super) sources: & 'a mut Vec < ItemTintSourceRegistration >,
}
```

### `register_layer_definitions`

Register suppliers for entity model layers (NeoForge's
`EntityRenderersEvent.RegisterLayerDefinitions`). Called once at client startup.
Use [`RegisterLayerDefinitionsEvent::register`] to bind each layer ID to its supplier;
accepted suppliers run once when the layer table is frozen. A supplier panic is
logged and shown in a client error toast naming its mod; other suppliers still run.
Bake the realized definitions through `ClientHost::bake_layer`. API @API:model_layers@.
Side: client.

```rust
fn register_layer_definitions(&self, context: &RegistrationContext, event: &mut RegisterLayerDefinitionsEvent<'_>);

pub struct RegisterLayerDefinitionsEvent {
    pub(super) layers: & 'a mut Vec < LayerDefinitionRegistration >,
}
```

### `register_model_loaders`

Register the model loaders a mod adds (NeoForge's `ModelEvent.RegisterLoaders`). Asked once
at start on the client, before resources load. Use [`RegisterModelLoadersEvent::register`]
to bind each loader identifier to its schema and bake callback. Each model and set of
resolved texture slots invokes that callback once per load or reload. The callback's quads
replace the cuboid geometry unless the loader explicitly delegates to the cuboid decoder.
An absent required loader rejects its declaring model file. A reference to that file uses
the missing model at that link without discarding a descendant's own geometry.
Duplicates and collisions with built-ins (`neoforge:composite`, `neoforge:obj`, `neoforge:empty`,
`fusion:model`) are registration errors.
Side: client.

```rust
fn register_model_loaders(&self, context: &RegistrationContext, event: &mut RegisterModelLoadersEvent<'_>);

pub struct RegisterModelLoadersEvent {
    pub(super) loaders: & 'a mut Vec < ModelLoaderRegistration >,
}
```

### `register_particle_groups`

Register the render groups a mod's particles draw in (NeoForge's `RegisterParticleGroupsEvent`).
Called once at client startup. Use [`RegisterParticleGroupsEvent::register`] to bind an ID to
a factory run once per particle engine construction. Sprite loads and reloads only resolve
each particle type against the constructed groups.
Side: client.

```rust
fn register_particle_groups(&self, context: &RegistrationContext, event: &mut RegisterParticleGroupsEvent<'_>);

pub struct RegisterParticleGroupsEvent {
    pub(super) groups: & 'a mut Vec < ParticleGroupRegistration >,
}
```

### `register_particle_providers`

Registers logical-client sprite-set factories for already registered [`ParticleType`]s
(NeoForge's `RegisterParticleProvidersEvent`). Each provider creates owned particles
from typed options. The last successful registration per type wins. Sprite reload
drops live and pending instances and binds the factories to the new sprite sets.
If a listener panics or a phase call is refused, none of its registrations take effect.
Side: client.

```rust
fn register_particle_providers(&self, context: &RegistrationContext, event: &mut RegisterParticleProvidersEvent<'_>);

pub struct RegisterParticleProvidersEvent {
    pub providers: & 'a mut dyn ParticleProviders,
}
```

### `register_pipeline_modifiers`

Register pipeline modifiers once at client startup (NeoForge's
`RegisterPipelineModifiersEvent`): call `event.register(modifier)` with each
[`PipelineModifier`]. Modifiers are plain data state overrides (blend, depth compare,
depth write, depth bias, face culling, colour write mask, polygon mode, primitive
topology) applied during world drawing via [`WorldDrawContext::with_pipeline_modifier`].
Duplicate modifier IDs and non-finite depth-bias slope scales fail startup.
Side: client.

```rust
fn register_pipeline_modifiers(&self, context: &RegistrationContext, event: &mut RegisterPipelineModifiersEvent<'_>);

pub struct RegisterPipelineModifiersEvent {
    pub(super) mod_id: &'static str,
    pub(super) modifiers: & 'a mut Vec < mod_api :: PipelineModifier >,
}
```

### `register_preset_editors`

Register client editor factories for world-preset keys once at startup
(NeoForge's `RegisterPresetEditorsEvent`). Use [`RegisterPresetEditorsEvent::register`] to
bind each preset identifier directly to its factory. Any valid `<namespace>:<path>`
identifier (including `minecraft:`) is accepted; a later registration for the same preset
replaces the earlier one (last-writer-wins), and registering a vanilla preset
(`minecraft:flat`, `minecraft:single_biome_surface`) overrides its built-in editor.
Unregistered presets retain their built-in editor, or their disabled Customize button.
Side: client.

```rust
fn register_preset_editors(&self, context: &RegistrationContext, event: &mut RegisterPresetEditorsEvent<'_>);

pub struct RegisterPresetEditorsEvent {
    pub(super) editors: & 'a mut Vec < PresetEditorFactoryRegistration >,
}
```

### `register_range_select_item_model_property`

Register the numeric `minecraft:range_dispatch` item model properties a mod adds (NeoForge's
`RegisterRangeSelectItemModelPropertyEvent`). Asked once at start on the client, before
resources load. Use [`RegisterRangeSelectItemModelPropertyEvent::register`] to bind each
property identifier directly to its decode-time factory, which parses the `range_dispatch`
node's JSON object once on each load/reload and returns the per-stack numeric callback. Any
valid `<namespace>:<path>` identifier (including `minecraft:`) is accepted; a later
registration for the same id replaces the earlier one (last-writer-wins), and registering a
built-in vanilla property id overrides that built-in when decoding item definitions.
Side: client.

```rust
fn register_range_select_item_model_property(&self, context: &RegistrationContext, event: &mut RegisterRangeSelectItemModelPropertyEvent<'_>);

pub struct RegisterRangeSelectItemModelPropertyEvent {
    pub(super) properties: & 'a mut Vec < RangeSelectPropertyRegistration >,
}
```

### `register_render_controls`

Claim at client registration that this enabled mod provides render controls, by pushing
`()` onto `event.providers`.

Saved non-vanilla render overrides (`sunrise-graphics.txt` and extended render distance)
apply only when at least one enabled mod answers this hook, before the worker pool and
renderer are created; otherwise engine defaults apply. Answering the hook is the claim.
Side: client.

Each mod receives its own empty `event.providers` batch; every entry it adds is recorded
as that mod's.

```rust
fn register_render_controls(&self, context: &RegistrationContext, event: &mut RegisterRenderControlsEvent<'_>);

pub struct RegisterRenderControlsEvent {
    pub providers: & 'a mut Vec < () >,
}
```

### `register_render_pipelines`

Register render pipelines and custom render types once at client startup (NeoForge's
`RegisterRenderPipelinesEvent`; 1.21.1 mods used `RegisterShadersEvent`): call
`event.register(pipeline)` with each [`RenderPipeline`] and
`event.register_render_type(setup)` with each [`RenderSetup`].
`event.compute_pipeline(pipeline)` with each [`ComputePipeline`] (a GLSL compute shader
`assets/<ns>/shaders/compute/<path>.csh`, its [`BindGroupLayout`] and defines). Each pipeline carries a
[`PipelineState`] (blend including [`PipelineBlend::Opaque`] and
[`PipelineBlend::Custom`], optional [`DepthState`] with [`DepthCompare`] and depth bias,
culling, colour write mask, polygon mode, and [`PrimitiveTopology`]), optional multi-target
[`ColorTargetState`] slots up to [`MAX_COLOR_TARGETS`] (8), optional `.order_independent()`
opt-in for [`RenderLevelStage::OitTranslucent`], optional separate vertex shader and
defines. Each [`RenderSetup`] wraps a registered mod or vanilla pipeline ID with texture
bindings, lightmap/overlay toggles, crumbling/sorting/solid-phase flags,
[`LayeringTransform`], [`TextureTransform`], and [`OutlineProperty`]. The game builds them
with its own at startup and again on every resource reload.
Any valid [`Identifier`] is accepted, and duplicate mod IDs fail startup, regardless of
required or optional policy. Collisions with vanilla are checked in the corresponding
required or optional table (and custom render types are checked against
[`BUILTIN_RENDER_TYPE_IDS`]). An unavailable vanilla pipeline table fails startup
registration. Non-finite depth bias slope scales, colour target indices `>= 8`, and
differing blend functions across active colour targets fail startup registration. A
required pipeline whose shader (or OIT variant when `.order_independent()`) is missing or
doesn't build fails the load: the game does not start, and a reload fails and keeps the
previous resources. An [optional](RenderPipeline::optional()) one is logged and resolves
to [`RenderPipelineError::Invalid`].
Side: client.

```rust
fn register_render_pipelines(&self, context: &RegistrationContext, event: &mut RegisterRenderPipelinesEvent<'_>);

pub struct RegisterRenderPipelinesEvent {
    pub(super) mod_id: &'static str,
    pub(super) render_types: & 'a mut Vec < mod_api :: RenderSetup >,
    pub(super) compute_pipelines: & 'a mut Vec < mod_api :: ComputePipeline >,
    pub(super) pipelines: & 'a mut Vec < mod_api :: RenderPipeline >,
}
```

### `register_render_state_modifiers`

Register modifiers that attach typed data to [`EntityRenderState`] right after vanilla
extraction, before host-less submission (`EntityRenderer::submit` and
`EntityRenderLayer::submit`), matching NeoForge's `RegisterRenderStateModifiersEvent`.

Asked once at client startup before the first resource load; each resource load resolves
registered targets against the loaded entity types. Targets reuse [`LayerTarget`]
(`LayerTarget::Entity(id)` or `LayerTarget::Player(model)`). Modifiers run once per entity
draw in registration order with a read-only `&dyn ClientHost` and an optional live
`EntityRef` (`None` for synthetic previews); both replacement renderers and entity layers
read that same extracted state. No live entity borrow is kept across frames. A panicking
modifier has its edits discarded and is disabled for the session with an error log and
toast naming the mod, without affecting other modifiers. Native-only (not on wasm).
Side: client.

```rust
fn register_render_state_modifiers(&self, context: &RegistrationContext, event: &mut RegisterRenderStateModifiersEvent<'_>);

pub struct RegisterRenderStateModifiersEvent {
    pub modifiers: & 'a mut dyn RenderStateModifiers,
}
```

### `register_select_item_model_property`

Register the categorical `minecraft:select` item model properties a mod adds (NeoForge's
`RegisterSelectItemModelPropertyEvent`). Asked once at start on the client, before resources
load. Use [`RegisterSelectItemModelPropertyEvent::register`] to bind each property
identifier directly to its decode-time factory, which parses the `select` node's JSON object
once on each load/reload and returns both the per-case `when` value decoder
(`&Tag -> Result<T, String>`) and the per-stack categorical callback
(`-> Option<T>`). Any valid [`Identifier`] (including `minecraft:`) is accepted;
a later registration for the same id replaces the earlier one (last-writer-wins), and
registering a built-in vanilla property id overrides that built-in when decoding item
definitions.
Side: client.

```rust
fn register_select_item_model_property(&self, context: &RegistrationContext, event: &mut RegisterSelectItemModelPropertyEvent<'_>);

pub struct RegisterSelectItemModelPropertyEvent {
    pub(super) properties: & 'a mut Vec < SelectPropertyRegistration >,
}
```

### `register_special_model_renderer`

Register factories for special item model types (NeoForge's `RegisterSpecialModelRendererEvent`).
Called once at client startup, before resources load. The last registration of a type wins,
including for vanilla's types. Each `minecraft:special` node is decoded and baked afresh on
resource reload; the baked renderer submits to a scoped collector when the item is drawn.
A listener that panics or incurs a phase refusal leaves the previous factories and
replacement reports unchanged.
Side: client.

```rust
fn register_special_model_renderer(&self, context: &RegistrationContext, event: &mut RegisterSpecialModelRendererEvent<'_>);

pub struct RegisterSpecialModelRendererEvent {
    pub renderers: & 'a mut dyn SpecialModelRenderers,
}
```

### `register_sprite_sources`

Register the atlas sprite source types a mod adds (NeoForge's `RegisterSpriteSourcesEvent`).
Asked once at start on the client, before resources load. Use
[`RegisterSpriteSourcesEvent::register`] to bind each type identifier directly to its
provider callback; an entry of an atlas definition's `sources` whose `type` is a registered
id invokes that provider at its place in the list, on every load and reload. Any valid
`<namespace>:<path>` identifier (including `minecraft:`) is accepted; a later registration
for the same id replaces the earlier one, and registering a built-in vanilla source id
overrides that built-in when decoding atlas definitions.
Side: client.

```rust
fn register_sprite_sources(&self, context: &RegistrationContext, event: &mut RegisterSpriteSourcesEvent<'_>);

pub struct RegisterSpriteSourcesEvent {
    pub(super) sources: & 'a mut Vec < SpriteSourceRegistration >,
}
```

### `register_texture_atlases`

Declare atlases beside the game's (`RegisterTextureAtlasesEvent`). Call
`event.register(atlas)` with each `TextureAtlasRegistration`, which names the atlas
definition that lists its sprites. Called at first client load and every resource reload,
before textures are stitched.
Side: client.

```rust
fn register_texture_atlases(&self, context: &RegistrationContext, event: &mut RegisterTextureAtlasesEvent<'_>);

pub struct RegisterTextureAtlasesEvent {
     atlases: & 'a mut Vec < TextureAtlasRegistration >,
}
```

### `render_arm`

Before this window's player's first-person `left` or right arm is
drawn (`RenderArmEvent`, in `renderPlayerArm` and `renderMapHand`):
the empty main hand's arm, and the arms under a held map, never while
the player is invisible. `player` and `player_entity_id` are the
local player's UUID and entity id. `draw`'s pose stack starts at the
arm model's origin, in blocks, posed as vanilla's arm is (with any
`render_hand`), lit with the light at the eyes; add
geometry with `draw.cube`, `draw.quad`, `draw.block` (taking a resolved
`BlockState`) and `draw.item`. Set `canceled` to leave out vanilla's arm;
what the mods drew stays. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_arm(&self, host: &dyn ClientHost, event: &mut RenderArmEvent<'_>) -> Flow;

pub struct RenderArmEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub left: bool,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_fog`

Final world fog, after the computed color hook, ordinary calculations and Sunrise's fog
option, before upload. Title panoramas skip it. Invalid color or distance values retain the
original whole fog.
Side: client.

```rust
fn render_fog(&self, host: &dyn ClientHost, event: &mut RenderFogEvent<'_>);

pub struct RenderFogEvent {
    pub partial: f32,
    pub camera: [f64 ; 3],
    pub fog_type: mod_api :: client :: fog :: FogType,
    pub fog: & 'a mut mod_api :: client :: fog :: FogData,
}
```

### `render_frame_post`

Once a frame, in a world or not, right after the frame was rendered
(NeoForge's `RenderFrameEvent.Post`). `elapsed` is the frame's time. It
fires for a frame the renderer skipped too; `flip_frame` is the moment a
frame was presented. `world_partial_tick` is the interpolation used by
that frame, held while paused or frozen; `partial_tick` is the advancing
window clock. Outside a world both use the window clock. Neither is
recomputed after listeners run. Client-side.
Side: client.

```rust
fn render_frame_post(&self, host: &mut dyn ClientHost, event: &mut RenderFramePostEvent);

pub struct RenderFramePostEvent {
    pub elapsed: Duration,
    pub world_partial_tick: f32,
    pub partial_tick: f32,
}
```

### `render_frame_pre`

Once a frame, in a world or not, after Sunrise's extras and just before
the frame is rendered (NeoForge's `RenderFrameEvent.Pre`). `elapsed` is
the frame's time. `world_partial_tick` is the interpolation about to be
drawn, held while paused or frozen; `partial_tick` is the window clock,
which keeps advancing. Outside a world both use the window clock.
Listener writes do not change this frame's captured interpolation. Client-side.
Side: client.

```rust
fn render_frame_pre(&self, host: &mut dyn ClientHost, event: &mut RenderFramePreEvent);

pub struct RenderFramePreEvent {
    pub elapsed: Duration,
    pub world_partial_tick: f32,
    pub partial_tick: f32,
}
```

### `render_gui_post`

After the complete in-world HUD layer walk (NeoForge's `RenderGuiEvent.Post`),
including under F1, and before screens, toasts, debug overlays and IME draw.
Use `event.draw` to draw in GUI pixels and `ClientHost::hud_layer_bounds` to
read the clipped bounds of earlier layers (e.g. `"minecraft:effects"`).
Use `ClientHost::debug_overlay_visible()` to leave room for the debug overlay.
Skipped during replay, when there is no in-world HUD pass, or when a mod
cancels `render_gui_pre`. A panicking listener's drawing is discarded. Client-side.
Side: client.

```rust
fn render_gui_post(&self, host: &dyn ClientHost, event: &mut RenderGuiPostEvent<'_>);

pub struct RenderGuiPostEvent {
    pub draw: & 'a mut dyn DrawContext,
}
```

### `render_gui_pre`

Before the in-world HUD layer walk (NeoForge's `RenderGuiEvent.Pre`), including under F1.
Return `Flow::Cancel` to skip the walk (including layer Pre and Post), `render_gui_post`
and the HUD chat layer. Focused chat is drawn by its screen, not the layer walk.
Toasts draw after the active screen or overlay and are outside this veto. F1 hides
ordinary toasts and audio stream failure notices, but not other callback error toasts.
Fires before Options over a world. Does not fire during replay or when a
server dialog or the connection screen covers the world HUD.
Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_gui_pre(&self, host: &dyn ClientHost, event: &mut RenderGuiPreEvent) -> Flow;

pub struct RenderGuiPreEvent {
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_hand`

Before one first-person hand of this window's player is drawn
(`RenderHandEvent`, client): a hand that holds an item or a map, the
empty main hand's arm, and the empty off hand, where vanilla draws
nothing. Adjust `render`'s pose, draw in the hand with `draw`, or
cancel the default geometry; what the mods drew stays. Equip progress
includes the item's swap scale. `draw`'s pose stack starts in the
hands' view space, in blocks, +x right, +y up, -z into the screen,
under the hand sway and before vanilla's per-item transforms; both
hands share it, and `render.hand` says which one is asked. It is lit
with the light at the eyes. Add geometry with `draw.cube`, `draw.quad`,
`draw.block` (taking a resolved `BlockState`) and `draw.item`.
[`HandDrawContext::render_arm`](crate::HandDrawContext::render_arm) submits either
physical arm with the local avatar's skin, sleeve and model width, at the
current draw pose and light. The submitted geometry
joins the hand's own vertices, ahead of vanilla's: the hand's field of
view, the view bob, a shader pack's hand pass and `hand_drawn`
see it as they see vanilla's hand. Unlike NeoForge, the pose stack is
`draw`'s own: turning it moves what you draw, `render`'s pose moves
the default geometry, and player render state is not exposed.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_hand(&self, host: &dyn ClientHost, event: &mut RenderHandEvent<'_, '_>) -> Flow;

pub struct RenderHandEvent {
    pub render: & 'a mut HandRender < 'b >,
    pub draw: & 'a mut dyn HandDrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_item_in_frame`

Before a visible item frame's item or map is drawn. Cancel hides the item, not the frame.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_item_in_frame(&self, host: &dyn ClientHost, event: &mut RenderItemInFrameEvent<'_>) -> Flow;

pub struct RenderItemInFrameEvent {
    pub entity_id: u32,
    pub pos: [i32 ; 3],
    pub stack: & 'a ItemStack,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_level_stage`

Observe or draw world geometry at an active stage of a world view (NeoForge 26.3's
`RenderLevelStageEvent`). NeoForge's `RenderLevelStageEvent.AfterSky` runs once when
`LevelRenderer.addSkyPass` adds the sky pass, after the engine or classic pack's sky
work even if no geometry was visible. A classic pack's `AfterLevel` follows its world
passes, before composition and the engine hand overlay. `context` exposes
`StagePass::None` for those two stages, `StagePass::World` for standard pass stages,
and `StagePass::Oit` for `OitTranslucent` sub-passes. Client-only, noncancellable.
Side: client.

```rust
fn render_level_stage(&self, host: &dyn ClientHost, event: &mut RenderLevelStageEvent<'_>);

pub struct RenderLevelStageEvent {
    pub stage: mod_api :: RenderLevelStage,
    pub view: & 'a mod_api :: WorldRenderView < 'a >,
    pub context: & 'a mut dyn RenderLevelStageContext,
}
```

### `render_living_post`

After a living entity is drawn (NeoForge's `RenderLivingEvent.Post`): once a frame for each
mob and player in view whose `render_living_pre` wasn't canceled, after its model, its vanilla
layers and the mods' layers. `entity` is its render state, as `render_living_pre` has it;
`draw` is posed at its feet, turned with its body, and what it draws is kept. `event.model`
borrows the final [`crate::FrameModel`] the entity's layers saw, including custom pack
models and the pose under layers-only draws. It is read-only and scoped to this callback.
Use `part(name)` or the hierarchy to read a part's local `pose()` and effective `visible`
flag after animation and Pre edits. A successful replacement renderer or other draw
without a body pose supplies `None`.
The order today: before this hook its model, its vanilla layers and the mods'
layers are drawn; after it, the frame's later passes draw its name tag, its leash, and
the flames of a burning entity and its shadow, each as its own pass. This hook neither
sees nor replaces the flames and the shadow, and a canceled `render_living_pre` doesn't
stop them. A type with a mod's registered renderer (`register_entity_renderers`) has the
same later passes, the renderer in the model's place. The reference draws the leash and
the name tag before this hook: that move is the follow-up in #1285. For a player, its
`render_player_post` follows. In the ordered body pass, each entity's hooks finish
before the next entity's submission begins, including any general entity renderer at its
own level join slot.
Side: client.

```rust
fn render_living_post(&self, host: &dyn ClientHost, event: &mut RenderLivingPostEvent<'_>);

pub struct RenderLivingPostEvent {
    pub entity: & 'a MobRender < 'a >,
    pub model: Option < & 'a dyn FrameModel >,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
}
```

### `render_living_pre`

Before a living entity is drawn (NeoForge's `RenderLivingEvent.Pre`): once a frame for each
mob and player in view (one the frame culls is not asked), before its pose, model and
layers. `entity` is its render state (its id, kind, custom name, the frame's partial tick,
its body and head turns and walk cycle, `LivingEntityRenderState`). `draw` is posed at its
feet, turned with its body: +z the way it faces, +x its left, +y up, in blocks, with the
helpers block entities draw with (`cube`, `quad`, `block`, `item`, `model_part`); what it
draws is kept. Set `canceled` to skip all of the entity's drawing this frame: its model,
armour, held items and layers, the mods' layers, its name tag, leash and glowing outline,
and `render_living_post`, and the renderer a mod registered for its type
(`register_entity_renderers`), which draws in the model's place; a mod drawing a model of
its own draws it here and cancels. The flames of a burning entity and its shadow, which the
frame queues after the entity's drawing, still draw. A player's `render_player_pre` comes first and edits the
same `event.model`; a cancel here still calls `render_player_post` with `model: None`.
`event.model` lends the selected body's baked hierarchy and bind pose as a
[`crate::FrameModelEdit`]. Use `model.part("nose")` to get a villager's nose index, then
`model.hide(index)` to leave it and its descendants out of the body and layers drawn on
that model (such as a spider's eyes). Armour, held items and independent layers are
unaffected. Missing names return `None`; invalid indices return `false` without an edit.
Edits last for this draw only; `draw.keep()` does nothing here. In the ordered body pass,
this hook follows level join order, including this window's player at its own slot,
interleaved with general entity renderer submissions.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_living_pre(&self, host: &dyn ClientHost, event: &mut RenderLivingPreEvent<'_>) -> Flow;

pub struct RenderLivingPreEvent {
    pub entity: & 'a MobRender < 'a >,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
    pub model: & 'a mut dyn FrameModelEdit,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_name_tag_can_render`

Name tag visibility and optional replacement text.
Side: client.

```rust
fn render_name_tag_can_render(&self, host: &dyn ClientHost, event: &mut RenderNameTagCanRenderEvent<'_>);

pub struct RenderNameTagCanRenderEvent {
    pub entity_id: u32,
    pub kind: & 'a str,
    pub vanilla_visible: bool,
    pub visible: bool,
    pub text: & 'a mut Option < String >,
}
```

### `render_name_tag_do_render`

Before one line of an entity's name tag is drawn (NeoForge's `RenderNameTagEvent.DoRender`):
once a frame for each line of each tag the frame shows, after `render_name_tag_can_render`
decided the tag shows and what it says. Mobs, players, armour stands, item frames and
display entities ask it. The score line (`NameTagLine::Score`: the below-name score, or a
mannequin's description) comes first, then the name (`NameTagLine::Name`).

`entity_id` and `kind` name the entity; `content` is the line's plain text
(`Component.getString`), borrowed for this call. `draw` is posed as vanilla's at
`submitNameTag`: at the entity's render origin, not turned and not billboarded (+x east,
+y up, +z south, in blocks), raised one line (`9 * 1.15 * 0.025`) for the name when the
tag has a score line, even when that line was canceled. Vanilla draws the text at
`attachment` (the entity's `NAME_TAG` attachment, relative to that pose) plus 0.5 up,
facing the camera, scaled `0.025`; the camera itself is `host.camera()`.
`partial_tick` is the frame's. What `draw` draws is kept, depth tested in the entity pass.
Set `cancelled` to skip vanilla's drawing of this line alone (its text, background and
see-through copy); the other line still draws where it would have.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_name_tag_do_render(&self, host: &dyn ClientHost, event: &mut RenderNameTagDoRenderEvent<'_>) -> Flow;

pub struct RenderNameTagDoRenderEvent {
    pub entity_id: u32,
    pub kind: & 'a str,
    pub line: NameTagLine,
    pub content: & 'a str,
    pub attachment: [f64 ; 3],
    pub partial_tick: f32,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_player_post`

After a player is drawn (NeoForge's `RenderPlayerEvent.Post`): once a frame for each player
whose `render_player_pre` wasn't canceled, after its `render_living_post`, or right after its
`render_living_pre` when only that one was canceled. `player`, `who` and `draw` are as
`render_player_pre` has them, and what it draws is kept. `event.model` borrows the same
final [`crate::FrameModel`] as `render_living_post`, read-only for the callback. Its poses
and effective visibility include this draw's animation, Skin Customization and Pre edits.
It is `None` if no body pose was produced, including when only Living Pre canceled. The
player's name tag, leash, and the flames of a burning player and its shadow are each drawn
in a later pass of the same frame, as in `render_living_post`. A canceled pre hook doesn't
stop the flames or the shadow.
In the ordered body pass, this player's pair finishes at its slot in level join order,
before the next body submits, including bodies drawn by a general entity renderer.
Side: client.

```rust
fn render_player_post(&self, host: &dyn ClientHost, event: &mut RenderPlayerPostEvent<'_>);

pub struct RenderPlayerPostEvent {
    pub player: & 'a MobRender < 'a >,
    pub who: & 'a PlayerRender < 'a >,
    pub model: Option < & 'a dyn FrameModel >,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
}
```

### `render_player_pre`

Before a player is drawn (NeoForge's `RenderPlayerEvent.Pre`): once a frame for each other
player in view and for this window's player in third person (including front view) when it
holds the camera, before its `render_living_pre`. `player` is its render state, `who` its profile name and whether it is
this window's own player, and `draw` the frame `render_living_pre` gets. Set `canceled` to
skip the player's own drawing this frame, `render_living_pre`, `render_living_post` and
`render_player_post` included. Canceling only `render_living_pre` skips Living Post but
still calls Player Post with `model: None`. Either cancel leaves eligible flames and shadows
to the frame; a replacement body should not submit them again. `event.model` borrows the
selected player's hierarchy and bind pose as a [`crate::FrameModelEdit`]. Look up `model.part("head")` and call
`model.hide(index)` if it exists. That leaves the head and its children out for this draw
after Skin Customization. Living Pre sees the same draw-local edits. Armour, held items
and other independent layers, including the cape, are unaffected. In the ordered body pass,
the pair wraps this player's living hooks at its slot in level join order, interleaved with
general entity renderer submissions, for local and remote players alike.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_player_pre(&self, host: &dyn ClientHost, event: &mut RenderPlayerPreEvent<'_>) -> Flow;

pub struct RenderPlayerPreEvent {
    pub player: & 'a MobRender < 'a >,
    pub who: & 'a PlayerRender < 'a >,
    pub draw: & 'a mut dyn BlockEntityDrawContext,
    pub model: & 'a mut dyn FrameModelEdit,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_tooltip_gather_components`

`RenderTooltipEvent.GatherComponents`: the elements of `stack`'s
tooltip (`ItemStack.getTooltipLines` as `TooltipElement::Text` lines,
plus any `TooltipElement::Component(TooltipComponent)` supplied by the
built-in bundle tooltip or the item's `ItemPart::tooltip_image`), once
`item_tooltip` has run and before any wrapping, factory preparation, or
measuring. Add, change, reorder or remove elements; each element is then
prepared into a `PreparedTooltipComponent` (custom components via
factories registered in `register_client_tooltip_component_factories`)
before `render_tooltip_pre` runs. Gather wraps logical text in the item's
tooltip font when it cannot fit on either side of the cursor. Assign a positive
GUI-pixel width to `event.max_width` to further constrain wrapping (`-1` by
default). Return `Flow::Cancel` and nothing is drawn; neither
`render_tooltip_pre` nor `render_tooltip_texture` is asked.
A panicking destructor of custom data published here disables this listener
for the session without disabling other listeners.
Asked each frame the tooltip shows, never for one the stack hides. An input
conversion refusal skips Gather and preserves the unwrapped engine tooltip.
Text is used in memory without serialized component limits. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_tooltip_gather_components(&self, host: &dyn ClientHost, event: &mut RenderTooltipGatherComponentsEvent<'_>) -> Flow;

pub struct RenderTooltipGatherComponentsEvent {
    pub stack: & 'a mod_api :: ItemStack,
    pub screen_width: i32,
    pub screen_height: i32,
    pub elements: & 'a mut Vec < TooltipElement >,
    pub max_width: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_tooltip_pre`

`RenderTooltipEvent.Pre`: a tooltip whose components have been prepared and are
about to be measured, positioned and drawn. `stack` is the item the tooltip
describes, or `None` for a non-item tooltip. `components` are the read-only
prepared components (`PreparedTooltipComponent`, in display order, built-in and
custom alike) as `render_tooltip_gather_components` and component preparation
left them; measure them with a font borrowed via `draw.with_tooltip_font(font, ...)`
or inspect them with `as_text`, `as_bundle`, and `downcast_ref`. `place` holds the
anchor point in GUI pixels before `positioner` adds its offset and keeps the box on
screen; cursor anchors truncate to whole GUI pixels, and a widget positioner may
ignore the anchor. `screen` is `[screen_width, screen_height]` in GUI pixels.
`positioner` is the active `ClientTooltipPositioner` that places the
tooltip box once measured. Text lines are wrapped only where
`render_tooltip_gather_components` ran: with no Gather listener, each line arrives
whole, as vanilla passes it. A stack that can't be converted skips Gather and Pre,
and the engine's prepared tooltip is drawn as it is. `font` is
the font identifier used for measurement and drawing (`minecraft:default`, or the
item font, queried again before Pre); change it to measure and draw with a
replacement font without rewrapping the lines. A prepared component's `width` and `height` return `None` on failure,
distinct from a valid size of zero. A failed component measurement or draw
aborts the whole tooltip. `draw` is the tooltip's GUI drawing context; paint
from Pre stays visible on cancellation or failure. Return `Flow::Cancel` and the
tooltip box and components are not drawn and `render_tooltip_texture` is not asked.
Asked each frame a tooltip shows, only while a mod listens. An input conversion
refusal skips Pre and leaves the prepared tooltip intact. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn render_tooltip_pre(&self, host: &dyn ClientHost, event: &mut RenderTooltipPreEvent<'_>) -> Flow;

pub struct RenderTooltipPreEvent {
    pub stack: Option < & 'a ItemStack >,
    pub components: & 'a [mod_api :: PreparedTooltipComponent],
    pub place: & 'a mut TooltipPlace,
    pub screen: [f32 ; 2],
    pub positioner: & 'a dyn mod_api :: ClientTooltipPositioner,
    pub font: & 'a mut Identifier,
    pub draw: & 'a mut dyn DrawContext,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `render_tooltip_texture`

`RenderTooltipEvent.Texture`: the look of a tooltip box about to be drawn. Set `texture`
to a tooltip style (`<namespace>:<name>`) and the box draws as vanilla draws a
`tooltip_style`: the GUI sprites `<namespace>:tooltip/<name>_background` and
`<namespace>:tooltip/<name>_frame` from the resource packs, each nine-sliced as its
`gui.scaling` says or stretched without one. A style whose background or frame no pack
has keeps the fills, where vanilla draws the missing texture. Left `None`, the box is
Sunrise's solid fills, in `background` and the `border_top` to `border_bottom` gradient,
as ARGB. `stack` is the item the tooltip describes, `None` for a text tooltip. Asked each
frame a tooltip shows, only while a mod listens. Client-side.
Side: client.

```rust
fn render_tooltip_texture(&self, host: &dyn ClientHost, event: &mut RenderTooltipTextureEvent<'_>);

pub struct RenderTooltipTextureEvent {
    pub stack: Option < & 'a ItemStack >,
    pub texture: & 'a mut Option < Identifier >,
    pub background: u32,
    pub border_top: u32,
    pub border_bottom: u32,
}
```

### `render_view_transform`

Presentation-only view transform applied at vanilla's `GameRenderer.bobHurt` / `bobView`
stage, after hurt tilt and view bobbing and before rendering the world. It also runs when
a screen has input focus and this world render stage still runs.

`transform` starts at identity each frame. Listeners compose local
rotations, translations, and scales onto it in dependency order (for example, camera shake
scaled by [`ClientGuiOptions::screen_effect_scale`], recoil kicks, or lean tilts). Sunrise
multiplies the composed matrix directly into the view-bob matrix with no artificial angle or
offset caps. An operation returns `false` and keeps the current transform if its proposal
or any affected frame composition cannot be inverted finitely.
The camera position and angles, the audio listener, the player position and aim are unchanged.
Side: client.

```rust
fn render_view_transform(&self, host: &dyn ClientHost, event: &mut RenderViewTransformEvent<'_, '_>);

pub struct RenderViewTransformEvent {
    pub partial: f32,
    pub transform: & 'a mut mod_api :: ViewTransform < 'b >,
}
```

### `resolve_player_skin`

Select the local player's skin texture and model together, at vanilla's
`AbstractClientPlayer.getSkin` moment. Asked once per frame with a local avatar,
before the third-person body and skin layers, first-person arms and inventory
previews are extracted. Client-side, with a read-only host; it does not change
the player's profile, cape, tab-list entry or what other clients see.

`selection` starts at `None`. Listeners share it in dispatch order: leave it
unchanged, replace it, or clear it. The final answer applies only to this
frame. An absent, released or non-64×64 dynamic texture keeps both vanilla values. The game copies
the texture's pixels into the player's skin slot on the GPU each frame it is selected.
Side: client.

Every mod gets `event.selection` in order and may add, change or remove selection.

```rust
fn resolve_player_skin(&self, host: &dyn ClientHost, event: &mut ResolvePlayerSkinEvent<'_>);

pub struct ResolvePlayerSkinEvent {
    pub selection: & 'a mut Option < mod_api :: PlayerSkinOverride >,
}
```

### `screen_char_typed_post`

A typed character that neither the receiving screen nor its mounted widgets took (`ScreenEvent.CharacterTyped.Post`, vanilla's `Screen.charTyped` returning false), once per printable character that `screen_char_typed_pre` let through: `c` and `modifiers` as there. Not cancellable (matching NeoForge's `ScreenEvent.CharacterTyped.Post`, which is an unhandled post-dispatch notice). Window characters (including IME commits and text without a physical key) and the control socket's `type` fire it on the receiving screen when the matching Pre did not cancel. A held edit modifier makes a physical key a shortcut instead of text; a controller's keyboard does not synthesize this hook.
Side: client.

```rust
fn screen_char_typed_post(&self, host: &mut dyn ClientHost, event: &mut ScreenCharTypedPostEvent<'_>);

pub struct ScreenCharTypedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub c: char,
    pub modifiers: u32,
}
```

### `screen_char_typed_pre`

A character was typed at the open screen
(`ScreenEvent.CharacterTyped.Pre`, vanilla's `Screen.charTyped`):
`screen` is the screen it is, `c` the character, `modifiers` GLFW's
bits (shift 1, control 2, alt 4, super 8), and `field` a copy of the
focused text box. Set `canceled` and that one character never reaches
the focused child or text box.

`field` is `None` for custom mounted widgets, with no box focused, and
for the vanilla boxes that keep
their own validators: Options' and World Options' fields, the game
rules' and the block editor's. `cursor` and `highlight` count Unicode
scalar characters, and a character sees the box as the one before it
left it. Change `value`, `cursor` or `highlight` and the box takes the
change, cancelled or not, so cancel to replace the character yourself.
New text goes through the box's own filter and length limit, and what
follows the box (chat suggestions, a search's results, the anvil's
name) follows it. `max_length`, `multiline` and whether `field` is
`None` stay the box's: a change to them does nothing.

It fires once per printable character (even with no physical key) and once
per character of the input method's committed text, never for a control
character (Enter, Backspace, Tab, Delete, Escape, a Control letter):
those are keys, and the game reads them as keys, not as text. A key's
characters fire after the key has acted, as GLFW's char callback comes
after its key callback (`KeyboardHandler.charTyped`): `screen` is the
screen open then, so a key that closes the screen (the inventory key)
leaves none to hear its character, where vanilla's closed screen hears
nothing, and one that moves the focus types into the box it moved to.
They fire even when `screen_key_pressed_pre` cancelled the press
that carried the text, as NeoForge delivers `CharacterTyped.Pre` for a
cancelled `KeyPressed.Pre`: the characters left reach the text box
without the key's own effects. Cancelling one character drops only that
one. The control socket's `type` fires it too, but not for its `\b`
backspace. Same receiving screens as the key press, including overlays;
it also fires with no text box focused.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_char_typed_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenCharTypedPreEvent<'_>) -> Flow;

pub struct ScreenCharTypedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub c: char,
    pub modifiers: u32,
    pub field: & 'a mut Option < mod_api :: client :: widgets :: TextEdit >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_closing`

The foreground `screen` is being replaced (`ScreenEvent.Closing`), after
`screen_opening` let it. This includes a prompt or editor replaced by chat,
an outgoing chat instance even when the new one has the same ID, and
transitions between distinct vanilla Options subscreens (`options`,
`video_settings`, `sound_options`, `controls`, `key_binds`, `mouse_settings`,
`chat_options`, `accessibility_options`, `language_select`, `font_options`,
`resource_packs`, `skin_customization`, `online_options`,
`credits_and_attribution`, `hdr_calibration`).
Side: client.

```rust
fn screen_closing(&self, host: &dyn ClientHost, event: &mut ScreenClosingEvent<'_>);

pub struct ScreenClosingEvent {
    pub screen: & 'a ScreenView < 'a >,
}
```

### `screen_exclusion_areas`

The hook `native_screen_exclusion` asks: a mod adds the rectangles it
draws over `screen` (a side panel, a button column) to `areas`, in GUI
pixels, `[x, y, width, height]`. NeoForge has no counterpart in the
game; recipe viewers ask for it through their own API
(`EmiExclusionArea`, JEI's `IGuiContainerHandler.getGuiExtraAreas`).
Client-side.
Side: client.

Every mod gets `event.areas` in order and may add, change or remove areas.

```rust
fn screen_exclusion_areas(&self, host: &dyn ClientHost, event: &mut ScreenExclusionAreasEvent<'_>);

pub struct ScreenExclusionAreasEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub areas: & 'a mut Vec < [f32 ; 4] >,
}
```

### `screen_files_dropped`

Files were dropped on the window while a screen is open (vanilla's
`Screen.onFilesDrop`, called by `MouseHandler.onDrop` with the whole drop as one
list). NeoForge's `ScreenEvent` has no event for it, so this hook has no NeoForge
name.
`paths` are the dropped files as the operating system gave them, in the order it
gave them: a path that is not valid UTF-8 is passed through unchanged, so compare
and open paths as `Path`, not as text. The game reads no file; the mod reads the
ones it wants. `screen` is the screen that is open when the drop ends, a vanilla
screen or a mod's (`screen.mod_screen` is its mod).
Observe only: the hook cannot cancel or mark the drop handled, and the game's own
handling (the resource-pack screens take a dropped pack) always runs. A drop that
arrives with no screen open, or with no listener, fires nothing. Client only: no
packet is sent.
Side: client.

```rust
fn screen_files_dropped(&self, host: &dyn ClientHost, event: &mut ScreenFilesDroppedEvent<'_>);

pub struct ScreenFilesDroppedEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub paths: & 'a [std :: path :: PathBuf],
}
```

### `screen_init_post`

A screen initialized or rebuilt its children (`ScreenEvent.Init.Post`, vanilla's
`Screen.init` / `Screen.rebuildWidgets`), after `screen_init_pre`. Use `event.widgets` to
inspect, mutate, hide, disable, move, remove, or mount buttons, text fields, and custom
widgets on every engine-drawn and mod screen. A layout-only `repositionElements` resize
clears bounds overrides on the screen's own widgets while keeping other overrides and
mounted widgets and does not fire this hook; other resizes and sub-page switches rebuild
and fire `screen_init_pre` then `screen_init_post`. A new chat instance initializes once
even when it replaces one with the same ID and rectangle. A vetoed opening does not
initialize a screen. A panicking listener publishes no edits. Vanilla Options subscreens
report their own `ScreenView.id` (`video_settings`, `sound_options`, `controls`, etc.).
Side: client.

```rust
fn screen_init_post(&self, host: &dyn ClientHost, event: &mut ScreenInitPostEvent<'_>);

pub struct ScreenInitPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub widgets: & 'a mut dyn ScreenWidgets,
}
```

### `screen_init_pre`

Before a screen builds its default widgets (`ScreenEvent.Init.Pre`, vanilla's
`Screen.init` / `Screen.rebuildWidgets`). Use `event.widgets` to mount widgets before the
screen's own controls or remove widgets added by earlier `screen_init_pre` listeners.
Cancelling suppresses the screen's own widgets only; the background, slots and pages still
draw. `screen_init_post` still fires afterward with any widgets added here. A panicking
listener publishes no edits and leaves cancellation unchanged. Vanilla Options subscreens
report their own `ScreenView.id` (`video_settings`, `sound_options`, `controls`, etc.).
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_init_pre(&self, host: &dyn ClientHost, event: &mut ScreenInitPreEvent<'_>) -> Flow;

pub struct ScreenInitPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub widgets: & 'a mut dyn ScreenWidgets,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_key_pressed_post`

A key press that neither the receiving screen nor its mounted widgets took
(`ScreenEvent.KeyPressed.Post`, vanilla's `Screen.keyPressed` returning false):
`key`, `repeat` and `modifiers` as in `screen_key_pressed_pre`. If the mod
browser's search editor declines, the container still handles raw bindings
(including rebound inventory close and sort) before this hook can fire.
Slot swap, pick and drop can act before an unhandled result; a translated
mapping reached after Post cannot sort the container. Set `canceled` to
keep the game's own key handling (bindings, hotbar and toggles) from seeing it.
A key that has no vanilla name fires nothing. Fires for window key presses
and the control socket's `key ... down`, `key ... repeat`, and the press
phase of `key ... tap`, on the receiving screen and only when the matching
Pre did not cancel it. A controller does not synthesize this hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_key_pressed_post(&self, host: &mut dyn ClientHost, event: &mut ScreenKeyPressedPostEvent<'_>) -> Flow;

pub struct ScreenKeyPressedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub key: & 'a str,
    pub repeat: bool,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_key_pressed_pre`

A key went down over the open screen (`ScreenEvent.KeyPressed.Pre`,
vanilla's `Screen.keyPressed`): `screen` is the screen it is, `key`
vanilla's name for the key (`key.keyboard.e`) — a key with no name
fires nothing — `repeat` whether it is
the keyboard's auto-repeat of a held press (Sunrise's extra; NeoForge
folds repeats into the event), and `modifiers` GLFW's bits (shift 1,
control 2, alt 4, super 8). Set `canceled` and the press goes no
further: no focus move, no Escape-close, no inventory or hotbar key, no
typing by the key itself.

Fires for named window keys (including repeats) and the control socket's
`key ... down`, `key ... repeat`, and the press phase of `key ... tap`,
after window shortcuts such as fullscreen, screenshot and debug keys.
The receiving screen can be a title screen or a dialog, confirmation
prompt, book, lectern or sign editor in front of another screen. It does
not fire with no screen, on the connection or world-loading screen
itself, or during a closing save. A canceled press does not cancel its
release or its separate characters: see `screen_key_released_pre` and
`screen_char_typed_pre`.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_key_pressed_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenKeyPressedPreEvent<'_>) -> Flow;

pub struct ScreenKeyPressedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub key: & 'a str,
    pub repeat: bool,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_key_released_post`

A key release that neither the receiving screen nor its mounted widgets took (`ScreenEvent.KeyReleased.Post`, vanilla's `Screen.keyReleased` returning false): `key` and `modifiers` as in `screen_key_released_pre`. Set `canceled` and the release counts as handled: the game's own key handling never sees it, so a held mapping stays down; cancel a release only when you cancelled the press it ends. Fires for window key releases and the control socket's `key ... up` and release phase of `key ... tap`, on the receiving screen and only when the matching Pre did not cancel it. A controller does not synthesize this hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_key_released_post(&self, host: &mut dyn ClientHost, event: &mut ScreenKeyReleasedPostEvent<'_>) -> Flow;

pub struct ScreenKeyReleasedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub key: & 'a str,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_key_released_pre`

Before the currently open screen handles a named key's release.
Window releases, control-socket `key ... up`, and the release phase of `key ... tap`
reach the current receiving screen, even if it did not see the press. Cancel skips
the screen handler and Post. A cancelled window Pre still releases the device key and
applies mapped keyboard release cleanup. A cancelled socket Pre skips the ordinary
control-key release; a held mapping can stay down. Cancelling an unhandled release in
Post instead skips normal mapped release on either route, after the screen has declined.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_key_released_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenKeyReleasedPreEvent<'_>) -> Flow;

pub struct ScreenKeyReleasedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub key: & 'a str,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_mouse_button_pressed_post`

A mouse press after the receiving screen handled or declined it
(`ScreenEvent.MouseButtonPressed.Post`). The matching Pre must not have cancelled.
`screen`, `button`, `modifiers` and `double_click` are the press Pre values, even if
the press closed or replaced that screen. Every listener sees `was_click_handled`,
the receiving handler's original answer. A hit on the first child counts as handled
even when that child declines and does not take focus.

Listeners share `result`: `TriState::Default` keeps that answer, `TriState::True` forces
handled and `TriState::False` forces unhandled. The final answer controls double-click
history and whether the press can reach gameplay mappings if no screen remains open.
Side: client.

Every mod gets `event.result` in order and may add, change or remove result.

```rust
fn screen_mouse_button_pressed_post(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseButtonPressedPostEvent<'_>);

pub struct ScreenMouseButtonPressedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub modifiers: u32,
    pub double_click: bool,
    pub was_click_handled: bool,
    pub result: & 'a mut TriState,
}
```

### `screen_mouse_button_pressed_pre`

A press about to go to `Screen.mouseClicked` (`ScreenEvent.MouseButtonPressed.Pre`).
`screen` is the receiving screen and `screen.mouse` is the pointer position.
`button` is the GLFW index (0 left, 1 right, 2 middle, 3 back, 4 forward; beyond those,
the platform's own number). `modifiers` are GLFW bits (shift 1, control 2, alt 4, super 8).
The receiver and press Post get the same `double_click`: true for a real press when
the last handled real press was of this button on this screen instance less than 250 ms
ago. Cancel to skip the screen handler, Post and gameplay mappings; a cancelled real
press still counts as handled for double-click detection.

Fires before the receiving screen acts, including the title's screens and
a dialog, confirmation prompt, book, lectern or sign editor in front of
another screen. It does not fire with no screen, on the connection or
world-loading screen itself, or during a closing save. Only window mouse
input (including a control-socket click sent through the window), not a
gamepad's or keyboard focus's synthesized click.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_mouse_button_pressed_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseButtonPressedPreEvent<'_>) -> Flow;

pub struct ScreenMouseButtonPressedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub modifiers: u32,
    pub double_click: bool,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_mouse_button_released_post`

A mouse release after the receiving screen handled or declined it
(`ScreenEvent.MouseButtonReleased.Post`). The matching Pre must not have cancelled.
`screen`, `button` and `modifiers` come from the release's Pre, not the earlier press
or a screen the release opened. Every listener sees `was_release_handled`, the original
answer from the receiving handler. Completing quick-craft is not itself a handled
release: the child still answers. An early swallowed container release is handled.

Listeners share `result`: `TriState::Default` keeps that answer, `TriState::True` forces
handled and `TriState::False` forces unhandled. An unhandled release can reach gameplay
mappings if no screen remains open.
Side: client.

Every mod gets `event.result` in order and may add, change or remove result.

```rust
fn screen_mouse_button_released_post(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseButtonReleasedPostEvent<'_>);

pub struct ScreenMouseButtonReleasedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub modifiers: u32,
    pub was_release_handled: bool,
    pub result: & 'a mut TriState,
}
```

### `screen_mouse_button_released_pre`

A mouse button went up over the open screen
(`ScreenEvent.MouseButtonReleased.Pre`, vanilla's
`Screen.mouseReleased`), with the same `screen`, `button` and
`modifiers` as `screen_mouse_button_pressed_pre` and fired at
the same point. Set `canceled` and the release goes no further: a
pressed slot keeps what it took and no drag, slider or scrollbar lets
go.

Cancel a release only when the press it ends was cancelled too: a
release the screen took ends the drag or the scroll it began, as it
does in vanilla, and no guard here un-cancels it. Same screens as the
press; a press that opened another screen ends on that one.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_mouse_button_released_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseButtonReleasedPreEvent<'_>) -> Flow;

pub struct ScreenMouseButtonReleasedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_mouse_dragged_post`

A held-button pointer movement that the receiving screen (and its mounted widgets) did not handle (`ScreenEvent.MouseDragged.Post`, vanilla's `Screen.mouseDragged` returning false): `button`, `delta` (GUI pixels, `screen.mouse` the new position) and `modifiers` as in `screen_mouse_dragged_pre`. Not cancellable. Fires on the receiving screen only when unhandled and when the matching Pre did not cancel it, on the window only, for real mouse input and not a pad's or keyboard focus's.
Side: client.

```rust
fn screen_mouse_dragged_post(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseDraggedPostEvent<'_>);

pub struct ScreenMouseDraggedPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub delta: [f32 ; 2],
    pub modifiers: u32,
}
```

### `screen_mouse_dragged_pre`

Before a real held-button movement reaches screen drag handlers.
`screen.mouse` is the current GUI position; `delta` is its GUI-space movement.
Cancel keeps the new cursor position but skips all screen drag handlers.
Same receiving screens as `screen_mouse_button_pressed_pre`, including
dialogs, confirmation prompts, books, lecterns and sign editors.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_mouse_dragged_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseDraggedPreEvent<'_>) -> Flow;

pub struct ScreenMouseDraggedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub button: i32,
    pub delta: [f32 ; 2],
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_mouse_moved_pre`

The pointer moved over the open screen (vanilla's `Screen.mouseMoved`, called by
`MouseHandler.handleAccumulatedMovement` for every movement, whether or not a
button is held, and before `Screen.mouseDragged`). NeoForge's `ScreenEvent` has no
event for it, so this hook has no NeoForge name.
`screen.mouse` is the new GUI position and `delta` its movement in GUI pixels, as
`screen_mouse_dragged_pre` gives them. It fires first: with a button held,
`screen_mouse_dragged_pre` follows for the same move.
Cancel keeps the new cursor position and skips the rest of this move: the drag hook
and the screen's drag handlers do not run (Sunrise's screens do no other work per
move; hover is read from the cursor when the screen draws).
Same receiving screens as `screen_mouse_dragged_pre`, including dialogs,
confirmation prompts, books, lecterns and sign editors. A move with no change in
position, a controller's or the keyboard focus's pointer, and a screen that holds
the pointer grab (`ScreensClientHost::set_pointer_grab`: its motion is `screen_pointer_motion`)
fire nothing. With no listener nothing is built.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_mouse_moved_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseMovedPreEvent<'_>) -> Flow;

pub struct ScreenMouseMovedPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub delta: [f32 ; 2],
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_mouse_scrolled_post`

A mouse wheel scroll that the receiving screen (and its mounted widgets) did not handle (`ScreenEvent.MouseScrolled.Post`, vanilla's `Screen.mouseScrolled` returning false): `scroll` and `modifiers` as in `screen_mouse_scrolled_pre`. Not cancellable. Fires on the receiving screen only when unhandled and when the matching Pre did not cancel it, on the window only, for real mouse input and not a pad's or keyboard focus's.
Side: client.

```rust
fn screen_mouse_scrolled_post(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseScrolledPostEvent<'_>);

pub struct ScreenMouseScrolledPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub scroll: [f64 ; 2],
    pub modifiers: u32,
}
```

### `screen_mouse_scrolled_pre`

The wheel turned over the open screen (`ScreenEvent.MouseScrolled.Pre`,
vanilla's `Screen.mouseScrolled`): `screen` is the screen it is,
`screen.mouse` where the pointer is (so there is no position of its
own), `scroll` the wheel's movement in x and y as the game's own scroll
handler scales it (a line times the wheel sensitivity: with Discrete
Scrolling on, a notch is ±1, its sign only; a touchpad's pixels are
divided by 30), and
`modifiers` GLFW's bits (shift 1, control 2, alt 4, super 8). Set
`canceled` and nothing the screen would scroll moves: not the bundle
under the pointer, nor a list, slider, scrollbar or map. Nothing else
reads the wheel while a screen of the game's is open, so no hotbar slot
changes either.

Fires before the receiving screen scrolls, including the title's screens
and a dialog, confirmation prompt, book, lectern or sign editor in front
of another screen. With no screen, on the connection or world-loading
screen itself, or during a closing save, it does not fire. A window wheel
event (including the control socket's `scroll-at`) fires it; a gamepad or
keyboard focus move does not.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_mouse_scrolled_pre(&self, host: &mut dyn ClientHost, event: &mut ScreenMouseScrolledPreEvent<'_>) -> Flow;

pub struct ScreenMouseScrolledPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub scroll: [f64 ; 2],
    pub modifiers: u32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_opening`

`Gui.setScreen` is about to replace the `current` screen with `new`
(`ScreenEvent.Opening`; the screen `playing` is none: vanilla's null).
Answer `ScreenOpening::Cancel` to keep the current one,
`ScreenOpening::ModScreen` to open a mod's own screen instead, or
`ScreenOpening::Vanilla` to open another vanilla screen instead.
A new chat screen instance can replace another chat screen; `current`
is the foreground screen, including a prompt or editor it will replace.
The waiting screen and a warning's live return dialog can replace a
receiver with the same `dialog` id. `Cancel` keeps its mounted widgets
and focus, without emitting Closing or the replacement's Init.Post.
A server's container close that leaves no screen fires no Opening and
can't be cancelled; `screen_closing` still gets the screen it closes.
One that opens the title or the death screen fires Opening for it.
Vanilla Options subscreens announce distinct `ScreenView.id` values
(`options`, `video_settings`, `sound_options`, `controls`, `key_binds`,
`mouse_settings`, `chat_options`, `accessibility_options`, `language_select`,
`font_options`, `resource_packs`, `skin_customization`, `online_options`,
`credits_and_attribution`, `hdr_calibration`) through this same transition path.
Side: client.

Return `Some` to set `outcome`; the first mod returning `Some` wins.

```rust
fn screen_opening(&self, host: &dyn ClientHost, event: &mut ScreenOpeningEvent<'_>) -> Option<ScreenOpening>;

pub struct ScreenOpeningEvent {
    pub current: & 'a ScreenView < 'a >,
    pub new: & 'a ScreenView < 'a >,
}
```

### `screen_pointer_motion`

Raw pointer motion while a mod screen holds the pointer grab
(`ScreensClientHost::set_pointer_grab`): `delta` is the device's relative movement
(winit's `DeviceEvent::MouseMotion`), in the device's own units, not GUI pixels. It
is not scaled by the mouse sensitivity option, since a screen is not the camera;
the in-world camera and `calculate_player_turn` are untouched. `screen` is the
grabbing screen (`screen.mod_screen` is its mod); its `mouse` stays where the grab
put the cursor. A different moment from `screen_mouse_moved_pre`, which reports the
cursor's movement in GUI pixels and does not fire while the grab holds.
Fires only while that screen holds the grab, for the real pointer: a controller
sends no motion, and a zero delta is not reported. Not cancellable.
Side: client.

```rust
fn screen_pointer_motion(&self, host: &dyn ClientHost, event: &mut ScreenPointerMotionEvent<'_>);

pub struct ScreenPointerMotionEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub delta: [f64 ; 2],
}
```

### `screen_preedit_post`

After a screen's preedit handler (`ScreenEvent.Preedit.Post`) and only
when no text field took the composition (the handler returned false:
vanilla's focused field takes it, so this is a preedit no field
wanted) and `screen_preedit_pre` did not cancel. Reports the receiver
captured at Pre. A built-in mounted `TextField` can consume preedit; a
custom `ScreenWidget` does not. Same arguments as Pre.
Side: client.

```rust
fn screen_preedit_post(&self, host: &dyn ClientHost, event: &mut ScreenPreeditPostEvent<'_>);

pub struct ScreenPreeditPostEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub full_text: & 'a str,
    pub caret_position: usize,
    pub blocks: & 'a [String],
    pub focused_block: usize,
}
```

### `screen_preedit_pre`

Before a screen's preedit handler (`ScreenEvent.Preedit.Pre`, vanilla's
`GuiEventListener.preeditUpdated`): the input method is composing
`full_text` (empty when the composition ended), with the caret at
byte `caret_position`, split into `blocks` of which `focused_block` is
the one being converted. Set `canceled` and no text field sees it, and
`screen_preedit_post` does not fire. Fires on the window while a
screen is open, even when no text field is focused.
Side: client.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn screen_preedit_pre(&self, host: &dyn ClientHost, event: &mut ScreenPreeditPreEvent<'_>) -> Flow;

pub struct ScreenPreeditPreEvent {
    pub screen: & 'a ScreenView < 'a >,
    pub full_text: & 'a str,
    pub caret_position: usize,
    pub blocks: & 'a [String],
    pub focused_block: usize,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `screen_render_background`

The open screen is about to draw its contents (`ScreenEvent.Render.Background`, after vanilla's `renderBackground` and before `render`): draw here for what must sit under the screen's widgets, items and tooltips. Not cancellable. The screen has drawn its background panel; its widgets, slots and items draw over this hook. Screens without a panel, such as the title and chat, fire it before their contents. It does not fire when `screen_render_pre` cancelled. Fires once a frame on the window, for the screens `screen_render_post` covers: a screen of the game's, the title's own screens, Win and Options. Not while playing with no screen, nor for a server dialog, the server pack, link and code-of-conduct prompts, a book or a sign editor drawn over gameplay. Draw with `native_fill`, `native_sprite` and `native_text`; `screen.rect` is the screen's container panel (or the whole window). Receives `&dyn ClientHost` while drawing reads the widget override table: change widgets from a tick, input or widget callback; the effect shows on the next frame.
Side: client.

```rust
fn screen_render_background(&self, host: &dyn ClientHost, event: &mut ScreenRenderBackgroundEvent<'_>);

pub struct ScreenRenderBackgroundEvent {
    pub draw: & 'a mut dyn DrawContext,
    pub screen: & 'a ScreenView < 'a >,
}
```
