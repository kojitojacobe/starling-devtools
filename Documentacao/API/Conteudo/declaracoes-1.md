# Conteúdo por dados: declarações (parte 1)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Formato dos arquivos `data/<id>/sunrise/<tipo>/<nome>.json` (block, item, creative_tab, mob_effect, menu, fluid...): as structs que o jogo usa para ler cada um. Campo da struct = chave do JSON (salvo `#[serde(rename...)]`); `Option`/`#[serde(default)]` = opcional; `deny_unknown_fields` = chave desconhecida recusa o arquivo. Regras e exemplos: `Conteudo/README.md`.

Fonte: `crates/sunrise-mod-package/src/content.rs`

What a declared block changes from its template; unset keeps the
template's value.

```rust
#[serde(deny_unknown_fields)]
pub struct BlockProperties {
    /// Destroy time in seconds of hand mining (-1: unbreakable).
    pub hardness: Option<f32>,
    pub explosion_resistance: Option<f32>,
    /// Light emitted, 0 to 15.
    pub light: Option<u8>,
    /// `true`: the block's parts answer `light_emission`, the light a cell emits by where it is
    /// (`IBlockExtension.hasDynamicLightEmission`); `light` is a cell's without an answer.
    pub dynamic_light: Option<bool>,
    pub requires_tool: Option<bool>,
    pub friction: Option<f32>,
    /// A `MapColor` id, 0 to 61.
    pub map_color: Option<u8>,
    /// A vanilla block whose sounds this block uses.
    pub sounds: Option<String>,
    /// Which states tick randomly, whatever the template does (`isRandomlyTicking`).
    pub random_ticks: Option<RandomTicks>,
    /// How the block is drawn, whatever the template does (`BlockBehaviour.getRenderShape`).
    pub render_shape: Option<RenderShape>,
    /// Vanilla's piston push reaction, or the template's when unset.
    #[serde(default, deserialize_with = "deserialize_push_reaction")]
    pub push_reaction: Option<PushReaction>,
    /// `false`: the block occludes nothing, so its neighbours' faces are drawn and light passes
    /// it (`BlockBehaviour.Properties.noOcclusion`); `true`: occludes whatever the template
    /// does, using the declared outline or the template's published occlusion shape. Unset
    /// inherits the template.
    pub occludes: Option<bool>,
    /// `false`: the breaking crack (`destroy_stage_0..9`) is not drawn on the block, as for a
    /// block broken by use; unset or `true`, it is drawn. Only the overlay: the break and the
    /// destroy-progress packets are vanilla's.
    pub destroy_overlay: Option<bool>,
    /// Per-column model offset and translation of declared outline, collision and interaction shapes.
    /// Block-entity published shapes remain as published. Unset inherits the template.
    #[serde(default, deserialize_with = "deserialize_offset")]
    pub offset: Option<OffsetType>,
    /// Maximum horizontal displacement, 0 to 0.25 (default 0.25 for an explicit offset mode).
    #[serde(default, deserialize_with = "deserialize_horizontal_offset")]
    pub max_horizontal_offset: Option<f32>,
    /// Maximum downward displacement, 0 to 0.2 (default 0.2 for XYZ; XZ has no vertical offset).
    #[serde(default, deserialize_with = "deserialize_vertical_offset")]
    pub max_vertical_offset: Option<f32>,
    /// Vanilla's note-block instrument constant; unset inherits the template.
    #[serde(default, deserialize_with = "deserialize_instrument")]
    pub instrument: Option<mod_vocab::NoteInstrument>,
    /// Lava ignition flag. The per-position `ignited_by_lava` hook still answers first.
    #[serde(default, deserialize_with = "deserialize_ignited_by_lava")]
    pub ignited_by_lava: Option<bool>,
    /// Whether placement and features may replace this block; the held-own-item rule still applies.
    #[serde(default, deserialize_with = "deserialize_replaceable")]
    pub replaceable: Option<bool>,
    /// Data rules replacing vanilla `BlockBehaviour.skipRendering` for this block.
    /// `None` inherits the template's render rule; `Some(vec![])` disables it.
    #[serde(default, deserialize_with = "face_rules::deserialize_skip_rendering")]
    pub skip_rendering: Option<Vec<mod_vocab::FaceRule>>,
    /// Data rules implementing NeoForge `IBlockExtension.hidesNeighborFace`.
    #[serde(
        default,
        deserialize_with = "face_rules::deserialize_hides_neighbor_face"
    )]
    pub hides_neighbor_face: Vec<mod_vocab::FaceRule>,
    /// NeoForge `IBlockExtension.supportsExternalFaceHiding` (default `true`).
    #[serde(
        default,
        deserialize_with = "face_rules::deserialize_supports_external_face_hiding"
    )]
    pub supports_external_face_hiding: Option<bool>,
    /// Which mobs may spawn on the block (`BlockBehaviour.Properties.isValidSpawn`); unset keeps
    /// the template block's rule. Set on every state of the block, from the block alone: a
    /// `dynamic_light` block's cell light and an outline declared over the template's do not
    /// reach it (see [`SpawnRule::Default`]).
    pub spawn_rule: Option<SpawnRule>,
    /// Opt into `VegetationBlock` survival independently of the template.
    #[serde(default)]
    pub vegetation: bool,
}
```

