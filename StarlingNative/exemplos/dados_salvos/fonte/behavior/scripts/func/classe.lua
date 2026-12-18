function run(jogador, nome)
  jogador:set_player_text("classe", nome:lower())
  jogador:tell("Agora você é " .. nome:lower() .. ". Saia e entre de novo para ver o título.")
  if nome:lower() == "mago" then
    jogador:give("minecraft:blaze_rod")
  end
end
