# Lacunas da documentação da DevTools

APIs que um mod precisou e que **não estão** em `Documentacao/API/` (ou só aparecem pelo nome no
`indice-api.json`, sem assinatura nem explicação). Cada uma foi buscada no código do jogo
(Starling preview-2026.12.05, `sunrise = 7a34d592…`) e registrada aqui com a fonte, a assinatura
exata e um exemplo de uso. Quando o `Tools/gerar_api_docs.py` passar a cobrir uma delas, apague a
entrada.

Caminhos relativos a `starling/starling-preview-2026.12.05(nova base)/starling-preview-2026.12.05/`.

Cada lacuna também virou um **complemento** ao lado da doc gerada, onde se procuraria por ela
(arquivos `*-complemento.md`; o `gerar_api_docs.py` não os apaga nem sobrescreve):

| Complemento | Lacunas |
|---|---|
| [`API/Tipos/block-states-complemento.md`](../API/Tipos/block-states-complemento.md) | 1 (todos os 36 métodos de `BlockStates`) |
| [`API/Registro/key_mappings-complemento.md`](../API/Registro/key_mappings-complemento.md) | 2 |
| [`API/Registro/payloads-complemento.md`](../API/Registro/payloads-complemento.md) | 3 |
| [`API/Registro/settings-complemento.md`](../API/Registro/settings-complemento.md) | 4 |
| [`API/Tipos/block-click-complemento.md`](../API/Tipos/block-click-complemento.md) | 5, 6 (+ `InteractionResult`) |
| [`API/Tipos/prepared-drops-complemento.md`](../API/Tipos/prepared-drops-complemento.md) | 7 |
| (nesta página) | 8, 9 |
| [`API/Parts/block-entity-complemento.md`](../API/Parts/block-entity-complemento.md) | 11, 12, 13 |
| [`API/Tipos/item-components-complemento.md`](../API/Tipos/item-components-complemento.md) | 14 |
| [`API/Host/mods-complemento.md`](../API/Host/mods-complemento.md) | 15, 16, 18, 19 |
| [`API/Host/texto-complemento.md`](../API/Host/texto-complemento.md) | 17 |

Para uma lacuna nova: ache a API no código (`crates/sunrise-mod-vocab/src/`), confira se não é
`#[doc(hidden)]`, escreva o complemento (uso + referência extraída) e acrescente uma linha nas duas
tabelas.

