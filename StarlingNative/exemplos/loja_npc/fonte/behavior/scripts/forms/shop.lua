-- Roda no servidor quando o jogador toca um botão da loja.
function on_submit(player, button, values)
  local quantos = values.amount
  local preco = quantos
  if button == "arrows" then
    preco = quantos * 2
  end
  if player:count_item("minecraft:emerald") < preco then
    -- Abre de novo, com o motivo no texto.
    player:show_form("shop", "Faltam esmeraldas: custa " .. preco .. ".")
    return
  end
  player:take_item("minecraft:emerald", preco)
  if button == "arrows" then
    player:give("minecraft:arrow", quantos * 4)
  else
    player:give("minecraft:bread", quantos)
  end
  player:play_sound("minecraft:entity.villager.yes")
end
