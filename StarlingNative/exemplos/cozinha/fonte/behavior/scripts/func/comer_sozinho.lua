-- A cada 2 segundos: com fome, come a melhor comida do inventário sem desperdiçar.
function run(jogador)
  if jogador:is_hungry() and jogador:auto_eat() then
    jogador:action_bar("Você comeu alguma coisa.")
  end
end
