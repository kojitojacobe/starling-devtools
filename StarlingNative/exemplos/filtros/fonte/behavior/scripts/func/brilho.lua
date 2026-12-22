function run(jogador)
  if jogador:has_post_effect("brilho") then
    jogador:remove_post_effect("brilho")
  else
    jogador:set_post_effect_strength("brilho", 0.75)
  end
end
