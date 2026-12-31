# Changelog

## DevTools 2.3.1 (2026-12-31)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Starmods made for 2.3.0 keep compiling without changes.

**Recompile starmods that have mobs with a script, `[[hitboxes]]` or animations chosen by the server.** Only a new package gets the fix.

Documentation, in Portuguese: https://kojitojacobe.github.io/starling-devtools/

### Fixed

- Creatures stuttered even with good FPS, because the server was slow. The generated code listened to
  `entity_tick_post`, which makes Starling stop at every mob in the world, including the ones of the game: 115 ms of
  each tick in a measurement on a phone, where the limit is 50. It now runs once per world and only visits the mobs of
  your mod. Played with a large mod, Ice and Fire: it ran smoothly on some phones and is still slow on a weaker one.
- The compiler of 2.3.0 said it was version 1.0.0.
- `Tools/new_mod.py`: the instructions written into new Rust mods recommended the same slow hook. If you made a Rust mod with
  them, see `Documentacao/Erros/09-desempenho.md` (in Portuguese) for the way out.

### Documentation

- How to find what makes the server slow with `/profiler`, in Performance and limits.
- Ice and Fire in the gallery, in a new RPG section, with its own page.

## DevTools 2.3.0 (2026-12-27)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Starmods made for 2.2.0 keep compiling. Some mistakes that Starling refused later, or skipped
in silence, are now errors when packing. Recompile mods with `chance` or `count` in drops, 3D armor or
`head_bone`: these had bugs, fixed below.

Documentation, in Portuguese: https://kojitojacobe.github.io/starling-devtools/

### What is new

This version grew out of porting a large mod, Ice and Fire: Dragons, to a starmod. The port was played
with these features, but not every option was tried one by one. If something does not do what the
documentation says, please open an issue: https://github.com/kojitojacobe/starling-devtools/issues

StarlingNative

- `seats` in `behavior/mobs/<name>.toml`: where each passenger sits, as `[side, height, front]`. The
  seats turn with the mob and grow with `minecraft:scale`.
- `:move_input()`: what the player is pressing to walk (right, jump, forward), from keyboard,
  controller or touch. With it, a script can drive a mount.
- Contracts understand mounts: `with player:vehicle() = mob` puts the player in `mob:passengers()`.
- Animated textures in blocks and items: `<name>.png.mcmeta` next to the PNG, in the format of Minecraft.
- `connects_to` in blocks: glass and the like that join their neighbors.
- `behavior/banner_patterns/<name>.toml`: banner patterns, also on shields.
- `type = "stonecutting"` in `behavior/recipes/`.
- `text` and `text_color` in `behavior/title/`, and `assets/texts/splashes.txt`: a line over the game version and the yellow
  phrases of the title screen.
- `sounds = { like = "minecraft:iron_chain", step = "coins" }` in blocks: your own sounds for breaking, stepping, placing and
  falling.
- `biomes` and `entity_types` lists that mix ids and `#tags` now become `neoforge:or`. Starling skipped those rules without an
  error on screen, so the mob never spawned.
- Recipes with `#forge:` tags are now an error when packing: Starling only has the `c:` ones.
- `minecraft:max_stack_size` and `minecraft:rarity` inside `[components]` of an item are now an error when packing: Starling
  refused the whole mod because of them. Use the `max_stack_size` and `rarity` fields.
- `:view_to(point, target, ticks)`: with a view opened by `:view_from`, the camera glides to another point without taking its
  eyes off the target.
- `:pack_into(item, text)` and `:unpack_held(point)`: puts a whole mob inside an item, with its data and the numbers kept by
  scripts, and brings it back.
- `behavior/books/<name>.toml` and `:open_book("name", "chapters")`: books with an index, chapters,
  pictures and items on the pages.
- `behavior/advancements/<name>.toml`: advancements, completed by having an item, by killing a mob, on
  joining, or by a script with `:give_advancement()`.
- `behavior/professions/<name>.toml` and `behavior/village_houses/<name>.toml`: villager professions
  with their own trades, and houses added to the villages of the game.
