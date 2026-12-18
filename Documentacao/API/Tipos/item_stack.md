# Tipos: `item_stack`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/item/item_stack.rs`

A typed descriptor for one component in an item's component patch.
Implementations own the conversion between their value and Minecraft NBT.

```rust
pub trait Component {
    /// The value returned by this descriptor.
    type Value;
    /// Canonical component name, including its namespace.
    fn id(&self) -> &str;
    /// Decode a component value, refusing an incompatible NBT representation.
    fn decode(&self, value: &Tag) -> Option<Self::Value>;
    /// Encode a component value.
    fn encode(&self, value: Self::Value) -> Tag;
}
```

An owned component patch, independent of the engine's component representation.

```rust
pub struct Components {
    patch: Compound,
}
```

#### Métodos de `Components`

- Borrow the raw component patch at an NBT boundary.
  ```rust
  pub fn as_nbt(&self) -> &Compound;
  ```
A nonempty, owned item value. Maxima are checked when the game accepts a write,
not by this record: item definitions and effective component overrides belong to the game.
The component patch is shared copy-on-write: `Clone` counts a reference instead of
copying it, the first write through a shared stack copies the patch once, and equality
of two stacks that still share it is a pointer comparison. An absent patch allocates nothing.

An untouched mutable stack hook argument retains its engine value without
write validation, even when the engine value exceeds effective maxima. Ordinary changed
hook outputs are validated independently when the listener returns. A refused output
keeps its last accepted value. A [`crate::HookList`] checks each edit that supplies a
stack and leaves other edits intact on refusal. Atomic operations such as a stacked-item
click still validate and apply their proposals together. Independent host effects,
including storage writes, commands and messages, are not undone by output validation.

```rust
pub struct ItemStack {
    item: ItemKey,
    count: NonZeroU32,
    damage: Option<u32>,
    components: Option<Arc<Components>>,
}
```

Borrow the copy-on-write component patch `Arc` for engine-side crossing memoization.

```rust
pub fn item_stack_components_arc(stack: &ItemStack) -> Option<&Arc<Components>>;
```

A read-only loan of a nonempty stack. Reading its scalars does not copy the stack or
encode its components. Use [`Self::get`] to read one override and [`Self::project`]
to retain an owned value or read the whole patch.

```rust
pub struct ItemStackView<'a> {
    metadata: StackMetadata,
    projection: StackProjection<'a>,
}
```

#### Métodos de `ItemStackView`

- Lend an existing API value, including one synthesized for the current call.
  ```rust
  pub fn from_stack(stack: &'a ItemStack) -> Self;
  ```
- The process-local identity of the item.
  ```rust
  pub fn item(&self) -> ItemKey;
  ```
- The nonzero item count.
  ```rust
  pub fn count(&self) -> u32;
  ```
- Stored damage, or zero when no numeric damage override is present.
  ```rust
  pub fn damage(&self) -> u32;
  ```
- The numeric damage override. `Some(0)` is explicit zero; `None` means the
  ```rust
  pub fn damage_component(&self) -> Option<u32>;
  ```
- Read a stored component override with its typed descriptor, without consulting item
  ```rust
  pub fn get<C: Component>(&self, component: &C) -> Option<C::Value>;
  ```
- Copy this stack into an owned API value, including its normalized component patch.
  ```rust
  pub fn project(&self) -> Option<ItemStack>;
  ```
A scoped editor for the component overrides of a stack at an [`ItemPlace`](crate::ItemPlace).
[`ItemPlace::edit`](crate::ItemPlace::edit) lends this editor without lending the host.
[`get`](Self::get) and the damage getters see earlier edits in the same callback.
[`original`](Self::original) reads the pre-edit stack; project that view explicitly to
keep an owned copy. After the callback returns, the game validates the batch before
changing the resolved slot. A successful write is still subject to transaction rollback.

The editor cannot leave the callback:

