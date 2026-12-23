# Native View: design

Status: rascunho para aprovação (2026-12-18).

## Para que serve

Ver o conteúdo de um starmod (o `.star`) no navegador, sem compilar e sem abrir o jogo.
Hoje, para conferir se uma partícula ficou bonita, se a textura está certa ou se a
animação do mob funciona, é preciso compilar, instalar e abrir o jogo no celular. O
Native View encurta esse ciclo para segundos.

Público: quem faz starmods (o autor e os colegas que usam a DevTools pelo GitHub).

## Metas

- Abrir um `.star` com um botão e mostrar o que ele contém.
- Mostrar cinco tipos de conteúdo:
  - **Texturas:** qualquer PNG de `assets/textures/`, ampliada sem borrar, com zoom e
    fundo xadrez.
  - **Blocos:** em 3D, como cubo com a textura (`texture`) ou pelo modelo JSON de bloco
    (`model`).
  - **Itens:** a textura plana do item.
  - **Modelos de mob:** o `.geo.json` do `[visual]` com a textura, em 3D.
  - **Animações:** as animações do `.animation.json` do mob, com tocar, pausar, velocidade
    e uma linha do tempo.
  - **Partículas:** a partícula do `behavior/particles/*.toml` saindo de um ponto, com a
    física e a animação de quadros do TOML.
- Funcionar sem internet e sem instalar nada: abrir `Native View/index.html` no navegador.
- Funcionar no computador e no navegador do celular (girar e dar zoom com o dedo).
  No celular, abrir um `index.html` salvo no aparelho nem sempre funciona (o Chrome do
  Android abre arquivos locais de um jeito limitado). O caminho natural para o celular é
  publicar a pasta numa página (por exemplo, GitHub Pages do repositório), o que fica para
  depois desta versão.

## Fora desta versão

- Editar ou salvar qualquer coisa. Só mostra.
- Abrir uma pasta (só o `.star`). Pode entrar depois.
- Scripts Lua, receitas, sons, telas, efeitos e filtros de tela.
- Controles de animação (`behavior/controls/`), a geometria dos mobs do jogo e itens com
  modelo 3D.

## Não pode acontecer

- Mostrar algo diferente do jogo sem avisar. Onde o visualizador não reproduz o jogo
  (uma expressão Molang que ele não entende, um tipo de arquivo que ele não lê), ele
  diz isso na tela em vez de mostrar errado em silêncio.
- Mandar qualquer arquivo para a internet. Tudo fica no navegador.
- Mudar o `.star`.

## Restrições

- HTML + CSS + JavaScript puros, sem etapa de build e sem npm para quem usa.
- Uma cópia do Three.js (MIT) dentro da pasta, com a licença e o crédito. Versão r147
  (0.147.0): é a última que ainda vem como script clássico (`build/three.min.js` e
  `examples/js/controls/OrbitControls.js`). As versões novas só vêm como módulo ES, que não
  abre em `file://`. Decisão do construtor: usar a r147 em vez de montar um pacote próprio
  da versão nova, porque assim não há etapa de build nem para quem mantém.
- A página é aberta direto do disco (`file://`). Por isso usa scripts clássicos, não
  módulos ES, já que o Chrome bloqueia módulos em `file://`.
- O `.star` é um zip. Ele é lido com a descompressão nativa do navegador
  (`DecompressionStream("deflate-raw")`), sem biblioteca de zip.
- O texto da interface fica em português, como o resto da documentação do StarlingNative.
  Os nomes de arquivo e de código ficam em inglês, como no resto da DevTools.
- Licença: GPL-3.0 com os termos do `NOTICE.md` da DevTools, como o resto do repositório.

## Abordagens consideradas

- **A. HTML + CSS + JS com uma cópia do Three.js (escolhida pelo usuário).** O Three.js
  cuida da câmera, da luz, do toque e das texturas pixeladas; o código próprio cuida só do
  que é do Starling (ler os modelos, tocar as animações, simular as partículas). É a que
  entrega mais cedo e com menos bugs no 3D.
- **B. WebGL escrito do zero.** Sem código de terceiros, mas muito mais trabalho só para o
  básico e mais chance de bug visual que não tem relação com o mod.
- **C. Servidor local em Python.** Lê a pasta direto do disco, mas precisa rodar um
  comando antes e não serve no celular.

## Como o usuário usa

```text
+--------------------------------------------------------------+
| Native View          [Abrir .star]     meu_mod 0.1.0         |
+----------------+---------------------------------------------+
| Itens (3)      |                                             |
|   rubi         |                                             |
| Blocos (2)     |              (visualização)                 |
|   tripe        |                                             |
| Mobs (1)       |                                             |
|   bicho        |                                             |
| Partículas (1) |                                             |
|   faisca       +---------------------------------------------+
| Texturas (12)  | idle  walk  death   [>] [||]  1x   0.8/2.0s |
+----------------+---------------------------------------------+
```

- Sem `.star` aberto, a tela mostra só o botão e uma frase dizendo o que fazer. Arrastar o
  arquivo para a página também abre.
- A lista à esquerda vem do conteúdo do `.star`. No celular, ela vira uma gaveta que abre
  por um botão.
