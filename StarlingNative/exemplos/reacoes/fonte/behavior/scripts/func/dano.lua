-- event_id: o tipo de quem apanhou; event_value: quanta vida perdeu
function run(jogador)
  jogador:action_bar("Dano: " .. jogador:event_value() .. " em " .. jogador:event_id())
end
