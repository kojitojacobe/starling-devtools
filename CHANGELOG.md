# Changelog

## DevTools 1.3.0 (2026-12-21)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Mods built with 1.2.0 keep compiling without changes.

### What is new

StarlingNative

- Block rotation: `rotation = "horizontal"` makes a block face the player who places it,
  like a furnace. The block gets the `facing` property and follows rotated and mirrored
  structures.
- Block shapes: `shape = [[x1, y1, z1, x2, y2, z2], ...]` sets the outline (and the
  collision), and `collision = [...]` sets only the collision. Boxes are in 1/16 of a
  block, as in Blockbench, and turn with the block when it has `rotation`.
- Seats: `seat = 0.4` lets players sit on the block by using it. Crouching stands up. The
  seat is an invisible entity that goes away when the player stands up or the block breaks.
- 20 new methods:
  - Blocks and world: `:set_block_property`, `:rotate_block`, `:is_powered`,
    `:redstone_power`, `:is_air`, `:fall_block`, `:light_level`, `:biome_at` and
    `:play_sound_at`.
  - Position and movement: `:facing`, `:distance_to`, `:is_moving`, `:sit` and
    `:is_seated`.
  - Held item: `:held_damage`, `:held_max_damage`, `:held_name`, `:set_held_name` and
    `:repair_held`.
  - Player: `:xp_progress`.
- 10 new function triggers: `kill`, `armor_hurt`, `feed`, `breed`, `food_change`,
  `close_container`, `tnt`, `lightning`, `break_hanging` and `world_loaded`.
- New example `exemplos/blocos_avancados`: a chair that turns, has its own collision and
  lets you sit, a lamp with its own shape, and a `/blocos` command that uses the 20 new
  methods.
- Documentation:
  - The blocks page has new sections for rotation, shapes and seats, and the reference lists
    the new methods and triggers.
  - New tutorial "Furniture that turns and lets you sit" and a new FAQ page (server or client,
    parameters, purple and black textures, phones).
  - Rewritten pages: limitations (brought up to date), sounds, manifest, damage types,
    particles and block scripts, with more examples and tables.

### How to use

1. Draw the block model facing north and add `rotation = "horizontal"` to the block.
2. Copy the boxes of the model into `shape` (the same numbers Blockbench shows).
3. For chairs and benches, add `seat` with the height of the seat in blocks.

### Credits

Kojito Jacobe, with Claude (Anthropic).

## DevTools 1.2.0 (2026-12-21)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Mods built with 1.1.0 keep compiling without changes.

### What is new

StarlingNative

- Interface (HUD): the new folder `behavior/interface/` draws on the player's HUD, in the
  style of Bedrock's interface.
  - Controls `label`, `bar`, `item`, `image` and `panel`, placed with the nine Bedrock
    anchors (`top_left` ... `bottom_right`), `offset` and `size`.
  - Values from `[data]`, sent by server scripts, and from the player's own stats
    (`player.health`, `player.food`, `player.xp_level`, `player.air`...), with no script.
  - `hide = [...]` hides parts of the game's HUD while the interface is shown (hearts,
    hunger bar, crosshair, hotbar and more).
  - New methods `:show_ui`, `:hide_ui`, `:set_ui_value` and `:set_ui_text`. The compiler
    checks the interface name, the `[data]` key and its type.
  - For drawings TOML cannot describe, `script = "scripts/interface/x.lua"` runs
    `on_draw(screen, data, player)` on the player's game every frame, with `screen:text`,
    `:rect`, `:bar`, `:item`, `:image`, `:width`, `:height` and `:text_width`.
- Boss bars: `mob:show_boss_bar(name, color, style)` and `mob:hide_boss_bar()`. The bar
  follows the mob's health, shows to players within 48 blocks and goes away when the mob
  dies or unloads.
- Toasts: `player:toast(title, text, item)` shows a notification in the corner of the
  screen, like an advancement.
- Personal sidebar: `player:set_sidebar(title, lines)` and `player:clear_sidebar()`.
- `starconfig.toml` keys in English: `error_language`, `log_language` and `debug`. The old
  names (`idioma_erros`, `idioma_logs`, `depuracao`) still work, with a warning.
