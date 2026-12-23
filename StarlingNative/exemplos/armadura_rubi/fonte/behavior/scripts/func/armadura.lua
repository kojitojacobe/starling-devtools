-- /armadura: conta as peças de rubi e avisa se o conjunto está completo.
function run(jogador)
  jogador:tell("Peças de rubi: " .. jogador:armor_pieces("ruby") .. " de 4")
  if jogador:armor_set() == "ruby" then
    jogador:tell("Conjunto completo: velocidade e resistência ao fogo.")
  end
end
