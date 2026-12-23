vars = { furioso = 0 }

-- Os gatilhos de animação tocados pelo script. O golpe não precisa dele: é a situação attacking.
function on_tick(mob)
  -- abaixo de 1/3 da vida fica furioso (animação em loop até parar)
  local furioso = mob:health() < 10
  if furioso and mob.vars.furioso ~= 1 then
    mob.vars.furioso = 1
    mob:play_animation("furioso")
  elseif not furioso and mob.vars.furioso == 1 then
    mob.vars.furioso = 0
    mob:stop_animation()
  end

  local p = mob:nearest("player", 6)
  if p and mob.vars.furioso ~= 1 and mob:cooldown("rugido", 200) then
    mob:play_animation("rugido")
  end
end
