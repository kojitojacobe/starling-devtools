# Conteúdo por dados (`data/<id>/sunrise/`)

Blocos, itens, abas criativas, efeitos, entidades, menus e fluidos podem ser declarados em JSON,
sem código: `data/<id>/sunrise/<tipo>/<nome>.json` vira `<id>:<nome>`. Vale para mod só de
conteúdo e para mod nativo (o código liga comportamento com `block_key` + `block_part`).

- Formato exato de cada arquivo: [`declaracoes-1.md`](declaracoes-1.md) (structs do leitor do jogo).
- Texto oficial completo, com exemplos: `Documentacao/Basicas/Docs-oficiais/how-to_content-mods.md`
  (seções *Blocks*, *Items*, *Creative tabs*, *Mob effects*, *Entity types*, *Menu types*).

Conferido no código do Starling preview-2026.12.05: `sunrise-mod-package/src/content.rs` (leitura),
`sunrise-client/src/mod_content/` (admissão) e `sunrise-client/src/game/modding/mods/mod.rs` (carga).

## Quando uma declaração é recusada (o mais importante)

- **Uma recusa derruba TODO o conteúdo do mod**, não só o arquivo errado: blocos, itens, abas.
- **O jogo só grava no log:** `Sunrise: mod <id> content not loaded: <motivo>` (`latest.log`; no
  celular, dentro do `starling-diagnostics-*.zip` do launcher). Não aparece na tela.
- Num mod nativo, o sintoma na tela é outro: o código pede o bloco com `block_key(...)` e o jogo
  para com `mod <id> requested unknown block <id>:<bloco>`. Ao ver isso para um bloco do próprio
  mod, procure `content not loaded` no log. Caso real: `Documentacao/Erros/08-conteudo-por-dados.md`.
- O `Tools/compilar.py` acusa (`P002`) os componentes que já sabemos recusados.

## Regras de bloco (`sunrise/block/`)

- `template`: um bloco vanilla (`minecraft:...`) que ele copia (classe, sons, formas, estados).
- `properties` (`BlockProperties`, chave desconhecida = recusa): `hardness`, `explosion_resistance`,
  `light` (0–15), `requires_tool`, `friction`, `sounds` (nome de um bloco **vanilla**, ex.
  `minecraft:oak_planks`), `push_reaction`, `random_ticks`, `offset`… lista completa na struct.
- `state_properties`: propriedades novas, `{"type": "boolean"}` ou `{"type": "enum", "values": [...]}`;
  nomes e valores em minúsculas, dígitos e `_`. **Não pode** repetir uma propriedade que o template
  já tem (ex.: `facing` do `amethyst_cluster`): é recusado.
- `default_state`: um valor para cada propriedade declarada (`"false"`, como texto).
- `shapes` / `collision_shapes`: `{"properties": ["facing"], "values": {"north": [[x1,y1,z1,x2,y2,z2], ...]}, "default": [...]}`,
  em blocos (0 a 1), cada caixa com mínimo ≤ máximo. As propriedades podem ser as do template.
- Por padrão o bloco ganha um item com o mesmo id; `"item": false` tira.
- Sem `assets/<id>/blockstates/<nome>.json`, o bloco usa o blockstate do template (desenha igual a ele).

## Regras de item (`sunrise/item/`)

- `template`: item vanilla copiado. `max_stack_size` e `rarity` (`common`, `uncommon`, `rare`,
  `epic`) são campos próprios: **não** os ponha em `components` (recusa: "set ... instead").
- `components`: patch de componentes do 26.3 sobre os do template; `"!minecraft:tipo": {}` remove.
  **Só valem tipos que algum item vanilla tem por padrão.** `minecraft:dyed_color` é recusado
  (confirmado no jogo). Cor padrão de item tingível: no modelo (`tints` com `minecraft:dye` e
  `default`) e no código; pôr o componente na pilha em tempo de jogo (`set_components`) funciona.
- `crafting_remainder`: só se houver; `minecraft:air` não vale (omita).

## Aba criativa (`sunrise/creative_tab/`)

`title` (chave de tradução), `icon` (item) e `items` (ids, na ordem). Um id que não existe porque
o conteúdo foi recusado também some daqui.
