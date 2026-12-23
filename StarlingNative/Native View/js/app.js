// Native View: a interface (abrir o .star, a lista, trocar de visualização, avisos).
var NV = globalThis.NV || (globalThis.NV = {});

NV.app = (function () {
  "use strict";

  function lib(name, file) {
    return NV[name] || (typeof require === "function" ? require(file) : null);
  }

  var state = { files: null, content: null, view: null, error: null, selected: null, viewWarnings: [] };
  var ui = null; // elementos da página (só no navegador)

  function hasDom() {
    return ui !== null;
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  // ------------------------------------------------------------------ estado

  function disposeView() {
    if (state.view) {
      try {
        state.view.dispose();
      } catch (e) {
        // uma visualização quebrada não pode travar a troca
      }
    }
    state.view = null;
    state.selected = null;
    state.viewWarnings = [];
  }

  async function open(buf) {
    var files;
    try {
      files = await lib("star", "./star.js").readZip(buf);
    } catch (e) {
      fail(e);
      return;
    }
    await openFiles(files);
  }

  async function openFiles(files) {
    disposeView();
    try {
      state.content = lib("content", "./content.js").build(files);
      state.files = files;
      state.error = null;
    } catch (e) {
      fail(e);
      return;
    }
    render();
  }

  function fail(e) {
    disposeView();
    state.files = null;
    state.content = null;
    state.error = e && e.message ? e.message : String(e);
    render();
  }

  // ------------------------------------------------------------------ tela

  function render() {
    if (!hasDom()) return;
    var c = state.content;
    ui.modName.textContent = c ? (c.manifest.name || c.manifest.id) + (c.manifest.version ? " " + c.manifest.version : "") : "";
    renderList();
    clearStage();
    if (state.error) {
      ui.empty.innerHTML = "";
      ui.empty.append(el("span", "error", "Não foi possível abrir: " + state.error));
      ui.empty.hidden = false;
    } else if (c) {
      ui.empty.textContent = "Escolha algo na lista para ver.";
      ui.empty.hidden = false;
    }
    renderWarnings();
  }

  function clearStage() {
    ui.view.querySelectorAll(":scope > :not(#empty)").forEach(function (n) {
      n.remove();
    });
    ui.panel.innerHTML = "";
  }

  function renderWarnings() {
    if (!hasDom()) return;
    var list = (state.content ? state.content.warnings : []).concat(state.viewWarnings);
    ui.warnings.innerHTML = "";
    ui.warnings.hidden = list.length === 0;
    if (!list.length) return;
    var ul = el("ul");
    list.forEach(function (w) {
      ul.append(el("li", "", w));
    });
    ui.warnings.append(ul);
  }

  function renderList() {
    ui.sidebar.innerHTML = "";
    var c = state.content;
    if (!c) return;
    function group(title, entries, kind, label) {
      ui.sidebar.append(el("h2", "", title + " (" + entries.length + ")"));
      entries.forEach(function (entry) {
        var b = el("button", "", label(entry));
        b.title = label(entry);
        b.onclick = function () {
          select(kind, entry, b);
          ui.sidebar.classList.remove("open");
        };
        ui.sidebar.append(b);
      });
    }
    function id(e) {
      return e.id;
    }
    group("Itens", c.items, "item", id);
    group("Blocos", c.blocks, "block", id);
    group("Mobs", c.mobs, "mob", id);
    group("Partículas", c.particles, "particle", id);
    group("Texturas", c.textures, "texture", function (p) {
      return p.replace(/^assets\/textures\//, "");
    });
  }

  function message(text) {
    ui.empty.textContent = text;
    ui.empty.hidden = false;
  }

  /** Um bloco ou mob em 3D; o que impede de desenhar vira a mensagem no lugar dele. */
  function model3d(viewer, entry, files, warnings) {
    try {
      return viewer.show(ui.view, entry, files, warnings);
    } catch (e) {
      clearStage();
      message(e.message);
      return null;
    }
  }

  /** Os botões das aparências do mob ([visual.variants]); escolher uma desenha o mob de novo. */
  function variantButtons(entry, current, button) {
    var row = el("div", "controls");
    [{ name: "default" }].concat(entry.variants).forEach(function (v) {
      var b = el("button", v.name === current ? "on" : "", v.name);
      b.onclick = function () {
        select("mob", entry, button, v.name);
      };
      row.append(b);
    });
    return row;
  }

  function select(kind, entry, button, variant) {
    disposeView();
    clearStage();
    ui.sidebar.querySelectorAll("button.on").forEach(function (b) {
      b.classList.remove("on");
    });
    if (button) button.classList.add("on");
    state.selected = { kind: kind, entry: entry };
    var warnings = state.viewWarnings;
    var files = state.files;
    ui.empty.hidden = true;
    var view = null;
    if (kind === "texture") {
      view = NV.texture.show(ui.view, files.get(entry), warnings);
    } else if (kind === "item") {
      if (entry.texture && files.has(entry.texture)) view = NV.texture.show(ui.view, files.get(entry.texture), warnings);
      else if (entry.texture) message("A textura deste item não está no .star: " + entry.texture);
      else message("Este item usa o visual de " + (entry.toml.template || "um item vanilla") + ".");
    } else if (kind === "particle") {
      if (NV.particle) view = NV.particle.show(ui.view, entry, files, warnings);
    } else if (kind === "block") {
      if (entry.model || entry.texture) view = model3d(NV.block, entry, files, warnings);
      else message("Este bloco não tem texture nem model: ele usa o visual de " + (entry.toml.template || "um bloco do jogo") + ".");
    } else if (kind === "mob") {
      var base = entry.base || "um mob do jogo";
      var look = (entry.variants || []).find(function (v) {
        return v.name === variant;
      });
      if (entry.geo) view = model3d(NV.geo, look ? Object.assign({}, entry, look) : entry, files, warnings);
      else if (entry.texture && files.has(entry.texture)) {
        view = NV.texture.show(ui.view, files.get(entry.texture), warnings);
        warnings.push("a geometria é a de " + base + ", do próprio jogo; aqui aparece só a textura");
      } else message("Este mob usa o visual de " + base + ", do próprio jogo.");
    }
    state.view = view;
    if (view && view.panel) ui.panel.append(view.panel);
    if (entry.variants && entry.variants.length) ui.panel.append(variantButtons(entry, variant || "default", button));
    renderWarnings();
    // avisos que a visualização acha depois (ex.: PNG inválido)
    if (view) setTimeout(renderWarnings, 300);
  }

  // ------------------------------------------------------------------ início

  function readFile(file) {
    if (!file) return;
    file.arrayBuffer().then(open);
  }

  function start() {
    ui = {
      modName: document.getElementById("mod-name"),
      sidebar: document.getElementById("sidebar"),
      view: document.getElementById("view"),
      empty: document.getElementById("empty"),
      panel: document.getElementById("panel"),
      warnings: document.getElementById("warnings"),
    };
    var input = document.getElementById("file-input");
    input.addEventListener("change", function () {
      readFile(input.files[0]);
      input.value = "";
    });
    document.getElementById("drawer-btn").onclick = function () {
      ui.sidebar.classList.toggle("open");
    };
    document.addEventListener("dragover", function (e) {
      e.preventDefault();
      document.body.classList.add("drop");
    });
    document.addEventListener("dragleave", function (e) {
      if (e.target === document.documentElement || e.relatedTarget === null) document.body.classList.remove("drop");
    });
    document.addEventListener("drop", function (e) {
      e.preventDefault();
      document.body.classList.remove("drop");
      readFile(e.dataTransfer.files[0]);
    });
  }

  return { state: state, start: start, open: open, openFiles: openFiles, select: select, refreshWarnings: renderWarnings };
})();

if (typeof module === "object") module.exports = NV.app;
