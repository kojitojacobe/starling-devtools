# Intruder: terror

> [!NOTE]
> O Intruder é um **mod conceito**: foi feito para mostrar até onde um starmod chega, sem nenhuma linha de Rust
> escrita à mão. Pode ter falhas, e o equilíbrio ainda muda.

> [!WARNING]
> Tem sustos com som alto, sangue e um corpo mutilado. Não é para crianças nem para quem se assusta fácil.

De dia, ele observa você de longe. À noite, ele entra na sua casa. A sua base deixa de ser um lugar
seguro, e nenhuma porta trancada resolve.

![No jogo: à noite, os olhos do Intruder no escuro, do outro lado de uma janela](imagens/intruder-game-window.webp)

*Captura no celular: ele do lado de fora da janela, à noite.*

## Novidades: a próxima atualização

> [!NOTE]
> Estas duas mudanças já estão prontas e em teste. **Ainda não estão nos arquivos para baixar** desta página.

- **Ele aprendeu a fazer torres.** Subir numa torre de blocos não salva mais: ele ergue outra ao lado, até a sua
  altura, e pula em você. De longe, faz uma ponte. Os números vieram de um treino numa simulação, em que várias versões
  dele caçaram jogadores que correm, se escondem, se trancam e fazem torres.
- **Olhar em volta embaixo da cama.** Arraste o dedo para virar a câmera para qualquer lado enquanto se esconde.

## Baixar

