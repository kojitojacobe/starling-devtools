# Shaders do jogo e shaderpacks

Além dos [filtros de tela](filtros-de-tela.md), um starmod pode trocar alguns shaders do próprio
Minecraft e trazer um shaderpack inteiro.

| Quero | Use |
| --- | --- |
| mudar a imagem pronta, ligando pelo script | [filtro de tela](filtros-de-tela.md) |
| mudar o céu, as estrelas, as nuvens ou o texto | `assets/shaders/core/` |
| mudar como o mundo inteiro é desenhado (luz, água, sombras) | `assets/shaderpack/` |

## Shaders do Minecraft: `assets/shaders/core/`

O arquivo substitui o do jogo enquanto o mod está ligado. O Starling só lê estes:

| Arquivos | O que desenham |
| --- | --- |
| `sky.vsh`, `sky.fsh` | o céu do mundo normal |
| `stars.vsh`, `stars.fsh` | as estrelas |
| `clouds.vsh`, `clouds.fsh` | as nuvens |
| `text.vsh`, `text.fsh` | o texto da interface e do mundo |
| `rendertype_lines.vsh`, `rendertype_lines.fsh` | o contorno do bloco mirado |
| `lightmap.fsh` | as cores da luz (dia, noite, tochas) |

Comece copiando o arquivo do Minecraft 26.3 e mude aos poucos: aqui o compilador não põe
cabeçalho, e todos os blocos de dados do original precisam continuar iguais.

> **Cuidado:** um erro nesses arquivos pode impedir o jogo de abrir com o mod ligado, porque o
> Starling os trata como obrigatórios. O compilador avisa, mas não consegue conferir o GLSL deles. Teste
> no jogo antes de publicar. Um pacote de recursos do jogador que troque o mesmo arquivo ganha do mod.

## Shaderpack: `assets/shaderpack/`

Um shaderpack no formato Iris/OptiFine, em GLSL. O conteúdo da pasta é o conteúdo do pack:

```text
assets/shaderpack/
└── shaders/
    ├── gbuffers_basic.vsh / .fsh
    ├── gbuffers_textured.vsh / .fsh
    ├── gbuffers_textured_lit.vsh / .fsh
    ├── final.vsh / .fsh
    ├── shaders.properties
    └── lang/pt_BR.lang
```

Ao abrir o jogo, o mod copia o pack para `shaderpacks/native-<id do mod>`. Depois:

1. O jogador escolhe o pack **uma vez** em Options > Sunrise Settings > Shaders. Nenhum mod consegue
   escolher por ele.
2. Desligar o mod na aba Mods pausa o pack; ligar de novo traz de volta.
3. Uma versão nova do mod atualiza a pasta. As opções que o jogador mudou continuam.

As opções do pack (`#define` com valores, `screen`, `sliders`, `lang/`) aparecem na tela Shader
Options do jogo, sem nada no starmod.

### O que muda no Starling

- **O terreno precisa de um programa.** Um pack só com `final` mostra o mundo sem blocos. Inclua pelo menos
  um destes: `gbuffers_terrain`, `gbuffers_textured_lit`, `gbuffers_textured` ou `gbuffers_basic`. O compilador avisa
  quando faltam todos.
- **Opções que ligam programas** (`program.composite.enabled = BLOOM`) só funcionam se algum shader testar a
  opção com `#ifdef BLOOM` ou `#ifndef BLOOM`. O compilador também avisa.
- O compilador não confere o GLSL do pack; os erros aparecem no log do jogo.
- Só inclua um pack de outra pessoa se a licença dele deixar, e leve o arquivo da licença junto.

O exemplo [`shaderpack_simples`](../exemplos/01-galeria.md) é um pack pequeno e completo para começar.

## O que ainda não dá

Um shader próprio em **um** bloco, item ou mob do mod. Dá para chegar perto com um filtro de tela, com
`gbuffers_*` do shaderpack (que vale para o mundo todo) ou com a textura que brilha do mob (`glow`).
