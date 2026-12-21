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
| `core/validation/common.py` | Leitura TOML, diagnósticos e helpers compartilhados |
| `core/behaviors/mobs.py` | Validação/geração de mobs (`[entity]`, `[attributes]`, `[visual]`, `[ai]`...) |
| `core/behaviors/controls.py` | Esquema e validação dos estados de animação |
| `core/behaviors/items.py` | Validação e geração de itens |
| `core/behaviors/blocks.py` | Validação e geração de blocos |
| `core/behaviors/recipes.py` | Validação e geração de receitas de crafting |
| `core/behaviors/spawn_rules.py` | Validação e geração de modifiers de spawn em biomas |
| `core/script/lexer.py`, `parser.py` | Lua (subconjunto) -> tokens -> árvore |
| `core/script/api.py` | O que o script enxerga: tipos, eventos, métodos e padrões |
| `core/script/gerador/` | Confere tipos e escreve `src/script_<mob>.rs`; um arquivo por assunto (comandos, expressões, chamadas, métodos...), mapa no `README.md` da pasta |
| `core/script/runtime.rs` | Funções Rust que o código gerado chama (vai para o mod como `src/sm_rt.rs`) |
| `core/native/librs.py` | `src/lib.rs` (hooks) e `Cargo.toml` |
| `core/native/geckolib.py` | Cópia da RustGeckoLib para `src/geckolib/` |
| `core/vanilla/` | Mobs vanilla modificados (`behavior/vanilla/`) |
| `core/spawn_egg/` | Textura do ovo de spawn pintada com as cores |
| `core/func/` | Funções e gatilhos (`behavior/func/`) |
| `core/conf/` | Opções do mod (`behavior/conf/config.toml`) e o `src/sm_conf.rs` |
| `core/screens/` | Telas (`behavior/screens/`) e o `src/sm_tela.rs` |
| `core/particles/` | Partículas próprias (`behavior/particles/`) |
| `core/effects/` | Efeitos próprios (`behavior/effects/`) |
| `core/damage_types/` | Tipos de dano (`behavior/damage_types/`) |
| `core/diagnostics.py` | Tipos `Diagnostic` e `CompileError` |

Para acrescentar um recurso, veja [04-acrescentar-recursos.md](04-acrescentar-recursos.md).
