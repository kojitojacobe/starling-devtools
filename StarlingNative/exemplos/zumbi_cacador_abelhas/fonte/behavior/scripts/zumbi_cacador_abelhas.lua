-- Zumbi Caçador de Abelhas: ignora jogadores e persegue abelhas.

local RAIO = 24
local DANO = 4

-- Variáveis do mob (cada zumbi tem as suas; duram entre ticks)
vars = {
  alvo = nil,        -- a abelha que ele está caçando
  abates = 0,
  furioso = false,
}

-- Passeia um pouco quando não tem abelha por perto.
local function passear(mob)
  if mob:cooldown("passeio", 100) then
    local p = mob:pos()
    local destino = p + vec(math.random(-8, 8), 0, math.random(-8, 8))
    mob:move_to(destino, 0.8)
  end
end

function on_spawn(mob)
  mob:play_sound("minecraft:entity.zombie.ambient", 1, 0.6)
  print("zumbi caçador nasceu em", mob:pos())
end

function on_tick(mob)
  local alvo = mob.vars.alvo
  if not alvo or not alvo:is_alive() or mob:distance(alvo) > RAIO then
    alvo = mob:nearest("minecraft:bee", RAIO)
    mob.vars.alvo = alvo
  end

  if alvo then
    mob:look_at(alvo)
    local velocidade = 1.2
    if mob.vars.furioso then
      velocidade = 1.6
    end
    mob:move_to(alvo, velocidade)
    if mob:distance(alvo) < 2.0 and mob:cooldown("golpe", 20) then
      if mob:attack(alvo, DANO) and not alvo:is_alive() then
        mob.vars.abates = mob.vars.abates + 1
        mob:particles("minecraft:angry_villager", 6)
      end
    end
  else
    passear(mob)
  end

  -- fica furioso com 3 abates ou mais
  if mob.vars.abates >= 3 and not mob.vars.furioso then
    mob.vars.furioso = true
    mob:add_effect("minecraft:speed", 600, 1)
    mob:set_glowing(true)
  end

  -- foge de jogadores perto demais
  for i, e in ipairs(mob:nearby("player", 4)) do
    local fuga = (mob:pos() - e:pos()):normalize() * 6
    mob:move_to(mob:pos() + fuga, 1.4)
    break
  end
end

-- Abelhas ferroam: ele toma metade do dano delas.
function on_hurt(mob, dano, fonte)
  if fonte.damage_type == "minecraft:sting" then
    return dano * 0.5
  end
end

-- Contra abelhas, bate o dobro.
function on_attack(mob, alvo, dano, tipo)
  if tipo == "minecraft:bee" then
    return dano * 2
  end
end

function on_death(mob, fonte)
  print("zumbi caçador morreu com " .. mob.vars.abates .. " abates; causa: " .. fonte.damage_type)
end