| Arquivo | Para quem |
| --- | --- |
| [**IntruderConcept.smod**](https://github.com/kojitojacobe/starling-devtools/releases/download/v2.1.0/IntruderConcept.smod) (5 MB) | Quer **jogar**: importe na aba Mods do launcher e toque em Compilar, se ele pedir |
| [**IntruderConcept.star**](https://github.com/kojitojacobe/starling-devtools/releases/download/v2.1.0/IntruderConcept.star) (4,7 MB) | Quer **estudar ou mudar**: é a fonte completa, com TOML, Lua, texturas e sons |

O `.star` é um zip: abra com qualquer programa de zip ou veja os mobs em 3D no
[Native View](../../Native%20View/README.pt-BR.md). Funciona no Starling 0.9.2. Os textos do mod são em inglês.

> [!IMPORTANT]
> Faça uma cópia do mundo antes de instalar. Ele quebra vidros e paredes da casa, e à noite esconde os animais e
> aldeões até amanhecer: não retire o mod no meio de uma noite.

## De dia

O mod sorteia um evento a cada 2 a 4 minutos.

| Evento | O que acontece |
| --- | --- |
| **Stalking** | Ele se escora numa árvore e observa. Encare ou chegue perto, e ele some. Ignore, e ele aparece noutra árvore, cada vez mais perto. |
| **Strange** | A neblina fecha, as sombras ficam pretas e surgem placas em russo que ninguém colocou. |
| **Guilty** | A partir do dia 2, ao sair de uma vila, pode surgir um corpo. Quem estiver por perto encara você, cochicha por 15 segundos e depois ataca por 1 minuto. |

![No jogo: uma placa em russo que ninguém colocou, na chuva, durante o evento Strange](imagens/intruder-game-sign.webp)

*O evento Strange no jogo. A placa diz "vire-se".*

![As poses do Intruder: em pé, desconfiado, escorado, andando, agachado e caçando](imagens/intruder-poses.webp)

## À noite

Dormir dá certo, mas você sempre acorda à 0:00, com a imagem de um filme antigo e o mundo em silêncio. Ele nasce a
uns 50 blocos e vem andando até a sua cama.

1. **Bate na porta**, testa a maçaneta e arromba.
2. Porta tapada? **Procura uma janela**, espia pelo vidro, bate e quebra.
3. Tudo barricado? **Abre um buraco na parede**, bloco por bloco. Pedra demora mais que madeira.

Ele não sabe onde você está: só usa o que vê, o que ouve e o que lembra.

![O Intruder na janela: espiando, com as mãos no vidro e dando murros](imagens/intruder-window.webp)

## Como sobreviver

- **Fique no escuro.** Com luz, ele enxerga você de longe.
- **Não corra, não pule e não abra baús.** Tudo isso faz barulho, e ele vai conferir.
- **Entre embaixo da cama:** toque nela para se esconder e agache para sair. Há 30% de chance de ele achar você.
- **Mude de esconderijo.** Cada vez que ele olha a mesma cama, a chance aumenta.
- **Aguente até amanhecer.** Se ele pegar você, vem o susto e você acorda às 6:00, sem perder itens.

![No jogo: a vista embaixo da cama, com o Intruder agachado, de cabeça para baixo, olhando para dentro](imagens/intruder-game-under-bed.webp)

*Embaixo da cama, no jogo: ele se agachou para conferir.*

Três jornais, na primeira vez que você entra no mundo, contam a chegada dele e ensinam essas regras.

![O primeiro jornal que o mod mostra: "It came out of the woods"](imagens/intruder-newspaper-1.webp)

![O segundo jornal, com as regras da noite: "If it knocks at midnight"](imagens/intruder-newspaper-2.webp)

## Comandos

Precisam de trapaças ligadas. Servem para ver cada parte sem esperar o sorteio.

| Comando | O que faz |
| --- | --- |
| `/intruder midnight` | Pula para a noite |
| `/intruder event stalking` | Começa um evento na hora: `stalking`, `strange`, `guilty` ou `night` |
| `/intruder window` e `/intruder breach` | Faz ele entrar pela janela ou pela parede |
| `/intruder think` | Mostra o que ele está pensando |
| `/intruder status` | Mostra o dia, o evento atual e o próximo sorteio |
| `/intruder newspapers` | Mostra os jornais de novo |
| `/intruder stop` | Acaba com tudo e devolve o mundo ao normal |

## O que estudar nele

| Recurso do StarlingNative | Onde está no mod |
| --- | --- |
| [Várias aparências no mesmo mob](../02-conteudo/mobs.md) | `behavior/mobs/intruder.toml`: uma textura por pose |
| IA inteira em script | `behavior/scripts/mobs/intruder.lua` e os módulos em `scripts/lib/` |
| [Lua 5.4 Unbreakable](../avancado/02-lua-unbreakable.md) | Todos os scripts, com tipos |
| [Contratos](../avancado/06-contratos.md) | Os `.target`: conferem as decisões dele a cada compilação |
| [Filtros de tela](../02-conteudo/filtros-de-tela.md) | O filme antigo e a neblina |
| [Funções e gatilhos](../03-scripts/07-funcoes.md) | `behavior/func/`: o sorteio dos eventos e os comandos |

## O que já foi testado

O mod foi jogado e aprovado no Starling: a noite, os eventos do dia, as poses e a entrada pela porta, pela janela e
pela parede. Achou um problema? Conte numa [issue](https://github.com/kojitojacobe/starling-devtools/issues), com o que
`/intruder status` mostra.

Um limite conhecido: numa base subterrânea, sem nenhuma parede para a rua, ele pode não achar por onde entrar.

## Créditos

- **Mod:** Kojito Jacobe, com Claude (Anthropic). A aparência se inspira em *The Intruder*, do Roblox; o rosto e o corpo
  foram desenhados do zero.
- **Fotos dos jornais:** acervo aberto do Cleveland Museum of Art (CC0). **Texturas:** rawpixel.com e ambientCG (CC0).
- **Vozes da vila:** gravações de craigsmith no Freesound
  ([1](https://freesound.org/people/craigsmith/sounds/675068), [2](https://freesound.org/people/craigsmith/sounds/486178),
  [3](https://freesound.org/people/craigsmith/sounds/438383)), CC0.
- **Respiração, sussurros e grito:** [Pink Trombone](https://github.com/chdh/pink-trombone-mod) (MIT).
- **Modelos e animações:** RustGeckoLib, port do GeckoLib (MIT).
