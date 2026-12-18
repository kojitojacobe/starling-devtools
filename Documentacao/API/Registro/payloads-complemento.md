# Registro: pacotes tipados — `play_to_server_typed`, `ToServer`, `ToClient`

> **Complemento (lacuna).** Este arquivo não é gerado pelo `Tools/gerar_api_docs.py`: foi escrito porque a API faltava na doc e foi buscada no código do Starling preview-2026.12.05 (`sunrise 7a34d592`). A parte "Referência" é extraída do código (comentários oficiais + assinaturas). Índice de todas as lacunas: [`Documentacao/Lacunas/README.md`](../../Lacunas/README.md).

Fonte: `crates/sunrise-mod-vocab/src/payload/registrar.rs`, `payload/typed.rs`, `payload.rs`
(`IPayloadContext`); guia: `docs/modding/src/how-to/client/networking.md` ("Typed payloads").
O `payloads.md` gerado só traz a camada de baixo (`PayloadsRegistrar`).

## Exemplo completo (cliente → servidor)

```rust
use std::sync::RwLock;
use mod_api::{ClientHost, PayloadId, Registrar, ToServer, Wire};

#[derive(Wire)]
pub struct Estado { pub ativo: bool, pub forma: u8 }

// RwLock, não OnceLock: uma reinstalação chama `register` de novo e o token antigo fica velho.
static TOKEN: RwLock<Option<ToServer<Estado>>> = RwLock::new(None);

pub fn register(registrar: &mut dyn Registrar) {
    let mut payloads = registrar.payload_handlers();
    let view = payloads.registrar("1").optional(); // versão "1"; optional = o outro lado pode não ter o mod
    let token = view.play_to_server_typed::<Estado>(PayloadId("meumod:estado".into()), |valor, cx| {
        if let Ok(player) = cx.player() {
            if let Ok(host) = cx.server_host() { /* ... */ }
        }
        Ok(()) // NUNCA Err: um pacote tipado com erro derruba a sessão do jogador
    });
    *TOKEN.write().unwrap_or_else(|p| p.into_inner()) = Some(token);
}

pub fn enviar(host: &mut dyn ClientHost, e: Estado) {
    if let Some(t) = TOKEN.read().unwrap_or_else(|p| p.into_inner()).as_ref() {
        let _ = t.send(host, &e); // UnsupportedPeer se o servidor não tem o mod (optional)
    }
}
```

## O que a view (`PayloadRegistrar`) aceita

| Método | Efeito |
|---|---|
| `registrar("1")` | começa uma view obrigatória, na thread principal, versão exata "1" |
| `.optional()` | aceita o outro lado sem esse pacote (sem isso, entrar num servidor sem o mod é recusado) |
| `.versioned("2")` | outra versão exata |
| `.executes_on(HandlerThread::Main \| Network)` | onde o handler roda (`Network` não tem acesso ao mundo) |
| `.droppable()` | o envio pode ser descartado sob congestionamento (só play) |
| `play_to_server_typed::<T>(id, handler)` | → `ToServer<T>` |
| `play_to_client_typed::<T>(id, handler)` | → `ToClient<T>` |
| `play_bidirectional_typed::<T>(..)` | os dois |
| `configuration_*` / `common_*` | as mesmas formas para as outras fases |

## No handler (`cx: &mut dyn IPayloadContext`)

`cx.player()` (quem mandou, só em play), `cx.server_host()` / `cx.client_host()` (na thread
principal), `cx.reply(..)`, `cx.flow()`, `cx.protocol()`.

## Enviar

- `ToServer::send(client_host, &valor)`.
- `ToClient::send(server_host, player, &valor)`, `send_to_all`, `send_in_level`, `send_near`,
  `send_tracking_chunk`, `send_tracking_entity(host, entity, and_self, &valor)`, `reply(cx, &valor)`.
- `Wire`: use campos com dono (`String`, não `&str`); `Identifier`, `Text` e JSON são recusados.
  Mudou a ordem ou o sentido dos campos sem mudar os tipos? Suba a versão do `registrar`.

## Referência (extraída do código)

Nomes com `$` são gerados por macro: `$to_client` = `play_to_client_typed`/`configuration_to_client_typed`/`common_to_client_typed`, `$to_server` e `$both` igual.

