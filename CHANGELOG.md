# Changelog

## DevTools 1.0.0 (2026-12-18)

This is the final version of DevTools 1.0. From now on, updates only fix bugs or keep
compatibility with new Starling versions.

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`.

### What is new

StarlingNative (starmods: TOML + Lua, no Rust)

- Lua 5.4 Unbreakable: an optional script language with required types and classes, in a
  TypeScript-like style. Turned on with `lua = "5.4-unbreakable"` in `starconfig.toml`.
  Every variable, parameter, return value and class field has a type, and every function
  is checked, even the ones no event calls.
- Saved data: numbers kept in the world, in each entity and in each block, and texts kept
  in each player (they survive death), all saved with the world. Each mod keeps its own.
- 54 new script methods (221 in total): world time, lightning, breaking and filling
  blocks, game rules, experience orbs, titles, spawn point, inventory and equipment,
  game mode, flying, saturation, knockback, last attacker, owner, uuid, turning a mob's
  AI off, and more.
- Screen filters (`assets/shaders/*.fsh`) and `starconfig.toml` (error and log language
  in Portuguese or English, debug mode, script language).
- New examples: `dados_salvos` (saved data) and `lua_unbreakable`.
- All compiler messages can be shown in English (`idioma_erros = "en"`).

Repository

- First public version, licensed GPL-3.0-only with two additional terms (`NOTICE.md`): the
  credits of the original authors must always be kept, and mods built with DevTools may
  use any license.
- One version number for the whole DevTools (`VERSION`); StarlingNative reads it.
- English names for the tools (`Tools/new_mod.py`, `check_mod.py`, `pack_smod.py`,
  `search_api.py`, `StarlingNative/tools/new_starmod.py`, `pack_starmod.py` and others);
  the Portuguese names keep working.
- 15 Claude Code skills in `skills/`, four of them with code standards (native Rust mods,
  starmod Lua, DevTools Python, content and assets).
- English README (Portuguese version in `README.pt-BR.md`).
- `.gitignore`, Starling license copied next to the API crates, no personal paths in the
  published files.

### How to use

1. Install Python 3.11 or newer (and Rust/cargo only for native mods).
2. Starmods: `python3 StarlingNative/tools/new_starmod.py my_mod`, edit it, then
   `python3 StarlingNative/tools/pack_starmod.py my_mod`.
3. Install the `.smod`: import it in the launcher (Mods tab) or put it in the
   `sunrise-native-mods` folder, open the Mods tab, click Compile and restart the game.

### Credits

Kojito Jacobe, with Claude (Anthropic). RustGeckoLib: adaptation of GeckoLib (Gecko and
the GeckoLib team, MIT). Starling API crates and official docs: The Sunrise contributors.
