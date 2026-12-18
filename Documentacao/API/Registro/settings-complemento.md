# Registro: configurações — `SettingSpec` (toggle, choice, range, color), leitura e escrita

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). A parte "Referência" é extraída do código (comentários oficiais + assinaturas). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/content/mod_settings.rs`, `src/host/config.rs`;
guia: `docs/modding/src/how-to/mod-settings.md`. O `settings.md` gerado não traz `SettingSpec`.

## Os 4 tipos

```rust
use mod_api::{SettingSpec, SettingValue};

SettingSpec::toggle("module.ultimine", "meumod.setting.module.ultimine", true)
SettingSpec::range("ultimine.max_blocks", "meumod.setting.ultimine.max_blocks", 8.0, 256.0, 8.0, 64.0) // min, max, passo, padrão
SettingSpec::choice("ultimine.key_mode", "meumod.setting.ultimine.key_mode",
                    ["meumod.key_mode.hold", "meumod.key_mode.toggle"], 0)  // opções = chaves de tradução; padrão = índice
SettingSpec::color("hud.color", "meumod.setting.hud.color", 0xFFDD55)
    .tooltip("meumod.setting.hud.color.tooltip") // qualquer um aceita tooltip
```

Registrar no hook `register`: `let key = registrar.register_setting(spec)?;` (guarde o
`SettingKey`) e, para agrupar no menu, `registrar.categorize_setting("ultimine.max_blocks",
"meumod.setting.category.ultimine")`. Chave: `a-z 0-9 _ - .`.

## Ler e escrever (qualquer lado)

| Leitura | Escrita |
|---|---|
| `host.setting_bool(key) -> Result<bool, _>` | `host.set_setting(key, SettingValue::Toggle(b))` |
| `host.setting_choice(key) -> Result<u32, _>` (índice) | `host.set_setting(key, SettingValue::Choice(i))` |
| `host.setting_f64(key) -> Result<f64, _>` | `host.set_setting(key, SettingValue::Range(x))` |
| `host.setting_color(key)` | `host.set_setting(key, SettingValue::Color(rgb))` |

- `set_setting` valida, grava, atualiza o menu (Options > Mods) e chama o hook `setting_changed`.
  `Ok(false)` = já era esse valor. Erros: `Unavailable`, `UnknownKey`, `WrongKind`, fora dos limites.
- Cada lado lê o **seu** valor: num servidor dedicado, as regras do jogo seguem a config do
  servidor; teclas e HUD, a do cliente.
- Leitura que falha: use o padrão (`.unwrap_or(default)`).
- Exemplo real: a forma do Ultimine (Utilities) é um `choice`; a tecla N grava com `set_setting`
  e o menu mostra a mesma forma.

## Referência (extraída do código)

### `toggle`

An on/off setting.

```rust
pub fn toggle(key: impl Into<String>, label: impl Into<String>, default: bool) -> Self;
```

### `choice`

One of `options` (translation keys), `default` being an index into them.

```rust
pub fn choice<S: Into<String>>(key: impl Into<String>, label: impl Into<String>, options: impl IntoIterator<Item = S>, default: usize) -> Self;
```

### `range`

A number from `min` to `max` in steps of `step`.

```rust
pub fn range(key: impl Into<String>, label: impl Into<String>, min: f64, max: f64, step: f64, default: f64) -> Self;
```

### `color`

A colour, `0xRRGGBB`.

```rust
pub fn color(key: impl Into<String>, label: impl Into<String>, default: u32) -> Self;
```

### `tooltip`

Sets the tooltip's translation key.

```rust
pub fn tooltip(mut self, tooltip: impl Into<String>) -> Self;
```

### `check`

Whether the registrar takes it: the key's form, a label, and a kind whose default fits.

```rust
pub fn check(&self) -> Result<(), SettingError>;
```

### `default_value`

The default value.

```rust
pub fn default_value(&self) -> SettingValue;
```

### `read`

The value kept as `stored` (see [`SettingSpec::store`]), or the default when nothing is kept, or when what is kept isn't a value of this setting (another kind, out of range).

```rust
pub fn read(&self, stored: Option<&str>) -> SettingValue;
```

### `store`

How `value` is kept: the text [`SettingSpec::read`] gives back. None when `value` isn't one of this setting's (another kind, out of range).

```rust
pub fn store(&self, value: SettingValue) -> Option<String>;
```

