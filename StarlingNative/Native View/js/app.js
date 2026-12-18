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

  function select(kind, entry, button) {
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
    } else {
      message((kind === "block" ? "Blocos" : "Mobs") + " ainda não são mostrados nesta versão do Native View.");
    }
    state.view = view;
    if (view && view.panel) ui.panel.append(view.panel);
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

  return { state: state, start: start, open: open, openFiles: openFiles, select: select };
})();

if (typeof module === "object") module.exports = NV.app;
