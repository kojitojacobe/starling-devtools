# Registro: `shared`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/shared.rs`

A part, with the mod that attached it.

```rust
pub struct Attached<P: ?Sized> {
    /// The mod's bundle id, retained for diagnostics after registration.
    pub(crate) mod_id: &'static str,
    /// The mod's place in dispatch order.
    pub(crate) mod_index: usize,
    /// Its place in its mod's registrations: a mod's parts on one thing keep this order, key or
    /// tag ( §3).
    pub(crate) order: usize,
    /// The part's kind, its Rust type's name: one part of each kind per thing.
    pub(crate) type_name: &'static str,
    pub(crate) part: Arc<P>,
    /// Set if an isolated callback on this attachment panicked and was disabled for the session.
    pub(crate) panicked: Arc<std::sync::atomic::AtomicBool>,
}
```

Every mod's parts, by the id of the thing they are attached to, in dispatch order.

```rust
pub struct Parts {
    pub(crate) key_mappings: Vec<(&'static str, crate::KeyRegistration)>,
    /// Settings by owner, in registration order (`Registrar::register_setting`).
    pub(crate) settings: Vec<(&'static str, crate::SettingSpec)>,
    /// Categories by owner and setting key (`Registrar::categorize_setting`), one entry per
    /// setting: a later call replaces the earlier category.
    pub(crate) setting_categories: Vec<(&'static str, String, String)>,
    /// Choice-dependent visibility by owner and setting key (`Registrar::show_setting_when_choice`),
    /// one entry per setting: a later call replaces the earlier condition.
    pub(crate) setting_visibility: Vec<(&'static str, String, String, usize)>,
    /// Config screen factories by owner, at most one each (`Registrar::register_config_screen`).
    pub(crate) config_screens: Vec<crate::parts::settings::ConfigScreenRegistration>,
    /// Block parts, and block entity parts as the block parts they also are.
    pub(crate) blocks: HashMap<Box<str>, Vec<Attached<dyn BlockPart>>>,
    /// Block entity parts by block, for the hooks asked by block (`block_entity`).
    pub(crate) block_entities: HashMap<Box<str>, Vec<Attached<dyn BlockEntityPart>>>,
    /// Block entity parts by block entity type, for the hooks asked by the entity
    /// (`block_entity_tick`): its type id need not be its block's id.
    pub(crate) block_entity_kinds: HashMap<Box<str>, Vec<Attached<dyn BlockEntityPart>>>,
    pub(crate) items: HashMap<Box<str>, Vec<Attached<dyn ItemPart>>>,
    /// The sole owner of main-hand client input for an item, independent of item hooks.
    pub(crate) client_item_uses: HashMap<Box<str>, Attached<dyn crate::ClientItemUseBehavior>>,
    pub(crate) menus: HashMap<Box<str>, Vec<Attached<dyn MenuPart>>>,
    pub(crate) effects: HashMap<Box<str>, Vec<Attached<dyn MobEffectPart>>>,
    pub(crate) fluids: HashMap<Box<str>, Vec<Attached<dyn FluidPart>>>,
    /// Entity parts by entity type id (`minecraft:zombie`, `mymod:robot`), for the goal
    /// registration at every `Mob` construction and the scoped hooks the entity
    /// scope owns (`general_entity_tick`).
    pub(crate) entities: HashMap<Box<str>, Vec<Attached<dyn EntityPart>>>,
    /// Capability providers by capability name, then by block entity type, in registration
    /// order.
    pub(crate) capabilities: Capabilities<NativeCapabilityProvider>,
    /// Block capability providers by capability name, then by block, in registration order:
    /// those asked of a block whatever block entity it has, or none.
    pub(crate) block_capabilities: Capabilities<NativeCapabilityProvider>,
    /// Canonical bindings by domain, retained independently of provider availability.
    pub(crate) block_capability_metadata: HashMap<&'static str, CapabilityMetadata>,
    #[allow(
        dead_code,
        reason = "the mirrored authoring input consumes only the item bindings during registration"
    )]
    pub(crate) item_capability_metadata: HashMap<&'static str, CapabilityMetadata>,
    pub(crate) entity_capability_metadata: HashMap<&'static str, CapabilityMetadata>,
    /// Built-in declaration order followed by the order mods first mention a capability.
    pub(crate) block_capability_order: Vec<&'static str>,
    /// Explicit domains and declarations of the game's default providers.
    pub(crate) default_block_containers: HashMap<Box<str>, Vec<(usize, crate::ModContainer)>>,
    pub(crate) default_block_fluids: HashMap<Box<str>, Vec<(usize, crate::ModFluidTanks)>>,
    pub(crate) default_block_energy: HashMap<Box<str>, Vec<(usize, crate::ModEnergyBuffer)>>,
    pub(crate) default_item_containers: HashMap<Box<str>, Vec<DefaultItemContainer>>,
    /// Item capability providers by capability name, then by item, in registration order.
    pub(crate) item_capabilities: Capabilities<NativeCapabilityProvider>,
    /// Entity capability providers by capability name, then by entity type, in registration
    /// order.
    pub(crate) entity_capabilities: Capabilities<NativeCapabilityProvider>,
    /// The mods' own item places (`ItemPlace::Mod`), by provider name.
    pub(crate) place_providers: HashMap<&'static str, PlaceProviderPart>,
    /// The tooltip appenders, in registration order.
    pub(crate) tooltip_appenders: Vec<TooltipAppenderPart>,
    /// The crash report lines, in registration order.
    pub(crate) crash_sections: Vec<CrashSectionPart>,
    /// Command argument types the mods registered, by namespaced id, in registration order.
    pub(crate) command_arguments: Vec<CommandArgumentInfo>,
    /// Separately declared mod recipe types.
    pub(crate) recipe_types: HashMap<Box<str>, usize>,
    /// Code-defined particle types, indexed by their reserved common registry slots.
    pub(crate) particle_types:
        HashMap<crate::ParticleKey, (bool, Arc<dyn crate::__private::ParticleCodec>)>,
    /// Serializer IDs, their produced recipe types and retained owners.
    pub(crate) recipe_serializers:
        HashMap<Box<str>, (usize, String, crate::__private::InstalledRecipeSerializer)>,
    /// Entity selector tokens the mods registered, by name, in registration order.
    pub(crate) entity_selectors: Vec<EntitySelectorInfo>,
    /// Mod event listeners by event type, in dispatch order.
    pub(crate) mod_events: HashMap<std::any::TypeId, Vec<ModEventListener>>,
    /// Frozen raw payload declarations and their sole receiving owners.
    pub(crate) payloads: Option<Arc<crate::parts::payloads::Payloads>>,
    /// Only the parts that override each scoped hook, resolved at load or reload. Boxed: most of the
    /// table is empty, and a slot holds eight maps.
    pub(crate) hooks: Vec<Option<Box<HookParts>>>,
    /// Who listens, as plain bits derived from `hooks` when the table is resolved.
    pub(crate) listens: Arc<ListenIndex>,
}
```

