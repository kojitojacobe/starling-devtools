function on_submit(player, button, values)
  if button == "shop" then
    call("loja", player)
    return
  end
  local nome = values.nickname
  if nome == "" then
    nome = player:name()
  end
  player:tell(nome .. " entrou no time " .. values.team .. " (nível " .. values.skill .. ")")
  if values.alerts then
    player:tell("Avisos ligados")
  end
end
