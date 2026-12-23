class Raiva
  nivel: number = 0
  quem: entity = nil

  function subir(self, d: number)
    self.nivel = self.nivel + d
  end
end

vars = { raiva: Raiva = Raiva.new() }

function on_hurt(mob: entity, dano: number, fonte: damage_source): number
  local r: Raiva = mob.vars.raiva
  r:subir(dano)
  r.quem = fonte.attacker
  if r.nivel > 20 then
    return dano / 2
  end
  return dano
end

function on_tick(mob: entity)
  local r: Raiva = mob.vars.raiva
  local alvo: entity = r.quem
  if alvo ~= nil and r.nivel > 10 then
    mob:set_target(alvo)
  end
end
