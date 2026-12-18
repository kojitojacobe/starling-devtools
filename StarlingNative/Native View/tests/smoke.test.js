"use strict";
const test = require("node:test");
const assert = require("node:assert");

test("app.js carrega sem DOM", () => {
  const app = require("../js/app.js");
  assert.strictEqual(typeof app.start, "function");
});
