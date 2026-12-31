# DevTools for Starling

English | [Português](README.pt-BR.md)

**DevTools** is a collection of developer tools and experimental technologies for
building mods for **Starling** (the Sunrise client, a Rust reimplementation of
Minecraft). It brings together everything needed to create, check, package and maintain
`.smod` mods: project generators, a static checker, a packager, a searchable copy of the
mod API, a model and animation library, documentation and AI assistant guidance.

Its centrepiece is **StarlingNative**, an experimental compiler that turns mods written
in TOML and Lua into ready-to-install `.smod` packages, with no Rust knowledge required.

DevTools is aimed at developers: it is a working environment for exploring what Starling
mods can do, not a finished product for players.

| | |
| --- | --- |
| **Documentation** | **[kojitojacobe.github.io/starling-devtools](https://kojitojacobe.github.io/starling-devtools/)** (in Portuguese) |
| **Version** | 2.3.1 ([changelog](CHANGELOG.md)) |
| **Game** | Starling 0.9.2 (API of preview-2026.12.05: `game = "26.3"`, `api = "0.2"`, `sunrise = 7a34d592`) |
| **Requirements** | Python 3.11 or newer (standard library only). Rust and cargo only for native mods |
| **License** | GPL-3.0-only, with author attribution and a mod exception ([NOTICE.md](NOTICE.md)) |
| **Status** | Experimental ([see what this means](#project-status)) |

> The detailed documentation (`Documentacao/`, `StarlingNative/docs/`) and the tool
> messages are written in Portuguese. Every tool has an English name, and the
> StarlingNative compiler can report errors in English (see
> [Language](#language-and-english-names)).

---

## Contents

1. [Overview](#overview)
   - [Project status](#project-status)
2. [StarlingNative: mods without Rust](#starlingnative-mods-without-rust)
3. [Native mod tools](#native-mod-tools)
4. [The Starling API reference](#the-starling-api-reference)
5. [RustGeckoLib: Blockbench models and animations](#rustgeckolib-blockbench-models-and-animations)
6. [Documentation and the shipping checklist](#documentation-and-the-shipping-checklist)
7. [Claude Code skills](#claude-code-skills)
8. [Language and English names](#language-and-english-names)
9. [Installing a mod in the game](#installing-a-mod-in-the-game)
10. [Tests](#tests)
11. [License and credits](#license-and-credits)

---

## Overview

| Component | Purpose |
| --- | --- |
| [`StarlingNative/`](StarlingNative/) | Compiler for **starmods**: content in TOML, behaviour in Lua, output as `.smod` |
| [`Tools/`](Tools/) | Tools for native (Rust) mods: create, check, compile, package, search the API |
| [`crates/`](crates/) | Copy of the Starling mod API for the supported version: the source of truth |
| [`lib/RustGeckoLib/`](lib/RustGeckoLib/) | Blockbench models and animations for native mods (port of GeckoLib) |
| [`Documentacao/`](Documentacao/) | API reference by topic, official documentation, known mistakes, documentation gaps |
| [`skills/`](skills/) | 15 skills that teach Claude Code the standards and workflow of this kit |
| [`ilibs.toml`](ilibs.toml) | Bundled libraries and their versions |
| [`VERSION`](VERSION) | The single version number of the whole kit |

### Project status

DevTools is **experimental**. Starling itself is young, and its mod API still changes
between versions; these tools follow it closely, but they are research and development
tools first.

| Technology | Maturity |
| --- | --- |
| `Tools/` (create, check, package, search the API) | Stable in daily use; used to build the author's released mods |
| API reference (`crates/`, `Documentacao/`) | Exact copy of the API of the supported version |
| RustGeckoLib | Used in released mods; follows GeckoLib behaviour closely |
| StarlingNative compiler | Experimental: the compiler and its tests are complete, and the core features have been tested in the game, but the newest script methods (saved data, world, inventory) have only been verified by compilation so far |
| Lua 5.4 Unbreakable | Experimental: a new typed language mode, introduced in 1.0.0 |
| Native View | Experimental, introduced in 1.1.0: shows textures, items, blocks and mobs in 3D, animations and particles of a `.star` in the browser; a preview that can differ from the game |
| Events and triggers of 1.1.0 | Verified by compilation (`cargo check`); not yet tested in the game |
| HUD of 1.2.0 | Tested in the game with the `interface_mana` example (TOML controls and `:set_hud_value`) |
| `on_draw` scripts, boss bars, toasts and sidebar of 1.2.0 | Verified by compilation (`cargo check`); not yet tested in the game |
| Block rotation, shapes, seats, the 20 methods and the 10 triggers of 1.3.0 | Verified by compilation (`cargo check`); not yet tested in the game |
| The 200 methods and the 250 triggers and events of 2.0.0 | Verified by compilation (`cargo check`); not yet tested in the game |
| Ores, lists, `require`, mob looks and signs of 2.1.0 | Tested in the game |
| Looking around in `:view_from` (2.2.0) | Tested in the game with Intruder |
| The 328 new methods, 329 triggers and 50 events of 2.2.0 | Verified by tests and compilation; the test starmod compiles and runs in the game, but not every item was tried one by one. Found a problem? Open an issue |
| Books, advancements, professions, 3D armor, mob layers, seats and the other features of 2.3.0 | Used in a large mod that was played in the game; not every option was tried one by one |
| The lighter server tick of mobs (2.3.1) | Played with Ice and Fire on a few phones: smooth on some, still slow on a weaker one (Adreno 618) |
| Menus, storage, keys, armor, trades, food, projectiles and the other features of 2.1.0 | Verified by tests and compilation (`cargo check`); not yet confirmed in the game |

In practice: build with confidence, test every mod in the game before publishing it, and
report anything that behaves differently from the documentation.

### Two ways to build a mod

Two ways to build a mod are supported:

- **Starmod** (recommended for most mods): TOML and Lua, compiled by StarlingNative. Items,
  blocks, mobs, recipes, potions, particles, sounds, overlays, commands and scripted
  behaviour, without writing Rust.
- **Native mod**: Rust code against the Starling API, for anything the starmod format does
  not cover. The `Tools/` folder creates, checks and packages these mods.

---

## StarlingNative: mods without Rust

> **Experimental technology.** StarlingNative generates Rust code from Lua and TOML; the
> generated code is checked with `cargo` in the test suite, but each new script method
> should still be confirmed in the game.

StarlingNative compiles a **starmod** (a folder, or a `.star` archive, of TOML files, Lua
scripts and assets) into a native `.smod`. Lua scripts are translated to Rust and checked
when the mod is built, so mistakes are reported with file, line and column before the mod
ever reaches the game.

### Capabilities

| Area | What a starmod can declare |
| --- | --- |
| Content | Items, tools, armour with set bonuses, blocks (with 3D models or item storage), mobs, changes to vanilla mobs, projectiles, villager trades, ores that generate in the world, recipes, effects and potions, particles, sounds, damage types, spawn rules |
| Visuals | Blockbench models and animations (via RustGeckoLib), several looks per mob, animation controllers, HUD, overlays, menus with buttons, shaders (screen filters, sky and shader packs) |
| Behaviour | Lua scripts on mobs, items, blocks and effects; functions run by commands, keys, timers or more than 200 player and world triggers (join, jump, hurt, explosion, crop growth...) |
| Scripting API | 536 methods: movement, combat, effects, inventory, enchantments, world, blocks, biomes, structures, mobs, projectiles, villagers, floating text, teams, sounds, particles, game rules, saved data and more |
| Saved data | Numbers stored in the world, in entities and in blocks, and text stored in players, kept in the save |
| Options | An in-game options menu for the mod, read from scripts with `config("group.name")` |
| Languages | Lua 5.4 subset with lists (`map`, `filter`, `reduce`...) and modules (`require`), or **Lua 5.4 Unbreakable** with required types, classes and contracts (`.target`) checked at compile time |

There are [extensions for Zed and VS Code](https://kojitojacobe.github.io/starling-devtools/editores/instalar-no-zed/)
(guide in Portuguese) that show errors when you save and complete the script methods.

### Quick start

```bash
python3 StarlingNative/tools/new_starmod.py my_mod     # creates ./my_mod with a working example
python3 StarlingNative/tools/pack_starmod.py my_mod    # builds my_mod-0.1.0.star and my_mod-0.1.0.smod
```

The generated `.smod` is installed like any other mod ([see below](#installing-a-mod-in-the-game)).

### Structure of a starmod

```text
my_mod/
├── manifest.toml              id, name, version, author
├── starconfig.toml            compiler options (optional)
├── assets/
│   ├── textures/item/ruby.png
│   ├── lang/en_us.json
│   └── sounds/...
└── behavior/
    ├── items/ruby.toml        one file per item
    ├── blocks/  mobs/  recipes/  effects/  particles/  overlays/  hud/  func/ ...
    └── scripts/
        ├── items/ruby.lua     behaviour of the item "ruby"
        ├── mobs/guardian.lua  behaviour of the mob "guardian"
        └── func/gift.lua      a function (command, trigger or timer)
```

### Example 1: an item with behaviour

`behavior/items/ruby.toml`

```toml
id = "ruby"
name = "Ruby"
template = "minecraft:diamond"
max_stack_size = 64
rarity = "uncommon"
texture = "assets/textures/item/ruby.png"
```

`behavior/scripts/items/ruby.lua`

```lua
-- Right click: heal 2 hearts, once every 5 seconds.
function on_use(player)
  if player:cooldown("heal", 100) then        -- 100 ticks = 5 seconds
    player:heal(4)
    player:play_sound("minecraft:block.amethyst_block.chime")
    player:action_bar("The ruby glows and heals you.")
    return true                               -- consume the click
  end
  player:action_bar("The ruby is still recharging...")
  return false
end
```

### Example 2: a mob

`behavior/mobs/guardian.toml`

```toml
id = "guardian"
name = "Stone Guardian"
base = "minecraft:zombie"

[attributes]
"minecraft:max_health" = 40.0
"minecraft:movement_speed" = 0.23

[spawn_egg]
base_color = "#5A5A5A"
spot_color = "#C9A7FF"
```

`behavior/scripts/mobs/guardian.lua`

```lua
vars = { warned = false }

function on_spawn(mob)
  mob:set_held_item("minecraft:stone_sword")
end

function on_tick(mob)
  if not mob:cooldown("look", 20) then return end   -- once per second
  local target = mob:nearest("player", 8)
  if target and not mob.vars.warned then
    target:tell("The Stone Guardian has seen you.")
    mob:add_effect("minecraft:resistance", 200)
    mob.vars.warned = true
  end
end

function on_hurt(mob, damage, source)
  return damage / 2                                  -- takes half damage
end
```

A mob can also use a Blockbench model and animations: add `[visual]` and `[animations]`
sections (see `StarlingNative/docs/02-conteudo/mobs.md`).

### Example 3: a command and saved data

`behavior/func/gift.toml`

```toml
script = "scripts/func/gift.lua"

[[trigger]]
type = "command"      # /gift
command = "gift"

[[trigger]]
type = "join"         # also runs when a player joins
```

`behavior/scripts/func/gift.lua`

```lua
function run(player)
  local visits = player:add_world_number("visits")   -- saved with the world
  player:give("minecraft:bread", 3)
  player:show_title("Welcome!", "Visit number " .. tostring(visits))
end
```

A block can keep its own data as well:

```lua
-- behavior/scripts/blocks/counter.lua
function on_use(player, point)
  local clicks = player:add_block_number(point, "clicks")
  player:action_bar("Clicked " .. tostring(clicks) .. " times")
  return true
end

function on_break(player, point)
  player:clear_block_data(point)      -- the next block placed here starts from zero
  return true
end
```

### Example 4: Lua 5.4 Unbreakable

Larger mods can turn on **Lua 5.4 Unbreakable** in `starconfig.toml`. Every variable,
parameter, return value and field then has a type, classes are available, and every
function is checked, including the ones no event calls yet.

```toml
# starconfig.toml
lua = "5.4-unbreakable"
error_language = "en"   # compiler messages in English
log_language = "en"     # tool output and build log in English
```

```lua
class Wizard
  mana: number = 100

  function spend(self, cost: number): boolean
    if self.mana < cost then return false end
    self.mana = self.mana - cost
    return true
  end
end

vars = { wizard: Wizard = Wizard.new() }

function on_use(player: entity): boolean
  local w: Wizard = player.vars.wizard
  if w:spend(30) then
    player:add_world_number("spells")
    player:action_bar("Mana: " .. tostring(w.mana))
    return true
  end
  return false
end
```

Types: `number`, `string`, `boolean`, `entity`, `vec`, `list`, `damage_source` and class
names.

### Errors are reported before the game

```text
Compilation refused. Fix the errors below:
  behavior/scripts/items/ruby.lua:2:1: parameter 'player' of on_use needs a type: player: entity
```

Unknown fields, unknown methods, wrong argument types, invalid ids and oversized textures
are all refused at build time, each with a suggestion.

### Documentation

| Page | Content |
| --- | --- |
| [`StarlingNative/docs/README.md`](StarlingNative/docs/README.md) | Index |
| `docs/01-comecando/` | Getting started, structure, manifest, `starconfig.toml`, examples |
| `docs/02-conteudo/` | Items, blocks, mobs, recipes, effects, particles, sounds, HUD, overlays, filters, options |
| `docs/03-scripts/` | The script language, events of each kind, functions, limits, Lua 5.4 Unbreakable |
| `docs/04-referencia/` | Generated reference of every method, event, trigger and global |
| `docs/05-desenvolvimento/` | How the compiler works and how to extend it |

### Native View (experimental)

[`StarlingNative/Native View/`](StarlingNative/Native%20View/README.md) is a viewer that
runs in the browser: open `index.html`, pick a `.star`, and see its textures, items,
blocks and mobs in 3D (texture, geometry and mob animations) and particles (with their physics and frame
animations) without building it or opening the game.

There are 29 complete example starmods in
[`StarlingNative/exemplos/`](StarlingNative/exemplos/), from a single item to animated
mobs, potions, menus and saved data. The [gallery](https://kojitojacobe.github.io/starling-devtools/exemplos/galeria/) shows the best ones.

### Intruder: a horror concept mod

[Intruder](https://kojitojacobe.github.io/starling-devtools/exemplos/intruder/) is a whole horror mod made as a starmod: by day it watches you from
the trees, and at night it enters your house. Its page (in Portuguese) explains the mod and has the
`.smod`, to play, and the `.star`, to study.

### Ice and Fire: a large mod ported to a starmod

[Ice and Fire](https://kojitojacobe.github.io/starling-devtools/exemplos/ice-and-fire/) is an unofficial port of Ice and Fire: Dragons, with dragons to tame and ride, a
bestiary and 30 creatures. It is heavy: performance varies from device to device.

---

## Native mod tools

For mods written in Rust against the Starling API. All tools run from the repository root.

### `Tools/new_mod.py`: create a mod

Creates the folder of a new mod with a valid manifest, a `Cargo.toml` pinned to the
supported Starling version, an `src/lib.rs` with a `/<mod> debug` command and state
cleanup, language files, and an `AGENTS.md` that explains Starling to an AI assistant.

```bash
python3 Tools/new_mod.py my_mod                          # native (Rust) mod
python3 Tools/new_mod.py my_mod --conteudo               # content only (assets and data, no Rust)
python3 Tools/new_mod.py my_mod --geckolib               # native mod with RustGeckoLib included
python3 Tools/new_mod.py my_mod --original "Some Mod"    # a port, with credits to the original
```

### `Tools/check_mod.py`: check and compile a mod

Checks a native mod in seconds without compiling it, then optionally runs a real
`cargo check`. Every message carries a code, the exact position and a hint that points
to the documentation.

```bash
python3 -I Tools/check_mod.py my_mod                                  # fast check (seconds)
python3 -I Tools/check_mod.py my_mod --cargo --sdk <Starling source>  # real compile
python3 -I Tools/check_mod.py my_mod --corrigir                       # apply safe fixes
```

```text
src/lib.rs:62:30: aviso[J002]: método no estilo Java (camelCase)
  dica: a API do Starling é snake_case e quase sem getters: `e.position(host)`, `event.player`
src/lib.rs:62:31: erro[A002]: `getHealth(host, ..)` não existe em nenhum handle da API
  dica: parecidos: `set_health` (Documentacao/API/Handles/LivingRef.md), `health` (...)
checagem rápida: 1 erro(s), 1 aviso(s)
```

| Code | Checks |
| --- | --- |
| `P` | Package: manifest, `Cargo.toml`, textures up to 512x512, JSON, data components |
| `S` | Rust syntax |
| `H`, `R` | Hooks and Parts: names and signatures |
| `I`, `A`, `E` | Imports, host and handle methods, event fields |
| `J` | Leftovers from Java (`null`, `getInstance()`, camelCase getters) |
| `G` | Global state that is not reset when the world changes |

The first `--cargo` run compiles the Starling SDK once (10 to 15 minutes); later runs
take seconds, because the build folder is shared between mods.

### `Tools/pack_smod.py`: package a mod

```bash
python3 -I Tools/pack_smod.py my_mod        # builds my_mod.smod
```

The packager validates the manifest and the native pin, accepts only allowed files,
rejects executables and links, checks JSON and texture sizes, and produces a
deterministic archive.

### `Tools/search_api.py`: search the Starling API

Answers "does this exist, and what is its exact signature?" from the API crates.

```bash
python3 -I Tools/search_api.py hurt                    # any name: method, hook, type
python3 -I Tools/search_api.py LivingRef::knockback    # one method, with its official comment
python3 -I Tools/search_api.py --metodos LivingRef     # every method of a handle
python3 -I Tools/search_api.py --texto scoreboard      # search the official comments
```

```text
LivingRef: 80 métodos
absorption, add_attribute_modifier, add_effect, alive, apply_consume_effect, arrow_count, ...
```

### Maintenance tools

| Tool | Purpose |
| --- | --- |
| `Tools/update_crates.py` | Copies the API crates of a new Starling version into `crates/`, with its license and without local paths |
| `Tools/generate_api_docs.py` | Regenerates `Documentacao/API` from the Starling source (official comments and signatures only) |

---

## The Starling API reference

APIs are confirmed in this order of trust:

1. **`crates/starling-12.05/`**: the Starling mod API crates and the code the build
   generates (`gerado/`). If a name is not there, it does not exist. Folder map:
   [`crates/starling-12.05/INDICE.md`](crates/starling-12.05/INDICE.md). Shortcut:
   `Tools/search_api.py`.
2. **`Documentacao/Lacunas/`**: APIs that were missing from the documentation, already
   verified against the source, with examples.
3. **`Documentacao/API/`**: the API organised by topic (hooks, handles, parts, registry,
   types), plus a NeoForge to Starling table for ports.

---

## RustGeckoLib: Blockbench models and animations

[`lib/RustGeckoLib/`](lib/RustGeckoLib/) is an unofficial adaptation of **GeckoLib
4.9.6** for Starling, written in Rust over the mod API with no external crates. It reads
the `.geo.json` and `.animation.json` files exported by Blockbench and animates entities,
blocks, items, armour and the player (first and third person), with controllers,
transitions, more than 30 easing curves, Molang, triggered animations and keyframe
events.

- Native mods: `python3 Tools/new_mod.py my_mod --geckolib`.
- Starmods: used automatically when a mob or block declares a model.
- Full guide: [`lib/RustGeckoLib/README.md`](lib/RustGeckoLib/README.md) (MIT license).

---

## Documentation and the shipping checklist

| Folder | Content |
| --- | --- |
| `Documentacao/API/` | The Starling API by topic, generated from the official comments |
| `Documentacao/Basicas/` | Basics and copies of the official Starling documentation |
| `Documentacao/Erros/` | Mistakes already made in real ports (symptom, cause, fix, prevention) and the checklist to follow before shipping a mod |
| `Documentacao/Lacunas/` | APIs found outside the documentation, with source and examples |

Before shipping, follow [`Documentacao/Erros/README.md`](Documentacao/Erros/README.md).
No mod should be called final before it has been tested in the game.

---

## Claude Code skills

[`skills/`](skills/) contains 15 skills that teach Claude Code the standards and the
workflow of this kit. Copy the folders you want into `.claude/skills/` of your project.

| Skill | Use |
| --- | --- |
| `padrao-rust-mod-nativo` | **Code standard**: Rust in native mods |
| `padrao-lua-starmod` | **Code standard**: Lua in starmods |
| `padrao-python-devtools` | **Code standard**: Python in this kit |
| `padrao-conteudo-e-assets` | **Code standard**: ids, textures, sounds, translations, manifest |
| `buscar-api-starling` | Confirm an API in the crates before using it |
| `novo-mod-nativo` | Start a native or content-only mod |
| `compilar-e-corrigir-mod` | Check, compile and fix a native mod |
| `empacotar-e-entregar-smod` | Package and ship a `.smod` |
| `ia-de-mob-no-tick` | Write mob AI that works in Starling |
| `port-de-mod-neoforge` | Port a NeoForge mod, with licenses and credits |
| `geckolib-modelos` | Use RustGeckoLib models and animations |
| `starmod-novo-recurso` | Add a feature to the StarlingNative compiler |
| `starmod-unbreakable` | Write and convert Lua 5.4 Unbreakable scripts |
| `atualizar-versao-starling` | Move the kit to a new Starling version |
| `versao-e-changelog` | Version numbers and changelogs |

`StarlingNative/skills/` has two more, for teaching starmods: `professor-starmod` (lessons
and exercises) and `revisor-starmod` (reviews a student's mod). The skills are written in
Portuguese.

---

## Language and English names

Every tool has an English name that runs the same program with the same options. The
Portuguese names keep working.

| English name | Portuguese name |
| --- | --- |
| `Tools/new_mod.py` | `Tools/novo_smod.py` |
| `Tools/check_mod.py` | `Tools/compilar.py` |
| `Tools/pack_smod.py` | `Tools/empacotar_smod.py` |
| `Tools/search_api.py` | `Tools/buscar_api.py` |
| `Tools/update_crates.py` | `Tools/atualizar_crates.py` |
| `Tools/generate_api_docs.py` | `Tools/gerar_api_docs.py` |
| `StarlingNative/tools/new_starmod.py` | `StarlingNative/ferramentas/novo_starmod.py` |
| `StarlingNative/tools/pack_starmod.py` | `StarlingNative/ferramentas/empacotar_starmod.py` |

Option names remain in Portuguese: `--conteudo` (content only), `--destino` (destination
folder), `--pasta` (folder), `--nome` (display name), `--autor` (author), `--corrigir`
(apply safe fixes), `--saida` (output folder).

StarlingNative messages follow `starconfig.toml`:

```toml
error_language = "en"  # compiler errors in English
log_language = "en"    # build log in English
```

---

## Installing a mod in the game

1. Import the `.smod` in the launcher (Mods tab), or copy it into the
   `sunrise-native-mods` folder.
2. Open the Mods tab and select **Compile**.
3. Restart the game.

---

## Tests

```bash
cd StarlingNative
python3 -m unittest discover -s testes     # compiler tests (seconds)
python3 testes/checar_cargo.py             # real cargo check of every example
```

`checar_cargo.py` requires cargo and the Starling source next to this folder
(`../starling/<version>/crates/sunrise-mod-api`).

---

## License and credits

DevTools is free software under the **GNU General Public License, version 3 only**
([LICENSE](LICENSE)), with two additional terms set out in [NOTICE.md](NOTICE.md):

- **Attribution.** Every copy or modified version must keep the credits of the original
  authors, and a modified version must state that it was modified and by whom.
- **Your mods are yours.** Files that DevTools copies or generates into a mod (such as
  the StarlingNative runtime and the code generated from a starmod) may be used under any
  license the mod author chooses.

You may use, copy, share and modify DevTools; every version you distribute must remain
open under the same terms.

Parts under other licenses:

| Path | License |
| --- | --- |
| `crates/`, `Documentacao/Basicas/Docs-oficiais/` | PolyForm Shield 1.0.0 with the Sunrise Additional Terms. Required Notice: Copyright The Sunrise contributors (https://github.com/sunrise-org/sunrise) |
| `lib/RustGeckoLib/` | MIT. Adaptation of GeckoLib by Gecko and the GeckoLib team |

**Credits:** Kojito Jacobe, with Claude (Anthropic). GeckoLib: Gecko, Eliot, AzureDoom,
DerToaster, Tslat and Witixin. Starling and Sunrise: The Sunrise contributors.
