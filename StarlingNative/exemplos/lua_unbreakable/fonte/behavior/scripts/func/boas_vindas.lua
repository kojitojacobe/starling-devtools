class Contador
  n: number = 0
  rotulo: string = "?"

  function init(self, rotulo: string, inicio: number)
    self.rotulo = rotulo
    self.n = inicio
  end

  function somar(self, d: number): number
    self.n = self.n + d
    return self.n
  end
end

local function texto(c: Contador): string
  return c.rotulo .. "=" .. tostring(c.n)
end

function run(jogador: entity)
  local c: Contador = Contador.new("visitas", jogador:world_number("v"))
  local total: number = c:somar(1)
  jogador:set_world_number("v", total)
  local outro: Contador = c
  outro:somar(10)
  jogador:tell(texto(c))
  for i = 1, 3 do
    c:somar(i)
  end
  local lista: list = jogador:nearby("minecraft:zombie", 8)
  for i, z in ipairs(lista) do
    local zz: entity = z
    zz:set_glowing(true)
  end
end
