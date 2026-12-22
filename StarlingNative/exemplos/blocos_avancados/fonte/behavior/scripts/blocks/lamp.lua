-- Tocar na luminária: mostra informações do lugar e pisca a luz com um som.
function on_use(jogador, ponto)
  jogador:tell("Luz aqui: " .. jogador:light_level(ponto) .. " | bioma: " .. jogador:biome_at(ponto))
  if jogador:is_powered(ponto) then
    jogador:tell("Recebendo redstone com força " .. jogador:redstone_power(ponto))
  end
  jogador:play_sound_at(ponto, "minecraft:block.amethyst_block.chime", 1, 1.2)
  return true
end
