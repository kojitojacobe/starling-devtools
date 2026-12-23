-- Avisa o testes.lua pelos números do mundo.
function on_tick(projectile)
  projectile:set_world_number("tiro_voou", 1)
end

function on_hit(projectile, target, owner)
  if owner ~= nil then
    projectile:set_world_number("tiro_alvo", 1)
  end
end
