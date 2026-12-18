# Registro: `entities`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/entities.rs`

What answers an entity capability for one entity type: given the entity and the lookup's
context (its [`EntityCapabilityKey`]'s `C`), its handler, or none to leave it to the next
provider. A closure is one.

```rust
pub trait EntityCapabilityProvider<T: ?Sized, C>: Send + Sync {
    /// The handler for `entity`, asked with `context`, or none.
    fn provide(&self, host: &mut dyn ServerHost, entity: EntityRef, context: C) -> Option<Box<T>>;
}
```

An entity capability provider, as the registrar keeps it.

```rust
pub type EntityProvider<T, C = ()> = dyn EntityCapabilityProvider<T, C>;
```

Whether any mod registered a provider for this typed capability, for any entity type.
The game's own lookups skip work when no mod registered one.

```rust
pub fn has_entity_providers<T: ?Sized + 'static, C: 'static>(key: &EntityCapabilityKey<T, C>, ) -> bool;
```

The providers mods registered for `key` and the type of `entity`, for the game's own
lookups (a hopper's): none where no mod registered one, so a vanilla container entity's
lookup costs one table check and allocates nothing, and the game needn't work out its own
answer. [`EntityProviders::ask`] then asks them, as the game's lookups for block entities do.

```rust
pub fn entity_providers<T: ?Sized + 'static, C: Copy + 'static>(key: &EntityCapabilityKey<T, C>, host: &dyn Host, entity: EntityRef, context: C, ) -> Option<EntityProviders<T, C>>;
```

An entity's providers of one capability ([`entity_providers`]).

```rust
pub struct EntityProviders<T: ?Sized + 'static, C: 'static> {
    pub(crate) parts: &'static [CapabilityPart<NativeCapabilityProvider>],
    pub(crate) entity: EntityRef,
    pub(crate) context: C,
    pub(crate) handler: PhantomData<fn() -> Box<T>>,
}
```

#### Métodos de `dyn`

- Attach `part` to the entity type `entity` (`minecraft:zombie`): its
  ```rust
  pub fn entity_part<P: EntityPart>(&mut self, entity: &str, part: P);
  ```
- [`Self::entity_part`] for a Part with typed state (`EntityPartState`): each entity
  ```rust
  pub fn entity_part_with_state<P: crate::EntityPartState>(&mut self, entity: &str, part: P, ) -> Result<(), crate::EntityPartStateError>;
  ```
- Answer entity capability `key` for entity type `kind` (`mymod:robot`,
  ```rust
  pub fn entity_capability<T: ?Sized + 'static, C: 'static>(&mut self, key: &EntityCapabilityKey<T, C>, kind: &str, provider: impl Fn(&mut dyn ServerHost, EntityRef, C) -> Option<Box<T>>+ Send + Sync + 'static, );
  ```
- `entity_capability`, asked ahead of the game's own provider,
  ```rust
  pub fn entity_capability_before_game<T: ?Sized + 'static, C: 'static>(&mut self, key: &EntityCapabilityKey<T, C>, kind: &str, provider: impl Fn(&mut dyn ServerHost, EntityRef, C) -> Option<Box<T>>+ Send + Sync + 'static, );
  ```
Registrar operations for entities.

```rust
pub trait EntitiesRegistrar {
    /// Attach `part`, of kind `kind`, to the entity type `entity`
    /// (`minecraft:zombie`, `mymod:golem`): its `register_goals` runs at every
    /// `Mob` construction of that type, and its `general_entity_tick` for one
    /// general row's authoritative tick (#792).
    fn attach_entity_part(&mut self, entity: &str, kind: &'static str, part: Arc<dyn EntityPart>);
    /// Record the state declaration of entity Part `part` on entity type `entity`, or refuse
    /// it (as the mod's registration refusal too): see `PartStateDeclaration::check` and
    /// `PartStateRefusal::StaleKey`. Mods reach it through `entity_part_with_state`.
    fn declare_entity_part_state(&mut self, entity: &str, part: &'static str, declaration: crate::PartStateDeclaration, ) -> Result<(), crate::EntityPartStateError>;
    /// Answer entity capability `name` for entity type `kind` with `provider`; mods reach it
    /// through `entity_capability`.
    fn provide_entity_capability(&mut self, name: &'static str, kind: &str, before_game: bool, provider: NativeCapabilityProvider, );
}
```
