-- Fica de longe e atira: um tiro por vez e, a cada três, um leque.
vars = { tiros = 0 }

function on_tick(mob)
  local alvo = mob:nearest("player", 20)
  if alvo == nil or alvo:is_creative() or not mob:can_see(alvo) then
    return
  end
  mob:look_at(alvo)
  if mob:distance(alvo) < 6 then
    mob:move_to(mob:pos() + (mob:pos() - alvo:pos()):normalize() * 5, 1.1)
  end
  if mob:cooldown("tiro", 30) then
    mob.vars.tiros = mob.vars.tiros + 1
    if mob.vars.tiros % 3 == 0 then
      for i = -2, 2 do
        mob:shoot("ice_shard", alvo, i * 15)
      end
    else
      mob:shoot("ice_shard", alvo)
    end
  end
end
