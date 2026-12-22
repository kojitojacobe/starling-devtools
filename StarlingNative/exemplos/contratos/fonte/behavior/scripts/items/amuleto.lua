-- Amuleto: gasta mana para curar. O amuleto.target ao lado diz o que as funções e o evento
-- precisam cumprir para o mod compilar.

class Reserva
  mana: number = 100

  function gastar(self, custo: number): boolean
    if custo < 0 or self.mana < custo then
      return false
    end
    self.mana = self.mana - custo
    return true
  end
end

vars = { reserva: Reserva = Reserva.new() }

-- Quanto curar: metade do que falta, no mínimo 1, sem passar da vida máxima.
local function cura(vida: number, maxima: number): number
  local falta: number = maxima - vida
  if falta <= 0 then
    return 0
  end
  return math.min(math.max(falta / 2, 1), falta)
end

function on_use(jogador: entity): boolean
  local r: Reserva = jogador.vars.reserva
  local quanto: number = cura(jogador:health(), jogador:max_health())
  if quanto > 0 and r:gastar(10) then
    jogador:heal(quanto)
  end
  jogador:tell("Mana: " .. r.mana)
  return true
end