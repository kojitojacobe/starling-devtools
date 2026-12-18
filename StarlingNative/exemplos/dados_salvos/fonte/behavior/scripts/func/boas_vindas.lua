function run(jogador)
  -- no mundo: vale para todos os jogadores
  local total = jogador:add_world_number("visitas")
  -- no jogador (entidade): cada um tem o seu
  local minhas = jogador:add_entity_number("visitas")
  -- texto no jogador: sobrevive à morte e ao sair do jogo
  local classe = jogador:player_text("classe")
  if classe == "" then
    classe = "aventureiro"
  end
  jogador:show_title("Bem-vindo, " .. classe .. "!", "Sua visita " .. tostring(minhas) .. " | mundo: " .. tostring(total))
  if jogador:player_text("classe") == "" then
    jogador:tell("Escolha uma classe com /classe <nome> (ex.: /classe mago)")
  end
end
