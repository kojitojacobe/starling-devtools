#!/usr/bin/env python3
"""Monta a pasta de um mod novo para o Starling, com a estrutura básica de um .smod.

Ferramenta autocontida: só Python 3.11+ (biblioteca padrão). Não precisa do código-fonte do
Starling; as bibliotecas embutíveis vêm em DevTools/lib/ e o empacotador em DevTools/Tools/.
Cada mod gerado traz um AGENTS.md que explica o Starling para quem nunca o viu.

Uso:
    python3 novo_smod.py                       # pergunta tudo
    python3 novo_smod.py meu_mod               # mod nativo (Rust) em ./meu_mod
    python3 novo_smod.py meu_mod --conteudo    # mod só de conteúdo (sem código)
    python3 novo_smod.py meu_mod --nome "Meu Mod" --destino ../port-x/smod

Opções:
    --nome TEXTO        nome exibido na tela de Mods (padrão: o id formatado)
    --descricao TEXTO   descrição do mod
    --autor TEXTO       autor do port (padrão: Kojito Jacobe)
    --original TEXTO    mod original, para os créditos (vazio = mod próprio)
    --side LADO         client | both | server (padrão: both)
    --destino PASTA     onde criar a pasta do mod (padrão: pasta atual)
    --conteudo          mod só de conteúdo: sem Cargo.toml, src/ e [native]
    --geckolib          embute a versão mais recente do RustGeckoLib em src/geckolib/
                        (modelos .geo.json e animações do Blockbench), já ligada nos hooks
    --sdk PASTA         opcional: pasta com crates/sunrise-mod-api (fonte do Starling) para
                        ligar em .sunrise/sdk/api; sem ela, `cargo sunrise-mod check` baixa o SDK
    --sunrise SHA       commit Sunrise do [native] (padrão: starling-preview-2026.12.05)

Estrutura criada (nativo):
    <id>/
    ├── sunrise-mod.toml       manifesto ([native] fixa o build do Starling)
    ├── Cargo.toml             crate mod-<id>, depende de sunrise-mod-api no SDK
    ├── src/lib.rs             hooks: comando /<id> debug e limpeza no server_stopped
    ├── src/geckolib/          (com --geckolib) cópia do RustGeckoLib + LICENSE-RustGeckoLib
    ├── assets/<id>/           lang (en_us, pt_br), textures, models, sounds.json
    ├── data/<id>/             tags, loot_table, recipe, sunrise/
    ├── README.md              descrição, instalação, créditos
    ├── .gitignore
    ├── AGENTS.md              guia do Starling para agentes de IA
    └── .gitignore             (.sunrise/ = SDK baixado; nunca entra no .smod)

Depois: `python3 -I Tools/compilar.py <mod>` (checagem rápida e, com `--cargo`, compilação) e
`python3 -I DevTools/Tools/empacotar_smod.py <pasta_do_mod>` para gerar o .smod.
Regras de base: DevTools/Documentacao/Erros/README.md (checklist antes de entregar).
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

DEVTOOLS = Path(__file__).resolve().parents[1]
GECKOLIB = DEVTOOLS / "lib/RustGeckoLib"  # versão atual do RustGeckoLib (arquivo VERSION)
ILIBS = DEVTOOLS / "ilibs.toml"  # índice das iLibs (livrarias integradas) da DevTools
SUNRISE_PADRAO = "7a34d592d5da792abe8a003eaab564f2711a83fb"
GAME = "26.3"
API = "0.2"
ID_OK = re.compile(r"^[a-z0-9_]{1,64}$")
RESERVADOS = {"minecraft", "c", "sunrise"}


def toml_str(s: str) -> str:
    return json.dumps(s, ensure_ascii=False)  # string JSON é string básica TOML válida


def manifesto(a) -> str:
    autores = [f"{a.autor} (port)" if a.original else a.autor, "Claude, Anthropic (port)" if a.original else "Claude, Anthropic"]
    if a.original:
        autores.insert(0, f"{a.original} (mod original)")
        creditos = f"Mod original: {a.original}. Port para o Starling: {a.autor}, com Claude (Anthropic)."
    else:
        creditos = f"{a.autor}, com Claude (Anthropic)."
    if a.geckolib:
        creditos += (f" Bibliotecas: RustGeckoLib {a.geckolib_versao} (embutida; adaptação do GeckoLib de Gecko e "
                     "equipe GeckoLib, licença MIT; port de Kojito Jacobe e Claude/Anthropic).")
    linhas = [
        f"id = {toml_str(a.id)}",
        f"name = {toml_str(a.nome)}",
        'version = "0.1.0"',
        f"description = {toml_str(a.descricao)}",
        f"authors = [{', '.join(toml_str(x) for x in autores)}]",
        f"credits = {toml_str(creditos)}",
        f'api = "{API}"',
        f"side = {toml_str(a.side)}",
        "# registries: itens, blocos, entidades e abas criativas registrados pelo mod.",
        'capabilities = ["registries"]',
    ]
    if not a.conteudo:
        linhas += ["", "[native]", f'game = "{GAME}"', "# Commit Sunrise do build do Starling usado.", f'sunrise = "{a.sunrise}"']
    return "\n".join(linhas) + "\n"


CARGO = """[package]
name = "mod-{id}"
version = "0.1.0"
edition = "2024"