| # | Lacuna | Achada em | Mod |
|---|---|---|---|
| 1 | Fatos de estado de bloco (`host.block_states()`): dureza, substituível, ferramenta certa | `crates/sunrise-mod-vocab/src/block/block_states.rs` | Utilities 0.9.0 |
| 2 | `KeyRegistration` (construtor de tecla do mod) | `crates/sunrise-mod-vocab/src/client/key_mapping.rs` | Utilities 0.9.0 |
| 3 | Payload tipado: `play_to_server_typed`, `optional()`, `ToServer::send` | `crates/sunrise-mod-vocab/src/payload/registrar.rs`, `docs/modding/src/how-to/client/networking.md` | Utilities 0.9.0 |
| 4 | Configuração de escolha: `SettingSpec::choice`, `SettingValue`, `set_setting` | `crates/sunrise-mod-vocab/src/content/mod_settings.rs`, `src/host/config.rs` | Utilities 0.9.0 |
| 5 | `BlockClick` (campos do `right_click_block`/`use_item_on_block`) | `crates/sunrise-mod-vocab/src/block/types.rs` | Utilities 0.9.0 |
| 6 | `BlockUpdateFlags` (constantes e combinação) | `crates/sunrise-mod-vocab/src/block/types.rs` | Utilities 0.9.0 |
| 7 | Métodos de `PreparedBlockDrops` (lista viva do `block_drops`) | `crates/sunrise-mod-vocab/src/block/prepared_drops.rs` | Utilities 0.9.0 |
| 11 | Block entity de mod num bloco JSON (`block_entity_type(..).blocks(..).build()`, `block_entity_part`) e o supertrait `BlockPart` obrigatório | `crates/sunrise-mod-vocab/src/parts/block_entities.rs` | Don't Cry Legacy3 |
| 12 | Structs dos eventos das Parts: `UseItemOnEvent`, `BlockEntitySubmitEvent`, `BlockEntityUpdateTagEvent` (+ como desenhar o quad) | `OUT_DIR/mod_api_generated.rs`, `src/host/draw.rs` | Don't Cry Legacy3 |
| 13 | `BlockEntityDataView` (`nbt`, `id`, slots) e `DetachedBlockEntityData` | `crates/sunrise-mod-vocab/src/block/block_entity_scopes.rs` | Don't Cry Legacy3 |
| 14 | Ler `minecraft:custom_data` (descritor `Component` próprio) | `crates/sunrise-mod-vocab/src/item/item_stack.rs` | Don't Cry Legacy3 |
| 15 | Lista de mods instalados: métodos de `LoadedMods` (`iter`, `get`, `display_name`) e de `PackageInfo` (nome, versão, autores, descrição, licença, site, tipo, lado, dependências) | `crates/sunrise-mod-vocab/src/world/phase.rs` | Central de Mods 0.1.0 |
| 16 | (limite) Não há API **pública** para ler/gravar settings de outro mod nem chamar a tela própria dele; o registro do motor em `mod_api::__private` (`settings`, `setting_key_by_name`, `setting_category`, `setting_visibility`, `has_config_screen`, `create_config_screen`) funciona, mas é interno e pode mudar | `crates/sunrise-mod-vocab/src/parts/settings.rs` | StarlingModMenu 1.1.0 |
| 17 | Texto com fonte e estilo: `text_with_font`, `text_width_styled`, campos públicos de `Text.style` (`TextStyle` não é importável pelo nome), escala de texto estilizado com `draw_gui` + `GuiCanvas::scope` + `mod_api::client::hud_layout::PoseOp` | `src/host/draw.rs`, `src/text/mod.rs`, `src/client/gui_canvas.rs` | StarlingModMenu 1.1.0 |
| 18 | Ícone de outro mod: `PackageInfo::icon_path()` só dá o caminho; o `icon.png` fica na raiz do pacote, fora do `package_files` (só `assets/`/`data/`). Ler o `.smod` (zip) da pasta e desenhar com `create_dynamic_texture` + `GuiCanvas::texture` | `src/world/phase.rs`, `src/world/package_files.rs`, `crates/sunrise-mod-package/src/icon.rs` | StarlingModMenu 1.1.0 |
| 19 | (limite) Compilar mods nativos não tem API; dá para seguir os botões da página Mods: `open_vanilla_screen_child(ScreenTarget::Options)` + `ScreenWidgets::children()`/`press(id)` achando o texto de `sunrise.pages.open.mods` e `starling.mods.native.compile` | `src/host/screens.rs`, `crates/sunrise-client-gameplay/src/game/starling/native_builds.rs` | StarlingModMenu 1.1.0 |
| 20 | Dano: campos de `HurtSource` (`damage_type`, `causing`, `direct`, `direct_type`, `position`) e `DamageContainer` (`new_damage`, `set_new_damage`, `original`); `HitHost` **não** é `Host` (no `living_incoming_damage` não dá para ler entidades) | `crates/sunrise-mod-vocab/src/entity/health.rs`, `src/world/types.rs` | SimpleMod 0.2 |
| 21 | `LivingRenderState` (no `EntityRenderState.living`): `death_time`, `has_red_overlay` (ferido), `is_in_water`, `is_baby`, `walk_animation_speed`, `pose` | `crates/sunrise-mod-vocab/src/client/entity_renderers.rs` | SimpleMod 0.2 |
| 22 | `EntityTags` só tem `iter_utf16()` e `is_empty()`: para `has_tag`, comparar com `tag.encode_utf16()` | `crates/sunrise-mod-vocab/src/entity/entity_tags.rs` | SimpleMod 0.2 |
| 23 | Tags de bloco: `host.tags().key(&Identifier)` -> `TagKey`, `.typed::<BlockKey>()`, e `BlockState::is_in_tag(host.tags(), key)` (`None` = tags ainda não chegaram; não guardar). A doc da DevTools só mostra `TagsHost::tags` e o `TagsRegistrar` | `crates/sunrise-mod-vocab/src/world/tags.rs` (`trait Tags`), `block/block_state.rs` |

---

## 1. Fatos de estado de bloco: `host.block_states()`

Serviço de leitura das tabelas do jogo. Vem do trait `HostBlockStates`, implementado para
**todo** `Host` (importe `mod_api::HostBlockStates` ou `mod_api::prelude::*`).

