# Filtros de tela: todas as propriedades

Arquivo: `assets/shaders/<nome>.toml`.

O filtro em si é o `<nome>.fsh`, em GLSL. O TOML ao lado é opcional e guarda os ajustes.

## Um shader só

```toml
levels = 8                       # quantas forças: o script usa set_post_effect_strength
bilinear = false                 # true: suaviza a imagem lida entre dois pixels

[values]                         # números prontos para usar no shader
Density = 0.03                   # um número vira float
FogColorRgb = [0.55, 0.62, 0.70] # 2, 3 ou 4 números viram vec2, vec3 ou vec4

[textures]                       # imagens extras para o shader
NoiseSampler = "assets/textures/effect/ruido.png"
```

## Vários passes

```toml
[targets.anterior]               # uma imagem guardada, com o nome que você quiser
width = 320                      # largura em pixels
height = 180                     # altura em pixels
persistent = true                # continua de um quadro para o outro

[[passes]]                       # cada passada, em ordem
shader = "misturar"              # assets/shaders/passes/misturar.fsh
input = "screen"                 # a imagem que ele lê
inputs = { LastSampler = "anterior" }  # outras imagens que ele lê
output = "anterior"              # onde ele escreve
values = { Mix = 0.9 }           # números só deste passe
bilinear = true

[[passes]]
shader = "copiar"
input = "anterior"
output = "screen"                # algum passe precisa escrever na tela
```

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `levels` | inteiro de 2 a 16; o shader precisa usar `Strength` | sem força: ligado ou desligado |
| `bilinear` | `true` ou `false`; com `[[passes]]`, vai em cada passe | `false` |
| `values` | nome = número, ou lista de 2 a 4 | sem valores |
| `textures` | nome terminado em `Sampler` = PNG de `assets/textures/effect/` | sem imagens |
| `targets` | tabelas `[targets.<nome>]` | só `"screen"` |
| `passes` | lista `[[passes]]`, até 16 | um passe só, com o `<nome>.fsh` |

Em cada `[targets.<nome>]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `width`, `height` | inteiro de 1 a 4096 | o tamanho da tela |
| `persistent` | `true` ou `false` | `false` |

Em cada `[[passes]]`:

| Propriedade | Valores | Sem ela |
| --- | --- | --- |
| `shader` | nome de um `.fsh` de `assets/shaders/passes/` | erro: é obrigatória |
| `input` | `"screen"` ou um dos `[targets]` | `"screen"` |
| `inputs` | nome terminado em `Sampler` = imagem | só o `input` |
| `output` | `"screen"` ou um dos `[targets]` | `"screen"` |
| `values` | iguais aos de cima, só para este passe | os de `[values]` |

O que está no TOML e nenhum shader usa é erro de compilação. O guia completo, com o GLSL, está em
[Filtros de tela](../02-conteudo/filtros-de-tela.md).
