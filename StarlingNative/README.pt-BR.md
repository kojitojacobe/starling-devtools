# StarlingNative

[English](README.md) | Português

**Site da documentação: https://kojitojacobe.github.io/starling-devtools/**

Compilador, escrito em Python, de **starmods** (`.star`: TOML + scripts Lua + assets)
para `.smod`, o formato de mod do Starling. Quem cria o addon não escreve Rust: os
scripts Lua são traduzidos para Rust na compilação, e os erros aparecem antes de o
mod chegar ao jogo.

```sh
python3 ferramentas/novo_starmod.py meu_mod           # cria um starmod inicial em ./meu_mod
python3 ferramentas/empacotar_starmod.py meu_mod      # gera meu_mod-0.1.0.star e .smod
python3 -m core exemplos/mob_zumbi/mob_zumbi.star     # gera exemplos/mob_zumbi/mob_zumbi.smod
python3 -m unittest discover -s testes                # testes do compilador
python3 docs/gerar_referencia.py                      # regera docs/04-referencia/ depois de mudar o core
```

Para ver as texturas, os itens e as partículas de um `.star` sem compilar, abra o
[`Native View/index.html`](Native%20View/README.pt-BR.md) no navegador (experimental).

**Documentação: [docs/README.md](docs/README.md)**

| Pasta | O que tem |
| --- | --- |
| [docs/01-comecando/](docs/01-comecando/01-o-que-e.md) | o que é, compilar, estrutura do `.star`, manifesto, exemplos |
| docs/02-conteudo/ | uma página por tipo de arquivo TOML (mobs, itens, efeitos, opções...) |
| [docs/propriedades/](docs/propriedades/01-como-ler.md) | todas as propriedades de cada TOML, com explicação, valores e padrão |
| [docs/editores/](docs/editores/01-instalar-no-zed.md) | instalar e usar as extensões do Zed e do VS Code |
| [docs/03-scripts/](docs/03-scripts/01-como-funcionam.md) | scripts Lua: linguagem, mobs, itens, efeitos, funções |
| [docs/04-referencia/](docs/04-referencia/README.md) | todos os métodos, eventos e gatilhos (gerada do código) |
| docs/05-desenvolvimento/ | arquitetura, testes, como acrescentar recursos e manter a doc |

Requisitos: Python 3.11 ou mais recente, sem dependências externas.
