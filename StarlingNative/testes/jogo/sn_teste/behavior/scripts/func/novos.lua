-- /sn_novo 1 a 19: cada número mostra um grupo de métodos da 2.2.0.
function run(j, parte)
  if j == nil then
    return
  end
  local frente = j:pos_ahead(6)
  if parte == 1 then
    j:particle_ring("minecraft:flame", j, 3)
    j:particle_sphere("minecraft:end_rod", frente + vec(0, 3, 0), 2)
    j:particle_spiral("minecraft:flame", frente, 1, 4)
    j:particle_line("minecraft:end_rod", frente)
    j:tell("1: anel em volta de você, bola, espiral e linha à frente")
  elseif parte == 2 then
    local n = j:hollow_sphere(j:pos_ahead(10) + vec(0, 6, 0), 4, "minecraft:glass")
    n = n + j:block_ring(j:pos_ahead(10), 3, "minecraft:gold_block")
    n = n + j:hollow_box(j:pos_right(6), j:pos_right(6) + vec(4, 3, 4), "minecraft:oak_planks")
    j:tell("2: bola de vidro, anel de ouro e caixa de madeira. Blocos: " .. n)
  elseif parte == 3 then
    local t = j:spawn_text(frente + vec(0, 2, 0), "Texto da 2.2.0")
    if t ~= nil then
      t:set_display_background("#5333C9", 0.8)
      t:set_display_light(15)
      t:animate_display(vec(3, 3, 3), vec(0, 1, 0), 60)
    end
    j:tell("3: texto com fundo roxo, crescendo por 3 segundos")
  elseif parte == 4 then
    j:dash(1.5)
    j:tell("4: arrancada para a frente")
  elseif parte == 5 then
    j:leap_to(frente, 0.6)
    j:tell("5: salto para a frente")
  elseif parte == 6 then
    local n = j:spawn_group("minecraft:pig", frente, 5, 4)
    j:tell("6: porcos criados: " .. n .. ". Agora use /sn_novo 7")
  elseif parte == 7 then
    local n = j:push_near("minecraft:pig", 16, 1.5)
    j:tell("7: porcos empurrados para longe: " .. n)
  elseif parte == 8 then
    j:sort_inventory()
    j:tell("8: inventário organizado. Você olha para " .. j:facing() .. ", lua na fase " .. j:moon_phase())
  elseif parte == 9 then
    local n = j:gather_near("minecraft:pig", 24, 1.2)
    j:glow_near("minecraft:pig", 24, true)
    j:tell("9: porcos vindo até você, com contorno brilhante: " .. n)
  elseif parte == 10 then
    j:stop_near("minecraft:pig", 24)
    j:glow_near("minecraft:pig", 24, false)
    j:tell("10: porcos parados e sem contorno")
  elseif parte == 11 then
    j:set_block(frente, "minecraft:copper_block")
    local ok = j:age_copper(frente)
    j:tell("11: bloco de cobre à frente, um estágio enferrujado: " .. tostring(ok) .. ". Resiste a explosões: " .. j:blast_resistance(frente))
  elseif parte == 12 then
    j:pop_item(frente, "minecraft:diamond", 3)
    j:tell("12: 3 diamantes saltam à frente")
  elseif parte == 13 then
    j:set_day_speed(100)
    j:tell("13: o dia corre 100 vezes mais rápido. Use /sn_novo 14 para voltar")
  elseif parte == 14 then
    j:set_day_speed(1)
    j:tell("14: o dia voltou ao normal. Ticks por segundo: " .. j:tick_rate())
  elseif parte == 15 then
    j:spin_attack(20, 4)
    j:tell("15: giro do tridente por 1 segundo")
  elseif parte == 16 then
    j:tell("16: programa " .. j:client_name() .. ", limite de monstros " .. j:mob_limit("monsters") .. ", mundo " .. j:world_type())
  elseif parte == 17 then
    local v = j:spawn("minecraft:villager", frente)
    if v ~= nil then
      v:set_profession("minecraft:farmer")
      local ok = v:add_trade("minecraft:dirt", 1, "minecraft:diamond", 2)
      j:tell("17: aldeão que troca 1 terra por 2 diamantes: " .. tostring(ok))
    end
  elseif parte == 18 then
    local z = j:spawn("minecraft:zombie", frente)
    if z ~= nil then
      z:show_boss_bar("Chefe de teste")
      z:set_boss_bar_darkness(true)
      z:set_boss_bar_fog(true)
      j:tell("18: zumbi com barra de chefe, céu escuro e neblina")
    end
  elseif parte == 19 then
    j:place_block(j:pos_ahead(3), "minecraft:oak_fence")
    j:set_block(j:pos_ahead(3) + vec(1, 0, 0), "minecraft:oak_fence")
    j:tell("19: duas cercas ligadas: " .. tostring(j:fit_block(j:pos_ahead(3) + vec(1, 0, 0))))
  else
    j:tell("Use /sn_novo com um número de 1 a 19")
  end
end
