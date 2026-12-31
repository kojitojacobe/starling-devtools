# DevTools para o Starling

[English](README.md) | Português

A **DevTools** é um conjunto de ferramentas e tecnologias experimentais para
desenvolvedores de mods do **Starling** (o cliente Sunrise, uma reimplementação do
Minecraft em Rust). Ela reúne o necessário para criar, conferir, empacotar e manter mods
`.smod`: geradores de projeto, um verificador estático, um empacotador, uma cópia
pesquisável da API de mods, uma biblioteca de modelos e animações, documentação e
orientações para assistentes de IA.

A peça central é o **StarlingNative**, um compilador experimental que transforma mods
escritos em TOML e Lua em pacotes `.smod` prontos para instalar, sem exigir conhecimento
de Rust.

A DevTools é voltada a desenvolvedores: é um ambiente de trabalho para explorar o que os
mods do Starling conseguem fazer, não um produto acabado para jogadores.

| | |
| --- | --- |
| **Documentação** | **[kojitojacobe.github.io/starling-devtools](https://kojitojacobe.github.io/starling-devtools/)** |
| **Versão** | 2.3.1 ([changelog](CHANGELOG.md), em inglês) |
| **Jogo** | Starling 0.9.2 (API da preview-2026.12.05: `game = "26.3"`, `api = "0.2"`, `sunrise = 7a34d592`) |
| **Requisitos** | Python 3.11 ou mais novo (só a biblioteca padrão). Rust e cargo só para mods nativos |
| **Licença** | GPL-3.0-only, com manutenção dos créditos e exceção para mods ([NOTICE.md](NOTICE.md)) |
| **Estado** | Experimental ([o que isso significa](#estado-do-projeto)) |

---

## Sumário

1. [Visão geral](#visão-geral)
   - [Estado do projeto](#estado-do-projeto)
2. [StarlingNative: mods sem Rust](#starlingnative-mods-sem-rust)
3. [Ferramentas para mods nativos](#ferramentas-para-mods-nativos)
4. [Referência da API do Starling](#referência-da-api-do-starling)
5. [RustGeckoLib: modelos e animações do Blockbench](#rustgeckolib-modelos-e-animações-do-blockbench)
6. [Documentação e checklist de entrega](#documentação-e-checklist-de-entrega)
7. [Skills para o Claude Code](#skills-para-o-claude-code)
8. [Idioma e nomes em inglês](#idioma-e-nomes-em-inglês)
9. [Instalar um mod no jogo](#instalar-um-mod-no-jogo)
10. [Testes](#testes)
11. [Licença e créditos](#licença-e-créditos)

---

## Visão geral

| Componente | Finalidade |
| --- | --- |
| [`StarlingNative/`](StarlingNative/) | Compilador de **starmods**: conteúdo em TOML, comportamento em Lua, saída em `.smod` |
| [`Tools/`](Tools/) | Ferramentas para mods nativos (Rust): criar, conferir, compilar, empacotar, buscar na API |
| [`crates/`](crates/) | Cópia da API de mods do Starling da versão suportada: a fonte da verdade |
| [`lib/RustGeckoLib/`](lib/RustGeckoLib/) | Modelos e animações do Blockbench para mods nativos (port do GeckoLib) |
| [`Documentacao/`](Documentacao/) | API por tema, documentação oficial, erros conhecidos, lacunas da documentação |
| [`skills/`](skills/) | 15 skills que ensinam ao Claude Code os padrões e o fluxo de trabalho do kit |
| [`ilibs.toml`](ilibs.toml) | Bibliotecas embutíveis e suas versões |
| [`VERSION`](VERSION) | O número de versão único do kit inteiro |

### Estado do projeto

A DevTools é **experimental**. O próprio Starling é recente, e a API de mods ainda muda
entre versões; estas ferramentas acompanham de perto, mas são antes de tudo ferramentas
de pesquisa e desenvolvimento.

| Tecnologia | Maturidade |
| --- | --- |
| `Tools/` (criar, conferir, empacotar, buscar na API) | Estável no uso diário; usada nos mods publicados do autor |
| Referência da API (`crates/`, `Documentacao/`) | Cópia exata da API da versão suportada |
| RustGeckoLib | Usada em mods publicados; segue de perto o comportamento do GeckoLib |
| Compilador StarlingNative | Experimental: compilador e testes completos, recursos principais testados no jogo; os métodos de script mais novos (dados salvos, mundo, inventário) por enquanto só foram conferidos por compilação |
| Lua 5.4 Unbreakable | Experimental: modo de linguagem tipada novo, introduzido na 1.0.0 |
| Native View | Experimental, introduzido na 1.1.0: mostra texturas, itens, blocos e mobs em 3D, animações e partículas de um `.star` no navegador; uma prévia que pode ser diferente do jogo |
| Eventos e gatilhos da 1.1.0 | Conferidos por compilação (`cargo check`); ainda não testados no jogo |
| HUD da 1.2.0 | Testado no jogo com o exemplo `interface_mana` (controles do TOML e `:set_hud_value`) |
| Scripts `on_draw`, barras de chefe, avisos e placar da 1.2.0 | Conferidos por compilação (`cargo check`); ainda não testados no jogo |
| Rotação, forma e assento de blocos, os 20 métodos e os 10 gatilhos da 1.3.0 | Conferidos por compilação (`cargo check`); ainda não testados no jogo |
| Os 200 métodos e os 250 gatilhos e eventos da 2.0.0 | Conferidos por compilação (`cargo check`); ainda não testados no jogo |
| Minérios, listas, `require`, aparências de mob e placas da 2.1.0 | Testados no jogo |
| Olhar em volta no `:view_from` (2.2.0) | Testado no jogo com o Intruder |
| Os 328 métodos, 329 gatilhos e 50 eventos novos da 2.2.0 | Conferidos por testes e compilação; o starmod de teste compila e funciona no jogo, mas nem todos foram experimentados um a um. Achou um erro? Abra uma issue |
| Livros, conquistas, profissões, armadura 3D, camadas de mob, assentos e os outros recursos da 2.3.0 | Usados num mod grande, jogado no jogo; nem toda opção foi experimentada uma a uma |
| O tick mais leve dos mobs no servidor (2.3.1) | Jogado com o Ice and Fire em alguns celulares: rodou bem em uns, ainda lento em um mais fraco (Adreno 618) |
| Menus, armazenamento, teclas, armaduras, trocas, comida, projéteis e os outros recursos da 2.1.0 | Conferidos por testes e compilação (`cargo check`); ainda não confirmados no jogo |

Na prática: construa com confiança, teste cada mod no jogo antes de publicar e relate o
que se comportar diferente da documentação.

### Duas formas de fazer um mod

- **Starmod** (recomendado para a maioria dos mods): TOML e Lua, compilados pelo
  StarlingNative. Itens, blocos, mobs, receitas, poções, partículas, sons, overlays, comandos
  e comportamento por script, sem escrever Rust.
- **Mod nativo**: código Rust sobre a API do Starling, para o que o formato starmod não
  cobre. A pasta `Tools/` cria, confere e empacota esses mods.

---

## StarlingNative: mods sem Rust

> **Tecnologia experimental.** O StarlingNative gera código Rust a partir de Lua e TOML; o
> código gerado é conferido com `cargo` nos testes, mas cada método de script novo ainda
> deve ser confirmado no jogo.

O StarlingNative compila um **starmod** (uma pasta, ou um arquivo `.star`, com TOML,
scripts Lua e assets) em um `.smod` nativo. Os scripts Lua são traduzidos para Rust e
conferidos na compilação: os erros aparecem com arquivo, linha e coluna antes de o mod
chegar ao jogo.

### Recursos

| Área | O que um starmod pode declarar |
| --- | --- |
| Conteúdo | Itens, ferramentas, armaduras com bônus de conjunto, blocos (com modelo 3D ou que guardam itens), mobs, mudanças em mobs vanilla, projéteis, trocas de aldeão, minérios que nascem no mundo, receitas, efeitos e poções, partículas, sons, tipos de dano, regras de spawn |
| Visual | Modelos e animações do Blockbench (via RustGeckoLib), várias aparências por mob, controles de animação, HUD, overlays, menus com botões, shaders (filtros de tela, céu e shaderpacks) |
| Comportamento | Scripts Lua em mobs, itens, blocos e efeitos; funções disparadas por comando, tecla, timer ou mais de 200 gatilhos do jogador e do mundo (entrar, pular, levar dano, explosão, plantação crescer...) |
| API de script | 536 métodos: movimento, combate, efeitos, inventário, encantamentos, mundo, blocos, biomas, estruturas, mobs, projéteis, aldeões, texto flutuante, times, sons, partículas, regras do jogo, dados salvos e mais |
| Dados salvos | Números guardados no mundo, em entidades e em blocos, e textos guardados no jogador, mantidos no save |
| Opções | Menu de opções do mod no jogo, lido nos scripts com `config("grupo.nome")` |
| Linguagens | Subconjunto do Lua 5.4, com listas (`map`, `filter`, `reduce`...) e módulos (`require`), ou **Lua 5.4 Unbreakable**, com tipos obrigatórios, classes e contratos (`.target`) conferidos na compilação |

Há [extensões para o Zed e o VS Code](https://kojitojacobe.github.io/starling-devtools/editores/instalar-no-zed/) que
mostram os erros ao salvar e completam os métodos.

### Começo rápido

```bash
python3 StarlingNative/ferramentas/novo_starmod.py meu_mod     # cria ./meu_mod com um exemplo funcionando
python3 StarlingNative/ferramentas/empacotar_starmod.py meu_mod  # gera meu_mod-0.1.0.star e meu_mod-0.1.0.smod
```

O `.smod` gerado é instalado como qualquer outro mod ([veja abaixo](#instalar-um-mod-no-jogo)).

### Estrutura de um starmod

```text
meu_mod/
├── manifest.toml              id, nome, versão, autor
├── starconfig.toml            opções do compilador (opcional)
├── assets/
│   ├── textures/item/rubi.png
│   ├── lang/pt_br.json
│   └── sounds/...
└── behavior/
    ├── items/rubi.toml        um arquivo por item
    ├── blocks/  mobs/  recipes/  effects/  particles/  overlays/  hud/  func/ ...
    └── scripts/
        ├── items/rubi.lua     comportamento do item "rubi"
        ├── mobs/guardiao.lua  comportamento do mob "guardiao"
        └── func/presente.lua  uma função (comando, gatilho ou timer)
```

### Exemplo 1: um item com comportamento

`behavior/items/rubi.toml`

```toml
id = "rubi"
name = "Rubi"
template = "minecraft:diamond"
max_stack_size = 64
rarity = "uncommon"
texture = "assets/textures/item/rubi.png"
```

`behavior/scripts/items/rubi.lua`

```lua
-- Clique direito: cura 2 corações, uma vez a cada 5 segundos.
function on_use(jogador)
  if jogador:cooldown("cura", 100) then       -- 100 ticks = 5 segundos
    jogador:heal(4)
    jogador:play_sound("minecraft:block.amethyst_block.chime")
    jogador:action_bar("O rubi brilha e te cura.")
    return true                               -- consome o clique
  end
  jogador:action_bar("O rubi ainda está recarregando...")
  return false
end
```

### Exemplo 2: um mob

`behavior/mobs/guardiao.toml`

```toml
id = "guardiao"
name = "Guardião de Pedra"
base = "minecraft:zombie"

[attributes]
"minecraft:max_health" = 40.0
"minecraft:movement_speed" = 0.23

[spawn_egg]
base_color = "#5A5A5A"
spot_color = "#C9A7FF"
```

`behavior/scripts/mobs/guardiao.lua`

```lua
vars = { avisou = false }

function on_spawn(mob)
  mob:set_held_item("minecraft:stone_sword")
end

function on_tick(mob)
  if not mob:cooldown("olhar", 20) then return end  -- uma vez por segundo
  local alvo = mob:nearest("player", 8)
  if alvo and not mob.vars.avisou then
    alvo:tell("O Guardião de Pedra viu você.")
    mob:add_effect("minecraft:resistance", 200)
    mob.vars.avisou = true
  end
end

function on_hurt(mob, dano, fonte)
  return dano / 2                                   -- leva metade do dano
end
```

Um mob também pode usar modelo e animações do Blockbench: acrescente as seções `[visual]`
e `[animations]` (veja `StarlingNative/docs/02-conteudo/mobs.md`).

### Exemplo 3: um comando e dados salvos

`behavior/func/presente.toml`

```toml
script = "scripts/func/presente.lua"

[[trigger]]
type = "command"      # /presente
command = "presente"

[[trigger]]
type = "join"         # também roda quando um jogador entra
```

`behavior/scripts/func/presente.lua`

```lua
function run(jogador)
  local visitas = jogador:add_world_number("visitas")   -- salvo com o mundo
  jogador:give("minecraft:bread", 3)
  jogador:show_title("Bem-vindo!", "Visita número " .. tostring(visitas))
end
```

Um bloco também pode guardar os próprios dados:

```lua
-- behavior/scripts/blocks/contador.lua
function on_use(jogador, ponto)
  local cliques = jogador:add_block_number(ponto, "cliques")
  jogador:action_bar("Clicado " .. tostring(cliques) .. " vezes")
  return true
end

function on_break(jogador, ponto)
  jogador:clear_block_data(ponto)     -- o próximo bloco posto aqui começa do zero
  return true
end
```

### Exemplo 4: Lua 5.4 Unbreakable

Mods maiores podem ligar o **Lua 5.4 Unbreakable** no `starconfig.toml`. Toda variável,
parâmetro, retorno e campo passa a ter tipo, há classes, e toda função é conferida,
inclusive as que nenhum evento chama ainda. As palavras da linguagem são em inglês.

```toml
# starconfig.toml
lua = "5.4-unbreakable"
```

```lua
class Mago
  mana: number = 100

  function gastar(self, custo: number): boolean
    if self.mana < custo then return false end
    self.mana = self.mana - custo
    return true
  end
end

vars = { mago: Mago = Mago.new() }

function on_use(jogador: entity): boolean
  local m: Mago = jogador.vars.mago
  if m:gastar(30) then
    jogador:add_world_number("feiticos")
    jogador:action_bar("Mana: " .. tostring(m.mana))
    return true
  end
  return false
end
```

Tipos: `number`, `string`, `boolean`, `entity`, `vec`, `list`, `damage_source` e nomes de
classe.

### Os erros aparecem antes do jogo

```text
Compilação recusada. Corrija os erros abaixo:
  behavior/scripts/items/rubi.lua:2:1: o parâmetro 'jogador' de on_use precisa de tipo: jogador: entity
```

Campos desconhecidos, métodos inexistentes, tipos de argumento errados, ids inválidos e
texturas grandes demais são recusados na compilação, cada um com uma sugestão.

### Documentação

| Página | Conteúdo |
| --- | --- |
| [`StarlingNative/docs/README.md`](StarlingNative/docs/README.md) | Índice |
| `docs/01-comecando/` | Primeiros passos, estrutura, manifesto, `starconfig.toml`, exemplos |
| `docs/02-conteudo/` | Itens, blocos, mobs, receitas, efeitos, partículas, sons, HUD, overlays, filtros, opções |
| `docs/03-scripts/` | A linguagem, os eventos de cada tipo, funções, limitações, Lua 5.4 Unbreakable |
| `docs/04-referencia/` | Referência gerada de todos os métodos, eventos, gatilhos e globais |
| `docs/05-desenvolvimento/` | Como o compilador funciona e como estendê-lo |

Há 29 starmods de exemplo completos em
[`StarlingNative/exemplos/`](StarlingNative/exemplos/), de um item simples a mobs
animados, poções, menus e dados salvos. A [galeria](https://kojitojacobe.github.io/starling-devtools/exemplos/galeria/) mostra os melhores.

### Intruder: um mod conceito de terror

O [Intruder](https://kojitojacobe.github.io/starling-devtools/exemplos/intruder/) é um mod de terror inteiro em starmod: de dia, ele observa
você entre as árvores; à noite, entra na sua casa. A página explica o mod e tem o `.smod`, para
jogar, e o `.star`, para estudar.


### Native View (experimental)

[`StarlingNative/Native View/`](StarlingNative/Native%20View/README.pt-BR.md) é um
visualizador que roda no navegador: abra o `index.html`, escolha um `.star` e veja as
texturas, os itens, os blocos e mobs em 3D (textura, geometria e animações) e as partículas (com a física e
a animação de quadros) sem compilar e sem abrir o jogo.

### Ice and Fire: um mod grande portado para starmod

O [Ice and Fire](https://kojitojacobe.github.io/starling-devtools/exemplos/ice-and-fire/) é um port não oficial do Ice and Fire: Dragons, com dragões para domar e montar,
um bestiário e 30 criaturas. Ele é pesado: o desempenho varia de dispositivo para dispositivo.

---

## Ferramentas para mods nativos

Para mods escritos em Rust sobre a API do Starling. Todas rodam a partir da raiz do
repositório.

### `Tools/novo_smod.py`: criar um mod

Cria a pasta de um mod novo com manifesto válido, `Cargo.toml` preso à versão suportada
do Starling, `src/lib.rs` com o comando `/<mod> debug` e a limpeza de estado, arquivos de
idioma e um `AGENTS.md` que explica o Starling para um assistente de IA.

```bash
python3 Tools/novo_smod.py meu_mod                          # mod nativo (Rust)
python3 Tools/novo_smod.py meu_mod --conteudo               # só conteúdo (assets e data, sem Rust)
python3 Tools/novo_smod.py meu_mod --geckolib               # nativo com a RustGeckoLib embutida
python3 Tools/novo_smod.py meu_mod --original "Algum Mod"   # um port, com créditos ao original
```

### `Tools/compilar.py`: conferir e compilar um mod

Confere um mod nativo em segundos, sem compilar, e depois, se pedido, roda um
`cargo check` de verdade. Cada mensagem traz um código, a posição exata e uma dica que
aponta para a documentação.

```bash
python3 -I Tools/compilar.py meu_mod                                    # checagem rápida (segundos)
python3 -I Tools/compilar.py meu_mod --cargo --sdk <código do Starling> # compilação de verdade
python3 -I Tools/compilar.py meu_mod --corrigir                         # aplica as correções seguras
```

```text
src/lib.rs:62:30: aviso[J002]: método no estilo Java (camelCase)
  dica: a API do Starling é snake_case e quase sem getters: `e.position(host)`, `event.player`
src/lib.rs:62:31: erro[A002]: `getHealth(host, ..)` não existe em nenhum handle da API
  dica: parecidos: `set_health` (Documentacao/API/Handles/LivingRef.md), `health` (...)
checagem rápida: 1 erro(s), 1 aviso(s)
```

| Código | Confere |
| --- | --- |
| `P` | Pacote: manifesto, `Cargo.toml`, texturas de até 512x512, JSON, componentes de dados |
| `S` | Sintaxe Rust |
| `H`, `R` | Hooks e Parts: nomes e assinaturas |
| `I`, `A`, `E` | Imports, métodos de host e de handle, campos de evento |
| `J` | Restos de Java (`null`, `getInstance()`, getters em camelCase) |
| `G` | Estado global que não é zerado ao trocar de mundo |

O primeiro `--cargo` compila o SDK do Starling uma vez (10 a 15 minutos); depois leva
segundos, porque a pasta de build é compartilhada entre os mods.

### `Tools/empacotar_smod.py`: empacotar um mod

```bash
python3 -I Tools/empacotar_smod.py meu_mod        # gera meu_mod.smod
```

O empacotador valida o manifesto e o pin nativo, aceita só os arquivos permitidos,
recusa executáveis e links, confere JSON e tamanho das texturas e gera um arquivo
determinístico.

### `Tools/buscar_api.py`: buscar na API do Starling

Responde "isto existe, e qual é a assinatura exata?" a partir dos crates da API.

```bash
python3 -I Tools/buscar_api.py hurt                    # qualquer nome: método, hook, tipo
python3 -I Tools/buscar_api.py LivingRef::knockback    # um método, com o comentário oficial
python3 -I Tools/buscar_api.py --metodos LivingRef     # todos os métodos de um handle
python3 -I Tools/buscar_api.py --texto scoreboard      # procura nos comentários oficiais
```

```text
LivingRef: 80 métodos
absorption, add_attribute_modifier, add_effect, alive, apply_consume_effect, arrow_count, ...
```

### Ferramentas de manutenção

| Ferramenta | Finalidade |
| --- | --- |
| `Tools/atualizar_crates.py` | Copia os crates da API de uma versão nova do Starling para `crates/`, com a licença e sem caminhos locais |
| `Tools/gerar_api_docs.py` | Refaz `Documentacao/API` a partir do código do Starling (só comentários oficiais e assinaturas) |

---

## Referência da API do Starling

As APIs são confirmadas nesta ordem de confiança:

1. **`crates/starling-12.05/`**: os crates da API de mods do Starling e o código que o
   build gera (`gerado/`). Se um nome não está ali, ele não existe. Mapa da pasta:
   [`crates/starling-12.05/INDICE.md`](crates/starling-12.05/INDICE.md). Atalho:
   `Tools/buscar_api.py`.
2. **`Documentacao/Lacunas/`**: APIs que faltavam na documentação, já conferidas no
   código, com exemplos.
3. **`Documentacao/API/`**: a API organizada por tema (hooks, handles, parts, registro,
   tipos), com uma tabela NeoForge → Starling para ports.

---

## RustGeckoLib: modelos e animações do Blockbench

A [`lib/RustGeckoLib/`](lib/RustGeckoLib/) é uma adaptação não oficial do **GeckoLib
4.9.6** para o Starling, escrita em Rust sobre a API de mods, sem crates externos. Ela lê
os arquivos `.geo.json` e `.animation.json` exportados pelo Blockbench e anima entidades,
blocos, itens, armaduras e o jogador (primeira e terceira pessoa), com controladores,
transições, mais de 30 curvas de easing, Molang, animações disparadas e eventos de
keyframe.

- Mods nativos: `python3 Tools/novo_smod.py meu_mod --geckolib`.
- Starmods: usada sozinha quando um mob ou bloco declara um modelo.
- Guia completo: [`lib/RustGeckoLib/README.md`](lib/RustGeckoLib/README.md) (licença MIT).

---

## Documentação e checklist de entrega

| Pasta | Conteúdo |
| --- | --- |
| `Documentacao/API/` | A API do Starling por tema, gerada dos comentários oficiais |
| `Documentacao/Basicas/` | Noções básicas e cópia da documentação oficial do Starling |
| `Documentacao/Erros/` | Erros já cometidos em ports reais (sintoma, causa, correção, prevenção) e o checklist antes de entregar um mod |
| `Documentacao/Lacunas/` | APIs achadas fora da documentação, com fonte e exemplos |

Antes de entregar, siga [`Documentacao/Erros/README.md`](Documentacao/Erros/README.md).
Nenhum mod deve ser chamado de final antes de ser testado no jogo.

---

## Skills para o Claude Code

A pasta [`skills/`](skills/) tem 15 skills que ensinam ao Claude Code os padrões e o fluxo
de trabalho deste kit. Copie as pastas que quiser para `.claude/skills/` do seu projeto.

| Skill | Uso |
| --- | --- |
| `padrao-rust-mod-nativo` | **Padrão de código**: Rust em mods nativos |
| `padrao-lua-starmod` | **Padrão de código**: Lua em starmods |
| `padrao-python-devtools` | **Padrão de código**: Python deste kit |
| `padrao-conteudo-e-assets` | **Padrão de código**: ids, texturas, sons, traduções, manifesto |
| `buscar-api-starling` | Confirmar uma API nos crates antes de usar |
| `novo-mod-nativo` | Começar um mod nativo ou só de conteúdo |
| `compilar-e-corrigir-mod` | Conferir, compilar e corrigir um mod nativo |
| `empacotar-e-entregar-smod` | Empacotar e entregar um `.smod` |
| `ia-de-mob-no-tick` | Escrever IA de mob que funciona no Starling |
| `port-de-mod-neoforge` | Portar um mod NeoForge, com licenças e créditos |
| `geckolib-modelos` | Usar modelos e animações da RustGeckoLib |
| `starmod-novo-recurso` | Acrescentar um recurso ao compilador StarlingNative |
| `starmod-unbreakable` | Escrever e converter scripts em Lua 5.4 Unbreakable |
| `atualizar-versao-starling` | Levar o kit para uma versão nova do Starling |
| `versao-e-changelog` | Números de versão e changelogs |

`StarlingNative/skills/` tem mais duas, para ensinar starmods: `professor-starmod` (aulas e
exercícios) e `revisor-starmod` (revisa o mod de um aluno).

---

## Idioma e nomes em inglês

Cada ferramenta tem também um nome em inglês, que roda o mesmo programa com as mesmas
opções. Os nomes em português continuam funcionando.

| Nome em inglês | Nome em português |
| --- | --- |
| `Tools/new_mod.py` | `Tools/novo_smod.py` |
| `Tools/check_mod.py` | `Tools/compilar.py` |
| `Tools/pack_smod.py` | `Tools/empacotar_smod.py` |
| `Tools/search_api.py` | `Tools/buscar_api.py` |
| `Tools/update_crates.py` | `Tools/atualizar_crates.py` |
| `Tools/generate_api_docs.py` | `Tools/gerar_api_docs.py` |
| `StarlingNative/tools/new_starmod.py` | `StarlingNative/ferramentas/novo_starmod.py` |
| `StarlingNative/tools/pack_starmod.py` | `StarlingNative/ferramentas/empacotar_starmod.py` |

As mensagens do StarlingNative seguem o `starconfig.toml`:

```toml
error_language = "en"  # erros do compilador em inglês
log_language = "en"    # saída das ferramentas e log em inglês
```

---

## Instalar um mod no jogo

1. Importe o `.smod` no launcher (aba Mods), ou copie para a pasta
   `sunrise-native-mods`.
2. Abra a aba Mods e clique em **Compilar**.
3. Reinicie o jogo.

---

## Testes

```bash
cd StarlingNative
python3 -m unittest discover -s testes     # testes do compilador (segundos)
python3 testes/checar_cargo.py             # cargo check de verdade em todos os exemplos
```

O `checar_cargo.py` precisa do cargo e do código do Starling ao lado desta pasta
(`../starling/<versão>/crates/sunrise-mod-api`).

---

## Licença e créditos

A DevTools é software livre sob a **GNU General Public License, versão 3 apenas**
([LICENSE](LICENSE)), com dois termos adicionais descritos em [NOTICE.md](NOTICE.md):

- **Créditos.** Toda cópia ou versão modificada precisa manter os créditos dos autores
  originais, e uma versão modificada precisa dizer que foi modificada e por quem.
- **Seus mods são seus.** Os arquivos que a DevTools copia ou gera dentro de um mod (como
  o runtime do StarlingNative e o código gerado de um starmod) podem ser usados sob
  qualquer licença que o autor do mod escolher.

Você pode usar, copiar, compartilhar e modificar a DevTools; toda versão distribuída
continua aberta, nos mesmos termos.

Partes com outras licenças:

| Caminho | Licença |
| --- | --- |
| `crates/`, `Documentacao/Basicas/Docs-oficiais/` | PolyForm Shield 1.0.0 com os Sunrise Additional Terms. Required Notice: Copyright The Sunrise contributors (https://github.com/sunrise-org/sunrise) |
| `lib/RustGeckoLib/` | MIT. Adaptação do GeckoLib, de Gecko e equipe do GeckoLib |

**Créditos:** Kojito Jacobe, com Claude (Anthropic). GeckoLib: Gecko, Eliot, AzureDoom,
DerToaster, Tslat e Witixin. Starling e Sunrise: The Sunrise contributors.
