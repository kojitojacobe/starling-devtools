# Native View

[English](README.md) | Português

Um visualizador que roda no navegador e mostra o que um starmod (`.star`) tem, sem
compilar e sem abrir o jogo. **Experimental.** O que ele mostra é uma prévia e pode ser diferente do jogo; confira
sempre no Starling antes de publicar o mod. Ele mostra, não edita.

## Como usar

1. Abra o `index.html` no navegador (Chrome, Edge, Firefox ou Brave). Sem instalar nada,
   sem internet e sem servidor.
2. Clique em **Abrir .star** e escolha um `.star`, ou arraste o arquivo para a página.
3. Escolha algo na lista à esquerda.

No celular, a lista abre pelo botão **Conteúdo**. Abrir um `index.html` salvo no celular
nem sempre funciona (os navegadores do Android abrem arquivos locais de um jeito
limitado); uma página publicada é o caminho certo para lá, e fica para depois.

## O que ele mostra

| Conteúdo | O que aparece |
| --- | --- |
| Texturas | Qualquer PNG de `assets/textures/`, ampliado sem borrar, zoom de 1x a 32x (botões, roda ou pinça), o tamanho em pixels |
| Itens | A textura do item; sem textura, qual item vanilla ele imita |
| Blocos | Em 3D: o cubo com a `texture`, ou o `model` JSON; `shape` e `collision` como contornos |
| Mobs | O `.geo.json` em 3D com a textura e a camada `glow`, tocando as animações |
| Partículas | A partícula de `behavior/particles/*.toml` saindo de um ponto sobre um chão quadriculado, com tocar, pausar, reiniciar e o ritmo de nascimento |

Blocos e mobs têm um botão para cada parte: **Textura** (desligada, mostra só a forma),
**Geometria** (as arestas de cada face), **Ossos** (o pivô de cada osso) e **Fundo claro** (para
modelos escuros). As texturas usadas aparecem no canto; clique em uma para abrir ampliada. As faces
dos blocos seguem a montagem de modelos do Starling, e os mobs seguem a RustGeckoLib, a biblioteca que
os desenha no jogo.

As animações têm tocar, pausar, velocidade e uma linha do tempo que dá para arrastar. A lista usa os
nomes de `[animations]` do mob e depois as outras do arquivo. Keyframes, curvas, `catmullrom` e Molang
seguem a RustGeckoLib. Os valores de Molang que vêm do jogo (como `query.is_on_fire`) valem 0 aqui, e um
aviso diz quais são. O visualizador toca uma animação por vez; não mistura duas nem roda
`behavior/controls/`.

O que não vem no `.star` não dá para mostrar: as texturas do próprio Minecraft viram um xadrez
colorido, e um mob do jogo com a textura trocada mostra só a textura.

As partículas seguem as regras do próprio Starling: 20 ticks por segundo, `gravity`
(0,04 bloco por tick por unidade), `friction` depois do movimento e 0,7 a mais no chão,
`lifetime`, `velocity` e `velocity_jitter`, `size` e `alpha` do começo ao fim da vida, e
os quadros de `textures` com `animation` (`age`, `loop`, `random`, `first`) e
`frame_ticks`.

Quando o visualizador não mostra algo igual ao jogo (um arquivo que falta, a velocidade
padrão aleatória do jogo), um aviso amarelo diz isso.

Controles de animação, scripts Lua, receitas, sons e telas não fazem parte do visualizador.

## Testes

```sh
node --test tests/*.test.js
```

Os testes leem os `.star` de `../exemplos/`.

## Créditos

- Native View: Kojito Jacobe, com Claude. GPL-3.0 com os termos do `NOTICE.md` da
  DevTools.
- [three.js](https://threejs.org) r147, dos autores do three.js, MIT
  (`vendor/LICENSE-three.txt`). `vendor/three.min.js` e `vendor/OrbitControls.js` são
  cópias sem mudança do pacote `three@0.147.0`.
