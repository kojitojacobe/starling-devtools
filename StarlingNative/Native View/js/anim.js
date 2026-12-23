// Native View: as animações de um mob (.animation.json).
//
// Os keyframes, as curvas e os sinais são os do jogo (lib/RustGeckoLib/geckolib/animation.rs e
// animator.rs). Tempos em ticks, 20 por segundo.
var NV = globalThis.NV || (globalThis.NV = {});

NV.anim = (function () {
  "use strict";

  var molang = NV.molang || (typeof require === "function" ? require("./molang.js") : null);

  // ------------------------------------------------------------------ curvas

  var CURVES = {
    linear: function (t) { return t; },
    step: function (t, arg) {
      var steps = Math.trunc(Math.max(arg === undefined ? 2 : arg, 2));
      return t < 0 ? 0 : Math.min(Math.floor(t * steps), steps - 1) / steps;
    },
    sine: function (t) { return 1 - Math.cos(t * Math.PI / 2); },
    quad: function (t) { return t * t; },
    cubic: function (t) { return t * t * t; },
    quart: function (t) { return Math.pow(t, 4); },
    quint: function (t) { return Math.pow(t, 5); },
    expo: function (t) { return Math.pow(2, 10 * (t - 1)); },
    circ: function (t) { return 1 - Math.sqrt(1 - t * t); },
    back: function (t, arg) {
      var n = (arg === undefined ? 1 : arg) * 1.70158;
      return t * t * ((n + 1) * t - n);
    },
    elastic: function (t, arg) {
      return 1 - Math.pow(Math.cos(t * Math.PI / 2), 3) * Math.cos(t * (arg === undefined ? 1 : arg) * Math.PI);
    },
    bounce: function (t, arg) {
      var n = arg === undefined ? 0.5 : arg;
      return Math.min(7.5625 * t * t,
        30.25 * n * Math.pow(t - 0.54545456, 2) + 1 - n,
        121 * n * n * Math.pow(t - 0.8181818, 2) + 1 - n * n,
        484 * n * n * n * Math.pow(t - 0.95454544, 2) + 1 - n * n * n);
    },
  };

  /** A curva pelo nome do arquivo (`easeInOutSine`, `step`, `catmullrom`...): {kind, curve}. */
  function easingOf(name) {
    var n = String(name || "").toLowerCase();
    if (n === "catmullrom") return { kind: "spline" };
    if (n === "step") return { kind: "in", curve: CURVES.step };
    var m = /^ease(inout|in|out)(.+)$/.exec(n);
    if (m && m[2] !== "step" && m[2] !== "linear" && CURVES.hasOwnProperty(m[2])) return { kind: m[1], curve: CURVES[m[2]] };
    return { kind: "in", curve: CURVES.linear };
  }

  function ease(e, t, arg) {
    if (e.kind === "in") return e.curve(t, arg);
    if (e.kind === "out") return 1 - e.curve(1 - t, arg);
    return t < 0.5 ? e.curve(t * 2, arg) / 2 : 1 - e.curve((1 - t) * 2, arg) / 2;
  }

  function spline(d, p0, p1, p2, p3) {
    return 0.5 * (2 * p1 + (p2 - p0) * d + (2 * p0 - 5 * p1 + 4 * p2 - p3) * d * d + (3 * p1 - p0 - 3 * p2 + p3) * d * d * d);
  }

  // ------------------------------------------------------------------ leitura

  function isObj(v) {
    return typeof v === "object" && v !== null && !Array.isArray(v);
  }

  /** Um número fixo ou uma função Molang. */
  function valueOf(v, names) {
    if (typeof v === "number") return v;
    if (typeof v === "boolean") return v ? 1 : 0;
    if (typeof v !== "string") return 0;
    try {
      return molang.parse(v, names);
    } catch (e) {
      throw new Error("Molang '" + v + "': " + e.message);
    }
  }

  function vector(v) {
    if (Array.isArray(v)) return v;
    if (typeof v === "number" || typeof v === "string") return [v, v, v];
    if (isObj(v) && v.vector !== undefined) return v.vector;
    throw new Error("keyframe sem vector");
  }

  /** Os keyframes de um canal, em ordem: [{t (segundos), values, easing, args}]. */
  function framesOf(channel) {
    if (channel === undefined || channel === null || typeof channel === "boolean") return [];
    function frame(t, v, easing) {
      var o = isObj(v);
      return { t: t, vector: vector(v), easing: easing || (o ? v.easing : null),
        args: o && Array.isArray(v.easingArgs) ? v.easingArgs.filter(function (a) { return typeof a === "number"; }) : [] };
    }
    if (!isObj(channel) || channel.vector !== undefined) return [frame(0, channel)];
    var out = [];
    Object.keys(channel).forEach(function (key) {
      var t = Number(key) || 0;
      var v = channel[key];
      if (!isObj(v) || v.vector !== undefined) {
        out.push(frame(t, v));
        return;
      }
      if (v.pre === undefined && v.post === undefined) throw new Error("keyframe " + key + " sem pre/post");
      if (v.pre !== undefined) out.push(frame(t === 0 ? 0 : t - 0.001, vector(v.pre)));
      if (v.post !== undefined) out.push(frame(t, vector(v.post), v.lerp_mode));
    });
    return out.sort(function (a, b) { return a.t - b.t; });
  }

  /** Um canal pronto: três eixos com [{end (tick), length, from, to, easing, args}]. */
  function trackOf(channel, names) {
    var frames = framesOf(channel);
    if (!frames.length) return null;
    return [0, 1, 2].map(function (i) {
      var prev = null;
      var axis = frames.map(function (f) {
        var to = valueOf(Array.isArray(f.vector) ? f.vector[i] : 0, names);
        var k = { end: f.t * 20, length: (f.t - (prev ? prev.t : 0)) * 20, from: prev ? prev.to : to, to: to,
          easing: easingOf(f.easing), args: f.args };
        prev = { t: f.t, to: to };
        return k;
      });
      axis.forEach(function (k, n) {
        if (k.easing.kind !== "spline") return;
        if (axis.length === 1) k.easing = easingOf("linear");
        else k.args = [n < 2 ? k.from : axis[n - 2].to, n + 1 < axis.length ? axis[n + 1].to : k.to];
      });
      return axis;
    });
  }

  function get(v, vars) {
    return typeof v === "function" ? v(vars) : v;
  }

  function sampleAxis(axis, tick, vars) {
    var k = null;
    for (var i = 0; i < axis.length; i++) {
      if (axis[i].end > tick) {
        k = axis[i];
        break;
      }
    }
    if (!k) return get(axis[axis.length - 1].to, vars);
    var from = get(k.from, vars);
    var to = get(k.to, vars);
    var t = (tick - (k.end - k.length)) / k.length;
    if (k.easing.kind === "spline") return spline(t, get(k.args[0], vars), from, to, get(k.args[1], vars));
    return from + (to - from) * ease(k.easing, t, k.args[0]);
  }

  /**
   * Lê o arquivo: Map nome -> {length (ticks, ou Infinity), loop ("loop", "hold" ou "once"),
   * bones: [{bone, rotation, position, scale}]}. O que não dá para ler entra em `warnings`.
   */
  function parse(json, warnings) {
    if (!isObj(json) || !isObj(json.animations)) throw new Error("O arquivo de animações não tem \"animations\".");
    var out = new Map();
    var names = new Set();
    Object.keys(json.animations).forEach(function (name) {
      var a = json.animations[name] || {};
      try {
        var last = 0;
        var bones = Object.keys(a.bones || {}).map(function (bone) {
          var b = a.bones[bone] || {};
          var tracks = { bone: bone };
          ["rotation", "position", "scale"].forEach(function (c) {
            tracks[c] = trackOf(b[c], names);
            if (tracks[c]) last = Math.max(last, tracks[c][0][tracks[c][0].length - 1].end);
          });
          return tracks;
        });
        out.set(name, {
          length: typeof a.animation_length === "number" ? a.animation_length * 20 : last || Infinity,
          loop: a.loop === true || a.loop === "loop" || a.loop === "true" ? "loop" : a.loop === "hold_on_last_frame" ? "hold" : "once",
          bones: bones,
        });
      } catch (e) {
        warnings.push("a animação " + name + " não pôde ser lida: " + e.message);
      }
    });
    names.forEach(function (n) {
      if (n !== "query.anim_time" && n !== "query.life_time") warnings.push("Molang: aqui " + n + " vale sempre 0; no jogo, ele muda");
    });
    return out;
  }

  /** A pose num tick: Map osso -> {rotation, position, scale}, com os valores como no arquivo. */
  function poseAt(animation, tick, life) {
    var vars = new Map([["query.anim_time", tick / 20], ["query.life_time", (life === undefined ? tick : life) / 20]]);
    var pose = new Map();
    animation.bones.forEach(function (b) {
      var p = {};
      ["rotation", "position", "scale"].forEach(function (c) {
        if (b[c]) p[c] = b[c].map(function (axis) { return sampleAxis(axis, tick, vars); });
      });
      pose.set(b.bone, p);
    });
    return pose;
  }

  /** Põe a pose nos grupos do modelo; `pose` null volta ao repouso. */
  function apply(bones, groups, pose) {
    bones.forEach(function (bone, i) {
      var p = (pose && pose.get(bone.name)) || {};
      var from = bone.parent === null ? [0, 0, 0] : bones[bone.parent].pivot;
      var r = p.rotation || [0, 0, 0];
      var t = p.position || [0, 0, 0];
      var s = p.scale || [1, 1, 1];
      var g = groups[i];
      g.rotation.set((bone.rotation[0] - r[0]) * Math.PI / 180, (bone.rotation[1] - r[1]) * Math.PI / 180,
        (bone.rotation[2] + r[2]) * Math.PI / 180, "ZYX");
      g.position.set(bone.pivot[0] - from[0] - t[0] / 16, bone.pivot[1] - from[1] + t[1] / 16, bone.pivot[2] - from[2] + t[2] / 16);
      // escala 0 deixaria a matriz sem inversa
      g.scale.set(s[0] || 1e-6, s[1] || 1e-6, s[2] || 1e-6);
    });
  }

  // ------------------------------------------------------------------ controles

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  /**
   * A lista: os nomes de [animations] do mob e depois as outras do arquivo, [{label, name}]. O que
   * o mob cita e o arquivo não tem vira aviso.
   */
  function listOf(animations, named, warnings) {
    var out = [];
    var used = new Set();
    Object.keys(named).forEach(function (label) {
      if (animations.has(named[label])) {
        out.push({ label: label, name: named[label] });
        used.add(named[label]);
      } else warnings.push("[animations] " + label + " cita uma animação que não está no arquivo: " + named[label]);
    });
    animations.forEach(function (_, name) {
      if (!used.has(name)) out.push({ label: name, name: name });
    });
    return out;
  }

  /** Os controles de animação: `view` é o que NV.model.show devolveu. */
  function controls(view, bones, animations, named, warnings) {
    var list = listOf(animations, named, warnings);
    var row = el("div", "player");
    if (!list.length) return row;
    var known = new Set(bones.map(function (b) { return b.name; }));
    var current = null;
    var tick = 0;
    var life = 0;
    var playing = false;
    var speed = 1;

    var pick = el("select");
    pick.setAttribute("aria-label", "Animação");
    pick.append(new Option("sem animação", ""));
    list.forEach(function (a) { pick.append(new Option(a.label, a.name)); });
    var play = el("button", "", "Tocar");
    var rate = el("select");
    rate.setAttribute("aria-label", "Velocidade");
    [0.25, 0.5, 1, 2].forEach(function (v) { rate.append(new Option(v + "x", v)); });
    rate.value = "1";
    var line = el("input", "timeline");
    line.type = "range";
    line.min = "0";
    line.step = "any";
    line.setAttribute("aria-label", "Linha do tempo");
    var time = el("span", "info");
    row.append(pick, play, rate, line, time);

    function draw() {
      apply(bones, view.groups, current ? poseAt(current, tick, life) : null);
      var finite = current && isFinite(current.length);
      if (finite) line.value = String(tick);
      time.textContent = !current ? "" : (tick / 20).toFixed(2) + (finite ? " / " + (current.length / 20).toFixed(2) : "") + " s"
        + (current.loop === "loop" ? ", repete" : current.loop === "hold" ? ", segura o fim" : ", toca uma vez");
    }
    function setPlaying(on) {
      playing = on && current !== null;
      play.textContent = playing ? "Pausar" : "Tocar";
      play.classList.toggle("on", playing);
    }
    function choose(name) {
      current = animations.get(name) || null;
      pick.value = current ? name : "";
      tick = 0;
      life = 0;
      play.disabled = rate.disabled = !current;
      line.disabled = !current || !isFinite(current.length);
      line.max = String(current && isFinite(current.length) ? current.length : 1);
      line.value = "0";
      setPlaying(true);
      draw();
    }
    pick.onchange = function () { choose(pick.value); };
    play.onclick = function () {
      if (!playing && current && current.loop !== "loop" && tick >= current.length) tick = 0;
      setPlaying(!playing);
    };
    rate.onchange = function () { speed = Number(rate.value); };
    line.oninput = function () {
      setPlaying(false);
      tick = Number(line.value);
      draw();
    };
    view.scene.onFrame(function (dt) {
      if (!playing) return;
      tick += dt * 20 * speed;
      life += dt * 20 * speed;
      if (tick >= current.length) {
        if (current.loop === "loop" && current.length > 0) tick %= current.length;
        else {
          tick = current.length;
          setPlaying(false);
        }
      }
      draw();
    });

    var lost = new Set();
    animations.forEach(function (a) {
      a.bones.forEach(function (b) {
        if (!known.has(b.bone)) lost.add(b.bone);
      });
    });
    if (lost.size) warnings.push("as animações mexem em ossos que o modelo não tem: " + Array.from(lost).join(", "));
    choose(animations.has(named.idle) ? named.idle : "");
    return row;
  }

  return { parse: parse, poseAt: poseAt, apply: apply, listOf: listOf, controls: controls };
})();

if (typeof module === "object") module.exports = NV.anim;