```compile_fail
use mod_api::{ItemComponentEditor, ItemPlace, ServerHost, TransactionContext};
fn keep_editor(place: &ItemPlace, host: &mut dyn ServerHost, tx: &TransactionContext) {
    let mut saved: Option<&mut ItemComponentEditor<'_>> = None;
    let _ = place.edit(host, tx, |editor| { saved = Some(editor); });
    let _ = saved;
}
```

The callback cannot use the host already borrowed by the edit:

```compile_fail
use mod_api::{ItemPlace, ServerHost, TransactionContext};
fn reread(place: &ItemPlace, host: &mut dyn ServerHost, tx: &TransactionContext) {
    let _ = place.edit(host, tx, |_| { let _ = place.with_stack(host, |s| s.count()); });
}
```

Changing the item or count requires a slot write or transfer, not a component edit:

```compile_fail
use mod_api::ItemComponentEditor;
fn shrink(editor: &mut ItemComponentEditor<'_>) {
    let _ = editor.set_count(1);
}
```

```rust
pub struct ItemComponentEditor<'a> {
    original: ItemStackView<'a>,
    read_override: &'a dyn Fn(&str) -> Option<Tag>,
    edits: ItemComponentEdits,
}
```

#### Métodos de `ItemComponentEditor`

- The process-local identity of the item.
  ```rust
  pub fn item(&self) -> ItemKey;
  ```
- The nonzero item count.
  ```rust
  pub fn count(&self) -> u32;
  ```
- Stored damage after staged edits, or zero when no numeric override is present.
  ```rust
  pub fn damage(&self) -> u32;
  ```
- The staged or original numeric damage override. `Some(0)` is explicit zero;
  ```rust
  pub fn damage_component(&self) -> Option<u32>;
  ```
- Read the stack before any edits. Call [`ItemStackView::project`] on this view to
  ```rust
  pub fn original(&self) -> &ItemStackView<'a>;
  ```
- Read a staged or original override with its typed descriptor, without consulting
  ```rust
  pub fn get<C: Component>(&self, component: &C) -> Option<C::Value>;
  ```
- Stage a component value. Raw `minecraft:damage` uses vanilla's numeric-to-int
  ```rust
  pub fn set<C: Component>(&mut self, component: &C, value: C::Value) -> Result<(), StackError>;
  ```
- Clear a component override so the stack inherits its item default.
  ```rust
  pub fn remove<C: Component>(&mut self, component: &C);
  ```
- Stage an explicit numeric damage override. The game validates that damage fits `0..=i32::MAX`.
  ```rust
  pub fn set_damage(&mut self, damage: u32);
  ```
- Stage explicit removal of the damage component, including an inherited default.
  ```rust
  pub fn clear_damage(&mut self);
  ```
- Merge values and explicit `!id` removals into the staged edits, leaving other
  ```rust
  pub fn apply_components(&mut self, patch: &Compound) -> Result<(), StackError>;
  ```
- Stage the source's own value or explicit removal, or inherit when it has neither.
  ```rust
  pub fn copy_component_from(&mut self, other: &ItemStack, id: &str);
  ```
A read-only loan of numbered inventory slots, in their source's numbering.
Construction reads no slots. Looking up or iterating slots does not project their stacks.

```rust
pub struct InventoryView<'a> {
    slots: Range<u32>,
    metadata: &'a SlotMetadata<'a>,
    project: &'a SlotProjector<'a>,
}
```

#### Métodos de `InventoryView`

- Read one slot. Out-of-range, empty and unreadable slots return `None`.
  ```rust
  pub fn get(&self, slot: u32) -> Option<ItemStackView<'a>>;
  ```
- Visit readable nonempty slots lazily, in ascending order, with their original indices.
  ```rust
  pub fn iter(&self) -> impl Iterator<Item =(u32, ItemStackView<'a>)>+ '_;
  ```
A stack operation could not represent the requested count or component patch.

