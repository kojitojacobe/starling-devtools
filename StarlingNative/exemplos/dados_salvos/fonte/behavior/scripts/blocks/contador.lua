-- Bloco Contador: cada bloco lembra quantas vezes foi clicado, mesmo depois de fechar o jogo.

function on_use(jogador, ponto)
  local cliques = jogador:add_block_number(ponto, "cliques")   -- soma 1 e devolve o total
  jogador:action_bar("Este bloco já foi clicado " .. tostring(cliques) .. " vezes")
  return true
end

-- Os números do bloco não somem sozinhos: apague ao quebrar,
-- senão um bloco novo no mesmo lugar começa com a contagem antiga.
function on_break(jogador, ponto)
  local cliques = jogador:block_number(ponto, "cliques")
  if cliques > 0 then
    jogador:tell("O contador parou em " .. tostring(cliques))
  end
  jogador:clear_block_data(ponto)
  return true
end
