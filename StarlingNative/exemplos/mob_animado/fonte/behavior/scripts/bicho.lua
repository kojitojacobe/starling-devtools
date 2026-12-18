vars = { golpe = 0, furioso = 0 }

-- Gatilhos de animação tocados pelo script. on_attack roda sem acesso ao mundo:
-- marca em mob.vars e o on_tick toca a animação.
function on_attack(mob, alvo, dano)
  mob.vars.golpe = 1
end

function on_tick(mob)
  if mob.vars.golpe == 1 then
    mob.vars.golpe = 0
    mob:play_animation("golpe")
  end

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
