# Tipos: `item-types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/item/types.rs`

A baked standalone model resolved through [`RenderAssets::model`].
Retain it between frames; reacquire it after a successful resource reload.

```rust
pub struct ModelRef(pub(crate) u64, pub(crate) u32);
```

Why a standalone model could not be resolved or drawn. Errors append no geometry.

```rust
pub enum ModelError {
    /// The name is not a registered, successfully baked standalone model, or its slot is absent.
    UnknownModel,
    /// A successful resource replacement superseded the handle's generation.
    StaleModel,
}
```

An item requested at registration; its load-owned slot identifies the canonical name.

```rust
pub struct ItemKey(pub(crate) u32);
```

#### Métodos de `ItemKey`

- The numeric registry id used by the game's item-scatter seeds, on either side.
  ```rust
  pub fn registry_id(self, host: &dyn Host) -> Option<u32>;
  ```
- Whether this item is in `tag` (`ItemStack.is(TagKey)`), over `tags`'s current
  ```rust
  pub fn is_in_tag(self, tags: &dyn Tags, tag: TagKey<ItemKey>) -> Option<bool>;
  ```
- The fluid a filled bucket the game registers holds (`BucketItem.content`), the inverse of
  ```rust
  pub fn bucket_fluid(self, states: &BlockStates<'_>) -> Option<FluidKey>;
  ```
A menu type (`minecraft:generic_9x3`) in the built-in menu registry, in
registration order. A key stays valid until the game exits; `key.id(host)`
pins its namespaced name, if available.

```rust
pub struct MenuKey(pub(crate) u32);
```

An enchantment (`minecraft:sharpness`) in the data-loaded enchantment
registry, in registry order. Keys keep their identity across reloads; a
reload changes which entries the table lists, not what an existing slot names.
`key.id(host)` pins the name, if available, independently of a later reload.

```rust
pub struct EnchantmentKey(pub(crate) u32);
```

The registry facts a mod reads for an enchantment.

