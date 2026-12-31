# Ice and Fire: RPG

> [!WARNING]
> **Este mod é pesado, e o desempenho varia de dispositivo para dispositivo.** Ele foi testado em jogo: rodou bem em alguns
> celulares e ficou lento em um mais fraco (Adreno 618). Veja [por que ele pesa](#por-que-ele-é-pesado).

Dragões dormem em cavernas cheias de ouro, sereias cantam nas ilhas e uma górgona espera no templo. Prepare a armadura,
encontre um ovo e crie o seu próprio dragão.

Port não oficial do [Ice and Fire: Dragons](https://www.curseforge.com/minecraft/mc-mods/ice-and-fire-dragons), de Alexthe666,
Raptorfarian e TheBv, refeito inteiro em starmod (TOML e Lua).

![O bestiário aberto, com dragões de fogo, de gelo e de raio](imagens/ice-and-fire-bestiary.webp)

*Montagem com os desenhos do bestiário. A arte é do mod original.*

## Baixar

| Arquivo | Para quem |
| --- | --- |
| [**IceAndFire-1.0.0.smod**](https://github.com/kojitojacobe/IceAndFire/releases/download/v1.0.0/IceAndFire-1.0.0.smod) (11 MB) | Quer **jogar**: importe na aba Mods do launcher, toque em Compilar e reinicie o jogo |
| [**IceAndFire-1.0.0.star**](https://github.com/kojitojacobe/IceAndFire/releases/download/v1.0.0/IceAndFire-1.0.0.star) (9,2 MB) | Quer **estudar ou mudar**: é a fonte do mod, com TOML, Lua, texturas e sons |

O mod tem [repositório próprio](https://github.com/kojitojacobe/IceAndFire), com a fonte aberta (LGPL-3.0, como o original).
Funciona no Starling 0.9.2.

> [!NOTE]
> O `.star` precisa da DevTools 2.3.1 ou mais nova. Com a 2.3.0 ele compila, mas as criaturas andam aos trancos.

> [!IMPORTANT]
> Faça uma cópia do mundo antes de instalar. Ninhos, ruínas e casas só nascem em terreno que ninguém visitou.

## A aventura

| | O que espera por você |
| --- | --- |
| **Dragões** | De fogo, de gelo e de raio. Ache os ninhos e as cavernas, choque um ovo, dome, monte e dê ordens com a flauta e a trompa |
| **Forja** | Aço de dragão, feito na forja de dragão, além de prata, cobre e safira |
| **Terra e céu** | Hipogrifo, anfítera, aves estinfálias, cocatriz, trol, ciclope, górgona e verme da morte |
| **Mar** | Serpente marinha, hipocampo e sereia |
| **Lugares** | O formigueiro das Myrmex e o mausoléu do Dread |
| **Bestiário** | 27 capítulos sobre as criaturas, e 38 conquistas |

## Ver os lugares sem procurar

Precisa de permissão de operador: `/iceandfire cave`, `roost`, `hive`, `cyclops`, `temple`, `island`, `hydra`, `graveyard`,
`village` ou `mausoleum`.

## Por que ele é pesado

- **Modelos detalhados:** cada dragão tem mais de 100 cubos, e a hidra chega a 130.
- **1.187 texturas**, cerca de 86 MiB depois de descompactadas.
- **30 criaturas com script** a cada tick do jogo. Muitas juntas pesam mais.
- **Ninhos e cavernas são montados enquanto você joga.**

Se ficar lento, em **Opções > Mods > Ice and Fire** ponha os ninhos e ruínas em raro ou nenhum e desligue a destruição de blocos pelos
dragões. Diminuir a distância de renderização também ajuda. O
[README do mod](https://github.com/kojitojacobe/IceAndFire/blob/main/README.pt-BR.md) explica mais e diz o que é diferente do original.

## O que estudar nele

| Recurso do StarlingNative | Onde está no mod |
| --- | --- |
| [Mobs com partes do corpo, camadas e assentos](../02-conteudo/mobs.md) | `behavior/mobs/`: os dragões |
| IA em script, dividida entre vários mobs | `behavior/scripts/mobs/` |
| Livro com capítulos e desenhos | `behavior/books/`: o bestiário |
| Tela inicial própria | `behavior/title/bestiary.toml` |
| [Desempenho](../avancado/04-desempenho-e-limites.md) | O mod que mostrou o tick lento corrigido na 2.3.1 |
