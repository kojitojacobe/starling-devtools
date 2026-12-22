-- a casca corta o dano pela metade e segura um golpe mortal; depois disso, quebra
function on_hurt(alvo, nivel, dano, tipo)
  return dano * 0.5
end

function on_death(alvo, nivel, tipo)
  alvo:remove_effect("reacoes:casca")
  alvo:play_sound("minecraft:block.wood.break")
  return false
end
