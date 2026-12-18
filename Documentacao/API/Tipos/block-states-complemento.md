# Tipos: `BlockStates` — fatos de estado de bloco (`host.block_states()`)

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). A parte "Referência" é extraída do código (comentários oficiais + assinaturas). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/block/block_states.rs`

## Para que serve

Ler, a partir de um `BlockState`, o que as tabelas do jogo sabem dele: dureza, se é substituível,
se exige ferramenta certa, luz, atrito, colisão, oxidação do cobre... Funciona em **qualquer**
host (servidor, cliente, contextos de leitura), porque vem do trait `HostBlockStates`,
implementado para todo `Host`.

```rust
use mod_api::HostBlockStates; // ou: use mod_api::prelude::*;

let Some(state) = level.block_state(host, pos) else { return false };
let facts = host.block_states();
let quebravel = matches!(facts.destroy_speed(state), Some(h) if h >= 0.0); // bedrock = -1
let vazio = facts.replaceable(state) == Some(true);                        // ar, água, grama alta
let precisa = facts.requires_correct_tool(state) == Some(true);           // pedra, minérios
let certa = facts.is_correct_tool_for_drops(&pilha, state) == Some(true);  // só olha a pilha
```

- `None` = estado desconhecido ou host sem jogo por trás: trate como "não sei" (no Utilities,
  "não sei" nunca quebra).
- `is_correct_tool_for_drops` só olha os componentes da pilha. A resposta que o jogo usa para um
  jogador (com hooks) é `PlayerRef::has_correct_tool_for_drops(host, level, pos, state)`, que
  pede `&mut dyn ServerHost`.
- Para o bloco sem propriedades: `state.block()` → `BlockKey`. Para uma propriedade de um bloco
  no mundo: `LevelRef::block_property(host, pos, "age")` → `Some("7")` (essa está em
  `Handles/LevelRef-1.md`).

Usado em: Utilities 0.9.0 (`src/common.rs`, `shape_ok`: o que o Ultimine pode quebrar).

## Referência (extraída do código)

### `of`

> **Oculta (`#[doc(hidden)]`): uso interno do jogo, não chame de um mod.**

The facts of a game-side table view, as a level view hands them out.

```rust
pub fn of(backend: &'a dyn BlockStatesBackend) -> Self;
```

### `backend`

> **Oculta (`#[doc(hidden)]`): uso interno do jogo, não chame de um mod.**

The block-state tables behind this service.

```rust
pub fn backend(&self) -> &'a dyn BlockStatesBackend;
```

### `definition`

Borrow the block's property names and legal values from the host's tables. An unknown block or unavailable tables return `None`; a known block without properties returns an empty view.

```rust
pub fn definition(&self, block: crate::BlockKey) -> Option<StateProperties<'a>>;
```

### `metadata`

The block registry's metadata as an owned, shared value: names, keys, default states, state definitions and property edits, readable on any thread for as long as it is held, such as a thread a mod spawns to render a region. Take it on a host's thread and move it. The tables are immutable once the registry is loaded, as vanilla's `BuiltInRegistries` are frozen after bootstrap (NeoForge freezes them after `RegisterEvent`). None for a host with no game behind it, or before the block registry is complete.

```rust
pub fn metadata(&self) -> Option<std::sync::Arc<dyn BlockMetadata + Send + Sync>>;
```

### `weathering_age`

`WeatheringCopper.getAge`. None for an unknown state or a block that doesn't implement weathering, including waxed copper; ask `unwaxed` first to get the age of a waxed block's underlying stage.

```rust
pub fn weathering_age(&self, state: BlockState) -> Option<WeatheringAge>;
```

### `next_weathering_stage`

`WeatheringCopper.getNext`: the next weathering stage, retaining compatible state properties. None if no such stage or state exists. Reads the host's loaded oxidation maps before the vanilla chain.

```rust
pub fn next_weathering_stage(&self, state: BlockState) -> Option<BlockState>;
```

### `previous_weathering_stage`

`WeatheringCopper.getPrevious`: the previous weathering stage, retaining compatible state properties. None if no such stage or state exists. Reads the host's loaded oxidation maps before the vanilla chain.

