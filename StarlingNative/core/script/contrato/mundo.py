"""O jogo de mentira dos contratos: entidades que respondem o que o `with` mandou e anotam o que o script pediu.

- **Ações** (`mob:heal(2)`) são anotadas em `Mundo.chamadas`, para o `calls`. Algumas também mudam
  o que uma leitura seguinte responde: `set_x` muda `x`, `heal` muda `health`...
- **Leituras** respondem o valor do `with`, o que uma ação deixou ou um padrão simples (vida 20,
  perguntas de sim ou não = false). Sem nada disso, `SemValor`: o contrato nunca inventa um valor.
"""
from __future__ import annotations

import math

from ..api import BOOL, ENT, LIST, METHODS, NUM, STR, UNIT, VARIANT, VEC

JOGADOR = "minecraft:player"
# Valem para o mundo todo, não para uma entidade.
DO_MUNDO = {"time_of_day", "is_day", "is_night", "day", "game_time", "is_raining", "is_thundering", "rain_level",
            "difficulty", "is_hardcore", "sea_level", "seed", "min_y", "max_y", "world_spawn", "world_number",
            "block_number", "block_at", "block_property", "game_rule_on", "game_rule_number", "border_size",
            "border_center", "event_pos", "event_id", "event_value"}
# Dados salvos: antes da primeira gravação valem isto no jogo também.
SALVOS = {"world_number": 0.0, "entity_number": 0.0, "block_number": 0.0, "player_text": ""}
NULOS = {NUM: 0.0, STR: "", BOOL: False, VEC: (0.0, 0.0, 0.0), ENT: None, UNIT: None}


class SemValor(Exception):
    """O script leu algo que o contrato não disse quanto vale."""

    def __init__(self, leitura: str, linha: int, lista: bool = False):
        super().__init__(leitura)
        self.leitura = leitura
        self.linha = linha
        self.lista = lista


class Bicho:
    """Uma entidade de mentira."""

    __slots__ = ("nome", "tipo", "vars", "sabe", "esperas")

    def __init__(self, nome: str, tipo: str):
        self.nome = nome
        self.tipo = tipo
        self.vars: dict = {}
        self.sabe: dict = {}  # leitura -> {argumentos ou None (quaisquer): valor}
        self.esperas: dict[str, float] = {}  # :cooldown()


def salvo(v):
    """Os números salvos no mundo são inteiros (runtime.rs, numero_inteiro)."""
    if not isinstance(v, float):
        return v
    if not math.isfinite(v):
        return 0.0
    return float(max(-2**31, min(2**31 - 1, math.copysign(math.floor(abs(v) + 0.5), v))))


def _setters() -> dict[str, tuple[str, int]]:
    """set_x(chaves..., valor) -> (x, quantas chaves), quando existe a leitura x(chaves...) ou is_x."""
    saida = {}
    for nome, m in METHODS.items():
        if not nome.startswith("set_") or not m.write:
            continue
        for leitura in (nome[4:], "is_" + nome[4:]):
            r = METHODS.get(leitura)
            n = len(r.args) if r else 0
            if r and not r.write and len(m.args) > n and all(a.kind == b.kind for a, b in zip(r.args, m.args)) \
                    and (m.args[n].kind == r.returns or (m.args[n].kind == VARIANT and r.returns == STR)):
                saida[nome] = (leitura, n)
                break
    return saida


SETTERS = _setters()


