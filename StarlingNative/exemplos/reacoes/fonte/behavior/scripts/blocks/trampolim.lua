-- cair em cima joga para o alto; agachado, não
function on_land(jogador, ponto)
  if not jogador:is_crouching() then
    jogador:push(vec(0, 1.1, 0))
    jogador:play_sound("minecraft:block.slime_block.fall")
  end
end

-- nenhuma explosão quebra o trampolim
function on_explode(jogador, ponto)
  return false
end
