# Tipos: `text-mod`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Tipos públicos usados pelos hooks e handles (structs, enums, funções e métodos `pub`).

Fonte: `crates/sunrise-mod-vocab/src/text/mod.rs`

A proposed substitution in a resolved text run, for [`crate::Hooks::substitute_inline_images`].

```rust
pub struct InlineImageReplacement {
    /// Inclusive start byte in the run.
    pub start: u32,
    /// Exclusive end byte in the run. Both ends must be UTF-8 character boundaries.
    pub end: u32,
    /// Sprite id in `minecraft:gui`, including a dynamic texture id.
    pub sprite: crate::Identifier,
}
```

A component tree, retaining translation keys, styles and ordered children.
Build it directly with [`Text::literal`], [`Text::translate`],
[`Text::translate_with_fallback`] or [`Text::new`] and lend it to host reads. The host validates it at the boundary.

```rust
pub struct Text {
    /// The component's contents before its children.
    pub content: TextContent,
    /// Fields not set here inherit from the enclosing component.
    pub style: TextStyle,
    /// Components appended in order.
    pub children: Vec<Text>,
    /// Unrecognised component metadata survives an engine round trip, as a compound.
    pub metadata: Tag,
}
```

What supplies the characters or inline object of a component.

```rust
pub enum TextContent {
    /// Literal characters, without interpreting legacy formatting codes.
    Literal(String),
    /// A translation remains a key and components, not a localized string.
    Translatable {
        /// Translation identifier.
        key: String,
        /// Template used when the key is not present in the language.
        fallback: Option<String>,
        /// Ordered `%s` arguments, retaining their own styles.
        arguments: Vec<Text>,
    },
    /// A key binding's localized display name.
    Keybind(String),
    /// A selector resolved by the game's component context.
    Selector {
        /// Selector expression.
        pattern: String,
        /// Component between the selected names.
        separator: Option<Box<Text>>,
    },
    /// A scoreboard value resolved by the game's component context.
    Score {
        /// Score holder or selector.
        name: String,
        /// Scoreboard objective.
        objective: String,
    },
    /// NBT resolved by the game's component context.
    Nbt {
        /// NBT path expression.
        path: String,
        /// Whether the selected strings contain components.
        interpret: bool,
        /// Where to obtain the NBT.
        source: TextNbtSource,
        /// Component between selected values.
        separator: Option<Box<Text>>,
    },
    /// A non-character inline object.
    Object(TextObject),
}
```

The source of an NBT component, not the NBT itself.

```rust
pub enum TextNbtSource {
    /// Block position expression.
    Block(String),
    /// Entity selector expression.
    Entity(String),
    /// Command storage identifier.
    Storage(String),
}
```

An inline object embedded in text.

```rust
pub enum TextObject {
    /// A player head, retaining the profile properties carried by the component.
    Player {
        /// Profile data, including signed skin properties when present.
        profile: TextProfile,
        /// Whether to draw the hat layer.
        hat: bool,
        /// Optional component for consumers unable to display the object; None uses the default.
        fallback: Option<Box<Text>>,
    },
    /// A sprite in a named atlas.
    Atlas {
        /// Atlas identifier.
        atlas: String,
        /// Sprite identifier.
        sprite: String,
        /// Optional component for consumers unable to display the object; None uses the default.
        fallback: Option<Box<Text>>,
    },
}
```

Optional style fields inherit; explicit `false` overrides an inherited decoration.

