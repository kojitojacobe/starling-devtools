-- /assar: assa na hora toda a comida crua do inventário.
function run(jogador)
  local quantos = jogador:cook_inventory()
  if quantos > 0 then
    jogador:tell("Assados: " .. quantos)
  else
    jogador:tell("Nada para assar.")
  end
end