```rust
pub fn previous_weathering_stage(&self, state: BlockState) -> Option<BlockState>;
```

### `waxed`

`HoneycombItem.getWaxed`: the waxed counterpart, retaining compatible state properties. None if the state does not have one or is unknown. Reads the host's loaded waxables map before vanilla's.

```rust
pub fn waxed(&self, state: BlockState) -> Option<BlockState>;
```

### `unwaxed`

`HoneycombItem.WAX_OFF_BY_BLOCK`: the unwaxed counterpart, retaining compatible state properties. None if the state does not have one or is unknown. Reads the host's loaded waxables map before vanilla's.

```rust
pub fn unwaxed(&self, state: BlockState) -> Option<BlockState>;
```

### `replaceable`

`BlockState.canBeReplaced()`: whether placing a block where `state` stands replaces it (air, grass, water, snow layers). None for an unknown state, or a host without a game.

```rust
pub fn replaceable(&self, state: BlockState) -> Option<bool>;
```

### `destroy_speed`

How hard `state` is to break (`BlockBehaviour.Properties.destroyTime`, as `BlockState.getDestroySpeed` reads it): stone 1.5, obsidian 50, -1 for a block that can't be broken. None as for `replaceable`.

```rust
pub fn destroy_speed(&self, state: BlockState) -> Option<f32>;
```

### `is_correct_tool_for_drops`

`ItemStack.isCorrectToolForDrops(state)`: whether `stack`'s `minecraft:tool` rules call it the correct tool for `state`'s block (the first rule that sets `correct_for_drops` and names the block decides; no component or no such rule is false). Reads only the stack: for the answer the game uses for a player, see `PlayerRef::has_correct_tool_for_drops`. None as for `replaceable`.

```rust
pub fn is_correct_tool_for_drops(&self, stack: &crate::ItemStack, state: BlockState) -> Option<bool>;
```

### `requires_correct_tool`

Whether `state` drops its loot only when mined with a correct tool (`BlockState.requiresCorrectToolForDrops()`): stone and ores yes, dirt and logs no. Which tool is correct for a state is `BlockStates::is_correct_tool_for_drops`. None as for `replaceable`.

```rust
pub fn requires_correct_tool(&self, state: BlockState) -> Option<bool>;
```

### `explosion_resistance`

The explosion resistance `state`'s block declares (`Block.getExplosionResistance`): stone 6, obsidian 1200, bedrock 3,600,000. What a blast meets at a position, parts and fluids included, is [`LevelRef::explosion_resistance`](crate::LevelRef::explosion_resistance). None as for `replaceable`.

```rust
pub fn explosion_resistance(&self, state: BlockState) -> Option<f32>;
```

### `sound`

`state`'s base sound type (`BlockState.getSoundType()`), with its identity and validated event keys. This does not run a part or look up events in the sound resources. None as for `replaceable`.

```rust
pub fn sound(&self, state: BlockState) -> Option<BlockSoundType>;
```

### `has_block_entity`

`BlockState.hasBlockEntity()`. None as for `replaceable`.

```rust
pub fn has_block_entity(&self, state: BlockState) -> Option<bool>;
```

### `map_color`

`BlockState.getMapColor`: the state's `MapColor.id`, 0 for none (`MapColor.NONE`). None as for `replaceable`.

```rust
pub fn map_color(&self, state: BlockState) -> Option<u8>;
```

### `map_color_rgba`

Decode a packed map color (`MapColor.getColorFromPackedId`) to `[red, green, blue, alpha]`. Pack a palette ID (such as one from [`Self::map_color`]) as `id * 4 + shade`, where shades 0–3 scale each RGB channel by 180, 220, 255 or 135 out of 255, rounding down. ID 0 and undefined palette IDs are transparent (`[0; 4]`); other colors have alpha 255. Returns `None` only when the host has no game behind it.

```rust
pub fn map_color_rgba(&self, packed: u8) -> Option<[u8; 4]>;
```

### `light_emission`