The Parts attached to blocks for one hook, with which hooks have a subscriber.

```rust
pub struct HookParts {
    pub(crate) block_keys: Vec<Option<BlockHookParts>>,
    pub(crate) block_entities: HashMap<Box<str>, Vec<Attached<dyn BlockEntityPart>>>,
    pub(crate) block_entity_kind_keys: Vec<Vec<Attached<dyn BlockEntityPart>>>,
    pub(crate) item_keys: Vec<Vec<Attached<dyn ItemPart>>>,
    pub(crate) menus: HashMap<Box<str>, Vec<Attached<dyn MenuPart>>>,
    pub(crate) menu_owners: HashMap<Box<str>, HashMap<usize, Attached<dyn MenuPart>>>,
    pub(crate) fluids: HashMap<Box<str>, Vec<Attached<dyn FluidPart>>>,
    pub(crate) entity_keys: Vec<Vec<Attached<dyn EntityPart>>>,
}
```

Whether any installed part subscribes to a scoped hook.

```rust
pub fn has_part_hook(hook: HookId) -> bool;
```

Preserve the no-mod fast path for level hooks.

```rust
pub fn has_scoped_hook(hook: HookId) -> bool;
```

The parts table a dispatch reads: the process-wide one, this game thread's, or the one the
server published for its world generation.

