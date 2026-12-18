# Tipos: `game`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/game.rs`

Which of a column's heights (`Heightmap.Types`) a run's `y` counts from.

```rust
pub enum Heightmap {
    WorldSurface,
    MotionBlocking,
    MotionBlockingNoLeaves,
    OceanFloor,
}
```

A run: `height` blocks up a column from `y` (from the column's `surface` height when one is
given), set to palette entry `block`, only where filter `only` matches when one is given.

```rust
pub struct BlockRun {
    pub x: i32,
    pub z: i32,
    pub y: i32,
    pub height: u32,
    pub surface: Option<Heightmap>,
    pub block: u32,
    pub only: Option<u32>,
}
```

A bulk edit of complete typed states and partial predicates, named by run indices; NBT is not supported.

```rust
pub struct BlockEdit {
    /// Complete states to write; properties are never parsed from command strings.
    pub palette: Vec<BlockState>,
    /// Validated block or tag predicates; omitted properties are wildcards. A run can address
    /// any existing filter at its `only` index.
    pub filters: Vec<StatePredicate>,
    pub runs: Vec<BlockRun>,
}
```

`PlayerSpawnPhantomsEvent.Result`: whether the phantom spawner tries a spawn near a player.

```rust
pub enum PhantomSpawnResult {
    /// Always try, skipping the skylight and sea level check.
    Allow,
    /// Try only above sea level with the sky in view.
    Default,
    /// Never try.
    Deny,
}
```

`Player.BedSleepingProblem` as `CanContinueSleepingEvent.getProblem` reports it.

```rust
pub enum SleepProblem {
    /// The sleeper's bed is gone.
    NotPossibleHere,
    /// The bed rule no longer lets a player sleep: it is daytime.
    NotPossibleNow,
}
```

The world's clock as a client mod reads it (`clock`).

```rust
pub struct Clock {
    /// Ticks since the world was created (`Level.getGameTime`).
    pub game_time: i64,
    /// The time of day in ticks (`Level.getOverworldClockTime`): 0 at sunrise, 24000 a
    /// day. It keeps counting past 24000 (`/time add`, days going by), so take
    /// it modulo 24000 for the hour; `/time set` can make it negative.
    pub day_time: i64,
}
```

The client's tick rate state (`ClientLevel.tickRateManager()`), as the server last
synchronised it (`ClientboundTickingStatePacket`, `ClientboundTickingStepPacket`).

```rust
pub struct ClientTickRate {
    /// Ticks a second (`TickRateManager.tickrate`): 20 unless `/tick rate` changed it.
    pub tick_rate: f32,
    /// Whether the game is frozen (`TickRateManager.isFrozen`, `/tick freeze`).
    pub frozen: bool,
    /// The steps left to run while frozen (`TickRateManager.frozenTicksToRun`, `/tick step`).
    pub frozen_ticks_to_run: i32,
}
```

The generator's undecorated surface, without slope rules or chunk allocation.
Created only by the game.

```rust
pub struct TerrainColumn {
    /// One above the highest solid block, skipping fluids (OceanFloor).
    pub height: i32,
    /// The block at height minus one.
    pub block: BlockKey,
    /// One above the highest fluid over the surface, absent on dry land.
    pub water: Option<i32>,
    /// Identifier from the world's biome table, including data pack biomes.
    pub biome: String,
}
```

One loaded column's heightmap base, blocks and biome water colour, borrowed for the
duration of a [`LevelRef::visit_columns`] callback.

Colormap-derived grass and foliage tints are client-side only: read blended tints with
[`BlockAndTintGetter::block_tint`] inside block tint callbacks or `ClientHost::biome_tint`
in other client hooks.

```rust
pub struct ColumnSlice<'a> {
    /// One above the highest block on the requested heightmap.
    pub base: i32,
    /// Complete block states from `base - below` up to `base + above - 1`, bottom first
    /// (air outside the chunk's vertical range).
    pub blocks: &'a [BlockState],
    /// Server-side biome JSON water colour (`BiomeSpecialEffects.waterColor`, `0xRRGGBB`) at
    /// the column's top block (`base - 1`).
    pub water_color: u32,
}
```

