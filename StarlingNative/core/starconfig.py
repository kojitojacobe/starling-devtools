"""`starconfig.toml`: a configuração do compilador para um starmod (como o tsconfig.json).

Fica na raiz do starmod, ao lado do manifest.toml. Todos os campos são opcionais:

    error_language = "pt"   # idioma dos erros e avisos: "pt" ou "en"
    log_language = "pt"     # idioma do terminal e do arquivo de log: "pt" ou "en"
    debug = false           # true: log() dos scripts funciona e o compilador mostra mais detalhes
    lua = "5.4"             # "5.4" (Lua 5.4 do StarlingNative) ou "5.4-unbreakable"

Até a 1.1.0 as chaves eram idioma_erros, idioma_logs e depuracao: ainda funcionam, com um aviso.
"""
from __future__ import annotations

from dataclasses import dataclass

from .diagnostics import Diagnostic
from .validation.common import diagnostic, expect_keys, parse_toml

PATH = "starconfig.toml"
VERSOES_LUA = ("5.4", "5.4-unbreakable")
IDIOMAS = ("pt", "en")
# chave do arquivo -> (campo do StarConfig, nome antigo, de antes da 1.2.0)
CHAVES = {"error_language": ("idioma_erros", "idioma_erros"), "log_language": ("idioma_logs", "idioma_logs"),
          "debug": ("depuracao", "depuracao")}


@dataclass
class StarConfig:
    idioma_erros: str = "pt"
    idioma_logs: str = "pt"
    depuracao: bool = False
    lua: str = "5.4"

    @property
    def unbreakable(self) -> bool:
        return self.lua == "5.4-unbreakable"


def ler(files: dict[str, bytes], errors: list[Diagnostic], warnings: list[Diagnostic] | None = None) -> StarConfig:
    cfg = StarConfig()
    data = files.get(PATH)
    if data is None:
        return cfg
    t = parse_toml(data, PATH, errors)
    antigos = {velho for _, velho in CHAVES.values()}
    expect_keys(t, {*CHAVES, *antigos, "lua"}, PATH, errors)
    valores = {}
    for chave, (campo, velho) in CHAVES.items():
        if chave in t and velho in t:
            errors.append(diagnostic(PATH, f"{velho} e {chave} são a mesma opção: deixe só {chave}"))
        elif velho in t:
            if warnings is not None:
                warnings.append(diagnostic(PATH, f"{velho} mudou de nome: use {chave} (o nome antigo ainda funciona)"))
            valores[campo] = (velho, t[velho])
        elif chave in t:
            valores[campo] = (chave, t[chave])
    for campo in ("idioma_erros", "idioma_logs"):
        if campo in valores:
            nome, valor = valores[campo]
            if valor in IDIOMAS:
                setattr(cfg, campo, valor)
            else:
                errors.append(diagnostic(PATH, f"{nome} deve ser \"pt\" (português) ou \"en\" (inglês)"))
    if "depuracao" in valores:
        nome, valor = valores["depuracao"]
        if isinstance(valor, bool):
            cfg.depuracao = valor
        else:
            errors.append(diagnostic(PATH, f"{nome} deve ser true ou false"))
    if "lua" in t:
        if t["lua"] in VERSOES_LUA:
            cfg.lua = t["lua"]
        else:
            errors.append(diagnostic(PATH, "lua deve ser \"5.4\" ou \"5.4-unbreakable\""))
    return cfg


def idiomas_do_arquivo(files: dict[str, bytes]) -> StarConfig:
    """Lê só o que der, sem erros: para mostrar no idioma certo até os erros do próprio arquivo."""
    return ler(files, [])
