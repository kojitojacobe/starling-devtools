# Registro: `game_rules`

> Extraído de: Starling preview-2026.12.05 (sunrise 7a34d592, game 26.3). Só comentários oficiais e assinaturas; os corpos foram removidos.

API de registro (hook `register`, `&mut dyn Registrar`): itens, blocos, entidades, atributos, partículas, payloads, teclas, abas e outros. Cada `*Registrar` é uma parte do `Registrar`.

Fonte: `crates/sunrise-mod-vocab/src/parts/game_rules.rs`

Registrar operations for game rules. Bare declarations use the calling mod's ID as their
namespace. Explicit declarations may use a namespace owned by its manifest or by a content
package it serves via `served_by`.

```rust
pub trait GameRulesRegistrar {
    /// Declare a game rule category (`GameRuleCategory.register`, NeoForge's
    /// `RegisterGameRuleCategoryEvent`). A bare name uses this mod's namespace; an explicit valid
    /// `namespace:path` keeps its namespace. Invalid or duplicate IDs (including built-in vanilla
    /// categories) refuse mod loading even if the error is ignored.
    /// Categories appear in the host's game rules screen; remote clients do not
    /// receive them in this version.
    fn game_rule_category(&mut self, id: &str) -> Result<(), crate::GameRuleError>;
    /// Declare a boolean game rule. A bare name uses this mod's namespace; an explicit valid
    /// `namespace:path` keeps its namespace. Invalid or duplicate IDs (including built-in vanilla
    /// rules) refuse mod loading even if the error is ignored. Category references are
    /// resolved after all mods register; an unknown category refuses installation then.
    fn game_rule_bool(&mut self, id: &str, category: &str, default: bool, ) -> Result<crate::BoolGameRuleKey, crate::GameRuleError>;
    /// Declare an integer game rule (vanilla's `IntegerValue`, such as `random_tick_speed`) with
    /// its default and the range `/gamerule` and the game rules screen accept. A bare name uses
    /// this mod's namespace; an explicit valid `namespace:path` keeps its namespace. `min` above
    /// `max`, or `default` outside `min..=max`, returns
    /// [`GameRuleError::InvalidRange`](crate::GameRuleError::InvalidRange). Like
    /// [`game_rule_bool`](Self::game_rule_bool), a refusal (including built-in vanilla rule
    /// collisions) refuses mod loading even if ignored, and the category is resolved after all
    /// mods register.
    fn game_rule_int(&mut self, id: &str, category: &str, default: i32, min: i32, max: i32, ) -> Result<crate::IntGameRuleKey, crate::GameRuleError>;
}
```
