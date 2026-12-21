"""Cria um starmod inicial (pacote inicial), pronto para compilar.

Uso, de qualquer pasta:
    python3 novo_starmod.py meu_mod
    python3 novo_starmod.py meu_mod --nome "Meu Primeiro Mod" --autor "Kojito" --pasta ~/mods
    python3 novo_starmod.py meu_mod --sem-exemplos      # só manifest.toml e pastas vazias

Gera a pasta <pasta>/<id>/ com:
    manifest.toml                        # nome, versão, autor
    behavior/items/rubi.toml             # um item
    behavior/recipes/rubi.toml           # a receita do item
    behavior/scripts/items/rubi.lua      # o que o item faz ao clicar
    behavior/func/boas_vindas.toml       # uma função que roda ao entrar no mundo
    behavior/scripts/func/boas_vindas.lua
    assets/textures/item/rubi.png        # textura 16x16 gerada aqui
    LEIA-ME.md                           # o que é cada arquivo e o próximo passo

Depois: python3 empacotar_starmod.py <pasta>/<id>
Só usa a biblioteca padrão do Python (3.11+).
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
import zlib
from pathlib import Path

ID_RE = re.compile(r"^[a-z][a-z0-9_]{1,63}$")


def png_rubi() -> bytes:
    """PNG 16x16 de uma gema vermelha simples (sem bibliotecas externas)."""
    w = h = 16
    linhas = []
    for y in range(h):
        linha = bytearray([0])  # filtro "nenhum"
        for x in range(w):
            dx, dy = abs(x - 7.5), abs(y - 7.5)
            if dx + dy <= 7:
                brilho = 255 if (x < 7 and y < 7 and dx + dy > 3) else (200 if dx + dy < 5 else 150)
                linha += bytes([brilho, 30, 50 + (brilho - 150) // 2, 255])
            else:
                linha += bytes([0, 0, 0, 0])
        linhas.append(bytes(linha))

    def bloco(tipo: bytes, dados: bytes) -> bytes:
        return struct.pack(">I", len(dados)) + tipo + dados + struct.pack(">I", zlib.crc32(tipo + dados))

    return (b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + bloco(b"IDAT", zlib.compress(b"".join(linhas), 9)) + bloco(b"IEND", b""))


def arquivos(mod_id: str, nome: str, autor: str, exemplos: bool) -> dict[str, bytes | str]:
    f: dict[str, bytes | str] = {
        "manifest.toml": f'''format_version = 1
id = "{mod_id}"
name = "{nome}"
version = "0.1.0"
description = "Meu primeiro starmod."
author = "{autor}"
uses_geckolib = false
''',
        "starconfig.toml": '''# Como o compilador trata este starmod (todos os campos são opcionais).
error_language = "pt"   # "pt" ou "en"
log_language = "pt"     # "pt" ou "en"
debug = false           # true: mais detalhes e log() nos scripts
lua = "5.4"             # "5.4" ou "5.4-unbreakable" (tipos e classes)
''',
    }
    if not exemplos:
        for pasta in ("behavior/items", "behavior/recipes", "behavior/scripts/items", "behavior/func",
                      "assets/textures/item"):
            f[f"{pasta}/.gitkeep"] = ""
        return f
    f.update({
        "behavior/items/rubi.toml": '''# Um item novo. "template" diz em qual item vanilla ele se baseia.
id = "rubi"
name = "Rubi"
template = "minecraft:diamond"
max_stack_size = 64
rarity = "uncommon"
texture = "assets/textures/item/rubi.png"
''',
        "behavior/recipes/rubi.toml": f'''# Receita: 4 pó de redstone em volta de 1 esmeralda dá 1 rubi.
id = "rubi"
type = "shaped"
pattern = [" R ", "RER", " R "]
result = "{mod_id}:rubi"

[ingredients]
R = "minecraft:redstone"
E = "minecraft:emerald"
''',
        "behavior/scripts/items/rubi.lua": '''-- O que o Rubi faz. O nome do arquivo é o id do item.
-- on_use roda no clique direito; devolver true consome o clique.
function on_use(jogador)
  if jogador:cooldown("cura", 100) then      -- 100 ticks = 5 segundos
    jogador:heal(4)                           -- 4 pontos = 2 corações
    jogador:play_sound("minecraft:block.amethyst_block.chime")
    jogador:action_bar("O rubi brilha e te cura!")
    return true
  end
  jogador:action_bar("O rubi ainda está recarregando...")
  return false
end
''',
        "behavior/func/boas_vindas.toml": '''# Uma função: roda o run() do script quando o gatilho acontece.
[func]
script = "scripts/func/boas_vindas.lua"

[[trigger]]
type = "join"          # quando o jogador entra no mundo
''',
        "behavior/scripts/func/boas_vindas.lua": f'''function run(jogador)
  jogador:tell("Bem-vindo, " .. jogador:name() .. "! O mod {nome} está ativo.")
end
''',
        "assets/textures/item/rubi.png": png_rubi(),
    })
    f["LEIA-ME.md"] = f'''# {nome}

Starmod criado pelo `novo_starmod.py`. Edite à vontade.

| Arquivo | O que é |
|---|---|
| `manifest.toml` | nome, versão e autor do mod (o `id` não pode mudar depois de publicado) |
| `starconfig.toml` | como o compilador trata o mod: idioma dos erros, depuração e versão do Lua |
| `behavior/items/rubi.toml` | o item Rubi |
| `behavior/recipes/rubi.toml` | a receita do Rubi |
| `behavior/scripts/items/rubi.lua` | o Rubi cura ao clicar com o botão direito |
| `behavior/func/boas_vindas.toml` + `scripts/func/boas_vindas.lua` | mensagem ao entrar no mundo |
| `assets/textures/item/rubi.png` | textura 16x16 do Rubi |

Para compilar:

```sh
python3 <DevTools>/StarlingNative/ferramentas/empacotar_starmod.py {mod_id}
```

Documentação: `DevTools/StarlingNative/docs/` (comece por `01-comecando/`).
'''
    return f


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cria um starmod inicial pronto para compilar.")
    ap.add_argument("id", help="id do mod: letras minúsculas, números e _ (ex.: meu_mod)")
    ap.add_argument("--nome", help="nome que aparece no jogo (padrão: o id)")
    ap.add_argument("--autor", default="Eu", help="seu nome")
    ap.add_argument("--pasta", type=Path, default=Path("."), help="onde criar (padrão: pasta atual)")
    ap.add_argument("--sem-exemplos", action="store_true", help="cria só o manifest e as pastas")
    a = ap.parse_args(argv)
    if not ID_RE.match(a.id):
        print(f"id inválido {a.id!r}: use 2 a 64 letras minúsculas, números ou _, começando por letra",
              file=sys.stderr)
        return 1
    destino = a.pasta.expanduser() / a.id
    if destino.exists() and any(destino.iterdir()):
        print(f"{destino} já existe e não está vazia; escolha outro id ou outra --pasta", file=sys.stderr)
        return 1
    nome = (a.nome or a.id).replace('"', "'")
    autor = a.autor.replace('"', "'")
    for rel, conteudo in arquivos(a.id, nome, autor, not a.sem_exemplos).items():
        p = destino / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(conteudo, bytes):
            p.write_bytes(conteudo)
        else:
            p.write_text(conteudo, encoding="utf-8")
    print(f"Criado: {destino}")
    print(f"Próximo passo: python3 {Path(__file__).with_name('empacotar_starmod.py')} {destino}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
