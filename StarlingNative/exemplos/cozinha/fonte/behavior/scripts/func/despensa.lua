-- /despensa: o que o jogador tem para comer e como está a fome dele.
function run(jogador)
  if not jogador:has_food() then
    jogador:tell("Você não tem comida.")
    return
  end
  jogador:tell("Fome: " .. jogador:food_percent() .. "%")
  jogador:tell("Comidas: " .. jogador:count_food() .. ", que valem " .. jogador:total_food_value() .. " de fome")
  local melhor = jogador:best_food()
  jogador:tell("A melhor é " .. melhor .. ": " .. jogador:food_value(melhor) .. " de fome e " ..
    jogador:food_saturation(melhor) .. " de saturação")
end
