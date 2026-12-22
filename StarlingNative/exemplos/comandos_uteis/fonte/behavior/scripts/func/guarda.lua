function run(jogador)
  local lugar = jogador:pos() + jogador:look_dir() * 3
  if not jogador:has_space(lugar, 1.4, 2.7) then
    jogador:tell("Não cabe um golem aí")
    return
  end

  local golem = jogador:spawn("minecraft:iron_golem", lugar)
  if golem == nil then
    return
  end
  golem:set_name("Guarda de " .. jogador:name())
  golem:set_home(jogador, 12)
  golem:add_modifier("minecraft:max_health", "guarda", 50, "add", true)
  golem:heal(50)

  jogador:join_team("guardas")
  golem:join_team("guardas")
  jogador:set_team_color("guardas", "aqua")
end