- `[screen]` in `behavior/forms/<name>.toml`: a menu with your own drawing and button places.
- `add_to` and `chance` in `behavior/loot/<name>.toml`: puts your items in the chests of the game.
- `[visual.held_item]` and `[visual.offhand_item]` of a mob: the item in its hand, drawn on a bone of
  the model.
- `:open_storage(player, rows, title)`, `:storage_count()` and `:drop_storage()`: a chest kept in the
  mob, with a real inventory screen.
- `:give_held_item(player)`: hands over the whole item, with its data, even when the hand of the
  player is full.
- `:show_form(menu, text, buttons)`: the third value shows only some of the buttons.
- `translucent = true` in `[visual]` of a mob: draws textures with partial transparency, for ghosts
  and the like.
- Fixed: `count`, `min_count`, `max_count` and `chance` in the drops of blocks and mobs were written
  in an old format that the game ignores without a warning. The loot tables now use the 26.3 format.
  Recompile mods that use them.
- Blocks: `tool`, `tool_level`, `tags`, `xp`, `silk_touch`, `blockstate` (one model per state), and
  `fortune` and `count_per` in `[[drops]]`.
- Items: `tags` and `[[damage_bonus]]` (more damage against a mob or a mob tag).
- Armor: `model` (3D armor from Blockbench, drawn by RustGeckoLib), `texture` and `equip_sound`.
- Mobs: `[[hitboxes]]`, body parts that take hits, each with its own damage multiplier.
- Ores: `distribution` and `air_exposure`.
- Creative tabs: `behavior/creative_tabs/<id>.toml`.
- `:real_ms()`: the real clock, in milliseconds.
- `:take_photo_from()` takes a short stamp for the corner of the photo, and people come out with a body,
  arms, legs and the color of their armor.
- RustGeckoLib: the `armorLeggingTorso` bone, the waist of the leggings.
- Fixed: armor with `model` was invisible, because the game only loads mod textures from
  `textures/entity/`. The compiler now puts a copy there, also for mob textures kept in other
  folders. Recompile mods that use it.
- RustGeckoLib 0.6.1 and 0.6.2: 3D armor follows the size of the player's body, and swimming, gliding, sleeping
  and dying.
- RustGeckoLib 0.6.0:
  - Fixed: the head of mobs with `head_bone` turned the wrong way, except when facing south. Recompile
    mods that use it, and undo any correction made in the model.
  - Glow layers draw only the faces that have a visible pixel in the glow texture.
  - `[triggers]`: `bones` plays an animation on some bones only, together with the other triggers.
    Triggers now blend out, and looping ones also show to players who arrive later.
  - `[render.look]`, `[[render.trail]]` and `[render.lean]`: the whole neck looks, the tail lags behind in
    turns, and the body leans in flight.
  - `[render.lod]`: far mobs animate less often and hide small bones. The distances grow with the mob.
  - `[render] part_light`: each part of a large mob takes the light of the place where it is.
  - `Look.layers` and `Layer.region`: extra layers for each look, drawn from a small crop of the
    texture. Faces outside the crop are not drawn.
- `[visual.layers.<name>]` and `layers` in `[visual.variants.<name>]`: extra layers (eyes, spots) that
  change with the variant, with `glow` and `region`.
- `options` in `[visual.layers.<name>]`, with `:set_layer("saddle", "red")` and `:layer("saddle")`: a layer that
  a script puts on one mob, whatever its variant.
- `behavior/loot/<id>.toml`: loot tables for chests (`rolls`, `count`, `weight`, `enchant`).
- `script` in `behavior/mobs/<name>.toml`: several mobs can share one script.
- Blocks: `revert`, for blocks placed by a script that turn back into another block with time.
- `:hurt()` takes who caused the damage, as a third argument.
- `:block_hardness(point)`.
- `:stop_animation("name")` stops one trigger, and `:render_stat("faces")` reads the drawing cost.
- The `minerio_rubi` example now needs an iron pickaxe and works with Fortune and Silk Touch.

## DevTools 2.2.0 (2026-12-24)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Starmods made for 2.1.0 keep compiling without changes.

Documentation, in Portuguese: https://kojitojacobe.github.io/starling-devtools/

