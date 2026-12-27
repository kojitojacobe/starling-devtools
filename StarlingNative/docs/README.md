# Documentação do StarlingNative

StarlingNative compila **starmods** (`.star`: TOML + scripts Lua + assets) em `.smod`
para o Starling, sem que quem cria o addon escreva Rust.

## Procurando algo?

| Quero... | Vá para |
| --- | --- |
| criar meu primeiro mod | [01-comecando/03-primeiro-starmod.md](01-comecando/03-primeiro-starmod.md) |
| entender o que é e onde fica cada coisa | [01-comecando/01-o-que-e.md](01-comecando/01-o-que-e.md) |
| compilar e instalar um starmod | [01-comecando/02-compilar-e-instalar.md](01-comecando/02-compilar-e-instalar.md) |
| saber as pastas de um `.star` | [01-comecando/04-estrutura-do-starmod.md](01-comecando/04-estrutura-do-starmod.md) |
| aprender passo a passo | os [tutoriais](tutoriais/01-item-com-receita.md) |
| saber se algo roda no servidor ou no cliente | [avancado/01-onde-o-codigo-roda.md](avancado/01-onde-o-codigo-roda.md) |
| tirar uma dúvida rápida | [01-comecando/07-perguntas-frequentes.md](01-comecando/07-perguntas-frequentes.md) |
| fazer um móvel que gira e dá para sentar | [tutoriais/06-movel-que-gira-e-senta.md](tutoriais/06-movel-que-gira-e-senta.md) |
| entender um erro do compilador | [avancado/05-erros-do-compilador.md](avancado/05-erros-do-compilador.md) |
| ver os erros em inglês ou ligar a depuração | [01-comecando/06-starconfig.md](01-comecando/06-starconfig.md) |
| criar um mob, item, bloco, efeito... | a seção 02, logo abaixo |
| saber o que uma propriedade do TOML faz | [propriedades/01-como-ler.md](propriedades/01-como-ler.md) |
| ver erros e sugestões no Zed ou no VS Code | [editores/01-instalar-no-zed.md](editores/01-instalar-no-zed.md) |
| programar um comportamento | [03-scripts/01-como-funcionam.md](03-scripts/01-como-funcionam.md) |
| saber se um método ou evento existe | [04-referencia/](04-referencia/README.md) |
| mexer no compilador | a seção 05, logo abaixo |

## 01. Começando

1. [O que é o StarlingNative](01-comecando/01-o-que-e.md): ideia e mapa das pastas
2. [Compilar e instalar](01-comecando/02-compilar-e-instalar.md): CLI, ferramentas `novo_starmod.py` e `empacotar_starmod.py`, avisos, logs, instalação
3. [Seu primeiro starmod](01-comecando/03-primeiro-starmod.md): do zero a um item funcionando no jogo
4. [Estrutura do starmod](01-comecando/04-estrutura-do-starmod.md): a árvore de um `.star`
5. [Manifesto](01-comecando/05-manifesto.md): `manifest.toml`
6. [Configuração do compilador](01-comecando/06-starconfig.md): `starconfig.toml` (idioma, depuração, versão do Lua)
7. [Perguntas frequentes](01-comecando/07-perguntas-frequentes.md): servidor ou cliente, parâmetros, textura roxa e preta, celular

## Tutoriais

Um tema por vez, cada um terminando num mod que compila.

1. [Item com receita](tutoriais/01-item-com-receita.md): espada com dano, durabilidade, receitas e `on_hit`
2. [Bloco com drop sorteado](tutoriais/02-bloco-com-drop-sorteado.md): `[[drops]]` por peso, `on_break`, número salvo no mundo
3. [Mob com IA](tutoriais/03-mob-com-ia.md): `[ai]`, `on_tick`, `vars`, `:cooldown()`, `on_hurt`
4. [Comando e função](tutoriais/04-comando-e-funcao.md): `/casa`, argumentos, `timer`, números salvos no jogador
5. [Poção com efeito próprio](tutoriais/05-pocao-com-efeito-proprio.md): efeito, script de efeito, `[potion]`
6. [Móvel que gira e dá para sentar](tutoriais/06-movel-que-gira-e-senta.md): modelo JSON, `rotation`, `shape`, `collision`, `seat`

