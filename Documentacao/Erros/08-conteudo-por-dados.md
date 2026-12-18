# 08 — Conteúdo por dados (`data/<id>/sunrise/`) recusado

## 8.1 — Um componente inválido derruba todo o conteúdo do mod

- **Sintoma (ParCool L8, celular):** a tela "Your native mods stopped the game" com
  `mod parcool requested unknown block parcool:wooden_zipline_hook`. Os blocos estavam certos.
- **Causa:** no `latest.log`, uma linha antes:
  `Sunrise: mod parcool content not loaded: parcool:zipline_rope: minecraft:dyed_color is not a known component type`.
  A declaração de um item (`data/<id>/sunrise/item/*.json`) só aceita em `components` tipos que
  algum item vanilla já tem por padrão (`known_components`, em `sunrise-client/src/mod_content/content.rs`).
  `minecraft:dyed_color` não é de nenhum. A recusa vale para **todo** o conteúdo do mod (blocos,
  itens, abas), e o jogo só a grava no log. Depois, o código nativo pede o bloco com
  `block_key(...)` e o jogo para com "requested unknown block".
- **Correção:** tirar o componente da declaração. A cor padrão fica no modelo do item
  (tint `minecraft:dye` com `"default"`) e no código (`unwrap_or(DEFAULT_COLOR)`). Pôr o
  componente na pilha em tempo de jogo (`set_components`) continua valendo.
- **Como evitar:**
  - o `Tools/compilar.py` acusa (`P002`) os componentes que já sabemos recusados;
  - "requested unknown block/item X" de um bloco ou item do **próprio** mod quase sempre quer dizer
    que o conteúdo foi recusado: procure `content not loaded` no `latest.log` (no celular, pelo
    arquivo de diagnóstico do launcher, `starling-diagnostics-*.zip`).

## 8.2 — Poção de mod: bebe, mas não dá efeito

- **Sintoma (SimpleMod, exemplo `pocoes`, 2026-12-10):** a Poção de Paralisia aparece, dá para
  beber (animação e som de poção), mas nenhum efeito é aplicado.
- **Causa:** o item era `template = "minecraft:potion"` com `minecraft:potion_contents`
  (`custom_effects`). O Starling só aplica `potion_contents` ao beber o item `minecraft:potion`
  em si: `finish_drinking` em `sunrise-gameplay/src/game/items/potions_server.rs` começa com
  `if &*stack.item != "minecraft:potion" && !ominous { return false; }`. Um item de mod com o
  mesmo template cai no consumível genérico, que só roda `on_consume_effects`, e o consumível
  copiado da poção vanilla não tem nenhum.
- **Correção:** declarar também `minecraft:consumable` com
  `on_consume_effects = [{type = "minecraft:apply_effects", effects = [...]}]` (mesmo formato de
  `custom_effects`), mais `animation = "drink"`, o som de beber e
  `minecraft:use_remainder` (frasco vazio). O `potion_contents` fica, só para a cor do líquido e a
  dica. O SimpleMod gera isso sozinho para itens com `[potion]`.
- **Como evitar:** comportamento ligado ao **id** de um item vanilla (poção, balde, arco...) não
  vem junto com o `template`. Procure no código do Starling se o efeito depende de
  `stack.item == "minecraft:..."` antes de contar com ele num item de mod.
