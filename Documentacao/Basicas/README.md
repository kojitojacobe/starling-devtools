# Básicas: como é um mod do Starling

Starling preview-2026.12.05 (`game = "26.3"`, `api = "0.2"`, `sunrise = 7a34d592…`).
Os textos completos são as **docs oficiais** copiadas em `Docs-oficiais/` (em inglês).

## Estrutura (o `Tools/novo_smod.py` já cria)

```text
meu_mod/
├── sunrise-mod.toml   manifesto
├── Cargo.toml         só a dependência sunrise-mod-api (lib `mod_api`) em .sunrise/sdk/
├── src/lib.rs         UM `impl Hooks for Mod` marcado com #[mod_api::sunrise_mod], na raiz do crate
├── assets/<id>/       texturas, modelos, sons, lang (formato vanilla 26.3)
└── data/<id>/         receitas, tags, loot; itens/blocos/entidades por dados em data/<id>/sunrise/
```

## Manifesto (`sunrise-mod.toml`)

- `id`: `[a-z0-9_]`, até 64 caracteres. `version`: semver. Campo desconhecido = erro.
- `api = "0.2"` e `capabilities = ["registries"]`: se escritos, só esses valores.
- Mod com código: `[native]` com `game = "26.3"` e `sunrise` = commit exato (40 hex minúsculos).
- Tudo em `Docs-oficiais/reference_manifest.md`.

## Importação (`use`)

```rust
use mod_api::{ClientHost, Flow, Hooks};  // tipos, eventos e handles, pelo nome
use mod_api::prelude::*;                 // traits de área do host: só quando o host é genérico
```

- Com o host do hook (`&dyn ClientHost`, `&mut dyn ServerHost`…), todos os métodos de área
  (`host.local_player()`, `host.living(..)`) já funcionam sem importar nada: são supertraits do
  `ClientHost`/`ServerHost` (é assim nos ports que compilam, ex.: `sunmods/parcool`).
- Numa função **genérica** (`fn f<H: ResourcesHost + ?Sized>(host: &H)`), o trait do limite precisa
  estar em escopo: `use mod_api::prelude::ResourcesHost;` ou `use mod_api::prelude::*;`
  (padrão das docs oficiais). O `prelude` só traz os traits de área do host.
- Os nomes importáveis pelo nome estão em `Documentacao/API/nomes-exportados.md`.

## Conteúdo por dados (`data/<id>/sunrise/`)

Blocos, itens e abas podem ser declarados em JSON (também num mod nativo). Formato e regras:
`Documentacao/API/Conteudo/`. **Uma declaração recusada derruba todo o conteúdo do mod, e o
motivo só vai para o log** (`Sunrise: mod <id> content not loaded: ...`).

## Texturas

- **No máximo 512×512.** Maiores são descartadas sem aviso; o `empacotar_smod.py` recusa.

## Padrões a seguir

1. Lógica de mob no `level_tick_post` com `ServerHost`, só nos mobs do mod, não em goals.
   Nunca no `entity_tick_pre/post`: ver [Erros/09](../Erros/09-desempenho.md).
2. Golpe: `alvo.hurt(host, "minecraft:mob_attack", dano, Some(e), Some(e))`.
3. Nunca chamar, dentro de um lock, algo que trave o mesmo `Mutex` (congela no Android).
4. Estado global zerado no `server_stopped`.
5. Comando `/<id> debug` desde a primeira versão.
6. Não inventar API: procurar em `Documentacao/API/`.
7. Antes de entregar: `python3 -I DevTools/Tools/compilar.py <mod>` (checagem rápida; `--cargo` compila de verdade) e o checklist de `Documentacao/Erros/README.md`.

## Docs oficiais (`Docs-oficiais/`)

| Arquivo | Assunto |
|---|---|
| `for-agents.md` | Resumo para IA: regras que decidem se compila |
| `start_first-mod.md`, `start_writing-hooks.md` | Primeiro mod nativo; forma do crate e dos hooks |
| `start_first-content-mod.md`, `how-to_content-mods.md` | Mod só de dados (itens, blocos, entidades por JSON) |
| `concepts_hooks-and-the-host.md`, `concepts_load-phases.md` | Hooks, host, lados, threads, fases |
| `concepts_parts.md`, `concepts_registration-and-diagnostics.md` | Parts e registro |
| `how-to_entities_entity-hooks.md` | Tour dos hooks de entidade |
| `reference_manifest.md`, `how-to_native-mods_*.md` | Manifesto, pacote, arquivos de dados, launcher |
