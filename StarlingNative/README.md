# StarlingNative

English | [Português](README.pt-BR.md)

**Documentation website (Portuguese): https://kojitojacobe.github.io/starling-devtools/**

A compiler, written in Python, that turns **starmods** (`.star`: TOML + Lua scripts +
assets) into `.smod`, the mod format of Starling. Whoever writes the addon does not
write Rust: the Lua scripts are translated to Rust at compile time, and mistakes show up
before the mod reaches the game.

```sh
python3 tools/new_starmod.py my_mod                  # creates a starter starmod in ./my_mod
python3 tools/pack_starmod.py my_mod                 # builds my_mod-0.1.0.star and .smod
python3 -m core exemplos/mob_zumbi/mob_zumbi.star     # builds exemplos/mob_zumbi/mob_zumbi.smod
python3 -m unittest discover -s testes                # compiler tests
python3 docs/gerar_referencia.py                      # regenerates docs/04-referencia/ after changing the core
```

To see the textures, items and particles of a `.star` without building it, open
[`Native View/index.html`](Native%20View/README.md) in a browser (experimental).

What a starmod can do: new mobs (with GeckoLib models and animations), vanilla mob
changes, items, blocks, recipes, spawn rules, effects and potions, particles, screen
filters, damage types, HUD, overlays, mod options, and Lua scripts for mobs, items, blocks,
effects and functions (commands, timers, player and world
events) with 456 methods, 210 function triggers and more than 150 script events, including
data saved with the world.

Two script languages, chosen in `starconfig.toml`:

- `lua = "5.4"` (default): a subset of Lua 5.4.
- `lua = "5.4-unbreakable"`: the same Lua with **required types** and **classes**, in a
  TypeScript-like style (`local hp: number = 20`, `class Wizard ... end`).

Compiler messages are in Portuguese by default; `error_language = "en"` in
`starconfig.toml` switches them to English.

**Documentation (Portuguese for now): [docs/README.md](docs/README.md)**

| Folder | What it has |
| --- | --- |
| [docs/01-comecando/](docs/01-comecando/01-o-que-e.md) | what it is, compiling, `.star` layout, manifest, examples |
| docs/02-conteudo/ | one page per kind of TOML file (mobs, items, effects, options...) |
| [docs/propriedades/](docs/propriedades/01-como-ler.md) | every property of every TOML file, with values and defaults |
| [docs/editores/](docs/editores/01-instalar-no-zed.md) | installing and using the Zed and VS Code extensions |
| [docs/03-scripts/](docs/03-scripts/01-como-funcionam.md) | Lua scripts: language, mobs, items, blocks, effects, functions, [Lua 5.4 Unbreakable](docs/avancado/02-lua-unbreakable.md) |
| [docs/04-referencia/](docs/04-referencia/README.md) | every method, event and trigger (generated from the code) |
| docs/05-desenvolvimento/ | architecture, tests, adding features, keeping the docs up to date |
| `exemplos/` | example starmods (source in `fonte/`, plus the `.star` and `.smod`) |
| `skills/` | Claude skills that teach starmod (`professor-starmod`) and review a student's mod (`revisor-starmod`); in Portuguese |

Requirements: Python 3.11 or newer, no external dependencies.
