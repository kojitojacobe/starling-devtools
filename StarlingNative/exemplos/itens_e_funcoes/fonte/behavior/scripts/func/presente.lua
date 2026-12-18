function run(jogador)
  if jogador:held_item() == "minecraft:emerald" then
    jogador:consume_held(1)
  end
  jogador:give("minecraft:diamond", 1)
  jogador:run_command("particle minecraft:happy_villager ~ ~1 ~ 0.5 0.5 0.5 0 20")
  call("susto", jogador)
end
