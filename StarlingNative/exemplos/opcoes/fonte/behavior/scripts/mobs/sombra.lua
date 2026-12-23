-- Uma sombra que foge da luz e assusta quem estiver perto.

function on_spawn(mob)
  mob:set_attribute("minecraft:max_health", 20 + config("sombra.vida_extra"))
  mob:set_health(mob:max_health())
  if mob:is_baby() then
    mob:set_baby(false)
  end
end

function on_tick(mob)
  local luz = math.max(mob:block_light(mob), mob:sky_light(mob))
  if luz > config("sombra.luz_maxima") then
    mob:particles("minecraft:smoke", 20)
    mob:remove()
    return
  end
  local alvo = mob:nearest("player", 6)
  if alvo ~= nil and mob:cooldown("susto", 200) then
    if config("geral.dificuldade") == "dificil" then
      alvo:flash(config("sombra.cor_do_susto"), 20)
    end
    if alvo:vehicle() ~= nil then
      alvo:dismount()
    end
    if alvo:is_sprinting() or alvo:is_swimming() then
      alvo:set_air(alvo:air() - 60)
    end
  end
end

-- on_hurt roda sem acesso ao mundo, mas config() vale em qualquer evento.
function on_hurt(mob, dano, fonte)
  if config("geral.dificuldade") == "facil" then
    return dano * 2
  end
  return dano
end
