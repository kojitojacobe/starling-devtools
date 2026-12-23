# O que é o StarlingNative

StarlingNative é um compilador, escrito em Python, para **starmods**: addons do
Starling descritos em TOML, com comportamento em scripts Lua. Um starmod é um
arquivo `.star` (por dentro, um zip comum) com `manifest.toml`, `behavior/` e
`assets/`. O compilador valida tudo e gera um `.smod`, que o Starling carrega.

A ideia é parecida com os addons do Minecraft Bedrock: quem cria o addon não
escreve Rust. Os scripts Lua **não rodam dentro do jogo**: o compilador os traduz
para Rust na compilação, e erros aparecem antes de o mod chegar ao jogo, com
arquivo, linha e coluna.

## O que dá para criar

| Quero... | Onde |
| --- | --- |
| itens, comidas, espadas, armaduras e poções | [Itens](../02-conteudo/itens.md), [Armaduras](../02-conteudo/armaduras.md), [Efeitos e poções](../02-conteudo/efeitos-e-pocoes.md) |
| blocos e móveis | [Blocos](../02-conteudo/blocos.md) |
| mobs novos, ou mudar os do Minecraft | [Mobs](../02-conteudo/mobs.md), [Mobs vanilla](../02-conteudo/mobs-vanilla.md) |
| receitas e onde os mobs nascem | [Receitas](../02-conteudo/receitas.md), [Regras de spawn](../02-conteudo/regras-de-spawn.md) |
| barras no HUD, imagens na tela, filtros e shaders | [Interface](../02-conteudo/interface.md), [Telas](../02-conteudo/telas.md), [Filtros de tela](../02-conteudo/filtros-de-tela.md) |
| comandos e reações ao que acontece no jogo | [Funções](../03-scripts/07-funcoes.md) |
| um menu de opções do mod | [Opções do mod](../02-conteudo/opcoes-do-mod.md) |

O que ainda não dá está em [O que ainda não existe](../03-scripts/08-limitacoes.md).

## Do que você precisa

- Um computador com o **Python 3.11 ou mais novo**. Não precisa instalar mais nada para compilar.
- A **DevTools**, que traz o compilador: veja [como baixar](02-compilar-e-instalar.md#baixar-a-devtools).
- O **Starling**, no computador ou no celular, para jogar o mod.
- Se quiser, um editor com a [extensão do StarlingNative](../editores/01-instalar-no-zed.md), que mostra os erros ao
  salvar.

## O caminho de um mod

1. Você escreve a pasta do mod: TOML para o que existe, Lua para o que acontece.
2. O compilador confere tudo e gera o `.smod`.
3. Você instala o `.smod` no Starling e joga.

> [!NOTE]
> O projeto é experimental. Os métodos e gatilhos mais novos foram conferidos por compilação, mas nem todos foram
> testados no jogo: teste o seu mod antes de publicar.

Pronto para começar? Siga [Seu primeiro starmod](03-primeiro-starmod.md). Quem quer mexer no compilador encontra o mapa
das pastas em [Como o compilador funciona](../05-desenvolvimento/01-como-o-compilador-funciona.md).