```rust
pub enum PartsRef {
    /// The process-wide table.
    Shared(&'static Parts),
    /// This game thread's table.
    Game(Rc<Parts>),
    /// The table the server published for its world generation, as this thread holds it.
    Worldgen(Arc<Parts>),
}
```

Publish the Part table this server resolved against its tags, at world open and at each
`/reload`, for the Part methods asked while a feature generates: the worldgen workers and the
server thread read it from their next feature on. Only a server publishes, so a client window's
table never reaches the workers.

```rust
pub fn publish_worldgen_parts(parts: Option<Parts>);
```

The parts a worldgen Part method asks, on any thread: the table the server published, never
this thread's game table nor the process-wide key parts. It never fails: before a server
published, no part answers. One atomic load; the table's handle is fetched again only when the
server published since, and never inside a feature, which keeps the table it started with.

```rust
pub fn worldgen_parts() -> PartsRef;
```

Run one feature: its worldgen lookups read the table published when it started, so a feature
that started before a `/reload` finishes with the tables it started with.

```rust
pub fn worldgen_feature<T>(feature: impl FnOnce() -> T) -> T;
```

The mods whose parts on `state`'s block answer the worldgen hook `hook`, for a refused answer
to name.

```rust
pub fn worldgen_part_mods(hook: HookId, state: crate::BlockState) -> Vec<&'static str>;
```

The parts hook `hook` asks: this game thread's resolved table, then the shared key parts
when there are no tag parts, then the off-thread path.

```rust
pub fn parts(hook: HookId, name: &'static str) -> PartsRef;
```

The engine asked for tag Parts on a thread without that world's table.

```rust
pub struct MissingResolvedParts {
    /// The dispatch that required the table.
    pub hook: &'static str,
    /// The thread that attempted the dispatch.
    pub thread: String,
}
```

Enter a worldless game context, discarding the previous world's table.

```rust
pub fn clear_game_parts();
```

Mark this thread as running a `Game`, whose dispatches read its own resolved parts.

```rust
pub fn mark_game_thread();
```

Refusals at the Parts load boundary.

```rust
pub enum ResolvePartsError {
    /// An item key names no loaded item.
    ItemKeys(Vec<ItemKeyError>),
    /// Block or item Part resolution refusals, including unavailable block metadata.
    Parts(Vec<String>),
}
```

The ids a game knows, which a part's key must name.

```rust
pub struct KnownIds<'a> {
    /// Whether a block id is known.
    pub block: &'a dyn Fn(&str) -> bool,
    /// Whether an item id is known.
    pub item: &'a dyn Fn(&str) -> bool,
}
```

Resolve this thread's game's parts against its tags (`block_tags`, `item_tags`: flattened,
tag name without `#` to members). Each run starts again from the key parts, so `/reload` drops
what left a tag. A key naming a block or item the game doesn't know is an error, naming the
mod; a missing tag or a part a tag gives twice is a warning, and the earlier mod's part stays.

```rust
pub fn prepare_parts(block_tags: &HashMap<String, HashSet<String>>, item_tags: &HashMap<String, HashSet<String>>, known: KnownIds<'_>, ) -> Result<Option<Parts>, ResolvePartsError>;
```

Publish Parts prepared for this owning game thread.

```rust
pub fn install_resolved_parts(parts: Option<Parts>);
```

Resolve and install Parts at a load boundary.

```rust
pub fn resolve_parts(block_tags: &HashMap<String, HashSet<String>>, item_tags: &HashMap<String, HashSet<String>>, known: KnownIds<'_>, ) -> Result<(), ResolvePartsError>;
```
