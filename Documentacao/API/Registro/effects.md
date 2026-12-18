# Registro: `effects`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/effects.rs`

Registrar operations for effects.

```rust
pub trait EffectsRegistrar {
    /// Request an effect by registry ID. A missing effect in the complete registry refuses load.
    fn effect_key(&mut self, id: &str) -> crate::EffectKey;
    /// Attach first-insertion and tick behaviour to an effect declared by this package, by a content package it
    /// serves (`served_by`), or by an active dependency.
    /// An absent package with an active optional dependency row skips its Parts; other unknown
    /// effects refuse loading.
    fn attach_mob_effect_part(&mut self, effect: &crate::EffectKey, kind: &'static str, part: Arc<dyn MobEffectPart>, ) -> Result<(), MobEffectPartError>;
}
```

A refused effect Part registration.

This is a process-local registration error, not a `Wire` type.

```compile_fail,E0277
fn requires_wire<T: mod_api::wire::Wire>() {}
requires_wire::<mod_api::MobEffectPartError>();
```

```rust
pub enum MobEffectPartError {
    /// Vanilla effects keep vanilla behaviour.
    VanillaEffect {
        /// The vanilla effect that was requested.
        effect: crate::EffectKey,
    },
    /// This concrete Part type is already attached to the effect.
    Duplicate {
        /// The effect already carrying this Part type.
        effect: crate::EffectKey,
        /// The concrete Rust Part type name.
        part: String,
    },
    /// The effect key does not resolve to a requested registry slot.
    InvalidKey {
        /// The unresolved effect key.
        effect: crate::EffectKey,
    },
}
```

#### Métodos de `dyn`

- Attach a Part to an effect declared by this package, by a content package it serves
  ```rust
  pub fn mob_effect_part<P: MobEffectPart>(&mut self, effect: &crate::EffectKey, part: P, ) -> Result<(), MobEffectPartError>;
  ```
Validate Part permissions against the actual effect owners and freeze Part dispatch order.
Call after effect-key completion, so unknown effects retain their ordinary refusal.

```rust
pub fn validate_effect_part_owners<'a>(owner: impl Fn(&str) -> Option<&'a str>, provider_admitted: impl Fn(&str) -> bool, ) -> Result<(), Vec<String>>;
```

Run each effect Part's cadence and action as one pair, sharing the holder snapshots.
Queued writes remain deferred until this entire dispatch returns.

```rust
pub fn dispatch_mob_effect_tick<'a>(host: &dyn Host, tick_count: i32, effect: crate::EffectKey, amplifier: i32, make_call: impl FnOnce(crate::EffectKey, i32) -> crate::__private::ApplyEffectTickCall<'a>, );
```
