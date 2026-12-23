vars = { total = 0 }

function run(jogador, vezes)
  if vezes < 1 then
    vezes = 1
  end
  jogador:show_overlay("olho", 40 * vezes)
  jogador:flash("#AA0000", 10)
  jogador:show_text("Você está sendo observado", 60)
end
