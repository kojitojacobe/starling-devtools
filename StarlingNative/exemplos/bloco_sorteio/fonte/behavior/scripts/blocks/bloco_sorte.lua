-- Script do Bloco da Sorte: além do sorteio de [[drops]], às vezes acontece algo.

function on_break(jogador, ponto)
  if chance(0.1) then
    jogador:drop_at(ponto, "minecraft:emerald", 3)
    jogador:play_sound("minecraft:entity.player.levelup")
    jogador:action_bar("Sorte grande!")
  elseif chance(0.05) then
    jogador:spawn("minecraft:zombie", ponto)
    jogador:action_bar("Azar...")
  end
  return true
end

-- Clique direito: diz quantas esmeraldas você carrega (exemplo de count_item).
function on_use(jogador, ponto)
  local n = jogador:count_item("minecraft:emerald")
  jogador:action_bar("Você tem " .. tostring(n) .. " esmeraldas")
  return true
end
