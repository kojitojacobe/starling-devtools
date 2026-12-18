# Registro: `entity_types`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/entity_types.rs`

A general entity type's spawn category (supplied at
declaration; general types start as `MISC`, which never gains natural
spawning implicitly).

```rust
pub enum GeneralEntityCategory {
    /// Neither monster nor creature: no natural-spawn policy of its own.
    Misc,
}
```

Whether instances of a declared general type persist.

```rust
pub enum GeneralSavePolicy {
    /// Instances save like ordinary entities do.
    Save,
    /// `noSave`: instances produce zero persisted records.
    NoSave,
}
```

A general entity type a mod declares, as the game reads it when it freezes
the type registry. The registry is data: no mod type adds an entry
to any hand-kept engine list.

```rust
pub struct GeneralEntityTypeDeclaration {
    /// The declaring mod's id: the first key of the registry's sort order.
    pub mod_id: String,
    /// The type's namespaced id (`mymod:robot`).
    pub id: String,
    /// The type's spawn category.
    pub category: GeneralEntityCategory,
    /// The type's finite width in blocks, as supplied to the vanilla builder.
    pub width: f64,
    /// The type's finite height in blocks, as supplied to the vanilla builder.
    pub height: f64,
    /// Optional finite vehicle-local passenger point in blocks (`[x, y, z]`).
    /// `None` uses the top center of the box.
    pub passenger_attachment: Option<[f64; 3]>,
    /// Whether instances of the type persist.
    pub save_policy: GeneralSavePolicy,
    /// Whether the type may be summoned by name.
    pub summonable: bool,
    /// Whether the client can target the row for use and attack (`Entity.isPickable`).
    pub pickable: bool,
    /// Whether instances are immune to fire (`EntityType.Builder.fireImmune`), which
    /// `Entity.fireImmune` answers and `Entity.isOnFire` honours.
    pub fire_immune: bool,
    /// How instances respond to a piston. The vanilla default is `PushPull`.
    pub piston_push_reaction: crate::PushReaction,
    /// Tracking distance in chunks, stored directly like vanilla's signed integer.
    /// Zero keeps instances in server simulation without pairing them to clients.
    pub tracking_chunks: i32,
    /// Update interval in ticks, stored directly like vanilla's signed integer.
    /// `i32::MAX` is vanilla's no-update-interval value.
    pub update_interval: i32,
    /// The payload schema version instances of the type carry.
    pub payload_version: u16,
    /// The Minecraft feature flags this type requires (`EntityType.Builder.requiredFeatures`),
    /// every one of which must be enabled in a world (`EntityType.isEnabled`) for the type to
    /// spawn or load there.
    pub required_features: Vec<crate::FeatureFlag>,
}
```

Why a mod's general entity type declaration was refused
([`Registrar::declare_general_entity`](GeneralTypesRegistrar::declare_general_entity)).

```rust
pub enum GeneralEntityRegistrationError {
    /// The registry is frozen: declarations are only accepted while the game
    /// is still in its registration phase, before any world or connection
    /// opens.
    Frozen,
    /// Only both-side packages (and both-side served namespace suppliers) may declare entity
    /// types, which the network names.
    WrongSide,
    /// The type's id is malformed, empty, or too long for the pairing payload (32767 UTF-16
    /// units) or for a saved NBT string (65535 bytes of modified UTF-8).
    InvalidId,
    /// Another declaration or built-in entity type already covers the key.
    Duplicate,
    /// A dimension or passenger attachment component is NaN or infinite.
    NotFinite,
}
```

The general entity types mods declared.

```rust
pub fn general_entity_type_declarations() -> &'static[GeneralEntityTypeDeclaration];
```

Registration of general entity types: one frozen registry of
namespaced types, filled before worlds or connections open.

```rust
pub trait GeneralTypesRegistrar {
    /// Declare a general entity type (vanilla's
    /// `EntityType` builder, NeoForge's `RegisterEvent`): a bare `path` uses
    /// this mod's namespace (`robot` of `mymod` is `mymod:robot`), while an
    /// explicit valid `namespace:path` keeps its namespace. Supply its category, its
    /// finite `width` and `height` in blocks, its passenger attachment, its save and
    /// summon policy, whether it is pickable, whether it is fire immune
    /// (`EntityType.Builder.fireImmune`), its signed integer tracking distance and
    /// update interval, its payload schema version and the Minecraft feature flags
    /// (`FeatureFlag`) it requires (`EntityType.Builder.requiredFeatures`).
    /// A `tracking_chunks` value of zero keeps instances in server simulation
    /// without pairing them to clients.
    ///
    /// Returns the type's registered [`EntityTypeKey`](crate::EntityTypeKey), the same key
    /// `r.entity_type_key` resolves for that id.
    ///
    /// Pass `false` for vanilla's plain `Entity.isPickable` default. Pass `true`
    /// to let the player's crosshair target the declared box for use and attack.
    /// This does not make the box solid or give it a middle-click item.
    /// Pass `false` for `fire_immune` unless the type should never burn (vanilla's builder
    /// default). Instances of an immune type read `fire_immune` as `true` and are never on fire.
    /// `piston_push_reaction` defaults to vanilla's `PushPull` when omitted (`None`).
    ///
    /// `passenger_attachment` is the finite `[x, y, z]` passenger point in vehicle-local
    /// blocks, rotated with the vehicle's yaw. `None` uses `[0.0, height, 0.0]`.
    ///
    /// Every flag in `required_features` must be enabled in a world (`EntityType.isEnabled`)
    /// for instances of the type to spawn or load there. Mod dependencies belong in
    /// `sunrise-mod.toml`, not `required_features`.
    ///
    /// Registration is attributed to the caller. The declaring mod and any package
    /// serving the namespace through that mod must be `side = "both"`.
    ///
    /// A malformed ID, a duplicate of any registered entity type (including vanilla),
    /// a non-finite dimension or attachment, or a declaration after the registry froze
    /// refuses, naming the mod, without panicking. Invalid input is refused, never clamped.
    fn declare_general_entity(&mut self, path: &str, category: GeneralEntityCategory, width: f64, height: f64, passenger_attachment: Option<[f64;3]>, save_policy: GeneralSavePolicy, summonable: bool, pickable: bool, fire_immune: bool, piston_push_reaction: Option<crate::PushReaction>, tracking_chunks: i32, update_interval: i32, payload_version: u16, required_features: &[crate::FeatureFlag], ) -> Result<crate::EntityTypeKey, GeneralEntityRegistrationError>;
}
```