- O painel de baixo muda com o tipo: animações para mobs; tocar, pausar e reiniciar para
  partículas; zoom para texturas.
- Um aviso amarelo no topo da visualização lista o que não foi reproduzido (por exemplo,
  "expressão Molang não suportada: query.is_on_fire").
- Um `.star` inválido (não é zip, sem `manifest.toml`) mostra a mensagem de erro, sem
  travar a página.

## O que cada visualização faz

**Leitura do `.star`.** Lê o diretório central do zip, descomprime as entradas
(armazenadas ou deflate) e guarda tudo num mapa `caminho -> bytes`. TOML é lido por um
leitor próprio e pequeno, só com o que os starmods usam (tabelas, `[[tabelas]]`, textos,
números, booleanos, listas e tabelas inline).

**Texturas.** PNG desenhado num canvas com `image-rendering: pixelated`. Zoom por botões,
roda do mouse e pinça. Mostra o tamanho em pixels.

**Itens.** A textura do `texture` do item, como nas texturas. Sem textura, a tela diz que
o item usa o visual do `template`.

**Blocos.** Com `texture`: um cubo de 1x1x1 com a textura nas seis faces. Com `model`: o
modelo JSON de bloco no formato vanilla (`elements` com `from`, `to`, `rotation` e `faces`
com `uv` e `texture`; `textures` com `#nome`). As texturas `<mod>:block/<caminho>` vêm de
`assets/textures/block/<caminho>.png`. Um `parent` vanilla (como
`minecraft:block/cube_all`) não está no `.star`: o visualizador avisa e mostra o que
conseguir.

**Mobs.** O `.geo.json` (Bedrock, `format_version` 1.12.0 ou mais novo):
- ossos com `pivot`, `rotation`, `parent` e `mirror`;
- cubos com `origin`, `size`, `inflate`, `pivot`, `rotation` e `uv`, nos dois formatos
  (box UV, com `[u, v]`, e UV por face);
- o tamanho da textura de `texture_width` e `texture_height`.

Mesmas convenções do Blockbench, para o modelo ficar igual ao que o autor vê lá.

**Animações.** O `.animation.json` do `[visual]`. A lista mostra os nomes de `[animations]`
do mob (idle, walk...) e as outras animações do arquivo. Suporta:
- `rotation`, `position` e `scale` por osso;
- valores fixos, keyframes com interpolação linear, `catmullrom` e degrau
  (`pre`/`post`);
- `loop` (`true`, `false`, `"hold_on_last_frame"`) e `animation_length`.

Expressões Molang: números, `+ - * /`, parênteses, `math.sin`, `math.cos`, `math.abs`,
`math.clamp`, `math.lerp`, `math.pi`, `math.random`, `query.anim_time` e
`query.life_time`. Qualquer outra coisa vale 0 e entra no aviso amarelo.

**Partículas.** Simulação a 20 ticks por segundo, com interpolação entre ticks, igual ao
jogo:
- `lifetime`, `gravity`, `friction`, `velocity` e `velocity_jitter`;
- `size` e `alpha` do começo ao fim da vida;
- quadros de `textures` com `animation` (`age`, `loop`, `random`, `first`) e
  `frame_ticks`.

Cada partícula é um quadrado virado para a câmera. Um emissor solta uma a cada N ticks
(controle no painel), sobre um chão quadriculado de referência. Os detalhes exatos de cada
campo seguem `docs/02-conteudo/particulas.md` e o código do compilador que gera a
partícula (`core/particles/`).

## Arquivos

```text
StarlingNative/Native View/
  index.html
  style.css
  js/star.js        leitura do zip e do TOML
  js/content.js     monta a lista (itens, blocos, mobs, partículas, texturas)
  js/texture.js     visualização de textura
  js/scene.js       cena 3D comum (câmera, luz, chão, toque)
  js/model.js       a visualização 3D que blocos e mobs dividem (textura, geometria, ossos)
  js/block.js       cubo e modelo JSON de bloco
  js/geo.js         modelo Bedrock
  js/molang.js      Molang
  js/anim.js        animações e os controles delas
  js/particle.js    simulação de partículas
  js/app.js         interface
  vendor/three.min.js          Three.js r147, sem mudança
  vendor/OrbitControls.js      do mesmo pacote r147, sem mudança
  vendor/LICENSE-three.txt
  README.md         como usar (em inglês, como os outros READMEs)
  README.pt-BR.md
```

O README principal da DevTools e o do StarlingNative ganham uma linha apontando para o
Native View.

## Testes

- Testes de lógica sem navegador (`node --test`) para o que não depende de tela: zip,
  TOML, Molang, interpolação das animações e o passo da física das partículas.
- Conferência no navegador com os `.star` de `exemplos/`, um de cada tipo: `mob_animado`
  e `mob_zumbi` (mob e animação), `bloco_sorteio` (bloco), `itens_e_funcoes` (item e
  textura) e `pocoes` (partícula `sangue`).

## Decidido pelo construtor

Cores e estilo da interface, quanto do Molang além da lista acima, a ordem das abas,
nomes internos e como o código se divide dentro de cada arquivo.
