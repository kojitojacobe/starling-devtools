"""Um bloco do .target contra a função, o método ou o evento dele: confere os tipos, roda e compara."""
from __future__ import annotations

import zlib
from dataclasses import fields, is_dataclass

from .. import api
from ..api import BOOL, ENT, FONTE, FORM_VALUES, ID, LIST, METHODS, NIL, SELF, STATE_METHODS, UNIT
from ..gerador.comum import UI_TYPES, Ctx, Var
from ..gerador.listas import e_lista
from ..lexer import ScriptError
from ..parser import Call, Field, Function, Method, Name, Nil, Node, Str
from . import entradas, trocas
from .avaliador import Avaliador, Objeto, Pesado, copia, iguais
from .leitor import Bloco, Chamou, Exemplo, Regra, When, With
from .mundo import JOGADOR, Bicho, Mundo, SemValor

TIPOS_DE_ENTRADA = ("number", "string", "boolean", "vec")
ENTIDADES = (SELF, ENT, ID)
VEZES_COM_SORTE = 50  # uma condição de função que usa math.random/chance precisa valer sempre
MAX_AVISOS = 3
MAX_CHAMADAS = 6  # quantas ações a mensagem de erro mostra
MAX_PASSOS = 300_000  # por contrato (uns 3 s no pior caso); a procura de fraqueza ganha outro tanto


