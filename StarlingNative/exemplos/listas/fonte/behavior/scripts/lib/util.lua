-- Funções que qualquer script deste mod pode usar com require("lib/util").

function distancia(a, b)
  return math.floor((a - b):length())
end

function escrever(p)
  return table.concat({p.x, p.y, p.z}, " ")
end