[dependencies]
sunrise-mod-api = {{ path = ".sunrise/sdk/api/crates/sunrise-mod-api" }}
"""

LIB_RS = """//! {nome}: mod para o Starling.
//!
//! Regras dos nossos ports (DevTools/Documentacao/Erros):
//! - mob: perceber, mover e golpear no `level_tick_post` com `ServerHost`, só nos mobs do mod, não em goals.
//!   Nunca `entity_tick_pre/post`: basta um mod ouvir para o jogo parar em cada mob do mundo (Erros/09);
//! - golpe: `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`;
//! - nunca chamar, de dentro de um lock, função que trava o mesmo `Mutex`;
//! - estado global zerado no `server_stopped`.

{mods}use std::sync::Mutex;

use mod_api::{{
{imports}
}};

/// Estado do servidor. É do processo, não do mundo: zerado no `server_stopped`.
#[derive(Default)]
struct Server {{
    debug: bool,
}}

static SERVER: Mutex<Option<Server>> = Mutex::new(None);

/// Acesso ao estado. Não chamar `with` de dentro de outro `with` (o `Mutex` não é reentrante).
fn with<R>(f: impl FnOnce(&mut Server) -> R) -> R {{
    let mut g = SERVER.lock().unwrap_or_else(|e| e.into_inner());
    f(g.get_or_insert_with(Server::default))
}}

#[derive(Default)]
struct Mod;

#[mod_api::sunrise_mod]
impl Hooks for Mod {{
    fn register_commands(&self, _: &mut dyn ServerHost, event: &mut RegisterCommandsEvent<'_>) {{
        event.commands.push(Command::op("{id} debug", 2).executes(run_command));
    }}

    fn server_stopped(&self, _: &mut dyn ServerHost, _: &mut ServerStoppedEvent) {{
        with(|s| *s = Server::default());
    }}
{hooks}}}

fn run_command(host: &mut dyn ServerHost, source: &CommandSource, command: &CommandInvocation) -> Result<i32, Box<Text>> {{
    match command.literals.get(1).map(String::as_str) {{
        Some("debug") => {{
            let on = with(|s| {{
                s.debug = !s.debug;
                s.debug
            }});
            if let CommandSource::Player {{ player, .. }} = source {{
                let _ = player.tell(host, Text::literal(if on {{ "{id}: debug ligado" }} else {{ "{id}: debug desligado" }}));
            }}
            Ok(1)
        }}
        _ => Ok(0),
    }}
}}
"""

README = """# {nome}

{descricao}

- **Id:** `{id}`
- **Versão:** 0.1.0
- **Tipo:** {tipo}
- **Starling:** preview-2026.12.05 (game {game}, api {api})

## Instalação

1. Coloque o `.smod` em `{pasta_mods}/`, na pasta do jogo (a que contém o `options.txt`), ou adicione pela
   página **Mods** do launcher.
2. Em `sunrise-mods.txt`, na mesma pasta, adicione `mod.{id}:true`.
3. Inicie o jogo{compila} e confira em **Opções > Mods**.

