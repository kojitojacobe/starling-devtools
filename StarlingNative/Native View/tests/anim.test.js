"use strict";
const test = require("node:test");
const assert = require("node:assert");
globalThis.THREE = require("../vendor/three.min.js");
const star = require("../js/star.js");
const content = require("../js/content.js");
const molang = require("../js/molang.js");
const anim = require("../js/anim.js");
const geo = require("../js/geo.js");
const model = require("../js/model.js");
const { loadStar } = require("./helpers.js");

const calc = (src, vars) => molang.parse(src)(new Map(Object.entries(vars || {})));
const one = (rotation, extra) => {
  const w = [];
  return anim.parse({ animations: { a: { bones: { b: { rotation } }, ...extra } } }, w).get("a") || w;
};
const at = (rotation, seconds) => anim.poseAt(one(rotation), seconds * 20).get("b").rotation;

test("Molang: contas, precedência e funções em graus", () => {
  assert.strictEqual(calc("1 + 2 * 3"), 7);
  assert.strictEqual(calc("-(2 + 1) ^ 2"), 9); // o menos vem antes da potência, como no jogo
  assert.strictEqual(calc("math.sin(90) + Math.clamp(5, 0, 2)"), 3);
  assert.strictEqual(calc("math.lerp(0.25, 0, 8)"), 2);
  assert.strictEqual(calc("q.anim_time * 2", { "query.anim_time": 1.5 }), 3);
  assert.strictEqual(calc("q.x > 1 ? 5 : 6", { "query.x": 2 }), 5);
  assert.strictEqual(calc("v.a = 3; return v.a * 2; 9"), 6);
  assert.strictEqual(calc("v.nada ?? 4"), 4);
  assert.strictEqual(calc("5 / 0"), 5);
  assert.throws(() => calc("1 +"), /termina/);
  assert.throws(() => calc("(1"), /falta '\)'/);
});

test("Molang que depende do jogo avisa uma vez; com erro, só aquela animação sai", () => {
  const w = [];
  const bones = { b: { rotation: ["query.is_on_fire", "query.is_on_fire", "query.anim_time"] } };
  const list = anim.parse({ animations: { a: { bones }, ruim: { bones: { b: { scale: "1 +" } } } } }, w);
  assert.deepStrictEqual([...list.keys()], ["a"]);
  assert.strictEqual(w.length, 2);
  assert.ok(w.some((x) => x.includes("query.is_on_fire")) && w.some((x) => x.includes("ruim")));
});

test("keyframes: meio do caminho, pontas, pre/post e degrau", () => {
  const linear = { 0: [0, 0, 0], "1.0": [10, 0, 0] };
  assert.deepStrictEqual(at(linear, 0.5), [5, 0, 0]);
  assert.deepStrictEqual(at(linear, 2), [10, 0, 0]);
  const salto = { 0: [0, 0, 0], "1.0": { pre: [0, 0, 0], post: [10, 0, 0] } };
  assert.strictEqual(at(salto, 0.99)[0], 0);
  assert.strictEqual(at(salto, 1)[0], 10);
  assert.strictEqual(at({ 0: [0, 0, 0], 1: { vector: [10, 0, 0], easing: "step" } }, 0.7)[0], 5);
  assert.strictEqual(at({ 0: [0, 0, 0], 1: { vector: [10, 0, 0], easing: "easeOutQuad" } }, 0.5)[0], 7.5);
  assert.deepStrictEqual(at(7, 3), [7, 7, 7]);
});

test("catmullrom passa pelos pontos e usa os vizinhos", () => {
  const k = (v) => ({ post: [v, 0, 0], lerp_mode: "catmullrom" });
  const c = { 0: k(0), 1: k(10), 2: k(10), 3: k(0) };
  assert.strictEqual(at(c, 1)[0], 10);
  assert.strictEqual(at(c, 1.5)[0], 11.25);
});

test("duração e repetição", () => {
  assert.strictEqual(one({ 0: [0, 0, 0], 1.5: [1, 0, 0] }).length, 30);
  assert.strictEqual(one([1, 2, 3]).length, Infinity);
  assert.strictEqual(one(1, { animation_length: 2, loop: "hold_on_last_frame" }).loop, "hold");
  assert.strictEqual(one(1, { loop: true }).loop, "loop");
  assert.strictEqual(one(1).loop, "once");
});

test("a lista usa os nomes do mob e avisa o que falta no arquivo", () => {
  const w = [];
  const list = anim.parse({ animations: { "a.idle": {}, "a.extra": {} } }, w);
  assert.deepStrictEqual(anim.listOf(list, { idle: "a.idle", walk: "a.walk" }, w),
    [{ label: "idle", name: "a.idle" }, { label: "a.extra", name: "a.extra" }]);
  assert.ok(w[0].includes("a.walk"));
});

test("mob_animado: a pose entra nos grupos com os sinais do jogo e volta ao repouso", async () => {
  const files = await star.readZip(await loadStar("mob_animado"));
  const mob = content.build(files).mobs[0];
  const { bones } = geo.parse(JSON.parse(star.text(files.get(mob.geo))), []);
  const w = [];
  const list = anim.parse(JSON.parse(star.text(files.get(mob.animation))), w);
  assert.deepStrictEqual(w, []);
  const pose = anim.poseAt(list.get(mob.animations.idle), 20);
  assert.deepStrictEqual(pose.get("cabeca").rotation, [5, 0, 0]);
  const { groups } = model.buildRig(bones, () => {}).userData;
  const head = groups[bones.findIndex((b) => b.name === "cabeca")];
  anim.apply(bones, groups, pose);
  assert.ok(Math.abs(head.rotation.x + 5 * Math.PI / 180) < 1e-9);
  anim.apply(bones, groups, new Map([["cabeca", { position: [16, 0, 0], scale: [2, 2, 2] }]]));
  assert.strictEqual(head.position.x, -1);
  assert.strictEqual(head.scale.y, 2);
  anim.apply(bones, groups, null);
  assert.ok(head.rotation.x === 0 && head.position.x === 0 && head.scale.y === 1);
});