### `versioned`

Use another exact version without changing the original view.

```rust
pub fn versioned(&self, version: &str) -> Self;
```

### `optional`

Permit peers without these payloads, without changing the original view.

```rust
pub fn optional(&self) -> Self;
```

### `executes_on`

Select the receiving executor without changing the original view.

```rust
pub fn executes_on(&self, thread: HandlerThread) -> Self;
```

### `droppable`

Let queued sends of these payloads be dropped under congestion (see [`PayloadDelivery::Droppable`]), without changing the original view. Play channels only: a configuration or common declaration refuses load.

```rust
pub fn droppable(&self) -> Self;
```

### `play_raw`

Declare a raw play channel by its exact id (`bungeecord:main`, `voicechat:secret`): opaque bytes towards any peer, a vanilla client included, as a Paper plugin channel. It is not a negotiated payload: it is absent from the negotiation offer, makes no client mod-required and ignores this view's version and optional settings. The server sends on it with `PlayerRef::send_payload` (vanilla's 1,048,576-byte limit) and `server`, when given, receives what a client sends on it (vanilla's 32,767-byte limit), on the main thread. Several mods may declare one raw channel; each receives it once, in mod load order. A handler that fails loses only its own delivery (logged, its staged work rolled back): the player stays connected and the other mods' copies still run. `minecraft:` ids, built-in engine `sunrise:` channels, and an id a typed payload uses refuse load.

```rust
pub fn play_raw(&mut self, id: PayloadId, server: Option<Arc<dyn IPayloadHandler>>) -> &mut Self;
```

### `$to_client`

Register a clientbound payload. Supply its handler here or through RegisterClientPayloadHandlersEvent before registration freezes.

```rust
pub fn $to_client(&mut self, id: PayloadId, client: Option<Arc<dyn IPayloadHandler>>) -> &mut Self;
```

### `$to_server`

Register a serverbound payload with its required receiving handler.

```rust
pub fn $to_server(&mut self, id: PayloadId, server: Arc<dyn IPayloadHandler>) -> &mut Self;
```

### `$both`

Register both directions, with the required server handler and an optional client handler supplied here or by the client event.

```rust
pub fn $both(&mut self, id: PayloadId, server: Arc<dyn IPayloadHandler>, client: Option<Arc<dyn IPayloadHandler>>) -> &mut Self;
```

### `registrar`

Start a required, main-thread registrar with this exact schema version.

```rust
pub fn registrar(&mut self, version: &str) -> PayloadRegistrar<'_>;
```

### `register`

Supply the default main-thread client handler for an existing declaration.

```rust
pub fn register(&mut self, id: &PayloadId, handler: Arc<dyn IPayloadHandler>);
```

### `register_on`

Supply a client handler and explicitly select its receiving executor.

```rust
pub fn register_on(&mut self, id: &PayloadId, thread: HandlerThread, handler: Arc<dyn IPayloadHandler>);
```

### `payload_handlers`

View the once-per-load payload event during this mod's registration.

```rust
pub fn payload_handlers(&mut self) -> RegisterPayloadHandlersEvent<'_>;
```

### `client_payload_handlers`

View the client-handler event after declaring this mod's payloads.

```rust
pub fn client_payload_handlers(&mut self) -> RegisterClientPayloadHandlersEvent<'_>;
```

### `new`

A claim on the declaration at `slot` of load `load`. The registrar builds the ones it hands out; any other is refused at the first send.

```rust
pub fn new(id: PayloadId, slot: u32, load: u64, protocol: PayloadProtocol, direction: PayloadDirection, schema: u64) -> Self;
```

### `token`

The claim this token makes.

```rust
pub fn token(&self) -> &PayloadToken;
```

### `reply`

Queue `value` as a reply on the connection `context` received on, as [`IPayloadContext::reply`] does, after the same token check as a send.

```rust
pub fn reply(&self, context: &mut dyn IPayloadContext, value: &T) -> Result<PayloadAccepted, PayloadSendError>;
```

### `send`

Queue `value` to the connected server through [`ClientHost::send_payload_to_server`], with its results, after checking the token: `StaleToken` for one the registrar did not hand out for this type.

```rust
pub fn send(&self, host: &mut dyn ClientHost, value: &T) -> Result<PayloadAccepted, PayloadSendError>;
```

### `send`

Queue `value` to `player` through [`PlayerRef::send_payload`], with its results, after checking the token: `StaleToken` for one the registrar did not hand out for this type.  A serverbound token has no `send` to a player, so the wrong direction does not compile: ```compile_fail # use mod_api::*; fn wrong(token: &ToServer<i32>, host: &mut dyn ServerHost, player: PlayerRef) { let _ = token.send(host, player, &7); } ```

```rust
pub fn send(&self, host: &mut dyn ServerHost, player: PlayerRef, value: &T) -> Result<PayloadAccepted, PayloadSendError>;
```

### `send_to_all`

Send `value` to every player on the server (`host.players().server_players()`), like NeoForge's `PacketDistributor.sendToAllPlayers`. Returns how many sends were accepted.  The token is checked and `value` encoded once, before anything is sent: a stale token or an encode failure is the `Err`. The same bytes then go to each player through [`send`](Self::send)'s route; a player whose send is refused (no channel, gone since the list was read, backpressure) is skipped and not counted, never an error.

```rust
pub fn send_to_all(&self, host: &mut dyn ServerHost, value: &T) -> Result<u32, PayloadSendError>;
```

### `send_in_level`

Send `value` to the players visited by [`LevelRef::visit_online_players`], like NeoForge's `PacketDistributor.sendToPlayersInDimension`. Returns how many sends were accepted. Encoding runs first; after a successful encode, an empty visit or a stale or unavailable level returns `Ok(0)`. Recipients are collected with a shared host read before taking mutable host access to queue the sends.  Encoding and per-player refusals follow [`send_to_all`](Self::send_to_all).

```rust
pub fn send_in_level(&self, host: &mut dyn ServerHost, level: LevelRef, value: &T) -> Result<u32, PayloadSendError>;
```

### `send_near`

Send `value` to the players in `level`, other than `except`, whose squared distance from `pos` is below `radius` squared, like NeoForge's `PacketDistributor.sendToPlayersNear` (vanilla's `PlayerList.broadcast`). A player on the radius itself is not reached. Returns how many sends were accepted. After a successful encode, no matches or a stale or unavailable level returns `Ok(0)`. The distance checks are shared reads during the player visit; sends start after the visit has finished.  Encoding and per-player refusals follow [`send_to_all`](Self::send_to_all).

