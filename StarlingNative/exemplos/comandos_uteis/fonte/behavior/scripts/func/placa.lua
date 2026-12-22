function run(jogador)
  local alvo = jogador:ray_hit(jogador:eye_pos(), jogador:eye_pos() + jogador:look_dir() * 8)
  local texto = jogador:spawn_text(alvo + vec(0, 1, 0), jogador:block_at(jogador:looking_at(8)))
  if texto ~= nil then
    texto:set_display_scale(vec(1.5, 1.5, 1.5))
  end
end
