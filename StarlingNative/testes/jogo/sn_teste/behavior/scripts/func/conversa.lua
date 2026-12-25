function run(j)
  if j ~= nil and j:event_id():lower():contains("oi teste") then
    j:tell("OK  li no chat: " .. j:event_id())
  end
end