#### Métodos de `ColumnSlice`

- Construct a borrowed column slice for a streamed read callback.
  ```rust
  pub const fn new(base: i32, blocks: &'a [BlockState], water_color: u32) -> Self;
  ```
The vanilla data type of the root compound passed to `Host::upgrade_nbt`.

```rust
pub enum NbtDataType {
    /// `References.ITEM_STACK`: one item stack, including its saved components.
    ItemStack,
    /// `References.BLOCK_STATE`: one block name and its saved state properties.
    BlockState,
    /// `References.BLOCK_ENTITY`: one block entity, including its saved contents.
    BlockEntity,
    /// `References.ENTITY`: one entity, not its riding tree.
    Entity,
    /// `References.ENTITY_TREE`: an entity and the riders or passengers saved with it.
    EntityTree,
}
```

Why `Host::upgrade_nbt` returned no upgraded value. Depth is counted as the data is
encoded (the root compound at 0): the compound the NBT writer puts around an element
of a mixed list is a level of its own. There is no size refusal.

```rust
pub enum NbtUpgradeError {
    /// The data version is newer than the game's: the fixes only go forward. Refused before any fix runs.
    FutureVersion(i32),
    /// The compound lacks the selected type's readable `id`, or the fixers cannot read it.
    /// A block state names its block in `Name` when saved before data version 5006 and in
    /// `id` from 5006 on, where vanilla's `BlockStateFieldNamesFix` renames the field. This
    /// is not a registry check.
    MalformedCompound,
    /// The legacy fixers' tables could not be read from the prepared game resources.
    LegacyTablesUnavailable,
    /// The data given has a list or compound 512 levels deep or more, the depth cap of every NBT read. Refused
    /// before any fix runs.
    TooDeep,
    /// The data given was within the cap, but the fixes made it deeper (1.9's `Riding` to `Passengers` doubles a
    /// chain's depth) and the upgraded data has a list or compound 512 levels deep or more: no NBT read, vanilla's
    /// included, could take it back. Nothing is returned.
    UpgradedTooDeep,
}
```

