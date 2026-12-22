function run(jogador)
  local clima = jogador:biome_temperature(jogador)
  jogador:tell("Bioma: " .. jogador:biome() .. " (temperatura " .. clima .. ")")
  jogador:tell("Você pisa em " .. jogador:block_below())

  if jogador:is_village(jogador) then
    jogador:tell("Você está numa vila")
    return
  end

  -- Procurar estrutura é pesado: bom num comando, ruim em on_tick.
  local vila = jogador:find_structure("#minecraft:village", 30)
  if vila:length() == 0 then
    jogador:tell("Nenhuma vila por perto")
  else
    jogador:tell("Vila mais perto: x " .. math.floor(vila.x) .. ", z " .. math.floor(vila.z))
  end
end
