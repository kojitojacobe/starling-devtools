"""Monta o sn_teste (starmod que confere o StarlingNative dentro do jogo).

Uso, na pasta do StarlingNative:  python3 testes/jogo/gerar.py [pasta de saída]
Escreve um script por gatilho de GATILHOS (só assim dá para saber qual disparou), a função que
marca a lista, e empacota sn_teste.star e sn_teste.smod.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FUNC = AQUI / "sn_teste/behavior/func"
SCRIPTS = AQUI / "sn_teste/behavior/scripts/func"

# Só o que dá para fazer sozinho e depressa num mundo criativo: gatilho -> o que fazer.
GATILHOS = {
    "jump": "pular", "sneak": "agachar", "unsneak": "levantar", "sprint": "correr", "sprint_stop": "parar de correr",
    "fly": "voar no criativo", "fly_stop": "parar de voar", "land": "voltar ao chão",
    "enter_water": "entrar na água", "leave_water": "sair da água", "swim": "nadar (correr debaixo d'água)",
    "climb": "subir uma escada de mão", "hotbar": "trocar de espaço na barra", "swing": "bater no ar",
    "hit_block": "bater num bloco", "break_block": "quebrar um bloco", "place_block": "colocar um bloco",
    "attack": "bater num mob", "deal_damage": "ferir um mob", "kill": "matar um mob",
    "interact_entity": "clicar num mob", "toss": "jogar um item fora", "pickup_item": "pegar um item do chão",
    "open_container": "abrir um baú", "close_container": "fechar o baú", "craft": "fabricar algo",
    "creative_item": "pegar um item no menu do criativo", "chat": "escrever no chat", "run_command": "usar um comando",
    "equip": "vestir uma armadura", "effect_add": "receber um efeito (/effect)", "shoot": "atirar com o arco",
    "bow_draw": "puxar o arco", "projectile_hit": "acertar algo com a flecha", "egg": "jogar um ovo",
    "ender_pearl": "usar uma pérola do End", "bucket_fill": "encher um balde", "bonemeal": "usar farinha de osso",
    "mount": "entrar num barco", "dismount": "sair do barco", "vehicle_create": "colocar um barco",
    "ring_bell": "tocar um sino", "play_note": "tocar um bloco musical", "open_sign": "colocar uma placa",
    "sign_edit": "escrever na placa", "bed_enter": "clicar numa cama à noite", "sleep": "deitar", "wake": "levantar da cama",
    "ignite_block": "acender fogo com isqueiro", "tnt": "acender TNT", "explosion": "a TNT explodir",
    "feed": "dar trigo a uma vaca", "breed": "cruzar duas vacas", "shear": "tosquiar uma ovelha",
    "item_frame": "pôr um item numa moldura", "flower_pot": "plantar num vaso", "armor_stand": "vestir um suporte de armadura",
    "gamemode": "trocar para sobrevivência", "consume": "comer algo (sobrevivência)", "hurt": "tomar dano (sobrevivência)",
    "fall": "cair de alguns blocos", "death": "morrer", "respawn": "renascer", "teleport": "usar /tp",
}

FUNCAO = """# Lista de gatilhos já vistos. /sn_lista mostra os que faltam.
[func]
script = "scripts/func/{script}.lua"
"""


def gerar() -> None:
    for pasta in (FUNC, SCRIPTS):
        for velho in pasta.glob("g_*"):
            velho.unlink()
    for g in GATILHOS:
        (FUNC / f"g_{g}.toml").write_text(
            f'[func]\nscript = "scripts/func/g_{g}.lua"\n\n[[trigger]]\ntype = "{g}"\n', encoding="utf-8")
        (SCRIPTS / f"g_{g}.lua").write_text(
            f'function run(jogador)\n  call("lista", jogador, "{g}")\nend\n', encoding="utf-8")
    (FUNC / "lista.toml").write_text(
        FUNCAO.format(script="lista") + '\n[[trigger]]\ntype = "command"\ncommand = "sn_marcar"\n'
        'args = [{ name = "gatilho", type = "word" }]\n', encoding="utf-8")
    (FUNC / "ver_lista.toml").write_text(
        '[func]\nscript = "scripts/func/ver_lista.lua"\n\n[[trigger]]\ntype = "command"\ncommand = "sn_lista"\n',
        encoding="utf-8")
    (SCRIPTS / "ver_lista.lua").write_text(
        'function run(jogador)\n  call("lista", jogador, "?")\nend\n', encoding="utf-8")
    faltam = "\n".join(
        f'  if not v:contains(",{g},") then\n    f = f .. "- {o}  [{g}]\\n"\n  end' for g, o in GATILHOS.items())
    (SCRIPTS / "lista.lua").write_text(f"""-- Gerado por testes/jogo/gerar.py
vars = {{ vistos = ",", quantos = 0 }}

local function faltam(v)
  local f = ""
{faltam}
  return f
end

function run(j, g)
  if j == nil then
    return
  end
  if g == "?" then
    j:tell("Gatilhos: " .. j.vars.quantos .. " de {len(GATILHOS)}. Faltam:\\n" .. faltam(j.vars.vistos))
  elseif not j.vars.vistos:contains("," .. g .. ",") then
    j.vars.vistos = j.vars.vistos .. g .. ","
    j.vars.quantos = j.vars.quantos + 1
    j:action_bar("Gatilho OK: " .. g .. " (" .. j.vars.quantos .. " de {len(GATILHOS)})")
  end
end
""", encoding="utf-8")


if __name__ == "__main__":
    gerar()
    saida = sys.argv[1] if len(sys.argv) > 1 else str(AQUI)
    sys.exit(subprocess.run([sys.executable, str(AQUI.parents[1] / "ferramentas/empacotar_starmod.py"),
                             str(AQUI / "sn_teste"), "--saida", saida]).returncode)
