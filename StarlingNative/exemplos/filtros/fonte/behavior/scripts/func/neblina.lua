-- cada uso aumenta a neblina um pouco; depois da força total, desliga
function run(jogador)
  local forca = jogador:post_effect_strength("neblina") + 0.25
  if forca > 1 then
    forca = 0
  end
  jogador:set_post_effect_strength("neblina", forca)
  jogador:tell("Neblina: " .. math.floor(forca * 100) .. "%")
end
