# Registro: `crafting_recipes`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/crafting_recipes.rs`

An owned, untrimmed crafting grid. Cells are row-major; empty cells are None.

```rust
pub struct CraftingGrid {
    /// Grid width in cells.
    pub width: u32,
    /// Grid height in cells.
    pub height: u32,
    /// Exactly width times height cells.
    pub cells: Vec<Option<crate::ItemStack>>,
}
```

#### Métodos de `CraftingGrid`

- Retain the row-major cells when their count equals the checked area. A zero
  ```rust
  pub fn new(width: u32, height: u32, cells: Vec<Option<crate::ItemStack>>, ) -> Result<Self, String>;
  ```
The frozen loop view plus the engine's stack-aware default for each input cell.
Only `remaining_items` receives this view. [`LoopContext::items_in_tag`](crate::LoopContext::items_in_tag)
borrows this generation's bound item order; a default remainder is an owned stack and may
allocate for component data. Reads perform no file I/O.

```rust
pub trait CraftingRemainders: crate::LoopContext {
    /// Default remainder for this row-major input cell's original pre-take stack,
    /// components included.
    /// Empty or out-of-range cells, and items without a remainder, answer None.
    /// This is the server's default rule including crafting_remainder Parts; client prediction
    /// uses its existing data-only default and accepts the server's correction.
    fn default_remainder(&self, cell: u32) -> Option<crate::ItemStack>;
}
```

A mod's JSON crafting serializer and pure matching callbacks.

Use `register_crafting_recipe_serializer` in `Hooks::register`. The loader
retains each decoded value with its owning serializer for the recipe generation.
The value stays in process and needs no `Wire` implementation. Refuse invalid
inputs through the callback's return value rather than panicking.

```rust
pub trait CraftingRecipeKind: Send + Sync + 'static {
    /// Mod-owned recipe data decoded once per generation and borrowed by callbacks.
    type Value: Send + Sync + 'static;
    /// Decode a recipe JSON object with its `type` field removed.
    /// Return an error to skip a malformed recipe without refusing other files.
    fn decode(&self, json: &str) -> Result<Self::Value, String>;
    /// Write an equivalent JSON object for Sunrise client synchronization.
    /// The game supplies the registered serializer ID as `type` and applies the packet limits.
    /// Return `Err` to omit this recipe without disabling the writer. A panic disables this
    /// serializer's writer for the session and reports the mod by name.
    fn write(&self, value: &Self::Value) -> Result<String, String>;
    /// Whether this value matches the owned grid snapshot. The context reads the
    /// owning frozen resource generation; unavailable tags should not match.
    fn matches(&self, context: &dyn crate::LoopContext, value: &Self::Value, grid: CraftingGrid, ) -> bool;
    /// Assemble the result after a successful match. Counts must be 1 through 99;
    /// unknown item keys and larger counts refuse the result.
    /// `context` is an [`ItemIdLookup`](crate::ItemIdLookup), so the result can carry item
    /// NBT through [`ItemStack::to_nbt`](crate::ItemStack::to_nbt) and
    /// [`ItemStack::from_nbt`](crate::ItemStack::from_nbt) without a game host.
    fn assemble(&self, context: &dyn crate::LoopContext, value: &Self::Value, grid: CraftingGrid, ) -> Option<crate::ItemStack>;
    /// One remainder per input cell; None uses the default item remainders.
    /// Asked once per server take, with the grid before consumption. Each count must
    /// be 1 through 99. An invalid key, count or vector length uses defaults.
    fn remaining_items(&self, context: &dyn CraftingRemainders, value: &Self::Value, grid: CraftingGrid, ) -> Option<Vec<Option<crate::ItemStack>>>;
}
```

Engine-owned registration of a recipe serializer.

```rust
pub struct RegisteredRecipeSerializer(Arc<dyn RecipeDecoder>);
```

#### Métodos de `RegisteredRecipeSerializer`

- Bind the native serializer to the declaring mod and the registry's validated ID.
  ```rust
  pub fn bind(self, owner: &'static str, index: usize, id: &str) -> InstalledRecipeSerializer;
  ```
Engine-owned serializer and its bound write callback.

```rust
pub struct InstalledRecipeSerializer {
    decoder: Arc<dyn RecipeDecoder>,
    writer: RetainedCallback,
}
```

#### Métodos de `InstalledRecipeSerializer`

- Decode a compact JSON object whose type field the loader has removed.
  ```rust
  pub fn decode(&self, json: &str) -> Result<LoadedCraftingRecipe, String>;
  ```
Engine-owned dispatch to one loaded recipe and its owning serializer.

```rust
pub struct LoadedCraftingRecipe {
    recipe: Arc<dyn RecipeDispatch>,
    writer: RetainedCallback,
}
```

#### Métodos de `LoadedCraftingRecipe`

- Write the retained value for synchronization, or skip it when shared dispatch refused
  ```rust
  pub fn write(&self) -> Result<Option<String>, String>;
  ```
- Test the retained value against the grid snapshot.
  ```rust
  pub fn matches(&self, context: &dyn crate::LoopContext, grid: CraftingGrid) -> bool;
  ```
- Assemble the result for this recipe.
  ```rust
  pub fn assemble(&self, context: &dyn crate::LoopContext, grid: CraftingGrid, ) -> Option<crate::ItemStack>;
  ```
- Return custom remainders for the pre-take grid, or request defaults.
  ```rust
  pub fn remaining_items(&self, context: &dyn CraftingRemainders, grid: CraftingGrid, ) -> Option<Vec<Option<crate::ItemStack>>>;
  ```
#### Métodos de `dyn`

- Register a crafting kind once at startup. Bare names use the declaring mod's
  ```rust
  pub fn register_crafting_recipe_serializer<K: CraftingRecipeKind>(&mut self, name: &str, kind: K, );
  ```
Startup operations for crafting and read-only recipe serializers.

```rust
pub trait RecipeSerializersRegistrar {
    /// Register the engine's native serializer owner for a recipe type.
    /// Mods use `register_crafting_recipe_serializer` or `register_read_only_recipe_serializer`
    /// on `dyn Registrar` to supply a typed implementation.
    fn add_recipe_serializer(&mut self, name: &str, recipe_type: &str, handler: RegisteredRecipeSerializer, );
    /// Declare a namespaced read-only recipe type.
    fn register_recipe_type(&mut self, name: &str);
}
```