## 02. Conteúdo: os arquivos TOML

Uma página por pasta de `behavior/` (e os sons de `assets/`).

| Página | Arquivo |
| --- | --- |
| [Mobs](02-conteudo/mobs.md) | `behavior/mobs/*.toml` |
| [Mobs vanilla](02-conteudo/mobs-vanilla.md) | `behavior/vanilla/*.toml` |
| [Controles de animação](02-conteudo/controles-de-animacao.md) | `behavior/controls/*.toml` |
| [Itens](02-conteudo/itens.md) | `behavior/items/*.toml` |
| [Armaduras](02-conteudo/armaduras.md) | `[armor]` em `behavior/items/*.toml` |
| [Blocos](02-conteudo/blocos.md) | `behavior/blocks/*.toml` |
| [Receitas](02-conteudo/receitas.md) | `behavior/recipes/*.toml` |
| [Trocas de aldeão](02-conteudo/trocas.md) | `behavior/trades/*.toml` |
| [Projéteis](02-conteudo/projeteis.md) | `behavior/projectiles/*.toml` |
| [Regras de spawn](02-conteudo/regras-de-spawn.md) | `behavior/spawn_rules/*.toml` |
| [Geração de mundo](02-conteudo/geracao-de-mundo.md) | `behavior/worldgen/*.toml` |
| [Efeitos e poções](02-conteudo/efeitos-e-pocoes.md) | `behavior/effects/*.toml` e `[potion]` |
| [Partículas](02-conteudo/particulas.md) | `behavior/particles/*.toml` |
| [Filtros de tela](02-conteudo/filtros-de-tela.md) | `assets/shaders/` |
| [Shaders do jogo e shaderpacks](02-conteudo/shaders-do-jogo.md) | `assets/shaders/core/` e `assets/shaderpack/` |
| [Tipos de dano](02-conteudo/tipos-de-dano.md) | `behavior/damage_types/*.toml` |
| [Overlays (imagens na tela)](02-conteudo/overlays.md) | `behavior/overlays/*.toml` |
| [Fundo da tela de título](02-conteudo/tela-de-titulo.md) | `behavior/title/*.toml` |
| [Moldes de estrutura](02-conteudo/geracao-de-mundo.md#moldes-de-estrutura) | `behavior/structures/*.nbt` |
| [Menus com botões](02-conteudo/menus.md) | `behavior/forms/*.toml` |
| [HUD](02-conteudo/hud.md) | `behavior/hud/*.toml` |
| [Opções do mod](02-conteudo/opcoes-do-mod.md) | `behavior/conf/config.toml` |
| [Sons](02-conteudo/sons.md) | `assets/sounds/` e `assets/sounds.json` |

## Propriedades do TOML

Todas as propriedades de cada arquivo, com explicação, valores e padrão.

1. [Como ler esta seção](propriedades/01-como-ler.md)
2. [Manifesto e starconfig](propriedades/02-manifesto-e-starconfig.md)
3. [Blocos](propriedades/03-blocos.md)
4. [Itens](propriedades/04-itens.md)
5. [Mobs](propriedades/05-mobs.md)
6. [Animações](propriedades/06-animacoes.md)
7. [Receitas e spawn](propriedades/07-receitas-e-spawn.md)
8. [Efeitos, partículas e dano](propriedades/08-efeitos-particulas-e-dano.md)
9. [Funções](propriedades/09-funcoes.md)
10. [Overlays e HUD](propriedades/10-overlays-e-hud.md)
11. [Opções do mod](propriedades/11-opcoes-do-mod.md)
12. [Filtros de tela](propriedades/12-filtros-de-tela.md)
13. [Geração de mundo](propriedades/13-geracao-de-mundo.md)
14. [Menus](propriedades/14-menus.md)
15. [Trocas](propriedades/15-trocas.md)
16. [Projéteis](propriedades/16-projeteis.md)
17. [Abas do criativo](propriedades/17-abas-do-criativo.md)
18. [Saques](propriedades/18-saques.md)
19. [Livros](propriedades/19-livros.md)
20. [Conquistas](propriedades/20-conquistas.md)
21. [Profissões e vilas](propriedades/21-profissoes-e-vilas.md)

## 03. Scripts Lua

1. [Como os scripts funcionam](03-scripts/01-como-funcionam.md): tradução para Rust, IA no tick, onde fica cada script
2. [A linguagem](03-scripts/02-linguagem.md): o subconjunto de Lua, tipos, `vars`, `cooldown`, `age`
3. [Scripts de mob](03-scripts/03-scripts-de-mob.md): mobs novos e vanilla
4. [Scripts de item](03-scripts/04-scripts-de-item.md): dados no item, fotos
5. [Scripts de bloco](03-scripts/05-scripts-de-bloco.md): clique, quebra, colocação e drops
6. [Scripts de efeito](03-scripts/06-scripts-de-efeito.md)
7. [Funções](03-scripts/07-funcoes.md): comandos, timers, eventos do jogador, `call()`
8. [O que ainda não existe](03-scripts/08-limitacoes.md)

## Avançado

1. [Onde o código roda](avancado/01-onde-o-codigo-roda.md): servidor, cliente, eventos com e sem acesso ao mundo
2. [Lua 5.4 Unbreakable](avancado/02-lua-unbreakable.md): tipos obrigatórios e classes (`lua = "5.4-unbreakable"`)
3. [Dados salvos](avancado/03-dados-salvos.md): números e textos que ficam no mundo
4. [Desempenho e limites](avancado/04-desempenho-e-limites.md): o que custa caro e os limites do compilador
5. [Erros do compilador](avancado/05-erros-do-compilador.md): como ler uma mensagem e os erros mais comuns
6. [Contratos](avancado/06-contratos.md): o `.target`, que faz o compilador testar as contas do script

## Extensões de editor

1. [Instalar no Zed](editores/01-instalar-no-zed.md)
2. [Instalar no VS Code](editores/02-instalar-no-vs-code.md)
3. [Usar as extensões](editores/03-usar-as-extensoes.md): erros ao salvar, sugestões, cores, ícones e onde está o compilador

## 04. Referência (gerada)

Gerada do compilador com `python3 docs/gerar_referencia.py`: não edite à mão.

- [Índice e contagem](04-referencia/README.md)
- [Métodos de leitura](04-referencia/metodos-leitura.md)
- [Métodos de ação](04-referencia/metodos-acao.md)
- [Funções globais, `vec`, `cooldown`/`age`, `config()`](04-referencia/globais.md)
- [Eventos](04-referencia/eventos.md)
- [Gatilhos de função](04-referencia/gatilhos.md)
- [Hooks do Starling: de onde vem cada gatilho e evento](04-referencia/hooks-do-starling.md)

## Exemplos

- [Galeria de exemplos](exemplos/01-galeria.md): os starmods de `exemplos/` e o que cada um mostra

## 05. Desenvolvimento: o compilador por dentro

1. [Como o compilador funciona](05-desenvolvimento/01-como-o-compilador-funciona.md): pipeline e módulos
2. [Empacotamento e integração com o Starling](05-desenvolvimento/02-empacotamento.md)
3. [Testes](05-desenvolvimento/03-testes.md)
4. [Acrescentar recursos](05-desenvolvimento/04-acrescentar-recursos.md): método, evento, gatilho, campo TOML
5. [Manter a documentação](05-desenvolvimento/05-manter-a-documentacao.md): onde escrever cada coisa