```rust
pub struct TextStyle {
    /// Named colour or `#RRGGBB` component colour.
    pub color: Option<String>,
    /// Packed ARGB shadow colour; zero suppresses shadows.
    pub shadow_color: Option<u32>,
    /// Bold decoration.
    pub bold: Option<bool>,
    /// Italic decoration.
    pub italic: Option<bool>,
    /// Underline decoration.
    pub underlined: Option<bool>,
    /// Strikethrough decoration.
    pub strikethrough: Option<bool>,
    /// Obfuscated decoration.
    pub obfuscated: Option<bool>,
    /// Action invoked by clicking the component.
    pub click: Option<TextClick>,
    /// Information displayed on hover.
    pub hover: Option<TextHover>,
    /// Text inserted into the chat input on Shift-click.
    pub insertion: Option<String>,
    /// Font identifier.
    pub font: Option<String>,
    /// Unknown style fields, as a compound, without engine types.
    pub metadata: Tag,
}
```

A text component's click action.

File-opening actions are intentionally absent: mods can neither produce nor
round-trip `OpenFile`. Capture drops untrusted file-opening action metadata.

```rust
pub enum TextClick {
    /// Open an HTTP or HTTPS URL.
    OpenUrl(String),
    /// Switch to the numbered page of a book.
    ChangePage(i32),
    /// Put a command in the chat input.
    SuggestCommand(String),
    /// Run a command.
    RunCommand(String),
    /// Copy text to the clipboard.
    CopyToClipboard(String),
    /// Show a dialog identifier or inline declaration.
    ShowDialog(Tag),
    /// A server-defined action with optional payload.
    Custom {
        /// Action identifier.
        id: String,
        /// Payload retained without interpretation.
        payload: Option<Tag>,
    },
}
```

A text component's hover action.

```rust
pub enum TextHover {
    /// Show another styled component tree.
    Text(Box<Text>),
    /// Show an item with its component patch.
    Item {
        /// Item identifier, not a process-local registry slot.
        id: String,
        /// Display count.
        count: u32,
        /// Component patch carried by the component, if any.
        components: Option<Tag>,
    },
    /// Show an entity's identity and optional name.
    Entity {
        /// Entity type identifier.
        kind: String,
        /// UUID as the high and low halves.
        id: [u64; 2],
        /// Optional styled entity name.
        name: Option<Box<Text>>,
    },
}
```

#### Métodos de `Text`

- A component with the given contents, with no style overrides or children.
  ```rust
  pub fn new(content: TextContent) -> Self;
  ```
- Check vanilla's component-depth bound before cloning any node payload.
  ```rust
  pub fn validate_depth(&self) -> Result<(), TextFormError>;
  ```
- A literal component, with no inherited style overrides or children.
  ```rust
  pub fn literal(value: impl Into<String>) -> Self;
  ```
- A translatable component. The key and arguments remain unresolved data.
  ```rust
  pub fn translate(key: impl Into<String>, arguments: Vec<Text>) -> Self;
  ```
- A translatable component with a fallback template (`Component.translatableWithFallback`):
  ```rust
  pub fn translate_with_fallback(key: impl Into<String>, fallback: impl Into<String>, arguments: Vec<Text>, ) -> Self;
  ```
- Append a child without flattening its style or translation.
  ```rust
  pub fn append(mut self, child: Text) -> Self;
  ```
- Set this component's style; children continue to inherit unset fields.
  ```rust
  pub fn with_style(mut self, style: TextStyle) -> Self;
  ```
A player profile, including ordered signed properties and unknown data.

```rust
pub struct TextProfile {
    /// Player name in U+0021..U+007E, at most 16 characters (ExtraCodecs.PLAYER_NAME).
    pub name: Option<String>,
    /// UUID as high and low halves.
    pub id: Option<[u64; 2]>,
    /// Ordered signed records; unsigned map values retain their order within each name.
    pub properties: Vec<TextProfileProperty>,
    /// Unknown profile fields, as a compound.
    pub metadata: Tag,
}
```

One signed or unsigned profile property.

ExtraCodecs.PROPERTY_MAP accepts at most 16 distinct unsigned map names.
Signed or metadata-bearing records instead use its 16-entry list codec,
whose UTF-16 limits are 64 units for names, 32767 for values and 1024 for signatures.

```rust
pub struct TextProfileProperty {
    /// Property name.
    pub name: String,
    /// Property value.
    pub value: String,
    /// Optional signature.
    pub signature: Option<String>,
    /// Unknown property fields, as a compound.
    pub metadata: Tag,
}
```

Maximum component depth, counted in nodes.

```rust
pub const MAX_TEXT_DEPTH: usize = 512;
```

A refused Text crossing. No partially converted fields are written.

```rust
pub enum TextFormError {
    /// No backend is available.
    Unavailable,
    /// A component path or opaque NBT container path exceeds 512.
    TooDeep,
    /// The component has inconsistent or invalid fields.
    Malformed,
    /// Tag→JSON emission cannot represent NaN or infinity.
    NonFinite,
    /// Tag→JSON emission cannot represent an unpaired UTF-16 surrogate.
    InvalidString,
    /// Vanilla JsonOps→NbtOps refuses null nested in metadata.
    NestedNull,
}
```

#### Métodos de `Text`

- Validate component paths, opaque NBT containers and typed profile fields
  ```rust
  pub fn validate(&self) -> Result<(), TextFormError>;
  ```
- Lend each directly nested component in order: appended children first,
  ```rust
  pub fn visit_children<'a>(&'a self, mut visit: impl FnMut(&'a Text));
  ```