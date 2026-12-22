"""Funções: código que não pertence a um mob (`behavior/func/<nome>.toml` + um script Lua).

    [func]
    script = "scripts/func/chuva.lua"   # caminho dentro de behavior/

    [[trigger]]
    type = "command"                    # /chuva forte 3
    command = "chuva"                   # pode ter palavras fixas: "boiled spawn"
    permission = 2                      # 0 todos, 2 precisa de cheats (padrão 0)
    args = [{ name = "modo", type = "word" }, { name = "vezes", type = "integer" }]

    [[trigger]]
    type = "use_item"                   # clique direito com o item
    item = "meumod:varinha"

    [[trigger]]
    type = "timer"                      # para cada jogador online, a cada `every` ticks
    every = 24000
    chance = 0.1

    [[trigger]]
    type = "join"                       # eventos do jogador: veja PLAYER_TRIGGERS

    [[trigger]]
    type = "call"                       # só por call("chuva", jogador) de outros scripts

O script tem `function run(jogador, ...)`: os parâmetros depois do jogador são os `args` do
comando (texto, número ou booleano). Nos outros gatilhos eles chegam vazios (0, "" ou false).
`call()` funciona sempre, com ou sem o gatilho "call". O estado (`vars`, `cooldown`) da função é
um só para o mundo todo.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import PurePosixPath

from ..diagnostics import Diagnostic
from ..script.api import BOOL, NUM, STR
from ..validation.common import diagnostic as _diag, expect_keys as _expect_keys, parse_toml as _parse_toml

NAME_RE = re.compile(r"^[a-z0-9_]{1,64}$")
COMMAND_RE = re.compile(r"^[a-z0-9_]+( [a-z0-9_]+)*$")
ITEM_RE = re.compile(r"^[a-z0-9_.-]+:[a-z0-9_./-]+$")
# Gatilhos que rodam a função para um jogador quando algo acontece com ele.
PLAYER_TRIGGERS = {
    "sleep": "deita na cama",
    "wake": "sai da cama",
    "join": "entra no mundo/servidor",
    "leave": "sai do mundo/servidor",
    "respawn": "renasce (depois de morrer ou de voltar do End)",
    "dimension": "muda de dimensão (portal, /tp)",
    "craft": "pega o resultado de uma receita na mesa de trabalho ou no inventário",
    "level_up": "sobe de nível de experiência",
    "advancement": "completa um avanço (conquista)",
    "toss": "joga um item fora (tecla de soltar ou arrastando para fora do inventário)",
    "chat": "manda uma mensagem no chat",
    "enchant": "encanta um item na mesa de encantamentos",
    "brew": "tira uma poção pronta do suporte de poções",
    "smith": "pega o resultado da mesa de ferraria",
    "anvil": "pega o resultado da bigorna (renomear, consertar, encantar)",
    "shear": "tosquia um mob (ovelha, vaca-cogumelo, golem de neve...)",
    "gamemode": "vai mudar de modo de jogo (`:gamemode()` ainda mostra o antigo)",
    "teleport": "é teleportado por `/tp` ou `/teleport`",
    "sprint": "começa a correr",
    "fly": "começa a voar (criativo ou espectador)",
    "elytra_boost": "usa um foguete enquanto plana com élitros",
    "riptide": "se lança com um tridente com Correnteza",
    "egg": "joga um ovo",
    "bucket_mob": "pega um mob com o balde (peixe, axolote, girino)",
    "open_container": "abre um menu com itens (baú, fornalha, aldeão, bancada...)",
    "pickup_xp": "toca numa orbe de experiência (antes de recebê-la)",
    "set_spawn": "vai mudar o ponto de renascimento (cama, âncora, `/spawnpoint`)",
    "swap_hands": "troca os itens das duas mãos",
    "name_entity": "dá nome a um mob com uma etiqueta",
    "recipe_unlock": "desbloqueia uma receita no livro de receitas",
    "mend": "o encantamento Remendo conserta um item com experiência",
    "bed_enter": "vai deitar numa cama (antes de `sleep`, que confere se dá para dormir)",
    "deep_sleep": "dorme 5 segundos seguidos (já conta para pular a noite)",
    "fish": "puxa a vara com um peixe fisgado (pega o que pescou)",
    "sign_book": "assina um livro",
    "pickup_item": "pega um item do chão",
    "pickup_arrow": "pega uma flecha do chão",
    "bucket_empty": "despeja um balde (água, lava, neve fofa, peixe)",
    "ignite_creeper": "acende um creeper com isqueiro ou bola de fogo",
    "place_hanging": "pendura uma moldura, quadro ou nó de laço",
    "sign_edit": "termina de escrever numa placa",
    "trade": "escolhe uma troca no menu do aldeão",
    "shield_disabled": "tem o escudo desativado por um golpe de machado",
    "hotbar": "troca de espaço na barra de itens",
    "xp_gain": "vai ganhar pontos de experiência",
    "armor_stand": "põe ou tira um item de um suporte de armadura",
    "unleash": "solta o laço de um mob",
    "lectern_book": "põe um livro num atril",
    "item_frame": "põe, gira, tira o item de uma moldura ou a quebra",
    "flower_pot": "planta algo num vaso de flor",
    "bow_draw": "começa a puxar o arco",
    # 1.1.0
    "stop_digging": "para de quebrar um bloco antes de ele quebrar",
    "creative_item": "pega ou põe um item pelo inventário do criativo",
    "grindstone": "pega o resultado do rebolo (tira encantamentos)",
    "advancement_step": "cumpre um critério de um avanço (um passo, não o avanço inteiro)",
    "swing": "golpeia com a mão (balança a arma), acertando ou não",
    "beacon": "escolhe os efeitos de um sinalizador",
    "item_cooldown": "um item entra em recarga (pérola do End, escudo, item com `:cooldown()`)",
    "lectern_page": "vira a página do livro de um atril",
    "loom": "escolhe um padrão no tear",
    "map": "preenche um mapa vazio",
    "open_sign": "abre uma placa para escrever",
    "pick_block": "pega um bloco ou mob com o botão do meio (escolher bloco)",
    "recipe_book": "clica numa receita do livro de receitas",
    "spectate": "passa a ver pelos olhos de um mob no modo espectador",
    "stonecutter": "escolhe uma receita no cortador de pedra",
    "lectern_take": "tira o livro de um atril",
    "end_gateway": "vai passar por um portal de passagem do End",
    "age_lock": "trava ou destrava o crescimento de um filhote com um dente-de-leão dourado",
    "level_down": "perde níveis de experiência (encantar, bigorna, comando)",
    "siege": "um cerco de zumbis começa perto de uma vila onde ele está",
    # 1.3.0
    "kill": "mata um mob ou outro jogador (quem leva o crédito pela morte)",
    "armor_hurt": "a armadura que ele veste vai perder durabilidade com um golpe",
    "feed": "alimenta um animal e ele entra no modo de procriar",
    "breed": "faz dois animais terem um filhote (antes de o filhote aparecer)",
    "food_change": "a barra de fome vai mudar (comer, ficar com fome, `:set_food`)",
    "close_container": "fecha um menu com itens (baú, fornalha, bancada...)",
    "tnt": "acende uma TNT (isqueiro, bola de fogo ou flecha com fogo)",
    "lightning": "faz cair um raio com um tridente com Canalização",
    "break_hanging": "quebra uma moldura ou um quadro",
    "world_loaded": "termina de carregar o mundo depois de entrar, renascer ou mudar de dimensão",
}
# Todos os gatilhos, com o que a documentação diz de cada um (docs/ é gerada daqui).
TRIGGER_DOCS = {
    "command": "um comando: `command`, `permission` (0 a 4) e `args` opcionais",
    "use_item": "clique direito com o item `item` na mão",
    "timer": "para cada jogador online, a cada `every` ticks (`chance` opcional, 0 a 1)",
    **PLAYER_TRIGGERS,
    "call": "só por `call(\"nome\", jogador)` de outros scripts (documenta a intenção)",
}
TRIGGER_TYPES = tuple(TRIGGER_DOCS)
# tipo do argumento no comando -> tipo no Lua
ARG_TYPES = {"word": STR, "string": STR, "text": STR, "integer": NUM, "number": NUM, "boolean": BOOL}


@dataclass
class Command:
    words: str
    permission: int
    args: list  # [(nome, tipo do comando)]

    @property
    def usage(self) -> str:
        return " ".join([self.words] + [f"<{n}:{t}>" for n, t in self.args])


@dataclass
class Func:
    name: str
    path: str
    script: str  # caminho completo no .star
    commands: list = field(default_factory=list)
    items: list = field(default_factory=list)
    timers: list = field(default_factory=list)  # [(every, chance)]
    player_triggers: set = field(default_factory=set)  # chaves de PLAYER_TRIGGERS
    arg_types: tuple = ()  # tipos Lua dos argumentos do run
    arg_names: tuple = ()


def compile_func(path: str, data: bytes, files: dict[str, bytes], errors: list[Diagnostic]) -> Func | None:
    name = PurePosixPath(path).stem
    if not NAME_RE.fullmatch(name):
        errors.append(_diag(path, "o nome do arquivo da função deve usar letras minúsculas, números e underscore"))
        return None
    doc = _parse_toml(data, path, errors)
    if not isinstance(doc, dict):
        return None
    _expect_keys(doc, {"func", "trigger"}, path, errors)
    head = doc.get("func")
    if not isinstance(head, dict):
        errors.append(_diag(path, "[func] obrigatório, com script = \"scripts/func/<nome>.lua\""))
        return None
    _expect_keys(head, {"script"}, path + " [func]", errors)
    script = head.get("script")
    if not isinstance(script, str) or not script.endswith(".lua"):
        errors.append(_diag(path, "[func].script deve ser o caminho de um .lua dentro de behavior/"))
        return None
    full = script if script.startswith("behavior/") else f"behavior/{script}"
    if not full.startswith("behavior/scripts/"):
        errors.append(_diag(path, "[func].script precisa estar em behavior/scripts/ (ex.: scripts/func/x.lua)"))
        return None
    if full not in files:
        errors.append(_diag(path, f"[func].script aponta para arquivo inexistente: {full}"))
        return None
    fn = Func(name, path, full)
    triggers = doc.get("trigger", [])
    if not isinstance(triggers, list) or not triggers:
        errors.append(_diag(path, f"declare pelo menos um [[trigger]] ({', '.join(TRIGGER_TYPES)})"))
        return fn
    for i, t in enumerate(triggers):
        where = f"{path} [[trigger]] #{i + 1}"
        if not isinstance(t, dict):
            errors.append(_diag(where, "precisa ser uma tabela"))
            continue
        kind = t.get("type")
        if kind == "command":
            _expect_keys(t, {"type", "command", "permission", "args"}, where, errors)
            words = t.get("command")
            if not isinstance(words, str) or not COMMAND_RE.fullmatch(words):
                errors.append(_diag(where, "command deve ser o nome do comando, sem barra (ex.: \"chuva\")"))
                continue
            perm = t.get("permission", 0)
            if isinstance(perm, bool) or not isinstance(perm, int) or not 0 <= perm <= 4:
                errors.append(_diag(where, "permission deve ser de 0 (todos) a 4"))
                perm = 0
            args = []
            raw = t.get("args", [])
            if not isinstance(raw, list):
                errors.append(_diag(where, "args deve ser uma lista [{ name = ..., type = ... }]"))
                raw = []
            for j, a in enumerate(raw):
                if not isinstance(a, dict) or not NAME_RE.fullmatch(str(a.get("name", ""))) \
                        or a.get("type") not in ARG_TYPES:
                    errors.append(_diag(where, f"args[{j}] precisa de name (minúsculas) e type: "
                                               f"{', '.join(ARG_TYPES)}"))
                    continue
                if a["type"] == "text" and j != len(raw) - 1:
                    errors.append(_diag(where, "um argumento do tipo text (o resto da linha) precisa ser o último"))
                args.append((a["name"], a["type"]))
            types = tuple(ARG_TYPES[t] for _, t in args)
            if args:
                if fn.arg_types and fn.arg_types != types:
                    errors.append(_diag(where, "todos os comandos com args de uma função precisam ter os mesmos "
                                               "tipos de argumento (eles viram os parâmetros do run)"))
                fn.arg_types, fn.arg_names = types, tuple(n for n, _ in args)
            fn.commands.append(Command(words, perm, args))
        elif kind == "use_item":
            _expect_keys(t, {"type", "item"}, where, errors)
            item = t.get("item")
            if not isinstance(item, str) or not ITEM_RE.fullmatch(item):
                errors.append(_diag(where, "item deve ser um id namespace:nome"))
                continue
            fn.items.append(item)
        elif kind == "timer":
            _expect_keys(t, {"type", "every", "chance"}, where, errors)
            every, chance = t.get("every"), t.get("chance", 1.0)
            if isinstance(every, bool) or not isinstance(every, int) or every < 1:
                errors.append(_diag(where, "every deve ser um inteiro de ticks >= 1 (20 = 1 segundo)"))
                continue
            if isinstance(chance, bool) or not isinstance(chance, (int, float)) or not 0 <= chance <= 1:
                errors.append(_diag(where, "chance deve ser um número de 0 a 1"))
                continue
            fn.timers.append((every, float(chance)))
        elif kind == "call":
            _expect_keys(t, {"type"}, where, errors)
        elif kind in PLAYER_TRIGGERS:
            _expect_keys(t, {"type"}, where, errors)
            fn.player_triggers.add(kind)
        else:
            errors.append(_diag(where, f"type deve ser um de: {', '.join(TRIGGER_TYPES)}"))
    return fn
