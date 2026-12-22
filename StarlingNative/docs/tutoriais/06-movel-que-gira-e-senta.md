# Móvel que gira e dá para sentar

**O que você vai fazer:** um **Banco de Jardim** com modelo 3D que vira para quem coloca, tem a
colisão do tamanho do modelo e deixa sentar com um toque. De brinde, um toque agachado gira o
banco no lugar.

**O que você vai aprender:** modelos de bloco em JSON, as chaves `rotation`, `shape`,
`collision` e `seat`, e os métodos `:rotate_block` e `:is_seated`.

## 1. O manifesto

```toml title="manifest.toml"
format_version = 1
id = "jardim"
name = "Jardim"
version = "0.1.0"
description = "Um banco de jardim para sentar."
author = "Eu"
uses_geckolib = false
```

## 2. O modelo

O modelo é um JSON do Minecraft, como os que o Blockbench exporta em "Java Block/Item". Cada
cubo tem `from` e `to` em 1/16 de bloco. Desenhe o banco **olhando para o norte**: o encosto
fica do lado do norte (z perto de 0) e quem senta olha para o sul.

```json title="assets/models/block/banco.json"
{
  "textures": {
    "particle": "#madeira",
    "madeira": "minecraft:block/oak_planks",
    "pe": "minecraft:block/dark_oak_log"
  },
  "elements": [
    { "from": [1, 0, 3], "to": [3, 6, 13], "faces": {
      "north": {"texture": "#pe"}, "south": {"texture": "#pe"}, "east": {"texture": "#pe"},
      "west": {"texture": "#pe"}, "up": {"texture": "#pe"}, "down": {"texture": "#pe"} } },
    { "from": [13, 0, 3], "to": [15, 6, 13], "faces": {
      "north": {"texture": "#pe"}, "south": {"texture": "#pe"}, "east": {"texture": "#pe"},
      "west": {"texture": "#pe"}, "up": {"texture": "#pe"}, "down": {"texture": "#pe"} } },
    { "from": [0, 6, 3], "to": [16, 8, 14], "faces": {
      "north": {"texture": "#madeira"}, "south": {"texture": "#madeira"}, "east": {"texture": "#madeira"},
      "west": {"texture": "#madeira"}, "up": {"texture": "#madeira"}, "down": {"texture": "#madeira"} } },
    { "from": [0, 8, 3], "to": [16, 16, 5], "faces": {
      "north": {"texture": "#madeira"}, "south": {"texture": "#madeira"}, "east": {"texture": "#madeira"},
      "west": {"texture": "#madeira"}, "up": {"texture": "#madeira"}, "down": {"texture": "#madeira"} } }
  ]
}
```

As texturas usam `minecraft:block/...`, as imagens que o próprio jogo já tem: não precisa
copiar nenhum PNG.

## 3. O bloco

```toml title="behavior/blocks/banco.toml"
id = "banco"
name = "Banco de Jardim"
template = "minecraft:oak_planks"   # som de madeira, quebra com machado
model = "assets/models/block/banco.json"
item = true

rotation = "horizontal"   # vira para o lado em que o jogador olha ao colocar

# Contorno (a caixa que aparece ao mirar): os mesmos números do modelo.
shape = [
    [0, 0, 3, 16, 8, 14],     # pés e assento
    [0, 8, 3, 16, 16, 5],     # encosto
]
# Colisão só até o assento: o encosto não segura quem passa por cima.
collision = [[0, 0, 3, 16, 8, 14]]

seat = 0.45   # altura do assento, em blocos
```

O que cada chave faz:

- `rotation = "horizontal"` cria a propriedade `facing` e gira o modelo e as caixas para os 4
  lados. O template não pode ter lados próprios (escada, baú, fornalha): use tábuas, pedra ou laje.
- `shape` muda o contorno e, sem `collision`, também a colisão. Como a forma é menor que um
  bloco, o jogo já desenha os blocos vizinhos (não precisa de `occludes = false`).
- `seat` faz o toque sentar. Agachado, o toque não senta, e agachar levanta.

## 4. Girar com um toque agachado

O assento já fica com o toque normal. Um script de bloco aproveita o toque agachado para girar
o banco:

```lua title="behavior/scripts/blocks/banco.lua"
function on_use(jogador, ponto)
  if not jogador:is_crouching() then
    return false                 -- toque normal: deixa o banco sentar a pessoa
  end
  if jogador:rotate_block(ponto) then
    jogador:play_sound_at(ponto, "minecraft:block.wood.place")
  end
  return true
end
```

`return false` deixa o toque seguir para o assento. `return true` diz que o script cuidou do
toque, e aí ninguém senta.

## 5. A receita

```toml title="behavior/recipes/banco.toml"
type = "shaped"
pattern = ["P  ", "PPP", "L L"]
result = "jardim:banco"
count = 2

[ingredients]
P = "minecraft:oak_planks"
L = "minecraft:dark_oak_log"
```

## 6. Compilar e testar

Compile como em [Compilar e instalar](../01-comecando/02-compilar-e-instalar.md) e confira no jogo:

1. Coloque o banco olhando para lados diferentes: o encosto fica sempre do lado oposto ao seu.
2. Mire nele: a caixa de contorno acompanha o modelo nos 4 lados.
3. Toque nele: você senta virado para a frente do banco. Agache para levantar.
4. Agache e toque: o banco gira 90°.
5. Quebre o banco com alguém sentado: a pessoa levanta sozinha.

## Para ir além

- Um script de função pode saber se o jogador está sentado com `:is_seated()` (por exemplo,
  para curar quem descansa num banco).
- `:set_block_property(ponto, "facing", "south")` vira o banco para um lado escolhido.
- O exemplo [`blocos_avancados`](../exemplos/01-galeria.md) tem uma cadeira e uma luminária
  com forma própria.