```rust
pub enum StackError {
    /// Empty stacks are represented by `None`, not by a zero-count item.
    Empty,
    /// Adding items would overflow the record's count.
    CountOverflow,
    /// Damage must be a nonnegative integer representable by u32.
    InvalidDamage,
    /// The supplied value for a component is not admitted by its codec.
    InvalidComponent {
        /// The component whose value was refused.
        id: crate::ComponentId,
    },
}
```

Why the game refused to accept an owned stack at a write boundary.

```rust
pub enum StackWriteError {
    /// A text field failed component conversion before this write.
    Text(crate::text::TextFormError),
    /// The host has no game backend for this operation.
    Unavailable,
    /// The process-local key is not present in this game's item registry.
    UnknownItem,
    /// The count is above the effective stack limit.
    CountExceeded {
        /// Effective maximum, including component overrides.
        maximum: u32,
    },
    /// A maximum is malformed or out of range (`max_stack_size` outside `1..=99`, `max_damage` outside `1..=i32::MAX`).
    InvalidMaximum,
    /// An engine result contained a zero-count stack instead of an empty slot.
    EmptyEngineStack,
    /// A stack's component patch was malformed or carried an out-of-range damage value.
    InvalidComponents {
        /// The record-level normalization refusal.
        reason: StackError,
    },
    /// A decoded `minecraft:consumable` or `minecraft:death_protection` component
    /// refused its opaque effect payload. `minecraft:use_remainder` and
    /// `minecraft:sulfur_cube_content` defer effect decoding until materialization.
    InvalidEffectPayload,
    /// A stack carries both maximum durability and a stack limit above one.
    StackableDamageable,
}
```

Why encoding or decoding an item stack as JSON (`ItemStack.OPTIONAL_CODEC` over `JsonOps`)
failed.

```rust
pub enum ItemJsonError {
    /// The host has no game backend available to resolve item or component registries.
    Unavailable,
    /// The input text is not syntactically valid JSON.
    InvalidJson {
        /// Parser diagnostic.
        reason: String,
    },
    /// A named top-level field or component key failed codec validation or encoding.
    InvalidField {
        /// Failing field or component identifier (such as `"id"`, `"count"`, `"components"`,
        /// `"minecraft:damage"`, or `"!minecraft:damage"`).
        field: String,
        /// Codec diagnostic for that field.
        reason: String,
    },
    /// A top-level value or codec refusal not tied to one named field.
    InvalidValue {
        /// Codec diagnostic.
        reason: String,
    },
}
```

#### Métodos de `ItemJsonError`

- Name of the failing field or component key, when the error belongs to one field.
  ```rust
  pub fn field(&self) -> Option<&str>;
  ```
Why an [`ItemPlace`](crate::ItemPlace) could not run the item's crafted-by processing.

This is a local refusal returned by [`ItemPlace::on_crafted_by`](crate::ItemPlace::on_crafted_by),
not a `Wire` type.

```compile_fail,E0277
fn requires_wire<T: mod_api::wire::Wire>() {}
requires_wire::<mod_api::CraftedByError>();
```

```rust
pub enum CraftedByError {
    /// The supplied context does not identify this host's innermost open transaction.
    InvalidContext,
    /// The place is not a menu slot or the carried stack, or it no longer holds a stack.
    NotHeld,
    /// The host has no server game backend, or the place is no longer usable.
    Unavailable,
    /// The host rolled back the inner replacement commit (for example after a packet refusal).
    CommitRefused,
}
```

The two nonempty portions of a consuming split. Either portion can be absent.

```rust
pub struct StackSplit {
    /// Up to the requested number of items.
    pub taken: Option<ItemStack>,
    /// Items left after taking that portion.
    pub remainder: Option<ItemStack>,
}
```

#### Métodos de `ItemStack`

- Construct a nonempty stack. Registry maxima are validated by the game on writes.
  ```rust
  pub fn new(item: ItemKey, count: u32) -> Option<Self>;
  ```
