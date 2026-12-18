# `MerchantRef`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

A villager or wandering trader (vanilla's `AbstractVillager`, a `Merchant`),
narrowed from an entity with `host.merchant(entity)`. If a villager's saved
profession is unresolved, offers read empty and merchant mutations are
refused until its profession is available again; saved offers are retained.

Como ler: um handle (`EntityRef`, `PlayerRef`, `LevelRef`...) identifica um objeto vivo do jogo.
Leitura recebe `&dyn Host`; escrita recebe `&mut dyn ServerHost` (só servidor) ou `&mut dyn ClientHost`.
`None`/`false` = handle velho (o objeto sumiu), lado errado ou valor recusado. `Side:` no comentário diz
em que lado funciona. Converta handles com os métodos `as_*`/`to_*` quando existirem.

Métodos neste arquivo: add_offer, entity, level, offers, profession, remove_offer, set_level, set_offer, set_profession, set_villager_type, set_xp, trading_player, villager_type, xp

### `add_offer`

Side: server.
Appends an offer, as `getOffers().add(offer)` does. Offers not rolled
yet are rolled first, as `getOffers` does for a player's first trade
(this draws the trade set's world random sequence, as that does).
False for a stale handle or an invalid offer (see `set_offer`).

```rust
pub fn add_offer(self, host: &mut dyn ServerHost, offer: MerchantOffer) -> Result<bool, StackWriteError>;
```

### `entity`

The same entity as an [`EntityRef`].

```rust
pub fn entity(self) -> EntityRef;
```

### `level`

Side: server.
`VillagerData.level`, at least 1.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn level(self, host: &dyn Host) -> Option<i32>;
```

### `offers`

Side: server.
`AbstractVillager.getOffers`, as they are now (a copy). Offers not
rolled yet read as empty: they are rolled when a player first trades,
or by `add_offer`; reading never draws a random.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn offers(self, host: &dyn Host) -> Option<Vec<MerchantOffer>>;
```

### `profession`

Side: server.
`VillagerData.profession`, a registry id (`minecraft:farmer`; none is
`minecraft:none`). None for a wandering trader.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn profession(self, host: &dyn Host) -> Option<String>;
```

### `remove_offer`

Side: server.
Removes offer `index`, the ones after it moving up. False for an index
past the end or a stale handle.

```rust
pub fn remove_offer(self, host: &mut dyn ServerHost, index: u32) -> bool;
```

### `set_level`

Side: server.
`VillagerData.withLevel`: `Math.max(1, level)`, with no upper limit in
vanilla. The offers stay as they are; the next level-up adds its trades
(a level past 5 can't level up). A trading guest's session follows,
and gets the sequences a level-up from the new level needs.

```rust
pub fn set_level(self, host: &mut dyn ServerHost, level: i32) -> bool;
```

### `set_offer`

Side: server.
Replaces offer `index` (a player trading with it is sent the new
offers). False for an index past the end, a stale handle, or an offer
without a real item in `base_cost_a` or `result` (or `cost_b` when set).
An invalid count, damage or component maximum refuses the whole write with a typed error.

```rust
pub fn set_offer(self, host: &mut dyn ServerHost, index: u32, offer: MerchantOffer) -> Result<bool, StackWriteError>;
```

### `set_profession`

Side: server.
`Villager.setVillagerData` with a new profession: a different one
forgets the offers, which roll again on the next trade. Clients see the
new profession through entity data. False for an unknown id, a wandering
trader, or a villager with a trading screen open.

```rust
pub fn set_profession(self, host: &mut dyn ServerHost, profession: &str) -> bool;
```

### `set_villager_type`

Side: server.
`VillagerData.withType`: also the type a trading guest's session
rolls its next level-up offers with. False for an unknown id, a
wandering trader, or a trade open where this can't reach.

```rust
pub fn set_villager_type(self, host: &mut dyn ServerHost, kind: &str) -> bool;
```

### `set_xp`

Side: server.
`Villager.setVillagerXp`: assigned as given, as vanilla does.

```rust
pub fn set_xp(self, host: &mut dyn ServerHost, xp: i32) -> bool;
```

### `trading_player`

Side: server.
`Merchant.getTradingPlayer`: the player whose trading screen is open on
it. None when nobody trades, or the screen is the host window's.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn trading_player(self, host: &dyn Host) -> Option<PlayerRef>;
```

### `villager_type`

Side: server.
`VillagerData.type`, a registry id (`minecraft:plains`).

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn villager_type(self, host: &dyn Host) -> Option<String>;
```

### `xp`

Side: server.
`Villager.getVillagerXp`.

In a mob's goal tick ([`GoalContext::host`](crate::GoalContext::host)) this reads
the active mob or a disjoint live mob when available; player reads use the
game host. Other unsupported reads retain their typed refusal.

```rust
pub fn xp(self, host: &dyn Host) -> Option<i32>;
```
