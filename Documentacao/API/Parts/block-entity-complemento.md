# Parts: block entity de mod num bloco de conteúdo, eventos das Parts e `BlockEntityDataView`

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md). Achado no Don't Cry, lote final parte 3 (TV com vídeo EBS, 2026-12-05). **Compila; não testado em jogo.**

Fontes: `crates/sunrise-mod-vocab/src/parts/block_entities.rs` (builder e `block_entity_part`),
`src/block/block_entity_scopes.rs` (`BlockEntityDataView`), `src/hooks/block_entity_submit.rs`,
e os structs de evento gerados no build (`OUT_DIR/mod_api_generated.rs` de `sunrise-mod-vocab`).
Exemplo oficial mínimo: `tools/ci/fn-replace-check/loop/src/lib.rs` (bloco com template
`minecraft:stone` + tipo de block entity próprio).

## Lacuna 11 — dar um block entity a um bloco declarado em JSON

Um bloco de `data/<id>/sunrise/block/*.json` (com `template`) pode ganhar block entity do mod: o
tipo é declarado **no código**, no `register`, e o bloco entra em `.blocks(...)`.

```rust
fn register(&self, r: &mut dyn Registrar, _: &RegistrationContext) {
    let block = r.block_key("dontcry:television");
    r.block_part(block, TelevisionBlock);                 // clique etc. (BlockPart)
    let kind = r.block_entity_type("television")          // nome nu = "dontcry:television"
        .blocks(&["dontcry:television"])                  // id do bloco JSON
        .build();
    r.block_entity_part(&kind, TelevisionVideo).ok();     // Result<(), BlockEntityPartError>
}
```

**Armadilha (erro de compilação real):** `BlockEntityPart` tem `BlockPart` como supertrait
(`pub trait BlockEntityPart: BlockPart`). A struct da Part de block entity precisa de um
`impl BlockPart` também, mesmo vazio:

```rust
pub struct TelevisionVideo;
#[mod_api::sunrise_part]
impl BlockPart for TelevisionVideo {}
#[mod_api::sunrise_part]
impl BlockEntityPart for TelevisionVideo { /* block_entity_update_tag, block_entity_submit... */ }
```

Blocos colocados **antes** de o tipo existir não ganham block entity (como no vanilla): trate
`host.block_entity(level, pos) == None` com um caminho alternativo.

Gravar dados próprios (servidor) e mandá-los ao cliente:

```rust
let be = host.block_entity(level, pos)?;          // BlockEntitiesHost::block_entity
let mut data = Compound::new();
data.insert("VideoStart".into(), Tag::Long(now));
be.merge_data(host, data)?;                       // = /data merge block; avisa os clientes

// Part: o que o cliente recebe (o primeiro Some vence)
fn block_entity_update_tag(&self, event: &mut BlockEntityUpdateTagEvent<'_>) -> Option<Compound> {
    let mut tag = Compound::new();
    if let Some(v) = event.entity.nbt().get(&"VideoStart".into()) { tag.insert("VideoStart".into(), v.clone()); }
    Some(tag)
}
```

## Lacuna 12 — campos dos eventos das Parts (`BlockPart`/`BlockEntityPart`)

A doc gerada dá a assinatura do método, mas não o struct do evento. Transcritos do código gerado:

```rust
pub struct UseItemOnEvent<'a> {            // BlockPart::use_item_on (os dois lados)
    pub state: BlockState,
    pub click: &'a BlockClick<'a>,         // ver Tipos/block-click-complemento.md (stack, hand, pos, player)
}
pub struct BlockEntitySubmitEvent<'a> {    // BlockEntityPart::block_entity_submit (cliente)
    pub pos: [i32; 3],
    pub block: &'a str,
    pub state: BlockState,                 // state.property(&host.block_states(), "facing")
    pub entity: BlockEntityDataView<'a>,   // o que o servidor mandou (update tag)
    pub draw: &'a mut dyn BlockEntityDrawContext,
}
pub struct BlockEntityUpdateTagEvent<'a> { // BlockEntityPart::block_entity_update_tag (servidor)
    pub pos: [i32; 3],
    pub entity: BlockEntityDataView<'a>,
}
```

Desenho no `block_entity_submit` (métodos de `BlockEntityDrawContext`, em `Host/host-2.md`):
a pose começa no canto inferior noroeste do bloco, em blocos. `draw.push()/pop()`,
`draw.rotate_about([0.,1.,0.], graus, [0.5;3])` (anti-horário visto de +y: um blockstate `y: 90`
vira `-90`), `draw.set_light(0x00F000F0)` (luz cheia), e
`draw.quad(sprite, cantos, uv, 0xFFFFFF)`: `sprite` é um sprite do **atlas de blocos**
(`"dontcry:block/ebs/ebs_0"` = `textures/block/ebs/ebs_0.png`), `cantos` na ordem
topo-esquerda, baixo-esquerda, baixo-direita, topo-direita **vistos de frente**, `uv` em texels de
16 sobre o sprite inteiro (mesmo não quadrado). Para animar: `draw.game_time()`.

## Lacuna 13 — `BlockEntityDataView` (o `entity` dos eventos)

```rust
impl<'a> BlockEntityDataView<'a> {
    pub fn id(&self) -> &str;                               // id do tipo
    pub fn kind(&self) -> Option<BlockEntityTypeKey>;
    pub fn data_slots(&self) -> &[i32];                     // slots de menu
    pub fn nbt(&self) -> &Compound;                         // dados salvos/sincronizados
    pub fn item_slots(&self) -> usize;
    pub fn item_slot(&self, slot: u32) -> Option<BlockEntityReadStackView<'_>>;
    pub fn copy_item_slot(&self, slot: u32) -> Option<ItemStack>;
}
// Dados de um block entity que o mod guarda fora do mundo, emprestados como view:
DetachedBlockEntityData::new("mymod:press", &compound).view()
```