`BlockState.getLightEmission()`: the light level the state gives off, 0 to 15 (a torch 14, glowstone 15). A block that declares `dynamic_light` answers per cell through its parts, which this does not ask. None as for `replaceable`.

```rust
pub fn light_emission(&self, state: BlockState) -> Option<u8>;
```

### `friction`

The friction of `state`'s block (`BlockBehaviour.getFriction`): 0.6 for most blocks, 0.98 for ice, 0.8 for slime. None as for `replaceable`.

```rust
pub fn friction(&self, state: BlockState) -> Option<f32>;
```

### `speed_factor`

The speed factor of `state`'s block (`Block.getSpeedFactor`): 1.0 for most blocks, 0.4 for soul sand and honey. The block's declared value; what its parts answer where an entity stands is the `block_speed_factor` hook's. None as for `replaceable`.

```rust
pub fn speed_factor(&self, state: BlockState) -> Option<f32>;
```

### `jump_factor`

The jump factor of `state`'s block (`Block.getJumpFactor`): 1.0 for most blocks, 0.5 for honey. The block's declared value; what its parts answer where an entity jumps is the `block_jump_factor` hook's. None as for `replaceable`.

```rust
pub fn jump_factor(&self, state: BlockState) -> Option<f32>;
```

### `collision`

The state's collision boxes with an empty collision context, in block-local coordinates (`[min_x, min_y, min_z, max_x, max_y, max_z]`; a box may leave the cell, as a fence's reaches y 1.5), and whether they hold at every position ([`StateCollision`]). None as for `replaceable`.

```rust
pub fn collision(&self, state: BlockState) -> Option<StateCollision>;
```

### `landing`

The bounce restitution and fall-distance reduction `state`'s block declares (`BlockBehaviour.Properties`): 0.75 and 0.5 for beds and the shelf mushroom, a bounce of 1.0 for slime, 0 for most blocks. Not what a block part's `bounce_restitution` answers or a custom `fallOn` does (hay's lighter fall damage). None as for `replaceable`.

```rust
pub fn landing(&self, state: BlockState) -> Option<BlockLanding>;
```

### `path_type`

The state's walking path type (`WalkNodeEvaluator.getPathTypeFromState`) after the block parts' `isPathfindable` answers, without per-position overrides or neighbour rules. None as for `replaceable`.

```rust
pub fn path_type(&self, state: BlockState) -> Option<PathType>;
```

### `is_solid_render`

`BlockState.isSolidRender()`: whether the state is a full, occluding cube for rendering and light (stone yes; glass, leaves and slabs no). This is not redstone conduction. None as for `replaceable`.

```rust
pub fn is_solid_render(&self, state: BlockState) -> Option<bool>;
```

### `is_solid`

`BlockState.isSolid()`: vanilla's cached `legacySolid`, decided once per state by `BlockStateBase.calculateSolid`: `true` for a block with `BlockBehaviour.Properties.forceSolidOn` (cobweb, signs, shulker boxes), `false` for one with `forceSolidOff` (ladder); otherwise `false` for a block whose shape depends on its position (`dynamicShape`: scaffolding, powder snow) or whose collision shape is empty (torches, buttons), and `true` for a collision shape whose bounds measure at least 0.7291666 on average (`AABB.getSize`) or 1 high (leaves, stone). NeoForge and Fabric mods call the same method. None as for `replaceable`.

```rust
pub fn is_solid(&self, state: BlockState) -> Option<bool>;
```

### `collision_is_full_block`

Whether `state`'s collision shape is the full cube, as vanilla caches it per state: `Block.isShapeFullBlock(getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO))`, which `BlockState.isCollisionShapeFullBlock` answers (stone and leaves yes; slabs, stairs and fences no, though they are solid). The state's own shape, with no position or entity context. None for a state whose shape depends on its position (`BlockBehaviour.Properties.dynamicShape`: shulker boxes, moving pistons), where vanilla keeps no cached answer, and as for `replaceable`.

```rust
pub fn collision_is_full_block(&self, state: BlockState) -> Option<bool>;
```

### `poi_type`

`PoiTypes.forState`: the point of interest type `state` belongs to (`minecraft:home`, `minecraft:librarian`, `minecraft:meeting`...), the states mods add with `extend_poi_types` included; it says whether a placed block becomes a job site or a bed a villager can claim. None for a state in no POI type, and as for `replaceable`.

```rust
pub fn poi_type(&self, state: BlockState) -> Option<crate::Identifier>;
```

### `propagates_skylight_down`

`BlockState.propagatesSkylightDown()`: whether sky light passes down through `state` unchanged, the block's own answer included (glass, barriers and vegetation override what the shape would say), as `NetherrackBlock.isValidBonemealTarget` tests the block above. None as for `replaceable`.

```rust
pub fn propagates_skylight_down(&self, state: BlockState) -> Option<bool>;
```

### `is_air`

`BlockState.isAir()`: air, cave air and void air (`LevelReader.isEmptyBlock`), by the block's own flag, not the `#minecraft:air` tag. None as for `replaceable`.

```rust
pub fn is_air(&self, state: BlockState) -> Option<bool>;
```

### `block_class`

Whether `state`'s block is of vanilla class `class`, subclasses included (Java's `instanceof`). It reads the engine's class of the block, never a tag, so it does not move when a pack edits a tag. `Ok(None)` for an unknown state; the refusal the read met otherwise (`Unavailable`: a host with no game behind it, or a phase that cannot read).

