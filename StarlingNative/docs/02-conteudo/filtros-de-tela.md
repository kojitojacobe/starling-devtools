# Filtros de tela: `assets/shaders/`

Um filtro de tela muda a imagem inteira do jogo, como a visão verde de quando, no modo
espectador, você entra num creeper. Cada `assets/shaders/<nome>.fsh` vira um filtro, que o script liga e desliga em um
jogador:

```lua
function on_use(jogador)
  jogador:add_post_effect("vermelho")      -- liga assets/shaders/vermelho.fsh
end
```

| Método | O que faz |
| --- | --- |
| `jogador:add_post_effect("nome")` | liga o filtro (se já estiver ligado, nada muda) |
| `jogador:remove_post_effect("nome")` | desliga o filtro |
| `jogador:clear_post_effects()` | desliga todos os filtros do jogador |
| `jogador:has_post_effect("nome")` | diz se o filtro está ligado |
| `jogador:set_post_effect_strength("nome", 0.5)` | liga o filtro com uma força de 0 a 1 (veja [Força](#força-levels)) |
| `jogador:post_effect_strength("nome")` | a força atual, de 0 (desligado) a 1 |

O nome é o do arquivo, sem `.fsh`, escrito direto entre aspas; o compilador confere se ele
existe. Os efeitos do Minecraft também valem com o id completo: `"minecraft:creeper"`,
`"minecraft:spider"`, `"minecraft:invert"`. O filtro fica ligado até o script desligar (é o
mesmo estado do comando `/posteffect`).

O exemplo [`filtros`](../exemplos/01-galeria.md) usa tudo o que está nesta página. Para shaders do céu e
shaderpacks inteiros, veja [Shaders do jogo e shaderpacks](shaders-do-jogo.md).

## O arquivo `.fsh`

É um fragment shader GLSL que roda uma vez por pixel da tela. Basta escrever o `main`:

```glsl
void main() {
    vec4 c = texture(InSampler, texCoord);         // a cor do jogo neste pixel
    float pulso = 0.5 + 0.5 * sin(TIME * 3.0);     // vai e volta a cada 2 segundos
    fragColor = vec4(c.r, c.g * pulso, c.b * pulso, 1.0);
}
```

O compilador põe o cabeçalho com tudo o que o filtro usar:

| Nome | O que é |
| --- | --- |
| `InSampler` | a imagem do jogo (`texture(InSampler, texCoord)`) |
| `texCoord` | a posição do pixel, de (0, 0) embaixo à esquerda até (1, 1) em cima à direita |
| `fragColor` | onde escrever a cor final |
| `TIME` | segundos passados (volta a 0 a cada 20 minutos de jogo); `TEMPO`, o nome antigo, continua valendo |
| `ScreenSize` | largura e altura da tela em pixels |
| `InSize`, `OutSize` | tamanho, em pixels, da imagem lida e da imagem escrita |
| `GameTime` | a hora do dia, de 0 a 1 |
| `Strength` | a força do filtro, de 0 a 1 |
| `DepthSampler` | a profundidade da cena: **1 encostado na câmera, 0 no céu** |
| `sceneDistance(texCoord)` | a distância da câmera até o que aparece no pixel, em blocos (enorme no céu) |
| `scenePosition(texCoord)` | a posição do que aparece no pixel, em blocos, contada a partir da câmera |
| `PolySunAngle`, `PolyDayTime` | o ângulo do sol (radianos) e a hora em ticks (0 a 24000) |

**Sem profundidade:** com a escala de renderização fora de 100%, ou com antisserrilhado (FXAA, TAA), o
Starling 12.05 não entrega a profundidade, e o `DepthSampler` vale 1 na tela toda. É comum no celular.
Um filtro que depende de distância precisa de um plano B para esse caso.

Para neblina, contorno e tudo o que depende de distância, use `sceneDistance`: a profundidade
crua não cresce em linha reta.

### Erros de GLSL

Com o `glslangValidator` instalado no computador, o compilador confere o GLSL e mostra o arquivo
e a linha do erro. Sem ele, o `.smod` sai do mesmo jeito, e um erro só aparece no log do jogo
quando o filtro liga.

## Valores: o arquivo `.toml`

Um `<nome>.toml` ao lado do `.fsh` guarda números, texturas e a força, sem mexer no GLSL:

```toml
# assets/shaders/neblina.toml
levels = 8                          # forças de :set_post_effect_strength
bilinear = false                    # true = suaviza ao ler entre dois pixels

[values]
Density = 0.03                      # float Density
FogColorRgb = [0.55, 0.62, 0.70]    # vec3 FogColorRgb

[textures]
NoiseSampler = "assets/textures/effect/ruido.png"
```

- `[values]`: um número vira `float`; uma lista de 2, 3 ou 4 números vira `vec2`, `vec3` ou
  `vec4`. O nome já chega pronto no shader. Cabem uns 30 números.
- `[textures]`: PNGs de `assets/textures/effect/`, de até 2048 pixels de lado. O nome termina em `Sampler`:
  `texture(NoiseSampler, texCoord)`.

O que está no arquivo e nenhum shader usa é um erro de compilação.

## Força: `levels`

Com `levels`, o script escolhe a força, e o shader a recebe em `Strength`:

```glsl
void main() {
    vec4 c = texture(InSampler, texCoord);
    fragColor = mix(c, vec4(FogColorRgb, 1.0), Strength);
}
```

```lua
jogador:set_post_effect_strength("neblina", 0.5)
```

A força anda em degraus: com `levels = 8`, de 1/8 em 1/8. Isso porque o jogo só recebe do servidor
o *nome* dos filtros ligados, então o compilador cria um filtro para cada degrau (de 2 a 16). O
jogo prepara todos ao entrar no mundo, para não travar na primeira vez. Use poucos degraus se o
filtro for pesado.

## Vários passes

Borrão, brilho e rastro precisam de mais de uma passada. Nesse caso o filtro é só o `.toml`, e os
shaders ficam em `assets/shaders/passes/`:

```toml
# assets/shaders/rastro.toml
[targets.anterior]          # uma imagem guardada
persistent = true           # continua de um quadro para o outro

[[passes]]
shader = "misturar"         # assets/shaders/passes/misturar.fsh
input = "screen"            # o InSampler dele
inputs = { LastSampler = "anterior" }
output = "anterior"

[[passes]]
shader = "copiar"
input = "anterior"
output = "screen"
```

| Campo de `[[passes]]` | O que é |
| --- | --- |
| `shader` | o arquivo de `passes/`, sem `.fsh`; o mesmo pode aparecer em vários passes |
| `input` | a imagem do `InSampler`: `"screen"` (padrão) ou um dos `[targets]` |
| `inputs` | outras imagens, cada uma com seu nome terminado em `Sampler` |
| `output` | onde escrever: `"screen"` (padrão) ou um dos `[targets]` |
| `values` | valores só deste passe (os de `[values]` valem para todos) |
| `bilinear` | `true` = suaviza ao ler entre dois pixels |

Cada `[targets.<nome>]` aceita `width` e `height` (em pixels; sem eles, o tamanho da tela) e
`persistent`. Imagens pequenas, como 320x180, deixam borrões muito mais leves no celular. Um passe
pode ler e escrever a mesma imagem: o compilador cuida da cópia.

## Trechos em comum: `include/`

```glsl
#include <cores.glsl>       // assets/shaders/include/cores.glsl
```

Cada `#include` cola o arquivo inteiro. Se ele puder entrar duas vezes, proteja com
`#ifndef NOME` / `#define NOME` / `#endif`.

## Vertex shader

Quase nenhum filtro precisa. Para calcular algo uma vez só, em vez de por pixel, crie
`<nome>.vsh` ao lado do `.fsh` e comece por `fullscreen()`, que cobre a tela:

```glsl
layout(location = 1) out float pulso;       // no .fsh: layout(location = 1) in float pulso;

void main() {
    fullscreen();
    pulso = 0.5 + 0.5 * sin(TIME * 3.0);
}
```

## A visão de um mob

`spectator_shader` no TOML do mob liga um filtro em quem olha pelos olhos dele, no modo
espectador, como acontece com o creeper:

```toml
id = "vigia"
base = "minecraft:zombie"
spectator_shader = "noturna"      # assets/shaders/noturna.fsh, ou "minecraft:creeper"
```

## Um shader com `#version`

Quem já sabe escrever shaders do Minecraft pode pôr o próprio `#version` no topo: aí o
compilador não acrescenta nada, e o arquivo precisa declarar tudo o que usa, a começar por
`uniform sampler2D InSampler;`. Os `[values]` chegam no bloco `FilterConfig`, na ordem do arquivo, com
`Strength` primeiro.

## Onde vai parar

O compilador gera, dentro do `.smod`, `assets/<mod>/shaders/post/<nome>.fsh` e
`assets/<mod>/post_effect/<nome>.json`, o formato de efeito do Minecraft. O Starling traduz o GLSL
quando o filtro liga; um erro no shader aparece no log do jogo, com o nome do arquivo e a linha
(contando o cabeçalho).