Which side reads a config and when (NeoForge's `ModConfig.Type`).

```rust
pub enum ConfigKind {
    /// The window only, when the game starts.
    Client,
    /// Once per process: the window when the game starts, or a dedicated
    /// server when it starts. A single player's server thread shares the
    /// window's.
    Common,
    /// The server, before `server_about_to_start`, for each world it
    /// opens: the world's `serverconfig/<file>` when there is one, else
    /// `config/<file>`.
    Server,
}
```

A mod the world was saved with that differs from the loaded mods
(`ModMismatchEvent`'s `MismatchedVersionInfo`).

```rust
pub struct ModMismatch {
    /// The mod's `[mod] id`.
    pub mod_id: String,
    /// Its version when the world was saved; `""` when it wasn't known.
    pub saved_version: String,
    /// Its version now; `None` when the mod is no longer loaded.
    pub current_version: Option<String>,
}
```

What a mod's falling block does when it lands and when it hits.

```rust
pub struct Falling {
    /// `FallingBlockEntity.dropItem`: whether it drops as an item where it
    /// can't be placed.
    pub drop_item: bool,
    /// `FallingBlockEntity.hurtEntities`, at 2 a block fallen and at most 40,
    /// an anvil's.
    pub hurts: bool,
}
```

The block a ray along the view meets.

```rust
pub struct Hit {
    pub block_x: i32,
    pub block_y: i32,
    pub block_z: i32,
    /// Where the ray meets the block.
    pub x: f64,
    pub y: f64,
    pub z: f64,
    /// The block's resolved identity, without state properties.
    pub block: BlockKey,
}
```

A map as a native mod sees it when `map_decorations` is asked.

```rust
pub struct MapInfo<'a> {
    /// The map's id (`map_<id>`).
    pub id: i32,
    /// The map's centre block `[x, z]`.
    pub center: [i32; 2],
    /// `MapItemSavedData.scale`: a map pixel is `1 << scale` blocks.
    pub scale: u8,
    /// The dimension the map shows (`minecraft:overworld`).
    pub dimension: &'a str,
    pub locked: bool,
    /// Whether it is drawn in an item frame, not held or on the cartography screen.
    pub in_frame: bool,
}
```

An icon a native mod puts on a map: the same place and pose as vanilla's
decorations (`MapDecoration`).

```rust
pub struct MapDecoration {
    /// An atlas sprite: vanilla's `map/decorations/<name>`, or a content
    /// mod's texture. An unknown sprite is left out.
    pub sprite: String,
    /// The position on the map in half map pixels, -128 (left, top) to 127.
    /// For the world position `(wx, wz)`: `(wx - center_x) / (1 << scale) * 2`,
    /// and the same for z, floored and clamped.
    pub x: i8,
    pub y: i8,
    /// 0 to 15, in 22.5 degree steps clockwise (only the low four bits count).
    pub rot: u8,
    /// Whether it shows in an item frame and on the cartography screen
    /// (`MapDecorationType.showOnItemFrame`); a held map shows all.
    pub shown_on_frame: bool,
}
```

One mob's frame, as `EntityRenderer.extractRenderState` fills a
`LivingEntityRenderState`: what a model reads to pose and animate itself.
Angles are in degrees, interpolated to the frame's partial tick.

```rust
pub struct MobRender<'a> {
    /// The mob's network id, as the mob helpers and mod messages name it.
    pub id: u32,
    /// Its entity type (`minecraft:villager`).
    pub kind: &'a str,
    /// Its `CustomName` as plain text, when it has one.
    pub custom_name: Option<&'a str>,
    /// `isBaby`.
    pub baby: bool,
    /// The frame's partial tick, 0 to 1.
    pub partial: f32,
    /// `ageInTicks`: ticks lived plus the partial tick, for idle motion.
    pub age: f32,
    /// `bodyRot`: the way the body faces (0 is south, 90 west).
    pub body_yaw: f32,
    /// `yRot`: the head's turn from the body, -180 to 180.
    pub head_yaw: f32,
    /// `xRot`: the head's pitch, positive looking down.
    pub pitch: f32,
    /// `walkAnimationPos`: how far the legs have swung, for a walk cycle
    /// (a vanilla quadruped's legs swing `cos(pos * 0.6662) * 1.4 * speed` radians).
    pub walk_position: f32,
    /// `walkAnimationSpeed`: how fast it walks, 0 standing to about 1.
    pub walk_speed: f32,
    /// Ticks left of the red hurt flash (10 when hit).
    pub hurt_time: i32,
    /// Ticks since it died, 0 while alive (vanilla tips the body over 20).
    pub death_time: i32,
    pub on_ground: bool,
}
```

Which player a [`MobRender`] is, for `render_player_pre` and
`render_player_post`.

```rust
pub struct PlayerRender<'a> {
    /// The player's profile name.
    pub name: &'a str,
    /// Whether it is the player of this window, drawn in third person.
    pub local: bool,
}
```

One face of a `native_draw_cube` box: its sprite (`mymod:entity/cog`,
`mymod:block/casing`) and its UVs in texels of 16 per side, as a model
face's `uv` (none takes the box's own, as a model's default).

```rust
pub struct CubeFace<'a> {
    pub sprite: &'a str,
    pub uv: Option<[f32; 4]>,
}
```

#### Métodos de `CubeFace`

- A face of `sprite` with the box's own UVs.
  ```rust
  pub const fn new(sprite: &'a str) -> Self;
  ```
- The same face with UVs `uv`, `[u0, v0, u1, v1]` in texels of 16 per side.
  ```rust
  pub const fn with_uv(self, uv: [f32;4]) -> Self;
  ```