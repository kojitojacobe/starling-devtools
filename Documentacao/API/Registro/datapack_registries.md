# Registro: `datapack_registries`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/datapack_registries.rs`

The datapack registries mods declared.

```rust
pub fn datapack_registry_declarations() -> &'static[DatapackRegistryDeclaration];
```

Registration of mod-owned datapack registries
([`Registrar::declare_datapack_registry`](DatapackRegistriesRegistrar::declare_datapack_registry)).

```rust
pub trait DatapackRegistriesRegistrar {
    /// Declare a datapack registry (NeoForge's `NewDatapackRegistryEvent`): a bare `path`
    /// uses the declaring mod's namespace (`spell` of `example` is `example:spell`),
    /// while a valid explicit `namespace:path` keeps its namespace. The record `fields` an
    /// entry has (scalars, and lists, maps, records and optional fields of them, nested as
    /// deep as the schema says), and how clients receive the entries.
    ///
    /// Entries are JSON files in data packs: entry `addon:fire` of
    /// `example:spell` is `data/addon/example/spell/fire.json`
    /// ([`DatapackRegistryDeclaration::entry_file`]). The game selects the winning
    /// resource before testing its load conditions against the candidate's registry
    /// and tag view. An omitted winner does not expose a lower pack's file. The game
    /// decodes accepted entries against `fields`: an undeclared key, missing required
    /// key or out-of-range value fails the entry. A default never stands in for
    /// invalid data. Transport limits do not apply to local files or candidates.
    ///
    /// Client-only packages cannot declare datapack registries. Server-only
    /// packages may declare [`DatapackRegistrySync::ServerOnly`] and
    /// [`DatapackRegistrySync::Optional`] registries without requiring clients to
    /// install the mod, as long as the package's other content does not require it.
    /// A [`DatapackRegistrySync::Required`] declaration needs a both-side package;
    /// the game refuses the server-only package at load, naming the registry.
    ///
    /// A both-side declarer gets `WrongSide` at registration for a required registry
    /// in a namespace supplied by a server-only package it serves.
    /// Refused, naming the mod: a built-in registry key, a malformed key,
    /// a duplicate (of this mod's or
    /// another's, caught where the declarations join), an empty or repeated
    /// field name, unusable bounds, an optional kind inside a list, map or optional, or a
    /// default that is not a value of its field inside its bounds or whose map names one key
    /// twice, at any depth. Id and reference defaults are normalised at every depth.
    fn declare_datapack_registry(&mut self, path: &str, sync: DatapackRegistrySync, fields: Vec<DatapackField>, ) -> Result<(), DatapackRegistrationError>;
}
```
