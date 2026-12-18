"""Leitor de tokens do StarlingNative Script (subconjunto de Lua 5.4)."""
from __future__ import annotations

from dataclasses import dataclass

KEYWORDS = {
    "and", "break", "do", "else", "elseif", "end", "false", "for", "function",
    "if", "in", "local", "nil", "not", "or", "repeat", "return", "then", "true",
    "until", "while",
}
# Palavras de Lua que o subconjunto não aceita: dão um erro claro em vez de "nome inesperado".
UNSUPPORTED = {"goto": "goto não é suportado"}

SYMBOLS = [
    "...", "..", "==", "~=", "<=", ">=", "//", "::",
    "+", "-", "*", "/", "%", "^", "#", "<", ">", "=", "(", ")", "{", "}",
    "[", "]", ";", ":", ",", ".",
]


class ScriptError(Exception):
    def __init__(self, line: int, col: int, message: str):
        super().__init__(message)
        self.line = line
        self.col = col
        self.message = message


@dataclass
class Token:
    kind: str  # name, number, string, keyword, symbol, eof
    value: object
    line: int
    col: int


def tokenize(source: str) -> list[Token]:
    tokens: list[Token] = []
    i, line, col = 0, 1, 1
    n = len(source)

    def advance(count: int) -> None:
        nonlocal i, line, col
        for _ in range(count):
            if source[i] == "\n":
                line += 1
                col = 1
            else:
                col += 1
            i += 1

    def long_bracket(start: int) -> int | None:
        """Nível de um colchete longo `[==[` em `start`, ou None."""
        if source[start] != "[":
            return None
        j = start + 1
        while j < n and source[j] == "=":
            j += 1
        return j - start - 1 if j < n and source[j] == "[" else None

    def read_long(level: int, what: str) -> str:
        sl, sc = line, col
        advance(level + 2)
        close = "]" + "=" * level + "]"
        end = source.find(close, i)
        if end < 0:
            raise ScriptError(sl, sc, f"{what} longo sem fechamento '{close}'")
        text = source[i:end]
        advance(end - i + len(close))
        return text[1:] if text.startswith("\n") else text

    while i < n:
        ch = source[i]
        if ch in " \t\r\n":
            advance(1)
            continue
        if source.startswith("--", i):
            advance(2)
            level = long_bracket(i) if i < n else None
            if level is not None:
                read_long(level, "comentário")
            else:
                while i < n and source[i] != "\n":
                    advance(1)
            continue
        sl, sc = line, col
        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (source[j].isalnum() or source[j] == "_"):
                j += 1
            word = source[i:j]
            advance(j - i)
            if word in UNSUPPORTED:
                raise ScriptError(sl, sc, UNSUPPORTED[word])
            tokens.append(Token("keyword" if word in KEYWORDS else "name", word, sl, sc))
            continue
        if ch.isdigit() or (ch == "." and i + 1 < n and source[i + 1].isdigit()):
            j = i
            if source.startswith(("0x", "0X"), i):
                j += 2
                while j < n and (source[j] in "0123456789abcdefABCDEF"):
                    j += 1
                text = source[i:j]
                value = float(int(text, 16)) if len(text) > 2 else None
            else:
                while j < n and (source[j].isdigit() or source[j] == "."):
                    j += 1
                if j < n and source[j] in "eE":
                    j += 1
                    if j < n and source[j] in "+-":
                        j += 1
                    while j < n and source[j].isdigit():
                        j += 1
                text = source[i:j]
                try:
                    value = float(text)
                except ValueError:
                    value = None
            if value is None or (j < n and (source[j].isalpha() or source[j] == "_")):
                raise ScriptError(sl, sc, f"número malformado: {source[i:j + 1]!r}")
            advance(j - i)
            tokens.append(Token("number", value, sl, sc))
            continue
        if ch in "\"'":
            quote = ch
            advance(1)
            out = []
            while True:
                if i >= n or source[i] == "\n":
                    raise ScriptError(sl, sc, "texto sem aspas de fechamento")
                c = source[i]
                if c == quote:
                    advance(1)
                    break
                if c == "\\":
                    if i + 1 >= n:
                        raise ScriptError(line, col, "barra invertida no fim do arquivo")
                    esc = source[i + 1]
                    table = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'", "0": "\0"}
                    if esc not in table:
                        raise ScriptError(line, col, f"escape não suportado: \\{esc}")
                    out.append(table[esc])
                    advance(2)
                    continue
                out.append(c)
                advance(1)
            tokens.append(Token("string", "".join(out), sl, sc))
            continue
        level = long_bracket(i)
        if level is not None:
            tokens.append(Token("string", read_long(level, "texto"), sl, sc))
            continue
        for sym in SYMBOLS:
            if source.startswith(sym, i):
                if sym in ("...", "::"):
                    raise ScriptError(sl, sc, f"'{sym}' não é suportado")
                advance(len(sym))
                tokens.append(Token("symbol", sym, sl, sc))
                break
        else:
            raise ScriptError(sl, sc, f"caractere inesperado: {ch!r}")
    tokens.append(Token("eof", None, line, col))
    return tokens
