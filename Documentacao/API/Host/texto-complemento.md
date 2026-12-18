# Texto com fonte e estilo (lacuna 17)

Achado para o StarlingModMenu 1.1.0 (opção de fonte do menu). Fontes em `src/host/draw.rs`,
`src/text/mod.rs`, `src/client/gui_canvas.rs`.

```rust
// DrawContext
fn text_with_font(&mut self, font: &Identifier, text: &Text, at: [f32;2], argb: u32, shadow: bool)
    -> Result<f32, TextFormError>;            // `font` vale onde o texto não tem fonte própria
fn text_width_styled(&self, text: &Text) -> f32; // mede com os estilos (negrito, fonte do estilo)
```

`TextStyle` não é importável pelo nome (`mod_api::TextStyle` não existe), mas `Text.style` tem
campos públicos: `let mut t = Text::literal(s); t.style.bold = Some(true);
t.style.italic = Some(true); t.style.font = Some("minecraft:uniform".into());`.
Fontes do jogo: `minecraft:default`, `minecraft:uniform` (Unifont), `minecraft:alt` (encantamento),
`minecraft:illageralt`. Com a fonte no estilo, `text_width_styled` mede certo.

Texto estilizado em escala (o `text_scaled` só aceita `&str`):

```rust
use mod_api::client::hud_layout::PoseOp;
d.draw_gui(&mut |g| g.scope(&[PoseOp::Translate(x, y), PoseOp::Scale(1.5, 1.5)], None,
    &mut |g| g.text(&t, [0.0, 0.0], argb, sombra)));
```
