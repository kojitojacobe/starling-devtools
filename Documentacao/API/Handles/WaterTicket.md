# `WaterTicket`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: remove

### `remove`

Side: server.
Remove this watered area by its handle identity (`SimpleTicket.invalidate`), leaving
overlapping tickets intact. Any holder with the [`WaterTicket`] handle can remove it
without caller attribution. False if already removed, stale, unloaded, or called on a
client.

```rust
pub fn remove(self, host: &mut dyn ServerHost) -> bool;
```
