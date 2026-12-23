function on_submit(j, botao, valores)
  local veio = "texto '" .. valores.texto .. "', cor '" .. valores.cor .. "', número " .. valores.numero
  if botao == "mostrar" then
    j:tell("Menu: " .. veio .. ", marcado " .. tostring(valores.marcado))
    return
  end
  if valores.texto == "olá, você" and valores.cor == "verde água" and valores.numero == 2.5 and valores.marcado then
    j:tell("OK  menu com campos e botões")
  else
    j:tell("FALHOU  menu: veio " .. veio .. ", marcado " .. tostring(valores.marcado))
  end
end
