-- Módulo do teste do require.
local DEZ = 10

function soma(t)
  local s = 0
  for i, v in ipairs(t) do
    s = s + v
  end
  return s
end

function mais_dez(x)
  return x + DEZ
end
