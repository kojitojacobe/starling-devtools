# Tipos: ler um componente cru da pilha (`minecraft:custom_data`)

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md). Achado no Don't Cry (papel do narrador, 2026-12-05). **Compila; não testado em jogo.**

Fonte: `crates/sunrise-mod-vocab/src/item/item_stack.rs` (`trait Component`, `ItemStackView::get`).

## Lacuna 14 — não há descritor pronto para `custom_data`: escreva um

`ItemStackView::get` (e `ItemStack::get`) leem um componente por um descritor que implementa
`Component`. Para um componente guardado como NBT (`minecraft:custom_data`), o descritor só
devolve a `Tag`:

```rust
use mod_api::{Component, Tag};

struct CustomData;
impl Component for CustomData {
    type Value = Tag;
    fn id(&self) -> &str { "minecraft:custom_data" }
    fn decode(&self, value: &Tag) -> Option<Tag> { Some(value.clone()) }
    fn encode(&self, value: Tag) -> Tag { value }
}

// num hook com a pilha (ex.: item_tooltip, event.stack: ItemStackView):
let marcado = matches!(event.stack.get(&CustomData), Some(Tag::Compound(c))
    if matches!(c.get(&"MinhaMarca".into()), Some(Tag::Byte(b)) if *b != 0));
```

Do trait (comentário oficial):

```rust
/// A typed descriptor for one component in an item's component patch.
pub trait Component {
    type Value;
    /// Canonical component name, including its namespace.
    fn id(&self) -> &str;
    /// Decode a component value, refusing an incompatible NBT representation.
    fn decode(&self, value: &Tag) -> Option<Self::Value>;
    fn encode(&self, value: Self::Value) -> Tag;
}
/// ItemStackView::get: "Read a stored component override with its typed descriptor, without
/// consulting item defaults. An inherited or removed component has no value to decode."
```

Relacionado: para saber se a tela aberta é um container do servidor (e não o próprio
inventário), use `ScreenView.menu` (`Some(..)` só com menu do servidor) no `screen_render_post`;
o `item_tooltip` não recebe a tela.
