# Registro: `data_maps`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/data_maps.rs`

#### Métodos de `dyn`

- Register a typed data map for a built-in registry (`ItemKey`, `BlockKey`, ...) or a
  ```rust
  pub fn register_data_map<M: DataMap>(&mut self, map: M);
  ```
- Register a by-name data map for a registry that has no typed key (such as a
  ```rust
  pub fn register_data_map_by_name(&mut self, map: RawDataMap);
  ```
Metadata for one engine built-in NeoForge data map (`NeoForgeDataMaps.java`):
mods may read it and never re-register it, and `synced` marks whether it is
advertised and synced over the network (`neoforge:villager_compostables` has no
network codec in NeoForge).

```rust
pub struct BuiltinDataMapSpec {
    /// Target registry identifier (for example `"minecraft:block"`).
    pub registry: &'static str,
    /// Built-in data map identifier (for example `"neoforge:flammable"`).
    pub id: &'static str,
    /// Whether this built-in map is advertised and synced to clients.
    pub synced: bool,
}
```

Single authoritative inventory of NeoForge's 12 built-in data maps.

```rust
pub const BUILTIN_DATA_MAPS: &[BuiltinDataMapSpec] = &[
    BuiltinDataMapSpec {
        registry: "minecraft:block",
        id: "neoforge:flammable",
        synced: true,
    },
```

Look up one built-in NeoForge data map specification from [`BUILTIN_DATA_MAPS`] at compile time.

```rust
pub const fn builtin_data_map(id: &str) -> BuiltinDataMapSpec ;
```

All startup-frozen data maps in the current installed epoch (`TEST_PARTS` first, then
the process-wide `INSTALLED`).

```rust
pub fn installed_data_maps() -> &'static[Arc<RegisteredDataMap>];
```
