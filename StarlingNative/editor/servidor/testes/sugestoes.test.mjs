// node --test: a lógica das sugestões, sem abrir o VS Code. O | marca o cursor.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import modulo from "../saida/modulos/src/sugestoes.js";
import leitor from "../saida/modulos/src/script.js";

const { sugerirLua, sugerirTarget, tipoDoScript } = modulo;
const api = JSON.parse(readFileSync(new URL("../dados/api.json", import.meta.url), "utf8"));
const exemplo = (n) => readFileSync(new URL(`../../../exemplos/contratos/fonte/behavior/scripts/items/${n}`, import.meta.url), "utf8");

function cursor(texto) {
  const antes = texto.slice(0, texto.indexOf("|")).split("\n");
  return [texto.replace("|", ""), antes.length - 1, antes.at(-1).length];
}
const lua = (t, caminho = "/m/behavior/scripts/a.lua", tipado = true) => sugerirLua(...cursor(t), caminho, tipado, api);
const alvo = (t, script = GUARDA, caminho = "/m/behavior/scripts/a.target") => {
  const [f, l, c] = cursor(t);
  return sugerirTarget(f, l, c, script, caminho, api);
};
const nomes = (s) => s.map((x) => x.nome);
const tem = (s, ...quais) => quais.forEach((q) => assert.ok(nomes(s).includes(q), `falta ${q} em ${nomes(s).slice(0, 12)}`));
const naoTem = (s, ...quais) => quais.forEach((q) => assert.ok(!nomes(s).includes(q), `sobrou ${q}`));

const GUARDA = `class Raiva
  nivel: number = 0
  function subir(self, d: number)
    self.nivel = self.nivel + d
  end
end
vars = { raiva: Raiva = Raiva.new(), quem: entity = nil, n: number = 0 }
local function dano_final(base: number, nome: string): number
  return base
end
function on_hurt(mob: entity, dano: number, fonte: damage_source): number
  return dano
end
function on_tick(mob: entity)
end
`;

test("leitura do script", () => {
  const s = leitor.lerScript(exemplo("amuleto.lua"));
  assert.deepEqual([...s.classes.get("Reserva")], [["mana", "number"]]);
  assert.deepEqual([...s.vars], [["reserva", "Reserva"]]);
  assert.deepEqual(s.funcoes.map((f) => `${f.classe ?? ""}.${f.nome}/${f.params.length}`), ["Reserva.gastar/1", ".cura/2", ".on_use/1"]);
});

test("métodos pelo tipo", () => {
  const f = (linha) => `function on_tick(mob: entity)\n  ${linha}\nend`;
  tem(lua(f("mob:|")), "heal", "health", "cooldown", "age");
  tem(lua(f("mob:he|")), "heal");
  tem(lua(f('("a"):|')), "upper");
  tem(lua(f("mob:pos():|")), "length");
  naoTem(lua(f("mob:pos():|")), "heal");
  tem(lua(f("local v: vec = mob:pos()\n  v.|")), "x", "y", "z");
  assert.equal(lua(f("mob:he|")).find((s) => s.nome === "heal").snippet, "heal(${1:quanto})");
  assert.equal(lua(f("mob:|")).find((s) => s.nome === "tell").snippet, 'tell("${1:mensagem}")');
  assert.deepEqual(nomes(lua(f("mob.|"))), ["vars"]);
  // sem tipos (Lua 5.4 comum) também funciona
  tem(lua("function on_tick(mob)\n  mob:|\nend", undefined, false), "heal");
});

test("listas e funções sem nome", () => {
  const f = (linha) => `function on_tick(mob)\n  ${linha}\nend`;
  tem(lua(f("local t = {1, 2}\n  t:|"), undefined, false), "map", "filter", "reduce");
  naoTem(lua(f("local t = {1, 2}\n  t:|"), undefined, false), "heal");
  tem(lua(f("local t: {number} = {1}\n  t:|")), "sum");
  tem(lua(f("local t = {1}\n  t:map(function(preco) return pre|"), undefined, false), "preco");
});

test("vars com listas: o que vem depois delas continua", () => {
  const s = leitor.lerScript("vars = { places: {vec} = {}, nomes = {\"a\", \"b\"}, count: number = 0 }\nfunction on_tick(mob)\nend\n");
  assert.deepEqual([...s.vars], [["places", "{vec}"], ["nomes", ""], ["count", "number"]]);
});