## Comandos

- `/{id} debug` — liga e desliga o modo de depuração (operador).

## Desenvolvimento

Ver `AGENTS.md`. Resumo: `DevTools/Tools/compilar.py .` (e `--cargo`), depois
`python3 -I DevTools/Tools/empacotar_smod.py . {id}.smod`, e o checklist de
`DevTools/Documentacao/Erros/README.md` antes de entregar.

## Créditos

{creditos}
"""

IMPORTS = ["Command", "CommandInvocation", "CommandSource", "Hooks", "RegisterCommandsEvent", "ServerHost",
           "ServerStoppedEvent", "Text"]

GECKO_IMPORTS = ["ClientHost", "ClientReloadHost", "ClientResourcesReloadedEvent", "ClientSetupContext",
                 "ClientSetupEvent", "ClientTickPostEvent", "Registrar", "RegistrationContext"]

GECKO_MODS = """#[allow(dead_code, unused_imports)] // a biblioteca inteira vem junto; o mod usa só uma parte
mod geckolib;

"""

GECKO_HOOKS = """
    fn register(&self, registrar: &mut dyn Registrar, _: &RegistrationContext) {{
        // Canal das animações disparadas pelo servidor (geckolib::sync::trigger).
        geckolib::sync::register(registrar, "{id}");
    }}

    // RustGeckoLib embutido: carrega modelos/animações e avança o relógio das animações.
    // Registrar renderizadores: geckolib::register_entity / register_item no registro de renderizadores.
    fn client_setup(&self, context: &mut dyn ClientSetupContext, _: &mut ClientSetupEvent) {{
        geckolib::reload(&*context);
    }}

    fn client_resources_reloaded(&self, context: &dyn ClientReloadHost, _: &mut ClientResourcesReloadedEvent) {{
        geckolib::reload(context);
    }}

    fn client_tick_post(&self, host: &mut dyn ClientHost, _: &mut ClientTickPostEvent) {{
        geckolib::client_tick(host);
    }}
"""


def lib_rs(a) -> str:
    nomes = sorted(IMPORTS + (GECKO_IMPORTS if a.geckolib else []))
    linhas, atual = [], "   "
    for n in nomes:
        if len(atual) + len(n) + 2 > 116:
            linhas.append(atual.rstrip())
            atual = "   "
        atual += f" {n},"
    linhas.append(atual)
    return LIB_RS.format(
        id=a.id, nome=a.nome,
        mods=GECKO_MODS if a.geckolib else "",
        imports="\n".join(linhas),
        hooks=GECKO_HOOKS.format(id=a.id) if a.geckolib else "",
    )


def versao_geckolib(fonte: Path) -> str:
    if not (fonte / "geckolib/mod.rs").is_file() or not (fonte / "VERSION").is_file():
        sys.exit(f"erro: RustGeckoLib não encontrado em {fonte} (esperado geckolib/ e VERSION)")
    versao = (fonte / "VERSION").read_text(encoding="utf-8").strip()
    if fonte.resolve() == GECKOLIB.resolve() and ILIBS.is_file():
        import tomllib
        indice = tomllib.loads(ILIBS.read_text(encoding="utf-8")).get("RustGeckoLib", {}).get("versao")
        if indice != versao:
            sys.exit(f"erro: ilibs.toml diz RustGeckoLib {indice!r}, mas lib/RustGeckoLib/VERSION diz {versao!r}")
    return versao


AGENTS = """# AGENTS.md — {nome} (`{id}`)

Guia para agentes de IA que vão trabalhar neste mod sem conhecer o Starling.

## O que é o Starling

- **Sunrise** é o Minecraft: Java Edition {game} reescrito em **Rust**. **Starling** é a distribuição
  usada aqui (build `{sunrise}`), que roda no PC e no **Android**.
- Mods Java (Forge, Fabric, NeoForge) **não rodam**. Um port reescreve a lógica em Rust e reaproveita
  os assets e dados (texturas, modelos, sons, lang, receitas, tags, loot).
- Um mod é um pacote **`.smod`** (zip plano). Mod **nativo** = código Rust compilado pelo launcher no
  aparelho do jogador; mod **de conteúdo** = só `assets/` e `data/`.

