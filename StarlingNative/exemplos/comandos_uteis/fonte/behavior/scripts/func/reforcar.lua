function run(jogador)
  if jogador:held_item() == "minecraft:air" then
    jogador:tell("Segure um item primeiro")
    return
  end

  local nivel = jogador:held_enchantment("minecraft:unbreaking")
  if nivel < 3 and jogador:enchant_held("minecraft:unbreaking", nivel + 1) then
    jogador:set_held_lore("Reforçado por " .. jogador:name())
    jogador:play_private_sound("minecraft:block.anvil.use", 0.6, 1.2)
    jogador:tell("Inquebrável " .. (nivel + 1))
  else
    jogador:tell("Este item já está no máximo")
  end
  jogador:tell("Espaços livres no inventário: " .. jogador:empty_slots())
end
