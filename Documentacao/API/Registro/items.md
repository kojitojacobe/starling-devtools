# Registro: `items`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/items.rs`

Client-only main-hand input. Capturing it does not make the player use or block with the
item. For ordinary item use on both sides, use [`ItemPart::use_item`] and
[`ItemPart::release_using`]. Register one owner for an item with
[`ItemsRegistrar::register_client_item_use`].

While the same item kind stays in the active hotbar slot (0–8), each tick and release
rebinds the stack to the live slot contents (matching `LivingEntity.updatingUsingItem` and
`LivingEntity.releaseUsingItem`). If the slot is emptied or replaced by a different item
kind, [`Self::on_stop_using`] receives the last valid stack of the captured item kind.
Track the capture in these callbacks, not through the living-item use reads.
A disabled owner receives no callbacks.

```rust
pub trait ClientItemUseBehavior: Send + Sync + 'static {
    /// Consume a main-hand use input before the client handles the crosshair target.
    fn use_item(&self, host: &mut dyn ClientHost, stack: &ItemStack, slot: u32);
    /// Run on input release (including keybinds that open a screen and release key mappings,
    /// matching `Minecraft.handleKeybinds`) while the same item kind is still selected in the
    /// active slot and the player can still use it. The game clears the capture before calling
    /// this. `ticks_held` counts elapsed held ticks.
    fn release_using(&self, _host: &mut dyn ClientHost, _stack: &ItemStack, _slot: u32, _ticks_held: u32, );
    /// Clean up after [`Self::release_using`] on a valid release, or on its own when the
    /// capture resets (for example, when the player switches slots, replaces the item kind,
    /// dies or disconnects). The game clears the capture before the end callbacks.
    /// `ticks_held` counts elapsed held ticks.
    fn on_stop_using(&self, _host: &mut dyn ClientHost, _stack: &ItemStack, _slot: u32, _ticks_held: u32, );
}
```

The bound owner of client input for a canonical item id, if registered.

```rust
pub fn client_item_use(item: &str, ) -> Option<(usize, &'static str, Arc<dyn ClientItemUseBehavior>)>;
```

A tooltip appender a mod registered, as the game reads it ([`tooltip_appenders`]).

```rust
pub struct TooltipAppenderPart {
    pub(crate) mod_id: &'static str,
    pub(crate) mod_index: usize,
    pub(crate) component: Box<str>,
    pub(crate) placement: crate::TooltipPlacement,
    pub(crate) appender: Arc<dyn crate::TooltipAppender>,
    /// How many [`VANILLA_TOOLTIP_COMPONENTS`](crate::VANILLA_TOOLTIP_COMPONENTS) come before it
    /// in the sorted order.
    pub(crate) slot: usize,
}
```

#### Métodos de `TooltipAppenderPart`

- The data component whose stacks it is asked about.
  ```rust
  pub fn component(&self) -> &str;
  ```
- Where its lines go among the other components' lines.
  ```rust
  pub fn placement(&self) -> &crate::TooltipPlacement;
  ```
- The appender that adds the lines.
  ```rust
  pub fn appender(&self) -> &dyn crate::TooltipAppender;
  ```
- How many vanilla tooltip components' lines come before its lines: its lines follow
  ```rust
  pub fn slot(&self) -> usize;
  ```
- Whether its mod is enabled.
  ```rust
  pub fn enabled(&self) -> bool;
  ```
The tooltip appenders the mods registered, in the order their lines go (see
[`TooltipPlacement`](crate::TooltipPlacement)).

```rust
pub fn tooltip_appenders() -> &'static[TooltipAppenderPart];
```

What answers an item capability for one item: given where the stack lives, its handler, or
none to leave it to the next provider. A closure is one.

```rust
pub trait ItemCapabilityProvider<T: ?Sized>: Send + Sync {
    /// The handler for the stack at `at`, or none.
    fn provide(&self, host: &mut dyn ServerHost, at: &ItemPlace) -> Option<Box<T>>;
}
```

An item capability provider, as the registrar keeps it.

