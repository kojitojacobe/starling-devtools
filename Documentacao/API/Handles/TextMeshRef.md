# `TextMeshRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A line of text laid out once by
[`ClientTextClientHost::prepare_text`](crate::prelude::ClientTextClientHost::prepare_text):
its styles resolved, put in visual order (bidi reordering, Arabic joining), its glyph quads
built with the shadow, the outline's eight ringing copies and the backdrop its options ask
for. Keep it between frames and draw it with [`GuiCanvas::draw_text_mesh`](crate::GuiCanvas::draw_text_mesh)
or [`WorldDrawContext::draw_text_mesh`](crate::WorldDrawContext::draw_text_mesh); prepare a
new one when the text changes and [`Self::destroy`] the old one. A mesh never destroyed is kept
until it goes stale, so a mod that prepares a mesh for each changing line and drops the old
handles without destroying them keeps every one of them until then.

It goes stale after a resource reload, when the language changes, when
the font's glyphs move in the atlas (a font option such as "Force Unicode Font" changed, or
the glyph cache filled and started again), when its mod is disabled, and after
[`Self::destroy`]. Its draws then answer [`GuiDrawError::StaleTextMesh`](crate::GuiDrawError::StaleTextMesh)
and [`DrawError::StaleTextMesh`](crate::DrawError::StaleTextMesh), and [`Self::destroy`]
[`TextMeshError::Stale`]. A stale handle never becomes valid again, even when its slot is
reused.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: destroy

### `destroy`

Retire this mesh and release its vertices now. What was already drawn this frame stays.
Later draws answer stale, and another destroy [`TextMeshError::Stale`]. A mesh whose
glyphs moved is released too, but answers [`TextMeshError::Stale`].

```rust
pub fn destroy(self, host: &(impl InstanceGroupContext + ?Sized)) -> Result<(), TextMeshError>;
```
