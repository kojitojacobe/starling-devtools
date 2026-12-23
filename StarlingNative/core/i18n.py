"""Idioma das mensagens do compilador.

As mensagens ficam em português no código; aqui elas são traduzidas na hora de mostrar,
conforme o `starconfig.toml` (`error_language` e `log_language`). Uma mensagem sem tradução
no catálogo sai como está.
"""
from __future__ import annotations

import re
from functools import lru_cache

from .i18n_en import EN

IDIOMAS = ("pt", "en")

# Textos da linha de comando e do arquivo de log.
TEXTOS = {
    "recusada": ("Compilação recusada. Corrija os erros abaixo:", "Compilation refused. Fix the errors below:"),
    "aviso": ("Aviso", "Warning"),
    "gerado": ("Gerado", "Generated"),
    "log": ("Log", "Log"),
    "contrato": ("Contrato cumprido", "Contract fulfilled"),
    "contrato_conta": ("{} função(ões), {} condição(ões)", "{} function(s), {} condition(s)"),
    "erro_arquivo": ("Erro de arquivo", "File error"),
    "log_falhou": ("Não foi possível gravar o log", "Could not write the log"),
    "inicio": ("Início", "Start"),
    "entrada": ("Entrada", "Input"),
    "saida": ("Saída", "Output"),
    "status": ("Status", "Status"),
    "sucesso": ("sucesso", "success"),
    "falha_validacao": ("falha de validação", "validation failure"),
    "artefato": ("Artefato gerado", "Generated artifact"),
    "config": ("Configuração", "Configuration"),
    "depuracao": ("Depuração", "Debug"),
    "arquivos_pacote": ("Arquivos do .smod", "Files in the .smod"),
    "fontes_salvas": ("Código Rust gerado salvo em", "Generated Rust code saved in"),
    "tempo": ("Tempo de compilação", "Compile time"),
}


def texto(chave: str, idioma: str) -> str:
    pt, en = TEXTOS[chave]
    return en if idioma == "en" else pt


@lru_cache(maxsize=1)
def _modelos() -> list[tuple[re.Pattern[str], str, tuple[bool, ...]]]:
    saida = []
    # Os modelos com mais texto fixo primeiro: são os mais específicos.
    for pt in sorted(EN, key=lambda m: -len(m.replace("{}", ""))):
        pedacos = pt.split("{}")
        partes = [re.escape(p) for p in pedacos]
        # Valor entre aspas no modelo ('{}', "{}") é nome escrito pelo usuário: não se traduz.
        # O mesmo vale para o nome antes de uma anotação de tipo ("{}: {}" -> jogador: entity).
        citado = tuple((pedacos[i][-1:] in ("'", '"', "`") and pedacos[i + 1][:1] == pedacos[i][-1:])
                       or (pedacos[i + 1].startswith(": ") and i + 2 < len(pedacos) and pedacos[i + 1] == ": ")
                       for i in range(len(pedacos) - 1))
        saida.append((re.compile("(.*?)".join(partes), re.DOTALL), EN[pt], citado))
    return saida


# Os nomes de tipo e de argumento que aparecem dentro dos valores das mensagens.
VALORES = [
    ("; você quis dizer", "; did you mean"),
    (" (é um método: obj:", " (it is a method: obj:"), (" é um campo: obj.", " is a field: obj."),
    ("o campo ", "the field "), ("a constante ", "the constant "), ("o parâmetro ", "parameter "),
    ("o retorno de ", "the return of "), ("nenhum", "none"),
    (" (a pasta Inject/ virou scripts/)", " (the Inject/ folder became scripts/)"),
    ("nome de filtro de tela (texto literal)", "screen filter name (literal text)"),
    ("id de partícula (texto literal)", "particle id (literal text)"),
    ("id de efeito (texto literal)", "effect id (literal text)"),
    ("nome de tela (texto literal)", "screen name (literal text)"),
    ('cor "#RRGGBB" (texto literal)', 'color "#RRGGBB" (literal text)'),
    ("nome de gatilho de animação (texto literal)", "animation trigger name (literal text)"),
    ('mão: "main" ou "off" (texto literal)', 'hand: "main" or "off" (literal text)'),
    ("texto literal", "literal text"),
    ("número opcional", "optional number"),
    ("número", "number"), ("booleano", "boolean"), ("texto", "text"), ("entidade", "entity"),
    ("lista de ", "list of "), ("lista vazia", "empty list"), ("lista", "list"), ("fonte", "source"), ("nada", "nothing"), ("módulo", "module"),
    ("ponto", "point"), ("jogador", "player"), ("mão", "hand"), ("ou", "or"),
]


_PROTEGIDO = re.compile(r"'[^']*'|\"[^\"]*\"|`[^`]*`|\b[A-Za-z_]\w*(?=: )")


def _valor(v: str) -> str:
    """Traduz os fragmentos de `VALORES`, sem mexer em nomes escritos pelo usuário: o que está
    entre aspas e o nome antes de uma anotação de tipo (`jogador: entity`)."""
    pedacos, fim = [], 0
    for m in _PROTEGIDO.finditer(v):
        pedacos.append(_traduz_fragmentos(v[fim:m.start()]))
        pedacos.append(m.group(0))
        fim = m.end()
    pedacos.append(_traduz_fragmentos(v[fim:]))
    return "".join(pedacos)


def _traduz_fragmentos(v: str) -> str:
    for pt, en in VALORES:
        # limite de palavra só nas pontas que são letras ("o campo " pode vir colado no nome)
        antes = r"(?<![\w])" if pt[:1].isalnum() else ""
        depois = r"(?![\w])" if pt[-1:].isalnum() else ""
        v = re.sub(antes + re.escape(pt) + depois, en, v)
    return v


def traduzir(mensagem: str, idioma: str) -> str:
    if idioma != "en":
        return mensagem
    prefixo = ""
    # Erros de script vêm como "linha L, coluna C: mensagem".
    m = re.match(r"linha (\d+), coluna (\d+): (.*)", mensagem, re.DOTALL)
    if m:
        prefixo = f"line {m.group(1)}, column {m.group(2)}: "
        mensagem = m.group(3)
    for padrao, en, citado in _modelos():
        achou = padrao.fullmatch(mensagem)
        if achou:
            valores = iter(zip(achou.groups(), citado))
            def troca(_):
                valor, literal = next(valores)
                return valor if literal else _valor(valor)
            return prefixo + re.sub(r"\{\}", troca, en)
    return prefixo + mensagem
