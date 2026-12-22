-- um creeper que pula mais alto, não se machuca com explosões e não estraga o mundo
function on_jump_power(mob, forca)
  return forca * 1.5
end

function on_explosion(mob, centro)
  return false
end

function on_griefing(mob, pode)
  return false
end
