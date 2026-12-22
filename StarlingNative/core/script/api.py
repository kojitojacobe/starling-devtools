"""A API que os scripts enxergam: tipos, eventos, métodos de entidade e funções globais.

Cada método vira uma chamada a `core/script/runtime.rs` (copiado para o mod como `src/sm_rt.rs`).
Para acrescentar um método: escreva a função no runtime.rs, acrescente a linha em METHODS e
documente em README.md (seção "Scripts Lua").
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

# ---------------------------------------------------------------- tipos
NUM, BOOL, STR, ENT, VEC, LIST, ID, FONTE, SELF, NIL, UNIT, NAMESPACE = (
    "número", "booleano", "texto", "entidade", "vec", "lista", "id", "fonte", "self", "nil", "nada", "módulo",
)

RUST_TYPE = {
    NUM: "f64", BOOL: "bool", STR: "String", ENT: "rt::Ent", VEC: "rt::V3",
    LIST: "Vec<EntityRef>", ID: "Option<u32>",
}

RUST_DEFAULT = {
    NUM: "0.0_f64", BOOL: "false", STR: "String::new()", ENT: "None", VEC: "[0.0_f64; 3]",
    LIST: "Vec::new()", ID: "None",
}

# Tipos que podem ser guardados em `vars` (entidade é guardada pelo id).
VAR_TYPES = {NUM, BOOL, STR, ENT, VEC}

# ---------------------------------------------------------------- eventos


@dataclass(frozen=True)
class Event:
    params: tuple  # tipos, na ordem; o 1º é sempre SELF
    full: bool  # True: tem ServerHost (pode ler e mudar o mundo)
    returns: str | None  # tipo do valor que o script pode devolver
    doc: str
    names: tuple = ()  # nomes dos parâmetros, como a documentação mostra (mesma ordem de params)


EVENTS = {
    "on_spawn": Event((SELF,), True, None, "quando o mob nasce (não ao recarregar o mundo)", names=("mob",)),
    "on_tick": Event((SELF,), True, None, "a cada tick (20 por segundo); é onde a IA roda", names=("mob",)),
    "on_death": Event((SELF, FONTE), True, None, "quando o mob morre", names=("mob", "fonte")),
    "on_hurt": Event((SELF, NUM, FONTE), False, NUM, "antes de o mob tomar dano; devolva o novo dano", names=("mob", "dano", "fonte")),
    "on_attack": Event((SELF, ID, NUM, STR), False, NUM,
                       "antes de o mob ferir alguém; devolva o novo dano", names=("mob", "alvo", "dano", "tipo")),
    "on_load": Event((SELF,), True, None, "quando o mob volta ao carregar o mundo ou o chunk", names=("mob",)),
    "on_kill": Event((SELF, ID, STR), True, None, "quando o mob mata alguém (vítima, tipo da vítima)", names=("mob", "vitima", "tipo")),
    "on_lightning": Event((SELF,), True, None, "quando um raio atinge o mob", names=("mob",)),
    "on_interact": Event((SELF, STR, ENT), True, BOOL,
                         "clique direito no mob (item na mão de quem clicou, quem clicou); devolva true para "
                         "consumir o clique", names=("mob", "item", "jogador")),
    "on_heal": Event((SELF, NUM), False, NUM, "antes de o mob se curar; devolva a nova cura (0 cancela)", names=("mob", "quanto")),
    "on_fall": Event((SELF, NUM), False, NUM,
                     "quando o mob cai no chão (distância da queda); devolva a nova distância (0 = sem dano)", names=("mob", "distancia")),
    "on_target": Event((SELF, ID), False, BOOL,
                       "quando o mob escolhe um alvo novo; devolva false para recusar", names=("mob", "alvo")),
    # 1.1.0: eventos novos de mob
    "on_mount": Event((SELF, ENT, BOOL), True, BOOL,
                      "o mob sobe (montando = true) ou desce (false) de um veículo ou montaria; devolva false para "
                      "impedir", names=("mob", "veiculo", "montando")),
    "on_ridden": Event((SELF, ENT, BOOL), True, BOOL,
                       "alguém sobe (montando = true) ou desce (false) do mob; devolva false para impedir",
                       names=("mob", "passageiro", "montando")),
    "on_tame": Event((SELF, ENT), True, BOOL,
                     "um jogador acertou a tentativa de domar o mob; devolva false para ela falhar",
                     names=("mob", "jogador")),
    "on_breed": Event((SELF, ENT, ENT), True, None,
                      "o mob cruzou com outro (parceiro, filhote; o filhote pode ser nil)",
                      names=("mob", "parceiro", "filhote")),
    "on_projectile": Event((SELF, ENT, STR), True, BOOL,
                           "um projétil vai acertar o mob (o projétil, o tipo dele); devolva false para ele "
                           "atravessar sem efeito", names=("mob", "projetil", "tipo")),
    "on_equip": Event((SELF, STR, STR), True, None,
                      "um encaixe do equipamento do mob mudou (encaixe: main, off, head, chest, legs, feet, body "
                      "ou saddle; o item novo, minecraft:air se ficou vazio)", names=("mob", "encaixe", "item")),
    "on_xp_drop": Event((SELF, NUM), True, NUM,
                        "o mob morreu e vai soltar experiência; devolva a nova quantidade (0 = nenhuma)",
                        names=("mob", "quantidade")),
    "on_teleport": Event((SELF, VEC, VEC), True, None,
                         "o mob foi teleportado (de onde, para onde)", names=("mob", "de", "para")),
    "on_knockback": Event((SELF, NUM), False, NUM,
                          "o mob vai ser empurrado por um golpe (força); devolva a nova força (0 = sem empurrão)",
                          names=("mob", "forca")),
    "on_totem": Event((SELF,), False, BOOL,
                      "um Totem da Imortalidade vai salvar o mob; devolva false para o totem não agir",
                      names=("mob",)),
    "on_drown": Event((SELF, NUM), False, NUM,
                      "o mob vai tomar dano por afogamento (dano); devolva o novo dano (0 = não se afoga neste tick)",
                      names=("mob", "dano")),
}

# Scripts de item (`behavior/scripts/items/<item>.lua`): o 1º parâmetro é o jogador que usa o item.
ITEM_EVENTS = {
    "on_use": Event((SELF,), True, BOOL, "clique direito com o item na mão; devolva true para consumir o clique", names=("jogador",)),
    "on_use_block": Event((SELF, VEC, STR), True, BOOL,
                          "clique direito num bloco com o item (centro do bloco, id do bloco); true consome", names=("jogador", "ponto", "bloco")),
    "on_hit": Event((SELF, ENT), True, BOOL, "o jogador bate numa entidade com o item; devolva false para cancelar", names=("jogador", "alvo")),
    "on_break": Event((SELF, VEC, STR), True, BOOL,
                      "o jogador quebra um bloco com o item (centro do bloco, id); devolva false para impedir", names=("jogador", "ponto", "bloco")),
    "on_hold": Event((SELF,), True, None, "a cada tick com o item na mão principal", names=("jogador",)),
    "on_consume": Event((SELF,), True, None, "terminou de usar o item (comer, beber)", names=("jogador",)),
    # 1.1.0: eventos novos de item
    "on_use_start": Event((SELF,), True, BOOL,
                          "começou a usar o item segurando o botão (comer, beber, puxar o arco, escudo); devolva "
                          "false para impedir", names=("jogador",)),
    "on_using": Event((SELF, NUM), True, None,
                      "a cada tick enquanto segura o uso (ticks que faltam para terminar)", names=("jogador", "faltam")),
    "on_release": Event((SELF, NUM), True, BOOL,
                        "soltou o uso antes do fim, como ao atirar com o arco (ticks que faltavam); devolva false "
                        "para o item não agir (o arco não atira)", names=("jogador", "faltavam")),
    "on_toss": Event((SELF,), True, BOOL, "jogou o item no chão (tecla Q); devolva false para impedir",
                     names=("jogador",)),
    "on_pickup": Event((SELF, NUM), True, None, "pegou o item do chão (quantidade)", names=("jogador", "quantidade")),
    "on_craft": Event((SELF, NUM), True, None, "fabricou o item numa bancada (quantidade)",
                      names=("jogador", "quantidade")),
    "on_smelt": Event((SELF, NUM), True, None, "tirou o item pronto de uma fornalha (quantidade)",
                      names=("jogador", "quantidade")),
    "on_broken": Event((SELF,), True, None, "o item quebrou de tanto uso (ferramenta, arma, armadura)",
                       names=("jogador",)),
    "on_select": Event((SELF, NUM), True, None, "passou a segurar o item ao trocar de espaço na barra (espaço, 1 a 9)",
                       names=("jogador", "espaco")),
    "on_critical": Event((SELF, STR, NUM), True, NUM,
                         "acertou um golpe crítico com o item (tipo do alvo, multiplicador do dano, 1.5 no normal); "
                         "devolva o novo multiplicador", names=("jogador", "tipo", "multiplicador")),
    "on_screenshot": Event((SELF,), True, None,
                           "F2 com o item na mão principal: a captura não vira PNG; dentro deste evento "
                           ":take_photo() e :take_photo_into() usam a imagem da tela em vez dos raios",
                           names=("jogador",)),
}


# Scripts de bloco (`behavior/scripts/blocks/<bloco>.lua`): o 1º parâmetro é o jogador; `ponto` é o
# centro do bloco.
BLOCK_EVENTS = {
    "on_use": Event((SELF, VEC), True, BOOL, "clique direito no bloco; devolva true para consumir o clique "
                    "(o item da mão não é usado)", names=("jogador", "ponto")),
    "on_break": Event((SELF, VEC), True, BOOL, "o jogador quebra o bloco; devolva false para impedir",
                      names=("jogador", "ponto")),
    "on_place": Event((SELF, VEC), True, BOOL, "o jogador coloca o bloco; devolva false para impedir",
                      names=("jogador", "ponto")),
}


# Scripts de efeito (`behavior/scripts/effects/<efeito>.lua`): o 1º parâmetro é quem tem o efeito.
EFFECT_EVENTS = {
    "on_added": Event((SELF, NUM), True, None, "o efeito começou na entidade (nível: 1 = I)", names=("alvo", "nivel")),
    "on_tick": Event((SELF, NUM), True, None, "a cada tick enquanto a entidade tem o efeito (nível)", names=("alvo", "nivel")),
    "on_removed": Event((SELF,), True, None, "o efeito acabou ou foi tirado", names=("alvo",)),
}


def func_events(arg_types: tuple) -> dict:
    """Scripts de função (`behavior/func/`): um evento só, `run(jogador, argumentos do comando...)`."""
    return {"run": Event((SELF, *arg_types), True, None,
                         "quando a função é executada (um dos gatilhos do TOML ou call())",
                         names=("jogador", *(f"arg{i + 1}" for i in range(len(arg_types)))))}


# ---------------------------------------------------------------- métodos de entidade

# Tipos de argumento extras (além dos tipos de valor):
PT = "ponto"  # entidade ou vec
PARTICLE = "id de partícula (texto literal)"
EFFECT = "id de efeito (texto literal)"
LITERAL = "texto literal"
SCREEN = "nome de tela (texto literal)"  # uma tela de behavior/screens/
UI = "nome de interface (texto literal)"  # uma interface de behavior/interface/
UI_NUM = "chave de número do [data] (texto literal)"
UI_TXT = "chave de texto do [data] (texto literal)"
GUI_TEXTURE = "PNG de assets/textures/gui/ (texto literal)"
COLOR = "cor \"#RRGGBB\" (texto literal)"
ANIM = "nome de gatilho de animação (texto literal)"  # um [triggers] de behavior/controls/
HAND = "mão: \"main\" ou \"off\" (texto literal)"
SHADER = "nome de filtro de tela (texto literal)"  # um assets/shaders/<nome>.fsh, ou minecraft:<efeito>


@dataclass(frozen=True)
class Arg:
    name: str
    kind: str
    default: str | None = None  # código Rust quando o argumento é omitido


@dataclass(frozen=True)
class Method:
    args: tuple
    returns: str
    rust: str  # {h} = host, {s} = a entidade, {0}.. = argumentos
    write: bool = False  # True: muda o mundo
    doc: str = ""
    cliente: bool = False  # manda algo para a tela/cliente do jogador (o script continua no servidor)
    so_jogador: bool = False  # não faz nada (ou devolve o neutro) se a entidade não é jogador
    exemplo: str = ""  # exemplo de uso para o site; vazio = montado a partir dos tipos


def _m(args, returns, rust, write=False, doc="", *, cliente=False, so_jogador=False, exemplo=""):
    return Method(tuple(args), returns, rust, write, doc, cliente, so_jogador, exemplo)


# Script de interface (behavior/interface/, [interface] script): roda no jogo do jogador, só desenha.
UI_SCREEN, UI_DATA, UI_PLAYER = "screen", "ui_data", "ui_player"
INTERFACE_EVENTS = {
    "on_draw": Event((UI_SCREEN, UI_DATA, UI_PLAYER), False, None,
                     "a cada quadro, no jogo do jogador: desenha na tela (o [data] da interface e o próprio jogador)",
                     names=("screen", "data", "player")),
}
# screen:metodo(...) do on_draw: (argumentos, tipo devolvido, Rust com {s} = a tela, doc).
SCREEN_METHODS = {
    "text": ((Arg("texto", STR), Arg("x", NUM), Arg("y", NUM), Arg("cor", COLOR, "0xFFFFFF_u32")), UNIT,
             "{s}.text(&{0}, {1}, {2}, {3})", "escreve um texto (com sombra)"),
    "rect": ((Arg("x", NUM), Arg("y", NUM), Arg("largura", NUM), Arg("altura", NUM), Arg("cor", COLOR)), UNIT,
             "{s}.rect({0}, {1}, {2}, {3}, {4})", "um retângulo cheio"),
    "bar": ((Arg("x", NUM), Arg("y", NUM), Arg("largura", NUM), Arg("altura", NUM), Arg("valor", NUM),
             Arg("cor", COLOR), Arg("fundo", COLOR, "0x80000000_u32")), UNIT,
            "{s}.bar({0}, {1}, {2}, {3}, {4}, {5}, {6})", "uma barra cheia de 0 a 1 (valor)"),
    "item": ((Arg("item", STR), Arg("x", NUM), Arg("y", NUM), Arg("tamanho", NUM, "16.0_f64")), UNIT,
             "{s}.item(&{0}, {1}, {2}, {3})", "o ícone de um item (\"minecraft:diamond\")"),
    "image": ((Arg("textura", GUI_TEXTURE), Arg("x", NUM), Arg("y", NUM), Arg("largura", NUM), Arg("altura", NUM)),
              UNIT, "{s}.image({0}, {1}, {2}, {3}, {4})", "uma imagem de assets/textures/gui/"),
    "width": ((), NUM, "{s}.width()", "a largura da tela"),
    "height": ((), NUM, "{s}.height()", "a altura da tela"),
    "text_width": ((Arg("texto", STR),), NUM, "{s}.text_width(&{0})", "a largura de um texto na tela"),
}
# player.campo do on_draw (o próprio jogador, lido no jogo dele).
UI_PLAYER_FIELDS = ("health", "max_health", "absorption", "food", "saturation", "xp_level", "xp_progress", "air",
                    "max_air")

# Argumentos LITERAL que só aceitam alguns valores: (método, argumento) -> valores.
LITERAL_CHOICES = {
    ("edit_photo", "efeito"): ("aged", "black_and_white"),
    ("set_weather", "tempo"): ("clear", "rain", "thunder"),
    ("show_boss_bar", "cor"): ("pink", "blue", "red", "green", "yellow", "purple", "white"),
    ("show_boss_bar", "estilo"): ("progress", "notched_6", "notched_10", "notched_12", "notched_20"),
    ("set_gamemode", "modo"): ("survival", "creative", "adventure", "spectator"),
    ("equipment", "encaixe"): ("head", "chest", "legs", "feet", "main", "off"),
    ("set_equipment", "encaixe"): ("head", "chest", "legs", "feet", "main", "off"),
}

READ = "&*h"
METHODS: dict[str, Method] = {
    # leitura
    "pos": _m([], VEC, "rt::pos(&*h, {s})", doc="posição (pés)"),
    "eye_pos": _m([], VEC, "rt::eye_pos(&*h, {s})", doc="posição dos olhos"),
    "velocity": _m([], VEC, "rt::velocity(&*h, {s})", doc="velocidade em blocos/tick"),
    "distance": _m([Arg("ponto", PT)], NUM, "rt::distance(&*h, {s}, {0})", doc="distância até uma entidade ou vec"),
    "health": _m([], NUM, "rt::health(&*h, {s})", doc="vida atual"),
    "max_health": _m([], NUM, "rt::max_health(&*h, {s})", doc="vida máxima"),
    "is_alive": _m([], BOOL, "rt::is_alive(&*h, {s})", doc="está vivo (false se morreu ou sumiu)"),
    "type": _m([], STR, "rt::type_of(&*h, {s})", doc='id do tipo, ex.: "minecraft:bee"'),
    "is_player": _m([], BOOL, "rt::is_player(&*h, {s})", doc="é um jogador"),
    "on_ground": _m([], BOOL, "rt::on_ground(&*h, {s})", doc="está pisando no chão"),
    "in_water": _m([], BOOL, "rt::in_water(&*h, {s})", doc="está dentro da água"),
    "in_lava": _m([], BOOL, "rt::in_lava(&*h, {s})", doc="está dentro da lava"),
    "on_fire": _m([], BOOL, "rt::on_fire(&*h, {s})", doc="está pegando fogo"),
    "has_tag": _m([Arg("tag", STR)], BOOL, "rt::has_tag(&*h, {s}, &{0})", doc="tag de comando (/tag)"),
    "can_see": _m([Arg("outra", ENT)], BOOL, "rt::can_see(&*h, {s}, {0})", doc="linha de visão livre"),
    "target": _m([], ENT, "rt::target(&*h, {s})", doc="o alvo atual do mob (ou nil)"),
    "time_of_day": _m([], NUM, "rt::time_of_day(&*h, {s})", doc="0 a 24000"),
    "is_day": _m([], BOOL, "rt::is_day(&*h, {s})", doc="é dia no mundo da entidade"),
    "is_night": _m([], BOOL, "!rt::is_day(&*h, {s})", doc="é noite no mundo da entidade"),
    "nearest": _m([Arg("tipo", STR), Arg("raio", NUM, "16.0_f64")], ENT, "rt::nearest(&*h, {s}, &{0}, {1})",
                  doc='o mais perto do tipo ("*" = qualquer ser vivo, "player" = jogador), ou nil'),
    "nearby": _m([Arg("tipo", STR), Arg("raio", NUM, "16.0_f64")], LIST, "rt::nearby(&*h, {s}, &{0}, {1})",
                 doc="todos do tipo no raio, do mais perto ao mais longe"),
    "block_at": _m([Arg("ponto", PT)], STR, "rt::block_at(&*h, {s}, {0})",
                   doc='id do bloco no ponto, ex.: "minecraft:stone"'),
    "is_raining": _m([], BOOL, "rt::is_raining(&*h, {s})", doc="chove onde a entidade está"),
    "is_thundering": _m([], BOOL, "rt::is_thundering(&*h, {s})", doc="tempestade com raios no mundo"),
    "biome": _m([], STR, "rt::biome(&*h, {s})", doc='bioma onde a entidade está, ex.: "minecraft:plains"'),
    "dimension": _m([], STR, "rt::dimension(&*h, {s})", doc='ex.: "minecraft:overworld"'),
    "attribute": _m([Arg("atributo", STR)], NUM, "rt::attribute(&*h, {s}, &{0})",
                    doc='valor final do atributo, ex.: "minecraft:movement_speed"'),
    "offhand_item": _m([], STR, "rt::offhand_item(&*h, {s})", doc='item na mão secundária ("minecraft:air" se vazia)'),
    "count_item": _m([Arg("item", STR)], NUM, "rt::count_item(&*h, {s}, &{0})",
                     doc="quantos desse item o jogador tem no inventário"),
    "item_data": _m([Arg("mao", HAND), Arg("chave", STR)], STR, "rt::item_data(&*h, {s}, &{0}, &{1})",
                    doc='texto guardado no item da mão ("main" ou "off"); "" se não tem'),
    "item_number": _m([Arg("mao", HAND), Arg("chave", STR)], NUM, "rt::item_number(&*h, {s}, &{0}, &{1})",
                      doc='número guardado no item da mão ("main" ou "off"); 0 se não tem'),
    "photo_count": _m([Arg("mao", HAND)], NUM, "crate::sm_foto::photo_count(&*h, {s}, &{0})",
                      doc='quantas fotos (poses) o item da mão guarda ("main" ou "off")'),
    "photo_list_count": _m([Arg("mao", HAND)], NUM, "crate::sm_foto::photo_list_count(&*h, {s}, &{0})",
                           doc="quantas fotos a lista do item da mão guarda (álbum, pilha)"),
    "photo_generation": _m([Arg("mao", HAND)], NUM, "crate::sm_foto::photo_generation(&*h, {s}, &{0})",
                           doc="geração da foto da mão: 0 original, 1 cópia, 2 cópia de cópia; -1 se não é foto"),
    "item_cooldown": _m([Arg("item", STR)], BOOL, "rt::item_cooldown(&*h, {s}, &{0})",
                        doc="o jogador está no cooldown desse item"),
    "held_item": _m([], STR, "rt::held_item(&*h, {s})", doc='item na mão principal ("minecraft:air" se vazia)'),
    "look_dir": _m([], VEC, "rt::look_dir(&*h, {s})", doc="para onde olha (vetor de comprimento 1)"),
    "looking_at": _m([Arg("distancia", NUM, "5.0_f64")], VEC, "rt::looking_at(&*h, {s}, {0})",
                     doc="centro do bloco que olha (ou o fim do alcance)"),
    "held_count": _m([], NUM, "rt::held_count(&*h, {s})", doc="quantos itens há na mão principal"),
    "is_sleeping": _m([], BOOL, "rt::is_sleeping(&*h, {s})", doc="dormindo numa cama"),
    "gamemode": _m([], STR, "rt::gamemode(&*h, {s})",
                   doc="\"survival\", \"creative\", \"adventure\" ou \"spectator\" (\"\" se não é jogador)"),
    "block_property": _m([Arg("ponto", PT), Arg("propriedade", STR)], STR,
                         "rt::block_property(&*h, {s}, {0}, &{1})",
                         doc="propriedade do bloco: \"facing\" de uma cama dá \"north\"...; \"\" se não tem"),
    "can_see_sky": _m([Arg("ponto", PT)], BOOL, "rt::can_see_sky(&*h, {s}, {0})", doc="o céu aparece daquele ponto"),
    "effect_level": _m([Arg("efeito", EFFECT)], NUM, "rt::effect_level(&*h, {s}, &{0})",
                       doc="nível do efeito (1 = I), 0 se não tem"),
    "effect_time": _m([Arg("efeito", EFFECT)], NUM, "rt::effect_time(&*h, {s}, &{0})",
                      doc="ticks que faltam do efeito, 0 se não tem"),
    "has_effect": _m([Arg("efeito", EFFECT)], BOOL, "rt::has_effect(&*h, {s}, &{0})", doc="tem o efeito agora"),
    "is_crouching": _m([], BOOL, "rt::is_crouching(&*h, {s})", doc="agachado (jogadores)"),
    "in_remote_view": _m([], BOOL, "crate::sm_tela::in_remote_view({s})",
                         doc="o jogador está vendo por outro ponto (:view_from) agora?"),
    "name": _m([], STR, "rt::name(&*h, {s})", doc="nome como o jogo mostra (jogador, nome dado ou o do tipo)"),
    "food": _m([], NUM, "rt::food(&*h, {s})", doc="fome do jogador, 0 a 20"),
    "xp_level": _m([], NUM, "rt::xp_level(&*h, {s})", doc="nível de experiência do jogador"),
    "air": _m([], NUM, "rt::air(&*h, {s})", doc="ar debaixo d'água, em ticks (300 = cheio)"),
    "is_sprinting": _m([], BOOL, "rt::is_sprinting(&*h, {s})", doc="correndo"),
    "is_swimming": _m([], BOOL, "rt::is_swimming(&*h, {s})", doc="nadando (jogadores)"),
    "is_baby": _m([], BOOL, "rt::is_baby(&*h, {s})", doc="é filhote"),
    "vehicle": _m([], ENT, "rt::vehicle(&*h, {s})", doc="em que está montado (ou nil)"),
    "block_light": _m([Arg("ponto", PT)], NUM, "rt::block_light(&*h, {s}, {0})",
                      doc="luz de tochas e blocos no ponto, 0 a 15"),
    "sky_light": _m([Arg("ponto", PT)], NUM, "rt::sky_light(&*h, {s}, {0})",
                    doc="luz do céu no ponto, 0 a 15 (não muda com a hora)"),
    "fall_distance": _m([], NUM, "rt::fall_distance(&*h, {s})",
                        doc="quantos blocos já caiu desde que saiu do chão (0 no chão)"),
    "under_water": _m([], BOOL, "rt::under_water(&*h, {s})", doc="a cabeça está debaixo d'água"),
    "frozen_ticks": _m([], NUM, "rt::frozen_ticks(&*h, {s})",
                       doc="ticks de congelamento (neve fofa); a partir de 140 o frio dá dano"),
    "has_passengers": _m([], BOOL, "rt::has_passengers(&*h, {s})", doc="alguém está montado nela"),
    "is_invisible": _m([], BOOL, "rt::is_invisible(&*h, {s})", doc="está invisível"),
    "is_glowing": _m([], BOOL, "rt::is_glowing(&*h, {s})", doc="tem o contorno brilhante"),
    "is_silent": _m([], BOOL, "rt::is_silent(&*h, {s})", doc="está sem sons (:set_silent)"),
    "is_riding": _m([], BOOL, "rt::is_riding(&*h, {s})", doc="está montado em algo"),
    "ticks_lived": _m([], NUM, "rt::ticks_lived(&*h, {s})", doc="ticks desde que a entidade apareceu no mundo carregado"),
    "fire_ticks": _m([], NUM, "rt::fire_ticks(&*h, {s})", doc="ticks de fogo que faltam (0 ou menos = sem fogo)"),
    "yaw": _m([], NUM, "rt::yaw(&*h, {s})", doc="para que lado olha, em graus (0 = sul, 90 = oeste, 180 = norte, -90 = leste)"),
    "pitch": _m([], NUM, "rt::pitch(&*h, {s})", doc="inclinação do olhar em graus (-90 = para cima, 90 = para baixo)"),
    "hit_wall": _m([], BOOL, "rt::hit_wall(&*h, {s})", doc="bateu numa parede no último movimento"),
    "absorption": _m([], NUM, "rt::absorption(&*h, {s})", doc="corações dourados (absorção), em pontos de vida"),
    "is_blocking": _m([], BOOL, "rt::is_blocking(&*h, {s})", doc="está defendendo com o escudo levantado"),
    "day": _m([], NUM, "rt::day(&*h, {s})", doc="quantos dias já passaram no mundo (começa em 0)"),
    "difficulty": _m([], STR, "rt::difficulty(&*h, {s})",
                     doc='dificuldade do mundo: "peaceful", "easy", "normal" ou "hard"'),
    "selected_slot": _m([], NUM, "rt::selected_slot(&*h, {s})", doc="espaço escolhido na barra de itens, 1 a 9 (0 se não é jogador)"),
    # escrita
    "set_block": _m([Arg("ponto", PT), Arg("bloco", STR)], BOOL, "rt::set_block(h, {s}, {0}, &{1})", True,
                    'troca o bloco ("minecraft:air" apaga); true se trocou'),
    "explode": _m([Arg("raio", NUM), Arg("quebra_blocos", BOOL, "false"), Arg("fogo", BOOL, "false")], UNIT,
                  "rt::explode(h, {s}, {0}, {1}, {2})", True, "explosão no lugar da entidade (raio até 16)"),
    "spawn": _m([Arg("tipo", STR), Arg("ponto", PT)], ENT, "rt::spawn(h, {s}, &{0}, {1})", True,
                "faz nascer uma entidade no ponto; devolve ela (ou nil)"),
    "drop_item": _m([Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT,
                    "rt::drop_item(h, {s}, &{0}, {1})", True, "solta um item no chão"),
    "set_held_item": _m([Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT,
                        "rt::set_held_item(h, {s}, &{0}, {1})", True, 'item na mão principal ("" esvazia)'),
    "set_attribute": _m([Arg("atributo", STR), Arg("valor", NUM)], BOOL, "rt::set_attribute(h, {s}, &{0}, {1})", True,
                        "muda o valor base do atributo"),
    "set_name": _m([Arg("nome", STR)], UNIT, "rt::set_name(h, {s}, &{0})", True, 'nome sobre a cabeça ("" tira)'),
    "tell": _m([Arg("mensagem", STR)], UNIT, "rt::tell(h, {s}, &{0})", True, "mensagem no chat (só jogadores)"),
    "broadcast": _m([Arg("mensagem", STR)], UNIT, "rt::broadcast(h, &{0})", True,
                    "mensagem no chat de todos os jogadores do servidor"),
    "set_food": _m([Arg("fome", NUM)], UNIT, "rt::set_food(h, {s}, {0})", True, "muda a fome do jogador (0 a 20)"),
    "give_xp": _m([Arg("pontos", NUM)], UNIT, "rt::give_xp(h, {s}, {0})", True,
                  "dá pontos de experiência ao jogador (negativo tira)"),
    "set_air": _m([Arg("ticks", NUM)], UNIT, "rt::set_air(h, {s}, {0})", True, "muda o ar debaixo d'água"),
    "set_baby": _m([Arg("filhote", BOOL)], BOOL, "rt::set_baby(h, {s}, {0})", True,
                   "vira filhote ou adulto; false se a espécie não tem filhote"),
    "ride": _m([Arg("veiculo", ENT)], BOOL, "rt::ride(h, {s}, {0})", True, "monta na entidade; true se montou"),
    "dismount": _m([], UNIT, "rt::dismount(h, {s})", True, "desce do que está montado"),
    "particles_at": _m([Arg("particula", PARTICLE), Arg("ponto", PT), Arg("quantidade", NUM, "10.0_f64"),
                        Arg("espalhar", VEC, "[0.5_f64, 0.5_f64, 0.5_f64]")], UNIT,
                       "rt::particles_at(h, {s}, &{0}, {1}, {2}, {3})", True,
                       "partículas num ponto (espalhar = vec por eixo)"),
    "clear_effects": _m([], UNIT, "rt::clear_effects(h, {s})", True, "tira todos os efeitos"),
    "effect_color": _m([Arg("efeito", EFFECT), Arg("cor", COLOR)], UNIT, "rt::effect_color({s}, &{0}, {1})", True,
                       "cor das partículas do efeito nesta entidade (chame antes de :add_effect)"),
    "move_held_item": _m([Arg("alvo", ENT)], BOOL, "rt::move_held_item(h, {s}, {0})", True,
                         "passa o item da mão principal (com todos os dados) para a mão principal de `alvo`; "
                         "false se a mão de `alvo` está ocupada ou a própria está vazia. Mobs guardam o item "
                         "sem mostrar (bom para \"encaixar\" algo num mob)"),
    "give": _m([Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT, "rt::give(h, {s}, &{0}, {1})", True,
               "põe no inventário do jogador (o que não couber cai no chão)"),
    "action_bar": _m([Arg("texto", STR)], UNIT, "rt::action_bar(h, {s}, &{0})", True,
                     "texto acima da barra de itens (só jogadores)"),
    "run_command": _m([Arg("comando", STR)], BOOL, "rt::run_command(h, {s}, &{0})", True,
                      "roda um comando como esta entidade (@s e ~ são ela); true se deu certo"),
    "consume_held": _m([Arg("quantidade", NUM, "1.0_f64")], UNIT, "rt::consume_held(h, {s}, {0})", True,
                       "gasta itens da mão principal"),
    "damage_held": _m([Arg("quanto", NUM, "1.0_f64")], UNIT, "rt::damage_held(h, {s}, {0})", True,
                      "gasta durabilidade do item da mão principal"),
    "set_offhand_item": _m([Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT,
                           "rt::set_offhand_item(h, {s}, &{0}, {1})", True, 'item na mão secundária ("" esvazia)'),
    "damage_offhand": _m([Arg("quanto", NUM, "1.0_f64")], UNIT, "rt::damage_offhand(h, {s}, {0})", True,
                         "gasta durabilidade do item da mão secundária"),
    "set_item_cooldown": _m([Arg("item", STR), Arg("ticks", NUM)], UNIT, "rt::set_item_cooldown(h, {s}, &{0}, {1})",
                            True, "começa o cooldown do item para o jogador (a barra por cima do ícone)"),
    "drop_at": _m([Arg("ponto", PT), Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT,
                  "rt::drop_at(h, {s}, {0}, &{1}, {2})", True, "solta um item no chão, no ponto"),
    "take_item": _m([Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], BOOL, "rt::take_item(h, {s}, &{0}, {1})",
                    True, "tira o item do inventário; se não há o bastante, não tira nada e devolve false"),
    "set_item_data": _m([Arg("mao", HAND), Arg("chave", STR), Arg("valor", STR)], UNIT,
                        "rt::set_item_data(h, {s}, &{0}, &{1}, &{2})", True,
                        'guarda um texto no item da mão ("main" ou "off"); vai junto com o item'),
    "set_item_number": _m([Arg("mao", HAND), Arg("chave", STR), Arg("valor", NUM)], UNIT,
                          "rt::set_item_number(h, {s}, &{0}, &{1}, {2})", True,
                          'guarda um número no item da mão ("main" ou "off")'),
    "convert_item": _m([Arg("mao", HAND), Arg("item", STR)], BOOL, "rt::convert_item(h, {s}, &{0}, &{1})", True,
                       "troca o item da mão por outro, mantendo quantidade, dados, fotos e nome"),
    "take_photo_into": _m([Arg("mao", HAND), Arg("preto_e_branco", BOOL, "false"), Arg("alcance", NUM, "96.0_f64"),
                           Arg("limite", NUM, "16.0_f64"), Arg("exposicao", NUM, "0.0_f64"),
                           Arg("filtro", STR, "String::new()")], BOOL,
                          "crate::sm_foto::take_photo_into(h, {s}, &{0}, {1}, {2}, {3}, {4}, &{5})", True,
                          "fotografa e guarda a foto como pose no item da mão (um filme); false se ele já tem "
                          "`limite` poses. `exposicao`: -2 a 2, clareia (+) ou escurece (-); `filtro`: cor de "
                          "corante (\"red\", \"light_blue\"...) que tinge a foto, \"\" sem filtro"),
    "print_photo": _m([Arg("mao", HAND), Arg("indice", NUM), Arg("modelo", STR, "String::new()"),
                       Arg("nome", STR, "String::new()")], BOOL,
                      "crate::sm_foto::print_photo(h, {s}, &{0}, {1}, &{2}, &{3})", True,
                      "imprime a pose `indice` (1 = a primeira) do item da mão como foto no inventário"),
    "take_photo": _m([Arg("modelo", STR, "String::new()"), Arg("preto_e_branco", BOOL, "false"),
                      Arg("nome", STR, "String::new()"), Arg("alcance", NUM, "96.0_f64"),
                      Arg("exposicao", NUM, "0.0_f64"), Arg("filtro", STR, "String::new()")], BOOL,
                     "crate::sm_foto::take_photo(h, {s}, &{0}, {1}, &{2}, {3}, {4}, &{5})", True,
                     "fotografa o que o jogador vê; a foto chega ao inventário em 16 ticks "
                     "(false se já há uma sendo revelada). `exposicao` e `filtro` como em :take_photo_into()"),
    "photo_list_add": _m([Arg("mao", HAND), Arg("de", HAND), Arg("limite", NUM, "16.0_f64")], BOOL,
                         "crate::sm_foto::photo_list_add(h, {s}, &{0}, &{1}, {2})", True,
                         "guarda a foto da mão `de` na lista do item da mão `mao` (um álbum); false se `de` não "
                         "tem uma foto simples ou a lista já tem `limite` fotos"),
    "photo_list_take": _m([Arg("mao", HAND), Arg("indice", NUM)], BOOL,
                          "crate::sm_foto::photo_list_take(h, {s}, &{0}, {1})", True,
                          "tira a foto `indice` (1 = a primeira) da lista do item da mão e dá ao jogador"),
    "show_photo_list": _m([Arg("mao", HAND), Arg("indice", NUM), Arg("ticks", NUM, "3.0_f64")], BOOL,
                          "crate::sm_foto::show_photo_list(h, {s}, &{0}, {1}, {2})", True,
                          "mostra no meio da tela, por `ticks`, a foto `indice` da lista do item da mão "
                          "(chame no on_hold para manter aberta)"),
    "stack_photo": _m([Arg("mao", HAND), Arg("de", HAND), Arg("limite", NUM, "16.0_f64"),
                       Arg("modelo", STR, "String::new()"), Arg("nome", STR, "String::new()")], BOOL,
                      "crate::sm_foto::stack_photo(h, {s}, &{0}, &{1}, {2}, &{3}, &{4})", True,
                      "põe a foto da mão `de` embaixo da foto da mão `mao` (pilha); a pilha mostra a de cima e "
                      "usa `modelo`/`nome` no inventário; false se passaria de `limite` fotos"),
    "unstack_photo": _m([Arg("mao", HAND)], BOOL, "crate::sm_foto::unstack_photo(h, {s}, &{0})", True,
                        "tira a foto de cima da pilha da mão e dá ao jogador (ela volta ao visual de antes)"),
    "place_photo_frames": _m([Arg("mao", HAND), Arg("tamanho", NUM, "3.0_f64"), Arg("invisivel", BOOL, "false"),
                              Arg("item_moldura", STR, "String::new()")], BOOL,
                             "crate::sm_foto::place_photo_frames(h, {s}, &{0}, {1}, {2}, &{3})", True,
                             "pendura a foto da mão onde o jogador olha (parede, chão ou teto) numa moldura de até "
                             "`tamanho` x `tamanho` blocos (o maior que couber), feita de molduras vanilla fixas; "
                             "`item_moldura` volta ao desmontar"),
    "glow_photo_frames": _m([], BOOL, "crate::sm_foto::glow_photo_frames(h, {s})", True,
                            "a moldura de fotos que o jogador olha passa a brilhar no escuro; false se não há "
                            "moldura ou ela já brilha"),
    "remove_photo_frames": _m([], BOOL, "crate::sm_foto::remove_photo_frames(h, {s})", True,
                              "desmonta a moldura de fotos que o jogador olha: devolve a foto e o item da moldura"),
    "add_chromatic_layer": _m([Arg("folha", HAND), Arg("filme", HAND), Arg("indice", NUM),
                               Arg("modelo", STR, "String::new()"), Arg("nome", STR, "String::new()")], NUM,
                              "crate::sm_foto::add_chromatic_layer(h, {s}, &{0}, &{1}, {2}, &{3}, &{4})", True,
                              "imprime a pose `indice` do filme como mais uma camada na folha (1ª vermelho, 2ª verde, "
                              "3ª azul); na 3ª a folha vira a foto colorida. Devolve quantas camadas há (0 se falhou)"),
    "copy_photo": _m([Arg("mao", HAND), Arg("modelo", STR, "String::new()"), Arg("nome", STR, "String::new()")], BOOL,
                     "crate::sm_foto::copy_photo(h, {s}, &{0}, &{1}, &{2})", True,
                     "dá ao jogador uma cópia da foto da mão (geração + 1); false se o item não é foto"),
    "edit_photo": _m([Arg("mao", HAND), Arg("efeito", LITERAL), Arg("modelo", STR, "String::new()"),
                      Arg("nome", STR, "String::new()")], BOOL,
                     "crate::sm_foto::edit_photo(h, {s}, &{0}, &{1}, &{2}, &{3})", True,
                     "muda a foto da mão: efeito \"aged\" (envelhecida, sépia) ou \"black_and_white\"; "
                     "modelo e nome trocam o visual e o nome (\"\" mantém); false se o item não é foto"),
    "view_from": _m([Arg("ponto", VEC), Arg("alvo", VEC), Arg("ticks", NUM, "100.0_f64")], BOOL,
                    "crate::sm_tela::view_from(h, {s}, {0}, {1}, {2})", True,
                    "a vista do jogador vai para `ponto`, olhando para `alvo`, por `ticks`; ele fica parado "
                    "enquanto isso (bom para tripés e cenas)"),
    "view_reset": _m([], UNIT, "crate::sm_tela::view_reset(h, {s})", True, "a vista volta ao jogador"),
    "show_screen": _m([Arg("tela", SCREEN), Arg("ticks", NUM, "40.0_f64")], UNIT,
                      "crate::sm_tela::show(h, {s}, {0}, {1})", True,
                      "mostra uma tela de behavior/screens/ para o jogador"),
    "play_animation": _m([Arg("gatilho", ANIM)], UNIT, "crate::sm_anim::play(h, {s}, {0})", True,
                         "toca um gatilho de [triggers] dos controls (todos os jogadores veem)"),
    "stop_animation": _m([], UNIT, "crate::sm_anim::stop(h, {s})", True, "para a animação disparada"),
    "hide_screen": _m([Arg("tela", SCREEN)], UNIT, "crate::sm_tela::hide(h, {s}, {0})", True, "esconde a tela"),
    "show_boss_bar": _m([Arg("nome", STR), Arg("cor", LITERAL, 'String::from("purple")'),
                         Arg("estilo", LITERAL, 'String::from("progress")')], UNIT,
                        "crate::sm_boss::show(h, {s}, MOD_ID, &{0}, &{1}, &{2})", True,
                        "barra de chefe no alto da tela, acompanhando a vida; quem está a até 48 blocos vê",
                        exemplo='mob:show_boss_bar("Rei Zumbi", "red", "notched_10")'),
    "hide_boss_bar": _m([], UNIT, "crate::sm_boss::hide(h, {s})", True, "tira a barra de chefe deste mob"),
    "toast": _m([Arg("titulo", STR), Arg("texto", STR, "String::new()"), Arg("item", STR, "String::new()")], UNIT,
                "crate::sm_aviso::toast(h, {s}, &{0}, &{1}, &{2})", True,
                "aviso no canto da tela (como uma conquista), com texto e ícone de item opcionais",
                exemplo='jogador:toast("Conquista!", "Você achou o rubi", "minecraft:emerald")'),
    "set_sidebar": _m([Arg("titulo", STR), Arg("linhas", STR)], UNIT, "rt::set_sidebar(h, {s}, &{0}, &{1})", True,
                      "placar lateral só deste jogador; as linhas vão separadas por \"\\n\" (até 15)",
                      exemplo='jogador:set_sidebar("Missão", "Zumbis: 3/10\\nOuro: 5")'),
    "clear_sidebar": _m([], UNIT, "rt::clear_sidebar(h, {s})", True, "tira o placar lateral deste jogador"),
    "show_ui": _m([Arg("interface", UI)], UNIT, "crate::sm_ui::show(h, {s}, {0})", True,
                  "mostra uma interface (HUD) de behavior/interface/ para o jogador",
                  exemplo='jogador:show_ui("mana")'),
    "hide_ui": _m([Arg("interface", UI)], UNIT, "crate::sm_ui::hide(h, {s}, {0})", True,
                  "esconde uma interface (HUD) do jogador", exemplo='jogador:hide_ui("mana")'),
    "set_ui_value": _m([Arg("interface", UI), Arg("chave", UI_NUM), Arg("valor", NUM)], UNIT,
                       "crate::sm_ui::set_num(h, {s}, {0}, {1}, {2})", True,
                       "muda um número do [data] da interface só para este jogador",
                       exemplo='jogador:set_ui_value("mana", "mana", 0.5)'),
    "set_ui_text": _m([Arg("interface", UI), Arg("chave", UI_TXT), Arg("texto", STR)], UNIT,
                      "crate::sm_ui::set_txt(h, {s}, {0}, {1}, &{2})", True,
                      "muda um texto do [data] da interface só para este jogador",
                      exemplo='jogador:set_ui_text("mana", "title", "Energia")'),
    "flash": _m([Arg("cor", COLOR), Arg("ticks", NUM, "10.0_f64")], UNIT, "crate::sm_tela::flash(h, {s}, {0}, {1})",
                True, "pisca a tela inteira numa cor"),
    "show_text": _m([Arg("texto", STR), Arg("ticks", NUM, "60.0_f64")], UNIT,
                    "crate::sm_tela::text(h, {s}, &{0}, {1})", True, "texto grande no meio da tela"),
    "move_to": _m([Arg("ponto", PT), Arg("velocidade", NUM, "1.0_f64")], UNIT, "rt::move_to(h, {s}, {0}, {1})", True,
                  "anda até o ponto (navegação do mob)"),
    "stop": _m([], UNIT, "rt::stop(h, {s})", True, "para de andar"),
    "look_at": _m([Arg("ponto", PT)], UNIT, "rt::look_at(h, {s}, {0})", True, "vira cabeça e corpo"),
    "set_target": _m([Arg("alvo", ENT)], UNIT, "rt::set_target(h, {s}, {0})", True, "nil limpa o alvo"),
    "jump": _m([], UNIT, "rt::jump(h, {s})", True, "pula (só mobs, não jogadores)"),
    "swing": _m([], UNIT, "rt::swing(h, {s})", True, "balança o braço"),
    "attack": _m([Arg("alvo", ENT), Arg("dano", NUM)], BOOL, "rt::attack(h, {s}, {0}, {1})", True,
                 "golpe corpo a corpo; true se feriu"),
    "hurt": _m([Arg("dano", NUM), Arg("tipo_de_dano", STR, 'String::from("minecraft:generic")')], BOOL,
               "rt::hurt(h, {s}, {0}, &{1})", True, "fere esta entidade"),
    "heal": _m([Arg("quanto", NUM)], UNIT, "rt::heal(h, {s}, {0})", True, "cura essa quantidade de vida"),
    "set_health": _m([Arg("vida", NUM)], UNIT, "rt::set_health(h, {s}, {0})", True, "muda a vida (até a vida máxima)"),
    "add_effect": _m([Arg("efeito", EFFECT), Arg("ticks", NUM, "200.0_f64"), Arg("amplificador", NUM, "0.0_f64")],
                     UNIT, "rt::add_effect(h, {s}, &{0}, {1}, {2})", True, "amplificador 0 = nível I"),
    "remove_effect": _m([Arg("efeito", EFFECT)], UNIT, "rt::remove_effect(h, {s}, &{0})", True, "tira um efeito"),
    "set_fire": _m([Arg("ticks", NUM)], UNIT, "rt::set_fire(h, {s}, {0})", True, "põe fogo (0 apaga)"),
    "set_velocity": _m([Arg("v", VEC)], UNIT, "rt::set_velocity(h, {s}, {0})", True, "troca a velocidade (blocos/tick)"),
    "push": _m([Arg("v", VEC)], UNIT, "rt::push(h, {s}, {0})", True, "soma à velocidade"),
    "teleport": _m([Arg("ponto", PT)], UNIT, "rt::teleport(h, {s}, {0})", True, "teleporta para o ponto"),
    "play_sound": _m([Arg("som", STR), Arg("volume", NUM, "1.0_f64"), Arg("tom", NUM, "1.0_f64")], UNIT,
                     "rt::play_sound(h, {s}, &{0}, {1}, {2})", True, "toca um som no lugar da entidade"),
    "particles": _m([Arg("particula", PARTICLE), Arg("quantidade", NUM, "10.0_f64"), Arg("espalhar", NUM, "0.5_f64")],
                    UNIT, "rt::particles(h, {s}, &{0}, {1}, {2})", True, "partículas simples, no meio do corpo"),
    "remove": _m([], UNIT, "rt::remove(h, {s})", True, "some sem morrer (sem drops)"),
    "kill": _m([], UNIT, "rt::kill(h, {s})", True, "mata na hora"),
    "add_tag": _m([Arg("tag", STR)], UNIT, "rt::add_tag(h, {s}, &{0})", True, "acrescenta uma tag de comando (/tag)"),
    "remove_tag": _m([Arg("tag", STR)], UNIT, "rt::remove_tag(h, {s}, &{0})", True, "tira uma tag de comando"),
    "set_glowing": _m([Arg("ligado", BOOL)], UNIT, "rt::set_glowing(h, {s}, {0})", True, "contorno brilhante visto através das paredes"),
    "set_invisible": _m([Arg("ligado", BOOL)], UNIT, "rt::set_invisible(h, {s}, {0})", True, "fica invisível"),
    "set_no_gravity": _m([Arg("ligado", BOOL)], UNIT, "rt::set_no_gravity(h, {s}, {0})", True, "para de cair (flutua)"),
    "extinguish": _m([], UNIT, "rt::extinguish(h, {s})", True, "apaga o fogo da entidade"),
    "set_silent": _m([Arg("ligado", BOOL)], UNIT, "rt::set_silent(h, {s}, {0})", True,
                     "a entidade não faz mais sons (passos, gritos, dano)"),
    "set_invulnerable": _m([Arg("ligado", BOOL)], UNIT, "rt::set_invulnerable(h, {s}, {0})", True,
                           "não toma dano (só /kill e o vazio ainda matam)"),
    "set_frozen_ticks": _m([Arg("ticks", NUM)], UNIT, "rt::set_frozen_ticks(h, {s}, {0})", True,
                           "muda o congelamento (140 ou mais = tela de gelo e dano do frio)"),
    "eject_passengers": _m([], UNIT, "rt::eject_passengers(h, {s})", True, "derruba todo mundo montado nela"),
    "set_sprinting": _m([Arg("ligado", BOOL)], UNIT, "rt::set_sprinting(h, {s}, {0})", True, "começa ou para de correr"),
    "show_name": _m([Arg("ligado", BOOL)], UNIT, "rt::show_name(h, {s}, {0})", True,
                    "o nome (:set_name) aparece sempre sobre a cabeça, não só ao olhar"),
    "set_rotation": _m([Arg("yaw", NUM), Arg("pitch", NUM, "0.0_f64")], UNIT, "rt::set_rotation(h, {s}, {0}, {1})", True,
                       "vira para os graus pedidos (mesmos ângulos de :yaw() e :pitch())"),
    "set_persistent": _m([Arg("ligado", BOOL)], UNIT, "rt::set_persistent(h, {s}, {0})", True,
                         "o mob não some mais quando o jogador vai longe (como um mob com nome)"),
    "set_absorption": _m([Arg("pontos", NUM)], UNIT, "rt::set_absorption(h, {s}, {0})", True,
                         "muda os corações dourados (absorção), em pontos de vida"),
    "set_weather": _m([Arg("tempo", LITERAL), Arg("segundos", NUM, "300.0_f64")], UNIT,
                      "rt::set_weather(h, {s}, &{0}, {1})", True,
                      'muda o clima do mundo da entidade: "clear", "rain" ou "thunder", por tantos segundos'),
    "set_xp_level": _m([Arg("nivel", NUM)], UNIT, "rt::set_xp_level(h, {s}, {0})", True,
                       "muda o nível de experiência do jogador"),
    # ---- filtros de tela (assets/shaders/)
    "add_post_effect": _m([Arg("filtro", SHADER)], UNIT, "rt::add_post_effect(h, {s}, &{0})", True,
                          "liga um filtro de tela de assets/shaders/ no jogador (ou um minecraft:, ex.: \"minecraft:creeper\")"),
    "remove_post_effect": _m([Arg("filtro", SHADER)], UNIT, "rt::remove_post_effect(h, {s}, &{0})", True,
                             "desliga um filtro de tela do jogador"),
    "clear_post_effects": _m([], UNIT, "rt::clear_post_effects(h, {s})", True,
                             "desliga todos os filtros de tela do jogador"),
    # ---- 2026-12-18: dados salvos (placar e dados do jogador; ficam no save do mundo)
    "world_number": _m([Arg("chave", STR)], NUM, "rt::world_number(h, MOD_ID, &{0})",
                       doc="número inteiro guardado no mundo (vale para todo mundo, salva com o save); 0 se não existe"),
    "set_world_number": _m([Arg("chave", STR), Arg("valor", NUM)], UNIT, "rt::set_world_number(h, MOD_ID, &{0}, {1})",
                           True, "guarda um número inteiro no mundo (arredonda)"),
    "add_world_number": _m([Arg("chave", STR), Arg("quanto", NUM, "1.0_f64")], NUM,
                           "rt::add_world_number(h, MOD_ID, &{0}, {1})", True,
                           "soma ao número do mundo e devolve o novo valor"),
    "entity_number": _m([Arg("chave", STR)], NUM, "rt::entity_number(h, {s}, MOD_ID, &{0})",
                        doc="número inteiro guardado nesta entidade (salva com ela); 0 se não existe"),
    "set_entity_number": _m([Arg("chave", STR), Arg("valor", NUM)], UNIT,
                            "rt::set_entity_number(h, {s}, MOD_ID, &{0}, {1})", True,
                            "guarda um número inteiro nesta entidade (arredonda)"),
    "add_entity_number": _m([Arg("chave", STR), Arg("quanto", NUM, "1.0_f64")], NUM,
                            "rt::add_entity_number(h, {s}, MOD_ID, &{0}, {1})", True,
                            "soma ao número da entidade e devolve o novo valor"),
    "player_text": _m([Arg("chave", STR)], STR, "rt::player_text(&*h, {s}, MOD_ID, &{0})",
                      doc="texto guardado no jogador (sobrevive à morte e ao sair do jogo); \"\" se não existe"),
    "set_player_text": _m([Arg("chave", STR), Arg("valor", STR)], UNIT,
                          "rt::set_player_text(h, {s}, MOD_ID, &{0}, &{1})", True,
                          "guarda um texto no jogador (\"\" apaga)"),
    "block_number": _m([Arg("ponto", PT), Arg("chave", STR)], NUM, "rt::block_number(h, {s}, MOD_ID, {0}, &{1})",
                       doc="número inteiro guardado no bloco do ponto (salva com o mundo); 0 se não existe"),
    "set_block_number": _m([Arg("ponto", PT), Arg("chave", STR), Arg("valor", NUM)], UNIT,
                           "rt::set_block_number(h, {s}, MOD_ID, {0}, &{1}, {2})", True,
                           "guarda um número inteiro no bloco do ponto (arredonda)"),
    "add_block_number": _m([Arg("ponto", PT), Arg("chave", STR), Arg("quanto", NUM, "1.0_f64")], NUM,
                           "rt::add_block_number(h, {s}, MOD_ID, {0}, &{1}, {2})", True,
                           "soma ao número do bloco e devolve o novo valor"),
    "clear_block_data": _m([Arg("ponto", PT)], UNIT, "rt::clear_block_data(h, {s}, MOD_ID, {0})", True,
                           "apaga todos os números do bloco (os dados não somem sozinhos quando o bloco quebra: "
                           "chame no on_break)"),
    # ---- mundo
    "game_time": _m([], NUM, "rt::game_time(&*h, {s})", doc="ticks desde que o mundo foi criado (não volta ao dormir)"),
    "set_time": _m([Arg("hora", NUM)], UNIT, "rt::set_time(h, {s}, {0})", True,
                   "muda a hora do dia (0 = manhã, 6000 = meio-dia, 13000 = noite, 18000 = meia-noite)"),
    "strike_lightning": _m([Arg("ponto", PT), Arg("so_efeito", BOOL, "false")], UNIT,
                           "rt::strike_lightning(h, {s}, {0}, {1})", True,
                           "cai um raio no ponto (so_efeito = true: só luz e som, sem fogo nem dano)"),
    "break_block": _m([Arg("ponto", PT), Arg("soltar", BOOL, "true")], BOOL, "rt::break_block(h, {s}, {0}, {1})", True,
                      "quebra o bloco com som e partículas (soltar = false: sem drops); true se quebrou"),
    "sea_level": _m([], NUM, "rt::sea_level(&*h, {s})", doc="altura do nível do mar (63 no mundo normal)"),
    "is_hardcore": _m([], BOOL, "rt::is_hardcore(&*h, {s})", doc="o mundo está no modo hardcore"),
    "game_rule_on": _m([Arg("regra", STR)], BOOL, "rt::game_rule_on(&*h, {s}, &{0})",
                       doc='regra do jogo ligada? ex.: "keep_inventory" (false se não existe)'),
    "game_rule_number": _m([Arg("regra", STR)], NUM, "rt::game_rule_number(&*h, {s}, &{0})",
                           doc='valor de uma regra numérica, ex.: "random_tick_speed" (0 se não existe)'),
    "set_game_rule": _m([Arg("regra", STR), Arg("valor", STR)], BOOL, "rt::set_game_rule(h, {s}, &{0}, &{1})", True,
                        'muda uma regra do jogo, como /gamerule (ex.: "keep_inventory", "true"); true se mudou'),
    "fill_blocks": _m([Arg("de", PT), Arg("ate", PT), Arg("bloco", STR)], BOOL,
                      "rt::fill_blocks(h, {s}, {0}, {1}, &{2})", True,
                      "enche a caixa entre os dois pontos com o bloco, como /fill (até 32768 blocos); true se encheu"),
    "drop_xp": _m([Arg("ponto", PT), Arg("quantidade", NUM)], UNIT, "rt::drop_xp(h, {s}, {0}, {1})", True,
                  "solta bolinhas de experiência no ponto"),
    "is_raining_here": _m([], BOOL, "rt::is_raining_here(&*h, {s})",
                          doc="está chovendo em cima da entidade (false em deserto, neve ou debaixo de teto)"),
    "looking_at_entity": _m([Arg("alcance", NUM, "5.0_f64")], ENT, "rt::looking_at_entity(&*h, {s}, {0})",
                            doc="a entidade que esta entidade está olhando, até o alcance (parede bloqueia); nil se nenhuma"),
    # ---- jogador
    "show_title": _m([Arg("titulo", STR), Arg("subtitulo", STR, "String::new()"), Arg("ticks", NUM, "70.0_f64")], UNIT,
                     "rt::show_title(h, {s}, &{0}, &{1}, {2})", True,
                     "título grande na tela do jogador, com subtítulo opcional, como /title"),
    "set_spawnpoint": _m([Arg("ponto", PT)], BOOL, "rt::set_spawnpoint(h, {s}, {0})", True,
                         "muda onde o jogador renasce; true se mudou"),
    "clear_inventory": _m([Arg("item", STR, "String::new()")], BOOL, "rt::clear_inventory(h, {s}, &{0})", True,
                          "esvazia o inventário do jogador (com um id, tira só esse item), como /clear"),
    "set_gamemode": _m([Arg("modo", LITERAL)], UNIT, "rt::set_gamemode(h, {s}, &{0})", True,
                       'muda o modo de jogo: "survival", "creative", "adventure" ou "spectator"'),
    "is_creative": _m([], BOOL, "rt::is_creative(&*h, {s})", doc="o jogador está no criativo"),
    "is_spectator": _m([], BOOL, "rt::is_spectator(&*h, {s})", doc="o jogador está no espectador"),
    "saturation": _m([], NUM, "rt::saturation(&*h, {s})", doc="saturação da fome (0 a 20; gasta antes da barra)"),
    "set_saturation": _m([Arg("valor", NUM)], UNIT, "rt::set_saturation(h, {s}, {0})", True, "muda a saturação"),
    "add_exhaustion": _m([Arg("quanto", NUM)], UNIT, "rt::add_exhaustion(h, {s}, {0})", True,
                         "cansa o jogador (a cada 4 pontos gasta 1 de saturação ou de fome)"),
    "xp_total": _m([], NUM, "rt::xp_total(&*h, {s})", doc="experiência total juntada (pontos, não níveis)"),
    "is_flying": _m([], BOOL, "rt::is_flying(&*h, {s})", doc="o jogador está voando (criativo ou :set_can_fly)"),
    "set_can_fly": _m([Arg("ligado", BOOL)], UNIT, "rt::set_can_fly(h, {s}, {0})", True,
                      "deixa o jogador voar como no criativo (false derruba quem voa); volta ao normal ao trocar de modo"),
    "set_selected_slot": _m([Arg("espaco", NUM)], UNIT, "rt::set_selected_slot(h, {s}, {0})", True,
                            "troca o espaço escolhido da barra (1 a 9)"),
    "inventory_item": _m([Arg("espaco", NUM)], STR, "rt::inventory_item(&*h, {s}, {0})",
                         doc='item de um espaço do inventário (1-9 = barra, 10-36 = resto); "minecraft:air" se vazio'),
    "equipment": _m([Arg("encaixe", LITERAL)], STR, "rt::equipment(&*h, {s}, &{0})",
                    doc='o que veste ou segura: "head", "chest", "legs", "feet", "main" ou "off"; "minecraft:air" se nada'),
    "set_equipment": _m([Arg("encaixe", LITERAL), Arg("item", STR), Arg("quantidade", NUM, "1.0_f64")], UNIT,
                        "rt::set_equipment(h, {s}, &{0}, &{1}, {2})", True,
                        'veste ou põe na mão (mobs e jogadores); "" esvazia o encaixe'),
    # ---- ser vivo e entidade
    "arrow_count": _m([], NUM, "rt::arrow_count(h, {s})", doc="flechas presas no corpo"),
    "set_arrow_count": _m([Arg("n", NUM)], UNIT, "rt::set_arrow_count(h, {s}, {0})", True, "muda as flechas presas no corpo"),
    "is_gliding": _m([], BOOL, "rt::is_gliding(&*h, {s})", doc="está planando de élitro"),
    "is_climbing": _m([], BOOL, "rt::is_climbing(&*h, {s})", doc="está subindo escada, cipó ou andaime"),
    "last_attacker": _m([], ENT, "rt::last_attacker(&*h, {s})", doc="quem bateu nela por último (ou nil)"),
    "knockback": _m([Arg("forca", NUM), Arg("de", PT)], UNIT, "rt::knockback(h, {s}, {0}, {1})", True,
                    "empurrão de golpe para longe do ponto (0.4 = golpe normal; respeita resistência a repulsão)"),
    "is_tamed": _m([], BOOL, "rt::is_tamed(&*h, {s})", doc="é um animal domado"),
    "owner": _m([], ENT, "rt::owner(&*h, {s})", doc="dono (animal domado, flecha, projétil) ou nil"),
    "uuid": _m([], STR, "rt::uuid(h, {s})", doc='identificador fixo da entidade, ex.: "1f3a...-..." (não muda ao recarregar)'),
    "set_no_ai": _m([Arg("ligado", BOOL)], UNIT, "rt::set_no_ai(h, {s}, {0})", True,
                    "desliga a IA do mob (fica parado como estátua; :move_to não anda enquanto ligado)"),
    # ---- 1.3.0 ----
    "set_block_property": _m([Arg("ponto", PT), Arg("propriedade", STR), Arg("valor", STR)], BOOL,
                             "rt::set_block_property(h, {s}, {0}, &{1}, &{2})", True,
                             'muda uma propriedade do bloco (ex.: "open" para "true"); true se mudou',
                             exemplo='jogador:set_block_property(vec(10, 64, 5), "open", "true")'),
    "rotate_block": _m([Arg("ponto", PT)], BOOL, "rt::rotate_block(h, {s}, {0})", True,
                       "gira o bloco 90° no sentido horário (blocos com \"facing\" na horizontal); true se girou"),
    "facing": _m([], STR, "rt::facing(&*h, {s})", doc='para que lado olha: "north", "south", "east" ou "west"'),
    "is_powered": _m([Arg("ponto", PT)], BOOL, "rt::is_powered(&*h, {s}, {0})",
                     doc="o bloco recebe sinal de redstone de algum vizinho"),
    "redstone_power": _m([Arg("ponto", PT)], NUM, "rt::redstone_power(&*h, {s}, {0})",
                         doc="força do sinal de redstone mais forte que chega ao ponto (0 a 15)"),
    "is_air": _m([Arg("ponto", PT)], BOOL, "rt::is_air(&*h, {s}, {0})", doc="o ponto está vazio (ar)"),
    "play_sound_at": _m([Arg("ponto", PT), Arg("som", STR), Arg("volume", NUM, "1.0_f64"), Arg("tom", NUM, "1.0_f64")],
                        UNIT, "rt::play_sound_at(h, {s}, {0}, &{1}, {2}, {3})", True,
                        "toca um som num ponto do mundo (quem está perto ouve)",
                        exemplo='mob:play_sound_at(vec(10, 64, 5), "minecraft:block.note_block.bell")'),
    "fall_block": _m([Arg("ponto", PT)], BOOL, "rt::fall_block(h, {s}, {0})", True,
                     "faz o bloco do ponto cair como areia; true se caiu"),
    "light_level": _m([Arg("ponto", PT)], NUM, "rt::light_level(&*h, {s}, {0})",
                      doc="luz no ponto (0 a 15): a maior entre a de blocos e a do céu, sem contar a hora do dia"),
    "held_damage": _m([], NUM, "rt::held_damage(&*h, {s})", doc="quanto o item da mão principal já se gastou (0 = novo)"),
    "held_max_damage": _m([], NUM, "rt::held_max_damage(&*h, {s})",
                          doc="durabilidade total do item da mão principal (0 se ele não gasta)"),
    "held_name": _m([], STR, "rt::held_name(&*h, {s})",
                    doc='nome dado ao item da mão principal (bigorna ou :set_held_name); "" se não tem'),
    "set_held_name": _m([Arg("nome", STR)], UNIT, "rt::set_held_name(h, {s}, &{0})", True,
                        'dá um nome ao item da mão principal ("" tira o nome)'),
    "repair_held": _m([Arg("quanto", NUM)], UNIT, "rt::repair_held(h, {s}, {0})", True,
                      "conserta o item da mão principal em tantos pontos de durabilidade"),
    "distance_to": _m([Arg("ponto", PT)], NUM, "rt::distance_to(&*h, {s}, {0})", doc="distância até um ponto"),
    "biome_at": _m([Arg("ponto", PT)], STR, "rt::biome_at(&*h, {s}, {0})", doc='bioma de um ponto, ex.: "minecraft:desert"'),
    "xp_progress": _m([], NUM, "rt::xp_progress(&*h, {s})", doc="quanto da barra de experiência está cheia (0 a 1)"),
    "is_moving": _m([], BOOL, "rt::is_moving(&*h, {s})", doc="está andando na horizontal"),
    "sit": _m([Arg("ponto", PT)], BOOL, "crate::sm_bloco::sit_at(h, {s}, {0})", True,
              "senta num bloco com seat (como tocar nele); true se sentou",
              exemplo="jogador:sit(vec(10, 64, 5))"),
    "is_seated": _m([], BOOL, "crate::sm_bloco::is_seated_ent(&*h, {s})", doc="está sentado num bloco com seat deste mod"),
}

# Conferidos no código (runtime.rs, foto.rs, core/screens): o script roda sempre no servidor; estes
# mandam algo para o cliente do jogador (tela, câmera, filtro, animação, quadro da foto).
CLIENTE = {
    "show_screen", "hide_screen", "flash", "show_text", "view_from", "view_reset", "play_animation",
    "stop_animation", "add_post_effect", "remove_post_effect", "clear_post_effects", "show_photo_list",
    "take_photo", "take_photo_into", "show_ui", "hide_ui", "set_ui_value", "set_ui_text", "show_boss_bar",
    "hide_boss_bar", "toast", "set_sidebar", "clear_sidebar",
}
# Conferidos no código: sem jogador, não fazem nada ou devolvem o valor neutro.
SO_JOGADOR = {
    "count_item", "item_cooldown", "gamemode", "food", "xp_level", "selected_slot", "tell", "set_food", "give_xp",
    "give", "action_bar", "set_item_cooldown", "take_item", "set_xp_level", "add_post_effect", "remove_post_effect",
    "clear_post_effects", "player_text", "set_player_text", "show_title", "set_spawnpoint", "clear_inventory",
    "set_gamemode", "is_creative", "is_spectator", "saturation", "set_saturation", "add_exhaustion", "xp_total",
    "is_flying", "set_can_fly", "set_selected_slot", "inventory_item", "show_screen", "hide_screen", "flash",
    "show_text", "view_from", "view_reset", "in_remote_view", "take_photo", "take_photo_into", "print_photo",
    "photo_list_take", "show_photo_list", "unstack_photo", "remove_photo_frames", "copy_photo", "edit_photo",
    "add_chromatic_layer", "show_ui", "hide_ui", "set_ui_value", "set_ui_text", "toast", "set_sidebar",
    "clear_sidebar", "xp_progress", "held_name", "set_held_name",
}
# Exemplos escritos à mão para o site (substituem o automático).
EXEMPLOS: dict[str, str] = {}
for _nome in CLIENTE | SO_JOGADOR | set(EXEMPLOS):
    METHODS[_nome] = replace(METHODS[_nome], cliente=_nome in CLIENTE, so_jogador=_nome in SO_JOGADOR,
                             exemplo=EXEMPLOS.get(_nome, ""))


# Métodos do próprio mob (só no 1º parâmetro do evento): usam o estado, não o mundo, e por isso
# valem também em on_hurt/on_attack.
STATE_METHODS = {
    "cooldown": ([Arg("nome", LITERAL), Arg("ticks", NUM)], BOOL,
                 "verdadeiro quando o tempo passou; já recomeça a contagem"),
    "age": ([], NUM, "ticks desde que o script começou a cuidar do mob"),
}

# Métodos de vec.
VEC_METHODS = {
    "length": ([], NUM, "rt::v_len({s})"),
    "normalize": ([], VEC, "rt::v_norm({s})"),
}

# Funções de texto: `texto:upper()` ou `string.upper(texto)`.
# nome -> (argumentos [(nome, tipo, padrão em Rust ou None)], retorno, Rust ({s} = o texto, {0}, {1} = args),
#          descrição, existe no Lua padrão?)
# Posições contam caracteres (como `#texto`), começam em 1 e aceitam negativos como no Lua.
STR_METHODS = {
    "len": ([], NUM, "(({s}).chars().count() as f64)", "quantos caracteres (o mesmo que #texto)", True),
    "upper": ([], STR, "({s}).to_uppercase()", "tudo em maiúsculas", True),
    "lower": ([], STR, "({s}).to_lowercase()", "tudo em minúsculas", True),
    "reverse": ([], STR, "({s}).chars().rev().collect::<String>()", "o texto de trás para frente", True),
    "sub": ([("i", NUM, None), ("j", NUM, "-1.0")], STR, "rt::s_sub(&{s}, {0}, {1})",
            "pedaço do caractere i ao j (negativo conta do fim: -1 é o último)", True),
    "rep": ([("n", NUM, None), ("sep", STR, "String::new()")], STR, "rt::s_rep(&{s}, {0}, &{1})",
            "o texto repetido n vezes, com sep entre as cópias", True),
    "gsub": ([("de", STR, None), ("para", STR, None)], STR, "({s}).replace(({0}).as_str(), ({1}).as_str())",
             "troca todas as ocorrências de `de` por `para` (texto literal, sem padrões do Lua; "
             "devolve só o texto, não a contagem)", True),
    "format": ([], STR, "", "string.format(\"%d de %s\", n, nome): %s %d %i %f %.2f %x %X %%, "
                            "com largura (%5d, %-8s, %05.1f); o formato precisa ser texto fixo", True),
    "replace": ([("de", STR, None), ("para", STR, None)], STR, "({s}).replace(({0}).as_str(), ({1}).as_str())",
                "troca todas as ocorrências de `de` por `para` (sempre literal)", False),
    "contains": ([("parte", STR, None)], BOOL, "({s}).contains(({0}).as_str())", "o texto contém `parte`?", False),
    "starts_with": ([("inicio", STR, None)], BOOL, "({s}).starts_with(({0}).as_str())", "começa com `inicio`?", False),
    "ends_with": ([("fim", STR, None)], BOOL, "({s}).ends_with(({0}).as_str())", "termina com `fim`?", False),
    "position": ([("parte", STR, None), ("de", NUM, "1.0")], NUM, "rt::s_position(&{s}, &{0}, {1})",
                 "posição de `parte` a partir do caractere `de`; 0 se não achar", False),
    "trim": ([], STR, "({s}).trim().to_string()", "sem espaços no começo e no fim", False),
    "is_number": ([], BOOL, "rt::s_number(&{s}).is_some()", "o texto é um número? (para usar antes de tonumber)", False),
}

# ---------------------------------------------------------------- funções globais

MATH_1 = {"floor": "floor", "ceil": "ceil", "abs": "abs", "sqrt": "sqrt", "sin": "sin", "cos": "cos",
          "tan": "tan", "exp": "exp", "log": "ln"}
MATH_CONST = {"pi": "std::f64::consts::PI", "huge": "f64::INFINITY"}

GLOBALS_DOC = {
    "print(...)": "escreve no log do jogo",
    "tostring(x)": "texto de qualquer valor",
    "tonumber(texto)": "número do texto (aceita 0x10 e espaços em volta); 0 se não for número (no Lua daria "
                       "nil): confira antes com texto:is_number()",
    "vec(x, y, z)": "uma posição/direção",
    "chance(p)": "verdadeiro com probabilidade p (0 a 1)",
    'call("funcao", entidade, ...)': "roda o run de uma função de behavior/func/ (só em eventos com acesso ao "
                                     "mundo)",
    "ipairs(lista)": "só em `for i, e in ipairs(lista) do`",
    'config("grupo.nome")': "valor de uma opção de behavior/conf/config.toml (toggle = booleano, range = número, "
                            "choice = nome da opção, color = \"#RRGGBB\")",
    "math.random() / math.random(n) / math.random(m, n)": "aleatório como no Lua",
    "math.floor/ceil/abs/sqrt/sin/cos/tan/exp/log(x)": "",
    "math.min/max(a, b, ...)": "",
    "math.atan(y [, x])": "",
    "math.pi, math.huge": "",
}

# Ids literais usados (partículas e efeitos precisam ser pedidos no register).
@dataclass
class Keys:
    particles: set = field(default_factory=set)
    effects: set = field(default_factory=set)
