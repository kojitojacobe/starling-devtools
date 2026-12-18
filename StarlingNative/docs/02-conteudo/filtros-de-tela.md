# Filtros de tela: `assets/shaders/*.fsh`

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

O nome é o do arquivo, sem `.fsh`, escrito direto entre aspas; o compilador confere se ele
existe. Os efeitos do Minecraft também valem com o id completo: `"minecraft:creeper"`,
`"minecraft:spider"`, `"minecraft:invert"`. O filtro fica ligado até o script desligar (é o
mesmo estado do comando `/posteffect`).

## O arquivo `.fsh`

É um fragment shader GLSL que roda uma vez por pixel da tela. Basta escrever o `main`:

```glsl
void main() {
    vec4 c = texture(InSampler, texCoord);          // a cor do jogo neste pixel
    float pulso = 0.5 + 0.5 * sin(TEMPO * 3.0);     // vai e volta 3 vezes por segundo
    fragColor = vec4(c.r, c.g * pulso, c.b * pulso, 1.0);
}
```

O compilador põe o cabeçalho com tudo o que o filtro pode ler:

| Nome | O que é |
| --- | --- |
| `InSampler` | a imagem do jogo (`texture(InSampler, texCoord)`) |
| `texCoord` | a posição do pixel, de (0, 0) embaixo à esquerda até (1, 1) em cima à direita |
| `fragColor` | onde escrever a cor final |
| `TEMPO` | segundos passados (volta a 0 a cada 20 minutos de jogo) |
| `ScreenSize` | largura e altura da tela em pixels |
| `GameTime` | a hora do dia, de 0 a 1 |
| `DepthSampler` | a profundidade da cena (0 perto, 1 longe); só existe se o filtro usar |

Quem já sabe escrever shaders do Minecraft pode pôr o próprio `#version` no topo: aí o
compilador não acrescenta nada, e o arquivo precisa declarar `uniform sampler2D InSampler;`
(e `DepthSampler`, se usar).

## Onde vai parar

O compilador gera, dentro do `.smod`, `assets/<mod>/shaders/post/<nome>.fsh` e
`assets/<mod>/post_effect/<nome>.json`, o formato de efeito do Minecraft, com dois passes:
o filtro e a cópia de volta para a tela. O Starling traduz o GLSL quando o filtro liga; um
erro no shader aparece no log do jogo, com o nome do arquivo e a linha.
