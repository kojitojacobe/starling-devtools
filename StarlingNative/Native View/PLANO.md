# Native View: plano de implementação

> **Para agentes:** use superpowers:executing-plans (ou subagent-driven-development) para
> seguir este plano tarefa por tarefa. Os passos usam caixas `- [ ]`.

**Objetivo:** um visualizador em HTML + CSS + JS que abre um `.star` e mostra texturas,
itens, blocos, modelos de mob com animação e partículas.

**Arquitetura:** página estática aberta por `file://`. Scripts clássicos que se registram
num objeto global `NV` (`NV.star`, `NV.content`...). A lógica pura (zip, TOML, Molang,
animação, física) não toca o DOM nem o Three.js e é testada no Node. As visualizações usam
o Three.js r147, copiado sem mudança para `vendor/`.

**Tecnologia:** HTML, CSS, JavaScript (ES2020, sem módulos), Three.js r147, `node --test`
(Node 22) para os testes.

**Design:** `Native View/DESIGN.md` (aprovado em 2026-12-18). Leia junto com este plano.

## Regras gerais

- Pasta: `DevTools/StarlingNative/Native View/`. Caminhos abaixo são relativos a ela.
- Sem módulos ES, sem etapa de build, sem dependência em tempo de uso além de `vendor/`.
- Cada arquivo de `js/` começa com `var NV = globalThis.NV || (globalThis.NV = {});`,
  define `NV.<nome> = {...}` e termina com
  `if (typeof module === "object") module.exports = NV.<nome>;`. Assim o mesmo arquivo
  roda no navegador e no `require` do Node.
- Arquivos que usam o Three.js recebem o `THREE` global; a lógica pura fica em funções que
  não usam `THREE`, para os testes do Node.
- Interface em português; nomes de arquivos, funções e variáveis em inglês.
- Nada é enviado para a rede; nada escreve no `.star`.
- Onde o visualizador não reproduz o jogo, a mensagem vai para a lista `warnings` e aparece
  no aviso amarelo. Nunca falhar em silêncio.
- Sem commits nem push: o usuário pede quando quiser. Os passos de "commit" do modelo
  viram "conferir com `git status` que só os arquivos da tarefa mudaram".
- Testes: `node --test tests/` dentro da pasta. Os testes leem os `.star` reais de
  `../exemplos/`.

## Foco da revisão

Entradas que o design implica e que é fácil esquecer. Cada uma tem o seu teste na tarefa
indicada.

1. `.star` que não é zip ou não tem `manifest.toml`: mensagem clara, página continua
   usável (Tarefa 2 e Tarefa 4).
2. Caminho do TOML que aponta para um arquivo que não está no `.star` (textura, modelo,
   animação): o item aparece na lista com aviso, sem quebrar o resto (Tarefa 3).
3. Animação com expressão Molang desconhecida ou com erro de sintaxe: vale 0 e entra no
   aviso, a animação continua tocando (Tarefa 7).
4. Modelo de bloco com `parent` vanilla ou textura `#nome` sem definição: avisa e desenha
   o que der (Tarefa 5).
5. Abrir um segundo `.star` depois do primeiro: tudo do anterior some (lista, cena,
   animação rodando, emissor de partículas) e não fica nada pendurado (Tarefa 4).

---

### Tarefa 1: base da pasta, Three.js e testes

**Arquivos:**
- Criar: `index.html`, `style.css`, `js/app.js` (só a casca), `vendor/three.min.js`,
  `vendor/OrbitControls.js`, `vendor/LICENSE-three.txt`, `tests/helpers.js`,
  `package.json` (só `{"private": true, "scripts": {"test": "node --test tests/"}}`).

**Interfaces:**
- Produz: `tests/helpers.js` com `loadStar(name: string): Promise<ArrayBuffer>`, que lê
  `../exemplos/<name>/<name>.star`.

- [ ] **Passo 1:** baixar `three@0.147.0` com `npm pack three@0.147.0` numa pasta
  temporária e copiar, sem mudar nada, `build/three.min.js`,
  `examples/js/controls/OrbitControls.js` e `LICENSE` (como `LICENSE-three.txt`).
  Conferir por SHA-256 que as cópias são idênticas ao pacote.
