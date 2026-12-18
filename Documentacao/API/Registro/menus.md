# Registro: `menus`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/menus.rs`

Whether `menu` has a registered screen factory.

```rust
pub fn has_menu_screen_factory(menu: &str) -> bool;
```

Build a window's screen. The outer option distinguishes an unregistered factory
from one that declined or was refused. The returned instance is not part of registration.

```rust
pub fn create_menu_screen(host: &dyn crate::ClientHost, open: crate::MenuScreenOpen<'_>, ) -> Option<(&'static str, Result<Option<OwnedMenuScreen>, String>)>;
```

Whether the Parts attached to the menu type `menu` subscribe to `hook`; the game
asks once when a menu opens, so a menu with none skips the hook while it is open.

```rust
pub fn menu_listens(hook: HookId, menu: &str) -> bool;
```

#### Métodos de `dyn`

- Attach gameplay behavior to `menu`: a mod's, or one of vanilla's that
  ```rust
  pub fn menu_part<P: MenuPart>(&mut self, menu: &str, part: P);
  ```
Registrar operations for menus.

```rust
pub trait MenusRegistrar {
    /// Register one client constructor for a namespaced menu type, matching NeoForge's
    /// `RegisterMenuScreensEvent.register` and vanilla's `MenuScreens.SCREENS`.
    /// Any mod may register a factory for a custom menu type (including another mod's
    /// or a non-built-in `minecraft:*` menu type). Built-in vanilla menu types that
    /// already have a screen in `MenuScreens.SCREENS` and duplicate registrations for
    /// the same menu type refuse installation, even if the error is ignored.
    /// To customize a stock layout (such as a hopper), declare a distinct mod
    /// menu type with the same slots and open it from your block.
    /// The factory builds a fresh screen on the client for each opening. The
    /// window owns its callbacks and local slot moves until close or replacement.
    /// If a custom menu lacks a factory when it opens, the client warns and leaves its current menu unchanged.
    /// A package with a factory cannot declare `side = "server"`.
    fn register_menu_screen(&mut self, menu: &str, factory: Arc<dyn crate::MenuScreenFactory>, ) -> Result<(), String>;
    /// Declare this menu's book, authoritative recipe type and destination roles.
    /// `menu` and `recipe_type` must both pass [`crate::Identifier::parse_namespaced`]:
    /// both the namespace and the path must be explicit and nonempty (slash-separated paths
    /// are accepted; whitespace is never trimmed).
    /// The menu remains content-owned; loading checks these roles against its
    /// actual container slots and crafting declaration. A [`crate::RecipeBookLayout::Mod`]
    /// layout declares no static roles and answers recipe clicks through
    /// `MenuPart::recipe_book_place` by setting [`crate::RecipeBookPlacement`].
    /// To show this menu, register a factory with [`Self::register_menu_screen`]
    /// whose layout sets [`crate::MenuScreenLayout::recipe_book`] to this `book`.
    /// Content can load without the factory. The client checks for it when the
    /// menu opens and validates geometry when the factory constructs the screen. The
    /// declaring mod owns the screen's presentation callbacks and slot controls.
    /// Placement availability depends on the connection's negotiated custom-book
    /// capability and current opening, not client brand.
    /// This does not turn display candidates into ingredient predicates.
    /// Built-in menus, unknown books, duplicate menus or malformed roles
    /// refuse installation, even when the caller ignores the error.
    fn menu_recipe_book(&mut self, menu: &str, book: &crate::RecipeBookTypeKey, recipe_type: &str, layout: crate::RecipeBookLayout, ) -> Result<(), String>;
    /// Attach `part`, of kind `kind`, to the menu type `menu`.
    fn attach_menu_part(&mut self, menu: &str, kind: &'static str, part: Arc<dyn MenuPart>);
}
```
