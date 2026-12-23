-- /colher: colhe e replanta as plantações maduras em volta.
function run(jogador)
  local aqui = jogador:pos()
  local colhidas = 0
  for x = -4, 4 do
    for z = -4, 4 do
      if jogador:harvest_crop(vec(aqui.x + x, aqui.y, aqui.z + z)) then
        colhidas = colhidas + 1
      end
    end
  end
  jogador:tell("Plantações colhidas: " .. colhidas)
end
