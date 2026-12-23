"""Gera docs/04-referencia/ a partir das tabelas do compilador (core/).

Uso, na pasta do StarlingNative:
    python3 docs/gerar_referencia.py          # reescreve os arquivos
    python3 docs/gerar_referencia.py --check  # só confere (sai 1 se algo está velho)

Os arquivos de 04-referencia/ não são editados à mão: para mudar um método, evento ou
gatilho, mude core/script/api.py ou core/func/__init__.py e rode este script. O teste
`test_referencia_em_dia` falha se alguém esquecer.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from core.conf import LUA_TYPE  # noqa: E402
from core.func import (ARG_TYPES, GLOBAL_TRIGGERS, PLAYER_TRIGGERS, QUEUED_TRIGGERS, STATE_TRIGGERS,  # noqa: E402
                       TRIGGER_DOCS, WORLD_TRIGGERS)  # noqa: E402
from core.script import api  # noqa: E402

SAIDA = RAIZ / "docs" / "04-referencia"
AVISO = ("<!-- Gerado por docs/gerar_referencia.py a partir de core/. Não edite à mão: "
         "mude o core e rode o script. -->\n\n")


def _assinatura(nome: str, m: api.Method) -> str:
    args = ", ".join(f"{a.name}{'?' if a.default else ''}" for a in m.args)
    return f"`:{nome}({args})`"


def _padrao(rust: str) -> str:
    """Valor padrão de um argumento opcional, como o Lua mostraria."""
    if rust == "String::new()":
        return '""'
    texto = rust.replace("String::from(", "").rstrip(")")
    texto = re.sub(r"(-?\d+)\.0_f64\b", r"\1", texto).replace("_f64", "")
    if texto.startswith("[") and texto.endswith("]"):
        return "vec(" + texto[1:-1] + ")"
    return texto


def _metodos(escrita: bool) -> str:
    linhas = ["| Método | Devolve | O que faz |", "| --- | --- | --- |"]
    padroes = []
    for nome, m in api.METHODS.items():
        if m.write != escrita:
            continue
        linhas.append(f"| {_assinatura(nome, m)} | {m.returns} | {m.doc} |")
        opcionais = [f"{a.name} = {_padrao(a.default)}" for a in m.args if a.default]
        if opcionais:
            padroes.append(f"`:{nome}` {', '.join(opcionais)}")
    texto = "\n".join(linhas) + "\n"
    if padroes:
        texto += "\n`?` = opcional. Padrões: " + "; ".join(padroes) + ".\n"
    return texto


def metodos_leitura() -> str:
    return (AVISO + "# Métodos de entidade: leitura\n\n"
            "Leem o mundo sem mudar nada. Só valem em eventos **com acesso ao mundo** (veja\n"
            "[eventos.md](eventos.md)). `ponto` aceita uma entidade ou um `vec`. Numa entidade\n"
            "`nil`, devolvem o valor neutro (0, `false`, `\"\"`, `vec(0, 0, 0)`, `nil`).\n\n"
            + _metodos(False))


def metodos_acao() -> str:
    return (AVISO + "# Métodos de entidade: ações\n\n"
            "Mudam o mundo. Só valem em eventos **com acesso ao mundo**. Numa entidade `nil`\n"
            "não fazem nada. Ids de partícula e de efeito precisam ser escritos entre aspas no\n"
            "próprio método (o compilador pede essas chaves ao jogo no carregamento).\n\n"
            + _metodos(True))


def _tabela_eventos(eventos: dict) -> str:
    linhas = ["| Evento | Acesso ao mundo | Devolve | Quando |", "| --- | --- | --- | --- |"]
    for nome, ev in eventos.items():
        assinatura = f"`{nome}({', '.join(ev.names)})`"
        mundo = "sim" if ev.full else "não"
        linhas.append(f"| {assinatura} | {mundo} | {ev.returns or '—'} | {ev.doc} |")
    return "\n".join(linhas) + "\n"


def eventos() -> str:
    return (AVISO + "# Eventos\n\n"
            "O 1º parâmetro é sempre a entidade dona do script; os outros podem ser omitidos.\n"
            "Sem acesso ao mundo, valem só contas, `vars`, `:cooldown()`, `:age()` e `config()`.\n\n"
            "## Mob (`behavior/scripts/mobs/<mob-id>.lua` e `scripts/vanilla/<nome>.lua`)\n\n"
            + _tabela_eventos(api.EVENTS)
            + "\n## Item (`behavior/scripts/items/<item-id>.lua`)\n\n"
            + _tabela_eventos(api.ITEM_EVENTS)
            + "\n## Bloco (`behavior/scripts/blocks/<bloco-id>.lua`)\n\n"
            + _tabela_eventos(api.BLOCK_EVENTS)
            + "\n## Efeito (`behavior/scripts/effects/<efeito>.lua`)\n\n"
            + _tabela_eventos(api.EFFECT_EVENTS)
            + "\n## Menu (`behavior/scripts/forms/<nome>.lua`)\n\n"
            + _tabela_eventos(api.FORM_EVENTS)
            + "\n## Projétil (`behavior/scripts/projectiles/<nome>.lua`)\n\n"
            + _tabela_eventos(api.PROJECTILE_EVENTS)
            + "\n## Função (o script de um `behavior/func/<nome>.toml`)\n\n"
            + _tabela_eventos(api.func_events(()))
            + "\nOs parâmetros depois de `jogador` são os `args` do comando (veja [gatilhos.md](gatilhos.md)).\n")


def gatilhos() -> str:
    def tabela(nomes, quando: str) -> str:
        linhas = [f"| `type` | {quando} |", "| --- | --- |"]
        return "\n".join(linhas + [f"| `{n}` | {TRIGGER_DOCS[n]} |" for n in nomes]) + "\n\n"

    eventos_do_jogador = {**PLAYER_TRIGGERS, **QUEUED_TRIGGERS}
    do_mundo = {**STATE_TRIGGERS, **WORLD_TRIGGERS, **GLOBAL_TRIGGERS}
    basicos = [n for n in TRIGGER_DOCS if n not in eventos_do_jogador and n not in do_mundo]
    tipos = ["| `type` do argumento | No Lua |", "| --- | --- |"]
    for nome, lua in ARG_TYPES.items():
        tipos.append(f"| `{nome}` | {lua} |")
    return (AVISO + "# Gatilhos de função\n\n"
            "Cada `[[trigger]]` de `behavior/func/<nome>.toml` diz quando o `run(jogador, ...)`\n"
            "da função roda. Uma função pode ter vários gatilhos.\n\n"
            + tabela(basicos, "Quando a função roda")
            + "## O que acontece com o jogador\n\nO `jogador` é quem passou pelo evento.\n\n"
            + tabela(PLAYER_TRIGGERS, "Quando o jogador")
            + "## O que acontece com o jogador, com dados\n\n"
            "Rodam um tick (0,05 s) depois do acontecimento. Onde a tabela diz `id` e `valor`, leia com\n"
            "`jogador:event_id()` e `jogador:event_value()`; `jogador:event_pos()` é o lugar.\n\n"
            + tabela(QUEUED_TRIGGERS, "Quando o jogador")
            + "## Mudanças de estado do jogador\n\n"
            "Comparados a cada tick; rodam uma vez, quando o estado muda.\n\n"
            + tabela(STATE_TRIGGERS, "Quando o jogador")
            + "## Coisas do mundo\n\n"
            "O `jogador` é o que está **mais perto** do lugar (`jogador:event_pos()`), a qualquer distância.\n"
            "Sem ninguém conectado naquela dimensão, a função não roda.\n\n"
            + tabela(WORLD_TRIGGERS, "Quando")
            + "## Coisas do mundo inteiro\n\nA função roda uma vez para **cada jogador**.\n\n"
            + tabela(GLOBAL_TRIGGERS, "Quando") +
            "## Argumentos de comando\n\n" + "\n".join(tipos) + "\n\n"
            "`text` pega o resto da linha e precisa ser o último argumento.\n")


def globais() -> str:
    linhas = [f"- `{nome}`" + (f": {doc}" if doc else "") for nome, doc in api.GLOBALS_DOC.items()]
    estado = [f"- `mob:{nome}({', '.join(a.name for a in args)})`: {doc}"
              for nome, (args, _ret, doc) in api.STATE_METHODS.items()]
    vec = [f"- `v:{nome}()`" for nome in api.VEC_METHODS]
    def assinatura(nome, params):
        return f"`t:{nome}({', '.join(p + ('?' if d else '') for p, _t, d in params)})`"
    texto = ["| Função | Devolve | O que faz |", "| --- | --- | --- |"]
    texto += [f"| {assinatura(n, ps)} | {ret} | {doc} |" for n, (ps, ret, _r, doc, lua) in api.STR_METHODS.items() if lua]
    extras = ["| Função | Devolve | O que faz |", "| --- | --- | --- |"]
    extras += [f"| {assinatura(n, ps)} | {ret} | {doc} |" for n, (ps, ret, _r, doc, lua) in api.STR_METHODS.items() if not lua]
    lista = ["| Método | O que devolve |", "| --- | --- |"]
    lista += [f"| `{uso}` | {doc} |" for uso, doc in api.LIST_METHODS.values()]
    config = ["| `type` da opção | `config()` devolve |", "| --- | --- |"]
    config += [f"| `{t}` | {lua} |" for t, lua in LUA_TYPE.items()]
    return (AVISO + "# Funções globais, `vec` e métodos do próprio mob\n\n"
            "## Funções globais\n\n" + "\n".join(linhas) + "\n\n"
            "## Métodos do próprio mob\n\n"
            "Valem só no 1º parâmetro do evento e funcionam em qualquer evento, até nos sem\n"
            "acesso ao mundo.\n\n" + "\n".join(estado) + "\n\n"
            "## `vec`\n\n"
            "`vec(x, y, z)`, campos `.x .y .z` (dá para atribuir), `+`/`-` entre vecs, `*`/`/`\n"
            "por número.\n\n" + "\n".join(vec) + "\n\n"
            "## Texto\n\n"
            "Dois jeitos de escrever: `nome:upper()` ou `string.upper(nome)`. Posições contam\n"
            "caracteres (como `#texto`), começam em 1 e aceitam negativos (-1 é o último).\n"
            "Também valem `..` (juntar), `#` (tamanho), `==` e `<` (ordem alfabética).\n\n"
            "### Do Lua\n\n" + "\n".join(texto) + "\n\n"
            "`string.find`, `match` e `gmatch` não existem: padrões do Lua não são suportados.\n"
            "Para testar ou achar um pedaço, use os extras abaixo.\n\n"
            "### Extras do starmod (não existem no Lua padrão)\n\n" + "\n".join(extras) + "\n\n"
            "## Lista\n\nExtras do starmod; não mudam a lista original.\n\n" + "\n".join(lista) + "\n\n"
            "## `config()`\n\n" + "\n".join(config) + "\n")


def indice() -> str:
    leitura = sum(1 for m in api.METHODS.values() if not m.write)
    acao = sum(1 for m in api.METHODS.values() if m.write)
    ev = len(api.EVENTS) + len(api.ITEM_EVENTS) + len(api.BLOCK_EVENTS) + len(api.EFFECT_EVENTS) + len(api.FORM_EVENTS) \
        + len(api.PROJECTILE_EVENTS)
    return (AVISO + "# Referência\n\n"
            "Tudo o que um script enxerga, gerado direto do compilador: se está aqui, o\n"
            "compilador aceita.\n\n"
            "| Arquivo | Conteúdo | Quantos |\n| --- | --- | --- |\n"
            f"| [metodos-leitura.md](metodos-leitura.md) | métodos que leem o mundo | {leitura} |\n"
            f"| [metodos-acao.md](metodos-acao.md) | métodos que mudam o mundo | {acao} |\n"
            f"| [globais.md](globais.md) | funções globais, `vec`, `cooldown`/`age`, `config()` | "
            f"{len(api.GLOBALS_DOC)} entradas |\n"
            f"| [eventos.md](eventos.md) | eventos de mob, item, bloco, efeito, menu, projétil e função | {ev + 1} |\n"
            f"| [gatilhos.md](gatilhos.md) | gatilhos de `behavior/func/` | {len(TRIGGER_DOCS)} |\n")


ARQUIVOS = {
    "README.md": indice,
    "metodos-leitura.md": metodos_leitura,
    "metodos-acao.md": metodos_acao,
    "globais.md": globais,
    "eventos.md": eventos,
    "gatilhos.md": gatilhos,
}


def gerar() -> dict[str, str]:
    return {nome: fn() for nome, fn in ARQUIVOS.items()}


def main() -> int:
    conferir = "--check" in sys.argv[1:]
    velhos = []
    SAIDA.mkdir(parents=True, exist_ok=True)
    for nome, texto in gerar().items():
        alvo = SAIDA / nome
        if alvo.exists() and alvo.read_text(encoding="utf-8") == texto:
            continue
        velhos.append(nome)
        if not conferir:
            alvo.write_text(texto, encoding="utf-8")
    if conferir and velhos:
        print("desatualizados (rode python3 docs/gerar_referencia.py):", ", ".join(velhos))
        return 1
    print("atualizados: " + ", ".join(velhos) if velhos else "referência em dia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