class Contrato:
    def __init__(self, compiler, bloco: Bloco):
        self.c = compiler
        self.b = bloco
        self.erros: list[ScriptError] = []
        self.avisos: list[ScriptError] = []
        self.condicoes = sum(isinstance(i, (Exemplo, Regra)) for i in bloco.itens)
        self.evento = None if bloco.classe else compiler.events.get(bloco.funcao)

    def err(self, no, mensagem: str) -> ScriptError:
        return ScriptError(no.line, no.col, mensagem)

    # ------------------------------------------------------------ a função e os parâmetros
    def funcao(self) -> Function:
        b, c = self.b, self.c
        if b.classe is None:
            f = c.functions.get(b.funcao)
            if f is None:
                raise self.err(b, f"o script não tem a função '{b.funcao}' (funções: "
                                  f"{', '.join(c.functions) or 'nenhuma'})")
            params = f.params
        else:
            if b.classe not in c.classes:
                raise self.err(b, f"o script não tem a classe '{b.classe}' (classes: {', '.join(c.classes) or 'nenhuma'})")
            f = c.classes[b.classe].methods.get(b.funcao)
            if f is None:
                tem = ", ".join(c.classes[b.classe].methods) or "nenhum"
                raise self.err(b, f"{b.classe} não tem o método '{b.funcao}' (métodos: {tem})")
            params = f.params[1:]
        if b.params != params:
            raise self.err(b, f"os parâmetros de '{b.nome}' no script são ({', '.join(params)}), não "
                              f"({', '.join(b.params)})")
        if "result" in params or "self" in b.params:
            raise self.err(b, "num contrato, result é o que a função devolve e self é o objeto; dê outro nome ao "
                              "parâmetro no script")
        return f

    def ler_params(self) -> None:
        """self.tipos: nome -> tipo; self.valores: os que vão entre parênteses (o resto são entidades e a fonte)."""
        c, b = self.c, self.b
        if self.evento:
            tipos = list(self.evento.params[:len(b.params)])
        else:
            tipos = c.declared_types(self.f, b.classe)[1 if b.classe else 0:]
        for nome, tipo in zip(b.params, tipos):
            if tipo == FORM_VALUES:
                raise self.err(b, "o contrato não consegue criar os values de um menu; separe a conta numa local "
                                  "function e ponha o contrato nela")
            if tipo in UI_TYPES:
                raise self.err(b, "scripts de interface ainda não têm contrato de eventos; separe a conta numa "
                                  "local function e ponha o contrato nela")
            base = tipo
            while e_lista(base):
                base = c.item_de(base)
            if base == LIST or base in c.classes or base != tipo and base == ENT:
                raise self.err(b, f"o contrato não consegue criar o parâmetro '{nome}: {c.word(tipo)}'; use "
                                  f"{', '.join(TIPOS_DE_ENTRADA)}, entity ou damage_source")
        self.tipos = dict(zip(b.params, tipos))
        self.valores = [n for n, t in self.tipos.items() if t not in ENTIDADES and t != FONTE]

    # ------------------------------------------------------------ tipos das condições
    def compilar(self, no, escopo: dict, f):
        """Usa o próprio compilador para conferir um pedaço do contrato, com os mesmos erros de um script."""
        ctx = Ctx(True, None, False, scopes=[{n: Var(t, "x") for n, t in escopo.items()}])
        try:
            return f(ctx)
        finally:
            self.c.errors.clear()

    def tipo(self, expr, escopo: dict) -> str:
        acao = self.acao_dentro(expr)
        if acao is not None:
            raise self.err(acao, f":{acao.name}() muda o jogo; numa condição só valem leituras. Para conferir que o "
                                 f"script chamou, use calls")
        return self.compilar(expr, escopo, lambda ctx: self.c.value(expr, ctx)[1])

    def acao_dentro(self, no):
        if isinstance(no, (list, tuple)):
            return next((a for x in no if (a := self.acao_dentro(x)) is not None), None)
        if not (isinstance(no, Node) and is_dataclass(no)):
            return None
        if isinstance(no, Method) and (no.name == "cooldown" or no.name in METHODS and METHODS[no.name].write):
            return no
        return next((a for f in fields(no) if (a := self.acao_dentro(getattr(no, f.name))) is not None), None)

    def conferir_tipos(self) -> None:
        c, b = self.c, self.b
        ret = c.type_of(self.f.ret_type, "result") if self.f.ret_type else UNIT
        # Nas condições o mundo está sempre à mão, mesmo num evento que roda sem ele.
        antes = {n: ENT if t == ID else t for n, t in self.tipos.items()}
        if b.classe:
            antes["self"] = b.classe
        depois = dict(antes, **({"result": ret} if ret != UNIT else {}))
        for i in b.itens:
            if isinstance(i, With):
                for alvo, valor in i.valores:
                    novo = self.conferir_with(alvo, valor, antes)
                    if novo:
                        antes[novo] = depois[novo] = ENT
            elif isinstance(i, When):
                self.logico(i.cond, antes)
            else:
                if isinstance(i, Exemplo):
                    self.conferir_entradas(i)
                    if i.compara and ret == UNIT:
                        raise self.err(i, f"'{b.nome}' não devolve valor, então não há resultado para comparar; use "
                                          "then com self.campo, mob.vars.nome ou mob:health(), ou calls")
                if isinstance(i.cond, Chamou):
                    self.conferir_chamou(i.cond, depois)
                else:
                    self.logico(i.cond, depois)

    def conferir_entradas(self, i: Exemplo) -> None:
        if len(i.args) != len(self.valores):
            entre = f"({', '.join(self.valores)})"
            if len(self.valores) != len(self.b.params):
                raise self.err(i, f"os valores entre parênteses são {entre}; entidades e a fonte de dano ficam de "
                                  "fora, e se descrevem com with")
            raise self.err(i, f"'{self.b.nome}' recebe {len(self.valores)} argumento(s), não {len(i.args)}")
        for nome, arg in zip(self.valores, i.args):
            tem = self.tipo(arg, {})
            if not self.c.fits(self.tipos[nome], tem):
                raise self.err(arg, f"'{nome}' de '{self.b.nome}' é {self.c.word(self.tipos[nome])}, não "
                                    f"{self.c.word(tem)}")

    def conferir_with(self, alvo, valor, escopo: dict) -> str | None:
        """Confere `alvo = valor`; devolve o nome quando a linha cria uma entidade."""
        c, b = self.c, self.b
        if isinstance(alvo, Name):
            campo = b.classe and alvo.name in c.classes[b.classe].fields
            if not campo and self.cria_entidade(valor):
                if alvo.name in self.valores or alvo.name in c.consts or alvo.name in ("self", "result"):
                    raise self.err(alvo, f"'{alvo.name}' já tem outro sentido neste contrato; escolha outro nome")
                return alvo.name
            if escopo.get(alvo.name) in ENTIDADES and isinstance(valor, Nil):
                return None
            if not b.classe:
                raise self.err(alvo, 'with aceita nome = entity("minecraft:bee"), mob:health() = 5, mob.vars.nome = 1 '
                                     "e fonte.attacker = nome")
            quer = c.class_field(b.classe, alvo.name, alvo)
        elif isinstance(alvo, Method):
            quem = self.tipo(alvo.obj, escopo)
            if quem != ENT:
                raise self.err(alvo, "em with, só entidades têm métodos, ex.: mob:health() = 5")
            m = METHODS.get(alvo.name)
            if m is None and alvo.name not in STATE_METHODS:
                raise self.err(alvo, f"método desconhecido :{alvo.name}()" + c.suggest(alvo.name))
            quer = STATE_METHODS[alvo.name][1] if m is None else m.returns
            if quer in (UNIT, LIST):
                raise self.err(alvo, f":{alvo.name}() não tem um valor que o contrato possa escolher")
            maximo = 1 if m is None else len(m.args)
            if len(alvo.args) > maximo:
                raise self.err(alvo, f":{alvo.name}() recebe até {maximo} argumento(s) aqui")
            for a in alvo.args:
                self.tipo(a, escopo)
        elif isinstance(alvo, Field):
            quer = self.tipo(alvo, escopo)
            dono = alvo.obj
            if not (isinstance(dono, Field) and dono.name == "vars") and self.tipo(dono, escopo) == api.VEC:
                raise self.err(alvo, "dê a posição inteira: = vec(x, y, z)")
        else:
            raise self.err(alvo, 'with aceita nome = entity("minecraft:bee"), mob:health() = 5, mob.vars.nome = 1 '
                                 "e fonte.attacker = nome")
        tem = self.tipo(valor, escopo)
        if not c.fits(quer, tem) and not (quer == ID and tem in (ENT, NIL)):
            raise self.err(valor, f"{entradas.como_escrito(alvo)} é {c.word(quer)}, não {c.word(tem)}")
        return None

    @staticmethod
    def cria_entidade(valor) -> bool:
        return (isinstance(valor, Call) and isinstance(valor.func, Name) and valor.func.name == "entity"
                and len(valor.args) == 1 and isinstance(valor.args[0], Str))

    def conferir_chamou(self, i: Chamou, escopo: dict) -> None:
        c = self.c
        if escopo.get(i.quem) not in ENTIDADES:
            tem = ", ".join(n for n, t in escopo.items() if t in ENTIDADES) or "nenhuma"
            raise self.err(i, f"'{i.quem}' não é uma entidade deste contrato (entidades: {tem})")
        m = METHODS.get(i.metodo)
        if m is None:
            raise self.err(i, f"método desconhecido :{i.metodo}()" + c.suggest(i.metodo))
        if not m.write:
            raise self.err(i, f":{i.metodo}() só lê o jogo; calls confere ações, como mob:heal(2)")
        if len(i.args or []) > len(m.args):
            raise self.err(i, f":{i.metodo}() recebe até {len(m.args)} argumento(s): {c.signature(i.metodo)}")
        for arg, spec in zip(i.args or [], m.args):
            self.compilar(arg, escopo, lambda ctx: c.arg(arg, spec, i.metodo, ctx))

    def logico(self, cond, escopo: dict) -> None:
        tem = self.tipo(cond, escopo)
        if tem != BOOL:
            raise self.err(cond, f"a condição precisa dar true ou false, não {self.c.word(tem)}")

    # ------------------------------------------------------------ rodar
    def conferir(self) -> None:
        if not self.condicoes:
            raise self.err(self.b, f"o contrato de '{self.b.nome}' não tem nenhuma condição; escreva um exemplo "
                                   "ou uma regra always")
        # O mod já foi gerado; o que o contrato compila não pode acrescentar nada a ele.
        self.c.keys, self.c.modules, self.c.helpers = api.Keys(), set(), {}
        self.f = self.funcao()
        self.ler_params()
        self.conferir_tipos()
        self.av = Avaliador(self.c)
        self.semente = zlib.crc32(self.b.nome.encode())
        self.pesados = 0
        self.limite = MAX_PASSOS
        achados = entradas.literais([self.f.body, self.b.itens, [k.value for k in self.c.chunk.constants]], set())
        self.lista = list(entradas.gerar([self.c.word(self.tipos[n]) for n in self.valores], achados, self.semente))
        self.casos: dict[int, list] = {}  # índice do item -> entradas que cumprem os when acima dele
        atual = self.b
        try:
            for n, atual, com, quando in self.itens():
                if isinstance(atual, Regra):
                    self.casos[n] = self.filtrar(com, quando)
                    if not self.casos[n]:
                        raise self.err(atual, "nenhum valor testado cumpre o when; confira a condição")
            for n, atual, com, _ in self.itens():
                falha = self.testar(n, atual, com)
                if falha is not None:
                    self.erros.append(self.err(atual, f"'{self.b.nome}' não cumpre o contrato: {atual.texto}; "
                                                      f"com {self.entrada(falha[0])}, {self.saida(*falha[1:])}"))
        except SemValor as e:
            if e.lista:
                raise self.err(atual, f"o contrato ainda não sabe responder {e.leitura} (linha {e.linha} do script)")
            raise self.err(atual, f"o contrato precisa saber quanto vale {e.leitura} (linha {e.linha} do script); "
                                  f"escreva acima: with {e.leitura} = valor")
        if self.pesados:
            self.avisos.append(self.err(self.b, f"a função '{self.b.nome}' é pesada: {self.pesados} entrada(s) não "
                                                "foram testadas até o fim"))
        elif not self.erros and not self.av.usou_sorte:
            self.procurar_fraqueza()

    def itens(self):
        """(índice, exemplo ou regra, os with acima, os when acima)."""
        com, quando = [], []
        for n, i in enumerate(self.b.itens):
            if isinstance(i, With):
                com = com + i.valores
            elif isinstance(i, When):
                quando = quando + [i.cond]
            else:
                yield n, i, com, quando

    def montar(self, com: list, caso: tuple) -> dict:
        """O mundo antes da chamada: nome -> valor de tudo o que as condições enxergam."""
        mundo = self.av.mundo = Mundo()
        env = dict(zip(self.valores, map(copia, caso)))
        for nome, tipo in self.tipos.items():
            if tipo == FONTE:
                env[nome] = Objeto("damage_source", {"damage_type": "minecraft:generic", "attacker": None})
            elif tipo in ENTIDADES:
                proprio = tipo == SELF and self.c.script_type == "mob"
                env[nome] = mundo.novo(nome, self.c.kind if proprio else JOGADOR)
                if tipo == SELF and self.c.chunk.vars is not None:
                    env[nome].vars = {n: self.av.expr(v, []) for n, v, _, _ in self.c.chunk.vars.items}
        if self.b.classe:
            env["self"] = self.av.novo(self.b.classe)
        for alvo, valor in com:
            if isinstance(alvo, Name):
                if self.b.classe and alvo.name in env["self"].campos:
                    env["self"].campos[alvo.name] = self.av.expr(valor, [env])
                elif isinstance(valor, Nil):
                    if env[alvo.name] in mundo.bichos:
                        mundo.bichos.remove(env[alvo.name])
                    env[alvo.name] = None
                else:
                    if env.get(alvo.name) in mundo.bichos:
                        mundo.bichos.remove(env[alvo.name])
                    novo = mundo.novo(alvo.name, valor.args[0].value)
                    novo.vars = env[alvo.name].vars if env.get(alvo.name) is not None else {}
                    env[alvo.name] = novo
            elif isinstance(alvo, Method):
                dono = self.av.expr(alvo.obj, [env])
                if dono is None:
                    raise self.err(alvo, "esta entidade é nil; dê uma com nome = entity(\"...\")")
                args = tuple(self.av.expr(a, [env]) for a in alvo.args) or None
                mundo.ensinar(dono, alvo.name, args, self.av.expr(valor, [env]))
            else:
                self.av.campos(alvo.obj, [env])[alvo.name] = self.av.expr(valor, [env])
        return env

    def filtrar(self, com: list, quando: list) -> list:
        if not quando:
            return self.lista[:entradas.CASOS]
        saida = []
        for caso in self.lista:
            self.av.comecar(self.semente)
            env = [self.montar(com, caso)]
            if all(self.av.expr(q, env) for q in quando):
                saida.append(caso)
                if len(saida) == entradas.CASOS:
                    break
        return saida

    def rodar(self, caso: tuple, com: list, semente: int):
        """(o que a função devolveu, o mundo depois da chamada)."""
        self.av.comecar(semente)
        env = self.montar(com, caso)
        args = ([env["self"]] if self.b.classe else []) + [env[n] for n in self.b.params]
        return self.av.chamar(self.f, args), env

    def vale(self, cond, caso: tuple, r, env: dict) -> bool:
        self.av.folga = max([1.0] + [abs(v) for v in caso if isinstance(v, float)])
        try:
            if isinstance(cond, Chamou):
                return self.chamou(cond, env) != cond.nunca
            return self.av.expr(cond, [dict(env, result=r)])
        except TypeError:
            return False  # o evento não devolveu nada, e nil não se compara com <
        finally:
            self.av.folga = None

    def chamou(self, cond: Chamou, env: dict) -> bool:
        quer = None if cond.args is None else [self.av.expr(a, [env]) for a in cond.args]
        return any(b is env[cond.quem] and nome == cond.metodo and
                   (quer is None or len(quer) <= len(args) and all(iguais(x, y) or self.av.perto(x, y)
                                                                   for x, y in zip(quer, args)))
                   for b, nome, args in self.av.mundo.chamadas)

    def testar(self, n: int, item, com: list):
        """None se a condição é cumprida; senão (entrada mais simples que falha, resultado, mundo, ações)."""
        if isinstance(item, Exemplo):
            self.av.comecar(self.semente)
            caso = tuple(self.av.expr(a, []) for a in item.args)
            for vez in range(VEZES_COM_SORTE):
                try:
                    r, env = self.rodar(caso, com, self.semente + vez)
                except Pesado:
                    raise self.err(item, f"'{self.b.nome}' não termina com {self.entrada(caso)} (laço sem fim?)")
                if not self.vale(item.cond, caso, r, env):
                    return caso, r, env, self.av.mundo.chamadas
                if not self.av.usou_sorte:
                    break
            return None
        falhas = []
        casos = self.casos[n]
        for vez in range(max(len(casos), VEZES_COM_SORTE)):
            if vez >= len(casos) and not self.av.usou_sorte:
                break
            if self.av.total > self.limite:
                self.pesados += max(0, len(casos) - vez)
                break
            caso = casos[vez % len(casos)]
            try:
                r, env = self.rodar(caso, com, self.semente + vez)
                if not self.vale(item.cond, caso, r, env):
                    falhas.append((caso, r, env, self.av.mundo.chamadas))
            except Pesado:
                self.pesados += 1
        return min(falhas, key=lambda f: entradas.custo(f[0])) if falhas else None

    # ------------------------------------------------------------ contrato fraco
    def procurar_fraqueza(self) -> None:
        """Troca um operador por vez; se nada no contrato percebe e o resultado muda, avisa."""
        self.limite = self.av.total + MAX_PASSOS
        cenarios, quando = [], []  # [(item, with)]: cada conjunto diferente de with
        for _, item, com, quando in self.itens():
            if not cenarios or len(com) != len(cenarios[-1][1]):
                cenarios.append((item, com))
        achados = []
        try:
            prontos = []
            for item, com in cenarios:
                casos = self.filtrar(com, quando)
                prontos.append((item, com, casos, [self.foto(caso, com) for caso in casos]))
            for no, atributo, novo in trocas.achar(self.f.body):
                if self.av.total > self.limite:
                    break
                antes = getattr(no, atributo)
                with trocas.trocado(no, atributo, novo):
                    escapou = self.escapa(prontos)
                if escapou is not None:
                    achados.append((no, antes, novo, *escapou))
        except (Pesado, SemValor):
            return
        for no, antes, novo, item, caso in achados[:MAX_AVISOS]:
            if self.valores and not self.evento:
                aviso = self.err(self.b, f"contrato fraco: '{self.b.nome}' continuaria passando se, na linha {no.line} "
                                         f"do script, '{antes}' virasse '{novo}'; teste também a entrada "
                                         f"{self.entrada(caso)}")
            else:
                aviso = self.err(item, f"contrato fraco: '{self.b.nome}' continuaria passando se, na linha {no.line} "
                                       f"do script, '{antes}' virasse '{novo}'; confira mais do que acontece neste caso")
            self.avisos.append(aviso)
        if len(achados) > MAX_AVISOS:
            self.avisos.append(self.err(self.b, f"contrato fraco: '{self.b.nome}' deixa passar mais "
                                                f"{len(achados) - MAX_AVISOS} troca(s) como essas"))

    def escapa(self, prontos: list):
        """Com o código trocado: (item, entrada mais simples) em que algo muda sem o contrato perceber, ou None."""
        try:
            for n, item, com, _ in self.itens():
                if self.testar(n, item, com) is not None:
                    return None
            for item, com, casos, certos in prontos:
                mudou = [caso for caso, certo in zip(casos, certos) if self.foto(caso, com) != certo]
                if mudou and self.av.total <= self.limite:
                    return item, min(mudou, key=entradas.custo)
        except (Pesado, SemValor, ScriptError, TypeError, ValueError, AttributeError):
            pass  # a troca quebrou a função: qualquer teste perceberia
        return None

    def foto(self, caso: tuple, com: list) -> str:
        """Tudo o que a chamada deixou: resultado, objetos, mob.vars e ações, em texto, para comparar."""
        r, env = self.rodar(caso, com, self.semente)
        m = self.av.mundo
        return repr((_foto(r), [(n, _foto(v)) for n, v in env.items()], _foto(m.sabe),
                     [(b.nome, nome, _foto(args)) for b, nome, args in m.chamadas]))

    # ------------------------------------------------------------ mensagens
    def entrada(self, caso: tuple) -> str:
        return "(" + ", ".join(f"{n} = {entradas.escrever(v)}" for n, v in zip(self.valores, caso)) + ")"

    def saida(self, r, env: dict, chamadas: list) -> str:
        partes = [f"result = {entradas.escrever(r)}"] if self.f.ret_type else []
        if self.b.classe:
            partes += [f"self.{n} = {entradas.escrever(v)}" for n, v in env["self"].campos.items()]
        for nome, tipo in self.tipos.items():
            if tipo == SELF and env[nome] is not None:
                partes += [f"{nome}.vars.{n} = {entradas.escrever(v)}" for n, v in env[nome].vars.items()]
        if any(isinstance(v, Bicho) for v in env.values()) and (self.evento is None or self.evento.full):
            ditas = [f"{b.nome}:{nome}({', '.join(map(entradas.escrever, args))})" for b, nome, args in
                     chamadas[:MAX_CHAMADAS]] + (["..."] if len(chamadas) > MAX_CHAMADAS else [])
            partes.append(f"calls = [{', '.join(ditas)}]")
        return ", ".join(partes)


def _foto(v):
    if isinstance(v, float):
        return v + 0.0  # -0 e 0 são o mesmo número
    if isinstance(v, (list, tuple)):
        return [_foto(x) for x in v]
    if isinstance(v, dict):
        return sorted((repr(_foto(k)), _foto(x)) for k, x in v.items())
    if isinstance(v, Objeto):
        return v.classe, _foto({k: x.nome if isinstance(x, Bicho) else x for k, x in v.campos.items()})
    if isinstance(v, Bicho):
        def raso(d: dict) -> dict:
            return {k: x.nome if isinstance(x, Bicho) else raso(x) if isinstance(x, dict) else x for k, x in d.items()}
        return v.nome, _foto(raso(v.vars)), _foto(raso(v.sabe)), _foto(v.esperas)
    return v
