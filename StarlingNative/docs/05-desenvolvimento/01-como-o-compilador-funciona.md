# Como o compilador funciona

`core/compiler/pipeline.py` é a orquestração: lê o `.star`, valida manifesto e
arquivos, chama os compiladores de behavior, cria manifest/arquivos Sunrise,
gera o adapter Rust quando necessário e só empacota se não houver diagnósticos.

| Módulo | Responsabilidade |
| --- | --- |
| `core/cli.py` e `core/__main__.py` | Interface de linha de comando e códigos de saída |
| `core/compiler/` | Pipeline de validação e geração; `core/compiler/__init__.py` preserva a API `compile_addon` |
| `core/archive/reader.py` | Leitura do `.star` (zip) e recusas de caminhos inseguros, duplicatas, executáveis, symlinks e arquivos grandes |
| `core/archive/writer.py` | Escrita determinística e releitura para conferir o `.smod` |
| `core/compat.py` | O formato até a 2.0.0: passa pastas, cabeçalhos, scripts e métodos antigos para os nomes de hoje, com aviso. O resto do compilador só conhece o formato novo |
| `core/validation/sound.py` | Confere se cada som é Ogg Vorbis de verdade |
| `core/validation/common.py` | Leitura TOML, diagnósticos e helpers compartilhados |
| `core/behaviors/mobs.py` | Validação/geração de mobs (chaves do topo, `[attributes]`, `[visual]`, `[ai]`...) |
| `core/behaviors/controls.py` | Esquema e validação dos estados de animação |
| `core/behaviors/items.py` | Validação e geração de itens |
| `core/behaviors/armor.py` | `[armor]` dos itens: peça, visual no corpo e conjuntos; o bônus roda em `core/script/metodos/armadura.rs` |
| `core/behaviors/trades.py` | Validação e geração das trocas de aldeão |
| `core/behaviors/blocks.py` | Validação e geração de blocos |
| `core/behaviors/recipes.py` | Validação e geração de receitas de crafting |
| `core/behaviors/spawn_rules.py` | Validação e geração de modifiers de spawn em biomas |
| `core/behaviors/worldgen.py` | Validação e geração de minérios no mundo |
| `core/projectiles/` | Projéteis: validação, o tipo arremessado do Starling e o `src/sm_projetil.rs` (rastro, impacto, `:shoot()`) |
| `core/forms/` | Menus com botões: validação, o diálogo do jogo e a resposta no servidor |
| `core/script/lexer.py`, `parser.py` | Lua (subconjunto) -> tokens -> árvore |
| `core/script/api.py` | O que o script enxerga: tipos, eventos, métodos e padrões |
| `core/script/gerador/` | Confere tipos e escreve `src/script_<mob>.rs`; um arquivo por assunto (comandos, expressões, chamadas, métodos...), mapa no `README.md` da pasta |
| `core/script/contrato/` | Os contratos (`.target`): leitor, avaliador das funções em Python, jogo de mentira (`mundo.py`), entradas de teste e trocas de operador. Mudou uma conta em `gerador/` ou `runtime.rs`? Mude também em `avaliador.py` e rode `testes/checar_contratos.py` |
| `core/script/runtime.rs` | Funções Rust que o código gerado chama (vai para o mod como `src/sm_rt.rs`) |
| `core/script/estado.rs` | Situações de animação que só o servidor conhece (`SERVER_STATES` de `controls.py`), enviadas a quem vê o mob |
| `core/native/ganchos.py` | Tabelas gatilho/evento → hook do Starling, e quem junta tudo num método por hook |
| `core/script/metodos/*.rs` | Mais métodos, por assunto; cada arquivo só vai para o mod que usa um deles (`src/sm_<nome>.rs`) |
| `core/native/librs.py` | `src/lib.rs` (hooks) e `Cargo.toml` |
| `core/native/geckolib.py` | Cópia da RustGeckoLib para `src/geckolib/` |
| `core/vanilla/` | Mobs vanilla modificados (`behavior/vanilla/`) |
| `core/spawn_egg/` | Textura do ovo de spawn pintada com as cores |
| `core/func/` | Funções e gatilhos (`behavior/func/`) |
| `core/conf/` | Opções do mod (`behavior/conf/config.toml`) e o `src/sm_conf.rs` |
| `core/hud/` | HUD (`behavior/hud/`) e o `src/sm_ui.rs` |
| `core/overlays/` | Overlays (`behavior/overlays/`) e o `src/sm_tela.rs` |
| `core/particles/` | Partículas próprias (`behavior/particles/`) |
| `core/effects/` | Efeitos próprios (`behavior/effects/`) |
| `core/damage_types/` | Tipos de dano (`behavior/damage_types/`) |
| `core/diagnostics.py` | Tipos `Diagnostic` e `CompileError` |
| `editor/servidor/` | O servidor de linguagem (TypeScript) das extensões do Zed e do VS Code: sugestões e erros. `dados/api.json` é gerado por `ferramentas/gerar_extensao.py` |
| `editor/vscode/`, `editor/zed/` | A ligação de cada editor com o servidor, as cores e os ícones |

Para acrescentar um recurso, veja [04-acrescentar-recursos.md](04-acrescentar-recursos.md).