### What is new

Intruder

- It answers towers. When the player hides on top of a pillar of blocks, it builds another one
  beside it, up to the same height, and leaps. From farther away, it builds a bridge first. If there
  is no room for a second tower, it still climbs. The numbers come from training in a simulation.
- Under the bed, the player can look around: all the way to the sides, and 30 degrees up and down.
- It remembers a lost player for 8 seconds (it was 5) and searches a slightly larger area.
- The mod now has its own repository, where it starts at 1.0.0: https://github.com/kojitojacobe/Intruder
- Tested in the game.

StarlingNative

- `:view_from(point, target, ticks, turn, tilt)`: two new optional values say how many degrees the
  player may look to the sides (180 = all the way around) and up and down. Works with touch,
  mouse and controller. Without them the camera stays fixed, as before. Tested in the game with
  Intruder.
- `:take_photo_from(point, target)`: photographs the player from any point, in secret, with the
  player in the picture. The photo is kept with the world until `:drop_hidden_photo(point, name)` or
  `:give_hidden_photo(name)`. Not tested in the game yet.

- 328 new script methods (868 in total), all in English names:
  - directions and groups: `:pos_behind`, `:is_facing`, `:is_behind`, `:monsters_near`, `:hurt_near`,
    `:push_near`, `:dash`, `:leap_to`, `:teleport_behind`, `:flee_from`;
  - block shapes and terrain: `:fill_sphere`, `:hollow_box`, `:block_line`, `:can_spawn`, `:spawn_group`,
    `:raid_wave`, `:moon_phase`;
  - particle shapes: `:particle_line`, `:particle_ring`, `:particle_sphere`, `:particle_spiral`;
  - floating displays: background, light, tilt, offset, smooth movement and `:animate_display`;
  - inventory: `:has_item`, `:sort_inventory`, `:transfer_item`, `:repair_inventory`, `:unequip`;
  - body, player, mob AI, minecarts, arrows, villagers and teams;
  - copper and wax (`:age_copper`, `:wax_block`), day speed (`:set_day_speed`, `:pause_time`), forced chunks, spawn
    limits, raids, the dragon and open menus (`:open_container`, `:cursor_item`);
  - whole groups at once: `:gather_near`, `:glow_near`, `:target_near`, `:stop_near`.
- 329 new function triggers (541 in total). Some examples: `midnight`, `enter_village`, `monster_near`, `targeted`,
  `walk_stop`, `held_change`, `health_change`, `fall_damage`, `break_ore`, `mob_death`, `mob_spawn`, `chest_open`,
  `jukebox_play`, `dragon_win`, `door_open`, `lamp_on`, `wax_on`, `anvil_land`, `kill_monster` and `idle_start`.
  `block_on` and `block_off` cover levers, buttons and pressure plates.
- Scripts can read the chat: the `chat_message` trigger gives the text in `:event_id()`.
- Boss bars can darken the sky, add fog and play the boss music (`:set_boss_bar_darkness`, `:set_boss_bar_fog`,
  `:set_boss_bar_music`), and `:add_trade` gives a villager a new trade.
- 50 new script events: 37 for mobs (`on_player_near`, `on_lose_target`, `on_enter_darkness`, `on_noise`...), 9 for
  effects, 3 for blocks (`on_mob_step`, `on_mob_land`, `on_gone`) and 1 for items (`on_try_pickup`).
- All of them were checked with the real Rust compiler against the Starling source. The test starmod compiles and runs
  in the game, but there are too many to try one by one. If one does not do what the documentation says, please open an issue with its name and what
  happened: https://github.com/kojitojacobe/starling-devtools/issues

Site and editors

- Every function trigger now has its own card on the site: when it runs, who `jogador` is, what `:event_id()`,
  `:event_value()` and `:event_pos()` give, and an example ready to copy. Methods and events already had one.
- New page that shows which Starling hook each trigger and event comes from.
- The reference in `docs/04-referencia/` has an example for every method and the same data for every trigger.
- The Intruder page has screenshots taken in the game.
- Editor extensions 0.3.1 (Zed and VS Code): they know the new methods and events, and the new values of
  `:view_from`.

