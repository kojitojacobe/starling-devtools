// Native View: partículas do behavior/particles/*.toml.
//
// A física é a do Starling (sunrise-client-render/src/particles.rs, `base_tick`, e
// particles/mod_behaviour.rs): 20 ticks por segundo, gravidade de 0.04 por tick, atrito depois
// do movimento e 0.7 a mais no plano quando a partícula está no chão.
var NV = globalThis.NV || (globalThis.NV = {});

NV.particle = (function () {
  "use strict";

  var TICK = 0.05; // segundos por tick
  var MAX = 2000; // partículas vivas ao mesmo tempo, no máximo

  function num(v, d) {
    return typeof v === "number" && isFinite(v) ? v : d;
  }
  function pair(v) {
    return Array.isArray(v) && v.length === 2 && typeof v[0] === "number" && typeof v[1] === "number" ? v : null;
  }
  function vec3(v) {
    return Array.isArray(v) && v.length === 3 && v.every(function (x) { return typeof x === "number"; }) ? v : null;
  }
  function curve(range, age, lifetime) {
    var t = Math.min(Math.max(age / Math.max(lifetime, 1), 0), 1);
    return range[0] + (range[1] - range[0]) * t;
  }

  /**
   * A simulação, sem tela: `toml` é o arquivo inteiro (com a tabela [particle]); `rand` devolve
   * um número de 0 a 1; `warnings` recebe o que não é igual ao jogo.
   */
  function Sim(toml, rand, warnings) {
    var p = (toml && toml.particle) || {};
    this.rand = rand || Math.random;
    this.warnings = warnings || [];
    this.frames = Array.isArray(p.textures) ? p.textures.length : 0;
    this.animation = typeof p.animation === "string" ? p.animation : "first";
    this.frameTicks = this.animation === "loop" ? num(p.frame_ticks, 2) : 0;
    this.gravity = num(p.gravity, 0);
    this.friction = num(p.friction, 0.98);
    this.lifetime = typeof p.lifetime === "number" ? p.lifetime : null;
    this.sizeRange = pair(p.size);
    this.alphaRange = pair(p.alpha);
    this.velocity = vec3(p.velocity);
    this.jitter = vec3(p.velocity_jitter);
    this.particles = [];
    if (!this.velocity && !this.jitter) this.warnings.push("velocidade padrão do jogo (aproximada)");
  }

  Sim.prototype.spawn = function (at) {
    if (this.particles.length >= MAX) return;
    var r = this.rand;
    var vel;
    if (this.velocity || this.jitter) {
      var base = this.velocity || [0, 0, 0];
      var jit = this.jitter || [0, 0, 0];
      vel = [0, 1, 2].map(function (a) {
        return base[a] + (jit[a] > 0 ? (r() * 2 - 1) * jit[a] : 0);
      });
    } else {
      // O construtor de Particle do vanilla: uma direção aleatória com velocidade
      // (r + r + 1) * 0.15 * 0.4, e um leve impulso para cima.
      var d = [(r() * 2 - 1) * 0.4, (r() * 2 - 1) * 0.4, (r() * 2 - 1) * 0.4];
      var speed = (r() + r() + 1) * 0.15;
      var len = Math.hypot(d[0], d[1], d[2]) || 1;
      vel = [d[0] / len * speed * 0.4, d[1] / len * speed * 0.4 + 0.1, d[2] / len * speed * 0.4];
    }
    var lifetime = this.lifetime !== null ? this.lifetime : Math.floor(4 / (r() * 0.9 + 0.1));
    var size = this.sizeRange || [0.1 * (r() * 0.5 + 0.5) * 2, 0];
    if (!this.sizeRange) size[1] = size[0];
    var part = {
      pos: at.slice(),
      prev: at.slice(),
      vel: vel,
      age: 0,
      lifetime: lifetime,
      sizeRange: size,
      size: size[0],
      alpha: this.alphaRange ? this.alphaRange[0] : 1,
      frame: 0,
      onGround: false,
    };
    if (this.animation === "random" && this.frames > 0) part.frame = Math.min(Math.floor(r() * this.frames), this.frames - 1);
    this.particles.push(part);
  };

  Sim.prototype.frameOf = function (p) {
    var n = this.frames;
    if (n <= 1) return 0;
    if (this.animation === "age") return Math.min(Math.floor(p.age * (n - 1) / Math.max(p.lifetime, 1)), n - 1);
    if (this.animation === "loop") return Math.floor(p.age / this.frameTicks) % n;
    return p.frame; // random (sorteado ao nascer) ou first (0)
  };

  /** Um tick do jogo para todas as partículas. */
  Sim.prototype.tick = function () {
    var alive = [];
    for (var i = 0; i < this.particles.length; i++) {
      var p = this.particles[i];
      p.prev = p.pos.slice();
      var age = p.age;
      p.age = age + 1;
      if (age >= p.lifetime) continue;
      p.vel[1] -= 0.04 * this.gravity;
      p.pos[0] += p.vel[0];
      p.pos[1] += p.vel[1];
      p.pos[2] += p.vel[2];
      p.onGround = false;
      if (p.pos[1] <= 0 && p.vel[1] <= 0) {
        // o chão de referência fica em y = 0, como o topo de um bloco
        p.pos[1] = 0;
        p.vel[1] = 0;
        p.onGround = true;
      }
      var f = this.friction;
      p.vel[0] *= f;
      p.vel[1] *= f;
      p.vel[2] *= f;
      if (p.onGround) {
        p.vel[0] *= 0.7;
        p.vel[2] *= 0.7;
      }
      p.size = curve(p.sizeRange, p.age, p.lifetime);
      if (this.alphaRange) p.alpha = curve(this.alphaRange, p.age, p.lifetime);
      p.frame = this.frameOf(p);
      alive.push(p);
    }
    this.particles = alive;
  };

  Sim.prototype.clear = function () {
    this.particles = [];
  };

  // ------------------------------------------------------------------ tela

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    return e;
  }

  /** Visualização: um emissor sobre o chão, com tocar, pausar, reiniciar e o ritmo. */
  function show(container, particle, files, warnings) {
    var scene = NV.scene.create(container);
    var sim = new Sim(particle.toml, Math.random, warnings);
    var textures = particle.textures.map(function (path) {
      if (!files.has(path)) return null;
      return NV.scene.loadTexture(files.get(path), function () {
        warnings.push("não foi possível ler a imagem: " + path);
      });
    });
    var missing = new THREE.MeshBasicMaterial({ color: 0xff00ff });
    var origin = [0, 1, 0];

    // Uma marca no ponto de onde as partículas saem.
    var mark = new THREE.Mesh(new THREE.SphereGeometry(0.03, 8, 6), new THREE.MeshBasicMaterial({ color: 0x7aa2f7 }));
    mark.position.set(origin[0], origin[1], origin[2]);
    scene.add(mark);

    var pool = [];
    function sprite(i) {
      if (!pool[i]) {
        var m = new THREE.SpriteMaterial({ transparent: true, depthWrite: false });
        pool[i] = new THREE.Sprite(m);
        scene.add(pool[i]);
      }
      return pool[i];
    }

    var playing = true;
    var every = 2;
    var acc = 0;
    var ticks = 0;

    function step() {
      sim.tick();
      if (ticks % every === 0) sim.spawn(origin);
      ticks++;
    }

    scene.onFrame(function (dt) {
      if (playing) {
        acc += dt;
        while (acc >= TICK) {
          acc -= TICK;
          step();
        }
      }
      var partial = playing ? acc / TICK : 1;
      var list = sim.particles;
      for (var i = 0; i < list.length; i++) {
        var p = list[i];
        var s = sprite(i);
        s.visible = true;
        s.position.set(
          p.prev[0] + (p.pos[0] - p.prev[0]) * partial,
          p.prev[1] + (p.pos[1] - p.prev[1]) * partial,
          p.prev[2] + (p.pos[2] - p.prev[2]) * partial
        );
        // tamanho e opacidade com a fração do tick, como o jogo desenha
        var age = Math.max(p.age - 1 + partial, 0);
        var size = curve(p.sizeRange, age, p.lifetime);
        s.scale.set(size * 2, size * 2, 1);
        var tex = textures[p.frame] || null;
        if (s.material.map !== tex) {
          s.material.map = tex;
          s.material.color.set(tex ? 0xffffff : missing.color);
          s.material.needsUpdate = true;
        }
        s.material.opacity = sim.alphaRange ? curve(sim.alphaRange, age, p.lifetime) : p.alpha;
      }
      for (var j = list.length; j < pool.length; j++) pool[j].visible = false;
      count.textContent = list.length + " partícula(s)";
    });

    // Painel
    var panel = el("div");
    var play = el("button", "on", "Pausar");
    var restart = el("button", "", "Reiniciar");
    var rate = el("label", "", "Uma a cada ");
    var input = el("input");
    input.type = "range";
    input.min = "1";
    input.max = "20";
    input.value = String(every);
    var rateText = el("span", "", every + " tick(s)");
    rate.append(input, rateText);
    var count = el("span", "", "");
    count.style.color = "var(--muted)";
    panel.append(play, restart, rate, count);

    play.onclick = function () {
      playing = !playing;
      play.textContent = playing ? "Pausar" : "Tocar";
      play.classList.toggle("on", playing);
    };
    restart.onclick = function () {
      sim.clear();
      acc = 0;
      ticks = 0;
    };
    input.oninput = function () {
      every = Number(input.value);
      rateText.textContent = every + " tick(s)";
    };

    textures.forEach(function (t, i) {
      if (t === null) warnings.push("textura da partícula não está no .star: " + particle.textures[i]);
    });

    return {
      panel: panel,
      dispose: function () {
        scene.dispose();
      },
    };
  }

  return { Sim: Sim, show: show };
})();

if (typeof module === "object") module.exports = NV.particle;