```rust
pub trait HostBlockStates { fn block_states(&self) -> BlockStates<'_>; }

impl BlockStates<'_> {
    /// BlockState.canBeReplaced(): ar, grama alta, água, neve fina.
    pub fn replaceable(&self, state: BlockState) -> Option<bool>;
    /// destroyTime (BlockState.getDestroySpeed): pedra 1.5, obsidiana 50, -1 = inquebrável.
    pub fn destroy_speed(&self, state: BlockState) -> Option<f32>;
    /// ItemStack.isCorrectToolForDrops(state): só olha a pilha.
    pub fn is_correct_tool_for_drops(&self, stack: &ItemStack, state: BlockState) -> Option<bool>;
    /// BlockState.requiresCorrectToolForDrops(): pedra e minérios sim, terra e troncos não.
    pub fn requires_correct_tool(&self, state: BlockState) -> Option<bool>;
}
```

Uso (Utilities, `common::shape_ok`): pular ar/fluido, bedrock e blocos que a ferramenta não colhe.

```rust
let state = level.block_state(host, pos)?;
let facts = host.block_states();
if facts.replaceable(state) != Some(false) { return false; }       // ar, fluido, grama alta
if !matches!(facts.destroy_speed(state), Some(h) if h >= 0.0) { return false; } // bedrock
```

Para a resposta que o jogo usa para um jogador (encantamentos, hooks), há
`PlayerRef::has_correct_tool_for_drops(host, level, pos, state)` (esse está na doc, mas pede
`&mut dyn ServerHost`).

## 2. `KeyRegistration`

```rust
pub struct KeyRegistration { pub id: String, pub label: String, pub key: String,
    pub modifiers: ClientModifiers, pub category: String, pub context: KeyConflictContext }
impl KeyRegistration {
    pub fn new(id: &str, key: &str) -> Self;      // key: "key.keyboard.n", "key.keyboard.grave.accent"
    pub fn label(self, label: &str) -> Self;      // chave de tradução do nome em Controls
    pub fn category(self, category: &str) -> Self;
}
```

Registro no hook `register`: `registrar.register_key_mapping(KeyRegistration::new("ultimine",
"key.keyboard.grave.accent").label("key.utilities.ultimine").category("key.categories.utilities"))`.
Leitura no cliente (docs oficiais `how-to/client/input.md`): `host.mod_key_mapping(MOD_ID, "ultimine")`
→ `k.is_down(host)` (segurando) e `k.consume_click(host)` (um clique por chamada; ler em laço).

## 3. Payload tipado

```rust
#[derive(Wire)]
pub struct UltimineState { pub active: bool, pub shape: u8 }

let mut payloads = registrar.payload_handlers();
let view = payloads.registrar("1").optional();   // optional(): aceita o outro lado sem o mod
let token: ToServer<UltimineState> = view.play_to_server_typed::<UltimineState>(
    PayloadId("utilities:ultimine".into()),
    |value, cx| { if let Ok(player) = cx.player() { /* ... */ } Ok(()) },  // NUNCA devolver Err
);
token.send(client_host, &UltimineState { active: true, shape: 0 });
```

- `PayloadRegistrar` também tem `versioned(v)`, `executes_on(HandlerThread)` e `droppable()`.
- Guarde o token num `RwLock<Option<..>>`, não num `OnceLock`: uma reinstalação chama `register`
  de novo e o token antigo fica velho (`StaleToken`).
- No handler: `cx.player()` (jogador que mandou), `cx.server_host()` (host do servidor, como no scguns).

## 4. Configuração de escolha

```rust
SettingSpec::choice(key, label, options: impl IntoIterator<Item = S /* chaves de tradução */>, default: usize)
host.setting_choice(key) -> Result<u32, SettingAccessError>          // índice escolhido
host.set_setting(key, SettingValue::Choice(i)) -> Result<bool, _>    // cliente ou servidor
pub enum SettingValue { Toggle(bool), Choice(usize), Range(f64), Color(u32) }
```

Escrever pela API atualiza o menu (Options > Mods) e dispara `setting_changed`. O Utilities usa
isso para a forma do Ultimine: a tecla N grava a forma e o menu mostra a mesma.

## 5. `BlockClick`

```rust
pub struct BlockClick<'a> {
    pub side: LogicalSide,          // Client | Server
    pub dimension: LevelDimension,
    pub pos: [i32; 3],
    pub hit: BlockHit,              // hit.face
    pub hand: Hand,                 // Hand::Main | Hand::Off (o hook dispara uma vez por mão)
    pub stack: Option<&'a ItemStack>,
    pub player: u128,
    pub player_entity_id: i32,
}
```