## Arquivos

- `sunrise-mod.toml`: manifesto. `id` é `[a-z0-9_]`; `version` é semver; `api = "{api}"`;
  `side` = `client`, `both` ou `server`; `[native]` fixa `game` e o commit `sunrise` exato. Chave
  desconhecida é erro.
- `Cargo.toml`: única dependência obrigatória, `sunrise-mod-api` em `.sunrise/sdk/api/...`. O SDK é
  baixado por `cargo sunrise-mod check`; nunca vai para o `.smod`.
- `src/lib.rs`: um único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`. Cada método de
  `Hooks` é um momento do jogo; implemente só os que usar.
- `assets/<id>/` e `data/<id>/`: mesmo formato do Minecraft vanilla {game}. Itens, blocos, entidades e
  abas declarados por dados ficam em `data/<id>/sunrise/`.

## Como o código fala com o jogo

- Todo hook recebe um **host**: `ServerHost` (servidor), `ClientHost` (cliente) ou `HostSide` (os
  dois lados). Chamar algo do lado errado não compila.
- Objetos do jogo são **handles** (`PlayerRef`, `EntityRef`, `LevelRef`...). Leitura recebe
  `&dyn Host`, escrita recebe `&mut dyn ServerHost`: `player.tell(host, Text::literal("oi"))`.
- O evento do hook traz os dados do momento; campos graváveis mudam o resultado.
- Para descobrir uma assinatura: abra `.sunrise/sdk/api/crates/sunrise-mod-vocab/src/` (hooks em
  `hooks/`, host em `host/`) depois do `cargo sunrise-mod check`. Os comentários `///` são o contrato.

## Regras aprendidas a duras penas

1. **Mobs:** perceber, mover e golpear no `level_tick_post` com `ServerHost`, num laço só pelos mobs do mod
   (guarde o id no `entity_join_level`, tire no `entity_leave_level`).
   Nunca `entity_tick_pre/post`: basta um mod ouvir para o servidor parar em cada mob do mundo
   (`DevTools/Documentacao/Erros/09-desempenho.md`). Dentro de goals de
   mod, leituras do jogador (`view_vector`, invisibilidade) voltam `None` e `move_to` não move.
2. **Golpe:** `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`, não `do_hurt_target`.
3. **Texturas:** no máximo 512×512; maiores podem ser descartadas sem aviso.
4. **Travas:** o `Mutex` do Rust não é reentrante. Nunca chame, de dentro de `with(|s| ...)`, algo que
   trave o mesmo `Mutex`: no Android isso congela e fecha o jogo.
5. **Estado global** (`static`) é do processo, não do mundo: zere no `server_stopped` e confira o tipo
   da entidade antes de agir sobre um id guardado.
6. **Lógica de jogo** nunca depende de render nem de evento de animação.
7. Pense nos casos extremos: clique repetido, troca de mundo, alvo morto, criativo.
8. Mantenha o comando `/{id} debug` e mostre nele o estado interno: é o que permite diagnosticar um
   bug pela captura de tela do jogador.
{gecko}
## Conferir uma API

Não invente nome de hook, método ou campo. A resposta definitiva está nos crates do Starling em
`DevTools/crates/` (mapa: `INDICE.md` da versão): `python3 -I DevTools/Tools/buscar_api.py <nome>`
mostra o comentário oficial e a assinatura (`PlayerRef::tell`, `setting_changed`, `--metodos LivingRef`).
`DevTools/Documentacao/API/` serve para achar nomes por tema, mas pode estar incompleta.

## Fluxo

1. `python3 -I DevTools/Tools/compilar.py .` (segundos: hooks, imports, métodos, campos), depois
   `--cargo` para compilar de verdade (ou `cargo sunrise-mod check`, que baixa o SDK).
2. `cargo sunrise-mod build` (opcional, compila contra o jogo pré-compilado).
3. `python3 -I DevTools/Tools/empacotar_smod.py . {id}.smod` (gera o pacote e valida as regras).
4. O jogador põe o `.smod` em `sunrise-native-mods/` e escreve `mod.{id}:true` em `sunrise-mods.txt`.
5. Antes de chamar de pronto: checklist em `DevTools/Documentacao/Erros/README.md`. Não diga "final"
   sem teste no jogo.
