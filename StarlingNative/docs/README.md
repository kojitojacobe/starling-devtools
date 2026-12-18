# Documentação do StarlingNative

StarlingNative compila **starmods** (`.star`: TOML + scripts Lua + assets) em `.smod`
para o Starling, sem que quem cria o addon escreva Rust.

## Procurando algo?

| Quero... | Vá para |
| --- | --- |
| entender o que é e onde fica cada coisa | [01-comecando/01-o-que-e.md](01-comecando/01-o-que-e.md) |
| compilar e instalar um starmod | [01-comecando/02-compilar-e-instalar.md](01-comecando/02-compilar-e-instalar.md) |
| saber as pastas de um `.star` | [01-comecando/03-estrutura-do-starmod.md](01-comecando/03-estrutura-do-starmod.md) |
| ver os erros em inglês ou ligar a depuração | [01-comecando/06-starconfig.md](01-comecando/06-starconfig.md) |
| criar um mob, item, bloco, efeito... | a seção 02, logo abaixo |
| programar um comportamento | [03-scripts/01-como-funcionam.md](03-scripts/01-como-funcionam.md) |
| saber se um método ou evento existe | [04-referencia/](04-referencia/README.md) |
| mexer no compilador | a seção 05, logo abaixo |

## 01. Começando

1. [O que é o StarlingNative](01-comecando/01-o-que-e.md): ideia e mapa das pastas
2. [Compilar e instalar](01-comecando/02-compilar-e-instalar.md): CLI, ferramentas `novo_starmod.py` e `empacotar_starmod.py`, avisos, logs, instalação
3. [Estrutura do starmod](01-comecando/03-estrutura-do-starmod.md): a árvore de um `.star`
4. [Manifesto](01-comecando/04-manifesto.md): `manifest.toml`
5. [Exemplos](01-comecando/05-exemplos.md): os starmods de `exemplos/` e o que cada um mostra
6. [Configuração do compilador](01-comecando/06-starconfig.md): `starconfig.toml` (idioma, depuração, versão do Lua)

## 02. Conteúdo: os arquivos TOML

Uma página por pasta de `behavior/` (e os sons de `assets/`).

| Página | Arquivo |
| --- | --- |
| [Mobs](02-conteudo/mobs.md) | `behavior/mobs/*.toml` |
| [Mobs vanilla](02-conteudo/mobs-vanilla.md) | `behavior/vanilla/*.toml` |
| [Controles de animação](02-conteudo/controles-de-animacao.md) | `behavior/controls/*.toml` |
| [Itens](02-conteudo/itens.md) | `behavior/items/*.toml` |
| [Blocos](02-conteudo/blocos.md) | `behavior/blocks/*.toml` |
| [Receitas](02-conteudo/receitas.md) | `behavior/recipes/*.toml` |
| [Regras de spawn](02-conteudo/regras-de-spawn.md) | `behavior/spawn_rules/*.toml` |
| [Efeitos e poções](02-conteudo/efeitos-e-pocoes.md) | `behavior/effects/*.toml` e `[potion]` |
| [Partículas](02-conteudo/particulas.md) | `behavior/particles/*.toml` |
| [Filtros de tela](02-conteudo/filtros-de-tela.md) | `assets/shaders/*.fsh` |
| [Tipos de dano](02-conteudo/tipos-de-dano.md) | `behavior/damage_types/*.toml` |
| [Telas](02-conteudo/telas.md) | `behavior/screens/*.toml` |
| [Opções do mod](02-conteudo/opcoes-do-mod.md) | `behavior/conf/config.toml` |
| [Sons](02-conteudo/sons.md) | `assets/sounds/` e `assets/sounds.json` |

## 03. Scripts Lua

1. [Como os scripts funcionam](03-scripts/01-como-funcionam.md): tradução para Rust, IA no tick, onde fica cada script
2. [A linguagem](03-scripts/02-linguagem.md): o subconjunto de Lua, tipos, `vars`, `cooldown`, `age`
3. [Scripts de mob](03-scripts/03-scripts-de-mob.md): mobs novos e vanilla
4. [Scripts de item](03-scripts/04-scripts-de-item.md): dados no item, fotos
5. [Scripts de bloco](03-scripts/05-scripts-de-bloco.md): clique, quebra, colocação e drops
6. [Scripts de efeito](03-scripts/06-scripts-de-efeito.md)
7. [Funções](03-scripts/07-funcoes.md): comandos, timers, eventos do jogador, `call()`
8. [O que ainda não existe](03-scripts/08-limitacoes.md)
9. [Lua 5.4 Unbreakable](03-scripts/09-lua-unbreakable.md): tipos obrigatórios e classes (`lua = "5.4-unbreakable"`)

## 04. Referência (gerada)

Gerada do compilador com `python3 docs/gerar_referencia.py`: não edite à mão.

- [Índice e contagem](04-referencia/README.md)
- [Métodos de leitura](04-referencia/metodos-leitura.md)
- [Métodos de ação](04-referencia/metodos-acao.md)
- [Funções globais, `vec`, `cooldown`/`age`, `config()`](04-referencia/globais.md)
- [Eventos](04-referencia/eventos.md)
- [Gatilhos de função](04-referencia/gatilhos.md)

## 05. Desenvolvimento: o compilador por dentro

1. [Como o compilador funciona](05-desenvolvimento/01-como-o-compilador-funciona.md): pipeline e módulos
2. [Empacotamento e integração com o Starling](05-desenvolvimento/02-empacotamento.md)
3. [Testes](05-desenvolvimento/03-testes.md)
4. [Acrescentar recursos](05-desenvolvimento/04-acrescentar-recursos.md): método, evento, gatilho, campo TOML
5. [Manter a documentação](05-desenvolvimento/05-manter-a-documentacao.md): onde escrever cada coisa
