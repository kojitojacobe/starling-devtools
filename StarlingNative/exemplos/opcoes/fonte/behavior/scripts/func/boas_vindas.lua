-- Roda quando o jogador entra, renasce ou muda de dimensão.
function run(jogador)
  if not config("geral.boas_vindas") then
    return
  end
  jogador:broadcast(jogador:name() .. " está em " .. jogador:dimension())
  if jogador:food() < 6 then
    jogador:set_food(6)
    jogador:tell("Tome, um pouco de comida.")
  end
  if jogador:xp_level() < 1 then
    jogador:give_xp(7)
  end
end
