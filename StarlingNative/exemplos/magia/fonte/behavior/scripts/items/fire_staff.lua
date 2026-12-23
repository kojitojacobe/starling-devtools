-- Usar atira para onde o jogador olha; agachado, solta três em leque.
function on_use(jogador)
  if jogador:item_cooldown("magia:fire_staff") then
    return false
  end
  if jogador:is_crouching() then
    local alvo = jogador:looking_at(40)
    for i = -1, 1 do
      jogador:shoot("fire_ball", alvo, i * 12)
    end
    jogador:set_item_cooldown("magia:fire_staff", 40)
  else
    jogador:shoot("fire_ball")
    jogador:set_item_cooldown("magia:fire_staff", 12)
  end
  jogador:damage_held(1)
  return true
end
