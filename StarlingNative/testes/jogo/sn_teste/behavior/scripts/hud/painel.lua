function on_draw(screen, data, player)
  screen:rect(6, 6, 110, 34, "#202040")
  screen:text("on_draw " .. math.floor(data.valor), 12, 11)
  screen:bar(12, 25, 70, 8, data.valor / 100, "#4F60E6")
  screen:item("minecraft:bread", 92, 15)
end
