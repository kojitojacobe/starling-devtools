# O que ainda não existe

- Projéteis próprios.
- Telas permanentes (um HUD que fica enquanto uma condição vale).
- Mudar uma opção do mod pelo script (`config()` só lê).
- Capturar a tela a pedido do script: o Starling não deixa um mod pedir a captura
  (só o F2 do jogador dispara o hook `screenshot`). Por isso a foto de verdade vem do
  F2, no evento `on_screenshot` do item; fora dele, `:take_photo()` desenha a imagem
  no servidor, com raios e as cores de mapa dos blocos.
- Menus com slots (uma bancada com inventário próprio).
- Listas e tabelas nos dados salvos: cada chave guarda um número (mundo, entidade,
  bloco) ou um texto (jogador, item). Veja
  [Dados salvos](../avancado/03-dados-salvos.md).
- Textos guardados no mundo, em entidades que não são jogadores e em blocos: só
  números inteiros.

São acréscimos de API, não do tradutor de Lua: veja
[../05-desenvolvimento/04-acrescentar-recursos.md](../05-desenvolvimento/04-acrescentar-recursos.md).