- [ ] **Passo 2:** `index.html` carrega, nesta ordem, `vendor/three.min.js`,
  `vendor/OrbitControls.js` e os arquivos de `js/` das tarefas seguintes (`star`,
  `content`, `texture`, `scene`, `block`, `geo`, `anim`, `particle`, `app`). Layout do
  DESIGN: barra de cima com o botão "Abrir .star" (um `<input type="file" accept=".star">`
  escondido), lista à esquerda, área central, painel de baixo e o aviso amarelo. No
  celular (largura até 700 px), a lista vira gaveta com um botão "Conteúdo".
- [ ] **Passo 3:** um teste de fumaça `tests/smoke.test.js` que faz
  `require("../js/app.js")` sem DOM e não lança erro (a `app.js` só toca o DOM dentro de
  `NV.app.start()`, chamado por `index.html` no `DOMContentLoaded`).
- [ ] **Passo 4:** `node --test tests/` passa. Abrir `index.html` no Chrome mostra a tela
  vazia com o botão e a frase "Abra um arquivo .star para ver o conteúdo do seu mod".

### Tarefa 2: leitura do `.star` (zip e TOML)

**Arquivos:** criar `js/star.js` e `tests/star.test.js`.

**Interfaces:**
- Produz:
  - `NV.star.readZip(buf: ArrayBuffer): Promise<Map<string, Uint8Array>>`: lança
    `Error("não é um arquivo .star (zip)")` se não achar o fim do diretório central.
    Suporta método 0 (armazenado) e 8 (deflate, por `DecompressionStream("deflate-raw")`).
    Caminhos com `/`; pastas são ignoradas.
  - `NV.star.parseToml(text: string): object`: lança `Error` com o número da linha quando
    não entende algo.
  - `NV.star.text(bytes: Uint8Array): string` (UTF-8).

- [ ] **Passo 1: testes que falham**
  - `readZip` de `loadStar("mob_animado")` contém `manifest.toml` e
    `assets/geo/entity/bicho.geo.json`.
  - `readZip` de um `ArrayBuffer` com os bytes de `"oi"` rejeita com a mensagem acima.
  - `parseToml` de `'id = "a"\n[entity]\nbase = "minecraft:zombie"\n'` dá
    `{id: "a", entity: {base: "minecraft:zombie"}}`.
  - `parseToml` aceita listas `[0.1, 0.0]`, tabela inline `vars = { raios = 0 }`,
    `[[drops]]` duas vezes (vira lista de 2), `true`/`false`, inteiros, decimais
    negativos, comentários `#` no fim da linha e textos com `#` dentro das aspas.
  - `parseToml("x = ")` lança erro que contém "linha 1".
  - Todos os `.toml` de todos os `.star` de `../exemplos/` passam pelo `parseToml` sem
    erro.
- [ ] **Passo 2:** rodar `node --test tests/star.test.js` e ver falhar.
- [ ] **Passo 3:** implementar. TOML: só o subconjunto acima (sem datas, sem textos de
  várias linhas). Chaves com ponto (`a.b = 1`) viram tabelas aninhadas.
- [ ] **Passo 4:** rodar e ver passar.

### Tarefa 3: inventário do conteúdo

**Arquivos:** criar `js/content.js` e `tests/content.test.js`.

**Interfaces:**
- Consome: `NV.star.readZip`, `NV.star.parseToml`, `NV.star.text`.
- Produz `NV.content.build(files: Map<string, Uint8Array>): Content`, com:
  ```text
  Content = {
    manifest: {id, name, version},
    items:     [{id, toml, texture: string|null}],
    blocks:    [{id, toml, texture: string|null, model: string|null}],
    mobs:      [{id, toml, geo: string|null, texture: string|null,
                 animation: string|null, animations: {nome: id}}],
    particles: [{id, toml, textures: string[]}],
    textures:  [string],           // todo .png sob assets/textures/
    warnings:  [string]
  }
  ```
  Os caminhos são os do TOML (relativos à raiz do `.star`). O id é o nome do arquivo sem
  `.toml` (como o compilador faz para mobs e partículas) ou o `id` do TOML quando houver.
  Fontes: `behavior/items/*.toml`, `behavior/blocks/*.toml`, `behavior/mobs/*.toml`
  (`[visual]` e `[animations]`), `behavior/particles/*.toml` (`[particle].textures`).
  Sem `manifest.toml`: lança `Error("o .star não tem manifest.toml")`.

