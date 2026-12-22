-- os dois gatilhos usam esta função: só o biome_change traz um id
function run(jogador)
  if jogador:event_id() == "" then
    jogador:action_bar("Cuidado: pouca vida!")
  else
    jogador:action_bar("Bioma: " .. jogador:event_id())
  end
end