"""

AGENTS_GECKO = """
## RustGeckoLib {v} (embutido em `src/geckolib/`)

- Modelos `.geo.json` em `assets/<id>/geo/` e animações `.animation.json` em `assets/<id>/animations/`
  (formato Bedrock/GeckoLib do Blockbench). Documentação completa em `docs-RustGeckoLib.md`.
- `src/lib.rs` já chama `geckolib::reload` (setup e recarga de recursos), `geckolib::client_tick` e
  `geckolib::sync::register`. Registre renderizadores com `geckolib::register_entity` / `register_item`.
- Animações de "tocar uma vez" (tiro, ataque, recarga): `LoopType::PlayOnce` explícito.
- Brilho: camada com `unlit` (ver a doc); o render type `eyes` com textura de mod não funciona.
- Mantenha `LICENSE-RustGeckoLib` (MIT) junto do mod.
"""

GITIGNORE = ".sunrise/\ntarget/\n*.smod\n"


def lang(a) -> dict:
    return {f"itemGroup.{a.id}": a.nome}


def criar(a) -> Path:
    raiz = (Path(a.destino) / a.id).resolve()
    if raiz.exists() and any(raiz.iterdir()):
        sys.exit(f"erro: {raiz} já existe e não está vazia; nada foi alterado")

    pastas = [
        f"assets/{a.id}/lang",
        f"assets/{a.id}/textures/item",
        f"assets/{a.id}/textures/block",
        f"assets/{a.id}/textures/entity",
        f"assets/{a.id}/models/item",
        f"assets/{a.id}/models/block",
        f"assets/{a.id}/items",
        f"assets/{a.id}/sounds",
        f"data/{a.id}/tags",
        f"data/{a.id}/loot_table",
        f"data/{a.id}/recipe",
        f"data/{a.id}/sunrise",
    ]
    if not a.conteudo:
        pastas.append("src")
    if a.geckolib:
        pastas += [f"assets/{a.id}/geo/entity", f"assets/{a.id}/geo/item",
                   f"assets/{a.id}/animations/entity", f"assets/{a.id}/animations/item"]
    for p in pastas:
        (raiz / p).mkdir(parents=True, exist_ok=True)

    def escrever(rel: str, texto: str):
        (raiz / rel).write_text(texto, encoding="utf-8")

    escrever("sunrise-mod.toml", manifesto(a))
    nomes = lang(a)
    escrever(f"assets/{a.id}/lang/en_us.json", json.dumps(nomes, indent=2, ensure_ascii=False) + "\n")
    escrever(f"assets/{a.id}/lang/pt_br.json", json.dumps(nomes, indent=2, ensure_ascii=False) + "\n")
    escrever(f"assets/{a.id}/sounds.json", "{}\n")
    escrever(".gitignore", GITIGNORE)

    if a.original:
        creditos = f"- **Mod original:** {a.original}.\n- **Port para o Starling:** {a.autor}.\n- **Desenvolvimento assistido:** Claude (Anthropic)."
    else:
        creditos = f"- **Autor:** {a.autor}.\n- **Desenvolvimento assistido:** Claude (Anthropic)."
    if a.geckolib:
        creditos += (f"\n- **Biblioteca:** RustGeckoLib {a.geckolib_versao}, embutida (adaptação do GeckoLib, "
                     "de Gecko e equipe GeckoLib, licença MIT; port de Kojito Jacobe e Claude/Anthropic).")
    escrever("README.md", README.format(
        nome=a.nome, descricao=a.descricao, id=a.id, game=GAME, api=API,
        tipo="só conteúdo" if a.conteudo else "nativo (Rust)",
        pasta_mods="sunrise-mods" if a.conteudo else "sunrise-native-mods",
        compila="" if a.conteudo else " (o launcher compila o mod na primeira vez)",
        creditos=creditos,
    ))

    if not a.conteudo:
        escrever("Cargo.toml", CARGO.format(id=a.id))
        escrever("src/lib.rs", lib_rs(a))
        if a.geckolib:
            fonte = Path(a.geckolib_fonte)
            shutil.copytree(fonte / "geckolib", raiz / "src/geckolib")
            shutil.copyfile(fonte / "LICENSE", raiz / "LICENSE-RustGeckoLib")
            shutil.copyfile(fonte / "README.md", raiz / "docs-RustGeckoLib.md")
        if a.sdk:
            sdk = Path(a.sdk).resolve()
            if not (sdk / "crates/sunrise-mod-api").is_dir():
                sys.exit(f"erro: {sdk} não tem crates/sunrise-mod-api")
            link = raiz / ".sunrise/sdk/api"
            link.parent.mkdir(parents=True, exist_ok=True)
            link.symlink_to(sdk, target_is_directory=True)
    escrever("AGENTS.md", AGENTS.format(
        id=a.id, nome=a.nome, game=GAME, api=API, sunrise=a.sunrise,
        gecko=AGENTS_GECKO.format(v=a.geckolib_versao) if a.geckolib else "",
    ))
    return raiz


def perguntar(texto: str, padrao: str = "") -> str:
    r = input(f"{texto}{f' [{padrao}]' if padrao else ''}: ").strip()
    return r or padrao


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("id", nargs="?", help="id do mod: [a-z0-9_], até 64 caracteres")
    ap.add_argument("--nome")
    ap.add_argument("--descricao")
    ap.add_argument("--autor", default="Kojito Jacobe")
    ap.add_argument("--original", default=None)
    ap.add_argument("--side", choices=["client", "both", "server"], default="both")
    ap.add_argument("--destino", default=".")
    ap.add_argument("--conteudo", action="store_true")
    ap.add_argument("--geckolib", action="store_true")
    ap.add_argument("--geckolib-fonte", default=str(GECKOLIB))
    ap.add_argument("--sdk", default=None)
    ap.add_argument("--sunrise", default=SUNRISE_PADRAO)
    a = ap.parse_args()

    interativo = a.id is None
    if interativo:
        a.id = perguntar("Id do mod (minúsculas, números e _)")
    if not ID_OK.match(a.id or "") or a.id in RESERVADOS:
        sys.exit(f"erro: id inválido {a.id!r}; use [a-z0-9_]{{1,64}}, sem minecraft, c ou sunrise")
    padrao_nome = a.id.replace("_", " ").title()
    if interativo:
        a.nome = a.nome or perguntar("Nome", padrao_nome)
        a.descricao = a.descricao or perguntar("Descrição", f"{a.nome} para o Starling.")
        if a.original is None:
            a.original = perguntar("Mod original (vazio se for mod próprio)")
        if not a.conteudo:
            a.conteudo = perguntar("Tipo: nativo ou conteudo", "nativo").lower().startswith("c")
        if not a.conteudo and not a.geckolib:
            a.geckolib = perguntar("Usa GeckoLib? (s/n)", "n").lower().startswith("s")
    a.nome = a.nome or padrao_nome
    a.descricao = a.descricao or f"{a.nome} para o Starling."
    a.original = a.original or ""
    if a.geckolib and a.conteudo:
        sys.exit("erro: --geckolib precisa de código; não combina com --conteudo")
    a.geckolib_versao = versao_geckolib(Path(a.geckolib_fonte)) if a.geckolib else ""
    if not re.fullmatch(r"[0-9a-f]{40}", a.sunrise):
        sys.exit("erro: --sunrise precisa ter 40 caracteres hexadecimais minúsculos")

    raiz = criar(a)
    print(f"Criado: {raiz}")
    for f in sorted(p for p in raiz.rglob("*") if ".sunrise" not in p.parts and "geckolib" not in p.parts):
        print("  " + str(f.relative_to(raiz)) + ("/" if f.is_dir() else ""))
    if a.sdk and not a.conteudo:
        print("  .sunrise/sdk/api -> SDK local")
    elif not a.conteudo:
        print("Próximo passo: `python3 -I Tools/compilar.py <mod>` (depois `--cargo`).")
    if a.geckolib:
        print(f"RustGeckoLib {a.geckolib_versao} embutido em src/geckolib/")


if __name__ == "__main__":
    main()