### Credits

Kojito Jacobe, with Claude (Anthropic). The credits of Intruder's photos, voices and sounds are on
its page: https://kojitojacobe.github.io/starling-devtools/exemplos/intruder/

## DevTools 2.1.0 (2026-12-23)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Starmods made for 2.0.0 keep compiling, with warnings that show the new names; only
`.wav`, `.mp3` and `.flac` sounds, which Starling never played, are now refused.

Documentation, in Portuguese: https://kojitojacobe.github.io/starling-devtools/

### What is new

Intruder, a horror concept mod

- A whole mod made as a starmod: it watches the player from the trees by day and enters their
  house at night. It has scares and blood. Read about it and download it at
  https://kojitojacobe.github.io/starling-devtools/exemplos/intruder/
  - `IntruderConcept.smod` is the mod to play and `IntruderConcept.star` is its full source.
  - Tested in the game: the night, the day events, the poses and the entries through the door, the
    window and the wall.

StarlingNative

- Clearer names. The old ones still compile, with a warning that shows what to change:
  - `behavior/interface/` is now `behavior/hud/` and `behavior/screens/` is now `behavior/overlays/`.
  - Scripts of new mobs go in `behavior/scripts/mobs/`, like items and blocks already did.
  - No more `[entity]`, `[vanilla]`, `[effect]`, `[particle]`, `[damage_type]`, `[screen]`,
    `[interface]` and `[func]` headers: their keys go at the top of the file.
  - `:show_hud`, `:hide_hud`, `:set_hud_value`, `:set_hud_text`, `:show_overlay` and `:hide_overlay`
    replace `:show_ui`, `:hide_ui`, `:set_ui_value`, `:set_ui_text`, `:show_screen` and `:hide_screen`.
- Sounds are checked: a file that is not real Ogg Vorbis is now an error, and a stereo sound gives
  a warning. `.wav`, `.mp3` and `.flac` used to compile, but Starling does not play them; they are
  now refused.
- One mob, several looks: `[visual.variants.<name>]` with its own `texture` (or a list that plays
  in sequence), `glow` and `model`. Scripts change it with `mob:set_variant("name")` and read it
  with `mob:variant()`; the look is saved with the mob. `[visual].billboard = true` keeps a flat
  figure facing the viewer. Tested in the game.
- `:wake_up()` gets a sleeping player out of bed, `:set_sign_text(point, text, color, glowing)`
  writes on signs, and the `use_block` trigger runs when the player right-clicks or taps a block.
  `:stop_sound(sound, channel)` can stop a single channel, such as `"music"`. Tested in the game.
- `:has_path(from, to)` tells whether a mob can walk between two points, opening wooden doors. It is a
  short search (up to 1000 places), so far or very winding targets answer `false`. Checked on small
  maps outside the game, and in the game with Intruder.
- Overlays: `hide_buttons = true` also hides the touch buttons while the overlay is open, like F1.
  Tested in the game with Intruder.
- `:mute_world(ticks)` silences the world for one player: only your mod's sounds play. Not tested in
  the game yet.
- `:take_photo_from()` photos are now developed like a cheap camera's: block textures, torch light, grain,
  blur, zoom on the player and an optional date stamp. Not tested in the game yet.
- `:shake_screen(strength, ticks)` shakes a player's camera without moving their aim, and follows
  the game's "Distortion Effects" option. Tested in the game with Intruder.
- `:view_from()` now puts the camera at the exact point. Before, the view slid down through blocks
  for about half a second when the point was close to the ground. Tested in the game with Intruder.
- Fixed: `math.random()` and `chance()` gave the same sequence every time the game opened, so random
  events always came in the same order. They now start from the clock. The same was fixed in the
  extra drops of vanilla mobs. Photo ids also repeated between sessions, so a new photo could
  replace an old one. Mods need to be compiled again to get the fix.
- Fixed: `text:sub(i, j)` returned the last letter when `i` was past the end; it now returns an empty
  text, like Lua.
- Overlays accept a large image cut into equal pieces: `image = [["a1.png", "a2.png"], ["b1.png", "b2.png"]]`.
  Tested in the game.
