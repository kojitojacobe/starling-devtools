"use strict";
const test = require("node:test");
const assert = require("node:assert");
require("../js/star.js");
require("../js/content.js");
const app = require("../js/app.js");
const { loadStar } = require("./helpers.js");

test("arquivo inválido: erro no estado, sem lançar", async () => {
  await app.open(new TextEncoder().encode("oi").buffer);
  assert.strictEqual(app.state.error, "não é um arquivo .star (zip)");
  assert.strictEqual(app.state.content, null);
});

test("abrir um segundo .star troca tudo e descarta a visualização anterior", async () => {
  await app.open(await loadStar("mob_animado"));
  assert.strictEqual(app.state.content.manifest.id, "mob_animado");
  let disposed = 0;
  app.state.view = { dispose() { disposed++; } };
  await app.open(await loadStar("pocoes"));
  assert.strictEqual(app.state.content.manifest.id, "pocoes");
  assert.strictEqual(app.state.error, null);
  assert.strictEqual(disposed, 1);
  assert.strictEqual(app.state.view, null);
});

test("manifest faltando vira erro legível", async () => {
  // um zip válido sem manifest: reaproveita o .star e tira o manifest do mapa
  const star = require("../js/star.js");
  const files = await star.readZip(await loadStar("pocoes"));
  files.delete("manifest.toml");
  await app.openFiles(files);
  assert.strictEqual(app.state.error, "o .star não tem manifest.toml");
  assert.strictEqual(app.state.content, null);
});
