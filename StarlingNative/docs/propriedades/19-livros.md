# Livros

Cada arquivo `behavior/books/<id>.toml` é um livro com índice, capítulos e páginas ilustradas. O script abre com
`:open_book()`.

```toml title="behavior/books/bestiario.toml"
title = "Bestiário"
texture = "assets/textures/gui/livro.png"   # o livro aberto
size = [390, 245]                           # o tamanho na tela
area = [0, 0, 390, 245]                     # que parte do PNG é o livro
text_color = "#303030"
title_color = "#7A756A"
page_sound = "minecraft:item.book.page_turn"

[buttons]                                   # os desenhos dos botões, em partes de um PNG
texture = "assets/textures/gui/botoes.png"
chapter = [0, 0, 160, 32]
chapter_hover = [0, 32, 160, 32]
next = [0, 64, 23, 10]
next_hover = [23, 64, 23, 10]
previous = [0, 77, 23, 10]
previous_hover = [23, 77, 23, 10]

[[chapters]]
id = "dragoes"
title = "Dragões"
pages = [                                   # um texto para cada par de páginas
  "Eles dormem em cavernas,\nem cima de ouro.",
  "Não faça barulho.",
]
images = [{ page = 1, texture = "assets/textures/gui/dragao.png", area = [0, 0, 50, 50], at = [220, 20, 100, 100] }]
items = [{ page = 2, item = ["minecraft:gold_ingot", "minecraft:diamond"], at = [40, 60], size = 32 }]
```

```lua title="behavior/scripts/items/livro.lua"
function on_use(player)
  player:open_book("bestiario", "dragoes")   -- só esses capítulos, separados por vírgula
  return true
end
```

Com `""` no lugar dos capítulos, o livro mostra todos. O nome do livro precisa estar escrito entre aspas.

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `title` | texto | erro: é obrigatória |
| `texture` | PNG de `assets/textures/gui/` | erro: é obrigatória |
| `size` | `[largura, altura]`, a partir de 64 | erro: é obrigatória |
| `area` | `[x, y, largura, altura]` no PNG | `[0, 0, largura, altura]` de `size` |
| `text_color`, `title_color` | `"#RRGGBB"` | `"#303030"` e `"#7A756A"` |
| `page_sound` | id de um som | `"minecraft:item.book.page_turn"` |
| `buttons` | a tabela `[buttons]`: `texture` e as seis partes `chapter`, `chapter_hover`, `next`, `next_hover`, `previous` e `previous_hover` | botões lisos |
| `chapters` | de 1 a 200 `[[chapters]]` | erro: é obrigatória |

Em cada `[[chapters]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `id` | minúsculas, números e `_` | erro: é obrigatória |
| `title` | texto | erro: é obrigatória |
| `pages` | de 1 a 32 textos; `\n` quebra a linha | erro: é obrigatória |
| `images` | lista de `{ page, texture, area, at }`; `at` é `[x, y, largura, altura]` no livro | sem figuras |
| `items` | lista de `{ page, item, at, size }`; uma lista em `item` troca de item a cada segundo | sem itens |

`page` conta a partir de 1. A página não quebra linhas sozinha: num livro de 245 de altura cabem 20 linhas na
esquerda, e o resto vai para a direita. Uma linha comprida demais encolhe.

Para traduzir, use as chaves `<mod>.book.<livro>`, `<mod>.book.<livro>.<capítulo>` e
`<mod>.book.<livro>.<capítulo>.<página>` em `assets/lang/`. Nas chaves, a primeira página é a 0.