- Ores that generate in the world: `behavior/worldgen/*.toml` (`block`, `deepslate_block`,
  `replaces`, `biomes`, `height`, `vein_size`, `per_chunk`). Example: `minerio_rubi`. Tested in
  the game.
- Lists in scripts: `{1, 2, 3}`, `t[i]`, `t[i] = v`, `#t`, `ipairs`, `table.insert`,
  `table.remove`, `table.concat` and `table.sort`, in locals, `vars`, constants, function
  parameters and class fields. Unbreakable types: `{number}`, `{Mage}`, `{{number}}`.
  Contracts (`.target`) accept lists of numbers, texts, booleans and `vec`.
- `require("lib/name")`: scripts can share functions, constants and classes from
  `behavior/scripts/lib/`. A module can have its own contract.
- Menus with buttons: `behavior/forms/*.toml` with text, toggle, choice and slider inputs, the
  `on_submit(player, button, values)` event and `player:show_form("name")`. Uses the game's own
  dialog window. Example: `loja_npc`.
- Blocks that store items: `storage` (9 to 54 slots) opens the game's chest screen. New methods
  read and change any container: `:container_size`, `:container_item`, `:container_count`,
  `:count_container_item`, `:add_container_item`, `:take_container_item`. Example: `armario`.
- Mod keys: the `key` trigger runs a function when the player presses a key, which can be changed
  in Options > Controls.
- List methods: `map`, `filter`, `reduce`, `find`, `some`, `every`, `sort_by`, `contains`,
  `position`, `sub`, `reverse`, `shuffle`, `copy`, `random`, `sum`, `min` and `max`, with
  `function(x) ... end` written in place.
- Menus, storage, keys and list methods compile and pass the tests; not tested in the game yet.
- New example: `listas`. Lists and `require` were tested in the game.
- Armor: `[armor]` in an item (`slot`, `material`, `defense`, `toughness`, `knockback_resistance`,
  `repair_item`), with your own texture on the body or a game material. `[armor.set_bonus]` gives
  effects while the whole set is worn. New methods: `:armor_set` and `:armor_pieces`.
- Villager trades: `behavior/trades/*.toml` for the 13 professions and the wandering trader.
- 64 food methods: what each food gives, hunger, eating, cooking, inventory food, crops, cake,
  honey, composter, cauldron and campfire. Examples: `armadura_rubi` and `cozinha`.
- 27 new animation states for `[when]`: `attacking`, `has_target`, `chasing`, `on_fire`, `in_lava`,
  `under_water`, `jumping`, `falling`, `climbing`, `riding`, `ridden`, `low_health`, `frozen`,
  `using_item`, `blocking`, `tamed`, `holding_item`, `armored`, `looking_up`, `looking_down`,
  `upside_down`, `roaring`, `sniffing`, `emerging`, `digging`, `long_jumping` and `spinning`.
- Armor, trades, food methods and the new animation states compile and pass the tests; not tested
  in the game yet.
- Projectiles: `behavior/projectiles/*.toml` with your own texture, model or a throwable item, plus
  damage, speed, gravity, piercing, fire, effects, explosion, trail and sounds. `:shoot("name",
  target, angle)` fires one from any script, and `behavior/scripts/projectiles/*.lua` has
  `on_launch`, `on_tick`, `on_hit`, `on_hit_block` and `on_expire`. Example: `magia`. Compiles and
  passes the tests; not tested in the game yet.
- The site has an examples gallery with a Terror category, and its pages can have images.
- 536 script methods, 212 function triggers and 179 script events in total.

Native View

- Blocks and mobs in 3D, with their texture and geometry (edges, bones, `shape` and
  `collision`). Mob geometry was compared with the code that runs in the game on 174 real models.
- Mob animations, with play, pause, speed and a timeline. Compared with the code that
  runs in the game on 2203 real animations.

RustGeckoLib 0.5.0

- `GeoEntityRenderer` can change texture, glow and model per entity (`look_for`) and keep a flat
  figure facing the camera (`billboard`). Compatible with 0.4.0.

Editors and tests

