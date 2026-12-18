# `VanillaKeyMappingRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A resolved vanilla key mapping for one running client.

Resolve it with [`vanilla_key_mapping`](crate::prelude::ClientInputClientHost::vanilla_key_mapping)
in `client_setup`. Keep it across rebinding, options replacement, and screen or world changes.
A different client refuses it with [`MappingError::Stale`]; resolve the saved mapping name
against that client. Persist the name, not this handle.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: binding, click, is_down, physical_down, set_down, translated_key_message

### `binding`

Side: client.
The current binding name (`key.keyboard.w`, `key.mouse.left`, or
`key.keyboard.unknown` when unbound), borrowed for the life of the host borrow.
Reads through a foreign client return [`MappingError::Stale`]; an unavailable
backend returns [`MappingError::Unavailable`].

```rust
pub fn binding(self, host: &dyn ClientHost) -> Result<&str, MappingError>;
```

### `click`

Side: client.
Adds one click to any resolved vanilla mapping (`KeyMapping.click`), without holding it.
In a world, an attack, use or pick click acts on a subsequent client tick, through the
checks of `startAttack` and `startUseItem` (the miss cooldown, busy hands, the item and
the target under the crosshair), sending the same packets as the player's own click.
Inventory and screen-opening mappings select a hotbar slot, drop an item, open the
inventory, swap hands or open chat only when the keybind tick consumes the click.
With a screen or overlay open the click still counts, but keybinds are not polled.
`interaction_key_mapping_triggered` fires at the action as for
the player's click; `key_mapping_pre` is not asked.

Attack, use, pick, inventory, swap-hands and drop clicks drain completely on the client
tick (`while (key.consumeClick())`), with no fixed per-tick or queue-length cap. Each
hotbar key keeps its own click counter and a selection drain consumes one click per key
in order from key 1 to key 9 (`if (keyHotbarSlots[i].consumeClick())`), so the highest
key clicked wins and further clicks wait for later drains.

Refusals are as for [`VanillaKeyMappingRef::set_down`].

```rust
pub fn click(self, host: &mut dyn ClientHost) -> Result<(), MappingError>;
```

### `is_down`

Side: client.
The logical held state (`KeyMapping.isDown`) of any resolved vanilla mapping, including
controller input, toggles and logical overrides.
Stale and unavailable handles are refused as for [`VanillaKeyMappingRef::binding`].

```rust
pub fn is_down(self, host: &dyn ClientHost) -> Result<bool, MappingError>;
```

### `physical_down`

Side: client.
Whether the current binding's key or mouse button is physically down. Ignores
toggles, conflict context, modifiers and logical overrides. False when the binding
has no physical key or button. Stale and unavailable handles are refused as for
[`VanillaKeyMappingRef::binding`].

```rust
pub fn physical_down(self, host: &dyn ClientHost) -> Result<bool, MappingError>;
```

### `set_down`

Side: client.
Holds any resolved vanilla mapping down or lets it go (`KeyMapping.setDown`), without
adding a click. For a hold-style mapping this replaces its logical state until the next
input for that mapping. It does not press or release the physical key or add a separate
hold that can outlast its release. Sneak, sprint, attack and use with their toggle option
on flip only on `true`, as `ToggleKeyMapping.setDown` does.

In a world, the client tick's key step acts on gameplay mappings with all its checks: a
held use repeats every four ticks, and a held attack goes on breaking the block. With a
screen or overlay open this still updates the mapping, but the game does not poll
keybinds. Opening a screen releases the mappings (`KeyMapping.releaseAll`).
`key_mapping_pre` is not asked: it is about physical keys.

An unavailable backend returns [`MappingError::Unavailable`], and a handle from
another client returns [`MappingError::Stale`].

```rust
pub fn set_down(self, host: &mut dyn ClientHost, down: bool) -> Result<(), MappingError>;
```

### `translated_key_message`

Side: client.
Builds the current binding's Controls label on demand (`KeyMapping.getTranslatedKeyMessage`).
An invalid component returns [`MappingError::Label`]; stale and unavailable handles
are refused as for [`VanillaKeyMappingRef::binding`].

```rust
pub fn translated_key_message(self, host: &dyn ClientHost) -> Result<Text, MappingError>;
```
