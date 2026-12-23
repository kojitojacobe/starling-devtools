-- Ao fechar o cofre, conta os diamantes guardados.
function on_close(jogador, ponto)
  local n = jogador:count_container_item(ponto, "minecraft:diamond")
  if n > 0 then
    jogador:action_bar("Diamantes no cofre: " .. n)
  end
end

-- Cofre recém-colocado: na primeira vez que abre, vem com 3 diamantes.
function on_place(jogador, ponto)
  jogador:set_block_number(ponto, "novo", 1)
  return true
end

function on_open(jogador, ponto)
  if jogador:block_number(ponto, "novo") == 1 then
    jogador:set_block_number(ponto, "novo", 0)
    jogador:add_container_item(ponto, "minecraft:diamond", 3)
  end
  return true
end

-- Bater no cofre agachado: diz o que há no primeiro espaço e devolve um diamante.
function on_click(jogador, ponto)
  if jogador:is_crouching() and jogador:container_count(ponto, 1) > 0 then
    jogador:tell("Espaço 1 de " .. jogador:container_size(ponto) .. ": " .. jogador:container_item(ponto, 1))
    if jogador:take_container_item(ponto, "minecraft:diamond") == 1 then
      jogador:give("minecraft:diamond")
    end
    return false
  end
  return true
end