```rust
pub type ItemProvider<T> = dyn ItemCapabilityProvider<T>;
```

An item registration request that the loaded item registry cannot resolve.

```rust
pub struct ItemKeyError {
    /// The requesting mod.
    pub mod_id: &'static str,
    /// The canonical requested item id.
    pub id: String,
}
```

#### Métodos de `dyn`

- Attach `part` to every item in tag `tag` (`minecraft:axes`, without `#`).
  ```rust
  pub fn item_part_tag<P: ItemPart>(&mut self, tag: &str, part: P);
  ```
- Attach `part` to item `item` (`mymod:wrench`).
  ```rust
  pub fn item_part<P: ItemPart>(&mut self, item: crate::ItemKey, part: P);
  ```
- Answer item capability `key` for item `item` (`mymod:backpack`) with `provider`, which
  ```rust
  pub fn item_capability<T: ?Sized + 'static>(&mut self, key: &ItemCapabilityKey<T>, item: &str, provider: impl Fn(&mut dyn ServerHost, &ItemPlace) -> Option<Box<T>>+ Send + Sync + 'static, );
  ```
- `item_capability`, asked ahead of the game's own provider.
  ```rust
  pub fn item_capability_before_game<T: ?Sized + 'static>(&mut self, key: &ItemCapabilityKey<T>, item: &str, provider: impl Fn(&mut dyn ServerHost, &ItemPlace) -> Option<Box<T>>+ Send + Sync + 'static, );
  ```
Whether this item's resolved Parts subscribe to `hook`, before stack conversion.

```rust
pub fn item_listens(hook: HookId, id: &str) -> bool;
```

Registrar operations for items.

```rust
pub trait ItemsRegistrar {
    /// Request an item by registry id, validated after all declarations.
    fn item_key(&mut self, id: &str) -> crate::ItemKey;
    /// Register the sole client input behavior for `item` in [`crate::Hooks::register`]. An
    /// enabled owner consumes main-hand use input before crosshair handling, without sending a
    /// use or release packet. This intercepts only main-hand input; it does not enter ordinary
    /// item use or blocking state on either side. Any registered item may be used; a second
    /// registration for the same item refuses startup, even from the same mod.
    fn register_client_item_use(&mut self, item: crate::ItemKey, behavior: Arc<dyn ClientItemUseBehavior>, );
    /// Attach `part`, of kind `kind`, to item `item`.
    fn attach_item_part(&mut self, item: crate::ItemKey, kind: &'static str, part: Arc<dyn ItemPart>, );
    /// Attach `part`, of kind `kind`, to every item in tag `tag`.
    fn attach_item_part_tag(&mut self, tag: &str, kind: &'static str, part: Arc<dyn ItemPart>);
    /// Answer item capability `name` for item `item` with `provider`; mods reach it through
    /// `item_capability`.
    fn provide_item_capability(&mut self, name: &'static str, item: &str, before_game: bool, provider: NativeCapabilityProvider, );
    /// Read and write the item places `ItemPlace::Mod { provider: name, .. }` with `provider`,
    /// as an accessory mod exposes its slots. One provider a name.
    fn place_provider(&mut self, name: &'static str, provider: Arc<dyn PlaceProvider>);
    /// Register `appender` as the lines data component `component` (`mymod:charge`) adds to a
    /// stack's tooltip, where `placement` puts them (NeoForge's `RegisterTooltipAppendersEvent`).
    /// Only this mod's appender is asked, for a stack that carries the component and whose
    /// tooltip shows it, and only while the mod is enabled. As NeoForge's event, one appender a
    /// component: a component id that isn't namespaced, one the game or an earlier appender
    /// already adds lines for, a `Before`/`After` anchor that is neither a vanilla tooltip
    /// component nor registered by an appender, or anchors that form a cycle, refuse the mods
    /// at startup, naming them.
    fn register_tooltip_appender(&mut self, component: &str, placement: crate::TooltipPlacement, appender: Arc<dyn crate::TooltipAppender>, );
}
```