- [ ] **Passo 1: testes que falham**
  - `mob_animado`: um mob com `geo`, `texture` e `animation` preenchidos e `animations`
    com `idle` e `walk`.
  - `itens_e_funcoes`: o item `varinha` com `texture` `assets/textures/item/varinha.png`;
    `textures` contém esse caminho.
  - `pocoes`: a partícula `sangue` com pelo menos uma textura.
  - Um `Map` com `manifest.toml` e um mob cujo `[visual].model` não existe nos arquivos:
    o mob aparece, `geo` continua o caminho do TOML e `warnings` tem uma linha com o
    caminho que falta.
  - Um `Map` sem `manifest.toml` lança a mensagem acima.
- [ ] **Passo 2:** ver falhar. **Passo 3:** implementar. **Passo 4:** ver passar.

### Tarefa 4: interface, lista e texturas

**Arquivos:** criar `js/texture.js`; completar `js/app.js` e `style.css`; criar
`tests/app.test.js`.

**Interfaces:**
- Consome: `NV.star.readZip`, `NV.content.build`.
- Produz:
  - `NV.app.start()`;
  - `NV.app.open(buf: ArrayBuffer): Promise<void>`;
  - `NV.app.state` = `{files, content, view}`;
  - `NV.texture.show(container: HTMLElement, png: Uint8Array, warnings: string[]): View`.
- Toda visualização devolve `View = {dispose(): void, panel?: HTMLElement}`. A `app.js`
  chama `dispose()` da anterior antes de mostrar outra e ao abrir outro `.star`.

- [ ] **Passo 1: teste que falha** (`tests/app.test.js`, com DOM falso mínimo feito no
  próprio teste, sem bibliotecas):
  - `NV.app.open` com um buffer inválido põe a mensagem de erro em
    `NV.app.state.error` e deixa `content` nulo, sem lançar.
  - Abrir `mob_animado` e depois `pocoes`: no fim, `state.content.manifest.id` é
    `"pocoes"`, e o `dispose` da view anterior foi chamado uma vez (use uma view falsa
    registrada no estado).
- [ ] **Passo 2:** ver falhar.
- [ ] **Passo 3:** implementar:
  - a lista agrupada (Itens, Blocos, Mobs, Partículas, Texturas, cada um com a contagem);
  - clique abre a view do tipo;
  - arrastar e soltar um arquivo na página abre também;
  - o nome e a versão do mod na barra de cima.
  - Textura: `<canvas>` com `image-rendering: pixelated`, fundo xadrez, zoom de 1x a 32x
    por botões, roda e pinça, e o tamanho em pixels no painel.
  - Item: a textura do item pela mesma view; sem textura, a frase "Este item usa o visual
    de <template>".
- [ ] **Passo 4:** ver passar. Conferir no Chrome com `itens_e_funcoes.star`: a varinha e
  a lista de texturas aparecem; abrir outro `.star` troca tudo.

### Tarefa 5: cena 3D e blocos

**Arquivos:** criar `js/scene.js`, `js/block.js` e `tests/block.test.js`.

**Interfaces:**
- Produz:
  - `NV.scene.create(container: HTMLElement): Scene`, com:
    - `Scene = {three: THREE.Scene, camera, controls, add(obj), onFrame(fn: (dt) => void),
      dispose()}`;
    - chão quadriculado de 16x16 blocos, luz ambiente mais uma direcional, e
      OrbitControls com toque;
    - um laço de `requestAnimationFrame` que para no `dispose`.
  - `NV.scene.loadTexture(png: Uint8Array): THREE.Texture`, com `NearestFilter` e sem
    mipmaps.
  - `NV.block.modelBoxes(model: object, warnings: string[]): Box[]` (puro), com
    `Box = {from:[3], to:[3], rotation: {origin:[3], axis:"x"|"y"|"z", angle}|null,
    faces: {north|south|east|west|up|down: {uv:[4], texture: string}}}`. A `texture` sai
    já resolvida para o nome final (`#nome` seguido até o fim pela tabela `textures`).
  - `NV.block.show(container, block, files, warnings): View`.
