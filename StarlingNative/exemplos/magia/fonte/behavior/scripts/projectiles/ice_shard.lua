-- O gelo não fere outros magos: passa por eles.
function on_hit(projectile, target, owner)
  if target:type() == "magia:ice_mage" then
    return false
  end
end
