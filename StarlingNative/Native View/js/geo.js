// Native View: o modelo de um mob (.geo.json do Bedrock).
//
// A montagem é a do jogo (lib/RustGeckoLib/geckolib/geo.rs): X espelhado, rotações X e Y com o
// sinal trocado, giro na ordem Z, Y e X, e as mesmas regras de UV e de `mirror`.
var NV = globalThis.NV || (globalThis.NV = {});

NV.geo = (function () {
  "use strict";

  var star = NV.star || (typeof require === "function" ? require("./star.js") : null);
  var FACES = ["west", "east", "north", "south", "up", "down"];

  function num(v, d) {
    return typeof v === "number" && isFinite(v) ? v : d;
  }
  function vec3(v) {
    return Array.isArray(v) && v.length >= 3 ? [num(v[0], 0), num(v[1], 0), num(v[2], 0)] : [0, 0, 0];
  }

  /** Gira `v` em volta do `pivot`: X, depois Y, depois Z, em graus. */
  function rotate(v, deg, pivot) {
    var r = deg.map(function (d) { return d * Math.PI / 180; });
    var x = v[0] - pivot[0];
    var y = v[1] - pivot[1];
    var z = v[2] - pivot[2];
    var s = Math.sin(r[0]);
    var c = Math.cos(r[0]);
    var t = y * c - z * s;
    z = y * s + z * c;
    y = t;
    s = Math.sin(r[1]);
    c = Math.cos(r[1]);
    t = x * c + z * s;
    z = -x * s + z * c;
    x = t;
    s = Math.sin(r[2]);
    c = Math.cos(r[2]);
    t = x * c - y * s;
    y = x * s + y * c;
    x = t;
    return [x + pivot[0], y + pivot[1], z + pivot[2]];
  }

  function faceArea(v) {
    var a = [0, 1, 2].map(function (i) { return v[1][i] - v[0][i]; });
    var b = [0, 1, 2].map(function (i) { return v[3][i] - v[0][i]; });
    return Math.abs(a[1] * b[2] - a[2] * b[1]) + Math.abs(a[2] * b[0] - a[0] * b[2]) + Math.abs(a[0] * b[1] - a[1] * b[0]);
  }

  /** Canto e tamanho, em pixels da textura, de cada face no formato de caixa ("uv": [u, v]). */
  function boxUv(u, v, size, face) {
    var sx = Math.floor(size[0]);
    var sy = Math.floor(size[1]);
    var sz = Math.floor(size[2]);
    switch (face) {
      case "west": return [u + sz + sx, v + sz, sz, sy];
      case "east": return [u, v + sz, sz, sy];
      case "north": return [u + sz, v + sz, sx, sy];
      case "south": return [u + sz + sx + sz, v + sz, sx, sy];
      case "up": return [u + sz, v, sx, sz];
      default: return [u + sz + sx, v + sz, sx, -sz];
    }
  }

  /** As faces de um cubo, em blocos: [{face, corners, uv}], UV de 0 a 1. */
  function cubeQuads(c, bone, tw, th) {
    if (!Array.isArray(c.size)) return [];
    var size = vec3(c.size);
    var origin = vec3(c.origin);
    var mirror = typeof c.mirror === "boolean" ? c.mirror : bone.mirror === true;
    var grow = num(c.inflate, num(bone.inflate, 0));
    var lo = [-(origin[0] + size[0]) - grow, origin[1] - grow, origin[2] - grow].map(function (v) { return v / 16; });
    var hi = [-origin[0] + grow, origin[1] + size[1] + grow, origin[2] + size[2] + grow].map(function (v) { return v / 16; });
    function p(x, y, z) {
      return [x ? hi[0] : lo[0], y ? hi[1] : lo[1], z ? hi[2] : lo[2]];
    }
    var sides = {
      west: [p(0, 1, 1), p(0, 1, 0), p(0, 0, 0), p(0, 0, 1)],
      east: [p(1, 1, 0), p(1, 1, 1), p(1, 0, 1), p(1, 0, 0)],
      north: [p(0, 1, 0), p(1, 1, 0), p(1, 0, 0), p(0, 0, 0)],
      south: [p(1, 1, 1), p(0, 1, 1), p(0, 0, 1), p(1, 0, 1)],
      up: [p(0, 1, 1), p(1, 1, 1), p(1, 1, 0), p(0, 1, 0)],
      down: [p(0, 0, 0), p(1, 0, 0), p(1, 0, 1), p(0, 0, 1)],
    };
    var perFace = c.uv && typeof c.uv === "object" && !Array.isArray(c.uv);
    var base = Array.isArray(c.uv) ? c.uv : [0, 0];
    var swap = { west: "east", east: "west" };
    if (perFace) {
      swap.up = "down";
      swap.down = "up";
    }
    var rotation = vec3(c.rotation);
    rotation = [-rotation[0], -rotation[1], rotation[2]];
    var pivot = vec3(c.pivot);
    pivot = [-pivot[0] / 16, pivot[1] / 16, pivot[2] / 16];

    var out = [];
    FACES.forEach(function (face) {
      var at;
      var turn = 0;
      if (perFace) {
        var f = c.uv[face];
        if (!f) return;
        var fuv = Array.isArray(f.uv) ? f.uv : [0, 0];
        var fsize = Array.isArray(f.uv_size) ? f.uv_size : [0, 0];
        at = [num(fuv[0], 0), num(fuv[1], 0), num(fsize[0], 0), num(fsize[1], 0)];
        turn = Math.floor((((Math.trunc(num(f.uv_rotation, 0)) % 360) + 360) % 360) / 90);
      } else {
        at = boxUv(num(base[0], 0), num(base[1], 0), size, face);
      }
      var corners = sides[mirror && swap[face] ? swap[face] : face];
      if (faceArea(corners) < 1e-9) return; // cubo plano: o jogo também não desenha este lado
      var u0 = at[0] / tw;
      var v0 = at[1] / th;
      var u1 = (at[0] + at[2]) / tw;
      var v1 = (at[1] + at[3]) / th;
      if (!mirror) {
        var t = u0;
        u0 = u1;
        u1 = t;
      }
      var uv = [
        [[u0, v0], [u1, v0], [u1, v1], [u0, v1]],
        [[u1, v0], [u1, v1], [u0, v1], [u0, v0]],
        [[u1, v1], [u0, v1], [u0, v0], [u1, v0]],
        [[u0, v1], [u0, v0], [u1, v0], [u1, v1]],
      ][turn];
      out.push({
        face: face,
        uv: uv,
        corners: corners.map(function (v) { return rotate(v, rotation, pivot); }),
      });
    });
    return out;
  }

  /**
   * Lê o .geo.json: {textureWidth, textureHeight, bones}, com os pais antes dos filhos. Cada osso
   * tem {name, parent (índice ou null), pivot (blocos), rotation (graus), quads, cubes, hidden}.
   */
  function parse(json, warnings) {
    var geo = null;
    var tw = 64;
    var th = 64;
    if (json && Array.isArray(json["minecraft:geometry"]) && json["minecraft:geometry"].length) {
      geo = json["minecraft:geometry"][0];
      var d = geo.description || {};
      if (typeof d.texture_width !== "number" || typeof d.texture_height !== "number") {
        throw new Error("O modelo não diz texture_width e texture_height, e o jogo não o carrega.");
      }
      tw = d.texture_width;
      th = d.texture_height;
      if (json["minecraft:geometry"].length > 1) warnings.push("o arquivo tem mais de uma geometria; o jogo usa só a primeira");
    } else {
      var old = Object.keys(json || {}).find(function (k) { return k.indexOf("geometry.") === 0; });
      if (!old) throw new Error("O modelo não tem minecraft:geometry: ele está vazio ou não é um .geo.json.");
      geo = json[old];
      tw = num(geo.texturewidth, 64);
      th = num(geo.textureheight, 64);
    }
    var raw = Array.isArray(geo.bones) ? geo.bones : [];
    var names = raw.map(function (b, i) { return typeof b.name === "string" ? b.name : "bone" + i; });
    var order = [];
    var placed = new Map(); // índice no arquivo -> índice na saída
    function parentOf(i) {
      var p = typeof raw[i].parent === "string" ? names.lastIndexOf(raw[i].parent) : -1;
      return p === i ? -1 : p;
    }
    while (order.length < raw.length) {
      var before = order.length;
      raw.forEach(function (_, i) {
        var p = parentOf(i);
        if (!placed.has(i) && (p < 0 || placed.has(p))) {
          placed.set(i, order.length);
          order.push(i);
        }
      });
      if (order.length === before) throw new Error("Há ossos que são pais uns dos outros em círculo.");
    }
    var bones = order.map(function (i) {
      var b = raw[i];
      var p = parentOf(i);
      if (typeof b.parent === "string" && p < 0) {
        warnings.push("o osso " + names[i] + " tem um pai que não existe: " + b.parent);
      }
      var pivot = vec3(b.pivot);
      var rot = vec3(b.rotation);
      var cubes = Array.isArray(b.cubes) ? b.cubes : [];
      var quads = [];
      cubes.forEach(function (c) {
        quads = quads.concat(cubeQuads(c, b, tw, th));
      });
      return {
        name: names[i],
        parent: p < 0 ? null : placed.get(p),
        pivot: [-pivot[0] / 16, pivot[1] / 16, pivot[2] / 16],
        rotation: [-rot[0], -rot[1], rot[2]],
        cubes: cubes.length,
        quads: quads,
        hidden: b.neverRender === true || b.never_render === true,
      };
    });
    return { textureWidth: tw, textureHeight: th, bones: bones };
  }

  function show(container, mob, files, warnings) {
    if (!files.has(mob.geo)) throw new Error("O modelo deste mob não está no .star: " + mob.geo);
    var json;
    try {
      json = JSON.parse(star.text(files.get(mob.geo)));
    } catch (e) {
      throw new Error("O modelo não é um JSON válido: " + mob.geo + " (" + e.message + ")");
    }
    var geo = parse(json, warnings);
    var cubes = 0;
    geo.bones.forEach(function (b) {
      cubes += b.cubes;
      b.quads.forEach(function (q) { q.texture = "texture"; });
    });
    if (!cubes) throw new Error("O modelo não tem nenhum cubo: " + mob.geo);
    var textures = { texture: mob.texture };
    if (mob.glow) textures.glow = mob.glow;
    var scale = mob.toml.attributes && mob.toml.attributes["minecraft:scale"];
    var view = NV.model.show(container, {
      parts: geo.bones,
      textures: textures,
      glow: mob.glow ? "glow" : null,
      expected: [geo.textureWidth, geo.textureHeight],
      scale: num(scale, 1),
      bones: true,
      lit: true,
      doubleSided: true,
      info: geo.bones.length + " ossos, " + cubes + " cubos",
    }, files, warnings);
    if (mob.animation && files.has(mob.animation)) {
      try {
        var animations = NV.anim.parse(JSON.parse(star.text(files.get(mob.animation))), warnings);
        view.panel.prepend(NV.anim.controls(view, geo.bones, animations, mob.animations, warnings));
        view.center(); // a animação pode tirar o modelo do lugar de repouso
      } catch (e) {
        warnings.push(mob.animation + ": " + e.message); // sem animação, o modelo ainda aparece
      }
    }
    return view;
  }

  return { boxUv: boxUv, parse: parse, show: show };
})();

if (typeof module === "object") module.exports = NV.geo;