test("classes, vars e fonte de dano", () => {
  const f = (linha) => GUARDA.replace("  return dano\n", `  ${linha}\n`);
  assert.deepEqual(nomes(lua(f("mob.vars.|"))), ["raiva", "quem", "n"]);
  assert.deepEqual(nomes(lua(f("mob.vars.raiva.|"))), ["nivel"]);
  assert.deepEqual(nomes(lua(f("mob.vars.raiva:|"))), ["subir"]);
  assert.deepEqual(nomes(lua(f("fonte.|"))), ["damage_type", "attacker"]);
  tem(lua(f("fonte.attacker:|")), "health");
  assert.deepEqual(nomes(lua(f("local r: Raiva = Raiva.|"))), ["new"]);
  tem(lua(f("local x: number = math.|")), "max", "random", "pi");
  assert.deepEqual(nomes(lua(f("dano:|"))), []);
});

test("tipos do Unbreakable", () => {
  tem(lua("local x: |"), "number", "entity", "vec");
  tem(lua("local function f(a: |"), "damage_source");
  tem(lua("local function f(a: number): |"), "boolean");
  naoTem(lua("local x: |"), "heal");
});

test("eventos conforme a pasta", () => {
  assert.equal(tipoDoScript("/m/behavior/scripts/vanilla/zombie.lua"), "mob");
  assert.equal(tipoDoScript("/m/behavior/scripts/recompensas/a.lua"), "func");
  const mob = lua("|");
  assert.equal(mob.find((s) => s.nome === "on_hurt").snippet,
    "function on_hurt(mob: entity, dano: number, fonte: damage_source): number\n\t$0\nend");
  assert.equal(lua("function on|", undefined, false).find((s) => s.nome === "on_tick").snippet, "on_tick(mob)\n\t$0\nend");
  tem(lua("|", "/m/behavior/scripts/items/a.lua"), "on_use");
  naoTem(mob, "on_use");
  naoTem(lua(GUARDA + "|"), "on_hurt"); // já existe no script
});

test("nada dentro de textos e comentários", () => {
  assert.deepEqual(lua('function on_tick(mob: entity)\n  mob:tell("a:|")\nend'), []);
  assert.deepEqual(lua("-- mob:|"), []);
  assert.deepEqual(alvo("on_tick(mob)\n  -- with |\nend"), []);
});

test("contrato: qual função", () => {
  const s = alvo("|");
  assert.deepEqual(nomes(s), ["Raiva.subir", "dano_final", "on_hurt", "on_tick"]);
  assert.equal(s[1].snippet, "dano_final(base, nome)\n\t$0\nend");
  assert.deepEqual(nomes(alvo("dano_final(base, nome)\n  (1, \"a\") == 1\nend\n|")), ["Raiva.subir", "on_hurt", "on_tick"]);
  assert.equal(alvo("Raiva.|")[0].snippet, "subir(d)\n\t$0\nend");
});

test("contrato: linhas", () => {
  const b = (l) => `on_hurt(mob, dano, fonte)\n  with j = entity("minecraft:player")\n  ${l}\nend\n`;
  tem(alvo(b("|")), "with", "when", "always", "never calls", "end");
  assert.equal(alvo(b("|")).find((s) => s.nome === "(exemplo)").snippet, "(${1:dano}) == ${2:resultado}");
  assert.deepEqual(nomes(alvo(b("(10) |"))), ["calls", "never calls", "then"]);
  assert.deepEqual(nomes(alvo(b("() calls |"))), ["mob", "j"]);
  tem(alvo(b("() calls mob:|")), "heal", "attack");
  naoTem(alvo(b("() calls mob:|")), "health");
  tem(alvo(b("never calls j:|")), "heal");
  tem(alvo(b("always |")), "result", "dano", "calls", "vec");
  tem(alvo(b("always mob:|")), "health");
  naoTem(alvo(b("always mob:|")), "heal", "cooldown");
  assert.deepEqual(nomes(alvo(b("(1) then mob.vars.|"))), ["raiva", "quem", "n"]);
});

test("contrato: with", () => {
  const b = (l) => `on_hurt(mob, dano, fonte)\n  with ${l}\nend\n`;
  tem(alvo(b("|")), "mob", "fonte", "nova entidade");
  assert.equal(alvo(b("mob:he|")).find((s) => s.nome === "health").snippet, "health() = $0");
  tem(alvo(b("mob:|")), "cooldown");
  naoTem(alvo(b("mob:|")), "heal", "nearby");
  assert.deepEqual(nomes(alvo(b("fonte.|"))), ["damage_type", "attacker"]);
  tem(alvo(b("mob:health() = 5, mob:|")), "max_health");
  assert.equal(alvo(b("mob:health() = 5, mob:|")).find((s) => s.nome === "pos").snippet, "pos() = $0");
  tem(alvo(b("j = |")), "entity");
  const c = alvo("Raiva.subir(d)\n  with |\nend\n");
  assert.equal(c.find((s) => s.nome === "nivel").snippet, "nivel = $0");
  assert.deepEqual(nomes(alvo("Raiva.subir(d)\n  always self.|\nend\n")), ["nivel"]);
});
