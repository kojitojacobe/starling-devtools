-- Teste automático: escreve com um método, lê com outro e compara.
local contas = require("lib/contas")

local CORES = {"azul", "verde"}

vars = {
  numeros = {}, bichos = {},
  passo = 0, bons = 0, ruins = 0, falhas = "",
  base = vec(0, 0, 0), vaca = nil, zumbi = nil, enfeite = nil, casa = vec(0, 0, 0)
}

local function ok(j, nome, bom)
  if bom then
    j.vars.bons = j.vars.bons + 1
  else
    j.vars.ruins = j.vars.ruins + 1
    j.vars.falhas = j.vars.falhas .. nome .. "\n"
    j:tell("FALHOU  " .. nome)
  end
end

local function num(j, nome, veio, quer)
  ok(j, nome .. ": esperava " .. quer .. ", veio " .. veio, math.abs(veio - quer) < 0.02)
end

local function txt(j, nome, veio, quer)
  ok(j, nome .. ": esperava " .. quer .. ", veio '" .. veio .. "'", veio == quer)
end

local function preparar(j)
  j.vars.bons = 0
  j.vars.ruins = 0
  j.vars.falhas = ""
  j.vars.casa = j:pos()
  local b = j:block_pos()
  local alto = math.min(b.y + 40, j:max_y() - 20)
  j.vars.base = vec(b.x, alto, b.z)
  for x = -6, 6 do
    for z = -6, 6 do
      j:set_block(vec(b.x + x, alto - 1, b.z + z), "minecraft:stone")
    end
  end
  j:tell("Testando... fique parado por uns 8 segundos.")
end

local function blocos(j)
  local b = j.vars.base
  txt(j, "set_block/block_at", j:block_at(b + vec(0, -1, 0)), "minecraft:stone")
  ok(j, "is_air", j:is_air(b))
  ok(j, "is_sturdy", j:is_sturdy(b + vec(0, -1, 0)))
  ok(j, "is_loaded", j:is_loaded(b))
  ok(j, "has_space", j:has_space(b))
  ok(j, "can_see_sky", j:can_see_sky(b))
  ok(j, "fill_blocks (comandos ligados?)", j:fill_blocks(b + vec(3, 0, 3), b + vec(5, 0, 5), "minecraft:oak_planks"))
  num(j, "count_blocks", j:count_blocks(b + vec(3, 0, 3), b + vec(5, 0, 5), "minecraft:oak_planks"), 9)
  num(j, "replace_blocks", j:replace_blocks(b + vec(3, 0, 3), b + vec(5, 0, 5), "minecraft:oak_planks", "minecraft:dirt"), 9)
  j:replace_blocks(b + vec(3, 0, 3), b + vec(5, 0, 5), "minecraft:dirt", "minecraft:air")

  local tronco = b + vec(-3, 0, -3)
  j:set_block(tronco, "minecraft:oak_log")
  ok(j, "block_has_tag", j:block_has_tag(tronco, "minecraft:logs"))
  txt(j, "block_state", j:block_state(tronco), "minecraft:oak_log[axis=y]")
  ok(j, "set_block_property", j:set_block_property(tronco, "axis", "x"))
  txt(j, "block_property", j:block_property(tronco, "axis"), "x")
  ok(j, "copy_block", j:copy_block(tronco, b + vec(-4, 0, -3)))
  txt(j, "copy_block (resultado)", j:block_at(b + vec(-4, 0, -3)), "minecraft:oak_log")
  ok(j, "break_block", j:break_block(tronco, false))
  ok(j, "break_block (resultado)", j:is_air(tronco))

  local porta = b + vec(-3, 0, 3)
  ok(j, "place_block", j:place_block(porta, "minecraft:oak_door"))
  txt(j, "place_block (metade de cima)", j:block_property(porta + vec(0, 1, 0), "half"), "upper")

  local forno = b + vec(3, 0, -3)
  j:set_block(forno, "minecraft:furnace")
  local lado = j:block_property(forno, "facing")
  ok(j, "rotate_block", j:rotate_block(forno))
  ok(j, "rotate_block (não girou)", j:block_property(forno, "facing") ~= lado)
  j:set_block_number(forno, "n", 5)
  num(j, "block_number", j:block_number(forno, "n"), 5)
  num(j, "add_block_number", j:add_block_number(forno, "n", 2), 7)
  j:clear_block_data(forno)
  num(j, "clear_block_data", j:block_number(forno, "n"), 0)

  local agua = b + vec(0, -1, 5)
  j:set_block(agua, "minecraft:water")
  txt(j, "fluid_at", j:fluid_at(agua), "minecraft:water")
  num(j, "fluid_amount", j:fluid_amount(agua), 8)
  ok(j, "is_fluid_source", j:is_fluid_source(agua))
  j:set_block(agua, "minecraft:stone")

  j:set_block(b + vec(5, 0, 0), "minecraft:redstone_block")
  num(j, "redstone_power", j:redstone_power(b + vec(5, 1, 0)), 15)
  ok(j, "is_powered", j:is_powered(b + vec(5, 1, 0)))
  j:set_block(b + vec(-5, 0, 0), "minecraft:glowstone")
  ok(j, "clear_line (com bloco)", not j:clear_line(b + vec(3.5, 0.5, 0.5), b + vec(7.5, 0.5, 0.5)))
  ok(j, "clear_line (livre)", j:clear_line(b + vec(3.5, 4.5, 0.5), b + vec(7.5, 4.5, 0.5)))
  num(j, "ray_hit (x)", j:ray_hit(b + vec(3.5, 0.5, 0.5), b + vec(7.5, 0.5, 0.5)).x - b.x, 5)

  local areia = b + vec(0, 3, -5)
  j:set_block(areia, "minecraft:cobblestone")
  ok(j, "fall_block", j:fall_block(areia))
