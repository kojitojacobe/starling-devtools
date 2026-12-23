-- A faca que bate num bloco cai no chão para ser pega de novo.
function on_hit_block(projectile, point, block, owner)
  projectile:drop_item("magia:knife")
end
