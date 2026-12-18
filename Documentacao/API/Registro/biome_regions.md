# Registro: `biome_regions`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/biome_regions.rs`

A biome region declared in code: the declaring mod, the region's id (`mymod:highlands`) and
the region. The game writes the declared regions into a new world's saved layout.

```rust
pub struct BiomeRegionDeclaration {
    /// The declaring mod's id: the first key of the regions' order.
    pub mod_id: String,
    /// The region's namespaced id: the second key of the regions' order.
    pub id: String,
    /// The dimension, weight and points.
    pub region: crate::BiomeRegion,
}
```

#### Métodos de `BiomeRegionDeclaration`

- Build a declaration record; the registrar validates and qualifies actual registrations.
  ```rust
  pub fn new(mod_id: String, id: String, region: crate::BiomeRegion) -> Self;
  ```
The biome regions mods declared, sorted by declaring mod id, then region id: the same mods
give the same list whatever order they load in.

```rust
pub fn biome_region_declarations() -> &'static[BiomeRegionDeclaration];
```

Registrar operations for biome regions.

```rust
pub trait BiomeRegionsRegistrar {
    /// Declare a biome region `path` (`highlands` or `namespace:highlands`): the mod's own biomes,
    /// laid out by climate in `region.points`, in a share of the Overworld or the Nether set by
    /// `region.weight` against vanilla's whole layout at 10. Each area belongs to one region,
    /// and the nearest-point search runs among that region's points only, so a region never
    /// competes with another's points.
    ///
    /// A bare `path` uses the declaring mod's namespace, while an explicit valid `namespace:path`
    /// keeps its namespace; the declaring mod stays recorded separately as the region's owner.
    /// The declared weight is the default a new world records; a world's saved layout, not the
    /// mod, decides its regions from then on, and an existing world takes a new or changed
    /// region only when its owner opts in. Regions are ordered by declaring mod id, then
    /// region id.
    ///
    /// A malformed or repeated id, a dimension other than `minecraft:overworld` or
    /// `minecraft:nether`, a weight of 0 or above `i32::MAX`, no points, or a point with no
    /// biome, an interval outside -2 to 2 or inverted, or an offset outside 0 to 1 refuses the
    /// mods, naming the mod. Biome existence and ownership are not checked here; world setup
    /// must resolve names and refuse missing biomes.
    fn declare_biome_region(&mut self, path: &str, region: crate::BiomeRegion, ) -> Result<(), crate::BiomeRegionError>;
}
```
