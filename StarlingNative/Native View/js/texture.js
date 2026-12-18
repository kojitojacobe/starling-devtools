// Native View: textura ampliada sem borrar, com zoom por botões, roda e pinça.
var NV = globalThis.NV || (globalThis.NV = {});

NV.texture = (function () {
  "use strict";

  var MIN = 1;
  var MAX = 32;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  /** Lê um PNG (bytes) como imagem desenhável. */
  function decode(png) {
    return createImageBitmap(new Blob([png], { type: "image/png" }));
  }

  function show(container, png, warnings) {
    var wrap = el("div", "texture-wrap checker");
    var canvas = el("canvas");
    wrap.appendChild(canvas);
    container.appendChild(wrap);

    var panel = el("div");
    var minus = el("button", "", "−");
    var label = el("span", "", "");
    var plus = el("button", "", "+");
    var size = el("span", "", "");
    size.style.marginLeft = "12px";
    size.style.color = "var(--muted)";
    panel.append(minus, label, plus, size);

    var zoom = 1;
    var w = 0;
    var h = 0;
    var alive = true;

    function apply() {
      canvas.style.width = w * zoom + "px";
      canvas.style.height = h * zoom + "px";
      label.textContent = zoom + "x";
    }
    function setZoom(z) {
      zoom = Math.max(MIN, Math.min(MAX, Math.round(z)));
      apply();
    }

    decode(png).then(function (img) {
      if (!alive) return;
      w = img.width;
      h = img.height;
      canvas.width = w;
      canvas.height = h;
      canvas.getContext("2d").drawImage(img, 0, 0);
      size.textContent = w + " x " + h + " px";
      var fit = Math.floor(Math.min(wrap.clientWidth / w, wrap.clientHeight / h) * 0.8);
      setZoom(fit || 1);
    }, function () {
      warnings.push("não foi possível ler a imagem (PNG inválido)");
      size.textContent = "PNG inválido";
    });

    minus.onclick = function () { setZoom(zoom > 4 ? zoom / 2 : zoom - 1); };
    plus.onclick = function () { setZoom(zoom >= 4 ? zoom * 2 : zoom + 1); };
    function onWheel(e) {
      e.preventDefault();
      setZoom(e.deltaY < 0 ? zoom * 1.25 + 0.5 : zoom / 1.25);
    }
    wrap.addEventListener("wheel", onWheel, { passive: false });

    // Pinça: dois dedos mudam o zoom na proporção da distância.
    var pointers = new Map();
    var pinch = null;
    function dist() {
      var p = Array.from(pointers.values());
      return Math.hypot(p[0].x - p[1].x, p[0].y - p[1].y);
    }
    wrap.addEventListener("pointerdown", function (e) {
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 2) pinch = { d: dist(), z: zoom };
    });
    wrap.addEventListener("pointermove", function (e) {
      if (!pointers.has(e.pointerId)) return;
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pinch && pointers.size === 2) setZoom(pinch.z * dist() / pinch.d);
    });
    function up(e) {
      pointers.delete(e.pointerId);
      if (pointers.size < 2) pinch = null;
    }
    wrap.addEventListener("pointerup", up);
    wrap.addEventListener("pointercancel", up);

    return {
      panel: panel,
      dispose: function () {
        alive = false;
        wrap.remove();
      },
    };
  }

  return { show: show, decode: decode };
})();

if (typeof module === "object") module.exports = NV.texture;
