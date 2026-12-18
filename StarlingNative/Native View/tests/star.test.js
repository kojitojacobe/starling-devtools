"use strict";
const test = require("node:test");
const assert = require("node:assert");
const star = require("../js/star.js");
const { loadStar, allStars } = require("./helpers.js");

test("readZip lê um .star real", async () => {
  const files = await star.readZip(await loadStar("mob_animado"));
  assert.ok(files.has("manifest.toml"));
  assert.ok(files.has("assets/geo/entity/bicho.geo.json"));
  assert.match(star.text(files.get("manifest.toml")), /id = "/);
});

test("readZip recusa o que não é zip", async () => {
  const buf = new TextEncoder().encode("oi").buffer;
  await assert.rejects(star.readZip(buf), { message: "não é um arquivo .star (zip)" });
});

test("parseToml: tabelas e textos", () => {
  assert.deepStrictEqual(star.parseToml('id = "a"\n[entity]\nbase = "minecraft:zombie"\n'),
    { id: "a", entity: { base: "minecraft:zombie" } });
});

test("parseToml: listas, inline, [[tabelas]], booleanos, números e comentários", () => {
  const t = star.parseToml([
    "size = [0.1, 0.0]",
    "vars = { raios = 0, nome = \"x\" }",
    "ligado = true",
    "desligado = false",
    "n = 40",
    "g = -0.5   # cai devagar",
    "cor = \"#FF0000\"",
    "a.b = 1",
    "[[drops]]",
    "item = \"minecraft:apple\"",
    "[[drops]]",
    "item = \"minecraft:stick\"",
    "chance = 0.5",
  ].join("\n"));
  assert.deepStrictEqual(t.size, [0.1, 0.0]);
  assert.deepStrictEqual(t.vars, { raios: 0, nome: "x" });
  assert.strictEqual(t.ligado, true);
  assert.strictEqual(t.desligado, false);
  assert.strictEqual(t.n, 40);
  assert.strictEqual(t.g, -0.5);
  assert.strictEqual(t.cor, "#FF0000");
  assert.deepStrictEqual(t.a, { b: 1 });
  assert.strictEqual(t.drops.length, 2);
  assert.strictEqual(t.drops[1].chance, 0.5);
});

test("parseToml: erro diz a linha", () => {
  assert.throws(() => star.parseToml("x = "), /linha 1/);
});

test("parseToml lê todos os .toml dos exemplos", async () => {
  let total = 0;
  for (const name of allStars()) {
    const files = await star.readZip(await loadStar(name));
    for (const [path, bytes] of files) {
      if (!path.endsWith(".toml")) continue;
      assert.doesNotThrow(() => star.parseToml(star.text(bytes)), `${name}: ${path}`);
      total++;
    }
  }
  assert.ok(total > 20, `só ${total} arquivos .toml`);
});
