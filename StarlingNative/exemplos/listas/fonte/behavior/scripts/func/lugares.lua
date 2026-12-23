-- /lugar marcar, /lugar esquecer e /lugares
local util = require("lib/util")

local MAXIMO = 5

-- Uma lista só para o mundo todo, até ele fechar; para salvar, use os dados salvos.
vars = { lugares = {} }

function run(jogador, pedido)
  if jogador == nil then
    return
  end
  local lugares = jogador.vars.lugares
  if pedido == "marcar" then
    if #lugares >= MAXIMO then
      table.remove(lugares, 1)  -- cheio: sai o mais antigo
    end
    table.insert(lugares, jogador:block_pos())
    jogador:tell("Lugar " .. #lugares .. " marcado")
  elseif pedido == "esquecer" then
    table.remove(lugares)
    jogador:tell("Restam " .. #lugares)
  else
    jogador:tell("Lugares: " .. #lugares .. " de " .. MAXIMO)
    for i, lugar in ipairs(lugares) do
      jogador:tell(i .. ": " .. util.escrever(lugar) .. ", a " .. util.distancia(jogador:pos(), lugar) .. " blocos")
    end
  end
end
