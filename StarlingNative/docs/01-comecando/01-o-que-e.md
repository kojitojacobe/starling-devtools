# O que é o StarlingNative

StarlingNative é um compilador, escrito em Python, para **starmods**: addons do
Starling descritos em TOML, com comportamento em scripts Lua. Um starmod é um
arquivo `.star` (por dentro, um zip comum) com `manifest.toml`, `behavior/` e
`assets/`. O compilador valida tudo e gera um `.smod`, que o Starling carrega.

A ideia é parecida com os addons do Minecraft Bedrock: quem cria o addon não
escreve Rust. Os scripts Lua **não rodam dentro do jogo**: o compilador os traduz
para Rust na compilação, e erros aparecem antes de o mod chegar ao jogo, com
arquivo, linha e coluna.

O projeto ainda está em desenvolvimento. Esta documentação descreve o formato, a
arquitetura e as limitações atuais para que outra pessoa possa continuar o
trabalho sem depender do histórico das conversas.

## Onde fica cada coisa

```text
DevTools/StarlingNative/
├── core/                  # compilador Python
│   ├── compiler/          # pipeline (orquestra tudo)
│   ├── behaviors/         # mobs, itens, blocos, receitas, spawn, controles
│   ├── script/            # scripts Lua -> Rust (lexer, parser, api, gerador, runtime.rs)
│   ├── native/            # lib.rs, Cargo.toml e a RustGeckoLib embutida
│   ├── spawn_egg/         # ovos de spawn (cores ou textura)
│   ├── vanilla/           # mobs vanilla modificados
│   ├── func/              # funções (behavior/func/: comando, item, timer, eventos do jogador, call)
│   ├── conf/              # opções do mod (behavior/conf/config.toml) e o src/sm_conf.rs gerado
│   ├── screens/           # telas (behavior/screens/) e o src/sm_tela.rs gerado
│   ├── particles/         # partículas próprias (behavior/particles/)
│   ├── effects/           # efeitos próprios / de poção (behavior/effects/)
│   ├── damage_types/      # tipos de dano próprios (behavior/damage_types/)
│   ├── archive/           # leitura do .star e escrita do .smod
│   └── validation/        # TOML e diagnósticos
├── docs/                  # esta documentação
├── exemplos/<nome>/       # starmods de exemplo: fonte/, <nome>.star e <nome>.smod
├── exemplos/empacotar.py  # refaz os .star e .smod a partir de fonte/
├── ferramentas/           # novo_starmod.py (pacote inicial) e empacotar_starmod.py
├── testes/                # testes do compilador (unittest e cargo check)
└── README.md              # resumo e atalhos para docs/

DevTools/lib/RustGeckoLib/ # biblioteca copiada para dentro dos mods com GeckoLib
starling/                  # checkout do código-fonte do jogo
```

O caminho exato do checkout Starling pode ter uma pasta de versão dentro de
`starling/`. Consulte o código atual do jogo antes de assumir que uma API de
renderer, registro ou Sunrise existe.