```rust
pub fn send_near(&self, host: &mut dyn ServerHost, level: LevelRef, pos: [f64; 3], radius: f64, except: Option<PlayerRef>, value: &T) -> Result<u32, PayloadSendError>;
```

### `send_tracking_chunk`

Send `value` to the players watching `chunk` ([`ChunkRef::visit_watchers`]), like NeoForge's `PacketDistributor.sendToPlayersTrackingChunk`. The list is the engine's, never a distance test. Returns how many sends were accepted; a stale chunk handle or an empty watcher set returns `Ok(0)`. If the watcher read is unavailable, returns [`PayloadSendError::Unavailable`] without sending.  Encoding and per-player refusals follow [`send_to_all`](Self::send_to_all).

```rust
pub fn send_tracking_chunk(&self, host: &mut dyn ServerHost, chunk: ChunkRef, value: &T) -> Result<u32, PayloadSendError>;
```

### `send_tracking_entity`

Send `value` to the players tracking `entity` ([`EntityRef::visit_trackers`]), like NeoForge's `PacketDistributor.sendToPlayersTrackingEntity`; with `and_self`, also to the entity itself when it is a player (`sendToPlayersTrackingEntityAndSelf`). Returns how many sends were accepted. A stale entity returns `Ok(0)`; an unavailable tracker read returns [`PayloadSendError::Unavailable`] without looking up `and_self` or sending. A readable entity with no trackers can still receive the payload with `and_self`.  Encoding and per-player refusals follow [`send_to_all`](Self::send_to_all).

```rust
pub fn send_tracking_entity(&self, host: &mut dyn ServerHost, entity: EntityRef, and_self: bool, value: &T) -> Result<u32, PayloadSendError>;
```

