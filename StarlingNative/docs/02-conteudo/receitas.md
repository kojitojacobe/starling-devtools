# Receitas

Cada arquivo `behavior/recipes/<id>.toml` declara uma receita de crafting. O
resultado pode ser um item vanilla ou um item declarado pelo addon; o compilador
gera `data/<addon-id>/recipe/<id>.json`. `count` é opcional e vale `1` por
padrão.
Os tipos aceitos são `shaped` (padrão em grade 3×3), `shapeless` (lista de 1 a
9 ingredientes), `smelting`, `blasting`, `smoking`, `campfire` e `smithing`.

Exemplo shaped para uma espada:

```toml
id = "espada_esmeralda"
type = "shaped"
pattern = [" E ", " E ", " S "]
result = "ferramentas_esmeralda:espada_esmeralda"

[ingredients]
E = "minecraft:emerald"
S = "minecraft:stick"
```

Exemplo shapeless:

```toml
id = "emerald_from_block"
type = "shapeless"
ingredients = ["minecraft:emerald_block"]
result = "minecraft:emerald"
count = 9
```

Em receitas shaped, `pattern` deve ter de 1 a 3 linhas de largura igual, cada
uma com 1 a 3 caracteres. Espaço representa slot vazio; cada outro caractere
usado precisa ter uma entrada correspondente em `[ingredients]`, e símbolos
declarados precisam aparecer no padrão. Ingredientes aceitam ids namespaced de
itens ou tags, como `#minecraft:planks`. Referências a itens do próprio addon
são verificadas pelo compilador.
Quando o jogador tiver todos os tipos de ingrediente, um advancement gerado
automaticamente desbloqueia a receita no livro de crafting. Para itens vanilla
ou de outros mods, o Starling confirma se os ids existem ao carregar o pacote.
Resultados no namespace do addon precisam apontar para um item StarlingNative ou para
um bloco que gere item. Receitas de forno usam `ingredients` como uma string,
`cooking_time` opcional (padrão `200`) e `experience` opcional (padrão `0`):

```toml
id = "rubi_assado"
type = "smelting"
ingredients = "#minecraft:planks"
result = "meu_addon:rubi"
category = "misc"
experience = 0.7
cooking_time = 100
```

Receitas de ferraria usam os campos `template`, `base` e `addition`:

```toml
id = "espada_aprimorada"
type = "smithing"
template = "minecraft:netherite_upgrade_smithing_template"
base = "minecraft:diamond_sword"
addition = "minecraft:netherite_ingot"
result = "meu_addon:espada"
```