- Editor extensions 0.3.0 (Zed and VS Code): they know the new methods, events and names, and suggest
  the `vars` that come after a list.
- `testes/jogo/`: a starmod that checks StarlingNative inside the game (`/sn_test`).

### How to use

1. Open an old starmod and compile it: the warnings say which folder, header or method to rename.
2. To give a mob several looks, add `[visual.variants.<name>]` and call `mob:set_variant("<name>")`.
3. To share code between scripts, put it in `behavior/scripts/lib/` and use `require("lib/name")`.
4. Ores only appear in parts of the world that were not generated yet.
5. Test menus, storage, armor, trades and projectiles in the game before publishing a mod that
   uses them.

### Credits

Kojito Jacobe, with Claude (Anthropic). The credits of Intruder's photos, voices and sounds are on
its page.

## DevTools 2.0.0 (2026-12-22)

Works on Starling 0.9.2 (API of preview-2026.12.05, pin `7a34d592`), with support for
`.smod`. Mods built with 1.3.0 keep compiling without changes.

### What is new

StarlingNative

- 200 new script methods. They were verified by compilation and have not
  been tested in the game yet.
  - Entities (50): body and head rotation, size and pose, the block below, leashes,
    vehicles and passengers, gliding, travel between dimensions, named attribute modifiers
    (`:add_modifier`) and item use (`:start_using_item`).
  - Players and items (50): enchantments (`:enchant_held`), item descriptions, inventory
    and ender chest slots, statistics, advancements, recipes, private sounds, Tab list
    texts, nicknames, vanish, kick, last death and respawn positions.
  - World and blocks (50): `:find_biome`, `:find_structure`, `:find_block`,
    `:count_blocks`, `:replace_blocks`, `:place_block` (whole doors and beds),
    `:place_feature`, `:place_structure`, block, biome and item tags, fluids, rays, free
    space, world border, bone meal, cracks and loot tables.
  - Mobs and more (50): home area (`:set_home`), path costs, doors, removing goals,
    projectiles (`:shoot_at`, `:throw_projectile`), arrow damage, villagers, items on the
    ground, floating text, block and item displays, and teams.
- 200 new hooks: 125 function triggers (210 in total) and 75 script events. They were also
  verified by compilation only.
  - Player (50 triggers): `attack`, `break_block`, `place_block`, `hurt`, `deal_damage`,
    `jump`, `fall`, `death`, `mount`, `ring_bell`, `run_command`, `effect_add` and more.
  - World (50 triggers): `explosion`, `crop_grow`, `tree_grow`, `furnace_smelt`,
    `raid_start`, `creeper_charged`, `portal_light`, `weather_change`, `night_skip` and
    more. The function runs for the nearest player, or for every player when the whole
    world changes.
  - Mobs (50 events): `on_loot`, `on_convert`, `on_split`, `on_explosion`,
    `on_effect_check`, `on_jump_power`, `on_walk_speed`, `on_griefing`, `on_despawn` and
    more.
  - Items, blocks and player state (50): `on_kill`, `on_shoot` and `on_swap` on items;
    `on_step`, `on_land` and `on_open` on blocks; triggers such as `sneak`, `swim`,
    `low_health` and `biome_change`.
- 50 more script events, also verified by compilation only:
  - Effects (15): `on_hurt`, `on_attack`, `on_heal`, `on_death`, `on_cleanse`,
    `on_effect_check` and more. Effect scripts had only three events before.
  - Mobs (15): `on_enter_water`, `on_land`, `on_low_health`, `on_night_start`, `on_stared`,
    `on_looting` and more.
  - Items (12): `on_equip`, `on_unequip`, `on_wear`, `on_offhand`, `on_cast`, `on_bite`,
    `on_fish` and more.
  - Blocks (8): `on_sneak`, `on_jump`, `on_enter`, `on_inside`, `on_exit`, `on_close`,
    `on_shot` and `on_explode`.
- The reference now says that the `bucket_empty` and `place_hanging` triggers only run for
  players who joined a server.
- `:event_pos()`, `:event_id()` and `:event_value()` tell a function where the trigger
  happened, what it was about and how much (456 methods in total).