Para consumir o clique no servidor com a mão balançando:
`*event.cancellation_result = InteractionResult::SuccessServer; return Flow::Cancel;`

## 6. `BlockUpdateFlags`

`NONE` 0, `NEIGHBORS` 1, `CLIENTS` 2, `INVISIBLE` 4, `KNOWN_SHAPE` 16, `SUPPRESS_DROPS` 32,
`MOVE_BY_PISTON` 64, `SKIP_SHAPE_UPDATE_ON_WIRE` 128, `SKIP_BLOCK_ENTITY_SIDE_EFFECTS` 256,
`SKIP_ON_PLACE` 512. Combinar com `|`: `BlockUpdateFlags::NEIGHBORS | BlockUpdateFlags::CLIENTS`
(= `UPDATE_ALL` do vanilla). `contains(flags)` testa. **Não** use `from_bits_retain`: é `pub`, mas
`#[doc(hidden)]`, "not part of the mod surface" (o Utilities usou por engano e foi corrigido).

## 7. `PreparedBlockDrops`

Lista viva de drops do hook `block_drops` (`event.drops`): `len`, `is_empty`, `get(i)`,
`get_mut(i)`, `iter()` (de `PreparedDropView`: `stack()`, `position()`, `to_item_drop()`...),
`push(ItemDrop)`, `insert`, `replace`, `remove(i)`, `pop`, `clear`, `truncate`, `swap`,
`retain(|view| bool)`. Para copiar uma pilha: `view.stack().and_then(|s| s.project())`.

Ligado a isso: `LevelRef::destroy_block(host, pos, drop, tool, breaker, collect)` com
`collect = true` **devolve** as pilhas sem soltar no mundo, mas passa pelo hook `block_drops`. Se o
mod também absorve drops nesse hook (juntar drops), pause a absorção durante essa chamada, ou a
lista volta vazia.

## 8. Ler uma tecla do vanilla (`VanillaKeyMappingRef`)

A doc gerada tem `host.vanilla_key_mapping(name)`, mas não os métodos do handle (o tipo aparece só
como "(gerado)" no `indice-api.json`; os `vanilla_key_mapping_*` são do backend, não chamáveis no
`ClientHost`). Fonte: `docs/modding/src/how-to/client/input.md`, seção "Reading live vanilla mappings".

```rust
static USAR: RwLock<Option<VanillaKeyMappingRef>> = RwLock::new(None);
// resolva uma vez e guarde (trocar de mundo/tela não invalida; um cliente novo, sim)
let k = host.vanilla_key_mapping("key.use").ok();
let segurando = k.is_some_and(|k| k.is_down(&*host).unwrap_or(false));
```

Outros: `physical_down(host)`, `consume_click(host)`, `binding(host)`,
`translated_key_message(host)`, `set_down(host, bool)`, `click(host)`, `set_binding(host, key, mods)`.
Usado no Utilities 0.9.1 (enxada animada ao usar).

## 9. `HandRender.translation/rotation` giram em volta da CÂMERA

O hook `render_hand` deixa o mod somar `translation` (blocos), `rotation` ([inclinação, giro,
rolagem] em graus) e `scale` à mão. A doc não diz o pivô. No cliente
(`crates/sunrise-client/src/game/native_hooks/shared.rs`, `hand_pose_matrix`) a matriz é
`T(translation) · Rx · Ry · Rz · S`, aplicada **antes** da pose do vanilla, no espaço da câmera.
Logo um giro de 40° balança o item em volta do olho: sai da tela. Limites: translação ±16,
ângulos ±3600, escala 0,01–100 (fora disso o valor é ignorado).

Para girar em volta da mão, some à translação `pivô − R·pivô`, com o pivô onde o vanilla põe o
item (`applyItemArmTransform`): `[±0.56, -0.52, -0.72]` (x negativo para canhoto). Inclinação
positiva levanta o que está à frente/puxa para trás o que está acima. Exemplo pronto:
`projetos/utitilies/smod/utilities/src/maos.rs` (`girar`, com testes).


## 10. Coisas que a doc não diz (achadas na RustGeckoLib 0.3.5)

