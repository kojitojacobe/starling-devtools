# `ModKeyMappingRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A resolved mod key mapping in the current client's registration roster.

Resolve it with [`mod_key_mapping`](crate::prelude::ClientInputClientHost::mod_key_mapping)
after registration, usually in `client_setup`. Rebinding, resetting and changing screens do not
invalidate it. If the client or its ordered registration roster is replaced, discard the stale
handle and resolve again. Persist the owner and id, not this handle.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: binding, consume_click, is_down, reset_binding, set_binding, translated_key_message

### `binding`

Side: client.
Lends the current binding name and returns its saved or default modifiers. The name is
borrowed for the host borrow. A replaced client or roster returns [`ModKeyRefusal::Stale`];
an unavailable backend returns [`ModKeyRefusal::Unavailable`].

```rust
pub fn binding(self, host: &dyn ClientHost) -> Result<(&str, ClientModifiers), ModKeyRefusal>;
```

### `consume_click`

Side: client.
Takes one pending click (`KeyMapping.consumeClick`), returning `false` if none remain.
Reads and decrements the raw `KeyMapping` click count without clearing or suppressing
it when a screen is open. Physical presses, auto-repeats and mouse presses add clicks
when no screen is open and the mapping's context and modifiers are active; window and
control-socket input count alike, and opening a screen or overlay drops pending clicks
via `KeyMapping.releaseAll`.
Refusals are as for [`ModKeyMappingRef::binding`].

```rust
pub fn consume_click(self, host: &mut dyn ClientHost) -> Result<bool, ModKeyRefusal>;
```

### `is_down`

Side: client.
Whether the mapping is held (`KeyMapping.isDown`): its raw held state is true and its
conflict context and bound modifiers are active. Opening a screen or overlay clears
held state via `KeyMapping.releaseAll`; this read does not add an extra screen-open
suppression beyond the mapping's conflict context.
Refusals are as for [`ModKeyMappingRef::binding`].

```rust
pub fn is_down(self, host: &dyn ClientHost) -> Result<bool, ModKeyRefusal>;
```

### `reset_binding`

Side: client.
Restores the declared default key and modifiers as Controls' Reset does and saves
`sunrise-mods.txt`. Refusals are as for [`ModKeyMappingRef::set_binding`], except this
operation has no key or modifier arguments to validate.

```rust
pub fn reset_binding(self, host: &mut dyn ClientHost) -> Result<(), ModKeyRefusal>;
```

### `set_binding`

Side: client.
Binds the mapping to `key` (`key.keyboard.z`, `key.mouse.left`, or `key.keyboard.unknown`
for none) with shift, control and alt modifiers, as Controls does. A modifier bound to
itself is the key, not a modifier held with itself. The new binding answers from the next
input and is saved to `sunrise-mods.txt`. Any mod can rebind any registered mapping.
In addition to the refusals of [`ModKeyMappingRef::binding`], returns
[`ModKeyRefusal::UnknownKey`] or [`ModKeyRefusal::UnknownModifiers`]. No refusal changes it.

```rust
pub fn set_binding(self, host: &mut dyn ClientHost, key: &str, modifiers: ClientModifiers) -> Result<(), ModKeyRefusal>;
```

### `translated_key_message`

Side: client.
Builds the current Controls label on demand, with the bound modifiers in Controls order.
Returns [`MappingError::Stale`] for a replaced client or roster, [`MappingError::Unavailable`]
for an unavailable backend, or [`MappingError::Label`] for an invalid component.

```rust
pub fn translated_key_message(self, host: &dyn ClientHost) -> Result<Text, MappingError>;
```
