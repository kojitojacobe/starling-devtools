local function linha(j, nome, bom)
  if bom then
    j:tell("OK  " .. nome)
  else
    j:tell("FALHOU  " .. nome)
  end
end

function run(j)
  if j == nil then
    return
  end
  local p = vec(j:world_number("sx"), j:world_number("sy"), j:world_number("sz"))
  linha(j, "world_number salvo", j:world_number("salvo") == 77)
  linha(j, "entity_number salvo", j:entity_number("salvo") == 78)
  linha(j, "player_text salvo", j:player_text("salvo") == "guardado")
  linha(j, "block_number salvo", j:block_number(p, "salvo") == 79)
end
