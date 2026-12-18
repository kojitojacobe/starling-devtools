-- De noite, o zumbi vanilla brilha e corre atrás de quem estiver perto.
function on_spawn(mob)
  mob:add_tag("forte")
end

function on_tick(mob)
  if mob:cooldown("brilho", 40) then
    mob:set_glowing(mob:is_night())
  end
end

function on_hurt(mob, dano, fonte)
  return dano * 0.8
end
