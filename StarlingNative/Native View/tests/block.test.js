"use strict";
const test = require("node:test");
const assert = require("node:assert");
const star = require("../js/star.js");
const content = require("../js/content.js");
const block = require("../js/block.js");
const { loadStar } = require("./helpers.js");

const ALL = Object.fromEntries(["north", "south", "east", "west", "up", "down"].map((f) => [f, { texture: "#all" }]));
const slab = (extra, textures) => ({ textures: textures || { all: "m:block/x" }, elements: [{ from: [0, 0, 0], to: [16, 8, 16], faces: ALL, ...extra }] });
const near = (a, b) => a.flat().forEach((v, i) => assert.ok(Math.abs(v - b.flat()[i]) < 1e-6, `${JSON.stringify(a)} != ${JSON.stringify(b)}`));

test("elemento com 6 faces: textura, UV padrão e sombreado do jogo", () => {
  const w = [];
  const q = block.modelQuads(slab(), w);
  assert.strictEqual(q.length, 6);
  assert.ok(q.every((x) => x.texture === "m:block/x"));
  const [down, up, north] = q;
  assert.deepStrictEqual(north.uv, [[0, 0.5], [0, 1], [1, 1], [1, 0.5]]);
  assert.deepStrictEqual(north.corners, [[1, 0.5, 0], [1, 0, 0], [0, 0, 0], [0, 0.5, 0]]);
  assert.deepStrictEqual([down.shade, up.shade, north.shade, q[4].shade], [0.5, 1, 0.8, 0.6]);
  assert.deepStrictEqual(w, []);
});

test("#a aponta para #b; #z sem definição avisa uma vez só", () => {
  const w = [];
  assert.strictEqual(block.modelQuads(slab({}, { all: "#b", b: "m:block/y" }), w)[0].texture, "m:block/y");
  assert.deepStrictEqual(w, []);
  assert.strictEqual(block.modelQuads(slab({}, {}), w)[0].texture, null);
  assert.strictEqual(w.length, 1);
  block.modelQuads(slab({}, { all: "#all" }), w); // em círculo: não trava
});

test("rotação da face gira o UV", () => {
  const e = { from: [0, 0, 0], to: [16, 16, 16], faces: { up: { texture: "#all", uv: [0, 0, 8, 4], rotation: 90 } } };
  const [q] = block.modelQuads({ textures: { all: "m:block/x" }, elements: [e] }, []);
  assert.deepStrictEqual(q.uv, [[0, 0.25], [0.5, 0.25], [0.5, 0], [0, 0]]);
});

test("rotação do elemento, com e sem rescale", () => {
  const rotation = { origin: [8, 8, 8], axis: "y", angle: 45 };
  const plano = { from: [0, 0, 8], to: [16, 16, 8], faces: { south: { texture: "#all" } }, rotation };
  const um = (r) => block.modelQuads({ textures: { all: "x:y" }, elements: [{ ...plano, rotation: r }] }, [])[0].corners;
  const s = Math.SQRT1_2 / 2;
  near(um(rotation).slice(1, 3), [[0.5 - s, 0, 0.5 + s], [0.5 + s, 0, 0.5 - s]]);
  near(um({ ...rotation, rescale: true }).slice(1, 3), [[0, 0, 1], [1, 0, 0]]);
  near(um({ origin: [8, 8, 8], x: 0, y: 45, z: 0 }), um(rotation));
});

test("parent do Minecraft: os comuns têm forma; os outros avisam", () => {
  const w = [];
  const q = block.modelQuads({ parent: "minecraft:block/cube_bottom_top", textures: { top: "m:t", bottom: "m:b", side: "m:s" } }, w);
  assert.deepStrictEqual(q.map((x) => x.texture), ["m:b", "m:t", "m:s", "m:s", "m:s", "m:s"]);
  assert.strictEqual(block.modelQuads({ parent: "block/cross", textures: { cross: "m:c" } }, w).length, 4);
  assert.deepStrictEqual(w, []);
  assert.strictEqual(block.modelQuads({ parent: "minecraft:block/anvil" }, w).length, 0);
  assert.deepStrictEqual(w, ["modelo pai não está no .star: minecraft:block/anvil"]);
});

test("blocos dos exemplos: cubo com textura e modelo com texturas do Minecraft", async () => {
  let files = await star.readZip(await loadStar("bloco_sorteio"));
  let b = block.build(content.build(files).blocks[0], files, []);
  assert.strictEqual(b.quads.length, 6);
  assert.deepStrictEqual(b.textures, { texture: "assets/textures/block/bloco_sorte.png" });

  files = await star.readZip(await loadStar("blocos_avancados"));
  const w = [];
  b = block.build(content.build(files).blocks.find((x) => x.id === "spruce_chair"), files, w);
  assert.ok(b.quads.length > 6);
  assert.ok(w.every((x) => x.includes("textura do Minecraft")) && w.length > 0);
});

test("modelo que falta ou quebrado: erro legível", () => {
  const b = { model: "assets/models/block/a.json", toml: {} };
  assert.throws(() => block.build(b, new Map(), []), /não está no \.star/);
  assert.throws(() => block.build(b, new Map([[b.model, new TextEncoder().encode("{")]]), []), /JSON válido/);
});
