-- Quem está paralisado vê a tela piscar e sangra de vez em quando.
function on_added(alvo, nivel)
  alvo:flash("#660000", 15)
  alvo:show_text("Você não consegue se mexer", 40)
end

function on_tick(alvo, nivel)
  if alvo:cooldown("sangue", 10) then
    alvo:particles("pocoes:sangue", 4 * nivel, 0.3)
  end
end

function on_removed(alvo)
  alvo:action_bar("Você voltou a se mexer")
end
