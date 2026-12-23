function run(jogador)
  -- jogador novo: começa com a mana cheia
  if jogador:entity_number("mana_iniciada") == 0 then
    jogador:set_entity_number("mana_iniciada", 1)
    jogador:set_entity_number("mana", 100)
  end
  local mana = math.min(100, jogador:entity_number("mana") + 5)
  jogador:set_entity_number("mana", mana)
  jogador:set_hud_value("mana", "mana", mana)
end