class Mundo:
    def __init__(self):
        self.bichos: list[Bicho] = []
        self.sabe: dict = {}
        self.chamadas: list[tuple] = []  # [(Bicho, método, [args])]

    def novo(self, nome: str, tipo: str) -> Bicho:
        b = Bicho(nome, tipo)
        self.bichos.append(b)
        return b

    # ------------------------------------------------------------ o que cada um responde
    def ensinar(self, b: Bicho, metodo: str, args: tuple | None, valor) -> None:
        dono = self.sabe if metodo in DO_MUNDO else b.sabe
        if args is None:
            dono[metodo] = {}  # vale para quaisquer argumentos: esquece os de antes
        dono.setdefault(metodo, {})[args] = valor

    def lembrar(self, b: Bicho, metodo: str, args: tuple):
        """(sabe?, valor)"""
        respostas = (self.sabe if metodo in DO_MUNDO else b.sabe).get(metodo, {})
        for chave in (args, None):
            if chave in respostas:
                return True, respostas[chave]
        return False, None

    def ler(self, b: Bicho, metodo: str, args: tuple = (), linha: int = 0):
        sabe, v = self.lembrar(b, metodo, args)
        if sabe:
            return v
        conta = getattr(self, "_" + metodo, None)
        if conta is not None:
            return conta(b, *args)
        if metodo in SALVOS:
            return SALVOS[metodo]
        tipo = METHODS[metodo].returns
        if tipo == BOOL:
            return False
        if tipo == ENT and not args:
            return None
        raise SemValor(f"{b.nome}:{metodo}()", linha, tipo == LIST)

    # leituras calculadas
    def _max_health(self, b):
        return 20.0

    def _health(self, b):
        return self.ler(b, "max_health")

    def _is_alive(self, b):
        return self.ler(b, "health") > 0

    def _type(self, b):
        return b.tipo

    def _is_player(self, b):
        return self.ler(b, "type") == JOGADOR

    def _pos(self, b):
        return (0.0, 0.0, 0.0)

    def _eye_pos(self, b):
        x, y, z = self.ler(b, "pos")
        return (x, y + 1.62, z)

    def _on_ground(self, b):
        return True

    def _can_see(self, b, outra):
        return outra is not None

    def _time_of_day(self, b):
        return 1000.0

    def _is_day(self, b):
        sabe, noite = self.lembrar(b, "is_night", ())
        return not noite if sabe else self.ler(b, "time_of_day") < 12000.0

    def _is_night(self, b):
        return not self.ler(b, "is_day")

    def _distance(self, b, ponto):
        p = self.ler(ponto, "pos") if isinstance(ponto, Bicho) else ponto
        return math.inf if p is None else math.dist(self.ler(b, "pos"), p)

    _distance_to = _distance

    def _perto(self, centro, tipo: str, raio: float, fora=None) -> list:
        raio = max(0.0, min(128.0, raio))
        achados = [(math.dist(centro, self.ler(x, "pos")), i, x) for i, x in enumerate(self.bichos)
                   if x is not fora and self.ler(x, "is_alive")
                   and (tipo == "*" or self.ler(x, "type") == (JOGADOR if tipo == "player" else tipo))]
        return [x for d, _, x in sorted(achados, key=lambda t: t[:2]) if d <= raio]

    def _nearby(self, b, tipo, raio=16.0):
        return self._perto(self.ler(b, "pos"), tipo, raio, b)

    def _nearest(self, b, tipo, raio=16.0):
        return next(iter(self._nearby(b, tipo, raio)), None)

    def _passengers(self, b):
        """Quem disse estar montado nele: `with jogador:vehicle() = mob`."""
        return [x for x in self.bichos if x is not b and self.ler(x, "vehicle") is b]

    def _has_passengers(self, b):
        return bool(self.ler(b, "passengers"))

    def _players(self, b):
        return [x for x in self.bichos if self.ler(x, "is_player")]

    def _player_count(self, b):
        return float(len(self._players(b)))

    # ------------------------------------------------------------ o que o script pede
    def chamar(self, b: Bicho | None, metodo: str, args: list, linha: int):
        m = METHODS[metodo]
        if b is None:  # numa entidade nil nada acontece, como no jogo
            if metodo in ("distance", "distance_to"):
                return math.inf
            return [] if m.returns == LIST else metodo == "is_day" if m.returns == BOOL else NULOS[m.returns]
        if not m.write:
            return self.ler(b, metodo, tuple(args), linha)
        if metodo in ("attack",) and args[0] is None:
            return False
        self.chamadas.append((b, metodo, args))
        sabe, resposta = self.lembrar(b, metodo, tuple(args))
        if sabe and resposta is False:
            return False  # o contrato disse que esta ação não deu certo
        somado = self.efeito(b, metodo, args)
        if sabe:
            return resposta
        if somado is not None:
            return somado
        if m.returns == ENT:
            tipo = next((a for a in args if isinstance(a, str) and ":" in a), "?")
            novo = self.novo(metodo, tipo)
            onde = next((a for a in args if isinstance(a, tuple)), None)
            self.ensinar(novo, "pos", None, onde if onde is not None else self.ler(b, "pos"))
            return novo
        if m.returns == BOOL:
            return True
        if m.returns == UNIT:
            return None
        if getattr(self, "_" + metodo, None):
            return getattr(self, "_" + metodo)(b, *args)
        raise SemValor(f"{b.nome}:{metodo}()", linha, m.returns == LIST)

    def efeito(self, b: Bicho, metodo: str, args: list):
        """O que a ação muda nas leituras seguintes. Devolve um valor só nos add_*_number."""
        if metodo in SETTERS and len(args) > SETTERS[metodo][1]:
            leitura, n = SETTERS[metodo]
            valor = args[n]
            if leitura == "health":
                valor = max(0.0, min(valor, self.ler(b, "max_health")))
            elif leitura in SALVOS:
                valor = salvo(valor)
            self.ensinar(b, leitura, tuple(args[:n]) or None, valor)
        elif metodo.startswith("add_") and metodo[4:] in SALVOS:
            n = len(METHODS[metodo[4:]].args)
            novo = self.ler(b, metodo[4:], tuple(args[:n])) + salvo(args[n] if len(args) > n else 1.0)
            self.ensinar(b, metodo[4:], tuple(args[:n]), novo)
            return novo
        elif metodo == "heal":
            self.vida(b, max(0.0, args[0]))
        elif metodo == "hurt":
            self.vida(b, -max(0.0, args[0]))
        elif metodo == "attack":
            self.vida(args[0], -max(0.0, args[1]))
        elif metodo in ("kill", "remove"):
            self.ensinar(b, "health", None, 0.0)
        elif metodo == "ride" and args[0] is not None:
            self.ensinar(b, "vehicle", None, args[0])
        elif metodo == "dismount":
            self.ensinar(b, "vehicle", None, None)
        elif metodo == "teleport":
            p = args[0]
            if p is not None:
                self.ensinar(b, "pos", None, self.ler(p, "pos") if isinstance(p, Bicho) else p)
        elif metodo in ("add_tag", "remove_tag"):
            self.ensinar(b, "has_tag", (args[0],), metodo == "add_tag")
        elif metodo in ("add_effect", "remove_effect"):
            self.ensinar(b, "has_effect", (args[0],), metodo == "add_effect")
        elif metodo == "set_block" and args[0] is not None:
            self.ensinar(b, "block_at", (args[0],), args[1])
        return None

    def vida(self, b: Bicho, quanto: float) -> None:
        """Sem armadura, escudo nem invencibilidade: o contrato confere a decisão, não o combate do jogo."""
        self.ensinar(b, "health", None, max(0.0, min(self.ler(b, "health") + quanto, self.ler(b, "max_health"))))

    def esperar(self, b: Bicho, nome: str, ticks: float) -> bool:
        """mob:cooldown(nome, ticks), como rt::cooldown."""
        sabe, v = self.lembrar(b, "cooldown", (nome,))
        if sabe:
            return v
        idade = self.idade(b)
        if idade < b.esperas.get(nome, 0.0):
            return False
        b.esperas[nome] = idade + max(ticks, 0.0)
        return True

    def idade(self, b: Bicho) -> float:
        sabe, v = self.lembrar(b, "age", ())
        return v if sabe else 0.0


