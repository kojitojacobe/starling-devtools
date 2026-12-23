vars = { passo = 0, porco = nil, enfeite = nil }

function run(j, pedido)
  if j == nil then
    return
  end
  if pedido > 0 then
    j.vars.passo = pedido
  end
  local n = j.vars.passo
  if n == 0 then
    return
  end
  j.vars.passo = n + 1
  local olhar = j:look_dir()
  local frente = j:pos() + vec(olhar.x, 0, olhar.z):normalize() * 3

  if n == 1 then
    j:tell("1/15: aviso no canto da tela, com esmeralda")
    j:toast("Aviso de teste", "Texto do aviso", "minecraft:emerald")
  elseif n == 2 then
    j:tell("2/15: placar na lateral, com 2 linhas")
    j:set_sidebar("Placar", "Linha um\nLinha dois")
  elseif n == 3 then
    j:clear_sidebar()
    j:tell("3/15: o placar sumiu e há um título grande com subtítulo")
    j:show_title("Título", "Subtítulo", 50)
  elseif n == 4 then
    j:tell("4/15: porco parado com barra de chefe vermelha e contorno brilhante")
    local porco = j:spawn("minecraft:pig", frente)
    if porco ~= nil then
      porco:set_no_ai(true)
      porco:set_glowing(true)
      porco:show_boss_bar("Porco Chefe", "red", "notched_10")
    end
    j.vars.porco = porco
  elseif n == 5 then
    j:tell("5/15: a barra de chefe caiu para a metade")
    local porco = j.vars.porco
    if porco ~= nil then
      porco:set_health(5)
    end
  elseif n == 6 then
    j:tell("6/15: a barra sumiu e o porco está pequeno")
    local porco = j.vars.porco
    if porco ~= nil then
      porco:hide_boss_bar()
      porco:set_attribute("minecraft:scale", 0.4)
    end
  elseif n == 7 then
    local porco = j.vars.porco
    if porco ~= nil then
      porco:remove()
    end
    j:tell("7/15: o porco sumiu e a tela pisca em vermelho")
    j:flash("#FF0000", 15)
  elseif n == 8 then
    j:tell("8/15: texto grande no meio da tela")
    j:show_text("Texto na tela", 50)
  elseif n == 9 then
    j:tell("9/15: som de sino, que só você ouve")
    j:play_private_sound("minecraft:block.bell.use")
  elseif n == 10 then
    j:tell("10/15: texto flutuante na sua frente")
    j.vars.enfeite = j:spawn_text(frente + vec(0, 1.5, 0), "Texto flutuante")
  elseif n == 11 then
    local velho = j.vars.enfeite
    if velho ~= nil then
      velho:remove()
    end
    j:tell("11/15: bloco de diamante de enfeite, com metade do tamanho")
    local bloco = j:spawn_block_display(frente + vec(0, 1, 0), "minecraft:diamond_block")
    if bloco ~= nil then
      bloco:set_display_scale(vec(0.5, 0.5, 0.5))
    end
    j.vars.enfeite = bloco
  elseif n == 12 then
    local velho = j.vars.enfeite
    if velho ~= nil then
      velho:remove()
    end
    j:tell("12/15: corações na sua frente")
    j:particles_at("minecraft:heart", frente + vec(0, 1.5, 0), 15, vec(0.5, 0.5, 0.5))
  elseif n == 13 then
    j:tell("13/15: painel escrito em Lua no alto à esquerda (texto, barra pela metade e pão)")
    j:show_hud("painel")
  elseif n == 14 then
    j:hide_hud("painel")
    j:tell("14/15: o painel sumiu e a câmera olha você de cima por 2 segundos")
    j:view_from(j:pos() + vec(4, 5, 4), j:pos(), 40)
  else
    j:tell("15/15: a câmera voltou ao normal. Fim! Me diga os números que não apareceram.")
    j.vars.passo = 0
  end
end