- New example `exemplos/interface_mana`: a mana bar above the hotbar, a staff that spends
  mana and a function that refills it.
- Documentation: new page `docs/02-conteudo/interface.md`, a new "Interface (HUD)"
  category in the reference, and the site updated.

Tools

- `pack_smod.py` accepts JSON files that start with a BOM (an invisible mark some editors
  add), as Starling itself does, instead of refusing them as invalid.

### How to use

1. Create `behavior/interface/<name>.toml` with `[[controls]]`; the page
   `docs/02-conteudo/interface.md` shows every control and anchor.
2. Change the values from any server script with `player:set_ui_value(...)`.
3. In `starconfig.toml`, rename `idioma_erros`, `idioma_logs` and `depuracao` when
   convenient; nothing breaks before that.

### Credits

Kojito Jacobe, with Claude (Anthropic).

## DevTools 1.1.0 (2026-12-18)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Mods built with 1.0.0 keep compiling without changes.

### What is new

StarlingNative

- 21 new script events.
  - Mob scripts: `on_tame`, `on_mount`, `on_ridden`, `on_breed`, `on_projectile`,
    `on_equip`, `on_xp_drop`, `on_teleport`, `on_knockback`, `on_totem` and `on_drown`.
  - Item scripts: `on_use_start`, `on_using`, `on_release`, `on_toss`, `on_pickup`,
    `on_craft`, `on_smelt`, `on_broken`, `on_select` and `on_critical`.
  - Many of them can cancel what happens (return `false`) or change a value (return
    the new number): taming, mounting, projectile hits, experience dropped, knockback,
    drowning damage, tossing the item, the bow shot and the critical hit multiplier.
- 20 new player triggers for functions: `stop_digging`, `creative_item`, `grindstone`,
  `advancement_step`, `swing`, `beacon`, `item_cooldown`, `lectern_page`, `loom`, `map`,
  `open_sign`, `pick_block`, `recipe_book`, `spectate`, `stonecutter`, `lectern_take`,
  `end_gateway`, `age_lock`, `level_down` and `siege`. Only hooks that Starling documents
  as heard in a single-player world were chosen.
- In total, starmods now reach 36 more Starling hooks than in 1.0.0 (130 in all).
- New example `exemplos/eventos_novos`: a guardian wolf and a staff that use every new
  event, and a function that listens to the 20 new triggers.

Native View (experimental)

- A viewer that runs in the browser, with no install and no internet. Open
  `StarlingNative/Native View/index.html`, pick a `.star`, and see its textures, items and
  particles without building the mod or opening the game.
- Particles follow Starling's own rules (gravity, friction, ground, lifetime, size,
  alpha and frame animations), with play, pause, restart and spawn rate.
- Whatever cannot be shown exactly as in the game gets a yellow notice. Blocks and mob
  models will come in a later version.

Tools

- `pack_smod.py` checks the namespace of every file and names the missing
  `namespaces = [...]` entry, instead of the package being refused in the launcher.
- `pack_smod.py`: particle textures (`textures/particle/`) are accepted at any size, as
  Starling accepts them; new `--max-textura N` for mods whose textures must not be changed,
  and `--incluir FOLDER` to ship files the code reads with `include_str!`/`include_bytes!`.

### Fixes

- `pack_smod.py --help` showed an error instead of the help.
- The `.smod` files of the examples were regenerated: some were older than the 1.0.0
  compiler.
- The documentation link test now accepts folder names with spaces.

### How to use

1. Starmods: use the new events in `behavior/scripts/` and the new triggers in
   `behavior/func/*.toml` (`[[trigger]] type = "swing"`). The pages
   `docs/03-scripts/03-scripts-de-mob.md`, `04-scripts-de-item.md` and `07-funcoes.md`
   have a section on each.
2. Native View: open `StarlingNative/Native View/index.html` in a browser and click
   **Abrir .star**.

### Credits

Kojito Jacobe, with Claude (Anthropic). Native View uses three.js r147 by the three.js
authors (MIT, `StarlingNative/Native View/vendor/LICENSE-three.txt`), copied unchanged.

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
