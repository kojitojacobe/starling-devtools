# API de mods do Starling 12.05: onde está cada coisa

Cópia, só para leitura, dos crates que um mod nativo usa, do checkout
`starling/starling-preview-2026.12.05(nova base)/` (pin Sunrise `7a34d592`). **É a
resposta definitiva**: se não está aqui, não existe na 12.05. A doc em
`DevTools/Documentacao/API/` é um atalho para achar nomes; quando as duas discordarem,
vale o crate.

Atalho que resolve quase tudo:

```sh
python3 -I DevTools/Tools/buscar_api.py PlayerRef::tell     # método de handle
python3 -I DevTools/Tools/buscar_api.py setting_changed     # hook (assinatura do impl + evento)
python3 -I DevTools/Tools/buscar_api.py SettingSpec         # struct, enum ou trait
python3 -I DevTools/Tools/buscar_api.py --metodos LivingRef # todos os métodos de um handle
python3 -I DevTools/Tools/buscar_api.py --texto "food"      # procura nos comentários oficiais
```

## O que é gerado e o que é escrito à mão

O Starling gera a API que o mod enxerga, na compilação, a partir de declarações. Por
isso a pasta tem as duas coisas:

| O que você procura | Onde está a forma que o mod usa | Onde está a declaração |
| --- | --- | --- |
| Assinatura de um hook (`fn x(&self, host, event)`) | `gerado/mod_api_generated.rs` (trait `Hooks`) | `sunrise-mod-vocab/src/hooks/<hook>.rs` (`#[hook(side = ..., ...)]`) |
| Campos do evento de um hook (`XEvent`) | `gerado/mod_api_generated.rs` | idem |
| Métodos de handle (`PlayerRef::tell`, `EntityRef::name`) | `gerado/mod_api_generated_host.rs` (`impl PlayerRef`...) | `sunrise-mod-vocab/src/host/<área>.rs` (`player_tell`...) |
| Traits `Host`, `ServerHost`, `ClientHost`, enum `HostSide` | `gerado/mod_api_generated_host.rs` | `sunrise-mod-vocab/src/host.rs` |
| Traits de Part (`BlockPart`, `ItemPart`, `MenuPart`...) | `gerado/mod_api_generated.rs` | `sunrise-mod-vocab/src/parts/` |
| `Registrar` (tudo que se registra no `register`) | `gerado/parts_modules.rs` | `sunrise-mod-vocab/src/parts/`, `sunrise-mod-api/src/parts/` |
| Nomes exportados por `mod_api::` | `gerado/mod_api_exports_root.rs` | `sunrise-mod-vocab/src/exports/` |

Ao ler um arquivo gerado, ignore os corpos (`{ backend_mut_of(host)... }`): o que conta é
o comentário `///` e a assinatura.

## Tipos escritos à mão (`sunrise-mod-vocab/src/`)

| Assunto | Pasta ou arquivo |
| --- | --- |
| Handles: `EntityRef`, `LivingRef`, `MobRef`, `PlayerRef` | `entity/types.rs` |
| Mundo: `LevelRef`, `LightLayer`, blocos e posições | `world/` (`world/types.rs`) |
| Itens: `ItemStack`, componentes | `item/` |
| Blocos | `block/` |
| Texto: `Text` | `text/mod.rs` |
| `Flow` (continuar/cancelar um hook) | `runtime.rs` |
| Opções do mod: `SettingSpec`, `SettingValue` | `content/mod_settings.rs` |
| Conteúdo por dados (JSON de itens, blocos, entidades) | `content/` e `behaviours/` |
| Comandos | `command/` |
| Payloads (rede) | `payload/`, `payload.rs` |
| Cliente (render, GUI, entrada) | `client/` |
| Host por área (o que cada handle sabe fazer) | `host/<área>.rs`: `entity_*.rs`, `player_*.rs`, `level_*.rs`, `living.rs`, `mobs.rs`... |

## Outros

| Pasta | O que tem |
| --- | --- |
| `sunrise-mod-api/src/parts/` | registro de conteúdo: itens, blocos, efeitos, configs, payloads, menus... |
| `sunrise-mod-api-macros/src/lib.rs` | `#[sunrise_mod]` (com `#[listener(priority, receive_cancelled)]` e `#[subscribe]` nos métodos), `#[sunrise_part]`, `#[sunrise_loop]`, `#[replaceable]`, `if_installed!` e os derives `Event` e `Wire` |
| `sunrise-core/src/` | tipos básicos que `mod_api` reexporta: `nbt.rs` (`Compound`, `Tag`), `identifier.rs`, `position.rs` (`BlockPos`, `ChunkPos`), `geometry/` (`Direction`), `game_mode.rs`, `equipment_slot.rs` |
| `sunrise-mod-runtime/src/` | `attachments.rs` (`Holder`, `AttachmentError`, `AttachmentPolicy`) e `registry_keys.rs` (`ParticleKind`), reexportados por `mod_api` |
| `sunrise-mod-vocab/changes/` | um `.toml` por mudança de API: `ids` (o que mudou), `why` e `migrate` (como adaptar) |
| `sunrise-mod-vocab/behaviours/` | comportamentos por dados (`sunrise:behaviour`, ex.: partículas) |
| `sunrise-mod-vocab/extension-tags/` | tags de extensão |

## Criar um `.smod` direto, em Rust

Esta pasta não compila sozinha (os crates dependem do workspace inteiro do Starling).
Para escrever e compilar um mod:

1. `python3 DevTools/Tools/novo_smod.py <id> --sdk <checkout_starling>`: cria a pasta, o
   `AGENTS.md` do mod e o link `.sunrise/sdk/api` para o código do jogo.
2. Escreva os hooks conferindo as assinaturas aqui (`buscar_api.py`).
3. `python3 -I DevTools/Tools/compilar.py <pasta> --cargo`: `cargo check` de verdade, com
   dicas da DevTools em cada erro.
4. Antes de entregar: o checklist de `DevTools/Documentacao/Erros/`.
5. `python3 DevTools/Tools/empacotar_smod.py <pasta>`.

Leia também o guia oficial para agentes: `DevTools/Documentacao/Basicas/Docs-oficiais/for-agents.md`.

## Armadilhas que o crate não deixa óbvias

- **Lado**: cada hook e método diz `Side: server`, `client` ou `both` no comentário. Hook de
  `HostSide` roda nos dois lados: filtre com `let HostSide::Server(host) = host else { return };`.
- **IA**: goals de mod não movem nem enxergam no Starling; mova e golpeie no tick da
  entidade (`DevTools/Documentacao/Erros/01-ia-goals.md`).
- **Estado global** sobrevive à troca de mundo: limpe no `server_stopped`
  (`Documentacao/Erros/06-estado-global.md`).
- `#[non_exhaustive]` nos eventos e enums: use `..`/`_ =>` ao casar.