end

local function mundo(j)
  local b = j.vars.base
  num(j, "block_light", j:block_light(b + vec(-4, 0, 0)), 14)
  num(j, "min_y", j:min_y(), -64)
  num(j, "max_y", j:max_y(), 319)
  ok(j, "sea_level", j:sea_level() ~= 0)
  ok(j, "surface_y", j:surface_y(b) >= b.y)
  ok(j, "seed", j:seed() ~= "")
  ok(j, "game_time", j:game_time() > 0)
  txt(j, "dimension", j:dimension(), "minecraft:overworld")
  ok(j, "biome", j:biome():contains(":"))
  ok(j, "biome_at", j:biome_at(b):contains(":"))
  ok(j, "border_size", j:border_size() > 0)
  ok(j, "inside_border", j:inside_border(b))
  ok(j, "difficulty", j:difficulty() ~= "")
  ok(j, "player_count", j:player_count() >= 1)
  ok(j, "players", #j:players() >= 1)
  j:set_time(6000)
  ok(j, "set_time/time_of_day: veio " .. j:time_of_day(), math.abs(j:time_of_day() - 6000) < 5)
  j:set_weather("rain", 60)
  local drops = j:game_rule_on("mob_drops")
  ok(j, "set_game_rule (comandos ligados?)", j:set_game_rule("mob_drops", "false"))
  ok(j, "game_rule_on", not j:game_rule_on("mob_drops"))
  if drops then
    j:set_game_rule("mob_drops", "true")
  end
  j:set_world_number("t", 41)
  num(j, "world_number", j:world_number("t"), 41)
  num(j, "add_world_number", j:add_world_number("t", 2), 43)
  j:set_block(b + vec(4, -1, 4), "minecraft:grass_block")
  ok(j, "bone_meal", j:bone_meal(b + vec(4, -1, 4)))
  ok(j, "find_block", j:find_block("minecraft:bedrock", 1).y == 0)
  ok(j, "item_has_tag", j:item_has_tag("minecraft:oak_planks", "minecraft:planks"))
end

local function vaca1(j)
  local v = j:spawn("minecraft:cow", j.vars.base + vec(0.5, 0, 0.5))
  j.vars.vaca = v
  ok(j, "spawn", v ~= nil)
  if v == nil then
    return
  end
  txt(j, "type", v:type(), "minecraft:cow")
  txt(j, "category", v:category(), "creature")
  num(j, "max_health", v:max_health(), 10)
  ok(j, "is_alive", v:is_alive())
  ok(j, "is_player", not v:is_player())
  ok(j, "uuid", v:uuid() ~= "")
  num(j, "width", v:width(), 0.9)
  num(j, "height", v:height(), 1.4)
  v:set_no_ai(true)
  ok(j, "set_no_ai/has_ai", not v:has_ai())
  v:set_health(4)
  num(j, "set_health", v:health(), 4)
  v:heal(3)
  num(j, "heal", v:health(), 7)
  ok(j, "set_attribute", v:set_attribute("minecraft:max_health", 30))
  num(j, "attribute", v:attribute("minecraft:max_health"), 30)
  ok(j, "add_modifier", v:add_modifier("minecraft:max_health", "teste", 10))
  num(j, "add_modifier (valor)", v:attribute("minecraft:max_health"), 40)
  num(j, "attribute_base", v:attribute_base("minecraft:max_health"), 30)
  ok(j, "has_modifier", v:has_modifier("minecraft:max_health", "teste"))
  ok(j, "remove_modifier", v:remove_modifier("minecraft:max_health", "teste"))
  num(j, "remove_modifier (valor)", v:attribute("minecraft:max_health"), 30)
  v:set_absorption(4)
  num(j, "set_absorption sem max_absorption", v:absorption(), 0)
  v:set_attribute("minecraft:max_absorption", 10)
  v:set_absorption(4)
  num(j, "set_absorption", v:absorption(), 4)
  v:set_absorption(0)
  v:set_name("Mimosa")
  txt(j, "set_name/custom_name", v:custom_name(), "Mimosa")
  v:show_name(false)
  ok(j, "show_name", not v:is_name_visible())
  v:add_tag("sn_t")
  ok(j, "add_tag/has_tag", v:has_tag("sn_t"))
  v:remove_tag("sn_t")
  ok(j, "remove_tag", not v:has_tag("sn_t"))
  v:set_silent(true)
  ok(j, "set_silent", v:is_silent())
  v:set_invisible(true)
  ok(j, "set_invisible", v:is_invisible())
  v:set_invisible(false)
  v:set_glowing(true)
  ok(j, "set_glowing", v:is_glowing())
  v:set_no_gravity(true)
  ok(j, "set_no_gravity", not v:has_gravity())
  v:set_no_gravity(false)
  v:set_persistent(true)
  ok(j, "set_persistent", v:is_persistent())
  v:set_invulnerable(true)
  ok(j, "set_invulnerable", v:is_invulnerable())
  v:set_invulnerable(false)
  v:set_fire(100)
  ok(j, "set_fire/fire_ticks", v:fire_ticks() > 90)
  v:extinguish()
  ok(j, "extinguish", v:fire_ticks() <= 0)
  v:set_frozen_ticks(50)
  num(j, "set_frozen_ticks", v:frozen_ticks(), 50)
  v:set_frozen_ticks(0)
  v:set_air(100)
  num(j, "set_air", v:air(), 100)
  v:set_arrow_count(3)
  num(j, "set_arrow_count", v:arrow_count(), 3)
  v:set_rotation(90, 10)
  num(j, "set_rotation/yaw", v:yaw(), 90)
  num(j, "set_rotation/pitch", v:pitch(), 10)
  v:set_head_yaw(45)
  num(j, "set_head_yaw", v:head_yaw(), 45)
  v:set_body_yaw(30)
  num(j, "set_body_yaw", v:body_yaw(), 30)
  ok(j, "set_baby", v:set_baby(true))
  ok(j, "is_baby", v:is_baby())
  v:set_baby(false)
  v:add_effect("minecraft:speed", 200, 1)
  num(j, "add_effect/effect_level", v:effect_level("minecraft:speed"), 2)
  ok(j, "effect_time", v:effect_time("minecraft:speed") > 190)
  v:remove_effect("minecraft:speed")
  ok(j, "remove_effect", not v:has_effect("minecraft:speed"))
  v:set_entity_number("n", 8)
  num(j, "entity_number", v:entity_number("n"), 8)
  num(j, "add_entity_number", v:add_entity_number("n", 2), 10)
  ok(j, "set_home", v:set_home(j.vars.base, 12))
  ok(j, "has_home", v:has_home())
  v:clear_home()
  ok(j, "clear_home", not v:has_home())
  v:set_can_pick_up_items(true)
  ok(j, "set_can_pick_up_items", v:can_pick_up_items())
  v:set_left_handed(true)
  ok(j, "set_left_handed", v:is_left_handed())
  v:set_portal_cooldown(50)
  num(j, "set_portal_cooldown", v:portal_cooldown(), 50)
  ok(j, "set_path_cost", v:set_path_cost("water", 8))
  ok(j, "join_team", v:join_team("sn_time"))
  txt(j, "team", v:team(), "sn_time")
  ok(j, "set_team_color", v:set_team_color("sn_time", "aqua"))
  ok(j, "leave_team", v:leave_team())
end

local function vaca2(j)
  local v = j.vars.vaca
  local b = j.vars.base
  if v == nil then
    ok(j, "a vaca sumiu entre dois passos", false)
    return
  end
  ok(j, "nearest", j:nearest("minecraft:cow", 64) ~= nil)
  ok(j, "entities_at", #j:entities_at(b, "minecraft:cow", 5) >= 1)
  ok(j, "distance_to", v:distance_to(b) < 3)
  v:teleport(b + vec(2.5, 0, 2.5))
  num(j, "teleport", v:pos().x - b.x, 2.5)
  local z = j:spawn("minecraft:zombie", b + vec(-1.5, 0, 0.5))
  j.vars.zumbi = z
  if z == nil then
    ok(j, "spawn de zumbi (dificuldade pacífica?)", false)
    return
  end
  z:set_equipment("head", "minecraft:iron_helmet")
  txt(j, "set_equipment/equipment", z:equipment("head"), "minecraft:iron_helmet")
  z:set_held_item("minecraft:iron_sword")
  txt(j, "set_held_item (mob)", z:held_item(), "minecraft:iron_sword")
  z:set_target(v)
  ok(j, "set_target/target", z:target() ~= nil)
  z:set_target(nil)
  ok(j, "set_target(nil)", z:target() == nil)
  ok(j, "pause_ai", z:pause_ai(true))
  z:set_aggressive(true)
  ok(j, "set_aggressive", z:is_aggressive())
  ok(j, "set_can_open_doors", z:set_can_open_doors(true))
  ok(j, "leash_to", v:leash_to(z))
  ok(j, "is_leashed", v:is_leashed())
  ok(j, "leash_holder", v:leash_holder() ~= nil)
  ok(j, "unleash", v:unleash(false))
  ok(j, "ride", z:ride(v))
  ok(j, "is_riding", z:is_riding())
  ok(j, "vehicle", z:vehicle() ~= nil)
  ok(j, "has_passengers", v:has_passengers())
  num(j, "passengers", #v:passengers(), 1)
  z:dismount()
  ok(j, "dismount", not z:is_riding())
  local antes = v:health()
  ok(j, "hurt", v:hurt(2))
  num(j, "hurt (vida)", v:health(), antes - 2)
  ok(j, "damage_cooldown", v:damage_cooldown() > 0)
  v:set_damage_cooldown(0)
  num(j, "set_damage_cooldown", v:damage_cooldown(), 0)
  ok(j, "attack", z:attack(v, 1))
  ok(j, "last_attacker", v:last_attacker() ~= nil)
end

local function aldeao(j)
  local b = j.vars.base
  local a = j:spawn("minecraft:villager", b + vec(0.5, 0, 3.5))
  if a ~= nil then
    a:set_no_ai(true)
    ok(j, "set_profession", a:set_profession("minecraft:farmer"))
    txt(j, "profession", a:profession(), "minecraft:farmer")
    ok(j, "set_villager_level", a:set_villager_level(3))
    num(j, "villager_level", a:villager_level(), 3)
    ok(j, "set_villager_type", a:set_villager_type("minecraft:snow"))
    txt(j, "villager_type", a:villager_type(), "minecraft:snow")
    a:remove()
  else
    ok(j, "spawn de aldeão", false)
  end

  local t = j:spawn_text(b + vec(0.5, 2, -2.5), "teste")
  ok(j, "spawn_text", t ~= nil)
  if t ~= nil then
    ok(j, "set_display_text", t:set_display_text("outro"))
    ok(j, "set_display_scale", t:set_display_scale(vec(2, 2, 2)))
    ok(j, "set_display_billboard", t:set_display_billboard("fixed"))
    t:remove()
  end
  local i = j:spawn_item_display(b + vec(0.5, 2, -2.5), "minecraft:apple")
  ok(j, "spawn_item_display", i ~= nil)
  if i ~= nil then
    i:remove()
  end
  local d = j:spawn_block_display(b + vec(0.5, 2, -2.5), "minecraft:stone")
  ok(j, "spawn_block_display", d ~= nil)
  if d ~= nil then
    d:remove()
  end

  j:drop_at(b + vec(-4.5, 0.2, 4.5), "minecraft:apple", 3)
  local z = j.vars.zumbi
  if z ~= nil then
    local f = z:shoot_at(b + vec(-1.5, 9, 0.5))
    ok(j, "shoot_at", f ~= nil)
    if f ~= nil then
      num(j, "arrow_damage", f:arrow_damage(), 2)
      ok(j, "set_arrow_damage", f:set_arrow_damage(6))
      num(j, "set_arrow_damage (valor)", f:arrow_damage(), 6)
      ok(j, "set_arrow_critical", f:set_arrow_critical(true))
      ok(j, "set_pierce_level", f:set_pierce_level(2))
      ok(j, "owner", f:owner() ~= nil)
      f:remove()
    end
    local n = z:throw_projectile("minecraft:snowball")
    ok(j, "throw_projectile", n ~= nil)
    if n ~= nil then
      n:remove()
    end
  end
end

local function itens(j)
  local m = j.vars.base + vec(-4.5, 0, 4.5)
  local chao = j:entities_at(m, "minecraft:item", 3)
  ok(j, "drop_at", #chao >= 1)
  for i, e in ipairs(chao) do
    if i == 1 then
      txt(j, "ground_item", e:ground_item(), "minecraft:apple")
      num(j, "ground_item_count", e:ground_item_count(), 3)
      ok(j, "set_pickup_delay", e:set_pickup_delay(-1))
    end
    e:remove()
  end

  j:set_selected_slot(1)
  num(j, "set_selected_slot", j:selected_slot(), 1)
  j:set_held_item("minecraft:iron_pickaxe")
  txt(j, "set_held_item", j:held_item(), "minecraft:iron_pickaxe")
  num(j, "held_max_damage", j:held_max_damage(), 250)
  j:set_held_name("Picareta")
  txt(j, "set_held_name", j:held_name(), "Picareta")
  ok(j, "set_held_lore", j:set_held_lore("um\ndois"))
  txt(j, "held_lore", j:held_lore(), "um\ndois")
  ok(j, "enchant_held", j:enchant_held("minecraft:efficiency", 3))
  num(j, "held_enchantment", j:held_enchantment("minecraft:efficiency"), 3)
  j:set_item_data("main", "k", "abc")
  txt(j, "item_data", j:item_data("main", "k"), "abc")
  j:set_item_number("main", "n", 12)
  num(j, "item_number", j:item_number("main", "n"), 12)
  txt(j, "os dados não apagam o nome", j:held_name(), "Picareta")
  ok(j, "can_harvest", j:can_harvest(j.vars.base + vec(0, -1, 0)))
  ok(j, "set_held_unbreakable", j:set_held_unbreakable(true))
  ok(j, "convert_item", j:convert_item("main", "minecraft:diamond_pickaxe"))
  txt(j, "convert_item (item)", j:held_item(), "minecraft:diamond_pickaxe")
  j:set_offhand_item("minecraft:torch", 4)
  txt(j, "set_offhand_item", j:offhand_item(), "minecraft:torch")
  j:swap_hands()
  txt(j, "swap_hands", j:held_item(), "minecraft:torch")
  num(j, "held_count", j:held_count(), 4)
  j:set_offhand_item("")
  j:set_held_item("")
  txt(j, "set_held_item vazio", j:held_item(), "minecraft:air")

  ok(j, "set_inventory_item", j:set_inventory_item(20, "minecraft:sponge", 7))
  txt(j, "inventory_item", j:inventory_item(20), "minecraft:sponge")
  num(j, "inventory_count", j:inventory_count(20), 7)
  num(j, "count_item", j:count_item("minecraft:sponge"), 7)
  ok(j, "take_item", j:take_item("minecraft:sponge", 3))
  num(j, "take_item (resto)", j:count_item("minecraft:sponge"), 4)
  ok(j, "take_item sem ter o bastante", not j:take_item("minecraft:sponge", 60))
  j:give("minecraft:sponge", 2)
  num(j, "give", j:count_item("minecraft:sponge"), 6)
  ok(j, "clear_inventory (comandos ligados?)", j:clear_inventory("minecraft:sponge"))
  num(j, "clear_inventory (resto)", j:count_item("minecraft:sponge"), 0)
  ok(j, "set_ender_item", j:set_ender_item(27, "minecraft:clay", 2))
  txt(j, "ender_item", j:ender_item(27), "minecraft:clay")
  j:set_ender_item(27, "")
  j:set_item_cooldown("minecraft:ender_pearl", 40)
  ok(j, "set_item_cooldown", j:item_cooldown("minecraft:ender_pearl"))
  ok(j, "item_cooldown_left", j:item_cooldown_left("minecraft:ender_pearl") > 0.5)
  j:clear_item_cooldown("minecraft:ender_pearl")
  ok(j, "clear_item_cooldown", not j:item_cooldown("minecraft:ender_pearl"))
end

local function jogador1(j)
  ok(j, "is_player (jogador)", j:is_player())
  ok(j, "name", j:name() ~= "")
  ok(j, "language", j:language() ~= "")
  ok(j, "permission_level (comandos ligados?)", j:permission_level() >= 2)
  j:set_food(12)
  num(j, "set_food", j:food(), 12)
  j:set_saturation(3)
  num(j, "set_saturation", j:saturation(), 3)
  j:feed(2)
  num(j, "feed", j:food(), 14)
  j:set_food(20)
  j:set_xp_level(5)
  num(j, "set_xp_level", j:xp_level(), 5)
  num(j, "xp_to_next_level", j:xp_to_next_level(), 17)
  j:give_levels(2)
  num(j, "give_levels", j:xp_level(), 7)
  j:set_xp_level(0)
  j:set_player_text("t", "oi")
  txt(j, "player_text", j:player_text("t"), "oi")
  j:set_player_text("t", "")
  local pulos = j:stat("custom", "minecraft:jump")
  ok(j, "add_stat", j:add_stat("custom", "minecraft:jump", 5))
  num(j, "stat", j:stat("custom", "minecraft:jump"), pulos + 5)
  j:remove_recipe("minecraft:cake")
  ok(j, "give_recipe", j:give_recipe("minecraft:cake"))
  ok(j, "knows_recipe", j:knows_recipe("minecraft:cake"))
  ok(j, "remove_recipe", j:remove_recipe("minecraft:cake"))
  j:remove_advancement("minecraft:story/mine_stone")
  ok(j, "give_advancement", j:give_advancement("minecraft:story/mine_stone"))
  ok(j, "has_advancement", j:has_advancement("minecraft:story/mine_stone"))
  ok(j, "remove_advancement", j:remove_advancement("minecraft:story/mine_stone"))
  j:set_fly_speed(0.1)
  num(j, "set_fly_speed", j:fly_speed(), 0.1)
  j:set_fly_speed(0.05)
  ok(j, "run_command (comandos ligados?)", j:run_command("tag @s add sn_cmd"))
  ok(j, "run_command (resultado)", j:has_tag("sn_cmd"))
  j:remove_tag("sn_cmd")
  j:set_fire_immune(true)
  ok(j, "set_fire_immune", j:is_fire_immune())
  j:set_fire_immune(false)
  j:set_gamemode("survival")
end

local function jogador2(j)
  txt(j, "set_gamemode survival", j:gamemode(), "survival")
  j:set_can_fly(true)
  ok(j, "set_can_fly", j:can_fly())
  j:set_can_fly(false)
  ok(j, "set_can_fly(false)", not j:can_fly())
  j:set_gamemode("creative")
end

local function fim1(j)
  ok(j, "is_creative", j:is_creative())
  ok(j, "set_weather/rain_level: veio " .. j:rain_level(), j:rain_level() > 0.1)
  j:set_weather("clear", 600)
  local v = j.vars.vaca
  if v ~= nil then
    ok(j, "ticks_lived", v:ticks_lived() > 20)
    v:kill()
    ok(j, "kill", not v:is_alive())
  else
    ok(j, "a vaca sumiu antes da hora", false)
  end
  local z = j.vars.zumbi
  if z ~= nil then
    z:remove()
  end
  local b = j.vars.base
  j:set_world_number("salvo", 77)
  j:set_entity_number("salvo", 78)
  j:set_player_text("salvo", "guardado")
  j:set_world_number("sx", b.x)
  j:set_world_number("sy", b.y)
  j:set_world_number("sz", b.z)
  j:set_block_number(b, "salvo", 79)
end

local function listas(j)
  local t = {3, 1, 2}
  table.insert(t, 5)
  table.insert(t, 1, 9)
  t[2] = 4
  t[#t + 1] = 7
  num(j, "lista: tamanho", #t, 6)
  num(j, "table.remove", table.remove(t), 7)
  num(j, "table.remove(1)", table.remove(t, 1), 9)
  table.sort(t)
  txt(j, "table.sort e concat", table.concat(t, ","), "1,2,4,5")
  ok(j, "lista: item que falta", t[9] == nil and t[1] ~= nil)
  num(j, "lista: or", t[9] or 8, 8)
  txt(j, "lista constante", CORES[2], "verde")
  num(j, "require: função com lista", contas.soma(t), 12)
  num(j, "require: função e constante", contas.mais_dez(contas.DEZ), 20)
  table.insert(j.vars.numeros, 1)
  table.insert(j.vars.bichos, j)
  local eu = j.vars.bichos[1]
  ok(j, "lista de entidades em vars", eu == j)
  local grade = {{1, 2}, {3}}
  table.insert(grade[2], 4)
  num(j, "lista de listas", grade[2][2], 4)
end

local function metodos_de_lista(j)
  local t = {5, 12, 3}
  local limite = 10
  txt(j, "map", table.concat(t:map(function(x) return x * 2 end), ","), "10,24,6")
  txt(j, "filter (com variável de fora)", table.concat(t:filter(function(x) return x < limite end), ","), "5,3")
  num(j, "reduce", t:reduce(function(soma, x) return soma + x end, 0), 20)
  num(j, "find", t:find(function(x) return x > 10 end) or 0, 12)
  ok(j, "some e every", t:some(function(x) return x == 3 end) and not t:every(function(x) return x > 3 end))
  txt(j, "sort_by", table.concat(t:sort_by(function(x) return -x end), ","), "12,5,3")
  ok(j, "contains", t:contains(12) and not t:contains(4))
  num(j, "position", t:position(3), 3)
  txt(j, "sub e reverse", table.concat(t:sub(1, 2):reverse(), ","), "12,5")
  num(j, "sum", t:sum(), 20)
  num(j, "min e max", (t:max() or 0) - (t:min() or 0), 9)
  num(j, "shuffle", t:shuffle():sum(), 20)
  ok(j, "random", t:contains(t:random() or 0))
  txt(j, "a lista original não muda", table.concat(t, ","), "5,12,3")
end

local function por_baus(j)
  local b = j.vars.base
  j:set_block(b + vec(4, 0, -4), "sn_teste:caixa")
  j:set_block(b + vec(4, 0, -2), "minecraft:chest")
end

local function bau(j, nome, p)
  num(j, nome .. ": container_size", j:container_size(p), 27)
  num(j, nome .. ": add_container_item", j:add_container_item(p, "minecraft:emerald", 70), 70)
  txt(j, nome .. ": container_item", j:container_item(p, 1), "minecraft:emerald")
  num(j, nome .. ": container_count", j:container_count(p, 2), 6)
  num(j, nome .. ": count_container_item", j:count_container_item(p, "minecraft:emerald"), 70)
  num(j, nome .. ": take_container_item", j:take_container_item(p, "minecraft:emerald", 100), 70)
  txt(j, nome .. ": vazio no fim", j:container_item(p, 1), "minecraft:air")
end

local function baus(j)
  local b = j.vars.base
  bau(j, "storage", b + vec(4, 0, -4))
  bau(j, "baú do jogo", b + vec(4, 0, -2))
end

local function lista_guardada(j)
  table.insert(j.vars.numeros, 2)
  num(j, "lista em vars dura entre os ticks", contas.soma(j.vars.numeros), 3)
  j.vars.numeros = {}
  j.vars.bichos = {}
end

local function comidas(j)
  num(j, "food_value", j:food_value("minecraft:bread"), 5)
  num(j, "food_saturation", j:food_saturation("minecraft:bread"), 6)
  ok(j, "is_food", j:is_food("minecraft:apple") and not j:is_food("minecraft:stone"))
  ok(j, "can_always_eat", j:can_always_eat("minecraft:golden_apple"))
  num(j, "eat_seconds", j:eat_seconds("minecraft:dried_kelp"), 0.8)
  txt(j, "food_remainder", j:food_remainder("minecraft:mushroom_stew"), "minecraft:bowl")
  ok(j, "food_has_effect", j:food_has_effect("minecraft:spider_eye", "minecraft:poison"))
  ok(j, "is_drink", j:is_drink("minecraft:milk_bucket"))
  ok(j, "is_meat", j:is_meat("minecraft:beef"))
  ok(j, "is_fish", j:is_fish("minecraft:cod"))
  ok(j, "is_raw_food", j:is_raw_food("minecraft:beef") and not j:is_raw_food("minecraft:bread"))
  ok(j, "is_cooked_food", j:is_cooked_food("minecraft:cooked_beef"))
  ok(j, "is_animal_food", j:is_animal_food("minecraft:wheat", "minecraft:cow"))
  txt(j, "cooked_item", j:cooked_item("minecraft:beef"), "minecraft:cooked_beef")
  num(j, "cook_seconds", j:cook_seconds("minecraft:beef"), 5)
  num(j, "cook_xp", j:cook_xp("minecraft:beef"), 0.35)
  txt(j, "smelted_item", j:smelted_item("minecraft:raw_iron"), "minecraft:iron_ingot")
  num(j, "burn_seconds", j:burn_seconds("minecraft:coal"), 80)
  ok(j, "compost_chance", j:compost_chance("minecraft:bread") > 0)

  j:set_food(10)
  j:set_saturation(0)
  j:add_food(4)
  num(j, "add_food", j:food(), 14)
  j:remove_food(8)
  num(j, "remove_food", j:food(), 6)
  ok(j, "is_hungry", j:is_hungry() and not j:can_sprint())
  num(j, "missing_food", j:missing_food(), 14)
  num(j, "food_percent", j:food_percent(), 30)
  j:add_saturation(3)
  num(j, "add_saturation", j:saturation(), 3)
  j:set_exhaustion(2)
  num(j, "set_exhaustion", j:exhaustion(), 2)
  ok(j, "eat", j:eat("minecraft:bread"))
  num(j, "eat (fome)", j:food(), 11)
  j:clear_food()
  ok(j, "clear_food", j:is_starving())
  j:fill_food()
  ok(j, "fill_food", not j:needs_food())

  local antes = j:count_food()
  j:give("minecraft:beef", 3)
  num(j, "count_food", j:count_food(), antes + 3)
  ok(j, "cook_inventory", j:cook_inventory() >= 3)
  ok(j, "cook_inventory (resultado)", j:count_item("minecraft:cooked_beef") >= 3)
  local bifes = j:count_item("minecraft:cooked_beef")
  j:set_food(5)
  ok(j, "eat_from_inventory", j:eat_from_inventory("minecraft:cooked_beef"))
  num(j, "eat_from_inventory (gastou 1)", j:count_item("minecraft:cooked_beef"), bifes - 1)
  j:take_item("minecraft:cooked_beef", bifes - 1)
  j:fill_food()
  num(j, "armor_pieces", j:armor_pieces("nada"), 0)
  txt(j, "armor_set", j:armor_set(), "")
end

local function cozinha(j)
  local b = j.vars.base
  local trigo = b + vec(-2, 0, 2)
  j:set_block(trigo + vec(0, -1, 0), "minecraft:farmland")
  j:set_block(trigo, "minecraft:wheat")
  num(j, "crop_max_age", j:crop_max_age(trigo), 7)
  ok(j, "grow_crop", j:grow_crop(trigo, 7))
  ok(j, "is_crop_mature", j:is_crop_mature(trigo))
  ok(j, "harvest_crop", j:harvest_crop(trigo))
  txt(j, "harvest_crop (replantou)", j:block_at(trigo), "minecraft:wheat")
  num(j, "crop_age", j:crop_age(trigo), 0)

  local p = b + vec(2, 0, 2)
  j:set_block(p, "minecraft:cake")
  num(j, "cake_slices", j:cake_slices(p), 7)
  j:set_food(10)
  ok(j, "eat_cake", j:eat_cake(p))
  num(j, "eat_cake (fatias)", j:cake_slices(p), 6)
  j:fill_food()
  j:set_block(p, "minecraft:beehive")
  ok(j, "set_honey_level", j:set_honey_level(p, 5))
  num(j, "honey_level", j:honey_level(p), 5)
  j:set_block(p, "minecraft:composter")
  num(j, "compost_level", j:compost_level(p), 0)
  j:set_block(p, "minecraft:water_cauldron")
  ok(j, "cauldron_level", j:cauldron_level(p) > 0)
  j:set_block(p, "minecraft:campfire")
  ok(j, "is_lit", j:is_lit(p))
  ok(j, "set_lit", j:set_lit(p, false) and not j:is_lit(p))
end

-- Uma vaca parada no ar atira em outra; o tiro.lua anota o que viu nos números do mundo.
local function atirar(j)
  j:set_world_number("tiro_voou", 0)
  j:set_world_number("tiro_alvo", 0)
  local quem = j:spawn("minecraft:cow", j.vars.base + vec(-3, 8, 0))
  local alvo = j:spawn("minecraft:cow", j.vars.base + vec(3, 8, 0))
  if quem == nil or alvo == nil then
    ok(j, "vacas do teste de tiro", false)
    return
  end
  quem:set_no_ai(true)
  alvo:set_no_ai(true)
  ok(j, "shoot", quem:shoot("tiro", alvo) ~= nil)
  j.vars.vaca = alvo
  j.vars.zumbi = quem
end

local function conferir_tiro(j)
  num(j, "projétil: on_tick", j:world_number("tiro_voou"), 1)
  num(j, "projétil: on_hit no alvo", j:world_number("tiro_alvo"), 1)
  local alvo = j.vars.vaca
  local quem = j.vars.zumbi
  if alvo ~= nil then
    num(j, "projétil: dano", alvo:max_health() - alvo:health(), 1)
    alvo:remove()
  end
  if quem ~= nil then
    quem:remove()
  end
end

local function limpar(j)
  local b = j.vars.base
  for x = -6, 6 do
    for y = -1, 4 do
      for z = -6, 6 do
        local p = b + vec(x, y, z)
        if not j:is_air(p) then
          j:set_block(p, "minecraft:air")
        end
      end
    end
  end
end

local function resumo(j)
  j:tell("== Teste do StarlingNative: " .. j.vars.bons .. " certos, " .. j.vars.ruins .. " falharam ==")
  if j.vars.falhas ~= "" then
    j:tell(j.vars.falhas)
  end
end

function run(j, pedido)
  if j == nil then
    return
  end
  if pedido == 99 then
    resumo(j)
    return
  end
  if pedido == 1 and j.vars.passo == 0 then
    j.vars.passo = 1
  end
  local n = j.vars.passo
  if n == 0 or (pedido == 1 and n > 1) then
    return
  end
  j.vars.passo = n + 1
  if n == 1 then
    preparar(j)
    listas(j)
    metodos_de_lista(j)
    por_baus(j)
  elseif n == 2 then
    blocos(j)
    lista_guardada(j)
    baus(j)
  elseif n == 3 then
    mundo(j)
  elseif n == 4 then
    vaca1(j)
  elseif n == 5 then
    vaca2(j)
  elseif n == 6 then
    aldeao(j)
  elseif n == 7 then
    itens(j)
  elseif n == 8 then
    jogador1(j)
  elseif n == 9 then
    jogador2(j)
  elseif n == 10 then
    fim1(j)
  elseif n == 11 then
    comidas(j)
    cozinha(j)
    atirar(j)
  elseif n == 12 then
    conferir_tiro(j)
    limpar(j)
  elseif n >= 13 then
    j.vars.passo = 0
    resumo(j)
  end
end
