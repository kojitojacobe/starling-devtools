# Menus com botões

`behavior/forms/<nome>.toml` declara uma janela com texto, campos e botões, para loja, diálogo,
missões ou configurações. É a janela de diálogo do próprio Minecraft: funciona no toque, no mouse
e no controle.

```toml title="behavior/forms/shop.toml"
title = "Loja"
text = "O que você quer?"

[[inputs]]
id = "amount"
type = "slider"
label = "Quantidade"
min = 1
max = 16

[[buttons]]
id = "bread"
text = "Pão (1 esmeralda)"
```

```lua title="behavior/scripts/forms/shop.lua"
function on_submit(player, button, values)
  if button == "bread" and player:count_item("minecraft:emerald") >= values.amount then
    player:take_item("minecraft:emerald", values.amount)
    player:give("minecraft:bread", values.amount)
  end
end
```

Para abrir, em qualquer script com um jogador:

```lua
jogador:show_form("shop")
jogador:show_form("shop", "Você tem 5 esmeraldas.")   -- troca o text na hora
jogador:show_form("shop", "", "bread")                 -- só alguns botões: os id, separados por vírgula
```

- O script tem o mesmo nome do menu. `on_submit` roda quando o jogador toca um botão: `button` é o
  `id` do botão, e `values.<id>` traz cada campo.
- `values` já vem com o tipo certo: `slider` é número, `toggle` é `true`/`false`, `text` e `choice`
  são texto. O servidor confere os valores de novo, então ninguém compra 999 num controle que vai
  até 16.
- Tocar um botão fecha a janela. Para continuar, abra outra (ou a mesma) dentro do `on_submit`.
- O botão de sair não roda script.
- Sem `[[buttons]]`, o menu é um aviso com OK e não precisa de script.
- `:show_form()` devolve `false` se não deu para abrir (a entidade não é um jogador, por exemplo).

Todas as chaves estão em [Menus: todas as propriedades](../propriedades/14-menus.md). O exemplo
[`exemplos/loja_npc`](../../exemplos/loja_npc/fonte/) tem uma loja e um menu com os quatro campos.

## Overlay, HUD ou menu?

| Você quer | Use |
| --- | --- |
| que o jogador toque em algo ou escreva | um menu, em `behavior/forms/` |
| uma barra, um texto ou um ícone na tela durante o jogo | um [HUD](hud.md), em `behavior/hud/` |
| uma imagem por cima do jogo, por um tempo | um [overlay](overlays.md), em `behavior/overlays/` |
| guardar itens | [`storage`](blocos.md) no bloco |
