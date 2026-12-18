# Registro: teclas do mod — `KeyRegistration` e uso no cliente

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). A parte "Referência" é extraída do código (comentários oficiais + assinaturas). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/client/key_mapping.rs`; uso: `docs/modding/src/how-to/client/input.md`
("Registered key mappings"). O `key_mappings.md` gerado só traz o trait do registrador.

## Registrar (hook `register`)

```rust
use mod_api::{KeyRegistration, KeyConflictContext};

registrar.register_key_mapping(
    KeyRegistration::new("ultimine", "key.keyboard.grave.accent") // id local + tecla padrão
        .label("key.utilities.ultimine")                          // tradução do nome em Controls
        .category("key.categories.utilities")                     // tradução do grupo
        .context(KeyConflictContext::InGame),                     // opcional: Universal (padrão) | InGame | Gui
);
```

- Nomes de tecla: os do vanilla (`key.keyboard.r`, `key.keyboard.grave.accent`, `key.mouse.middle`,
  `key.keyboard.unknown` = sem tecla). Modificadores: `.modifiers(ClientModifiers)` (shift 1,
  control 2, alt 4).
- Id inválido ou repetido recusa o mod na inicialização.

## Ler (cliente, `client_tick_post` por exemplo)

```rust
let Ok(k) = host.mod_key_mapping(MOD_ID, "ultimine") else { return };
let segurando = k.is_down(host).unwrap_or(false);          // KeyMapping.isDown
let mut cliques = 0;
while k.consume_click(host).unwrap_or(false) && cliques < 32 { cliques += 1; } // um clique por chamada
```

- Guarde o owner e o id, não o handle: `ModKeyRefusal::Stale` = handle de outro cliente/carga,
  resolva de novo. Resolver a cada tick (como o Utilities e o Scorched Guns) é seguro.
- Abrir uma tela solta as teclas e zera cliques pendentes.
- Outros métodos do `ModKeyMappingRef` (nos docs oficiais): `binding`, `translated_key_message`,
  `set_binding(host, key, modifiers)`, `reset_binding`.
- **Celular:** cada tecla vira um botão de toque; "segurar e minerar ao mesmo tempo" é ruim.
  Ofereça um modo *alternar* (um toque liga, outro desliga), como o Ultimine do Utilities.

## Referência (extraída do código)

### `context`

Sets the conflict context.

```rust
pub fn context(mut self, context: KeyConflictContext) -> Self;
```

### `new`

Key `id` of the registering mod, bound to `key` with no modifiers and labelled `id`.

```rust
pub fn new(id: &str, key: &str) -> Self;
```

### `label`

Sets the label translation key Controls shows.

```rust
pub fn label(mut self, label: &str) -> Self;
```

### `modifiers`

Sets the modifiers the default binding holds.

```rust
pub fn modifiers(mut self, modifiers: ClientModifiers) -> Self;
```

### `category`

Sets the category translation key the binding is listed under.

```rust
pub fn category(mut self, category: &str) -> Self;
```

