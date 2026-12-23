"use strict";
const test = require("node:test");
const assert = require("node:assert");
globalThis.THREE = require("../vendor/three.min.js");
const star = require("../js/star.js");
const content = require("../js/content.js");
const geo = require("../js/geo.js");
const model = require("../js/model.js");
const { loadStar } = require("./helpers.js");

const doc = (bones, extra) => ({ "minecraft:geometry": [{ description: { texture_width: 64, texture_height: 64, ...extra }, bones }] });
const face = (bone, name) => bone.quads.find((q) => q.face === name);
/** Lado da textura que aparece em x menor e x maior da face: o que revela um espelhamento. */
const uAtX = (q, pick) => q.uv[q.corners.findIndex((c) => c[0] === pick(...q.corners.map((k) => k[0])))][0] * 64;

test("UV de caixa: as seis áreas", () => {
  const at = (f) => geo.boxUv(0, 0, [8, 8, 8], f);
  assert.deepStrictEqual(at("north"), [8, 8, 8, 8]);
  assert.deepStrictEqual(at("up"), [8, 0, 8, 8]);
  assert.deepStrictEqual(at("down"), [16, 8, 8, -8]);
  assert.deepStrictEqual(at("east"), [0, 8, 8, 8]);
  assert.deepStrictEqual(at("west"), [16, 8, 8, 8]);
  assert.deepStrictEqual(at("south"), [24, 8, 8, 8]);
});

test("cubo: X espelhado, inflate e o mesmo UV do teste da RustGeckoLib", () => {
  const cube = { origin: [1, 0, -2], size: [8, 12, 4], uv: [16, 16], inflate: 0.5 };
  const [b] = geo.parse(doc([{ name: "body", cubes: [cube] }]), []).bones;
  assert.strictEqual(b.quads.length, 6);
  const n = face(b, "north");
  assert.deepStrictEqual([Math.min(...n.corners.map((c) => c[0])), Math.max(...n.corners.map((c) => c[0]))], [-9.5 / 16, -0.5 / 16]);
  assert.ok(n.corners.every((c) => c[2] === -2.5 / 16));
  assert.deepStrictEqual([uAtX(n, Math.min), uAtX(n, Math.max)], [28, 20]);
  const [m] = geo.parse(doc([{ name: "body", mirror: true, cubes: [cube] }]), []).bones;
  assert.deepStrictEqual([uAtX(face(m, "north"), Math.min), uAtX(face(m, "north"), Math.max)], [20, 28]);
});

test("UV por face: só as faces ditas; lado sem área some", () => {
  const uv = { north: { uv: [8, 8], uv_size: [8, 8], uv_rotation: 90 }, up: { uv: [0, 0], uv_size: [8, 0] } };
  const [b] = geo.parse(doc([{ name: "b", cubes: [{ origin: [0, 0, 0], size: [8, 8, 0], uv }] }]), []).bones;
  assert.deepStrictEqual(b.quads.map((q) => q.face), ["north"]);
});

test("ossos: pai antes do filho, pivô e rotação com os sinais do jogo", () => {
  const w = [];
  const g = geo.parse(doc([
    { name: "head", parent: "body", pivot: [2, 12, 0], rotation: [10, 20, 30] },
    { name: "body", pivot: [0, 0, 0] },
    { name: "solto", parent: "nada" },
  ]), w);
  assert.deepStrictEqual(g.bones.map((b) => b.name), ["body", "solto", "head"]);
  assert.strictEqual(g.bones[2].parent, 0);
  assert.deepStrictEqual(g.bones[2].pivot, [-0.125, 0.75, 0]);
  assert.deepStrictEqual(g.bones[2].rotation, [-10, -20, 30]);
  assert.strictEqual(w.length, 1);
  assert.throws(() => geo.parse(doc([{ name: "a", parent: "b" }, { name: "b", parent: "a" }]), []), /círculo/);
  assert.throws(() => geo.parse({}, []), /vazio/);
});

test("grupo do osso gira igual a um cubo com a mesma rotação e pivô", () => {
  const rotation = [22.5, -40, 75];
  const pivot = [1, 3, -1];
  const cube = { origin: [-2, 1, -3], size: [4, 5, 6], uv: [0, 0] };
  const [girado] = geo.parse(doc([{ name: "a", cubes: [{ ...cube, pivot, rotation }] }]), []).bones;
  const { bones } = geo.parse(doc([{ name: "a", pivot: [5, 5, 5] }, { name: "b", parent: "a", pivot, rotation, cubes: [cube] }]), []);
  let quads;
  let group;
  const root = model.buildRig(bones, (g, part, p) => {
    if (part.quads.length) [quads, group] = [part.quads.map((q) => q.corners.map((c) => c.map((v, i) => v - p[i]))), g];
  });
  root.updateMatrixWorld(true);
  quads.forEach((corners, i) => corners.forEach((c, j) => {
    const v = new THREE.Vector3(...c).applyMatrix4(group.matrixWorld).toArray();
    v.forEach((x, k) => assert.ok(Math.abs(x - girado.quads[i].corners[j][k]) < 1e-5));
  }));
});

test("mob_animado: a cabeça fica na altura do pivô dela", async () => {
  const files = await star.readZip(await loadStar("mob_animado"));
  const mob = content.build(files).mobs[0];
  const g = geo.parse(JSON.parse(star.text(files.get(mob.geo))), []);
  const root = model.buildRig(g.bones, () => {});
  root.updateMatrixWorld(true);
  const at = (n) => root.getObjectByName(n).getWorldPosition(new THREE.Vector3());
  assert.ok(at("braco_esq") && at("braco_dir"));
  assert.strictEqual(at("cabeca").y, 24 / 16);
});
