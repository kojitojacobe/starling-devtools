# Hooks: Outros

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `armor_stand_manipulate`, `cauldron_level_changed`, `component_hover`, `custom_click_action`, `extend_poi_types`, `fishing_medium`, `food_level_changed`, `gather_skipped_attribute_tooltips`, `get_equipment_drop_chance`, `map_decoration_types`, `modify_custom_spawners`, `potential_spawns`, `resource_pack_status`, `screenshot`, `sign_changed`, `village_siege`

### `armor_stand_manipulate`

A player takes an item from an armor stand or puts one on it
(`ArmorStand.interactAt`, after the stand's disabled-slot checks and
`swapItem`'s take/put locks, before anything moves): `stand_id` is the
stand's `Entity.getId` and `slot` the one the click reached
(`mainhand`, `offhand`, `feet`, `legs`, `chest` or `head`). Set
`cancel` and nothing changes: neither the stand nor the player's hand,
and the click is spent. The player's state is swapped in for the call;
`player` is the UUID the helpers take. Not told of a click that changes
nothing (an empty hand on an empty slot). The listener may change
the world: straight after it returns without cancelling, the game
finds the stand again by `stand_id` and checks that it still exists,
that the slot's stack and the held stack keep their item and count,
and that the slot is not now locked; if not, the click is spent and
nothing moves. Not covered, other ways a
stand's equipment moves: breaking or blasting the stand (its items
drop), a dispenser putting armour on one, a mod's own changes.
Server-side, for every player of the world.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn armor_stand_manipulate(&self, host: &mut dyn ServerHost, event: &mut ArmorStandManipulateEvent<'_>) -> Flow;

pub struct ArmorStandManipulateEvent {
    pub player: u128,
    pub name: & 'a str,
    pub stand_id: i32,
    pub slot: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `cauldron_level_changed`

On an authoritative server, a cauldron at `pos` is about to change
fill level from `from_level` to `to_level` for `reason`. Set `cancel`
to leave it unchanged. For `extinguishing` (a burning entity in a water
or powder snow cauldron), the game checks after the hook returns without
cancelling that the block at `pos` still has the block id and properties it
judged; if not, the block is not changed.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn cauldron_level_changed(&self, level: &dyn LevelHost, event: &mut CauldronLevelChangedEvent<'_>) -> Flow;

pub struct CauldronLevelChangedEvent {
    pub dimension: LevelDimension,
    pub player: Option < u128 >,
    pub pos: BlockPos,
    pub from_level: i32,
    pub to_level: i32,
    pub reason: & 'a str,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `component_hover`

`GuiGraphicsExtractor.componentHoverEffect`: the hover of the text component under the
cursor, about to be drawn, in the chat, a book or a dialog. `hover` is the component's
hover action: its text, an item or an entity. `x` and `y` are the cursor in GUI pixels.
Set `cancel` and the game draws nothing for it: no text tooltip, no item tooltip and no
entity lines. A mod can draw its own with `draw`. Left alone, a text hover is wrapped at
half the screen's width (at least 200) as vanilla wraps it, an item hover draws its stack's
tooltip (which asks `item_tooltip` and the `render_tooltip_*` hooks as any item tooltip
does), and an entity hover shows its name, type and UUID while advanced tooltips are on.
Asked each frame a hovered component shows, only while a mod listens. Client-side.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn component_hover(&self, host: &dyn ClientHost, event: &mut ComponentHoverEvent<'_>) -> Flow;

pub struct ComponentHoverEvent {
    pub draw: & 'a mut dyn DrawContext,
    pub hover: & 'a TextHover,
    pub x: i32,
    pub y: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `custom_click_action`

NeoForge's `CustomClickActionEvent`: a server player's client sent a `custom`
click action (a dialog button or a text component's click event): its id and
optional payload. Vanilla only logs it; set `cancel` to skip that. Only play-phase
clicks are reported: one sent during configuration (no player yet) is not. The
player is not swapped in. Server-side.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn custom_click_action(&self, host: &mut dyn ServerHost, event: &mut CustomClickActionEvent<'_>) -> Flow;

pub struct CustomClickActionEvent {
    pub player: u128,
    pub player_entity_id: i32,
    pub name: & 'a str,
    pub id: & 'a str,
    pub payload: Option < & 'a Tag >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `extend_poi_types`

Add block states to an existing POI type (NeoForge `ExtendPoiTypesEvent`): a mod's
bed to `minecraft:home`, its workstation to `minecraft:armorer`. Asked once the block
registry is resolved, before any world's POI tables are built, and again on a
resource reload. Build each predicate with [`StatePredicate::block`](crate::StatePredicate::block)
and hand it to `event.extensions.extend(poi_type, states)`; a block predicate with no
constraints means all of the block's states. The engine resolves the additions
and refuses, one logged warning each naming both types, an unknown POI type and a
state vanilla or an earlier addition already gives to a different type; the rest
of a mod's additions still apply. A state added to the type it already has is a
no-op. A tag predicate is refused: additions name blocks. A callback
that panics or incurs a phase refusal contributes no predicates.
Side: server.

```rust
fn extend_poi_types(&self, context: &RegistrationContext, event: &mut ExtendPoiTypesEvent<'_>);

pub struct ExtendPoiTypesEvent {
    pub extensions: & 'a mut dyn PoiTypeExtensions,
}
```

### `fishing_medium`

A fishing bobber `bobber` at `position` in `level` is flying or floating outside water
(`FishingHook.tick`'s fluid test found none), and a mod may say it floats and fishes in a
medium there: lava, the void under an island, a cloud. `owner` is the player who cast it
and `owner_position` where they stand (their feet); a client may know neither for another
player's bobber. Answer a [`FishingMedium`] to make the spot a medium, or None to leave
vanilla's (the bobber falls). The first mod to answer, in dependency order, wins.

In the block of `surface` or below the bobber floats, waits, bites and is reeled in as in
still water; a surface that is not finite is no medium. On the server a catch rolls
`loot_table` (vanilla's `minecraft:gameplay/fishing` for None, and for an id that is
malformed or names no table, with one warning naming the mod and the id) and the wait for
a fish draws from `lure_ticks`. A client runs the same test to draw the bobber floating
and uses only `surface`. A bobber answered None later, out of water, rolls vanilla's table
again. Never asked for a bobber in water or hooked to an entity.

Asked every tick for each such bobber, on the server with the caster's state swapped in
(`owner` is them) and on each client that draws it, so answer from the level and the two
positions, the same on both sides. With no listener nothing is converted or allocated.
Diverges from upstream: no NeoForge counterpart (its fishing events come after the roll).
Side: both.

Return `Some` to set `medium`; the first mod returning `Some` wins.

```rust
fn fishing_medium(&self, host: HostSide, event: &mut FishingMediumEvent) -> Option<mod_api::FishingMedium>;

pub struct FishingMediumEvent {
    pub level: LevelRef,
    pub bobber: EntityRef,
    pub position: [f64 ; 3],
    pub owner: Option < PlayerRef >,
    pub owner_position: Option < [f64 ; 3] >,
}
```

### `food_level_changed`

The food level of the server player `player` (`name`) is about to change
from `from` to `to` (Bukkit's `FoodLevelChangeEvent`):
eating, hunger and saturation effects, the exhaustion that costs a
point, starving. Change `to` (kept between 0 and 20; saturation never
exceeds it) or set `cancel` to leave the level at `from`, saturation
included. Heard once for the change a player's turn made as a whole, so
two changes in one tick arrive as one. Not heard: the full food bar a
respawn gives, the food a player joins with and the host of a LAN
world. The player's state is swapped in, so `host.players().acting_player()`,
`PlayerRef::tell` and the item helpers reach them. On a server.
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn food_level_changed(&self, host: &mut dyn ServerHost, event: &mut FoodLevelChangedEvent<'_>) -> Flow;

pub struct FoodLevelChangedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub from: i32,
    pub to: i32,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `gather_skipped_attribute_tooltips`

`GatherSkippedAttributeTooltipsEvent`: the attribute modifiers a stack's tooltip leaves out
(`ItemStack.addAttributeTooltips`), asked once before its attribute lines are built. Set
`skip_all` to hide every one, push modifier ids (`minecraft:base_attack_damage`, a bare
name is `minecraft:`'s) to `skipped_ids`, or `EquipmentSlotGroup` names (`mainhand`,
`armor`, `any`) to `skipped_groups`; a slot group with nothing left shows no heading.
Display and resource-query builds skip it when `minecraft:tooltip_display` hides the
attribute modifiers or the entire tooltip. `player` and `player_entity_id` are the local player's, or `None` for
recipe book search and a stack nested in another's tooltip (a crossbow's loaded
projectile). `advanced` (F3+H) and `creative` are the tooltip's `TooltipFlag`.
Asked when lines are built for display, recipe book search or `ItemResource::tooltip`,
except during reentrant line queries. Client-side, only while a mod listens.
Side: client.

```rust
fn gather_skipped_attribute_tooltips(&self, host: &dyn ClientHost, event: &mut GatherSkippedAttributeTooltipsEvent<'_>);

pub struct GatherSkippedAttributeTooltipsEvent {
    pub player: Option < u128 >,
    pub player_entity_id: Option < i32 >,
    pub stack: & 'a ItemStack,
    pub advanced: bool,
    pub creative: bool,
    pub skip_all: bool,
    pub skipped_ids: & 'a mut Vec < String >,
    pub skipped_groups: & 'a mut Vec < String >,
}
```

### `get_equipment_drop_chance`

A dying mob `entity` of `kind` is about to roll its drop chance for
the item `stack` in `slot` (`Mob.dropCustomDeathLoot`, NeoForge's
`GetEquipmentDropChanceEvent`). `original_chance` is
`DropChances.byEquipment`; `chance` starts as the chance after the
enchantments of the attacker and the victim (`getOriginalChance` and
`getDropChance`); change `chance` (1.0 or more always drops, 0 or less
never does). `preserved` is `DropChances.isPreserved`: the slot drops
without a player kill, whatever the mod chooses. Each slot is asked
at its own point of the loop, after the mob's loot table was rolled
and just before the slot's roll, only when it holds an item and its
recorded chance isn't 0, in `EquipmentSlot` order. The roll is drawn
whatever the chance is, so the mob's random follows vanilla's order.
`source` and `recently_hit` are as in `native_living_drops`.
Server-side.
Side: server.

```rust
fn get_equipment_drop_chance(&self, host: &mut dyn ServerHost, event: &mut GetEquipmentDropChanceEvent<'_>);

pub struct GetEquipmentDropChanceEvent {
    pub entity: u32,
    pub kind: & 'a str,
    pub slot: EquipmentSlot,
    pub source: & 'a HurtSource < 'a >,
    pub recently_hit: bool,
    pub stack: & 'a ItemStack,
    pub original_chance: f32,
    pub preserved: bool,
    pub chance: f32,
}
```

### `map_decoration_types`

The map decoration types a mod adds (NeoForge's `RegisterEvent` for
`Registries.MAP_DECORATION_TYPE`): call `event.register(decoration)` with a
`MapDecorationType` per type. Asked once at startup on every side.
Side: both.

```rust
fn map_decoration_types(&self, context: &RegistrationContext, event: &mut MapDecorationTypesEvent<'_>);

pub struct MapDecorationTypesEvent {
     types: & 'a mut Vec < MapDecorationType >,
}
```

### `modify_custom_spawners`

NeoForge's `ModifyCustomSpawnersEvent`: the server `level` builds its custom spawner
list once when it opens. `spawners` is an editor over that ordered list, which starts
with vanilla's five built-ins (`WanderingTrader`, `Patrol`, `Cat`, `VillageSiege` and
`Phantom`, in the order Sunrise ticks them) for the Overworld, and starts empty for other
dimensions (matching vanilla `MinecraftServer#createLevels`). Inspect every entry,
built-in or a mod's, with `get`, `entries` and `position`; `insert` an owned
`CustomSpawner` at any place (0 puts it before the built-ins) or `add` it at the end,
`remove` a built-in kind, `remove_at` any entry and `move_entry` any entry. The level
owns an added instance for its lifetime, ticking it directly once per eligible server
tick (outside debug worlds, with `spawn_mobs` enabled, matching
`ServerChunkCache#tickChunks`) inside a server transaction and dropping it when the level
unloads or the world closes. Every entry in the list runs in one ordered walk
(`ServerLevel#tickCustomSpawners`); a removed built-in never ticks, so its random draws are
gone with it. The editor does not own the live list: a listener's edits are staged and
applied after every listener ran, and a listener that panics has its edits undone, so an
instance it removed stays in the level with its state. With no listener, or one that
leaves the list alone, the level ticks exactly vanilla's spawners. Server-side, not
cancellable.
Side: server.

```rust
fn modify_custom_spawners(&self, host: &dyn Host, event: &mut ModifyCustomSpawnersEvent<'_>);

pub struct ModifyCustomSpawnersEvent {
    pub level: mod_api :: LevelRef,
    pub spawners: & 'a mut mod_api :: CustomSpawnersEditor,
}
```

### `potential_spawns`

Possible natural spawns at a server position (NeoForge's
`LevelEvent.PotentialSpawns`, `NaturalSpawner.mobsAt`). Mods may add or
remove entries, or cancel to make the list empty. Mods can read the world,
but cannot write it during the spawn pass.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn potential_spawns(&self, host: &dyn Host, event: &mut PotentialSpawnsEvent<'_>) -> Flow;

pub struct PotentialSpawnsEvent {
    pub dimension: & 'a str,
    pub category: & 'a str,
    pub pos: [i32 ; 3],
    pub entries: & 'a mut Vec < SpawnEntry >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `resource_pack_status`

A server player's client answered a resource pack in play (vanilla's
`ServerboundResourcePackPacket`): `status` is `Action`'s number, 0
successfully loaded, 1 declined, 2 failed download, 3 accepted, 4
downloaded, 5 invalid URL, 6 failed reload, 7 discarded. Heard when the
packet arrives, after the server has handled it; it cannot be stopped.
The player's state is swapped in, so the helpers and `PlayerRef::tell`
work. The pack a dedicated server offers in the configuration
(`resource-pack` in `server.properties`) is answered before the
player has joined, and those answers are not heard. Once for each
answer, on a server.
Side: server.

```rust
fn resource_pack_status(&self, host: &mut dyn ServerHost, event: &mut ResourcePackStatusEvent<'_>);

pub struct ResourcePackStatusEvent {
    pub player: u128,
    pub name: & 'a str,
    pub status: i32,
}
```

### `screenshot`

An F2 screenshot has been read back, before either PNG is written
(`ScreenshotEvent`). Runs on the client thread with a `ClientHost`.
`image` is the in-memory frame (`getImage`): RGBA8, top to bottom,
`width * height * 4` bytes. Change it and the normal PNG is that image.
A length other than `width * height * 4` writes nothing and reports
screenshot failure. The HDR copy is not this image. Change `file_name`,
a relative path inside the player's screenshots folder, or set `message`
to replace the success chat line. `None` uses the normal translated,
clickable line for the final file name. Return `Flow::Cancel` to write
no files and post `message`, or the translated cancellation line when
`message` is `None`. Invalid paths (including symlinks) report screenshot
failure; parent folders are created. HDR copies follow the final name
with `-hdr.png`. Agent captures and world icons do not fire this hook.
Side: client.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

Each changed value is checked on return. A refused value leaves the prior
value intact without discarding separate edits or a veto.

```rust
fn screenshot(&self, host: &mut dyn ClientHost, event: &mut ScreenshotEvent<'_>) -> Flow;

pub struct ScreenshotEvent {
    pub image: & 'a mut ScreenshotImage,
    pub file_name: & 'a mut String,
    pub message: & 'a mut Option < Text >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `sign_changed`

A player finished editing a sign: `ServerGamePacketListenerImpl.updateSignText`
has taken their update packet and every check has passed (they were
editing that sign, within reach, the sign is not waxed),
right before the lines go on the sign. `pos` in
`dimension`, the `front` or back side, and the four `lines` as written,
plain text with the formatting codes still in (vanilla strips them
afterwards). Rewrite `lines` (made four lines again) and that is what
the sign gets, or set
`cancel` and the sign keeps its old text. With the player's state
swapped in, so `PlayerRef::tell` and the helpers that act on the player
reach them. Once for each update a player sends on a server. Not told:
the host's own editing of a sign on a LAN or single-player world
(the editor writes into their world directly), and the sign changes
that are no edit of the text (dyeing, glow ink, waxing, `/data`,
`/setblock`, or a mod using `BlockEntityRef::replace_data`).
Side: server.

Return `Flow::Cancel` to take it: this sets `cancel`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn sign_changed(&self, host: &mut dyn ServerHost, event: &mut SignChangedEvent<'_>) -> Flow;

pub struct SignChangedEvent {
    pub player: u128,
    pub name: & 'a str,
    pub dimension: & 'a str,
    pub pos: [i32 ; 3],
    pub front: bool,
    pub lines: & 'a mut Vec < String >,
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```

### `village_siege`

A village siege found a spawn position on the server. Set `canceled`
to stop the siege. There is one siege per dimension.
Side: server.

Return `Flow::Cancel` to take it: this sets `canceled`, and later mods are skipped unless they
listen with `#[listener(receive_cancelled)]`; those see `event.cancelled` and may set it back to
`false`.

```rust
fn village_siege(&self, host: &mut dyn ServerHost, event: &mut VillageSiegeEvent<'_>) -> Flow;

pub struct VillageSiegeEvent {
    pub dimension: & 'a str,
    pub player: u128,
    pub attempted_pos: [f64 ; 3],
    /// Whether the event is cancelled: by the game or an earlier listener, or by this one
    /// setting it. Only a listener that receives cancelled events (`#[listener(receive_cancelled)]`)
    /// sees `true`.
    /// Setting it back to `false` lets the game's behaviour run.
    pub cancelled: bool,
}
```
