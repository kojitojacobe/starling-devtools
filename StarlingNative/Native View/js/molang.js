// Native View: Molang, as expressões das animações ("math.sin(query.anim_time * 90) * 10").
//
// A leitura e as contas são as do jogo (lib/RustGeckoLib/geckolib/molang.rs).
var NV = globalThis.NV || (globalThis.NV = {});

NV.molang = (function () {
  "use strict";

  var DEG = 180 / Math.PI;
  var SYMBOLS = ["==", "!=", "<=", ">=", "&&", "||", "??", "->", "<", ">", "+", "-", "*", "/", "%", "^", "=", "!", "?", ":",
    ",", "(", ")", ";"];
  var PRECEDENCE = { "??": 1, "||": 2, "&&": 3, "==": 4, "!=": 4, "<": 5, "<=": 5, ">": 5, ">=": 5,
    "+": 6, "-": 6, "*": 7, "/": 7, "%": 7, "^": 8 };
  var LONG = { q: "query", v: "variable", t: "temp", c: "context" };

  function wrap(v) {
    var r = v % 360;
    if (r >= 180) r -= 360;
    if (r < -180) r += 360;
    return r;
  }
  function between(lo, hi) {
    return lo + Math.random() * (hi - lo);
  }
  function integer(lo, hi) {
    return Math.min(lo + Math.floor(Math.random() * (hi - lo + 1)), hi);
  }
  function dice(n, roll) {
    var sum = 0;
    for (var i = 0; i < Math.min(Math.floor(n), 1000); i++) sum += roll();
    return sum;
  }
  function unit(v) {
    return Math.max(-1, Math.min(1, v));
  }

  var BINARY = {
    "==": function (a, b) { return Math.abs(a - b) < 1e-5 ? 1 : 0; },
    "!=": function (a, b) { return Math.abs(a - b) >= 1e-5 ? 1 : 0; },
    "<": function (a, b) { return a < b ? 1 : 0; },
    "<=": function (a, b) { return a <= b ? 1 : 0; },
    ">": function (a, b) { return a > b ? 1 : 0; },
    ">=": function (a, b) { return a >= b ? 1 : 0; },
    "+": function (a, b) { return a + b; },
    "-": function (a, b) { return a - b; },
    "*": function (a, b) { return a * b; },
    "/": function (a, b) { return b === 0 ? a : a / b; },
    "%": function (a, b) { return b === 0 ? a : a % b; },
    "^": function (a, b) { return Math.pow(a, b); },
  };
  var FUNCTIONS = {
    abs: Math.abs,
    acos: function (a) { return Math.acos(unit(a)) * DEG; },
    asin: function (a) { return Math.asin(unit(a)) * DEG; },
    atan: function (a) { return Math.atan(a) * DEG; },
    atan2: function (a, b) { return Math.atan2(a, b) * DEG; },
    ceil: Math.ceil,
    clamp: function (a, lo, hi) { return Math.min(Math.max(a, lo), hi); },
    cos: function (a) { return Math.cos(a / DEG); },
    sin: function (a) { return Math.sin(a / DEG); },
    die_roll: function (n, a, b) { return dice(n, function () { return between(Math.min(a, b), Math.max(a, b)); }); },
    die_roll_integer: function (n, a, b) {
      return dice(n, function () { return integer(Math.floor(Math.min(a, b)), Math.ceil(Math.max(a, b))); });
    },
    exp: Math.exp,
    floor: Math.floor,
    hermite_blend: function (a) { return 3 * a * a - 2 * a * a * a; },
    lerp: function (t, a, b) { return a + (b - a) * t; },
    lerprotate: function (t, a, b) { return a + t * wrap(b - a); },
    ln: Math.log,
    max: function (a, b) { return Math.max(a, b); },
    min: function (a, b) { return Math.min(a, b); },
    min_angle: wrap,
    mod: function (a, b) { return b === 0 ? a : a % b; },
    pi: function () { return Math.PI; },
    pow: function (a, b) { return Math.pow(a, b); },
    random: function (a, b, _c, _d, n) { return n < 2 ? Math.random() * a : between(Math.min(a, b), Math.max(a, b)); },
    random_integer: function (a, b, _c, _d, n) {
      return n < 2 ? integer(0, Math.round(a)) : integer(Math.min(Math.round(a), Math.round(b)), Math.max(Math.round(a), Math.round(b)));
    },
    round: function (a) { return Math.floor(a + 0.5); },
    sqrt: Math.sqrt,
    to_deg: function (a) { return a * DEG; },
    to_rad: function (a) { return a / DEG; },
    trunc: Math.trunc,
    sign: function (a) { return a > 0 ? 1 : a < 0 ? -1 : 0; },
  };

  function tokenize(src) {
    var out = [];
    var i = 0;
    while (i < src.length) {
      var rest = src.slice(i);
      var m;
      if ((m = /^\s+/.exec(rest))) {
        i += m[0].length;
      } else if ((m = /^(?:\d|\.\d)[\d.]*/.exec(rest))) {
        var n = Number(m[0]);
        if (isNaN(n)) throw new Error("número inválido '" + m[0] + "'");
        out.push({ num: n });
        i += m[0].length;
        if (/^f/i.test(src.slice(i))) i++;
      } else if ((m = /^[A-Za-z_][\w.]*/.exec(rest))) {
        out.push({ name: m[0].toLowerCase() });
        i += m[0].length;
      } else if (rest[0] === "{" || rest[0] === "}") {
        out.push({ sym: rest[0] === "{" ? "(" : ")" });
        i++;
      } else if ((m = /^'[^']*'?/.exec(rest))) {
        out.push({ num: 0 });
        i += m[0].length;
      } else {
        var sym = SYMBOLS.find(function (s) { return rest.startsWith(s); });
        if (!sym) throw new Error("símbolo inesperado '" + rest[0] + "'");
        out.push({ sym: sym });
        i += sym.length;
      }
    }
    return out;
  }

  /**
   * Lê uma expressão e devolve uma função `(vars) => número`; `vars` é um Map com os nomes por
   * extenso (`query.anim_time`). `names` (um Set, opcional) recebe as variáveis lidas e nunca
   * escritas. Lança um erro se não entender o texto.
   */
  function parse(src, names) {
    var toks = tokenize(src);
    var at = 0;
    var read = new Set();
    var written = new Set();

    function is(s) {
      return at < toks.length && toks[at].sym === s;
    }
    function eat(s) {
      if (!is(s)) return false;
      at++;
      return true;
    }
    function statements() {
      var items = [];
      var ret = -1;
      for (;;) {
        while (eat(";"));
        if (at >= toks.length || is(")")) break;
        if (toks[at].name === "return") {
          at++;
          if (ret < 0) ret = items.length;
        }
        items.push(assign());
        if (!eat(";")) break;
      }
      if (!items.length) return function () { return 0; };
      if (items.length === 1) return items[0];
      return function (vars) {
        var last = 0;
        for (var i = 0; i < items.length; i++) {
          last = items[i](vars);
          if (i === ret) break;
        }
        return last;
      };
    }
    function assign() {
      var left = ternary();
      if (!eat("=")) return left;
      var value = assign();
      if (!left.variable) throw new Error("atribuição a algo que não é variável");
      written.add(left.variable);
      return function (vars) {
        var v = value(vars);
        vars.set(left.variable, v);
        return v;
      };
    }
    function ternary() {
      var c = binary(0);
      if (!eat("?")) return c;
      var a = ternary();
      var b = eat(":") ? ternary() : function () { return 0; };
      return function (vars) { return c(vars) !== 0 ? a(vars) : b(vars); };
    }
    function join(op, a, b) {
      if (op === "&&") return function (vars) { return a(vars) !== 0 && b(vars) !== 0 ? 1 : 0; };
      if (op === "||") return function (vars) { return a(vars) !== 0 || b(vars) !== 0 ? 1 : 0; };
      if (op === "??") return function (vars) { return a.variable && !vars.has(a.variable) ? b(vars) : a(vars); };
      var f = BINARY[op];
      return function (vars) { return f(a(vars), b(vars)); };
    }
    function binary(min) {
      var left = unary();
      for (;;) {
        var op = at < toks.length ? toks[at].sym : null;
        var p = PRECEDENCE[op];
        if (!p || p < Math.max(min, 1)) return left;
        at++;
        left = join(op, left, binary(p + 1));
      }
    }
    function unary() {
      var a;
      if (eat("-")) {
        a = unary();
        return function (vars) { return -a(vars); };
      }
      if (eat("+")) return unary();
      if (eat("!")) {
        a = unary();
        return function (vars) { return a(vars) === 0 ? 1 : 0; };
      }
      return primary();
    }
    function primary() {
      var t = toks[at];
      if (!t) throw new Error("a expressão termina antes da hora");
      if (t.num !== undefined) {
        at++;
        return function () { return t.num; };
      }
      if (eat("(")) {
        var e = statements();
        if (!eat(")")) throw new Error("falta ')'");
        return function (vars) { return e(vars); };
      }
      if (!t.name) throw new Error("não esperava '" + t.sym + "'");
      at++;
      var args = [];
      if (eat("(")) {
        while (!eat(")")) {
          if (at >= toks.length) throw new Error("falta ')' em " + t.name + "(");
          args.push(assign());
          eat(",");
        }
      }
      if (t.name === "true") return function () { return 1; };
      if (t.name === "false") return function () { return 0; };
      if (t.name === "math.e") return function () { return Math.E; };
      var f = t.name.indexOf("math.") === 0 && FUNCTIONS.hasOwnProperty(t.name.slice(5)) ? FUNCTIONS[t.name.slice(5)] : null;
      if (f) {
        return function (vars) {
          var v = [0, 0, 0, 0];
          for (var i = 0; i < args.length && i < 4; i++) v[i] = args[i](vars);
          return f(v[0], v[1], v[2], v[3], args.length);
        };
      }
      var name = t.name.replace(/^([qvtc])\./, function (_, p) { return LONG[p] + "."; });
      read.add(name);
      var get = function (vars) { return vars.has(name) ? vars.get(name) : 0; };
      get.variable = name;
      return get;
    }

    var out = statements();
    if (at < toks.length) throw new Error("sobrou texto depois da expressão");
    if (names) {
      read.forEach(function (n) {
        if (!written.has(n)) names.add(n);
      });
    }
    return out;
  }

  return { parse: parse };
})();

if (typeof module === "object") module.exports = NV.molang;