- Regras:
  - `texture` vira um cubo 1x1x1.
  - `model` é lido pelo `modelBoxes`, em pixels de 0 a 16.
  - `<mod>:block/x` vem de `assets/textures/block/x.png`.
  - Sem `uv` na face, use o padrão do vanilla (a área da face no plano dela).
  - `parent` que não está no `.star` entra no aviso: `modelo pai não está no .star: <id>`.

- [x] **Passo 1: testes que falham**
  - Um modelo com um elemento `from [0,0,0] to [16,8,16]` e faces `#all` com
    `textures.all = "m:block/x"`: uma caixa com as 6 faces e textura `m:block/x`.
  - `"#a"` com `a: "#b"` e `b: "m:block/y"` resolve para `m:block/y`.
  - `"#z"` sem definição: a face fica sem textura e `warnings` ganha uma linha.
  - `parent: "minecraft:block/cube_all"`: `warnings` com a frase acima.
  - Face sem `uv` na caixa `[0,0,0]-[16,8,16]`: a face `north` tem `uv [0, 8, 16, 16]`.
- [x] **Passo 2:** ver falhar. **Passo 3:** implementar. **Passo 4:** ver passar.
- [x] **Passo 5:** conferir no Chrome com `bloco_sorteio.star`: o bloco aparece texturizado
  e gira com o mouse.

### Tarefa 6: modelos de mob (Bedrock)

**Arquivos:** criar `js/geo.js` e `tests/geo.test.js`.

**Interfaces:**
- Consome: `NV.scene.create`, `NV.scene.loadTexture`.
- Produz:
  - `NV.geo.boxUv(uv:[2], size:[3], mirror: bool): {north,south,east,west,up,down: [u0,v0,u1,v1]}`
    (puro, em pixels da textura). O layout é o padrão do Bedrock:
    - east `(u, v+d, d, h)`;
    - north `(u+d, v+d, w, h)`;
    - west `(u+d+w, v+d, d, h)`;
    - south `(u+2d+w, v+d, w, h)`;
    - up `(u+d, v, w, d)`;
    - down `(u+d+w, v, w, d)`, com o `v` invertido;
    - `mirror` troca east com west e espelha o `u` de todas.
    Aqui w, h e d são `size[0]`, `size[1]` e `size[2]`.
  - `NV.geo.build(geoJson: object, texture: THREE.Texture, warnings: string[]): Rig`, com
    `Rig = {root: THREE.Group, bones: Map<string, {group: THREE.Group, rest: {pos, rot, scale}}>}`.
- Convenções (as do Blockbench para o Bedrock; 1 bloco = 16 px):
  - pivô e origem com o `x` trocado de sinal;
  - rotações de osso e de cubo com `x` e `y` trocados de sinal, em ordem de Euler `ZYX`;
  - cubo de `origin` com `size`: em coordenadas do Three, vai de
    `x = -(origin.x + size.x)` até `-origin.x`;
  - `inflate` cresce a caixa para todos os lados sem mudar a UV;
  - cada osso é um `Group` posicionado no seu pivô em relação ao pivô do pai;
  - o modelo inteiro é escalado por 1/16.
- Formato: `minecraft:geometry[0]`; um `format_version` 1.8 (`geometry.*` na raiz) entra no
  aviso, sem quebrar.

- [x] **Passo 1: testes que falham**
  - `boxUv([0,0],[8,8,8],false).north` é `[8,8,16,16]`, e `.up` é `[8,0,16,8]`.
  - Com `mirror` verdadeiro, `east` e `west` trocam e cada `u0 > u1`.
  - `build` de `bicho.geo.json` (do `mob_animado`) com uma textura falsa: `bones` tem os
    ossos `cabeca`, `braco_esq` e `braco_dir`. O mundo do `cabeca` fica na altura do pivô
    dele dividida por 16. Para este teste, rode com o `three.min.js` carregado no Node
    por `require("../vendor/three.min.js")`, que expõe `THREE` no `module.exports`.
- [x] **Passo 2:** ver falhar. **Passo 3:** implementar. **Passo 4:** ver passar.
- [x] **Passo 5:** conferir no Chrome com `mob_animado` e `mob_zumbi`, comparando com o
  modelo aberto no Blockbench (se disponível) ou com a forma esperada (pé no chão, cabeça
  em cima).

### Tarefa 7: animações e Molang

**Arquivos:** criar `js/anim.js` e `tests/anim.test.js`.

