function run(jogador, segundos)
  if segundos < 1 then
    segundos = 5
  end
  -- a cor vale na próxima mudança dos efeitos: troque antes de aplicar
  jogador:effect_color("minecraft:slowness", "#8B0000")
  -- lentidão nível VII (amplificador 6): a velocidade chega a zero
  jogador:add_effect("minecraft:slowness", segundos * 20, 6)
  jogador:add_effect("minecraft:mining_fatigue", segundos * 20, 2)
end
