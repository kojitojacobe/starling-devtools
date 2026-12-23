// Native View: a visualização 3D que blocos e mobs dividem (textura, geometria e ossos).
var NV = globalThis.NV || (globalThis.NV = {});

NV.model = (function () {
  "use strict";

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  /** Uma cor fixa para cada nome: distingue as texturas que faltam. */
  function colorOf(name) {
    var h = 0;
    for (var i = 0; i < name.length; i++) h = (h * 31 + name.charCodeAt(i)) % 360;
    return "hsl(" + h + ", 35%, ";
  }

  /** O xadrez 16x16 que ocupa o lugar de uma textura que não está no .star. */
  function placeholder(name) {
    var c = document.createElement("canvas");
    c.width = c.height = 16;
    var g = c.getContext("2d");
    for (var y = 0; y < 4; y++) {
      for (var x = 0; x < 4; x++) {
        g.fillStyle = colorOf(name) + ((x + y) % 2 ? "45%)" : "60%)");
        g.fillRect(x * 4, y * 4, 4, 4);
      }
    }
    return c;
  }

  /** Há pixels meio transparentes? Só então a face se mistura com o fundo. */
  function hasTranslucency(canvas) {
    var data = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height).data;
    for (var i = 3; i < data.length; i += 4) if (data[i] > 25 && data[i] < 250) return true;
    return false;
  }

  /** As faces de uma textura numa malha só. Cada quad vira dois triângulos. */
  function geometryOf(quads, origin) {
    var pos = [];
    var uv = [];
    var color = [];
    var index = [];
    quads.forEach(function (q, n) {
      q.corners.forEach(function (c, i) {
        pos.push(c[0] - origin[0], c[1] - origin[1], c[2] - origin[2]);
        uv.push(q.uv[i][0], 1 - q.uv[i][1]); // no WebGL o V cresce para cima
        var s = q.shade === undefined ? 1 : q.shade;
        color.push(s, s, s);
      });
      index.push(n * 4, n * 4 + 1, n * 4 + 2, n * 4, n * 4 + 2, n * 4 + 3);
    });
    var g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
    g.setAttribute("color", new THREE.Float32BufferAttribute(color, 3));
    g.setIndex(index);
    g.computeVertexNormals();
    return g;
  }

  function lines(points, color) {
    var g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(points, 3));
    return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: color }));
  }

  function quadEdges(quads, origin) {
    var pts = [];
    quads.forEach(function (q) {
      for (var i = 0; i < 4; i++) {
        [q.corners[i], q.corners[(i + 1) % 4]].forEach(function (c) {
          pts.push(c[0] - origin[0], c[1] - origin[1], c[2] - origin[2]);
        });
      }
    });
    return pts;
  }

  function boxEdges(boxes) {
    var pts = [];
    boxes.forEach(function (b) {
      for (var axis = 0; axis < 3; axis++) {
        for (var k = 0; k < 4; k++) {
          var p = [0, 0, 0];
          p[(axis + 1) % 3] = k & 1 ? 1 : 0;
          p[(axis + 2) % 3] = k & 2 ? 1 : 0;
          [0, 1].forEach(function (end) {
            p[axis] = end;
            pts.push(b[p[0] * 3], b[1 + p[1] * 3], b[2 + p[2] * 3]);
          });
        }
      }
    });
    return pts;
  }

  /** Um grupo por osso, na posição do pivô e na pose de repouso. */
  function buildRig(parts, addTo) {
    var root = new THREE.Group();
    var groups = [];
    parts.forEach(function (part) {
      var pivot = part.pivot || [0, 0, 0];
      var parent = part.parent === null || part.parent === undefined ? null : part.parent;
      var from = parent === null ? [0, 0, 0] : parts[parent].pivot;
      var g = new THREE.Group();
      g.name = part.name || "";
      g.position.set(pivot[0] - from[0], pivot[1] - from[1], pivot[2] - from[2]);
      if (part.rotation) {
        var r = part.rotation.map(function (d) { return d * Math.PI / 180; });
        g.rotation.set(r[0], r[1], r[2], "ZYX");
      }
      (parent === null ? root : groups[parent]).add(g);
      groups.push(g);
      root.userData.groups = groups; // na ordem de `parts`, para as animações
      addTo(g, part, pivot);
    });
    return root;
  }

  /**
   * Mostra um modelo. `spec`: {parts: [{quads, pivot, rotation, parent, name, hidden}], textures:
   * {nome: caminho ou null}, outlines, glow, expected, scale, bones, lit, doubleSided, info}.
   */
  function show(container, spec, files, warnings) {
    var scene = NV.scene.create(container);
    var thumbs = el("div", "thumbs");
    var materials = [];
    var faces = [];

    function material(name) {
      var path = spec.textures[name];
      var png = path && files.has(path) ? files.get(path) : null;
      var options = {
        vertexColors: true,
        alphaTest: 0.1,
        side: spec.doubleSided ? THREE.DoubleSide : THREE.FrontSide,
        // as linhas da geometria ficam na frente da face em que encostam
        polygonOffset: true,
        polygonOffsetFactor: 1,
        polygonOffsetUnits: 1,
      };
      var glow = name === spec.glow;
      var mat = spec.lit && !glow ? new THREE.MeshLambertMaterial(options) : new THREE.MeshBasicMaterial(options);
      var figure = el("figure");
      var caption = el("figcaption", "", glow ? "brilho" : (path || name).replace(/^.*\//, ""));
      figure.title = path || name;
      thumbs.append(figure);
      function ready(image, real) {
        figure.prepend(image);
        if (!real) return;
        caption.append(el("small", "", " " + image.width + " x " + image.height));
        mat.transparent = hasTranslucency(image);
        mat.needsUpdate = true;
        // A proporção errada desloca a textura; um múltiplo inteiro (textura HD) está certo.
        var want = spec.expected;
        if (want && !glow && image.width * want[1] !== image.height * want[0]) {
          warnings.push("a textura tem " + image.width + " x " + image.height + " e o modelo espera "
            + want[0] + " x " + want[1] + ": ela fica esticada");
          if (NV.app) NV.app.refreshWarnings();
        }
      }
      figure.append(caption);
      if (png) {
        mat.map = NV.scene.loadTexture(png, function () {
          warnings.push("não foi possível ler a imagem: " + path);
          if (NV.app) NV.app.refreshWarnings();
        }, function (image) {
          ready(image, true);
        });
        figure.classList.add("link");
        figure.onclick = function () { NV.app.select("texture", path); };
      } else {
        var fake = placeholder(name);
        mat.map = NV.scene.pixelTexture(fake);
        ready(fake, false);
      }
      mat.userData.map = mat.map;
      materials.push(mat);
      return mat;
    }

    var byTexture = {};
    Object.keys(spec.textures).forEach(function (name) {
      byTexture[name] = material(name);
    });
    byTexture[""] = new THREE.MeshBasicMaterial({ color: 0xff00ff, vertexColors: true });

    var edges = [];
    var joints = [];
    var root = buildRig(spec.parts, function (group, part, pivot) {
      if (part.hidden) return;
      var sorted = {};
      part.quads.forEach(function (q) {
        var key = q.texture === null ? "" : q.texture;
        (sorted[key] = sorted[key] || []).push(q);
      });
      Object.keys(sorted).forEach(function (key) {
        var mesh = new THREE.Mesh(geometryOf(sorted[key], pivot), byTexture[key]);
        group.add(mesh);
        faces.push(mesh);
        if (spec.glow) {
          var glow = new THREE.Mesh(mesh.geometry, byTexture[spec.glow]);
          glow.renderOrder = 1;
          byTexture[spec.glow].polygonOffset = false;
          byTexture[spec.glow].depthFunc = THREE.LessEqualDepth;
          group.add(glow);
          faces.push(glow);
        }
      });
      if (part.quads.length) {
        var wire = lines(quadEdges(part.quads, pivot), 0x7aa2f7);
        group.add(wire);
        edges.push(wire);
      }
    });
    if (spec.bones) {
      root.traverse(function (g) {
        if (g.type !== "Group" || g === root) return;
        var axes = new THREE.AxesHelper(0.2);
        axes.material.depthTest = false;
        axes.renderOrder = 2;
        joints.push([g, axes]);
      });
      joints.forEach(function (j) { j[0].add(j[1]); });
    }
    root.scale.setScalar(spec.scale || 1);
    scene.add(root);
    /** Centra a câmera na pose atual. Os modelos olham para o norte (-Z): ela vem desse lado. */
    function center() {
      scene.frame(root, [-0.7, 0.45, -1]);
    }
    center();

    var panel = el("div");
    function toggle(label, on, apply) {
      var b = el("button", on ? "on" : "", label);
      b.setAttribute("aria-pressed", String(on));
      b.onclick = function () {
        on = !on;
        b.classList.toggle("on", on);
        b.setAttribute("aria-pressed", String(on));
        apply(on);
      };
      apply(on);
      panel.append(b);
    }
    function visible(list) {
      return function (on) {
        list.forEach(function (o) { o.visible = on; });
      };
    }
    toggle("Textura", true, function (on) {
      materials.forEach(function (m) {
        m.map = on ? m.userData.map : null;
        m.needsUpdate = true;
      });
      if (spec.glow) byTexture[spec.glow].visible = on;
    });
    toggle("Geometria", false, visible(edges));
    if (spec.bones) toggle("Ossos", false, visible(joints.map(function (j) { return j[1]; })));
    (spec.outlines || []).forEach(function (o) {
      var box = lines(boxEdges(o.boxes), o.color);
      scene.add(box);
      toggle(o.label, false, visible([box]));
    });
    toggle("Fundo claro", false, scene.setLight);
    var reset = el("button", "", "Centralizar");
    reset.onclick = center;
    panel.append(reset, el("span", "info", spec.info || ""));
    container.appendChild(thumbs);

    return {
      scene: scene,
      center: center,
      groups: root.userData.groups,
      panel: panel,
      dispose: function () {
        materials.forEach(function (m) {
          if (m.userData.map) m.userData.map.dispose();
        });
        scene.dispose();
        thumbs.remove();
      },
    };
  }

  return { show: show, buildRig: buildRig, boxEdges: boxEdges };
})();

if (typeof module === "object") module.exports = NV.model;
