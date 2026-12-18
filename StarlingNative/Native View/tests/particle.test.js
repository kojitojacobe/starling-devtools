"use strict";
const test = require("node:test");
const assert = require("node:assert");
const { Sim } = require("../js/particle.js");

const half = () => 0.5; // zera o jitter: (0.5 * 2 - 1) = 0

function one(toml, at = [0, 10, 0]) {
  const sim = new Sim({ particle: toml }, half);
  sim.spawn(at);
  return sim;
}

function close(a, b) {
  assert.ok(Math.abs(a - b) < 1e-9, `${a} != ${b}`);
}

test("gravidade: 0.04 por tick", () => {
  const sim = one({ gravity: 1, friction: 1, velocity: [0, 0, 0], lifetime: 10 });
  sim.tick();
  const p = sim.particles[0];
  close(p.vel[1], -0.04);
  close(p.pos[1], 9.96);
});

test("atrito depois do movimento", () => {
  const sim = one({ friction: 0.5, velocity: [1, 0, 0], gravity: 0, lifetime: 10 });
  sim.tick();
  close(sim.particles[0].pos[0], 1);
  close(sim.particles[0].vel[0], 0.5);
});

test("vida: existe depois de 3 ticks e some no 4º", () => {
  const sim = one({ lifetime: 3, velocity: [0, 0, 0] });
  sim.tick(); sim.tick(); sim.tick();
  assert.strictEqual(sim.particles.length, 1);
  sim.tick();
  assert.strictEqual(sim.particles.length, 0);
});

test("tamanho e opacidade pela idade", () => {
  const sim = one({ size: [1, 0], alpha: [1, 0.5], lifetime: 10, velocity: [0, 0, 0] });
  for (let i = 0; i < 5; i++) sim.tick();
  close(sim.particles[0].size, 0.5);
  close(sim.particles[0].alpha, 0.75);
});

test("quadros: loop e age", () => {
  const tex = ["a", "b", "c", "d"];
  const loop = one({ textures: tex, animation: "loop", frame_ticks: 3, lifetime: 50, velocity: [0, 0, 0] });
  for (let i = 0; i < 7; i++) loop.tick();
  assert.strictEqual(loop.particles[0].frame, 2);
  const age = one({ textures: tex, animation: "age", lifetime: 9, velocity: [0, 0, 0] });
  for (let i = 0; i < 6; i++) age.tick();
  assert.strictEqual(age.particles[0].frame, 2);
  const first = one({ textures: tex, lifetime: 9, velocity: [0, 0, 0] });
  for (let i = 0; i < 6; i++) first.tick();
  assert.strictEqual(first.particles[0].frame, 0);
});

test("loop sem frame_ticks usa 2", () => {
  const sim = one({ textures: ["a", "b", "c"], animation: "loop", lifetime: 50, velocity: [0, 0, 0] });
  for (let i = 0; i < 5; i++) sim.tick();
  assert.strictEqual(sim.particles[0].frame, 2);
});

test("chão: para em y = 0 e freia 0.7 no plano", () => {
  const sim = one({ velocity: [1, -1, 0], friction: 1, lifetime: 10 }, [0, 0, 0]);
  sim.tick();
  close(sim.particles[0].pos[1], 0);
  close(sim.particles[0].vel[0], 0.7);
});

test("jitter: rand 1 soma o jitter inteiro, rand 0 subtrai", () => {
  const up = new Sim({ particle: { velocity: [0, 0.1, 0], velocity_jitter: [0.02, 0, 0], lifetime: 5 } }, () => 1);
  up.spawn([0, 5, 0]);
  close(up.particles[0].vel[0], 0.02);
  close(up.particles[0].vel[1], 0.1);
  const down = new Sim({ particle: { velocity_jitter: [0.02, 0, 0], lifetime: 5 } }, () => 0);
  down.spawn([0, 5, 0]);
  close(down.particles[0].vel[0], -0.02);
});

test("sem velocity nem jitter: velocidade padrão aproximada e aviso", () => {
  const warnings = [];
  const sim = new Sim({ particle: { lifetime: 5 } }, Math.random, warnings);
  sim.spawn([0, 5, 0]);
  const v = sim.particles[0].vel;
  assert.ok(Math.hypot(v[0], v[1], v[2]) > 0);
  assert.ok(warnings.some((w) => w.includes("velocidade padrão do jogo (aproximada)")));
});

test("padrões: atrito 0.98, gravidade 0", () => {
  const sim = one({ velocity: [1, 0, 0], lifetime: 10 });
  sim.tick();
  close(sim.particles[0].vel[0], 0.98);
  close(sim.particles[0].vel[1], 0);
});
