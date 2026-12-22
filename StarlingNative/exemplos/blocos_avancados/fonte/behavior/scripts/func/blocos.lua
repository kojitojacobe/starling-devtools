function run(jogador)
  local frente = jogador:looking_at(5)
  jogador:tell("Você olha para o " .. jogador:facing() .. ", a " .. math.floor(jogador:distance_to(frente)) .. " blocos do alvo")

  -- Sentado numa cadeira? Se não, tenta sentar no bloco que está olhando.
  if jogador:is_seated() then
    jogador:tell("Você já está sentado")
  elseif jogador:sit(frente) then
    jogador:tell("Sentou!")
  end

  -- Blocos: gira o que tem "facing"; abre portas e alçapões; derruba o resto como areia.
  if jogador:is_air(frente) then
    jogador:tell("Ali não tem bloco")
  elseif jogador:rotate_block(frente) then
    jogador:tell("Girou o bloco")
  elseif jogador:set_block_property(frente, "open", "true") then
    jogador:tell("Abriu")
  elseif jogador:is_crouching() then
    jogador:fall_block(frente)
  end

  -- Item da mão: durabilidade, nome e conserto.
  local gasto = jogador:held_damage()
  local total = jogador:held_max_damage()
  if total > 0 then
    jogador:tell("Durabilidade: " .. (total - gasto) .. "/" .. total)
    jogador:repair_held(10)
  end
  if jogador:held_name() == "" then
    jogador:set_held_name("Item do " .. jogador:name())
  end

  jogador:tell("Experiência: " .. math.floor(jogador:xp_progress() * 100) .. "% do nível")
  if jogador:is_moving() then
    jogador:tell("(e você está andando)")
  end
end
