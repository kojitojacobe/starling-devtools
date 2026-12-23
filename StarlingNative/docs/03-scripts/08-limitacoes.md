# O que ainda não existe

O starmod cobre muita coisa, mas não tudo o que um mod em Rust consegue. Antes de planejar um
mod, confira esta lista.

## Na linguagem (Lua)

- **Tabelas com chaves** (`{ nome = "x", vida = 10 }`) fora de `vars`. Existem
  [listas](02-linguagem.md) e, no Unbreakable, [classes](../avancado/02-lua-unbreakable.md),
  que dão conta de quase tudo: uma lista de objetos de uma classe, por exemplo.
- **Listas com tipos misturados** (`{1, "a"}`).
- **Funções suas que recebem funções** (callbacks). Só os métodos de lista, como `:map` e `:filter`,
  recebem.

## No jogo

- **Tipos novos de projétil** (feitiços com modelo próprio). Dá para atirar os do jogo com
  `:shoot_at` e `:throw_projectile`, mudar dano, crítico e perfuração da flecha, e reagir aos
  que acertam um mob com `on_projectile`.
- **Profissões novas de aldeão.** Dá para pôr [trocas](../02-conteudo/trocas.md) nas que já existem.
- **Encantamentos no item de uma troca:** a troca entrega o item sem encantamento.
- **Visual da armadura em filhotes** e modelo 3D de armadura.
- **Blocos que se conectam** (sofá, cerca, balcão que muda de forma com outro igual ao lado).
  Os móveis ficam sempre na forma "sozinho".
- **Máquinas e bancadas com tela própria** (entrada, saída e barra de progresso). Já dá para guardar
  itens num bloco com [`storage`](../02-conteudo/blocos.md), que abre a tela de baú.
- **Guardar itens num bloco que gira** (`storage` com o `facing` de um baú): o `template` não pode ter
  lados.
- **Template com lados próprios junto com `rotation`:** escadas, baús e fornalhas já têm
  `facing`, e o jogo recusa o mod ao carregar. Use um template sem lados.
- **Mudar uma opção do mod pelo script:** `config()` só lê.
- **Capturar a tela a pedido do script:** o Starling não deixa um mod pedir a captura (só o
  F2 do jogador dispara o hook `screenshot`). Por isso a foto de verdade vem do F2, no evento
  `on_screenshot` do item; fora dele, `:take_photo()` desenha a imagem no servidor, com raios e
  as cores de mapa dos blocos.
- **Gerar quadros extras (frame generation):** o mod não controla quando o jogo desenha o
  mundo, então não há como mostrar um quadro que o jogo não desenhou.

## Nos dados salvos

- Cada chave guarda **um** número (mundo, entidade, bloco) ou **um** texto (jogador, item).
  Listas não. Veja [Dados salvos](../avancado/03-dados-salvos.md).
- Textos guardados no mundo, em entidades que não são jogadores e em blocos: só números
  inteiros.

## Pedindo algo novo

Quase tudo daqui é acréscimo de API, não do tradutor de Lua: veja
[Acrescentar recursos](../05-desenvolvimento/04-acrescentar-recursos.md). Se o Starling não
oferece o hook, o recurso precisa primeiro chegar ao Starling.