**Interfaces:**
- Consome: `Rig` da Tarefa 6.
- Produz:
  - `NV.anim.molang(src: string, warnings: string[]): (ctx: {anim_time, life_time}) => number`.
    - Suporta números, `+ - * /`, menos unário, parênteses, `math.sin`, `math.cos`
      (graus, como no Bedrock), `math.abs`, `math.clamp(v,min,max)`, `math.lerp(a,b,t)`,
      `math.pi`, `math.random(a,b)`, `query.anim_time` / `q.anim_time`,
      `query.life_time` / `q.life_time`.
    - Nome desconhecido vira 0 e põe `Molang não suportado: <nome>` no aviso, uma vez por
      nome. Erro de sintaxe dá a função constante 0 e põe a expressão no aviso.
  - `NV.anim.sample(channel: object|array|number|string, t: number, warnings): [x,y,z]`.
    - Valor fixo (número, lista ou texto Molang) ou keyframes por tempo em segundos (texto
      como chave).
    - Keyframe simples `[x,y,z]` ou objeto `{pre, post, lerp_mode}`.
    - Interpolação linear; `catmullrom` usa os vizinhos; entre `post` de um e `pre` do
      próximo; antes do primeiro e depois do último, o valor da ponta.
  - `NV.anim.poseAt(animation: object, t: number, warnings): Map<osso, {rot?, pos?, scale?}>`.
    - `loop` igual a `true` dá `t mod animation_length`.
    - `false` para no fim.
    - `"hold_on_last_frame"` segura o fim.
    - Sem `animation_length`, o tamanho é o maior tempo de keyframe.
  - `NV.anim.apply(rig: Rig, pose)`: soma a `rot` à rotação de repouso (graus, com `x` e `y`
    trocados de sinal, como na Tarefa 6), soma a `pos` (pixels, `x` trocado de sinal) e
    multiplica pela `scale`.
  - `NV.anim.player(rig, animations: object, panel: HTMLElement): View`.
    - Lista das animações, nomeadas pelo `[animations]` do mob e pelas outras do arquivo.
    - Botões tocar e pausar, velocidade 0.25x, 0.5x, 1x e 2x.
    - Linha do tempo arrastável que mostra `tempo/total`.

- [x] **Passo 1: testes que falham**
  - `molang("1 + 2 * 3")({})` dá 7; `molang("math.sin(90)")({})` dá 1;
    `molang("q.anim_time * 2")({anim_time: 1.5})` dá 3.
  - `molang("query.is_on_fire")` dá 0 e um aviso com `query.is_on_fire`; chamar de novo
    não repete o aviso.
  - `molang("1 +")` dá 0 e um aviso.
  - `sample({"0": [0,0,0], "1.0": [10,0,0]}, 0.5)` dá `[5,0,0]`; `t = 2` dá `[10,0,0]`.
  - Keyframe `{"pre": [0,0,0], "post": [10,0,0]}` em 1.0: `t = 0.999` perto do valor
    anterior e `t = 1.0` dá `[10,0,0]`.
  - `poseAt` de `animation.bicho.idle` (`mob_animado`, `loop: true`, tamanho 2.0) em
    `t = 3.0` é igual a `t = 1.0`: a `cabeca` tem `rot` `[5,0,0]`.
- [x] **Passo 2:** ver falhar. **Passo 3:** implementar. **Passo 4:** ver passar.
- [x] **Passo 5:** conferir no Chrome: em `mob_animado`, `idle` e `walk` tocam, pausam e a
  linha do tempo arrasta.

### Tarefa 8: partículas

**Arquivos:** criar `js/particle.js` e `tests/particle.test.js`.

**Interfaces:**
- Consome: `NV.scene.create`, `NV.scene.loadTexture`.
- Produz:
  - `NV.particle.Sim`, uma classe pura com `new Sim(toml: object, rand: () => number)`,
    `spawn([x,y,z])`, `tick()`, `particles: P[]` e
    `P = {pos, prev, vel, age, lifetime, size, alpha, frame}`;
  - `NV.particle.show(container, particle, files, warnings): View`.
