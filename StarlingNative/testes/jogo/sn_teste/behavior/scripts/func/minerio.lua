function run(j)
  if j == nil then
    return
  end
  local p = j:block_pos()
  local total = 0
  -- 32 x 32 blocos em volta, em 4 camadas de 32 (o limite de count_blocks)
  for camada = 0, 3 do
    local y = -64 + camada * 32
    total = total + j:count_blocks(vec(p.x - 16, y, p.z - 16), vec(p.x + 15, y + 31, p.z + 15), "sn_teste:ruby_ore")
  end
  if total > 0 then
    j:tell("OK  minério gerado: " .. total .. " blocos perto de você")
  else
    j:tell("FALHOU  nenhum minério perto. O mundo é novo e não é plano?")
  end
end
