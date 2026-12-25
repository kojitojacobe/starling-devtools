-- Gerado por testes/jogo/gerar.py
vars = { vistos = ",", quantos = 0 }

local function faltam(v)
  local f = ""
  if not v:contains(",jump,") then
    f = f .. "- pular  [jump]\n"
  end
  if not v:contains(",sneak,") then
    f = f .. "- agachar  [sneak]\n"
  end
  if not v:contains(",unsneak,") then
    f = f .. "- levantar  [unsneak]\n"
  end
  if not v:contains(",sprint,") then
    f = f .. "- correr  [sprint]\n"
  end
  if not v:contains(",sprint_stop,") then
    f = f .. "- parar de correr  [sprint_stop]\n"
  end
  if not v:contains(",fly,") then
    f = f .. "- voar no criativo  [fly]\n"
  end
  if not v:contains(",fly_stop,") then
    f = f .. "- parar de voar  [fly_stop]\n"
  end
  if not v:contains(",land,") then
    f = f .. "- voltar ao chão  [land]\n"
  end
  if not v:contains(",enter_water,") then
    f = f .. "- entrar na água  [enter_water]\n"
  end
  if not v:contains(",leave_water,") then
    f = f .. "- sair da água  [leave_water]\n"
  end
  if not v:contains(",swim,") then
    f = f .. "- nadar (correr debaixo d'água)  [swim]\n"
  end
  if not v:contains(",climb,") then
    f = f .. "- subir uma escada de mão  [climb]\n"
  end
  if not v:contains(",hotbar,") then
    f = f .. "- trocar de espaço na barra  [hotbar]\n"
  end
  if not v:contains(",swing,") then
    f = f .. "- bater no ar  [swing]\n"
  end
  if not v:contains(",hit_block,") then
    f = f .. "- bater num bloco  [hit_block]\n"
  end
  if not v:contains(",break_block,") then
    f = f .. "- quebrar um bloco  [break_block]\n"
  end
  if not v:contains(",place_block,") then
    f = f .. "- colocar um bloco  [place_block]\n"
  end
  if not v:contains(",attack,") then
    f = f .. "- bater num mob  [attack]\n"
  end
  if not v:contains(",deal_damage,") then
    f = f .. "- ferir um mob  [deal_damage]\n"
  end
  if not v:contains(",kill,") then
    f = f .. "- matar um mob  [kill]\n"
  end
  if not v:contains(",interact_entity,") then
    f = f .. "- clicar num mob  [interact_entity]\n"
  end
  if not v:contains(",toss,") then
    f = f .. "- jogar um item fora  [toss]\n"
  end
  if not v:contains(",pickup_item,") then
    f = f .. "- pegar um item do chão  [pickup_item]\n"
  end
  if not v:contains(",open_container,") then
    f = f .. "- abrir um baú  [open_container]\n"
  end
  if not v:contains(",close_container,") then
    f = f .. "- fechar o baú  [close_container]\n"
  end
  if not v:contains(",craft,") then
    f = f .. "- fabricar algo  [craft]\n"
  end
  if not v:contains(",creative_item,") then
    f = f .. "- pegar um item no menu do criativo  [creative_item]\n"
  end
  if not v:contains(",chat,") then
    f = f .. "- escrever no chat  [chat]\n"
  end
  if not v:contains(",run_command,") then
    f = f .. "- usar um comando  [run_command]\n"
  end
  if not v:contains(",equip,") then
    f = f .. "- vestir uma armadura  [equip]\n"
  end
  if not v:contains(",effect_add,") then
    f = f .. "- receber um efeito (/effect)  [effect_add]\n"
  end
  if not v:contains(",shoot,") then
    f = f .. "- atirar com o arco  [shoot]\n"
  end
  if not v:contains(",bow_draw,") then
    f = f .. "- puxar o arco  [bow_draw]\n"
  end
  if not v:contains(",projectile_hit,") then
    f = f .. "- acertar algo com a flecha  [projectile_hit]\n"
  end
  if not v:contains(",egg,") then
    f = f .. "- jogar um ovo  [egg]\n"
  end
  if not v:contains(",ender_pearl,") then
    f = f .. "- usar uma pérola do End  [ender_pearl]\n"
  end
  if not v:contains(",bucket_fill,") then
    f = f .. "- encher um balde  [bucket_fill]\n"
  end
  if not v:contains(",bonemeal,") then
    f = f .. "- usar farinha de osso  [bonemeal]\n"
  end
  if not v:contains(",mount,") then
    f = f .. "- entrar num barco  [mount]\n"
  end
  if not v:contains(",dismount,") then
    f = f .. "- sair do barco  [dismount]\n"
  end
  if not v:contains(",vehicle_create,") then
    f = f .. "- colocar um barco  [vehicle_create]\n"
  end
  if not v:contains(",ring_bell,") then
    f = f .. "- tocar um sino  [ring_bell]\n"
  end
  if not v:contains(",play_note,") then
    f = f .. "- tocar um bloco musical  [play_note]\n"
  end
  if not v:contains(",open_sign,") then
    f = f .. "- colocar uma placa  [open_sign]\n"
  end
  if not v:contains(",sign_edit,") then
    f = f .. "- escrever na placa  [sign_edit]\n"
  end
  if not v:contains(",bed_enter,") then
    f = f .. "- clicar numa cama à noite  [bed_enter]\n"
  end
  if not v:contains(",sleep,") then
    f = f .. "- deitar  [sleep]\n"
  end
  if not v:contains(",wake,") then
    f = f .. "- levantar da cama  [wake]\n"
  end
  if not v:contains(",ignite_block,") then
    f = f .. "- acender fogo com isqueiro  [ignite_block]\n"
  end
  if not v:contains(",tnt,") then
    f = f .. "- acender TNT  [tnt]\n"
  end
  if not v:contains(",explosion,") then
    f = f .. "- a TNT explodir  [explosion]\n"
  end
  if not v:contains(",feed,") then
    f = f .. "- dar trigo a uma vaca  [feed]\n"
  end
  if not v:contains(",breed,") then
    f = f .. "- cruzar duas vacas  [breed]\n"
  end
  if not v:contains(",shear,") then
    f = f .. "- tosquiar uma ovelha  [shear]\n"
  end
  if not v:contains(",item_frame,") then
    f = f .. "- pôr um item numa moldura  [item_frame]\n"
  end
  if not v:contains(",flower_pot,") then
    f = f .. "- plantar num vaso  [flower_pot]\n"
  end
  if not v:contains(",armor_stand,") then
    f = f .. "- vestir um suporte de armadura  [armor_stand]\n"
  end
  if not v:contains(",gamemode,") then
    f = f .. "- trocar para sobrevivência  [gamemode]\n"
  end
  if not v:contains(",consume,") then
    f = f .. "- comer algo (sobrevivência)  [consume]\n"
  end
  if not v:contains(",hurt,") then
    f = f .. "- tomar dano (sobrevivência)  [hurt]\n"
  end
  if not v:contains(",fall,") then
    f = f .. "- cair de alguns blocos  [fall]\n"
  end
  if not v:contains(",death,") then
    f = f .. "- morrer  [death]\n"
  end
  if not v:contains(",respawn,") then
    f = f .. "- renascer  [respawn]\n"
  end
  if not v:contains(",teleport,") then
    f = f .. "- usar /tp  [teleport]\n"
  end
  if not v:contains(",walk_start,") then
    f = f .. "- andar  [walk_start]\n"
  end
  if not v:contains(",walk_stop,") then
    f = f .. "- ficar parado  [walk_stop]\n"
  end
  if not v:contains(",leave_ground,") then
    f = f .. "- sair do chão  [leave_ground]\n"
  end
  if not v:contains(",look_up,") then
    f = f .. "- olhar para cima  [look_up]\n"
  end
  if not v:contains(",look_down,") then
    f = f .. "- olhar para o chão  [look_down]\n"
  end
  if not v:contains(",look_mob,") then
    f = f .. "- olhar para um mob  [look_mob]\n"
  end
  if not v:contains(",facing_change,") then
    f = f .. "- virar para outro lado  [facing_change]\n"
  end
  if not v:contains(",held_change,") then
    f = f .. "- segurar outro item  [held_change]\n"
  end
  if not v:contains(",helmet_change,") then
    f = f .. "- trocar o capacete  [helmet_change]\n"
  end
  if not v:contains(",ground_change,") then
    f = f .. "- pisar em outro bloco  [ground_change]\n"
  end
  if not v:contains(",submerge,") then
    f = f .. "- afundar a cabeça na água  [submerge]\n"
  end
  if not v:contains(",surface,") then
    f = f .. "- tirar a cabeça da água  [surface]\n"
  end
  if not v:contains(",go_inside,") then
    f = f .. "- entrar embaixo de um teto  [go_inside]\n"
  end
  if not v:contains(",go_outside,") then
    f = f .. "- sair para o céu aberto  [go_outside]\n"
  end
  if not v:contains(",midnight,") then
    f = f .. "- /time set 17990 e esperar  [midnight]\n"
  end
  if not v:contains(",sunset,") then
    f = f .. "- /time set 11990 e esperar  [sunset]\n"
  end
  if not v:contains(",rain_start,") then
    f = f .. "- /weather rain  [rain_start]\n"
  end
  if not v:contains(",rain_stop,") then
    f = f .. "- /weather clear  [rain_stop]\n"
  end
  if not v:contains(",effects_start,") then
    f = f .. "- /effect em você, sem ter outro  [effects_start]\n"
  end
  if not v:contains(",enter_web,") then
    f = f .. "- entrar numa teia  [enter_web]\n"
  end
  if not v:contains(",step_slime,") then
    f = f .. "- pisar num bloco de slime  [step_slime]\n"
  end
  if not v:contains(",animal_near,") then
    f = f .. "- chegar perto de uma vaca  [animal_near]\n"
  end
  if not v:contains(",ride_boat,") then
    f = f .. "- entrar num barco (de novo)  [ride_boat]\n"
  end
  if not v:contains(",break_log,") then
    f = f .. "- quebrar um tronco  [break_log]\n"
  end
  if not v:contains(",break_glass,") then
    f = f .. "- quebrar um vidro  [break_glass]\n"
  end
  if not v:contains(",block_on,") then
    f = f .. "- ligar uma alavanca  [block_on]\n"
  end
  if not v:contains(",block_off,") then
    f = f .. "- desligar a alavanca  [block_off]\n"
  end
  if not v:contains(",chest_open,") then
    f = f .. "- abrir um baú (de novo)  [chest_open]\n"
  end
  if not v:contains(",jukebox_play,") then
    f = f .. "- pôr um disco na jukebox  [jukebox_play]\n"
  end
  if not v:contains(",mob_death,") then
    f = f .. "- um mob morrer  [mob_death]\n"
  end
  if not v:contains(",mob_hurt,") then
    f = f .. "- ferir um mob (de novo)  [mob_hurt]\n"
  end
  if not v:contains(",egg_spawn,") then
    f = f .. "- usar um ovo gerador  [egg_spawn]\n"
  end
  if not v:contains(",splash,") then
    f = f .. "- um item cair na água  [splash]\n"
  end
  if not v:contains(",item_drop,") then
    f = f .. "- jogar um item (de novo)  [item_drop]\n"
  end
  if not v:contains(",fluid_block,") then
    f = f .. "- juntar água e lava  [fluid_block]\n"
  end
  if not v:contains(",piston_extend,") then
    f = f .. "- ligar um pistão  [piston_extend]\n"
  end
  if not v:contains(",tune_note,") then
    f = f .. "- afinar um bloco musical  [tune_note]\n"
  end
  if not v:contains(",fall_damage,") then
    f = f .. "- se machucar ao cair (sobrevivência)  [fall_damage]\n"
  end
  if not v:contains(",health_change,") then
    f = f .. "- perder vida (sobrevivência)  [health_change]\n"
  end
  if not v:contains(",door_open,") then
    f = f .. "- abrir uma porta  [door_open]\n"
  end
  if not v:contains(",door_close,") then
    f = f .. "- fechar a porta  [door_close]\n"
  end
  if not v:contains(",trapdoor_open,") then
    f = f .. "- abrir um alçapão  [trapdoor_open]\n"
  end
  if not v:contains(",gate_open,") then
    f = f .. "- abrir um portão de cerca  [gate_open]\n"
  end
  if not v:contains(",lamp_on,") then
    f = f .. "- acender uma lâmpada de redstone  [lamp_on]\n"
  end
  if not v:contains(",lamp_off,") then
    f = f .. "- apagar a lâmpada  [lamp_off]\n"
  end
  if not v:contains(",campfire_out,") then
    f = f .. "- apagar uma fogueira com a pá  [campfire_out]\n"
  end
  if not v:contains(",campfire_lit,") then
    f = f .. "- acender a fogueira de novo  [campfire_lit]\n"
  end
  if not v:contains(",candle_lit,") then
    f = f .. "- acender uma vela  [candle_lit]\n"
  end
  if not v:contains(",dispenser_on,") then
    f = f .. "- dar sinal a um ejetor  [dispenser_on]\n"
  end
  if not v:contains(",waterlogged,") then
    f = f .. "- jogar água numa escada  [waterlogged]\n"
  end
  if not v:contains(",tripwire,") then
    f = f .. "- passar no fio de uma armadilha  [tripwire]\n"
  end
  if not v:contains(",anvil_land,") then
    f = f .. "- derrubar uma bigorna  [anvil_land]\n"
  end
  if not v:contains(",lava_fizz,") then
    f = f .. "- jogar água na lava  [lava_fizz]\n"
  end
  if not v:contains(",wax_on,") then
    f = f .. "- passar favo de mel no cobre  [wax_on]\n"
  end
  if not v:contains(",wax_off,") then
    f = f .. "- tirar a cera com o machado  [wax_off]\n"
  end
  if not v:contains(",sleep_count,") then
    f = f .. "- deitar (de novo)  [sleep_count]\n"
  end
  if not v:contains(",save_start,") then
    f = f .. "- esperar o jogo salvar  [save_start]\n"
  end
  if not v:contains(",fish_catch,") then
    f = f .. "- pescar algo  [fish_catch]\n"
  end
  if not v:contains(",kill_animal,") then
    f = f .. "- matar um animal  [kill_animal]\n"
  end
  if not v:contains(",kill_monster,") then
    f = f .. "- matar um monstro  [kill_monster]\n"
  end
  if not v:contains(",drink_milk,") then
    f = f .. "- beber leite  [drink_milk]\n"
  end
  if not v:contains(",drink_potion,") then
    f = f .. "- beber uma poção  [drink_potion]\n"
  end
  if not v:contains(",break_crop,") then
    f = f .. "- quebrar uma plantação  [break_crop]\n"
  end
  if not v:contains(",break_stone,") then
    f = f .. "- quebrar pedra  [break_stone]\n"
  end
  if not v:contains(",place_torch,") then
    f = f .. "- pôr uma tocha  [place_torch]\n"
  end
  if not v:contains(",place_bed,") then
    f = f .. "- pôr uma cama  [place_bed]\n"
  end
  if not v:contains(",place_chest,") then
    f = f .. "- pôr um baú  [place_chest]\n"
  end
  if not v:contains(",ride_pig,") then
    f = f .. "- montar num porco com sela  [ride_pig]\n"
  end
  if not v:contains(",poison_start,") then
    f = f .. "- /effect give @s poison  [poison_start]\n"
  end
  if not v:contains(",levitation_start,") then
    f = f .. "- /effect give @s levitation  [levitation_start]\n"
  end
  if not v:contains(",step_grass,") then
    f = f .. "- pisar na grama  [step_grass]\n"
  end
  if not v:contains(",step_sand,") then
    f = f .. "- pisar na areia  [step_sand]\n"
  end
  if not v:contains(",hold_weapon,") then
    f = f .. "- segurar uma espada  [hold_weapon]\n"
  end
  if not v:contains(",hold_light,") then
    f = f .. "- segurar uma tocha  [hold_light]\n"
  end
  if not v:contains(",creeper_near,") then
    f = f .. "- chegar perto de um creeper  [creeper_near]\n"
  end
  if not v:contains(",villager_near,") then
    f = f .. "- chegar perto de um aldeão  [villager_near]\n"
  end
  if not v:contains(",idle_start,") then
    f = f .. "- ficar 30 segundos parado  [idle_start]\n"
  end
  if not v:contains(",idle_stop,") then
    f = f .. "- andar depois de 30 segundos parado  [idle_stop]\n"
  end
  if not v:contains(",chat_message,") then
    f = f .. "- escrever no chat (de novo)  [chat_message]\n"
  end
  if not v:contains(",crop_ripe,") then
    f = f .. "- farinha de osso no trigo até crescer tudo  [crop_ripe]\n"
  end
  if not v:contains(",rail_on,") then
    f = f .. "- dar energia a um trilho elétrico  [rail_on]\n"
  end
  if not v:contains(",ore_glow,") then
    f = f .. "- bater num minério de redstone  [ore_glow]\n"
  end
  if not v:contains(",bed_occupied,") then
    f = f .. "- deitar (de novo)  [bed_occupied]\n"
  end
  if not v:contains(",grindstone_use,") then
    f = f .. "- usar o rebolo  [grindstone_use]\n"
  end
  if not v:contains(",step_farmland,") then
    f = f .. "- pisar em terra arada  [step_farmland]\n"
  end
  if not v:contains(",night_vision_start,") then
    f = f .. "- /effect give @s night_vision  [night_vision_start]\n"
  end
  return f
end

function run(j, g)
  if j == nil then
    return
  end
  if g == "?" then
    j:tell("Gatilhos: " .. j.vars.quantos .. " de 150. Faltam:\n" .. faltam(j.vars.vistos))
  elseif not j.vars.vistos:contains("," .. g .. ",") then
    j.vars.vistos = j.vars.vistos .. g .. ","
    j.vars.quantos = j.vars.quantos + 1
    j:action_bar("Gatilho OK: " .. g .. " (" .. j.vars.quantos .. " de 150)")
  end
end