- Construct a single item without a component patch.
  ```rust
  pub fn of(item: ItemKey) -> Self;
  ```
- The process-local identity of this item.
  ```rust
  pub fn item(&self) -> ItemKey;
  ```
- The nonzero item count.
  ```rust
  pub fn count(&self) -> u32;
  ```
- Change the count without consulting the game. A refusal leaves the value unchanged.
  ```rust
  pub fn set_count(&mut self, count: u32) -> Result<(), StackError>;
  ```
- Stored damage, or zero when no numeric damage override is present.
  ```rust
  pub fn damage(&self) -> u32;
  ```
- The numeric damage override: None inherits the prototype unless the patch
  ```rust
  pub fn damage_component(&self) -> Option<u32>;
  ```
- Set damage. The game validates that damage fits `0..=i32::MAX` when accepting this value.
  ```rust
  pub fn set_damage(&mut self, damage: u32);
  ```
- Remove the effective damage component, including an inherited default.
  ```rust
  pub fn clear_damage(&mut self);
  ```
- Whether a nonzero numeric damage override is stored on the stack.
  ```rust
  pub fn is_damaged(&self) -> bool;
  ```
- Add items. Overflow leaves the stack unchanged; registry maxima are checked on writes.
  ```rust
  pub fn grow(&mut self, count: u32) -> Result<(), StackError>;
  ```
- Remove items, consuming the value so removing everything needs no empty sentinel.
  ```rust
  pub fn shrink(mut self, count: u32) -> Option<Self>;
  ```
- Take up to `count` items. A full split moves the patch without cloning it; a partial split
  ```rust
  pub fn split(mut self, count: u32) -> StackSplit;
  ```
- Compare item identities, independent of count and components.
  ```rust
  pub fn same_item(&self, other: &Self) -> bool;
  ```
- Compare component patches and damage, independent of count and item identity.
  ```rust
  pub fn same_components(&self, other: &Self) -> bool;
  ```
- Whether these values have the same item and component patch.
  ```rust
  pub fn is_stackable_with(&self, other: &Self) -> bool;
  ```
- Read a component with its typed descriptor.
  ```rust
  pub fn get<C: Component>(&self, component: &C) -> Option<C::Value>;
  ```
- Replace a component value. Only stacks with a patch allocate component storage.
  ```rust
  pub fn set<C: Component>(&mut self, component: &C, value: C::Value) -> Result<(), StackError>;
  ```
- Remove an override, releasing the patch allocation when its last entry is removed.
  ```rust
  pub fn remove<C: Component>(&mut self, component: &C);
  ```
- The component patch, if this stack has overrides.
  ```rust
  pub fn components(&self) -> Option<&Components>;
  ```
- `ItemStack.applyComponents`: merge a patch without discarding other overrides.
  ```rust
  pub fn apply_components(&mut self, patch: &Compound) -> Result<(), StackError>;
  ```
- Copy this component's own value or explicit removal from `other`, without
  ```rust
  pub fn copy_component_from(&mut self, other: &Self, id: &str);
  ```
- Replace the component patch at an NBT conversion boundary. Use full component keys:
  ```rust
  pub fn set_components(&mut self, mut patch: Compound) -> Result<(), StackError>;
  ```
- Decode the item NBT escape using this context's load-resolved item ids.
  ```rust
  pub fn from_nbt(lookup: &(impl crate::ItemIdLookup + ?Sized), value: &Compound, ) -> Option<Self>;
  ```
- Encode the item NBT escape using this context's canonical id, never a process-local key.
  ```rust
  pub fn to_nbt(&self, lookup: &(impl crate::ItemIdLookup + ?Sized)) -> Option<Compound>;
  ```
- `ItemStack.getUseAnimation` with the mods' `use_animation` answers applied: the
  ```rust
  pub fn use_animation(&self, host: &dyn crate::Host) -> crate::UseAnimation;
  ```