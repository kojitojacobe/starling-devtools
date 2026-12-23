// Native View: o inventário do .star (itens, blocos, mobs, partículas e texturas).
var NV = globalThis.NV || (globalThis.NV = {});

NV.content = (function () {
  "use strict";

  var star = NV.star || (typeof require === "function" ? require("./star.js") : null);

  function stem(path) {
    var base = path.slice(path.lastIndexOf("/") + 1);
    return base.replace(/\.toml$/, "").toLowerCase();
  }

  // Até a 2.0.0, as chaves do topo vinham num cabeçalho (core/compat.py faz o mesmo no compilador).
  var OLD_HEADERS = { "behavior/mobs/": "entity", "behavior/vanilla/": "vanilla", "behavior/particles/": "particle" };

  /** O TOML com as chaves do cabeçalho antigo no topo, onde elas ficam hoje. */
  function modern(toml, dir) {
    var name = OLD_HEADERS[dir];
    var head = name && toml[name];
    if (!head || typeof head !== "object") return toml;
    var out = Object.assign({}, toml, head);
    delete out[name];
    return out;
  }

  /** Os .toml de uma pasta de behavior/, só os do primeiro nível. */
  function tomls(files, dir, warnings) {
    var out = [];
    files.forEach(function (bytes, path) {
      if (path.indexOf(dir) !== 0 || !path.endsWith(".toml")) return;
      if (path.slice(dir.length).indexOf("/") >= 0) return;
      try {
        out.push({ path: path, toml: modern(star.parseToml(star.text(bytes)), dir) });
      } catch (e) {
        warnings.push(path + ": " + e.message);
      }
    });
    out.sort(function (a, b) {
      return a.path < b.path ? -1 : 1;
    });
    return out;
  }

  function str(v) {
    return typeof v === "string" ? v : null;
  }

  function build(files) {
    if (!files.has("manifest.toml")) throw new Error("o .star não tem manifest.toml");
    var warnings = [];
    var manifest = {};
    try {
      manifest = star.parseToml(star.text(files.get("manifest.toml")));
    } catch (e) {
      warnings.push("manifest.toml: " + e.message);
    }

    function need(path, who) {
      if (path && !files.has(path)) warnings.push(who + " cita um arquivo que não está no .star: " + path);
      return path;
    }

    /** [visual.variants]: as outras aparências do mob. De uma lista de texturas aparece a primeira. */
    function variants(visual, who) {
      var table = visual.variants || {};
      function first(v) {
        return need(str(Array.isArray(v) ? v[0] : v), who);
      }
      return Object.keys(table).map(function (name) {
        var v = table[name] || {};
        return {
          name: name,
          texture: first(v.texture),
          glow: first(v.glow),
          geo: need(str(v.model), who) || str(visual.model),
        };
      });
    }

    var items = tomls(files, "behavior/items/", warnings).map(function (f) {
      var id = str(f.toml.id) || stem(f.path);
      return { id: id, toml: f.toml, texture: need(str(f.toml.texture), f.path) };
    });

    var blocks = tomls(files, "behavior/blocks/", warnings).map(function (f) {
      var id = str(f.toml.id) || stem(f.path);
      return {
        id: id,
        toml: f.toml,
        texture: need(str(f.toml.texture), f.path),
        model: need(str(f.toml.model), f.path),
      };
    });

    var mobs = tomls(files, "behavior/mobs/", warnings).map(function (f) {
      var visual = f.toml.visual || {};
      var anims = {};
      var table = f.toml.animations || {};
      Object.keys(table).forEach(function (k) {
        if (typeof table[k] === "string") anims[k] = table[k];
      });
      return {
        id: str(f.toml.id) || stem(f.path),
        toml: f.toml,
        geo: need(str(visual.model), f.path),
        texture: need(str(visual.texture), f.path),
        animation: need(str(visual.animation), f.path),
        glow: need(str(visual.glow), f.path),
        base: str(f.toml.base),
        animations: anims,
        variants: variants(visual, f.path),
      };
    });

    // Mobs do jogo com a textura trocada: a geometria deles não vem no .star.
    tomls(files, "behavior/vanilla/", warnings).forEach(function (f) {
      var visual = f.toml.visual || {};
      if (!str(visual.texture)) return;
      mobs.push({
        id: stem(f.path),
        toml: f.toml,
        geo: null,
        texture: need(visual.texture, f.path),
        animation: null,
        glow: null,
        base: str(f.toml.target),
        animations: {},
      });
    });

    var particles = tomls(files, "behavior/particles/", warnings).map(function (f) {
      var p = f.toml;
      var textures = Array.isArray(p.textures) ? p.textures.filter(function (t) {
        return typeof t === "string";
      }) : [];
      textures.forEach(function (t) {
        need(t, f.path);
      });
      if (textures.length === 0) warnings.push(f.path + ": a partícula não tem textures");
      return { id: stem(f.path), toml: f.toml, textures: textures };
    });

    var textures = [];
    files.forEach(function (_, path) {
      if (path.indexOf("assets/textures/") === 0 && path.endsWith(".png")) textures.push(path);
    });
    textures.sort();

    return {
      manifest: {
        id: str(manifest.id) || "",
        name: str(manifest.name) || str(manifest.id) || "",
        version: str(manifest.version) || "",
      },
      items: items,
      blocks: blocks,
      mobs: mobs,
      particles: particles,
      textures: textures,
      warnings: warnings,
    };
  }

  return { build: build };
})();

if (typeof module === "object") module.exports = NV.content;
