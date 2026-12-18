"""`starconfig.toml`: a configuração do compilador para um starmod (como o tsconfig.json).

Fica na raiz do starmod, ao lado do manifest.toml. Todos os campos são opcionais:

    idioma_erros = "pt"     # idioma dos erros e avisos: "pt" ou "en"
    idioma_logs = "pt"      # idioma do terminal e do arquivo de log: "pt" ou "en"
    depuracao = false       # true: log() dos scripts funciona e o compilador mostra mais detalhes
    lua = "5.4"             # "5.4" (Lua 5.4 do StarlingNative) ou "5.4-unbreakable"
"""
from __future__ import annotations

from dataclasses import dataclass

from .diagnostics import Diagnostic
from .validation.common import diagnostic, expect_keys, parse_toml

PATH = "starconfig.toml"
VERSOES_LUA = ("5.4", "5.4-unbreakable")
IDIOMAS = ("pt", "en")


@dataclass
class StarConfig:
    idioma_erros: str = "pt"
    idioma_logs: str = "pt"
    depuracao: bool = False
    lua: str = "5.4"

    @property
    def unbreakable(self) -> bool:
        return self.lua == "5.4-unbreakable"


def ler(files: dict[str, bytes], errors: list[Diagnostic]) -> StarConfig:
    cfg = StarConfig()
    data = files.get(PATH)
    if data is None:
        return cfg
    t = parse_toml(data, PATH, errors)
    expect_keys(t, {"idioma_erros", "idioma_logs", "depuracao", "lua"}, PATH, errors)
    for campo in ("idioma_erros", "idioma_logs"):
        if campo in t:
            if t[campo] in IDIOMAS:
                setattr(cfg, campo, t[campo])
            else:
                errors.append(diagnostic(PATH, f"{campo} deve ser \"pt\" (português) ou \"en\" (inglês)"))
    if "depuracao" in t:
        if isinstance(t["depuracao"], bool):
            cfg.depuracao = t["depuracao"]
        else:
            errors.append(diagnostic(PATH, "depuracao deve ser true ou false"))
    if "lua" in t:
        if t["lua"] in VERSOES_LUA:
            cfg.lua = t["lua"]
        else:
            errors.append(diagnostic(PATH, "lua deve ser \"5.4\" ou \"5.4-unbreakable\""))
    return cfg


def idiomas_do_arquivo(files: dict[str, bytes]) -> StarConfig:
    """Lê só o que der, sem erros: para mostrar no idioma certo até os erros do próprio arquivo."""
    return ler(files, [])
