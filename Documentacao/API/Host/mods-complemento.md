# Complemento: lista de mods instalados (lacunas 15 e 16)

Fonte: `crates/sunrise-mod-vocab/src/world/phase.rs` (`PackageInfo`, `LoadedMods`) e
`src/host/config.rs` (`ConfigHost::mods`). Starling preview-2026.12.05. Achado na Central de Mods 0.1.0.

## Ler os mods (lacuna 15)

`host.mods()` (qualquer `Host`, os dois lados) devolve `LoadedMods`: os pacotes ativos na
inicialização, na ordem de despacho (NeoForge `ModList.get()`). O jogo (`minecraft`) não é pacote.

```rust
use mod_api::{ClientHost, PackageKind, Side};

fn listar(host: &dyn ClientHost) {
    let mods = host.mods();
    for p in mods.iter() {                       // &PackageInfo
        let nome = mods.display_name(p.id()).unwrap_or(p.id()); // nome do manifesto, ou o id
        let codigo = matches!(p.kind(), PackageKind::Code);    // Code ou Content
        let cliente = p.side() == Side::Client;                // Client, Both, Server
        let deps: Vec<&str> = p.dependencies().iter().map(|d| d.id()).collect();
        let _ = (nome, codigo, cliente, deps, p.version(), p.authors(), p.description(),
                 p.license(), p.homepage(), p.issues(), p.icon_path());
    }
}
```

| `LoadedMods` | |
|---|---|
| `iter() -> impl Iterator<Item = &PackageInfo>` | todos, em ordem de despacho |
| `ids() -> impl Iterator<Item = &str>` | só os ids |
| `get(id) -> Option<&PackageInfo>` | `None` se não instalado ou desligado |
| `display_name(id) -> Option<&str>` | nome do manifesto; o id se não houver nome; `Minecraft` para `minecraft` |

| `PackageInfo` | |
|---|---|
| `id()`, `version()`, `name()` (vazio sem nome), `description()`, `license()` | `&str` |
| `authors() -> &[String]` | ordem do manifesto |
| `homepage()`, `issues()`, `icon_path()` | `Option<&str>` |
| `kind() -> PackageKind` | `Code` ou `Content` |
| `side() -> Side` | `Client`, `Both`, `Server` |
| `dependencies() -> &[PackageDependency]` (`.id()`), `depends_on(id)` | dependências declaradas |
| `namespaces()`, `served_by()`, `property(chave)` | namespaces, mod nativo que serve um pacote de conteúdo, `[properties]` |

O ícone (`icon_path`) é só o caminho dentro do pacote: não há API para desenhá-lo.

## Settings e tela própria de outro mod (limite 16)

A API pública só lê e grava as settings do próprio mod (`SettingKey` presa ao dono). O registro do
motor está em `mod_api::__private` (`#[doc(hidden)]`, interno; pode mudar numa versão nova). O
StarlingModMenu 1.1.0 usa porque o usuário pediu a página de configurações dentro do menu:

```rust
for (dono, spec) in mod_api::__private::settings() {          // &'static [(&str, SettingSpec)]
    if *dono != mod_id { continue }
    let chave = mod_api::__private::setting_key_by_name(mod_id, &spec.key).unwrap();
    let valor = host.setting(chave);                            // sem checagem de dono
    let _ = host.set_setting(chave, SettingValue::Toggle(true)); // grava, atualiza Opções > Mods, avisa o dono
}
mod_api::__private::setting_category(mod_id, &spec.key);       // Option<&str> (chave de tradução)
mod_api::__private::setting_visibility(mod_id, &spec.key);     // Option<(controle, opção)>
if mod_api::__private::has_config_screen(mod_id) {
    if let Some(Ok(true)) = mod_api::__private::create_config_screen(&*host, mod_id) {
        host.mod_screen_open_child(mod_id);
    }
}
```

`SettingSpec` tem `key`, `label`, `tooltip` (chaves de tradução) e `kind: SettingKind`
(`Toggle{default}`, `Choice{options, default}`, `Range{min, max, step, default}`,
`Color{default}`); `spec.default_value()` dá o padrão. Não testado no jogo até 2026-12-06.

## Ícone de outro mod (lacuna 18)

`icon_path()` é só o caminho; o `icon.png` (quadrado, até 512 px e 256 KiB,
`crates/sunrise-mod-package/src/icon.rs`) fica na raiz do pacote, que `package_files` não lista.
O StarlingModMenu lê os `.smod` (zip) de `<instância>/sunrise-native-mods/` e `sunrise-mods/`
(`src/imagem.rs`: diretório central do zip + inflate + PNG), envia com
`host.create_dynamic_texture(&id, w, h, 1, &rgba)` no `client_tick_post` (pede `&mut host`) e
desenha com `d.draw_gui(|g| g.texture(&id, dst, GuiBlitRegion::new([0.,0.], [w,h], [w,h]), 0xFFFFFFFF))`.
O mesmo `texture` desenha um PNG dos assets: `starling_mod_menu:textures/gui/icone_padrao.png`.

## Compilar (limite 19)

Não há API. A compilação é da página Mods das Opções (Android: servidor de build). Um mod pode
seguir os botões: `host.open_vanilla_screen_child(ScreenTarget::Options)`, depois, a cada
`client_tick_post`, `host.screen_widgets()?.children()` e `press(id)` no filho cujo
`host.text_string(&message)` é a tradução de `sunrise.pages.open.mods` ("Mods...") e depois de
`starling.mods.native.compile` (ou `starling.mods.native.show_compile`). Não testado no jogo.
Mods não compilados: `.smod` nativos (com `[native]`) de `sunrise-native-mods/` cujo id não está
em `host.mods()`; desligados: `mod.<id>:false` em `<instância>/sunrise-mods.txt`.

## O que não dá

- Abrir a página de configurações gerada de outro mod (a do botão Config em Opções > Mods): não
  existe `ScreenTarget` para a tela Mods nem para a página de um mod.
- Pela API pública: saber se um mod tem tela própria ou ler/gravar settings dele (ver acima o
  caminho por `__private`).
- Mudar o visual da tela Mods: ela é desenhada pelo Starling por dentro
  (`sunrise-client-render/src/mods_screen.rs`) e informa `ScreenView.id = "options"`, o mesmo de
  outras páginas.

O que existe: `host.mod_screen_open_child(id)` abre a tela própria de outro mod (como filha da
atual), mas sem chamar a fábrica dele. Não testado: o que aparece para um mod sem tela própria (deve ser uma tela vazia; Esc volta).