- **`ModelRef` não serve para modelos próprios (`.geo.json`):** ele só referencia modelos JSON de
  bloco/item já assados pelo jogo. Um modelo montado pelo mod não vira `ModelRef`; o jeito é
  desenhar os quads (`BlockEntityDrawContext`) e, se o bloco não se mexe, chamar
  `draw.keep()` depois de desenhar. O jogo guarda a geometria até o estado do bloco, a luz ou os
  pacotes mudarem. Se o bloco anima, não use `keep()`: a animação para no primeiro quadro.
- **`ParticleSpawn.random` é a fonte do jogo:** sorteie vida, giro e quadro inicial por ela
  dentro de `create_particle` (`next_int_bound`, `next_float`). Fora dali (no `client_tick`),
  use um gerador próprio.
- **`ParticleType<()>` é `Copy`:** guarde o tipo devolvido por `register_particle_type` numa
  `static` e monte as opções com `tipo.options(())`. Os `ParticleOptions` do vanilla pedem a
  chave de `registrar.particle_key("minecraft:poof")`, não texto.
- **`HandRender.equip` desce a mão:** o vanilla soma `equip × -0,6` na altura do item durante a
  troca de item. Um pivô de giro fixo (lacuna 9) precisa descer junto.

## 11. Item na mão não segue braço animado por mod (ParCool)

O item na mão em 3ª pessoa sai de `sunrise_client::mobs::render::held_item_transforms_at`, que
monta a pose sem chamar o `living_model_posed`. Um braço animado por mod (ParCool) vai para um
lado e o item fica na pose vanilla. Não há hook para mudar a pose do item, e o alvo não aceita
mixin (fora do índice, ver Erros 7.8). O único caminho hoje seria cancelar o `render_living_pre`
e redesenhar o jogador inteiro. Pedido ao Starling: um hook de pose da mão/item, ou passar a pose
do `posed_body` pelos ouvintes do `living_model_posed`.

**Atualização (12.05):** `translate_to_hand` (`sunrise_client_lib::mobs::render`) agora tem `#[replaceable]` e
aceita mixin `RETURN`; o exemplo oficial está em `tools/ci/fn-replace-check/lower`. O StarlingResourceBedrock
0.10.0 usa isso (`src/mixins/hand.rs`). Ainda sem teste em jogo.

**Também não há:** leitura do progresso do balanço do braço (só `is_swinging`), `player.jem`, nem modelo de pack
para dragão, suporte de armadura, carrinhos e projéteis.

## 12. Achadas no SimpleMod 0.2 (lacunas 20 a 22)

- **`living_incoming_damage` não tem mundo:** recebe `&mut dyn HitHost`, que não é `Host` (nem
  `host.entity`). Dá para trocar o dano (`event.container.set_new_damage(x)`, `Flow::Cancel`
  para anular) e ler `event.source.damage_type` / `event.source.causing` (id `i32`, 0 = nenhum).
  Para reagir ao golpe com o mundo, guarde o id e faça no `level_tick_post`
  (nunca no `entity_tick_post`: ver [Erros/09](../Erros/09-desempenho.md)).
- **Quem atacou:** `HurtSource::causing` é o id da entidade responsável; no `living_death`
  (que tem `ServerHost`) use `host.entity(causing as u32)`.
- **Estados de animação no cliente:** `s.entity.and_then(|e| e.living.as_ref())` no
  `AnimationState` da RustGeckoLib dá `death_time > 0.0` (morrendo), `has_red_overlay`
  (piscando vermelho depois de um golpe), `is_in_water`, `is_baby`.
- **`remove_goal`/`remove_target_goal` só no `entity_join_level`:** no tick não resolvem (a cópia
  dos goals está fora); a doc da `MobRef` diz, mas é fácil passar batido.
- **Datas do `.smod` e o cargo:** o `.smod` grava datas fixas; extraído para um `cargo check`
  numa pasta de build compartilhada, o cargo acha que nada mudou e mostra o resultado velho.
  Atualize a data dos arquivos (`touch`) antes.
- **Hook `play_sound` e sons do próprio mod:** o hook roda dentro do `play_local_sound` (síncrono),
  então um mod que corta sons vanilla também corta os que ele mesmo toca. Marque com uma flag
  `thread_local` em volta da chamada (Presence Footsteps 0.1.6, `engine::tocando_nosso`).
