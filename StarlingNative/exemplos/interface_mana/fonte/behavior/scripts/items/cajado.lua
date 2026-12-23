-- Cajado: clique direito gasta 25 de mana e dá velocidade por 10 segundos.
function on_use(jogador)
  local mana = jogador:entity_number("mana")
  if mana < 25 then
    jogador:action_bar("Sem mana: espere ela voltar")
    return false
  end
  mana = mana - 25
  jogador:set_entity_number("mana", mana)
  jogador:set_hud_value("mana", "mana", mana)
  jogador:add_effect("minecraft:speed", 200, 1)
  jogador:play_sound("minecraft:entity.illusioner.cast_spell")
  return true
end