```rust
pub struct EnchantmentInfo {
    /// Registry name, including namespace.
    pub id: String,
    /// Largest supported level (`Enchantment.getMaxLevel`).
    pub max_level: u32,
    /// Selection weight (`Enchantment.getWeight`, 1 to 1024).
    pub weight: u32,
    /// Base anvil combination cost (`Enchantment.getAnvilCost`).
    pub anvil_cost: u32,
    /// Whether the enchantment is in the curse tag (`#minecraft:curse`).
    pub curse: bool,
    /// The enchantment's name as its definition writes it (`Enchantment.description`, which
    /// `Enchantment.getFullname` renders): a translatable key with its fallback and arguments
    /// (`enchantment.minecraft.sharpness` for vanilla's), or a data pack's literal, with its
    /// style. Render it in the player's language with the host's text reads.
    pub description: Text,
}
```

#### Métodos de `EnchantmentInfo`

- Construct registry facts for an enchantment.
  ```rust
  pub fn new(id: String, max_level: u32, weight: u32, anvil_cost: u32, curse: bool, description: Text, ) -> Self;
  ```
One armor slot of an `ArmorHurtEvent`: the piece in `slot`, the durability
damage vanilla works out for it (`damage`, `max(1, hit / 4)`) and the damage it
takes (`new_damage`, starts equal; a mod may change it, below 1 for none; the
game casts it to a whole number as vanilla does).

```rust
pub struct ArmorHurt {
    /// The equipment slot the armor piece sits in.
    pub slot: EquipmentSlot,
    /// The armor piece being damaged.
    pub stack: ItemStack,
    /// The durability damage vanilla computed.
    pub damage: f32,
    /// The durability damage to apply instead; starts equal to `damage`.
    pub new_damage: f32,
}
```

A dispenser hook's answer: the detached remainder (None empties the slot)
and the level event to play, `CLICK` (1000), `FAIL` (1001) or 0 for none.
The remainder keeps its count until the final slot write applies its placement limit.

```rust
pub type Dispensed = (Option<ItemStack>, i32);
```

The table, location and initiating player of a container fill.

```rust
pub struct ContainerLootFilled<'a> {
    /// The rolled loot table id.
    pub table: &'a str,
    /// The dimension containing the target.
    pub dimension: &'a str,
    /// The block centre or container entity position.
    pub origin: [f64; 3],
    /// The container block position, for a block target.
    pub block: Option<[i32; 3]>,
    /// The container entity id, for a vehicle target.
    pub entity: Option<u32>,
    /// The UUID of the player whose open starts the fill. None for other accesses,
    /// including vehicle slot reads during a player action.
    pub opener: Option<u128>,
}
```

What dropped the items heard by the `loot_drops` hook.

```rust
pub struct LootDrops<'a> {
    /// The block's or mob's own loot table (`minecraft:blocks/stone`, `minecraft:entities/zombie`);
    /// empty when none rolled: the block or mob has none, the `mob_drops` rule is off, a baby
    /// animal. A mob's drops may hold more: a charged creeper's head, a fox's mouth item.
    pub table: &'a str,
    /// The level they drop in (`minecraft:overworld`).
    pub dimension: &'a str,
    /// `LootContextParams.ORIGIN`: a broken block's centre, a mob's position.
    pub origin: [f64; 3],
    /// The block broken: its position and state.
    pub block: Option<([i32; 3], BlockState)>,
    /// The mob that died, or the entity a player's use dropped them from (the
    /// sheep sheared, the item frame broken): its entity ID and type
    /// (`minecraft:zombie`).
    pub entity: Option<(u32, &'a str)>,
    /// The player who broke the block or killed the mob, when known. A mob
    /// names one only while it remembers the player's hit (100 ticks), so one
    /// that dies to lava long after names none.
    pub player: Option<u128>,
    /// `LootContextParams.DAMAGE_SOURCE` of this death invocation. None for
    /// non-death drops. Environmental deaths have a source but no causing entity.
    /// `causing` and `direct` are the attacking and direct attacking entity IDs;
    /// 0 means absent or unknown, as on the other damage hooks.
    pub damage_source: Option<crate::entity::health::HurtSource<'a>>,
    /// The direct projectile's recorded stack; use `weapon_item` for the death weapon.
    #[doc(hidden)]
    pub weapon: Option<&'a ItemStack>,
    /// The breaking or using tool (`LootContextParams.TOOL`). Always None for
    /// entity deaths. For the attacker's live hand, resolve `damage_source.causing`
    /// through `host.entity`, then `host.living`, and read
    /// `living.with_hand_item(host, Hand::Main, |stack| stack.item())`. To retain the
    /// hand stack or inspect its components, call [`crate::ItemStackView::project`] in
    /// the callback and handle a refused projection. This reads when called, including
    /// changes made by earlier loot listeners.
    pub tool: Option<&'a ItemStack>,
    /// The radius of the explosion that broke the block.
    pub explosion: Option<f32>,
    /// A player's use dropped them rather than a break or a death: shears on a
    /// sheep, a mooshroom, a snow golem or a bogged, a brush on an armadillo or
    /// a suspicious block, shears carving a pumpkin, picking sweet berries or
    /// cave vines, a hit taking an item frame or its item, or untying a lead
    /// or cutting it with shears. `player` names them, or is `None` when a
    /// dispenser's shears sheared a mooshroom; `block` or `entity` says what
    /// dropped them. A mob that a player killed while
    /// leashed drops its lead on its next tick as a call of its own (`entity`
    /// the mob, `player` its killer, `table` empty, `used` false).
    pub used: bool,
}
```

#### Métodos de `LootDrops`

- Vanilla's `DamageSource.getWeaponItem` for this death. Arrows return the
  ```rust
  pub fn weapon_item(&self, host: &dyn Host) -> Option<ItemStack>;
  ```
An item that drops where a living entity died or a block broke, before it is
an item entity in the level (`living_drops`, `block_drops`): what `ItemEntity`'s
constructor was given, and the item-entity state it joins the level with.

```rust
pub struct ItemDrop {
    /// The dropped stack.
    pub stack: ItemStack,
    /// Where the item entity appears, in blocks.
    pub position: [f64; 3],
    /// Its motion in blocks per tick, as vanilla's constructor drew it.
    pub velocity: [f64; 3],
    /// Signed ticks before a player may pick it up (`ItemEntity.pickupDelay`;
    /// 32767 is vanilla's infinite-delay sentinel).
    pub pickup_delay: i32,
    /// `ItemEntity.setThrower`: the UUID of the entity that threw it, none by default.
    pub thrower: Option<u128>,
    /// `ItemEntity.setTarget`: the UUID of the only player who may pick it up, none (anyone)
    /// by default.
    pub target: Option<u128>,
    /// `Entity.setNoGravity`: the item entity floats where it moves; false by default.
    pub no_gravity: bool,
    /// The item entity's starting `age` in ticks, 0 by default. It despawns at 6000;
    /// [`ItemDrop::UNLIMITED_LIFETIME`] (vanilla's `setUnlimitedLifetime`) never does.
    pub age: i32,
}
```

#### Métodos de `ItemDrop`

- A drop of `stack` at `position` with a `velocity` and signed `pickup_delay`.
  ```rust
  pub fn new(stack: ItemStack, position: [f64;3], velocity: [f64;3], pickup_delay: i32, ) -> Self;
  ```
- The same drop, thrown by `thrower` (`ItemEntity.setThrower`).
  ```rust
  pub fn with_thrower(self, thrower: Option<u128>) -> Self;
  ```
- The same drop, which only `target` may pick up (`ItemEntity.setTarget`).
  ```rust
  pub fn with_target(self, target: Option<u128>) -> Self;
  ```
- The same drop, with or without gravity (`Entity.setNoGravity`).
  ```rust
  pub fn with_no_gravity(self, no_gravity: bool) -> Self;
  ```
- The same drop, starting at `age` ticks ([`ItemDrop::UNLIMITED_LIFETIME`] never despawns).
  ```rust
  pub fn with_age(self, age: i32) -> Self;
  ```
A statistic type (`BuiltInRegistries.STAT_TYPE`), for a player's
statistics: what the stat's key names (a block, an item, an entity type,
or a `minecraft:custom` stat).

```rust
pub enum StatType {
    /// `minecraft:mined`, keyed by block.
    Mined,
    /// `minecraft:crafted`, keyed by item.
    Crafted,
    /// `minecraft:used`, keyed by item.
    Used,
    /// `minecraft:broken`, keyed by item.
    Broken,
    /// `minecraft:picked_up`, keyed by item.
    PickedUp,
    /// `minecraft:dropped`, keyed by item.
    Dropped,
    /// `minecraft:killed`, keyed by entity type.
    Killed,
    /// `minecraft:killed_by`, keyed by entity type.
    KilledBy,
    /// `minecraft:custom`, keyed by custom stat (`minecraft:jump`...).
    Custom,
}
```

#### Métodos de `StatType`

- The type's registry path (`mined`, `killed_by`...).
  ```rust
  pub fn path(self) -> &'static str;
  ```
A fishing catch, for `item_fished` (`ItemFishedEvent`).

```rust
pub struct ItemFished {
    /// The bobber's entity id and position.
    pub hook: u32,
    /// The position.
    pub position: [f64; 3],
}
```

The slots an item's attribute modifier applies in (vanilla's
`EquipmentSlotGroup`).

```rust
pub enum EquipmentSlotGroup {
    /// `any`: every slot.
    Any,
    /// `mainhand`.
    MainHand,
    /// `offhand`.
    OffHand,
    /// `hand`: either hand.
    Hand,
    /// `feet`.
    Feet,
    /// `legs`.
    Legs,
    /// `chest`.
    Chest,
    /// `head`.
    Head,
    /// `armor`: feet, legs, chest, head and body.
    Armor,
    /// `body`: an animal's armor slot.
    Body,
    /// `saddle`.
    Saddle,
}
```

One attribute modifier an item stack grants (vanilla's
`ItemAttributeModifiers.Entry`): the attribute (`minecraft:armor`), the
modifier, and the slots it applies in.

```rust
pub struct ItemAttributeModifier {
    /// The attribute's id.
    pub attribute: Identifier,
    /// The modifier.
    pub modifier: AttributeModifier,
    /// The slots it applies in.
    pub slot: EquipmentSlotGroup,
}
```

#### Métodos de `ItemAttributeModifier`

- `modifier` on `attribute`, in the slots of `slot`.
  ```rust
  pub fn new(attribute: Identifier, modifier: AttributeModifier, slot: EquipmentSlotGroup, ) -> Self;
  ```
The attribute modifiers of one item stack, as `item_attribute_modifier`
edits them (`ItemAttributeModifierEvent`'s list). It starts as the
stack's own `minecraft:attribute_modifiers`, or its item's, in order.

```rust
pub struct ItemAttributeModifiers {
    pub(crate) entries: Vec<ItemAttributeModifier>,
    pub(crate) changed: bool,
}
```

#### Métodos de `ItemAttributeModifiers`

- The modifiers, in order.
  ```rust
  pub fn iter(&self) -> std::slice::Iter<'_, ItemAttributeModifier>;
  ```
- How many modifiers there are.
  ```rust
  pub fn len(&self) -> usize;
  ```
- Whether there are none.
  ```rust
  pub fn is_empty(&self) -> bool;
  ```
- `addModifier`: adds `modifier` on `attribute` in the slots of `slot`,
  ```rust
  pub fn add(&mut self, attribute: Identifier, modifier: AttributeModifier, slot: EquipmentSlotGroup, ) -> bool;
  ```
- `replaceModifier`: puts `modifier` on `attribute` in the slots of
  ```rust
  pub fn replace(&mut self, attribute: Identifier, modifier: AttributeModifier, slot: EquipmentSlotGroup, );
  ```
- `removeModifier`: removes the modifier `id` of `attribute`. Whether
  ```rust
  pub fn remove(&mut self, attribute: &Identifier, id: &Identifier) -> bool;
  ```
- `removeIf`: keeps only the modifiers `keep` accepts. Whether any went.
  ```rust
  pub fn retain(&mut self, mut keep: impl FnMut(&ItemAttributeModifier) -> bool) -> bool;
  ```
- `removeAllModifiersFor`: removes every modifier of `attribute`.
  ```rust
  pub fn remove_all_for(&mut self, attribute: &Identifier) -> bool;
  ```
- `clearModifiers`: removes every modifier.
  ```rust
  pub fn clear(&mut self);
  ```
The enchantments `get_enchantment_level` (`GetEnchantmentLevelEvent`)
hands a mod: NeoForge's `ItemEnchantments.Mutable`, each enchantment's id
(`minecraft:sharpness`) with its level, in order. Private fields, edited
through methods, so the game knows whether a mod changed them.

```rust
pub struct ItemEnchantments {
    pub(crate) entries: Vec<(Identifier, u32)>,
    pub(crate) changed: bool,
}
```

#### Métodos de `ItemEnchantments`

- The enchantments and their levels, in order (`keySet` and `getLevel`).
  ```rust
  pub fn iter(&self) -> impl Iterator<Item =(&Identifier, u32)>;
  ```
- How many enchantments there are.
  ```rust
  pub fn len(&self) -> usize;
  ```
- Whether there are none.
  ```rust
  pub fn is_empty(&self) -> bool;
  ```
- `getLevel`: `enchantment`'s level, 0 when it isn't there.
  ```rust
  pub fn level(&self, enchantment: &Identifier) -> u32;
  ```
- `set`: gives `enchantment` `level`, at most [`Self::MAX_LEVEL`]; 0
  ```rust
  pub fn set(&mut self, enchantment: Identifier, level: u32);
  ```
- `upgrade`: raises `enchantment` to `level` (at most
  ```rust
  pub fn upgrade(&mut self, enchantment: Identifier, level: u32);
  ```
- `removeIf`: keeps only the enchantments `keep` accepts. Whether any
  ```rust
  pub fn retain(&mut self, mut keep: impl FnMut(&Identifier, u32) -> bool) -> bool;
  ```
`ItemDisplayContext`.

```rust
pub enum ItemDisplayContext {
    /// No transform; the model as authored.
    None,
    /// Held in the left hand, seen from outside.
    ThirdPersonLeftHand,
    /// Held in the right hand, seen from outside.
    ThirdPersonRightHand,
    /// Held in the left hand, seen by its owner.
    FirstPersonLeftHand,
    /// Held in the right hand, seen by its owner.
    FirstPersonRightHand,
    /// Worn on the head.
    Head,
    /// Drawn in an inventory slot.
    Gui,
    /// Dropped as an item entity.
    Ground,
    /// Hung in an item frame.
    Fixed,
    /// Standing on a shelf.
    OnShelf,
}
```

#### Métodos de `ItemDisplayContext`

- `getSerializedName`: `none`, `thirdperson_lefthand`, ... `on_shelf`.
  ```rust
  pub fn name(self) -> &'static str;
  ```
- The context with that name, or None for one vanilla doesn't have.
  ```rust
  pub fn from_name(name: &str) -> Option<Self>;
  ```
`AbstractArrow.Pickup`: who may pick an arrow up.

```rust
pub enum ArrowPickup {
    /// Disallowed.
    Disallowed,
    /// Allowed.
    Allowed,
    /// Creative only.
    CreativeOnly,
}
```

One item cooldown a player waits on (`ItemCooldowns.cooldowns`).

```rust
pub struct ItemCooldown {
    /// The cooldown group: an item id, or the group an item's
    /// `use_cooldown` component names.
    pub group: String,
    /// Ticks until the cooldown ends.
    pub ticks_left: i32,
}
```

Tool action requested by a block interaction.

```rust
pub enum ToolAbility {
    /// An axe strips a log.
    AxeStrip,
    /// An axe scrapes oxidation off copper.
    AxeScrape,
    /// An axe removes wax from copper.
    AxeWaxOff,
    /// A shovel makes a path block.
    ShovelFlatten,
    /// A shovel puts out a campfire.
    ShovelDouse,
    /// A hoe tills soil.
    HoeTill,
    /// A fire starter (flint and steel, a fire charge) lights a campfire, candle or candle cake.
    FirestarterLight,
}
```

Read-only context for a tool modification.

```rust
pub struct ToolUse {
    /// The acting entity ID, if present.
    pub player: Option<u32>,
    /// The hand holding the tool.
    pub hand: crate::Hand,
    /// The clicked block position.
    pub pos: [i32; 3],
    /// The clicked face's direction.
    pub face: [i32; 3],
    /// The click position in world coordinates.
    pub click: [f64; 3],
    /// The action being considered.
    pub ability: ToolAbility,
    /// Whether this is a simulation. Preview calls pass true; actual use passes false.
    pub simulated: bool,
}
```

A scoped action's result. The returned stacks belong to the caller, not to the fake's
restored inventory. World changes and normal action hooks have already run.

```rust
pub struct ScopedActionResult {
    /// What the existing player action path did, including a stopped fake-player effect.
    pub outcome: ActionOutcome,
    /// The remaining main-hand stack, if nonempty.
    pub held: Option<ItemStack>,
    /// Other nonempty inventory stacks, then offhand, carried stack and armor, in that order.
    pub other: Vec<ItemStack>,
    /// Stacks the action produced that the API can't represent (a saved item this game build
    /// doesn't have) and that went back into the world: never destroyed or replaced, each lies
    /// where the actor stood as an item entity with the default pickup delay, and is in neither
    /// `held` nor `other`. That item entity joins the level as any drop does, so an
    /// `entity_join_level` listener that keeps it out discards it, and it is not counted.
    pub unrepresentable: u32,
}
```

#### Métodos de `ScopedActionResult`

- The outcome and inventory returned by a scoped action.
  ```rust
  pub fn new(outcome: ActionOutcome, held: Option<ItemStack>, other: Vec<ItemStack>, unrepresentable: u32, ) -> Self;
  ```
The key of `InteractionKeyMappingTriggered`: what the player's click was about to do.

```rust
pub enum InteractionKey {
    /// `key.attack`: an attack, or a held key digging on.
    Attack,
    /// `key.use`: once for each hand tried, the main hand first.
    Use,
    /// `key.pickItem`: only with a block or entity aimed at.
    PickBlock,
}
```

What caused a client interaction mapping to act on this tick.

```rust
pub enum InteractionAttempt {
    /// A queued press of the mapping.
    Press,
    /// A repeat or continuation from a mapping that is still held.
    Held,
}
```

A proposed window-side block mining operation.

```rust
pub struct ClientMiningPrediction {
    /// The targeted block.
    pub pos: [i32; 3],
    /// The outward unit normal of the hit face.
    pub face: [i32; 3],
    /// Whether this operation begins a break rather than advancing a retained target.
    pub starting: bool,
    /// The proposed resulting break fraction, from zero to one.
    pub progress: f32,
}
```

The behaviour about to run in `UseItemOnBlockEvent`.

```rust
pub enum UsePhase {
    /// `IItemExtension.onItemUseFirst`, before the item's Part and the
    /// block's behaviour.
    ItemBeforeBlock,
    /// `BlockBehaviour.useItemOn`, before the block's Part and template.
    Block,
    /// `Item.useOn`, after the block passes or is skipped and before the item's Part.
    ItemAfterBlock,
}
```

A player's item use, including after target fallthrough (`RightClickItem`).

```rust
pub struct ItemClick<'a> {
    /// The side the click is handled on.
    pub side: LogicalSide,
    /// The dimension the player is in.
    pub dimension: LevelDimension,
    /// The block containing the clicking player's feet (`getPos`).
    pub pos: [i32; 3],
    /// The hand that holds the stack.
    pub hand: Hand,
    /// The stack in that hand.
    pub stack: &'a ItemStack,
    /// The clicking player's UUID.
    pub player: u128,
    /// The clicking player's network id.
    pub player_entity_id: i32,
}
```

Vanilla's `InteractionResult`, as a hook answers it.

```rust
pub enum InteractionResult {
    /// `SUCCESS`: the action is used and the hand swings on the clicking
    /// client (`SwingSource.PREDICTED`).
    Success,
    /// `SUCCESS_SERVER`: the action is used and the server swings the hand.
    SuccessServer,
    /// `CONSUME`: the action is used, with no swing.
    Consume,
    /// `FAIL`: nothing happens and the click ends.
    Fail,
    /// `PASS`: nothing happens and the click goes on.
    #[default]
    Pass,
    /// `TRY_WITH_EMPTY_HAND`: for a block's `use_item_on`, try its
    /// `use_without_item` next, on the main hand only.
    TryWithEmptyHand,
}
```

#### Métodos de `InteractionResult`

- `consumesAction`: the click is used up.
  ```rust
  pub fn consumes_action(self) -> bool;
  ```
One player's open menu, invalidated on close, replacement or reconnect.
Client menu handles are also invalidated on respawn.

Clicks require a mutable client host, not a server or a read-only hook:
```compile_fail
use mod_api::{MenuRef, ServerHost};
fn wrong(menu: MenuRef, host: &mut dyn ServerHost) {
    menu.click(host, &[]);
}
```
```compile_fail
use mod_api::{MenuRef, ClientHost};
fn wrong(menu: MenuRef, host: &dyn ClientHost) {
    menu.click(host, &[]);
}
```

```rust
pub struct MenuRef {
    pub(crate) player: PlayerRef,
    pub(crate) window: i32,
    pub(crate) generation: u64,
}
```
