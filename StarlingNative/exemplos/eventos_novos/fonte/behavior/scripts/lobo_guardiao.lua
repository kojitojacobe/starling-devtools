-- Os eventos novos de mob: domar, montar, cruzar, projéteis, equipamento, experiência,
-- teleporte, empurrão, totem e afogamento.
vars = { cruzas = 0 }

function on_tame(mob, jogador)
  -- só quem estiver agachado consegue domar
  if not jogador:is_crouching() then
    jogador:tell("Agache para domar o Lobo Guardião.")
    return false
  end
  return true
end

function on_mount(mob, veiculo, montando)
  return true
end

function on_ridden(mob, passageiro, montando)
  if montando then
    passageiro:tell("Segure firme!")
  end
  return true
end

function on_breed(mob, parceiro, filhote)
  mob.vars.cruzas = mob.vars.cruzas + 1
  mob:particles("minecraft:heart", 5)
end

function on_projectile(mob, projetil, tipo)
  -- flechas atravessam sem efeito
  return tipo ~= "minecraft:arrow"
end

function on_equip(mob, encaixe, item)
  print("encaixe " .. encaixe .. " agora tem " .. item)
end

function on_xp_drop(mob, quantidade)
  return quantidade * 3
end

function on_teleport(mob, de, para)
  mob:particles("minecraft:portal", 20)
end

function on_knockback(mob, forca)
  return forca / 2
end

function on_totem(mob)
  return true
end

function on_drown(mob, dano)
  return 0
end
