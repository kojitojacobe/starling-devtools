# Registro: `settings`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/settings.rs`

Owner-bound settings retained for live access and the client's mod pages.

```rust
pub fn settings() -> &'static[(&'static str, crate::SettingSpec)];
```

The setting `key` mod `mod_id` registered, if any.

```rust
pub fn setting(mod_id: &str, key: &str) -> Option<&'static crate::SettingSpec>;
```

The category mod `mod_id` gave its setting `key`, if any.

```rust
pub fn setting_category(mod_id: &str, key: &str) -> Option<&'static str>;
```

The choice setting and option index that control whether `key` is shown on its mod page.

```rust
pub fn setting_visibility(mod_id: &str, key: &str) -> Option<(&'static str, usize)>;
```

Mint an owner-bound [`SettingKey`](crate::SettingKey) during registration.

```rust
pub fn setting_key(owner: &'static str, slot: usize) -> crate::SettingKey;
```

Resolve an owner-bound [`SettingKey`](crate::SettingKey) to its installed `(owner, spec)`.

```rust
pub fn setting_entry(key: crate::SettingKey, ) -> Option<&'static(&'static str, crate::SettingSpec)>;
```

Resolve an installed `(owner, key)` pair to its minted [`SettingKey`](crate::SettingKey).

```rust
pub fn setting_key_by_name(mod_id: &str, key: &str) -> Option<crate::SettingKey>;
```

What the Mods screen's Config button opens for the mod that registered it
([`SettingsRegistrar::register_config_screen`]; NeoForge's `IConfigScreenFactory`). A
closure is one.

```rust
pub trait ConfigScreenFactory: Send + Sync + 'static {
    /// Config was pressed for this mod on the Mods screen, on the title screen or in a world
    /// (`IConfigScreenFactory.createScreen`). Prepare what your screen shows and return `true`
    /// to open your own screen over the Mods screen, as
    /// [`ClientHost::mod_screen_open`](crate::ClientHost::mod_screen_open) opens it:
    /// `screen_opening` can still cancel or replace it, and closing it (Escape or
    /// `mod_screen_close`) returns to the Mods screen with your mod still selected (the
    /// `parent` NeoForge passes). `false` keeps the Mods screen.
    fn create_screen(&self, host: &dyn crate::ClientHost) -> bool;
}
```

Whether the enabled mod `mod_id` registered a config screen factory.

```rust
pub fn has_config_screen(mod_id: &str) -> bool;
```

Ask mod `mod_id`'s config screen factory whether its screen opens: `None` when it has none,
an error when it panicked (it is not asked again).

```rust
pub fn create_config_screen(host: &dyn crate::ClientHost, mod_id: &str, ) -> Option<Result<bool, String>>;
```

Registrar operations for settings.

```rust
pub trait SettingsRegistrar {
    /// Register a setting (NeoForge's `ModConfigSpec` entries). Called from `Hooks::register`.
    /// Returns an owner-bound [`SettingKey`](crate::SettingKey) used to read and write the setting
    /// on [`ClientHost`](crate::ClientHost) or [`ServerHost`](crate::ServerHost). The client also
    /// shows it on the calling mod's page in Options > Mods. A setting
    /// [`SettingSpec::check`](crate::SettingSpec::check) refuses, or a key the mod registered
    /// already, is not registered and comes back as the error.
    fn register_setting(&mut self, setting: crate::SettingSpec, ) -> Result<crate::SettingKey, crate::SettingError>;
    /// Give a setting the mod registered already a section on its page in Options > Mods:
    /// settings sharing a category are drawn under one heading, in registration order.
    /// Called from `Hooks::register`, after `register_setting` for the same key; a key
    /// the calling mod never registered, or an empty category, is refused.
    fn categorize_setting(&mut self, key: &str, category: &str) -> Result<(), crate::SettingError>;
    /// Show the setting `key` on Options > Mods only when the calling mod's earlier choice
    /// setting `controller` currently has the zero-based option `choice`. Register the controller
    /// before `key`, then call this after both settings are registered. The controller must be a
    /// choice and `choice` one of its options. The setting stays registered and its saved value is
    /// retained while hidden. A later valid call replaces the condition; an invalid call leaves
    /// the previous condition unchanged. Missing keys return `UnknownSetting`; self-reference,
    /// a controller registered after the dependent setting, a non-choice controller, or an
    /// out-of-range choice returns `InvalidVisibility`.
    fn show_setting_when_choice(&mut self, key: &str, controller: &str, choice: usize, ) -> Result<(), crate::SettingError>;
    /// Register the screen the Mods screen's Config button opens for the calling mod
    /// (NeoForge's `IConfigScreenFactory`, registered with `ModContainer.registerExtensionPoint`).
    /// Called from `Hooks::register`. Config then shows for the mod even with no settings, and
    /// opens this screen instead of the settings page. A mod registers one: a second is not
    /// registered and comes back as the error.
    fn register_config_screen(&mut self, factory: Arc<dyn ConfigScreenFactory>, ) -> Result<(), String>;
}
```
