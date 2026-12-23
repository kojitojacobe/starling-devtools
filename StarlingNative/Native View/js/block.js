// Native View: blocos, como cubo com a textura ou pelo modelo JSON de bloco.
//
// Os cantos, o UV padrão, a rotação e o sombreado das faces são os do Starling
// (sunrise-assets/src/bake.rs).
var NV = globalThis.NV || (globalThis.NV = {});

NV.block = (function () {
  "use strict";

  var star = NV.star || (typeof require === "function" ? require("./star.js") : null);

  // Topo-esquerda, baixo-esquerda, baixo-direita e topo-direita de cada face vista de frente:
  // 0 usa o `from` naquele eixo e 1 usa o `to`.
  var CORNERS = {
    down: [[0, 0, 1], [0, 0, 0], [1, 0, 0], [1, 0, 1]],
    up: [[0, 1, 0], [0, 1, 1], [1, 1, 1], [1, 1, 0]],
    north: [[1, 1, 0], [1, 0, 0], [0, 0, 0], [0, 1, 0]],
    south: [[0, 1, 1], [0, 0, 1], [1, 0, 1], [1, 1, 1]],
    west: [[0, 1, 0], [0, 0, 0], [0, 0, 1], [0, 1, 1]],
    east: [[1, 1, 1], [1, 0, 1], [1, 0, 0], [1, 1, 0]],
  };
  var FACES = Object.keys(CORNERS);

  function cube(names) {
    var faces = {};
    FACES.forEach(function (f, i) {
      faces[f] = { texture: "#" + names[i] };
    });
    return [{ from: [0, 0, 0], to: [16, 16, 16], faces: faces }];
  }
  function plane(from, to, a, b, angle) {
    var faces = {};
    faces[a] = { texture: "#cross" };
    faces[b] = { texture: "#cross" };
    return { from: from, to: to, shade: false, faces: faces,
      rotation: { origin: [8, 8, 8], axis: "y", angle: angle, rescale: true } };
  }
  // Os modelos do Minecraft mais usados como parent. Não vêm no .star; a forma deles é simples.
  // Ordem das faces: baixo, cima, norte, sul, oeste, leste.
  var PARENTS = {
    "block/cube": cube(["down", "up", "north", "south", "west", "east"]),
    "block/cube_all": cube(["all", "all", "all", "all", "all", "all"]),
    "block/cube_column": cube(["end", "end", "side", "side", "side", "side"]),
    "block/cube_top": cube(["side", "top", "side", "side", "side", "side"]),
    "block/cube_bottom_top": cube(["bottom", "top", "side", "side", "side", "side"]),
    "block/orientable": cube(["top", "top", "front", "side", "side", "side"]),
    "block/orientable_with_bottom": cube(["bottom", "top", "front", "side", "side", "side"]),
    "block/cross": [plane([0.8, 0, 8], [15.2, 16, 8], "north", "south", 45),
      plane([8, 0, 0.8], [8, 16, 15.2], "west", "east", 45)],
  };

  function defaultUv(a, b, face) {
    switch (face) {
      case "down": return [a[0], 16 - b[2], b[0], 16 - a[2]];
      case "up": return [a[0], a[2], b[0], b[2]];
      case "north": return [16 - b[0], 16 - b[1], 16 - a[0], 16 - a[1]];
      case "south": return [a[0], 16 - b[1], b[0], 16 - a[1]];
      case "west": return [a[2], 16 - b[1], b[2], 16 - a[1]];
      default: return [16 - b[2], 16 - b[1], 16 - a[2], 16 - a[1]];
    }
  }

  /** A matriz (3 linhas) da rotação de um elemento, já com o `rescale`. */
  function rotationRows(r) {
    var rad = Math.PI / 180;
    var x = 0;
    var y = 0;
    var z = 0;
    if (r.axis !== undefined || r.angle !== undefined) {
      var angle = (r.angle || 0) * rad;
      if (r.axis === "x") x = angle;
      else if (r.axis === "y") y = angle;
      else z = angle;
    } else {
      x = (r.x || 0) * rad;
      y = (r.y || 0) * rad;
      z = (r.z || 0) * rad;
    }
    var sx = Math.sin(x), cx = Math.cos(x), sy = Math.sin(y), cy = Math.cos(y), sz = Math.sin(z), cz = Math.cos(z);
    var rows = [
      [cz * cy, cz * sy * sx - sz * cx, cz * sy * cx + sz * sx],
      [sz * cy, sz * sy * sx + cz * cx, sz * sy * cx - cz * sx],
      [-sy, cy * sx, cy * cx],
    ];
    if (r.rescale) {
      for (var a = 0; a < 3; a++) {
        var max = Math.max(Math.abs(rows[0][a]), Math.abs(rows[1][a]), Math.abs(rows[2][a]));
        for (var i = 0; i < 3; i++) rows[i][a] /= max;
      }
    }
    return rows;
  }

  /** O sombreado do jogo pelo lado para onde a face olha: cima 1, norte/sul 0,8, leste/oeste 0,6, baixo 0,5. */
  function shadeOf(c) {
    var a = [0, 1, 2].map(function (i) { return c[1][i] - c[0][i]; });
    var b = [0, 1, 2].map(function (i) { return c[2][i] - c[0][i]; });
    var n = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
    var best = 0;
    var shade = 1;
    [[-n[1], 0.5], [n[1], 1], [-n[2], 0.8], [n[2], 0.8], [-n[0], 0.6], [n[0], 0.6]].forEach(function (d) {
      if (d[0] > best) {
        best = d[0];
        shade = d[1];
      }
    });
    return shade;
  }

  function isVec(v, n) {
    return Array.isArray(v) && v.length === n && v.every(function (x) { return typeof x === "number" && isFinite(x); });
  }

  /** As faces de um modelo JSON: [{corners, uv, texture, shade}], em blocos e com UV de 0 a 1. */
  function modelQuads(model, warnings) {
    var elements = Array.isArray(model.elements) ? model.elements : null;
    var parent = typeof model.parent === "string" ? model.parent.replace(/^minecraft:/, "") : null;
    if (!elements && parent) {
      elements = PARENTS[parent] || null;
      if (!elements) warnings.push("modelo pai não está no .star: " + model.parent);
    }
    var textures = model.textures && typeof model.textures === "object" ? model.textures : {};
    var unknown = {};

    function resolve(ref) {
      var name = String(ref);
      for (var i = 0; i < 32; i++) {
        var key = name.replace(/^#/, "");
        var next = textures[key];
        if (next === undefined) {
          if (name[0] !== "#") return name;
          if (!unknown[key]) warnings.push("o modelo não diz qual é a textura #" + key);
          unknown[key] = true;
          return null;
        }
        name = String(typeof next === "object" && next ? next.sprite : next);
        if (name[0] !== "#") return name;
      }
      warnings.push("texturas que apontam em círculo: " + ref);
      return null;
    }

    var quads = [];
    (elements || []).forEach(function (e, n) {
      if (!e || !isVec(e.from, 3) || !isVec(e.to, 3)) {
        warnings.push("elemento " + (n + 1) + " do modelo sem from e to válidos");
        return;
      }
      var rot = e.rotation;
      var rows = rot && isVec(rot.origin, 3) ? rotationRows(rot) : null;
      FACES.forEach(function (face) {
        var f = e.faces && e.faces[face];
        if (!f) return;
        var corners = CORNERS[face].map(function (sel) {
          var p = sel.map(function (s, i) { return (s ? e.to : e.from)[i]; });
          if (rows) {
            var d = p.map(function (v, i) { return v - rot.origin[i]; });
            p = rows.map(function (r, i) { return r[0] * d[0] + r[1] * d[1] + r[2] * d[2] + rot.origin[i]; });
          }
          return p.map(function (v) { return v / 16; });
        });
        var b = isVec(f.uv, 4) ? f.uv : defaultUv(e.from, e.to, face);
        var turn = Math.round((f.rotation || 0) / 90);
        var uv = [0, 1, 2, 3].map(function (i) {
          var c = (((i + turn) % 4) + 4) % 4;
          return [b[c < 2 ? 0 : 2] / 16, b[c === 0 || c === 3 ? 1 : 3] / 16];
        });
        quads.push({ corners: corners, uv: uv, texture: resolve(f.texture),
          shade: e.shade === false ? 1 : shadeOf(corners) });
      });
    });
    return quads;
  }

  /** O PNG de uma textura escrita no modelo (`meumod:block/x`), ou null se ela é do Minecraft. */
  function texturePath(ref) {
    var m = /^([a-z0-9_.-]+):(.+)$/.exec(ref || "");
    return m && m[1] !== "minecraft" ? "assets/textures/" + m[2] + ".png" : null;
  }

  /** Caixas de shape/collision em blocos: [[x1, y1, z1, x2, y2, z2]]. */
  function boxes(list) {
    return (Array.isArray(list) ? list : []).filter(function (b) { return isVec(b, 6); }).map(function (b) {
      return b.map(function (v) { return v / 16; });
    });
  }

  /** O bloco pronto para desenhar: {quads, textures: {nome: caminho do PNG ou null}}. */
  function build(block, files, warnings) {
    var quads;
    var textures = {};
    if (block.model) {
      if (!files.has(block.model)) throw new Error("O modelo deste bloco não está no .star: " + block.model);
      var json;
      try {
        json = JSON.parse(star.text(files.get(block.model)));
      } catch (e) {
        throw new Error("O modelo não é um JSON válido: " + block.model + " (" + e.message + ")");
      }
      quads = modelQuads(json || {}, warnings);
      quads.forEach(function (q) {
        if (q.texture === null || q.texture in textures) return;
        var path = texturePath(q.texture);
        textures[q.texture] = path;
        if (!path) warnings.push("textura do Minecraft, que não está no .star (aparece como um xadrez): " + q.texture);
        else if (!files.has(path)) warnings.push("textura do modelo que não está no .star: " + path);
      });
    } else {
      quads = modelQuads({ parent: "block/cube_all", textures: { all: "texture" } }, warnings);
      textures.texture = block.texture;
    }
    if (!quads.length) throw new Error("Não há nenhuma face para desenhar neste modelo.");
    return { quads: quads, textures: textures };
  }

  function show(container, block, files, warnings) {
    var b = build(block, files, warnings);
    var outlines = [];
    var shape = boxes(block.toml.shape);
    var collision = boxes(block.toml.collision);
    if (shape.length) outlines.push({ label: "Contorno (shape)", color: 0xffffff, boxes: shape });
    if (collision.length) outlines.push({ label: "Colisão", color: 0xff7a7a, boxes: collision });
    return NV.model.show(container, {
      parts: [{ quads: b.quads }],
      textures: b.textures,
      outlines: outlines,
      lit: false,
      doubleSided: false,
      info: b.quads.length + " faces",
    }, files, warnings);
  }

  return { modelQuads: modelQuads, texturePath: texturePath, build: build, show: show };
})();

if (typeof module === "object") module.exports = NV.block;
