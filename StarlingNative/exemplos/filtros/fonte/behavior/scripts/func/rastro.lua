function run(jogador)
  if jogador:has_post_effect("rastro") then
    jogador:remove_post_effect("rastro")
  else
    jogador:add_post_effect("rastro")
  end
end
