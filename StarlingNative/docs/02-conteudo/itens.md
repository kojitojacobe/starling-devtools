# Itens

Cada `behavior/items/<id>.toml` define um item:

```toml
id = "ruby"
name = "Rubi"
template = "minecraft:diamond"
max_stack_size = 16
rarity = "rare"
max_damage = 250
attack_damage = 10.0
texture = "assets/textures/item/ruby.png"

[components."minecraft:food"]
nutrition = 4
saturation = 2.4
```

`template` é obrigatório e atualmente precisa apontar para um item vanilla.
`id` pode ser omitido e, nesse caso, vem do nome do arquivo. Os campos restantes
são opcionais: `max_stack_size` aceita 1–99, `rarity` aceita `common`,
`uncommon`, `rare` ou `epic`, `max_damage` é inteiro positivo e `texture` aponta
para PNG existente em `assets/textures/item/`. `name` cria uma tradução inglesa.
`[components]` aplica componentes estruturados do Starling ao template, como
`minecraft:food`, `minecraft:consumable` e `minecraft:repairable`. Use nomes
`namespace:id`; prefixe com `!` para remover um componente herdado e use uma
tabela vazia como valor. O Starling valida a estrutura e o tipo dos componentes
ao carregar o pacote.
O compilador gera o registro Sunrise e, se houver textura, os modelos e assets
de item correspondentes. Itens StarlingNative e blocos que geram item entram numa
aba criativa própria, gerada automaticamente.

Um item também pode ser uma peça de [armadura](armaduras.md), com `[armor]`, e aparecer nas
[trocas de aldeão](trocas.md).

## Modelo 3D

`model` aponta para um modelo JSON de item (o formato de modelo do Minecraft,
o mesmo que o Blockbench exporta em "Java Block/Item"):

```toml
model = "assets/models/item/camera.json"        # 3D: na mão, no chão, em molduras
texture = "assets/textures/item/camera_gui.png" # opcional: ícone plano no inventário
```

- As texturas do modelo são escritas `<mod>:item/<caminho>` e ficam em
  `assets/textures/item/<caminho>.png` (ex.: `exposure:item/camera/camera` →
  `assets/textures/item/camera/camera.png`).
- Com `model` e `texture` juntos, o inventário mostra o ícone plano e o resto
  mostra o 3D. Só com `model`, o 3D aparece em tudo.
- `parent` só pode ser um modelo do Minecraft; campos do NeoForge (`loader`,
  `render_type`) são ignorados.
- A textura plana não serve como modelo: um PNG que é o "molde" de um modelo 3D
  (as faces espalhadas) aparece embaralhado se for usado em `texture` sozinho.

`attack_damage` substitui o modificador de dano corpo a corpo do item. É o valor
aditivo do atributo `minecraft:attack_damage`, não o dano final: por exemplo,
`attack_damage = 10.0` gera um modificador `add_value` de `10.0` no slot
`mainhand`. Para templates `minecraft:netherite_sword`,
`minecraft:netherite_axe` e `minecraft:netherite_pickaxe`, o compilador mantém
também os modificadores de velocidade de ataque padrão do Starling. Para outros
templates, informe `attack_speed` junto com `attack_damage`, por exemplo
`attack_speed = -2.4` para uma espada.

O formato Sunrise representa dano e velocidade juntos no componente
`minecraft:attribute_modifiers`; declarar `attack_damage` substitui a lista
inteira herdada do template. O compilador emite os modificadores de dano e
velocidade, mas não consegue preservar outros modificadores personalizados do
template. Se um template tiver modificadores adicionais, confira esse efeito
antes de usar o campo.

## Dano a mais contra um tipo de mob

```toml
tags = ["minecraft:swords"]     # para poder encantar como espada

[[damage_bonus]]
target = "#minecraft:undead"    # um mob ou uma tag com #
amount = 2                      # soma ao dano do golpe
```
