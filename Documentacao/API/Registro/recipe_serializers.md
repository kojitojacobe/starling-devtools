# Registro: `recipe_serializers`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/recipe_serializers.rs`

A JSON serializer for a separately registered recipe type that the mod reads.

Use `register_read_only_recipe_serializer` in `Hooks::register`. The game
publishes the source JSON through `recipes_of_type` and never matches it.
The loader retains each decoded value with its owning serializer for the
recipe generation. The value stays in process and needs no `Wire` implementation.

```rust
pub trait RecipeSerializer: Send + Sync + 'static {
    /// Mod-owned recipe data decoded once per generation and borrowed when writing JSON.
    type Value: Send + Sync + 'static;
    /// Decode a recipe JSON object with its `type` field removed.
    /// Return an error to skip a malformed recipe without refusing other files.
    fn decode(&self, json: &str) -> Result<Self::Value, String>;
    /// Write an equivalent JSON object for Sunrise client synchronization.
    /// The game supplies the registered serializer ID as `type` and applies the packet limits.
    /// Return `Err` to omit this recipe without disabling the writer. A panic disables this
    /// serializer's writer for the session and reports the mod by name.
    fn write(&self, value: &Self::Value) -> Result<String, String>;
}
```

#### Métodos de `dyn`

- Register a serializer for an independently declared read-only recipe type.
  ```rust
  pub fn register_read_only_recipe_serializer<S: RecipeSerializer>(&mut self, name: &str, recipe_type: &str, serializer: S, );
  ```
- Register an object-preserving JSON serializer for a mod-read machine recipe type.
  ```rust
  pub fn register_raw_recipe_serializer(&mut self, name: &str, recipe_type: &str);
  ```