A block's mob spawn rule (`BlockBehaviour.Properties.isValidSpawn`), the answer of
`BlockState.isValidSpawn` for every entity type; a polar bear follows the rule like any other mob.

```rust
#[serde(rename_all = "snake_case")]
pub enum SpawnRule {
    /// Vanilla's default: the top face is sturdy and the block's light emission is below 14. The
    /// top face is the template's, and the emission is the declared `light` (or `state_light`),
    /// else the template's: a `dynamic_light` block is judged by that static light, since the
    /// spawn tables hold one answer per state.
    Default,
    /// Every mob spawns on the block (`Blocks::always`).
    Always,
    /// No mob spawns on the block (`Blocks::never`).
    Never,
    /// Only ocelots and parrots spawn on the block (`Blocks::ocelotOrParrot`).
    OcelotOrParrot,
}
```

Vanilla's per-column offset mode (`BlockBehaviour.OffsetType`).

```rust
#[serde(rename_all = "UPPERCASE")]
pub enum OffsetType {
    None,
    Xz,
    Xyz,
}
```

Vanilla's `PushReaction`, by its constant's name.

```rust
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum PushReaction {
    PushPull,
    Push,
    Popped,
    Immoveable,
    IgnoreEntity,
}
```

Vanilla's `RenderShape`, by its constant's name: `MODEL` puts the block model in the chunk
mesh, `ENTITYBLOCK_ANIMATED` leaves it out for a block whose parts are drawn every frame
(its block entity's drawing), and `INVISIBLE` draws nothing.

```rust
#[serde(rename_all = "SCREAMING_SNAKE_CASE")]
pub enum RenderShape {
    Model,
    EntityblockAnimated,
    Invisible,
}
```

Which of a block's states get random ticks (`BlockBehaviour.isRandomlyTicking(state)`), so a
crop, sapling or soil on a template that doesn't tick still grows. The sections' random tick
counts follow it, and `native_random_tick` fires for the states it picks.

```rust
#[serde(untagged)]
pub enum RandomTicks {
    /// Every state (`true`), or none (`false`, for a template that ticks).
    All(bool),
    /// The states whose own state property `property` is one of `values`.
    States {
        property: String,
        values: Vec<String>,
    },
}
```

Values selected by one property or an ordered tuple of state properties.

```rust
#[serde(deny_unknown_fields)]
pub struct StateValues<T> {
    #[serde(default)]
    pub property: String,
    #[serde(default)]
    pub properties: Vec<String>,
    #[serde(default)]
    pub values: BTreeMap<String, T>,
    pub default: Option<T>,
}
```

Block-local boxes selected by an ordered tuple of state properties.

```rust
pub struct BlockShapes(pub StateValues<Vec<[f64; 6]>>);
```

The querying entity class, captured by the real caller. Empty and position-only
queries have no entity and always use the ordinary shape tables.

```rust
#[serde(rename_all = "lowercase")]
pub enum ShapeEntityKind {
    Item,
    Player,
    Living,
    Other,
}
```

A vanilla block's context-dependent collision a block takes (`context_collision`), whatever
its template.

```rust
#[serde(rename_all = "lowercase")]
pub enum ContextCollision {
    /// Scaffolding's (`ScaffoldingBlock.getCollisionShape`): solid on top unless the entity is
    /// descending, open below, and the bottom row's floor. Its states need scaffolding's
    /// `distance` (0 to 7) and `bottom` properties, from the template or declared.
    Scaffolding,
}
```

A state property a block declares on its own, beside its template's.
A block's states become the template's states times these values, so a
pipe can have a connection per side without a template that has one.

```rust
#[serde(tag = "type", rename_all = "lowercase")]
pub enum StateProperty {
    /// `false` and `true`, in vanilla's spelling.
    Boolean,
    /// A list of values, in the order the state space is built in.
    Enum { values: Vec<String> },
}
```

One entry of a block's suspicious stew effect list, in the item component's JSON form.

```rust
pub struct StewEffect {
    pub id: String,
    /// Duration in ticks. Omitted or invalid durations use 160.
    #[serde(
        default = "stew_duration",
        deserialize_with = "deserialize_stew_duration"
    )]
    pub duration: i32,
}
```

A fence gate's sound event at every site, or only the named sites.
Missing sites keep the template wood's sounds.

```rust
#[serde(untagged, deny_unknown_fields)]
pub enum GateSound {
    All(String),
    Sites {
        #[serde(rename = "use")]
        on_use: Option<String>,
        #[serde(rename = "explosion")]
        on_explosion: Option<String>,
        #[serde(rename = "redstone")]
        on_redstone: Option<String>,
    },
}
```

A block the mod adds: a vanilla template's behaviour, states and shapes
under a new id, with `properties` applied. A mod's code declares one as a
`mod_api::Block` (`native_blocks`), whose `item` is true as a file's is.
Here `..Default::default()` leaves the rest as a file leaves it out, except
`item`, false: the engine's own blocks, such as a fluid's, have none.

```rust
pub struct Block {
    /// `<mod id>:<path>`.
    pub id: String,
    /// The vanilla block it copies, `minecraft:<path>`.
    pub template: String,
    pub properties: BlockProperties,
    pub shapes: Option<BlockShapes>,
    pub collision_shapes: Option<BlockShapes>,
    /// Independent overrides for actual entity queries; omitted kinds use the defaults.
    pub outline_context_shapes: BTreeMap<ShapeEntityKind, BlockShapes>,
    pub collision_context_shapes: BTreeMap<ShapeEntityKind, BlockShapes>,
    /// Ray-face override; does not replace the outline hit point or create a hit.
    pub interaction_shapes: Option<BlockShapes>,
    /// The block's block entity publishes its outline and collision shapes, which replace the
    /// declared ones until cleared. Needs a block entity type that owns the block.
    pub shapes_from_block_entity: bool,
    /// A vanilla block's context collision it takes, over its shapes for entities that have
    /// no `collision_context_shapes` of their own.
    pub context_collision: Option<ContextCollision>,
    /// Per-state emission; takes precedence over `properties.light`.
    pub state_light: Option<StateLight>,
    /// State properties of its own, which its template does not have.
    pub state_properties: BTreeMap<String, StateProperty>,
    /// State properties overlaid on the template default.
    pub default_state: BTreeMap<String, String>,
    /// Also add a block item with the same id.
    pub item: bool,
    /// The block item is named by its own key, `item.<namespace>.<path>`, not the block's
    /// `block.<namespace>.<path>`: a mod whose `Item.Properties` do not call
    /// `useBlockDescriptionPrefix`. False, the block's key, as vanilla's `Items.registerBlock`.
    pub own_item_name: bool,
    /// A fence gate's opening sounds (`WoodType.fenceGateOpen`). `All` replaces
    /// every site; `Sites` keeps the template wood's sound for each missing site.
    /// Needs a `*_fence_gate` template.
    pub open_sound: Option<GateSound>,
    /// A fence gate's closing sounds (`WoodType.fenceGateClose`), with the same
    /// per-site fallback as `open_sound`.
    pub close_sound: Option<GateSound>,
    /// The item this block is, for pick-block and `Block.asItem`, when
    /// it is not a block item of its own: an item of this mod or a vanilla
    /// one, checked to exist when the content loads. Needs `item` false.
    pub block_item: Option<String>,
    /// The item pick-block takes from this block (`getCloneItemStack`), when it is not
    /// the block's item: a mature crop picks its seed. An item of this mod or a vanilla
    /// one, checked to exist when the content loads. Absent is the block's item.
    pub pick_item: Option<String>,
    /// Its item's component patch, as an [`Item`]'s.
    pub components: BTreeMap<String, serde_json::Value>,
    /// Ordered effects supplied by this block, independent of its item's components.
    pub suspicious_stew_effects: Option<Vec<StewEffect>>,
    /// A connecting block (template `minecraft:chorus_plant`, a `PipeBlock`
    /// without the chorus plant's rules): the block tag, without `#`, whose
    /// blocks it joins besides itself (a cable's machines).
    pub connects_to: Option<String>,
    /// A connecting block's width in pixels (2 to 14): its shapes, the
    /// chorus plant's (10) when unset.
    pub thickness: Option<f32>,
    /// A sign's `WoodType` (template a vanilla sign), which names its editor's
    /// background: `<namespace>:<path>` a mod's texture, a bare name vanilla's.
    /// The template's when unset.
    pub wood_type: Option<String>,
    /// The block a standing or ceiling sign's item places on a wall
    /// (`StandingAndWallBlockItem.wallBlock`): one of this mod's blocks, whose
    /// template is the matching wall sign and which has no item. The
    /// template's when unset.
    pub wall_block: Option<String>,
    /// A sign's new text colour (`SignBlockEntity.createDefaultSignText`): a `DyeColor` name,
    /// black when unset. Applies to a sign when it is placed, front and back.
    pub sign_text_color: Option<String>,
    /// Whether a new sign's text glows, false when unset.
    pub sign_text_glow: Option<bool>,
    /// The block farmland turns into; the template's base when unset.
    pub base_block: Option<String>,
}
```

A fluid's `FluidType` numbers, which mods read for one another's fluids: NeoForge's
`FluidType.getTemperature`, `getDensity`, `getViscosity` and `getLightLevel`. Each defaults
to `FluidType.Properties`' own, which are water's.

```rust
pub struct FluidMeasures {
    /// How hot it is, room temperature in kelvin by default: 300.
    pub temperature: i32,
    /// How dense it is, water's kg/m³ by default: 1000. Below 0 is lighter than air.
    pub density: i32,
    /// How thick it is, 0 or more, water's by default: 1000.
    pub viscosity: i32,
    /// The light it gives, 0 to 15, water's by default: 0.
    pub light_level: u8,
}
```

What makes a fluid exist in the world: a block holding it, as `minecraft:water`'s does, and
how it flows. Each value defaults to water's, in `data/<id>/sunrise/fluid/` as in code
(`Registrar::declare_world_fluid`).

```rust
#[serde(default, deny_unknown_fields)]
pub struct WorldFluid {
    /// Game ticks between two flow steps (`Fluid.getTickDelay`).
    pub tick_delay: i32,
    /// What it loses per block it flows (`FlowingFluid.getDropOff`), 0 or more.
    pub drop_off: i32,
    /// How far it looks for a way down (`FlowingFluid.getSlopeFindDistance`).
    pub slope_find_distance: i32,
    /// Whether two sources make a third (`FlowingFluid.canConvertToSource`). Off by default:
    /// water's comes from a game rule, which a mod's fluid does not read.
    pub source_conversion: bool,
    /// Whether the game registers its filled bucket, a water bucket under the id the look's
    /// `bucket_item` names, `<id>_bucket` when it names none.
    pub bucket: bool,
    /// The registry name of its flowing form, in the fluid's namespace;
    /// `<namespace>:flowing_<path>` when unset.
    pub flowing: Option<String>,
    /// The registry name of its liquid block (`LiquidBlock`, NeoForge's
    /// `BaseFlowingFluid.Properties.block`), in the fluid's namespace; the fluid's own id when
    /// unset.
    pub block: Option<String>,
}
```

How a fluid the mod names looks on the client (`data/<id>/sunrise/fluid/`), as
NeoForge's `IClientFluidTypeExtensions`: `getStillTexture` and `getTintColor`, and its
[`FluidMeasures`]. The fluid needs no block, so it can be a fluid only a tank holds.

```rust
pub struct FluidLook {
    /// `<mod id>:<path>`.
    pub id: String,
    /// An atlas sprite id (`namespace:path`); none draws a flat square of the tint.
    pub sprite: Option<String>,
    /// `0xAARRGGBB`.
    pub tint: Option<u32>,
    /// How it exists in the world; none for a fluid only a tank holds.
    pub world: Option<WorldFluid>,
    /// The item that holds a bucket of it (`Fluid.getBucket`): another item for a tank-only
    /// fluid or a world fluid without a generated bucket, the generated bucket's id otherwise.
    pub bucket_item: Option<String>,
    /// Its temperature, density, viscosity and light level.
    pub measures: FluidMeasures,
}
```

What a world fluid draws with beyond its [`FluidLook`], as NeoForge's fluid models: registered
by a client mod in `register_fluid_models`. An unset sprite keeps the look's.

```rust
pub struct FluidModel {
    /// The world fluid's id, `<mod id>:<path>`.
    pub fluid: String,
    /// The block atlas sprite on a surface at rest; the look's `sprite` when unset.
    pub still: Option<String>,
    /// The sprite on a surface that flows, and on its sides; `still` when unset.
    pub flowing: Option<String>,
    /// The sprite on sides against glass and leaves, as water's overlay; `flowing` when unset.
    pub overlay: Option<String>,
}
```

A creative inventory tab the mod adds (`data/<id>/sunrise/creative_tab/`):
its title, the item on its button, and its items in order. Items no mod
or vanilla registers are left out when the game loads.

```rust
pub struct CreativeTab {
    /// `<mod id>:<path>`.
    pub id: String,
    pub title: String,
    pub icon: String,
    pub items: Vec<String>,
}
```

```rust
#[serde(rename_all = "lowercase")]
pub enum Rarity {
    Common,
    Uncommon,
    Rare,
    Epic,
}
```

An item the mod adds: a vanilla template item's components under a new
id, with these changed. A native mod may build one in code
(`native_items`).

```rust
pub struct Item {
    pub id: String,
    /// The vanilla item it copies, `minecraft:<path>`.
    pub template: String,
    pub max_stack_size: Option<u8>,
    pub rarity: Option<Rarity>,
    /// A 26.3 data component patch over the template's: `!minecraft:<type>` removes one.
    pub components: BTreeMap<String, serde_json::Value>,
    /// The registered item it leaves in the crafting grid (`Item.Properties.craftRemainder`).
    /// Omit this field for no remainder; `minecraft:air` is not a stack.
    pub crafting_remainder: Option<String>,
    /// The registered block placed by this item, if any.
    pub block: Option<String>,
    /// The arm pose a humanoid takes holding it, in place of vanilla's (`ArmPose`).
    pub arm_pose: Option<ArmPose>,
}
```

`MobEffectCategory`.

```rust
#[serde(rename_all = "lowercase")]
pub enum EffectCategory {
    Beneficial,
    Harmful,
    Neutral,
}
```

A mob effect the mod adds: what `new MobEffect(category, color)` takes,
and the attribute modifiers its constructor adds.

```rust
#[serde(deny_unknown_fields)]
pub struct MobEffect {
    /// `<mod id>:<path>`.
    #[serde(skip)]
    pub id: String,
    pub category: EffectCategory,
    /// RGB, `0x000000` to `0xFFFFFF`.
    pub color: u32,
    /// Where the effect sits in the HUD icons and the inventory's effect list
    /// (NeoForge's `IMobEffectExtension.getSortOrder`): compared where vanilla
    /// compares the colour, which it is when absent.
    #[serde(default)]
    pub sort_order: Option<i32>,
    /// `MobEffect.addAttributeModifier`, one per attribute: on an entity while
    /// the effect is, its amount times the amplifier plus one.
    #[serde(default)]
    pub attribute_modifiers: Vec<EffectAttributeModifier>,
}
```

One `MobEffect.addAttributeModifier(attribute, id, amount, operation)`.

```rust
#[serde(deny_unknown_fields)]
pub struct EffectAttributeModifier {
    /// The attribute, vanilla's or a mod's, `namespace:path`.
    pub attribute: String,
    /// The modifier's id, `namespace:path`.
    pub id: String,
    /// The amount at amplifier 0.
    pub amount: f64,
    pub operation: ModifierOperation,
}
```

`AttributeModifier.Operation`, by its codec name.

```rust
#[serde(rename_all = "snake_case")]
pub enum ModifierOperation {
    AddValue,
    AddMultipliedBase,
    AddMultipliedTotal,
}
```

A block entity type declared in code, with the blocks it supports.

```rust
pub struct BlockEntityType {
    pub id: String,
    pub blocks: Vec<String>,
}
```

a menu type the mod adds (vanilla's `MenuType`, NeoForge's
`IMenuTypeExtension.create`): its container's slot count, the
`ContainerData` count its menu syncs, and its take-only slots
(`FurnaceResultSlot.mayPlace`). The container slots come first, then the
player's 36 if included, then the player's armour and off hand if
included. A mod screen (`native_screen`) places them.

```rust
#[serde(deny_unknown_fields)]
pub struct MenuType {
    /// `<mod id>:<path>`.
    #[serde(skip)]
    pub id: String,
    /// 0 to [`MAX_MENU_SLOTS`].
    pub slots: u16,
    /// Append the 36 player inventory slots (default: true).
    #[serde(default = "yes")]
    pub player_inventory: bool,
    /// Append the opening player's armour and off hand after the inventory slots
    /// (default: false): four `ArmorSlot`s from head to feet over `Inventory` 39 to 36,
    /// then the off hand (40), as `InventoryMenu` adds them. Needs `player_inventory`.
    /// Only a block's menu shows them; a blockless open is refused.
    #[serde(default)]
    pub player_equipment: bool,
    /// Number of integer data slots synced by the menu (`ContainerData`), 0 by default.
    #[serde(default)]
    pub data_slots: usize,
    /// Per-slot maxima for transient slots when the menu is opened with no backing block.
    /// When present, supplies one maximum (1–99) for each container slot. Cannot be combined
    /// with take-only `results` or a `crafting` layout.
    #[serde(default)]
    pub owned_slots: Option<Vec<u8>>,
    /// slots a player takes from but never puts into, each below `slots`.
    #[serde(default)]
    pub results: Vec<u16>,
    /// Zero-based machine input slots, disjoint from results and crafting slots.
    /// This is a client layout role, not an item acceptance or transfer rule.
    #[serde(default)]
    pub inputs: Vec<u16>,
    /// a crafting grid over some of the slots, which crafts as vanilla's
    /// crafting table does (`CraftingMenu`).
    #[serde(default)]
    pub crafting: Option<MenuCrafting>,
    /// slots that show other containers' slots instead of the block
    /// entity's, as a crafting station shows the chests beside it; a native
    /// mod names the containers (`native_menu_links`).
    #[serde(default)]
    pub links: Option<MenuLinks>,
}
```

a mod menu type's linked slots (`links`): `count` slots from `from` on,
which show the slots of the containers a native mod links them to
(`native_menu_links`), in order, rather than the block entity's. The
block entity never holds them; a linked slot with nothing behind it holds
nothing and takes nothing.

```rust
#[serde(deny_unknown_fields)]
pub struct MenuLinks {
    /// the first linked slot.
    pub from: u16,
    /// how many slots, 1 or more.
    pub count: u16,
}
```

a mod menu type's crafting grid (`crafting`): `size`x`size` slots from
`grid` on, row by row, and the slot that shows what they craft
(`ResultSlot`). The block entity holds the grid; the result is the
menu's, never in the block entity.

```rust
#[serde(deny_unknown_fields)]
pub struct MenuCrafting {
    /// the grid's first slot.
    pub grid: u16,
    /// 2 (the inventory's grid) or 3 (a crafting table's); 3 by default.
    #[serde(default = "MenuCrafting::default_size")]
    pub size: u16,
    /// the result slot, outside the grid and not one of `results`.
    pub result: u16,
}
```
