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
  return f
end

function run(j, g)
  if j == nil then
    return
  end
  if g == "?" then
    j:tell("Gatilhos: " .. j.vars.quantos .. " de 64. Faltam:\n" .. faltam(j.vars.vistos))
  elseif not j.vars.vistos:contains("," .. g .. ",") then
    j.vars.vistos = j.vars.vistos .. g .. ","
    j.vars.quantos = j.vars.quantos + 1
    j:action_bar("Gatilho OK: " .. g .. " (" .. j.vars.quantos .. " de 64)")
  end
end