```rust
pub fn block_class(&self, state: BlockState, class: BlockClass) -> Result<Option<bool>, LevelReadError>;
```

### `is_liquid_block_container`

Whether `state`'s block is a `LiquidBlockContainer` (Java's `instanceof`), a block a fluid can be placed into: the waterloggable blocks (`SimpleWaterloggedBlock` extends it) and the ones that hold water without a `waterlogged` property (kelp, seagrass). A container that is not [`is_simple_waterlogged`](Self::is_simple_waterlogged) is one of the latter. The engine's classification of the block, never a tag. None as for `replaceable`.

```rust
pub fn is_liquid_block_container(&self, state: BlockState) -> Option<bool>;
```

### `is_simple_waterlogged`

Whether `state`'s block is a `SimpleWaterloggedBlock` (Java's `instanceof`): a block with a `waterlogged` property that water fills and a bucket empties (slabs, stairs, fences, chests). The engine's classification of the block, never a tag. None as for `replaceable`.

```rust
pub fn is_simple_waterlogged(&self, state: BlockState) -> Option<bool>;
```

### `piston_push_reaction`

`BlockState.getPistonPushReaction()`: the resolved reaction used for piston simulation and client replay. Includes the active [`crate::BlockPart::piston_push_reaction`] answer resolved at load or reload. This read does not call Parts or test movement eligibility. `Ok(None)` for an unknown block or local ordinal; `Err(LevelReadError::Unavailable)` when the backend or required block-state tables are unavailable.

```rust
pub fn piston_push_reaction(&self, state: BlockState) -> Result<Option<PushReaction>, LevelReadError>;
```

### `is_redstone_conductor`

`BlockState.isRedstoneConductor` when vanilla decides from `state` alone. None for an unknown state, no game backend, or a context-dependent predicate (such as shulker boxes). For a placed block see [`LevelRef::is_redstone_conductor`](crate::LevelRef::is_redstone_conductor).

```rust
pub fn is_redstone_conductor(&self, state: BlockState) -> Option<bool>;
```

### `matches`

Match a state against a block and partial property constraints. Unknown properties and values are errors even when the state belongs to a different block. None means the owning thread has no resolved tables or the state is unknown.

```rust
pub fn matches(&self, state: BlockState, block: crate::BlockKey, constraints: &[StateConstraint]) -> Option<Result<bool, StateMatchError>>;
```

### `states_of`

The states of `block` (`minecraft:oak_stairs`), `StateDefinition.getPossibleStates`. Local ordinals retain their meaning if world numeric IDs reorder on reload. None before metadata is published, for an unknown block or for a host without a game.

```rust
pub fn states_of(&self, block: crate::BlockKey) -> Option<BlockStateRange>;
```