- Full shader support, verified by compilation and with Starling's own GLSL translator, but
  not tested in the game yet:
  - Screen filters accept a `<name>.toml` with values, textures, stored images
    (`[targets]`) and several passes (`[[passes]]`), a vertex shader and shared
    `#include <file.glsl>` files.
  - `levels` gives a filter a strength that scripts change with
    `:set_post_effect_strength("fog", 0.5)`. `:post_effect_strength` and
    `:has_post_effect` read it back.
  - New names inside filters: `TIME`, `Strength`, `sceneDistance`, `scenePosition`,
    `InSize` and `OutSize`.
  - `spectator_shader` on a mob sets the filter seen through its eyes in spectator mode.
  - `assets/shaders/core/` replaces the Minecraft shaders that Starling reads: sky, stars,
    clouds, text, block outline and lightmap.
  - `assets/shaderpack/` ships a whole Iris shader pack inside the mod. The player picks it
    once in the game's shader menu.
  - GLSL errors in filters show up when compiling, with file and line, if
    `glslangValidator` is installed.
- Fixed the documentation of `DepthSampler`: 1 is next to the camera and 0 is the sky. It
  said the opposite.
- New examples `exemplos/filtros` and `exemplos/shaderpack_simples`.
- Contracts for Lua 5.4 Unbreakable. An optional `amuleto.target` next to `amuleto.lua` says
  what its functions must do, and the mod only compiles if they do it:
  - `(10, 3) == 7` is an example and `always result >= 0` is a rule, tested with up to 300
    inputs. `when` limits the inputs and `with` sets the fields of an object.
  - The error shows the simplest input found that breaks the contract.
  - A warning points out weak contracts: the ones that would still pass if a `+` in the
    script became a `-`.
  - Events such as `on_hurt` and `on_tick` run against a stand-in for the game.
    `with mob:health() = 5` says what the script reads, `() calls mob:heal(2)` checks what
    it did and `(10) then mob.vars.anger == 1` checks how things ended up. If the script
    reads something the contract did not set and that has no default, the error asks for it.
  - Contracts check the decisions of a script, not the game itself: there is no armor,
    pathfinding or physics. The file is not included in the `.smod`.
  - New example `exemplos/contratos`.
- Extensions for Zed (`starlingnative-zed.zip`) and VS Code (`starlingnative-vscode.vsix`),
  with their source in `StarlingNative/editor`:
  - The compiler runs when you save and its errors, including broken contracts, are
    underlined in the file.
  - Completion of methods, events, `vars`, classes and contract words.
  - Colors for `.target` files and icons for `.target` and `.star`. In Zed the icons come in
    a copy of Material Icon Theme called "Material + StarlingNative".
- Documentation: a new "Propriedades do TOML" section on the site explains every property of
  every TOML file, with accepted values and defaults. Its examples are compiled by the tests,
  which also fail if a property is missing. There are also install guides for both editor
  extensions, for Linux, macOS and Windows, and how to download DevTools.
- `ferramentas/conferir_starmod.py` checks the folder of a starmod and prints the problems as
  JSON, without creating any file in it.
- New example `exemplos/reacoes`: damage meter, warnings, a changed creeper, a
  trampoline block and an effect.
- The new methods live in separate files that are only added to the mods that use them, so
  other mods do not take longer to compile.
- New example `exemplos/comandos_uteis`: `/explorar`, `/reforcar`, `/guarda` and `/placa`.
- The reference on the site has three new pages: mobs and villagers, projectiles, and
  displays and teams.

### How to use

1. Call the methods from any script event with access to the world, for example
   `player:enchant_held("minecraft:sharpness", 5)`.
2. `:find_biome` and `:find_structure` are heavy: use them in commands, not in `on_tick`.
3. Searches that find nothing return `vec(0, 0, 0)`; check with `result:length() == 0`.
4. The new triggers run one tick after what happened and only observe. To prevent
   something, use a script event that returns `false`.
5. Shaders in `assets/shaders/core/` can stop the game from opening if they have an error.
   Test them in the game before publishing.

### Credits

Kojito Jacobe, with Claude (Anthropic).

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