- **Screenshot no celular (Android):** um botão de toque do tipo "Game action" → "Screenshot
  (F2)" NÃO tira screenshot: passa por `mobile_mapped_key`/`mapped_key`, que não chama
  `screenshot_shortcut` (só a tecla de verdade chama). Use o tipo "Keyboard key" → F2: esse vai
  pela rota de tecla crua (`mobile_controls/mod.rs`, `screenshot_shortcut`) e dispara o hook
  `screenshot`. Achado no fonte preview 12.05 (Exposure 0.7.0, 2026-12-13).
- **Shaderpack: perfis e `program.X.enabled`:** o Starling decide se um passe roda
  (`program.X.enabled = OPCAO`, e os `#ifdef OPCAO` do `shaders.properties`) por
  `switches_on(pack)`, que só vê as opções SALVAS pelo jogador (`pack.chosen()`) ou o padrão.
  O código dos programas recebe os valores com o perfil (inclusive o perfil escolhido sozinho,
  "Auto picks profile"). Um interruptor ligado só por um perfil fica ligado no código e desligado
  no passe. Não ponha em `profile.*` interruptor que liga ou desliga passe ou que o
  `shaders.properties` testa. Achado no fonte preview 12.05 (`sunrise-shaders/src/options.rs`,
  `post.rs fn enabled`; StarlingRayTracingBedrock 1.0.0, tela preta do Upscaling, 2026-12-13).
- **Opções de um mod são só dele:** `host.setting_*` lê apenas as chaves que o próprio mod
  registrou, e `setting_changed` traz o `mod_id` do dono. Para um menu valer em vários mods, o dono
  grava os valores num arquivo em `host.config_dir()` (a pasta `config` do jogo, comum a todos) e os
  outros o leem (TaCZ 1.1.0, `src/config.rs`). `buscar_api.py` não acha `register_setting` pelo nome:
  procure por `SettingSpec`.
- **Literais de comando só em minúsculas** (letras, números, `_` e `-`): um nome como
  `serverShootCooldownCheck` do original vira `servershootcooldowncheck` (TaCZ 1.1.0, `src/comandos.rs`).
- **Carrinho de mina próprio:** não há como registrar um tipo de carrinho. O que serve: um
  `minecraft:minecart` criado com `level.summon` levando uma entidade geral do mod
  (`declare_general_entity`), que sobe com `start_riding`. O corpo do carrinho aparece (TaCZ 1.1.0,
  `src/carrinho.rs`; ainda sem teste no jogo).
- **Tipo de partícula próprio:** `register_particle_type` é recusado em mod com `side = "client"`, e com `side = "both"`
  o jogador não entra em servidor sem o mod. Num mod só de cliente, simule no `client_tick_post` e desenhe com
  `event.draw.pipeline_quads` em `submit_custom_geometry` (StarlingResourceBedrock 0.11.0, `src/effects_view.rs`;
  ainda sem teste no jogo).
- **Mod com `[[native.mixin]]` no Android é reescrito antes de compilar** (Starling 0.9.2 e 0.9.3,
  `tools/android_native_sdk.py`, `compat` e `tools/android_compat/autoport.py`): trocas por texto feitas para mods
  antigos. Ex.: `x.item().id(host)` vira `x.item().id(host).unwrap_or_default()`, um `&str`, e quem esperava `Option`
  dá E0308 só no celular; o `cargo check` daqui passa. Escreva em dois passos (`let k = x.item(); k.id(host)`) e, em mod
  com mixin, rode esse adaptador sobre uma cópia do pacote e compile a cópia (StarlingResourceBedrock 0.11.1).

- **Tela própria de menu, sem desenho de baú** (TaCZ 1.1.1, `src/mesa_tela.rs`; ainda sem teste no jogo):
  - tipo em `data/<mod>/sunrise/menu/<nome>.json`: `{ "slots": 0, "player_inventory": false }`;
  - cliente: `registrar.register_menu_screen("<mod>:<nome>", Arc::new(|host, open| Some(MenuScreen::new(layout).with_draw(..).with_click(..))))`;
    `own_background` e `own_labels` tiram o painel e os títulos padrão. O clique devolve `None` (só mudou algo
    no cliente) ou `Some(id)` (vai ao servidor);
  - servidor: ache a chave em `host.menu_keys()` com `k.id(host)`, abra com `player.open_mod_menu(host, ModMenuOpen::new(k, titulo))`
    (`extra` leva bytes à tela) e trate `menu_button_valid` (`Flow::Cancel` ACEITA o botão) e `menu_button` num `MenuPart`;
  - item 3D girando: `draw.draw_scene` com um `SceneBlock` de um bloco do mod cujo `block_entity_submit` desenha o item.
    `ModBlockEntityFields` não é exportado: crie com `Default::default()` e preencha `entidade.fields.items`.

