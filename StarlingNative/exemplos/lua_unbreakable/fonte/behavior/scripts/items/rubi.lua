-- Rubi em Lua 5.4 Unbreakable: tipos obrigatórios e uma classe.

class Mago
  mana: number = 100
  nome: string = ""
  alvo: entity = nil
  centro: vec = vec(0, 0, 0)

  function nomear(self, nome: string): Mago
    self.nome = nome
    return self
  end

  function gastar(self, custo: number): boolean
    if self.mana < custo then
      return false
    end
    self.mana = self.mana - custo
    return true
  end

  function recuperar(self, quanto: number)
    self.mana = math.min(100, self.mana + quanto)
    if self:cheio() then
      self.centro = vec(1, 2, 3)
    end
  end

  function cheio(self): boolean
    return self.mana >= 100
  end
end

local CUSTO: number = 30

vars = { mago: Mago = Mago.new(), usos: number = 0, ultimo: entity = nil }

local function dobro(x: number): number
  return x * 2
end

function on_use(jogador: entity): boolean
  local m: Mago = jogador.vars.mago
  if m.nome == "" then
    m.nome = jogador:name()
  end
  local outro: Mago = Mago.new():nomear("copia")
  local mesmo: boolean = outro == m
  if m:gastar(dobro(CUSTO / 2)) then
    jogador.vars.usos = jogador.vars.usos + 1
    m.alvo = jogador:nearest("minecraft:zombie", 10)
    local a: entity = m.alvo
    if a ~= nil then
      a:hurt(4)
    end
    jogador:action_bar(m.nome .. ": mana " .. tostring(m.mana) .. " " .. tostring(m))
    return true
  end
  m:recuperar(10)
  jogador:action_bar("sem mana")
  return false
end

function on_hold(jogador: entity)
  local m: Mago = jogador.vars.mago
  if jogador:cooldown("regen", 20) then
    m:recuperar(1)
  end
end
