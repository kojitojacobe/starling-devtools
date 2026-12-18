# Registro: `biome_modifiers`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/biome_modifiers.rs`

A biome modifier declared in code: the declaring mod, its id (`mymod:ruby_ore`) and what it
does. The game applies every declared modifier once, when the world's biome tables build.

```rust
pub struct BiomeModifierDeclaration {
    /// The declaring mod's id, kept separate from the modifier's namespace.
    pub mod_id: String,
    /// The modifier's namespaced id.
    pub id: String,
    /// The biomes it applies to and the change.
    pub modifier: crate::BiomeModifier,
}
```

#### Métodos de `BiomeModifierDeclaration`

- The path the data-file reader knows the modifier by, as if the mod shipped it.
  ```rust
  pub fn file(&self) -> String;
  ```
The biome modifiers mods declared, in registration order (mods in dispatch order).

```rust
pub fn biome_modifier_declarations() -> &'static[BiomeModifierDeclaration];
```

Registrar operations for biome modifiers.

```rust
pub trait BiomeModifiersRegistrar {
    /// Declare a biome modifier `path` (`no_zombies` or `mymod:no_zombies`) in code: a bare name
    /// uses this mod's namespace, while an explicit valid `namespace:path` keeps its namespace.
    /// It performs the same operations as the data files in `data/<ns>/neoforge/biome_modifier/`
    /// (add and remove features, add and remove spawns, add and remove spawn costs) on the biomes
    /// it names.
    /// Code declarations share keys with effective `data/<ns>/neoforge/biome_modifier/` files;
    /// declaring a key that already has an effective file refuses the registration.
    /// The game applies it with the data-file modifiers, once, when the world's tables build:
    /// every addition first, then every removal, then every `ModifyBiome`, each in mod and
    /// registration order. A world
    /// no modifier names generates exactly as before.
    ///
    /// `ModifyBiome` is NeoForge's MODIFY phase: it sets a biome's climate values and effects
    /// colours (`sunrise:modify_biome` in a file).
    /// A modifier naming a biome, feature or entity type the world lacks (another mod's, a
    /// convention tag) is skipped with a line in the log, as a data file is.
    ///
    /// A malformed id, a repeated id, an empty list, a name that is not
    /// namespaced, an unknown generation step, a spawner of weight 0 or with its smallest group
    /// above its largest, a spawn cost that is not finite, and a climate number that is not finite, a colour above
    /// 0xFFFFFF or a temperature modifier other than `none` or `frozen` refuse the mods, naming the mod.
    fn declare_biome_modifier(&mut self, path: &str, modifier: crate::BiomeModifier, ) -> Result<(), crate::BiomeModifierError>;
}
```
