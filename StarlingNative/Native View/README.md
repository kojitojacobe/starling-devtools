# Native View

English | [Português](README.pt-BR.md)

A viewer that runs in the browser and shows what a starmod (`.star`) contains, without
building it and without opening the game. **Experimental.** What it shows is a preview and can differ from the game; always check
in Starling before publishing a mod. It shows, it does not edit.

## How to use

1. Open `index.html` in a browser (Chrome, Edge, Firefox or Brave). No install, no
   internet, no server.
2. Click **Abrir .star** and pick a `.star`, or drag the file onto the page.
3. Pick something in the list on the left.

On a phone, the list opens from the **Conteúdo** button. Opening an `index.html` saved on
the phone does not always work (Android browsers open local files in a limited way); a
published page is the reliable way there, and is planned for later.

## What it shows

| Content | What you see |
| --- | --- |
| Textures | Any PNG under `assets/textures/`, magnified without blur, zoom from 1x to 32x (buttons, wheel or pinch), the size in pixels |
| Items | The item texture; without one, which vanilla item it looks like |
| Blocks | In 3D: the cube with its `texture`, or the JSON `model`; `shape` and `collision` as outlines |
| Mobs | The `.geo.json` in 3D with its texture and the `glow` layer, playing its animations |
| Particles | The particle of `behavior/particles/*.toml` coming out of a point above a floor grid, with play, pause, restart and how often a new one is born |

Blocks and mobs have a button for each part: **Textura** (off shows the bare shape),
**Geometria** (the edges of every face), **Ossos** (the pivot of each bone) and **Fundo claro** (for
dark models). The textures in use appear in the corner; click one to open it magnified. Block faces
follow Starling's model baking, and mobs follow RustGeckoLib, the library that draws them in the game.

Animations have play, pause, speed and a timeline you can drag. They are listed by the names in the
mob's `[animations]`, then the others in the file. Keyframes, easings, `catmullrom` and Molang follow
RustGeckoLib. Molang values that come from the game (such as `query.is_on_fire`) are 0 here, and a
notice says which. The viewer plays one animation at a time; it does not blend them or run
`behavior/controls/`.

What a `.star` does not carry cannot be shown: Minecraft's own textures become a coloured checker,
and a vanilla mob with a swapped texture shows only the texture.

Particles follow Starling's own rules: 20 ticks per second, `gravity` (0.04 blocks per
tick per unit), `friction` after the move and 0.7 more on the ground, `lifetime`,
`velocity` and `velocity_jitter`, `size` and `alpha` from the start to the end of the
life, and the frames of `textures` with `animation` (`age`, `loop`, `random`, `first`)
and `frame_ticks`.

Whenever the viewer does not show something exactly as the game would (a missing file,
the game's random default speed), a yellow notice says so.

Animation controls, Lua scripts,
recipes, sounds and screens are not part of the viewer.

## Tests

```sh
node --test tests/*.test.js
```

The tests read the `.star` files of `../exemplos/`.

## Credits

- Native View: Kojito Jacobe, with Claude. GPL-3.0 with the terms of the DevTools
  `NOTICE.md`.
- [three.js](https://threejs.org) r147 by the three.js authors, MIT
  (`vendor/LICENSE-three.txt`). `vendor/three.min.js` and `vendor/OrbitControls.js` are
  copied unchanged from the `three@0.147.0` package.
