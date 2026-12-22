"""Leitor dos arquivos `.target`: o contrato das funções e eventos de um script.

    dano_final(base, armadura)
      when base >= 0 and armadura >= 0      -- quais entradas as regras testam
      (10, 3) == 7                          -- exemplo
      always result >= 0                    -- regra
    end

    Mago.gastar(custo)
      with mana = 100                       -- campos do objeto antes da chamada
      (30) == true
      always self.mana >= 0
    end

    on_tick(mob)
      with abelha = entity("minecraft:bee"), abelha:pos() = vec(1, 0, 0)
      with mob:health() = 5                 -- o que o script vai ler
      () calls mob:attack(abelha)           -- o que ele precisa mandar fazer
      () then mob.vars.raiva == 1           -- como as coisas ficam depois
      never calls mob:heal
    end

Cada condição ocupa uma linha (só continua na seguinte dentro de parênteses). As expressões são as
do Lua do StarlingNative, lidas pelo mesmo parser dos scripts.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from ..lexer import ScriptError, Token, tokenize
from ..parser import BinOp, Node, Name, Parser

COMPARACOES = ("==", "~=", "<", ">", "<=", ">=")


@dataclass
class With(Node):
    valores: list  # [(alvo, expr)]: o alvo é Name, Field ou Method, como o script lê


@dataclass
class When(Node):
    cond: Node


@dataclass
class Chamou(Node):
    """`calls mob:heal(2)` ou `never calls mob:heal`."""
    nunca: bool
    quem: str
    metodo: str
    args: list | None  # None: quaisquer


@dataclass
class Exemplo(Node):
    args: list
    cond: Node  # uma expressão ou Chamou
    compara: bool  # `(entradas) == resultado`
    texto: str


@dataclass
class Regra(Node):
    cond: Node
    texto: str


@dataclass
class Bloco(Node):
    classe: str | None
    funcao: str
    params: list
    itens: list = field(default_factory=list)

    @property
    def nome(self) -> str:
        return f"{self.classe}.{self.funcao}" if self.classe else self.funcao


def _linhas(tokens: list[Token]) -> list[list[Token]]:
    """Os tokens separados por linha; parênteses abertos juntam a linha seguinte."""
    saida: list[list[Token]] = []
    fundo = 0
    for t in tokens:
        if t.kind == "eof":
            break
        if not saida or (fundo <= 0 and t.line != saida[-1][-1].line):
            saida.append([])
            fundo = 0
        saida[-1].append(t)
        if t.kind == "symbol":
            fundo += (t.value == "(") - (t.value == ")")
    return saida


class _Linha(Parser):
    """O parser do Lua sobre uma linha só."""

    def __init__(self, tokens: list[Token], fonte: list[str]):
        fim = tokens[-1]
        super().__init__(tokens + [Token("eof", None, fim.line, fim.col + 1)], True)
        self.fonte = fonte

    @staticmethod
    def describe(t: Token) -> str:
        return "fim da linha" if t.kind == "eof" else Parser.describe(t)

    def fim(self) -> None:
        if not self.check("eof"):
            raise self.error(f"sobrou {self.describe(self.tok)} no fim da linha")

    def texto(self) -> str:
        """A condição como foi escrita, sem o comentário."""
        a, b = self.tokens[0], self.tokens[-2]
        pedacos = []
        for n in range(a.line, b.line + 1):
            linha = self.fonte[n - 1]
            fim = linha.find("--", b.col) if n == b.line else -1
            pedacos.append(linha[a.col - 1 if n == a.line else 0:fim if fim >= 0 else None].strip())
        return " ".join(pedacos)

    def cabecalho(self) -> Bloco:
        t = self.tok
        erro = "esperado o começo de um contrato: nome_da_funcao(parametros), Classe.metodo(parametros) ou on_evento(parametros)"
        if t.kind != "name":
            raise self.error(erro, t)
        nome, classe = self.name(), None
        if self.accept("symbol", "."):
            classe, nome = nome, self.name()
        if not self.accept("symbol", "("):
            raise self.error(erro)
        params = []
        if not self.check("symbol", ")"):
            params.append(self.name())
            while self.accept("symbol", ","):
                params.append(self.name())
        self.expect("symbol", ")")
        self.fim()
        return Bloco(t.line, t.col, classe, nome, params)

    def chamada(self) -> bool:
        """Está em `calls ...` ou `never calls ...`? (os dois podem ser nomes de variável fora daqui)"""
        t, depois = self.tok, self.peek()
        return t.kind == "name" and depois.kind == "name" and (t.value == "calls" or
                                                               (t.value, depois.value) == ("never", "calls"))

    def chamou(self) -> Chamou:
        nunca = self.tok.value == "never"
        self.pos += 2 if nunca else 1
        t = self.tok
        quem = self.name()
        self.expect("symbol", ":", what="':' e o método, ex.: calls mob:heal(2)")
        metodo = self.name()
        return Chamou(t.line, t.col, nunca, quem, metodo, self.call_args() if self.check("symbol", "(") else None)

    def item(self) -> Node:
        t = self.tok
        palavra = t.value if t.kind == "name" else None
        if palavra == "with":
            self.pos += 1
            valores = []
            while True:
                alvo = self.suffixed()
                self.expect("symbol", "=")
                valores.append((alvo, self.expr()))
                if not self.accept("symbol", ","):
                    break
            self.fim()
            return With(t.line, t.col, valores)
        if palavra == "when":
            self.pos += 1
            cond = self.expr()
            self.fim()
            return When(t.line, t.col, cond)
        if palavra == "always" or self.chamada():
            if palavra == "always":
                self.pos += 1
            cond = self.chamou() if self.chamada() else self.expr()
            self.fim()
            return Regra(t.line, t.col, cond, self.texto())
        if self.check("symbol", "("):
            args = self.call_args()
            op = self.tok
            compara = op.kind == "symbol" and op.value in COMPARACOES
            if self.chamada():
                cond = self.chamou()
            elif self.accept("keyword", "then"):
                cond = self.expr()
            elif compara:
                self.pos += 1
                cond = BinOp(op.line, op.col, op.value, Name(t.line, t.col, "result"), self.expr())
            else:
                raise self.error("depois das entradas vem ==, then ou calls: (10, 3) == 7")
            self.fim()
            return Exemplo(t.line, t.col, args, cond, compara, self.texto())
        raise self.error("num contrato só valem: (entradas) == resultado, always, never calls, when, with e end", t)


def ler(fonte: str) -> list[Bloco]:
    linhas_fonte = fonte.split("\n")
    blocos: list[Bloco] = []
    aberto: Bloco | None = None
    for tokens in _linhas(tokenize(fonte)):
        linha = _Linha(tokens, linhas_fonte)
        if aberto is None:
            aberto = linha.cabecalho()
        elif linha.accept("keyword", "end"):
            linha.fim()
            blocos.append(aberto)
            aberto = None
        else:
            aberto.itens.append(linha.item())
    if aberto is not None:
        raise ScriptError(aberto.line, aberto.col, f"falta o 'end' do contrato de '{aberto.nome}'")
    return blocos
