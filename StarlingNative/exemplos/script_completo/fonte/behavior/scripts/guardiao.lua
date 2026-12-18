--[[ Teste de regressão: usa todos os recursos da linguagem. ]]
local NOME = "Guardião"
local ALCANCE = 10
local LIGADO = true

vars = {
  casa = vec(0, 0, 0),
  tem_casa = false,
  inimigo = nil,
  ultimo_atacante = nil,
  golpes = 0,
  humor = "calmo",
}

local function mais_perto(mob, lista)
  local melhor = nil
  local menor = math.huge
  for i, e in ipairs(lista) do
    local d = mob:distance(e)
    if d < menor then
      menor = d
      melhor = e
    end
  end
  return melhor
end

local function quadrado(x)
  return x * x
end

local function rotulo(n)
  if n > 5 then return "muitos" elseif n > 0 then return "poucos" else return "nenhum" end
end

function on_spawn(mob)
  mob.vars.casa = mob:pos()
  mob.vars.tem_casa = true
  print(NOME, "guarda", mob.vars.casa, "dia?", tostring(mob:is_day()))
end

function on_tick(mob)
  if not LIGADO then return end
  local hostis = mob:nearby("minecraft:zombie", ALCANCE)
  local alvo = mob.vars.inimigo or mais_perto(mob, hostis)
  if #hostis > 0 and hostis[1] ~= nil then
    alvo = alvo or hostis[1]
  end
  mob.vars.inimigo = alvo
  if alvo and alvo:is_alive() and mob:can_see(alvo) then
    mob:set_target(alvo)
    mob:look_at(alvo)
    if mob:cooldown("tiro", 30) then
      local dir = (alvo:eye_pos() - mob:eye_pos()):normalize()
      dir.y = dir.y + 0.1
      mob:particles("minecraft:crit", 5, 0.2)
      alvo:push(dir * 0.3)
    end
  elseif mob.vars.tem_casa and mob:distance(mob.vars.casa) > 6 then
    mob:move_to(mob.vars.casa)
  end

  -- laços
  local soma = 0
  for i = 1, 10, 2 do soma = soma + quadrado(i) end
  local n = 0
  while n < 3 do n = n + 1 end
  repeat n = n - 1 until n <= 0
  for i = 3, 1, -1 do
    if i == 2 then break end
  end
  local dentro = 0
  do local k = 2 ; dentro = k ^ 3 // 1 % 5 end

  if mob:age() % 200 == 0 then
    mob.vars.humor = rotulo(mob.vars.golpes) .. " golpes"
    print(mob.vars.humor, soma, dentro, math.floor(math.sqrt(16)), math.max(1, 5, 3), math.random(1, 6),
          math.atan(1, 1) < math.pi, chance(0.5), mob:time_of_day(), mob:type())
  end
  if mob:health() < mob:max_health() * 0.3 and mob:cooldown("cura", 100) then
    mob:heal(4)
    mob:add_effect("minecraft:regeneration", 100, 0)
    mob:play_sound("minecraft:entity.skeleton.ambient")
  end
  if mob:in_water() or mob:in_lava() or mob:on_fire() then
    mob:jump()
    mob:set_fire(0)
  end
  local ninguem = nil
  if ninguem == nil and not mob:has_tag("calmo") then
    mob:add_tag("vigiando")
  end
end

function on_hurt(mob, dano, fonte)
  mob.vars.golpes = mob.vars.golpes + 1
  mob.vars.ultimo_atacante = fonte.attacker
  if fonte.damage_type == "minecraft:arrow" then return 0 end
  if mob:age() < 40 then return dano / 2 end
  return nil
end

function on_attack(mob, alvo, dano, tipo)
  mob.vars.inimigo = alvo
  if tipo == "minecraft:zombie" then return dano + 2 end
end

function on_death(mob, fonte)
  local quem = fonte.attacker
  if quem and quem:is_player() then
    quem:add_effect("minecraft:glowing", 200)
    quem:play_sound("minecraft:entity.player.levelup", 1, 1.5)
  end
  print("guardião caiu:", fonte.damage_type, "golpes:", mob.vars.golpes)
end