- **Tela de menu com espaços de verdade, sem bloco** (TaCZ 1.1.2, `src/montar.rs`; testado no jogo pelo usuário):
  - tipo em `data/<mod>/sunrise/menu/<nome>.json`: `{ "slots": 6, "owned_slots": [1,1,1,1,1,1] }` (o máximo de cada espaço);
    o inventário do jogador vem junto e se move como em qualquer tela. O baú de `open_chest_menu` NÃO move nada;
  - preencha os espaços em `player_container_open` com `ItemPlace::MenuSlot`, não logo depois de abrir;
  - `menu_slot_rules` diz o que entra e sai. Se `host.player(uuid)` vier vazio, seja permissivo (veja Erros 07);
  - `menu_slot_changed` grava a mudança dentro do toque; um `MenuSlotWrite` inválido em `outputs` desfaz o toque;
  - sem `results`, o que está nos espaços ao fechar some: ou já foi gravado, ou devolva em `menu_removed`.

## Partículas que aparecem com a opção em "Mínimas" (12-24)

- `send_particles` e o `/particle ... force` não passam por cima da opção no jogo sozinho (o "force" só vai no
  pacote de rede). O que funciona é registrar o tipo com `register_particle_type(id, true, ...)` e desenhar
  com `register_particle_providers`. No StarlingNative: `always_visible = true` em `behavior/particles/`.
- Um tipo assim não usa o `sunrise:behaviour` do JSON: o mod anima a partícula.

## O que faltou no starmod para o Ice and Fire (12-26)

- Mob meio transparente: feito, `translucent = true` em `[visual]`.
- Inventário em mob (baú do hipocampo): feito, `:open_storage(jogador, linhas, titulo)`, `:storage_count()` e `:drop_storage()`; ainda sem teste no jogo.
- Item na mão em mobs com modelo Bedrock: feito, `held_item` e `offhand_item` em `[visual]`; ainda sem teste no jogo.
- Menu com só parte dos botões: feito, terceiro argumento de `:show_form`. Entregar o item da mão do mob com encantamentos: `:give_held_item`.
- `on_kill` só recebe o id da vítima: guarde-a em `mob.vars` e leia no próximo `on_tick`. O equipamento que ela soltou já não está nela.
- Bloco com dureza por estado (`player_placed` do original): não existe; use dois blocos com o mesmo desenho.
- Tocha de parede própria: não existe pronta; faça outro bloco com `rotation` e troque pelo script no gatilho `use_block`
  (Ice and Fire, `func/touch_block.lua`). Receitas do cortador de pedra: feito, `type = "stonecutting"`.
- Sons próprios num bloco: feito, `sounds = { like, break, step, place, hit, fall }`. Por baixo é o hook `BlockPart::sound_type`
  (`SoundTypeEvent.sound`, um `&mut BlockSoundType`); ele não vale para o barulho de bater enquanto se quebra.
- Guardar um mob inteiro num item: feito, `:pack_into(item, descricao)` e `:unpack_held(ponto)`. Por baixo: `EntityRef::nbt` e
  `LevelRef::summon`; os números dos scripts ficam no placar pelo UUID, então entram antes do mob, com o UUID novo.
- Bloco sem tick aleatório: use uma função `timer` com `:find_block`.
- Os nomes de efeito, partícula, animação e menu precisam estar escritos no script; para escolher, use uma sequência de `if`.
- Blocos que se ligam aos vizinhos (vidro e resina das myrmex): feito, `connects_to`, só com `template = "minecraft:chorus_plant"`.
- Livro com índice, conquistas, profissão de aldeão, casa de vila, tela própria de menu e itens nos baús do jogo: feitos
  (`behavior/books/`, `advancements/`, `professions/`, `village_houses/`, `[screen]` em `forms/` e `add_to` em `loot/`);
  ainda sem teste no jogo. Casa em vila: `"sunrise:add_to"` no template_pool acrescenta sem trocar a lista do jogo.
- Entidade dentro de um molde `.nbt`: o StarlingNative não gera; o pódio da casa do escriba entrega o livro no primeiro toque.
