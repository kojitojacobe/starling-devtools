"use strict";
// Utilitários dos testes: leem os .star reais de ../exemplos/.
const fs = require("node:fs");
const path = require("node:path");

const EXEMPLOS = path.join(__dirname, "..", "..", "exemplos");

function loadStar(name) {
  const buf = fs.readFileSync(path.join(EXEMPLOS, name, `${name}.star`));
  return Promise.resolve(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength));
}

function allStars() {
  return fs.readdirSync(EXEMPLOS).filter((d) => fs.existsSync(path.join(EXEMPLOS, d, `${d}.star`)));
}

module.exports = { loadStar, allStars };
