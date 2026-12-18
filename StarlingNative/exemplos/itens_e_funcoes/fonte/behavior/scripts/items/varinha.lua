-- Varinha: clique direito lança o jogador para onde olha; bater num mob põe fogo.
function on_use(jogador)
  if jogador:cooldown("pulo", 40) then
    jogador:push(jogador:look_dir() * 1.5)
    jogador:play_sound("minecraft:entity.breeze.wind_burst")
    jogador:damage_held(1)
    return true
  end
  jogador:action_bar("Espere a varinha recarregar")
  return false
end

function on_use_block(jogador, ponto, bloco)
  if bloco == "minecraft:dirt" then
    jogador:set_block(ponto, "minecraft:grass_block")
    return true
  end
  return false
end

function on_hit(jogador, alvo)
  alvo:set_fire(60)
  return true
end

function on_break(jogador, ponto, bloco)
  if bloco == "minecraft:diamond_ore" then
    jogador:tell("A varinha não quebra diamante.")
    return false
  end
  return true
end

function on_hold(jogador)
  if jogador:cooldown("brilho", 20) then
    jogador:particles("minecraft:enchant", 3, 0.3)
  end
end
