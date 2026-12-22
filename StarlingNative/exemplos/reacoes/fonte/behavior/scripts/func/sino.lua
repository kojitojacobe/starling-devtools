-- event_pos: o lugar do que aconteceu, não o do jogador
function run(jogador)
  local lugar = jogador:event_pos()
  jogador:tell("Barulho em " .. math.floor(lugar.x) .. ", " .. math.floor(lugar.y) .. ", " .. math.floor(lugar.z))
end
