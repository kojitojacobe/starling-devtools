# Perguntas frequentes

## O código do meu mod roda no servidor ou no cliente?

Quase tudo roda **no servidor**: os scripts de mob, de item, de bloco, de efeito e as funções.
Mesmo jogando sozinho existe um servidor, dentro do próprio jogo, então tudo funciona igual no
mundo solo e num servidor.

As exceções são o que aparece na tela de um jogador: telas, filtros, câmera, a interface (HUD)
e os scripts `on_draw`, que rodam no jogo de cada jogador. Na referência, cada método mostra
um selo **Servidor** ou **Efeito no cliente**. A explicação completa está em
[Onde o código roda](../avancado/01-onde-o-codigo-roda.md).

## Preciso instalar o mod no servidor e em quem joga?

Sim. O mod precisa estar no servidor (é ele que roda os scripts) e no jogo de cada jogador (para
ver os blocos, itens, modelos, sons e a interface).

## Como sei quais parâmetros um método aceita?

Cada método da [referência](../04-referencia/README.md) tem uma tabela com o tipo de cada
parâmetro, se ele é obrigatório e o valor usado quando você não passa nada. Parâmetros com valor
padrão podem ser omitidos: `mob:play_sound("minecraft:entity.cat.ambient")` usa volume 1 e tom 1.

## Meu bloco ou item aparece roxo e preto. O que houve?

É a textura de "não encontrada". As causas mais comuns:

- o caminho da textura está errado (falta o `block/` em `minecraft:block/oak_log`);
- no modelo JSON, uma face usa um apelido (`#madeira`) que o bloco `textures` não declara;
- o PNG não está em `assets/textures/` com o nome que o TOML diz.

## Compilou, mas o mod não aparece no jogo.

Confira se você clicou em **Compilar** na aba Mods do launcher e reiniciou o jogo
([Compilar e instalar](02-compilar-e-instalar.md)). Um starmod com script, `rotation`, `seat`,
modelo GeckoLib ou `[ai]` é um mod nativo: sem o Compilar do launcher, ele não carrega.

## Por que o primeiro "Compilar" demora tanto?

Na primeira vez o launcher compila também a API do Starling que o mod usa. Ele guarda esse
trabalho, e os próximos "Compilar" refazem só o seu mod. No celular, a primeira compilação pode
levar alguns minutos.

## Posso escrever o mod em português?

Os nomes que o jogo e o compilador leem (chaves do TOML, ids, métodos, eventos) são em inglês,
como no Minecraft. Os nomes que você escolhe (variáveis, o `name` dos itens, textos no chat)
podem ser em qualquer idioma. As mensagens de erro do compilador saem em português, ou em
inglês com `error_language = "en"` no [starconfig](06-starconfig.md).

## O que faz cada propriedade do TOML?

Estão todas, com explicação, valores e padrão, em [Propriedades do TOML](../propriedades/01-como-ler.md).

## Existe uma extensão para o meu editor?

Sim, para o [Zed](../editores/01-instalar-no-zed.md) e para o [VS Code](../editores/02-instalar-no-vs-code.md). Elas mostram
os erros ao salvar, completam os métodos e colorem os contratos.

## Funciona no celular?

Sim. O starmod é feito para o Starling, que roda no Android. O `.star` é compilado num PC (ou
onde houver Python 3.11), e o `.smod` gerado é importado no launcher do celular.

## Algo que eu quero não existe. E agora?

Veja [O que ainda não existe](../03-scripts/08-limitacoes.md). Se não estiver lá e o Starling
oferecer o recurso, ele pode virar um método ou evento novo
([Acrescentar recursos](../05-desenvolvimento/04-acrescentar-recursos.md)).