- Regras, iguais às do Starling
  (`sunrise-client-render/src/particles.rs`, `base_tick`, e `particles/mod_behaviour.rs`):
  - **A cada tick:**
    - `prev = pos`; `age += 1`;
    - remove quando a idade antes do incremento era `>= lifetime`;
    - `vel.y -= 0.04 * gravity`;
    - `pos += vel`;
    - `vel *= friction` nos três eixos;
    - no chão (`y <= 0`, com `pos.y` preso em 0), `vel.x` e `vel.z` também `*= 0.7`.
  - **Ao nascer:**
    - a velocidade é `velocity` mais, por eixo com jitter maior que 0,
      `(rand()*2 - 1) * velocity_jitter[eixo]`;
    - sem `velocity` e sem `velocity_jitter`, usa uma direção aleatória com velocidade
      `(rand() + rand() + 1) * 0.15 * 0.4`, e o aviso diz
      `velocidade padrão do jogo (aproximada)`.
  - **Padrões:** `gravity` 0, `friction` 0.98, `lifetime` `floor(4 / (rand()*0.9 + 0.1))`
    quando ausentes.
  - **`size` e `alpha`:** de `[começo, fim]` por `começo + (fim - começo) * clamp(idade/lifetime, 0, 1)`.
    O `size` é meia largura em blocos: o quadrado vai de `-size` a `+size`.
  - **Quadro** (n = número de texturas):
    - `age`: `floor(idade * (n - 1) / lifetime)`;
    - `loop`: `floor(idade / frame_ticks) mod n` (`frame_ticks` padrão 2);
    - `random`: sorteado ao nascer;
    - `first` ou ausente: 0.
  - **Desenho:**
    - 20 ticks por segundo, interpolando a posição entre `prev` e `pos` com a fração do
      tick;
    - cada partícula é um quadrado virado para a câmera, com transparência;
    - no painel, tocar, pausar e reiniciar, e "uma a cada N ticks" (1 a 20, padrão 2).

- [ ] **Passo 1: testes que falham** (com `rand` fixo em 0.5, o que zera o jitter)
  - `gravity: 1, friction: 1, velocity: [0,0,0], lifetime: 10`: depois de 1 tick, `vel.y`
    é `-0.04` e `pos.y` é `9.96` (a partícula nasce em `y = 10`, longe do chão).
  - `friction: 0.5, velocity: [1,0,0], gravity: 0`: depois de 1 tick, `pos.x` é 1 e
    `vel.x` é 0.5.
  - `lifetime: 3`: a partícula existe depois de 3 ticks e some no 4º.
  - `size: [1, 0], lifetime: 10`: na idade 5, o `size` é 0.5.
  - Com 4 texturas e `animation: "loop", frame_ticks: 3`: na idade 7, o quadro é 2; com
    `"age"` e `lifetime: 9`, na idade 6, o quadro é 2.
  - Chão: `velocity: [1,-1,0], friction: 1`, nascendo em `y = 0`: depois de 1 tick,
    `pos.y` é 0 e `vel.x` é 0.7.
- [ ] **Passo 2:** ver falhar. **Passo 3:** implementar. **Passo 4:** ver passar.
- [ ] **Passo 5:** conferir no Chrome com `pocoes.star`: a `sangue` sai do ponto, cai ou
  sobe conforme o TOML, e o tocar, pausar e reiniciar funcionam.

### Tarefa 9: documentação e créditos

**Arquivos:**
- Criar: `README.md` (em inglês) e `README.pt-BR.md`.
- Modificar: `../README.md`, `../README.pt-BR.md`, `../../README.md`,
  `../../README.pt-BR.md`, `../../NOTICE.md` e `../../CHANGELOG.md` (seção 1.1.0 em
  desenvolvimento).

- [ ] **Passo 1:** os READMEs dizem como abrir o visualizador e o que ele mostra. Dizem
  também o que fica de fora (editar, abrir pasta, Lua, sons) e o aviso do celular do
  DESIGN.
- [ ] **Passo 2:** o crédito do Three.js (r147, MIT, "three.js authors") entra no
  `NOTICE.md` e nos READMEs, apontando para `vendor/LICENSE-three.txt`.
- [ ] **Passo 3:** o `CHANGELOG.md` ganha uma linha na 1.1.0: "Native View: a viewer in
  the browser for the textures, items, blocks, mob models with animations and particles
  of a `.star`".
- [ ] **Passo 4:** `node --test tests/` passa inteiro; os testes do StarlingNative
  (`python3 -m unittest discover -s testes`, na pasta do StarlingNative) continuam
  passando.
