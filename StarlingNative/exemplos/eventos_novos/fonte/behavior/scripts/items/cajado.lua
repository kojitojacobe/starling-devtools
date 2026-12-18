-- Os eventos novos de item: usar segurando, soltar, jogar, pegar, fabricar, fornalha,
-- quebrar, trocar de espaço e golpe crítico.
function on_use_start(jogador)
  return true
end

function on_using(jogador, faltam)
  if faltam % 20 == 0 then
    jogador:particles("minecraft:enchant", 3)
  end
end

function on_release(jogador, faltavam)
  jogador:tell("Soltou com " .. faltavam .. " ticks faltando")
  return true
end

function on_toss(jogador)
  jogador:tell("O cajado não sai da sua mão!")
  return false
end

function on_pickup(jogador, quantidade)
  jogador:tell("Pegou " .. quantidade .. " cajado(s)")
end

function on_craft(jogador, quantidade)
  jogador:play_sound("minecraft:block.anvil.use")
end

function on_smelt(jogador, quantidade)
end

function on_broken(jogador)
  jogador:tell("O cajado se partiu.")
end

function on_select(jogador, espaco)
  jogador:tell("Cajado no espaço " .. espaco)
end

function on_critical(jogador, tipo, multiplicador)
  if tipo == "minecraft:zombie" then
    return multiplicador * 2
  end
  return multiplicador
end
