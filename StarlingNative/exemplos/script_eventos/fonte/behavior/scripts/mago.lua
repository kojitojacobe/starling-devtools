vars = { raios = 0 }

function on_spawn(mob)
  mob:set_name("Mago")
  mob:set_held_item("minecraft:blaze_rod")
  mob:set_attribute("minecraft:movement_speed", 0.3)
end

function on_load(mob)
  print("mago voltou em " .. mob:dimension() .. " / " .. mob:biome())
end

function on_tick(mob)
  if mob:cooldown("olhar", 40) then
    local chao = mob:block_at(mob:pos() + vec(0, -1, 0))
    if chao == "minecraft:grass_block" and mob:is_raining() then
      mob:set_block(mob:pos() + vec(0, -1, 0), "minecraft:mossy_cobblestone")
    end
    if not mob:has_effect("minecraft:speed") and mob:attribute("minecraft:movement_speed") < 0.3 then
      mob:add_effect("minecraft:speed", 100)
    end
  end
end

function on_kill(mob, vitima, tipo)
  if tipo == "minecraft:player" then
    mob:drop_item("minecraft:emerald", 2)
  end
end

function on_lightning(mob)
  mob.vars.raios = mob.vars.raios + 1
  if mob.vars.raios >= 3 then
    mob:explode(2, false, false)
  end
end

function on_interact(mob, item)
  if item == "minecraft:emerald" then
    mob:spawn("minecraft:allay", mob:pos())
    local p = mob:nearest("player", 6)
    if p then
      p:tell("O mago agradece.")
      if p:is_crouching() then
        mob:set_held_item("")
      end
    end
    return true
  end
  return false
end

function on_heal(mob, quanto)
  return quanto * 2
end

function on_fall(mob, distancia)
  return 0
end

function on_target(mob, alvo)
  return mob.vars.raios < 5
end

function on_death(mob, fonte)
  mob:drop_item("minecraft:book")
end
