"use strict";
const test = require("node:test");
const assert = require("node:assert");
const star = require("../js/star.js");
const content = require("../js/content.js");
const { loadStar } = require("./helpers.js");

async function build(name) {
  return content.build(await star.readZip(await loadStar(name)));
}

function enc(s) {
  return new TextEncoder().encode(s);
}

test("mob_animado: mob com modelo, textura, animação e nomes", async () => {
  const c = await build("mob_animado");
  assert.strictEqual(c.mobs.length, 1);
  const m = c.mobs[0];
  assert.ok(m.geo && m.texture && m.animation);
  assert.ok("idle" in m.animations && "walk" in m.animations);
  assert.strictEqual(c.manifest.id, "mob_animado");
});

test("itens_e_funcoes: varinha e a lista de texturas", async () => {
  const c = await build("itens_e_funcoes");
  const v = c.items.find((i) => i.id === "varinha");
  assert.strictEqual(v.texture, "assets/textures/item/varinha.png");
  assert.ok(c.textures.includes("assets/textures/item/varinha.png"));
});

test("pocoes: partícula sangue com textura", async () => {
  const c = await build("pocoes");
  const p = c.particles.find((x) => x.id === "sangue");
  assert.deepStrictEqual(p.textures, ["assets/textures/particle/sangue.png"]);
});

test("bloco_sorteio: bloco com textura", async () => {
  const c = await build("bloco_sorteio");
  assert.strictEqual(c.blocks[0].id, "bloco_sorte");
  assert.strictEqual(c.blocks[0].texture, "assets/textures/block/bloco_sorte.png");
});

test("arquivo citado que falta: mob aparece e o aviso diz o caminho", () => {
  const files = new Map([
    ["manifest.toml", enc('id = "t"\nname = "T"\nversion = "0.1.0"\n')],
    ["behavior/mobs/m.toml", enc('id = "m"\nbase = "minecraft:zombie"\n[visual]\n'
      + 'model = "assets/geo/entity/m.geo.json"\ntexture = "assets/textures/entity/m.png"\n'
      + 'animation = "assets/animations/entity/m.animation.json"\n')],
  ]);
  const c = content.build(files);
  assert.strictEqual(c.mobs[0].geo, "assets/geo/entity/m.geo.json");
  assert.ok(c.warnings.some((w) => w.includes("assets/geo/entity/m.geo.json")));
});

test("TOML com erro: o resto continua e o aviso diz o arquivo", () => {
  const files = new Map([
    ["manifest.toml", enc('id = "t"\n')],
    ["behavior/items/ruim.toml", enc("name = \n")],
    ["behavior/items/bom.toml", enc('name = "B"\ntemplate = "minecraft:stick"\n')],
  ]);
  const c = content.build(files);
  assert.deepStrictEqual(c.items.map((i) => i.id), ["bom"]);
  assert.ok(c.warnings.some((w) => w.includes("behavior/items/ruim.toml")));
});

test("sem manifest.toml", () => {
  assert.throws(() => content.build(new Map()), { message: "o .star não tem manifest.toml" });
});

test("mob do jogo com textura trocada entra na lista, sem geometria", () => {
  const c = content.build(new Map([
    ["manifest.toml", enc('id = "t"\n')],
    ["behavior/vanilla/zumbi.toml", enc('target = "minecraft:zombie"\n[visual]\ntexture = "assets/textures/entity/z.png"\nreplaces = "entity/zombie/zombie"\n')],
    ["behavior/vanilla/porco.toml", enc('[vanilla]\ntarget = "minecraft:pig"\n')],
    ["assets/textures/entity/z.png", enc("")],
  ]));
  assert.deepStrictEqual(c.mobs.map((m) => [m.id, m.geo, m.base]), [["zumbi", null, "minecraft:zombie"]]);
});

test("o cabeçalho antigo ([entity], [particle]) dá o mesmo que as chaves no topo", () => {
  const enc = (s) => new TextEncoder().encode(s);
  const build = (mob, particle) => content.build(new Map([
    ["manifest.toml", enc('id = "m"\n')],
    ["behavior/mobs/bicho.toml", enc(mob + 'base = "minecraft:zombie"\n')],
    ["behavior/particles/p.toml", enc(particle + 'textures = ["assets/textures/particle/p.png"]\n')],
    ["assets/textures/particle/p.png", new Uint8Array(1)],
  ]));
  assert.deepStrictEqual(build("[entity]\n", "[particle]\n"), build("", ""));
  assert.strictEqual(build("", "").mobs[0].base, "minecraft:zombie");
});

test("variants: as outras aparências do mob, com o modelo de [visual] quando não têm um", () => {
  const files = new Map([
    ["manifest.toml", enc('id = "t"\nname = "T"\nversion = "0.1.0"\n')],
    ["behavior/mobs/m.toml", enc('base = "minecraft:zombie"\n[visual]\nmodel = "assets/geo/entity/m.geo.json"\n'
      + 'texture = "assets/textures/entity/m.png"\n[visual.variants.walking]\n'
      + 'texture = ["assets/textures/entity/a.png", "assets/textures/entity/b.png"]\n'
      + '[visual.variants.low]\ntexture = "assets/textures/entity/b.png"\nmodel = "assets/geo/entity/low.geo.json"\n')],
  ]);
  for (const f of ["textures/entity/m.png", "textures/entity/a.png", "textures/entity/b.png",
    "geo/entity/m.geo.json", "geo/entity/low.geo.json"]) files.set("assets/" + f, enc("x"));
  const c = content.build(files);
  assert.deepStrictEqual(c.mobs[0].variants, [
    { name: "walking", texture: "assets/textures/entity/a.png", glow: null, geo: "assets/geo/entity/m.geo.json" },
    { name: "low", texture: "assets/textures/entity/b.png", glow: null, geo: "assets/geo/entity/low.geo.json" },
  ]);
  assert.deepStrictEqual(c.warnings, []);
});
