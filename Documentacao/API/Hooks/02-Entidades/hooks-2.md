# Hooks: Entidades (parte 2/2)

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

Como ler: cada hook é um método do trait `Hooks` (implemente só os que usar, dentro do
único `impl Hooks for Mod` marcado com `#[mod_api::sunrise_mod]`). O host do parâmetro diz o lado:
`&mut dyn ServerHost` (servidor), `&dyn/&mut dyn ClientHost` (cliente), `HostSide` (os dois; faça
`match`). O `event` traz os dados; campos `pub` não-`&` são graváveis. Retornar `Flow::Cancel`
cancela, nos hooks que retornam `Flow`.

Neste arquivo: `wind_burst`, `xp_orb_targeting`

### `wind_burst`

Before a wind burst interacts with blocks, `wind_burst(dimension, center, blocks)` receives the shuffled candidate positions. Remove positions to spare those blocks; entity knockback and the shuffle's random draws are unchanged. Not called when mob_griefing prevents a breeze from interacting with blocks. Bundles need "hooks": @API:wind_burst@.
Side: server.

Every mod gets `event.blocks` in order and may add, change or remove blocks.

```rust
fn wind_burst(&self, host: &mut dyn ServerHost, event: &mut WindBurstEvent<'_>);

pub struct WindBurstEvent {
    pub dimension: & 'a str,
    pub center: [f64 ; 3],
    pub blocks: & 'a mut Vec < [i32 ; 3] >,
}
```

### `xp_orb_targeting`

An experience orb looks for a player to follow (NeoForge's
`XpOrbTargetingEvent`, `ExperienceOrb.followNearbyPlayer`), on a
server. `following` starts as the default: the nearest living player
within `scan_distance` (8) blocks who isn't a spectator, or `None`.
Set another player, or `None` to follow no one. The orb only goes
for a living player who isn't a spectator, in its level, and only
moves once they are within 8 blocks. Sunrise looks again on every
orb tick (vanilla keeps the player it follows while they stay
within 8 blocks), so this is asked every tick for each orb: answer
fast.
Side: server.

```rust
fn xp_orb_targeting(&self, host: &mut dyn ServerHost, event: &mut XpOrbTargetingEvent<'_>);

pub struct XpOrbTargetingEvent {
    pub orb: EntityRef,
    pub scan_distance: f64,
    pub following: & 'a mut Option < PlayerRef >,
}
```
